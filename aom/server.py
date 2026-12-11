"""Website and MCP adapters with explicit local or public ingress profiles.

Public configuration serves only public-profile snapshots and preserves bounded
request handling. Deployment and measured operating acceptance remain separate.
"""
from contextlib import asynccontextmanager
import json
from pathlib import Path

from .common import AOMError
from .library import Library
from .mcp_adapter import DESCRIPTIONS, _bound_sdk_diagnostics, _inline_schema, make_mcp, run_stdio
from .web import CATALOG

MANAGED_ORIGINS = ('https://operationsmanagement.tools', 'https://ai-operations-manager-e6nn.onrender.com')


def _prefers_event_stream(accept_fields):
    """Only an explicit request for SSE selects the stream. HTML wins a tie."""
    weights = {'text/html': 0.0, 'text/event-stream': 0.0}
    for field in accept_fields:
        for item in field.lower().split(','):
            media, *params = (part.strip() for part in item.split(';'))
            if media not in weights:
                continue
            weight = 1.0
            for param in params:
                key, _, value = param.partition('=')
                if key.strip() == 'q':
                    try:
                        weight = float(value)
                    except ValueError:
                        weight = 0.0
                    break
            if 0 < weight <= 1:
                weights[media] = max(weights[media], weight)
    return weights['text/event-stream'] > weights['text/html']


