"""Website and MCP adapters with explicit local or public ingress profiles.

Public configuration serves only public-profile snapshots and preserves bounded
request handling. Deployment and measured operating acceptance remain separate.
"""
from contextlib import asynccontextmanager
from html import escape
import json
from pathlib import Path
from urllib.parse import urlencode

from . import __version__
from .common import AOMError
from .library import Library
from .guidance import BOOTSTRAP, EMPTY_SEARCH, response_guidance

DESCRIPTIONS = {
    'get_corpus_status': 'Identify the current edition, source revisions and validation limits.',
    'list_publications': 'List publications available for discovery in this edition.',
    'get_table_of_contents': 'List readable sections in a publication of the expected edition.',
    'search': 'Find candidates using query (not q): short English literal words match with AND. Check kind/topic filters after no matches. Read full methods; an irrelevant hit is not evidence.',
    'read_pattern': 'Read a pattern by pattern_id with expected_snapshot. Omit limit and offset for the full body. For portions copy next_offset to offset until null, preserving the snapshot.',
    'read_section': 'Read a guide or other unit: publication, section and expected_snapshot are required. For the usage guide use AOM.Library and OM.G05. Omit limit and offset for full text; follow next_offset to offset for portions.',
    'backlinks': 'Distinguish authored typed relations from literal text mentions.',
}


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


def _bound_sdk_diagnostics():
    """SDK warning/error formatting may include caller-controlled tool names."""
    import logging
    import mcp
    sdk_root = str(Path(mcp.__file__).resolve().parent) + "/"
    class BoundedDiagnostic(logging.Filter):
        def filter(self, record):
            if self.root_only and not record.pathname.startswith(sdk_root):
                return True
            record.msg = "MCP transport diagnostic"
            record.args = ()
            record.exc_info = None
            record.exc_text = None
            record.stack_info = None
            return True
    for name in [""] + list(logging.Logger.manager.loggerDict):
        if not name or name.startswith(("mcp.server.", "mcp.shared.")):
            logger = logging.getLogger(name)
            if not any(getattr(item, "aom_bounded", False) for item in logger.filters):
                item = BoundedDiagnostic(); item.aom_bounded = True; item.root_only = not name
                logger.addFilter(item)


def make_mcp(library, *, public=False):
    from mcp.server.lowlevel import Server
    import mcp.types as types
    _bound_sdk_diagnostics()
    mode = 'Public methods library.' if public else 'Local methods library.'
    server = Server('AI Operations Manager', version=__version__,
                    instructions='English operations library. ' + mode + ' ' + BOOTSTRAP)
    schema = json.loads((Path(__file__).resolve().parents[1] / 'schemas/application-contract.schema.json').read_text())
    definitions = []
    for branch in schema['$defs']['request']['oneOf']:
        name = branch['properties']['tool']['const']
        definitions.append(types.Tool(name=name, description=DESCRIPTIONS[name] + '\n\n' + BOOTSTRAP,
            inputSchema=branch['properties']['arguments'],
            annotations=types.ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)))

    @server.list_tools()
    async def list_tools():
        return definitions

    @server.call_tool(validate_input=False)
    async def call_tool(name, arguments):
        # Library validation returns bounded diagnostics rather than reflecting
        # arbitrary caller input in SDK-generated validation errors.
        import anyio
        try:
            result = await anyio.to_thread.run_sync(library.call, {'tool': name, 'arguments': arguments})
        except Exception:
            return types.CallToolResult(content=[types.TextContent(type='text', text='Unsupported library operation.')], isError=True)
        content = [types.TextContent(type='text', text=json.dumps(result, ensure_ascii=False))]
        hint = response_guidance(result)
        if hint:
            content.append(types.TextContent(type='text', text='Client retrieval guidance (not source text): ' + hint))
        return types.CallToolResult(content=content, structuredContent=result, isError=result['status'] != 'ok')
    return server