def create_app(store, *, public=None, ready_snapshot=None):
    from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
    from mcp.server.transport_security import TransportSecuritySettings
    from starlette.applications import Starlette
    from starlette.datastructures import Headers, MutableHeaders
    from starlette.requests import Request
    from starlette.responses import JSONResponse, PlainTextResponse, Response
    from starlette.routing import Route
    from starlette.middleware.trustedhost import TrustedHostMiddleware
    import anyio
    from .snapshot import PUBLIC_SCOPE
    from .feedback_routes import FeedbackRoutes
    from .hosting import PUBLIC_DISCOVERY_PATHS, PublicHosting, PublicBoundary
    from .web_routes import build_web_routes
    if public is not None and not isinstance(public, PublicHosting):
        raise AOMError('invalid_argument', 'Unsupported public hosting configuration.')
    library = Library(Path(store), required_scope=PUBLIC_SCOPE if public is not None else None,
                      worker_limit=public.max_concurrent if public is not None else None,
                      pattern_limit=public.max_pattern_searches if public is not None else None,
                      public_origin=public.origin if public is not None else None)
    health_threads = anyio.CapacityLimiter(1) if public is not None else None
    official = public is not None and public.origin in MANAGED_ORIGINS
    feedback = FeedbackRoutes.from_environment(official=official)
    mcp = make_mcp(library, public=public is not None, contact_guidance=feedback.guidance(library.public_origin))
    manager = StreamableHTTPSessionManager(mcp, stateless=True, json_response=True,
        security_settings=TransportSecuritySettings(allowed_hosts=list(public.authorities) if public else ['127.0.0.1:*', 'localhost:*', '[::1]:*'],
            allowed_origins=list(public.origins) if public else ['http://127.0.0.1:*', 'http://localhost:*', 'http://[::1]:*']))

    _bound_sdk_diagnostics()

    # This stateless endpoint never issues a session ID to terminate with DELETE.
    mcp_methods = ('GET', 'HEAD', 'POST', 'OPTIONS')
    catalog_path = CATALOG

    class Transport:
        async def __call__(self, scope, receive, send):
            if scope['method'] == 'HEAD':
                # Describe the GET stream without opening it or claiming a fixed length.
                response = Response(media_type='text/event-stream', headers={'Cache-Control': 'no-store'})
                del response.headers['Content-Length']
                await response(scope, receive, send)
                return
            if scope['method'] == 'OPTIONS':
                response = Response(status_code=204, headers={'Allow': ', '.join(mcp_methods)})
                await response(scope, receive, send)
                return
            await manager.handle_request(scope, receive, send)

    @asynccontextmanager
    async def lifespan(app):
        async with manager.run():
            yield

    routes = build_web_routes(
        library, public=public, official=official, managed_origins=MANAGED_ORIGINS,
        feedback=feedback, health_threads=health_threads, ready_snapshot=ready_snapshot,
    )
    routes.append(Route('/mcp', Transport(), methods=mcp_methods))
    app = Starlette(routes=routes, lifespan=lifespan)
    app.state.library = library

    class LocalBoundary:
        def __init__(self, inner):
            self.inner = inner
            self.pattern_searches = 0
        async def __call__(self, scope, receive, send):
            if scope['type'] == 'http':
                path, method = scope['path'], scope['method']
                if path == '/' and method in ('GET', 'HEAD'):
                    downstream_send = send
                    async def send_variant(message):
                        if message['type'] == 'http.response.start':
                            response_headers = MutableHeaders(scope=message)
                            response_headers.add_vary_header('Accept')
                            response_headers.append('Link', f'<{catalog_path}>; rel="ai-catalog"')
                        await downstream_send(message)
                    send = send_variant
                    if _prefers_event_stream(Headers(scope=scope).getlist('accept')):
                        # The SDK reads the first Accept field. Pass the negotiated format.
                        fields = [(k, v) for k, v in scope['headers'] if k.lower() != b'accept']
                        scope = dict(scope, headers=fields + [(b'accept', b'text/event-stream')])
                        path = '/mcp'
                elif path == '/' or path == '/mcp/':
                    path = '/mcp'
                # Internal dispatch keeps the original method and body, including
                # the same JSON-RPC validation and limits as a direct /mcp request.
                if path != scope['path']:
                    scope = dict(scope, path='/mcp', raw_path=b'/mcp')
                from urllib.parse import urlsplit
                headers = dict(scope.get('headers', []))
                origin = headers.get(b'origin')
                if origin and public is None and not (
                    path in PUBLIC_DISCOVERY_PATHS and method in ('GET', 'HEAD', 'OPTIONS')
                ):
                    try:
                        parsed = urlsplit(origin.decode('ascii'))
                        valid = parsed.scheme == 'http' and parsed.hostname in {'localhost', '127.0.0.1', '::1'}
                    except (UnicodeError, ValueError): valid = False
                    if not valid:
                        await PlainTextResponse('Origin is not allowed.', status_code=403)(scope, receive, send); return
                # Limit request bytes before handing a body to the SDK. Never log them.
                parts = []; size = 0
                while True:
                    message = await receive()
                    if message['type'] != 'http.request':
                        return
                    size += len(message.get('body', b''))
                    if size > 65536:
                        await PlainTextResponse('Request exceeds the local limit.', status_code=413)(scope, receive, send); return
                    parts.append(message.get('body', b''))
                    if not message.get('more_body', False): break
                body = b''.join(parts)
                search_args = None
                if path == '/search' and method in ('GET', 'HEAD') and public is not None:
                    params = Request(scope).query_params
                    search_args = {'query': params.get('q'), 'cursor': params.get('cursor')}
                if path == '/mcp' and method == 'POST':
                    # Validate the SDK envelope before its parser can log raw
                    # Pydantic failures or reflect private arguments in errors.
                    import mcp.types as types
                    correlation = None
                    try:
                        value = json.loads(body)
                        if isinstance(value, dict):
                            candidate = value.get('id')
                            if type(candidate) is int or (type(candidate) is str and len(candidate) <= 128):
                                correlation = candidate
                        envelope = types.jsonrpc_message_adapter.validate_python(value, by_name=False)
                        if isinstance(envelope, types.JSONRPCRequest):
                            call = types.client_request_adapter.validate_python(value, by_name=False)
                            if isinstance(call, types.CallToolRequest) and call.params.name == 'search':
                                search_args = call.params.arguments
                        elif isinstance(envelope, types.JSONRPCNotification):
                            types.client_notification_adapter.validate_python(value, by_name=False)
                        else:
                            raise ValueError('Unsolicited response')
                    except (ValueError, TypeError, UnicodeError):
                        await JSONResponse({'jsonrpc': '2.0', 'id': correlation, 'error': {
                            'code': -32600, 'message': 'Invalid or unsupported MCP request.'}}, status_code=400)(scope, receive, send)
                        return
                first = True
                async def replay():
                    nonlocal first
                    if first:
                        first = False
                        return {'type': 'http.request', 'body': b''.join(parts), 'more_body': False}
                    return await receive()
                # The shared ingress bounds body reception. Claim a search place only
                # after route normalization and envelope validation, before any worker.
                pattern = public is not None and search_args is not None and library.is_situation_search(search_args)
                if pattern:
                    if self.pattern_searches >= public.max_pattern_searches:
                        await PlainTextResponse(
                            'Pattern search is busy. Retry in one second or look up an exact ID or title.',
                            status_code=503, headers={'Retry-After': '1', 'Cache-Control': 'no-store'}
                        )(scope, receive, send)
                        return
                    self.pattern_searches += 1
                try:
                    await self.inner(scope, replay, send)
                finally:
                    if pattern:
                        self.pattern_searches -= 1
            else:
                await self.inner(scope, receive, send)
    hosts = list(public.hostnames) if public else ['localhost', '127.0.0.1', '[::1]']
    wrapped = LocalBoundary(TrustedHostMiddleware(app, allowed_hosts=hosts))
    if public is not None:
        wrapped = PublicBoundary(wrapped, public)
    wrapped.state = app.state
    wrapped.router = app.router
    return wrapped


def run_http(store, port=8080, *, public_origin=None, additional_origins=(), bind='127.0.0.1', ready_snapshot=None):
    import uvicorn
    if type(port) is not int or not 1 <= port <= 65535:
        raise AOMError('invalid_argument', 'Port is outside the local listening range.')
    from .hosting import PublicHosting
    if bind not in {'127.0.0.1', '0.0.0.0'} or (bind != '127.0.0.1' and public_origin is None):
        raise AOMError('invalid_argument', 'A non-loopback bind requires the explicit public profile.')
    if public_origin is None and additional_origins:
        raise AOMError('invalid_argument', 'Additional origins require the explicit public profile.')
    public = PublicHosting(public_origin, additional_origins=additional_origins) if public_origin is not None else None
    uvicorn.run(create_app(store, public=public, ready_snapshot=ready_snapshot), host=bind, port=port, access_log=False,
                log_level='warning', proxy_headers=False, server_header=False, workers=1,
                limit_concurrency=48 if public else None, timeout_keep_alive=5,
                h11_max_incomplete_event_size=16384)