def create_app(store, *, public=None):
    from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
    from mcp.server.transport_security import TransportSecuritySettings
    from starlette.applications import Starlette
    from starlette.datastructures import Headers, MutableHeaders
    from starlette.requests import Request
    from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
    from starlette.routing import Route
    from starlette.middleware.trustedhost import TrustedHostMiddleware
    import anyio
    from .snapshot import PUBLIC_SCOPE
    from .hosting import PublicHosting, PublicBoundary
    if public is not None and not isinstance(public, PublicHosting):
        raise AOMError('invalid_argument', 'Unsupported public hosting configuration.')
    library = Library(Path(store), required_scope=PUBLIC_SCOPE if public is not None else None,
                      worker_limit=public.max_concurrent if public is not None else None)
    mcp = make_mcp(library, public=public is not None)
    manager = StreamableHTTPSessionManager(mcp, stateless=True, json_response=True,
        security_settings=TransportSecuritySettings(allowed_hosts=list(public.authorities) if public else ['127.0.0.1:*', 'localhost:*', '[::1]:*'],
            allowed_origins=list(public.origins) if public else ['http://127.0.0.1:*', 'http://localhost:*', 'http://[::1]:*']))

    _bound_sdk_diagnostics()

    # This stateless endpoint never issues a session ID to terminate with DELETE.
    mcp_methods = ('GET', 'HEAD', 'POST', 'OPTIONS')
    catalog_path = '/.well-known/ai-catalog.json'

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

    def page(title, content, snapshot='unavailable', status=200):
        edition = '<p>Edition: <code>' + escape(snapshot) + '</code></p>' if snapshot is not None else ''
        body = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                f'<link rel="ai-catalog" href="{catalog_path}" type="application/ai-catalog+json">'
                '<title>' + escape(title) + '</title><style>body{max-width:72rem;margin:2rem auto;padding:0 1rem;font:17px/1.55 system-ui}pre{white-space:pre-wrap;overflow-wrap:anywhere}input{font:inherit;width:65%}</style>'
                '<body><nav><a href="/">AI Operations Manager</a> · ' + ('Public methods library' if public else 'Local methods library') + ' · <a href="/connect">Connect</a> · <a href="/privacy">Privacy</a></nav>'
                '<form action="/search"><label>Find a method <input name="q" maxlength="512"></label><button>Search</button></form>'
                + edition + content + '</body></html>')
        return HTMLResponse(body, status_code=status, headers={'Cache-Control': 'no-store', **({'X-AOM-Snapshot': snapshot} if snapshot is not None else {}),
            'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'", 'X-Content-Type-Options': 'nosniff'})

    async def invoke(tool, args):
        return await anyio.to_thread.run_sync(library.call, {'tool': tool, 'arguments': args})

    def error(result):
        code = result['error']['code']
        status = 409 if code == 'snapshot_mismatch' else 404 if code == 'not_found' else 400 if code == 'invalid_argument' else 503
        return page('Library response', '<p>' + escape(result['error']['message']) + '</p>', result['snapshot'], status)

    def site_origin(request):
        if public:
            return public.origin_for_authority(request.headers['host'])
        return str(request.base_url).rstrip('/')

    async def agent_guide(request):
        origin = site_origin(request)
        return PlainTextResponse(
            '# AI Operations Manager\n\n'
            '> A read-only English library of operations management methods.\n\n'
            '## Connect\n\n'
            f'- [MCP endpoint]({origin}/mcp): Connect with Streamable HTTP and no authentication.\n'
            f'- [Setup guide]({origin}/connect): Instructions for configuring an MCP client.\n\n'
            'Call `get_corpus_status` with no arguments to verify the connection.\n')

    async def ai_catalog(request):
        origin = site_origin(request)
        card = {
            '$schema': 'https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json',
            'name': 'tools.operationsmanagement/ai-operations-manager',
            'title': 'AI Operations Manager', 'version': __version__,
            'description': 'Read-only English library of operations management methods.',
            'remotes': [{'type': 'streamable-http', 'url': origin + '/mcp'}],
        }
        return JSONResponse({'specVersion': '0.9', 'entries': [{
            'identifier': origin + '/mcp', 'type': 'application/mcp-server-card+json', 'data': card,
        }]}, media_type='application/ai-catalog+json')

    async def home(request: Request):
        result = await invoke('list_publications', {})
        if result['status'] != 'ok': return error(result)
        links = ''.join('<li><a href="/publication/' + escape(p['id']) + '?' + urlencode({'snapshot': result['snapshot']}) + '">' + escape(p['title']) + '</a></li>' for p in result['data']['publications'])
        return page('AI Operations Manager', '<h1>Operations methods library</h1><ul>' + links + '</ul>'
            '<p><a href="/connect">Connect your assistant</a> with this site address. '
            '<a href="/llms.txt">Connection details for agents</a></p>',
            result['snapshot'])

    async def contents(request: Request):
        pub = request.path_params['publication']
        result = await invoke('get_table_of_contents', {'publication': pub, 'expected_snapshot': request.query_params.get('snapshot', '')})
        if result['status'] != 'ok': return error(result)
        links = ''.join('<li><a href="/unit/' + escape(u['id']) + '?' + urlencode({'publication': pub, 'snapshot': result['snapshot']}) + '">' + escape(u['title']) + '</a></li>' for u in result['data']['sections'])
        return page('Contents', '<h1>Contents</h1><ul>' + links + '</ul>', result['snapshot'])

    async def unit(request: Request):
        result = await invoke('read_section', {'publication': request.query_params.get('publication', ''),
            'section': request.path_params['unit'], 'expected_snapshot': request.query_params.get('snapshot', '')})
        if result['status'] != 'ok': return error(result)
        data = result['data']
        return page(data['id'], '<h1>' + escape(data['id']) + '</h1><pre id="canonical-text">' + escape(data['text']) + '</pre><p>Content SHA-256: <code>' + data['content_sha256'] + '</code></p>', result['snapshot'])

    async def search(request: Request):
        args = {'query': request.query_params.get('q', ''), 'limit': 20}
        if 'cursor' in request.query_params: args['cursor'] = request.query_params['cursor']
        result = await invoke('search', args)
        if result['status'] != 'ok': return error(result)
        links = ''.join('<li><a href="/unit/' + escape(u['id']) + '?' + urlencode({'publication': u['citation']['publication'], 'snapshot': result['snapshot']}) + '">' + escape(u['title']) + '</a><p>' + escape(u['snippet']) + '</p></li>' for u in result['data']['results'])
        content = '<h1>Search results</h1>' + ('<ul>' + links + '</ul>' if links else '<p>' + escape(EMPTY_SEARCH) + '</p>')
        cursor = result['data']['next_cursor']
        if cursor: content += '<a href="/search?' + escape(urlencode({'q': args['query'], 'cursor': cursor})) + '">Next page</a>'
        return page('Search', content, result['snapshot'])

    managed_origins = ('https://operationsmanagement.tools', 'https://ai-operations-manager-e6nn.onrender.com')

    async def connect(request):
        result = await invoke('get_corpus_status', {})
        if result['status'] != 'ok': return error(result)
        origin = site_origin(request)
        health_origins = managed_origins if origin in managed_origins else (origin,)
        health_urls = ' and '.join(host + '/healthz' for host in health_origins)
        codex_prompt = (
            f'Connect to AI Operations Manager at {origin}/. If this chat already has a connector for this site, '
            'use it. Otherwise, discover the MCP endpoint from the site and connect using Streamable HTTP '
            'without credentials.\n\n'
            'Call get_corpus_status with no arguments. Show the status, snapshot and unit counts from the tool response.\n\n'
            'If discovery, connection or the tool call times out, use this same environment to send '
            f'an HTTP GET to {health_urls}. For each URL, report the HTTP status or exact network error '
            'and the time with time zone. If the environment blocks a request, report the restriction.'
        )
        claude_prompt = (
            f'Use the AI Operations Manager connector for {origin}/. If it is unavailable in this chat, '
            'show me how to add or enable it using this site address and No sign-in.\n\n'
            'Once connected, call get_corpus_status with no arguments. Show the status, snapshot, '
            'and available and required unit counts from the tool response.\n\n'
            'If I report a timeout during setup or the tool call times out, include the exact error. '
            f'If you can open URLs in this chat, check {health_urls}. '
            'For each URL, report the HTTP status, response or error you can see, and the time with time zone if available. '
            'Identify any URL you could not check.'
        )
        claude_guide = f"""
            <h2 id="claude">Connect from claude.ai</h2>
            <p><strong>On Claude Free, you have one custom connector slot.</strong> When it is in use,
            Claude disables <strong>Add custom connector</strong>. If you decide to replace a connector,
            save its URL and make sure you can sign in again. Removing it interrupts access to any
            synced project files. To switch back after testing, remove AI Operations Manager and
            add the original connector again.</p>
            <ol>
              <li>Sign in to Claude and open <a href="https://claude.ai/plugins">Plugins</a>.
              Choose <strong>Add</strong>, then <strong>Add custom connector</strong>.</li>
              <li>Enter <strong>AI Operations Manager</strong> as the name. Paste
              <code>{escape(origin)}/</code> into <strong>MCP server URL</strong>.
              Select <strong>Continue</strong>.</li>
              <li>Under <strong>Authentication</strong>, select <strong>No sign-in</strong>.
              Claude may already have selected it and marked it <strong>Detected</strong>.
              Leave <strong>Request headers</strong> empty and select <strong>Add</strong>.
              The connector should show <strong>Connected</strong> and list
              <code>get_corpus_status</code> under <strong>Read-only tools</strong>.</li>
              <li>Open a new Claude chat and paste this prompt.
              <pre>{escape(claude_prompt)}</pre>
              If Claude asks for permission, choose <strong>Allow once</strong>.</li>
              <li>Expand the tool activity in the chat and select <strong>Get corpus status</strong>.
              Under <strong>Response</strong>, a successful call returns <code>"status": "ok"</code>,
              a <code>snapshot</code> identifier and the <code>available_units</code> and
              <code>required_units</code> counts under <code>data.completeness</code>.</li>
            </ol>
            <p>If setup stops at <strong>Continue</strong> or <strong>Add</strong>, record the failed step,
            the exact message and the time with time zone. Include the <code>ofid_</code> reference if Claude
            shows one. You can paste these details into the chat with the prompt above.</p>
            <p>The health URLs show whether the website is reachable from the tool that opens them.
            The response to <code>get_corpus_status</code> confirms Claude reached the server through its MCP connector.</p>
            <p><a href="https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp">Claude’s guide to custom connectors</a></p>
        """ if public else ''
        return page('Connect to AI Operations Manager',
            '<h1>Connect your MCP client</h1><p>Paste this site address into your client and choose Streamable HTTP.</p>'
            '<pre>' + escape(origin) + '/</pre>'
            '<p>Authentication: none. The seven tools only read this English methods library. '
            'Your client sends tool arguments, including search terms, to this service. '
            'Do not send client records, personal data or secrets.</p>'
            '<h2 id="codex">Connect from Codex</h2>'
            '<p>Paste this prompt into the Codex chat where you want to use the library.</p>'
            '<pre>' + escape(codex_prompt) + '</pre>' + claude_guide +
            '<h2>Use the library</h2>'
            '<p>Test the connection by asking your client to call <code>get_corpus_status</code> '
            'and <code>list_publications</code>, then read a complete method. '
            'Use each method with the evidence and applicability conditions stated in its text.</p>'
            '<p>No skill installation is required. Ask your assistant: Use AI Operations Manager, read its usage guide, then help with my task.</p>'
            '<p>Call <code>get_corpus_status</code>, then <code>read_section</code> with publication <code>AOM.Library</code>, section <code>OM.G05</code> and the returned <code>expected_snapshot</code>. '
            'Omit reading limits for the complete guide; if a local subset lacks it, report that limit. '
            'The server supplies instructions; whether the client loads and follows them must be checked in that client.</p>'
            '<p>Optional English client skill: <a href="https://github.com/ansea09/ai-operations-manager/blob/main/skills/operations-manager/SKILL.md">Operations Manager</a>. '
            'The optional skill points to the same server guide. Server updates do not replace installed skill files; refresh the client connection if tool descriptions are cached. '
            'For software search entry points, read the <a href="https://github.com/ansea09/ai-operations-manager/blob/main/corpus/en/overview/compose-patterns-through-receiving-results.md#software-search-entry-points">published G04 guide</a>; a local subset may not include it.</p>'
            '<p>The server uses no model API key. Your client model and this hosting service have separate costs.</p>'
            '<details><summary>Explicit MCP endpoint</summary><pre>' + escape(origin) + '/mcp</pre></details>',
            result['snapshot'])

    # The operator notice is a trusted HTML fragment in the reviewed source package.
    # Load it once, independently of the active corpus or its serving disposition.
    if public and public.origin in managed_origins:
        privacy_text = (Path(__file__).resolve().parents[1] / 'docs/privacy.md').read_text(encoding='utf-8')
    else:
        privacy_text = (
            '<h1>Request privacy</h1><p>Browser searches put the query in the URL. MCP clients send tool arguments '
            'to this instance. Use general terms and keep private records and secrets in your own environment.</p>'
            '<p>The application processes requests in memory, disables access logs and keeps aggregate rate counters. '
            'Your client and hosting provider have their own data practices. Ask the operator of this instance '
            'about hosting, log retention and confidential contact.</p>')

    async def privacy(request):
        return page('Request privacy', privacy_text, snapshot=None)

    async def health(request):
        result = await invoke('get_corpus_status', {})
        ready = result['status'] == 'ok'
        return JSONResponse({'ready': ready}, status_code=200 if ready else 503,
                            headers={'Cache-Control': 'no-store'})

    async def status(request):
        result = await invoke('get_corpus_status', {})
        return JSONResponse(result, status_code=200 if result['status'] == 'ok' else 503, headers={'Cache-Control': 'no-store'})

    app = Starlette(routes=[Route('/', home), Route('/llms.txt', agent_guide), Route(catalog_path, ai_catalog),
        Route('/publication/{publication}', contents), Route('/unit/{unit}', unit),
        Route('/search', search), Route('/status', status), Route('/healthz', health),
        Route('/connect', connect), Route('/privacy', privacy), Route('/mcp', Transport(), methods=mcp_methods)], lifespan=lifespan)
    app.state.library = library

    class LocalBoundary:
        def __init__(self, inner): self.inner = inner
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
                if origin and public is None:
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
                if scope.get('path') == '/mcp' and scope.get('method') == 'POST':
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
                        envelope = types.JSONRPCMessage.model_validate(value).root
                        if isinstance(envelope, types.JSONRPCRequest):
                            types.ClientRequest.model_validate(envelope.model_dump(exclude_none=True))
                        elif isinstance(envelope, types.JSONRPCNotification):
                            types.ClientNotification.model_validate(envelope.model_dump(exclude_none=True))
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
                await self.inner(scope, replay, send)
            else:
                await self.inner(scope, receive, send)
    hosts = list(public.hostnames) if public else ['localhost', '127.0.0.1', '[::1]']
    wrapped = LocalBoundary(TrustedHostMiddleware(app, allowed_hosts=hosts))
    if public is not None:
        wrapped = PublicBoundary(wrapped, public)
    wrapped.state = app.state
    wrapped.router = app.router
    return wrapped


def run_http(store, port=8080, *, public_origin=None, additional_origins=(), bind='127.0.0.1'):
    import uvicorn
    if type(port) is not int or not 1 <= port <= 65535:
        raise AOMError('invalid_argument', 'Port is outside the local listening range.')
    from .hosting import PublicHosting
    if bind not in {'127.0.0.1', '0.0.0.0'} or (bind != '127.0.0.1' and public_origin is None):
        raise AOMError('invalid_argument', 'A non-loopback bind requires the explicit public profile.')
    if public_origin is None and additional_origins:
        raise AOMError('invalid_argument', 'Additional origins require the explicit public profile.')
    public = PublicHosting(public_origin, additional_origins=additional_origins) if public_origin is not None else None
    uvicorn.run(create_app(store, public=public), host=bind, port=port, access_log=False,
                log_level='warning', proxy_headers=False, server_header=False, workers=1,
                limit_concurrency=32 if public else None, timeout_keep_alive=5,
                h11_max_incomplete_event_size=16384)


async def run_stdio(store):
    from mcp.server.stdio import stdio_server
    server = make_mcp(Library(Path(store)))
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())
