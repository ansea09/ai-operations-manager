"""Local-only website and official MCP SDK adapters over one shared reader.

Neither internal drafts nor source previews establish hosted-service acceptance. This entry point binds
loopback, rejects foreign Host/Origin values, exposes no administration route,
and does not log query strings. It is a receiving integration, not a public SLA.
"""
from contextlib import asynccontextmanager
from html import escape
import json
from pathlib import Path
from urllib.parse import urlencode

from . import __version__
from .common import AOMError
from .library import Library

DESCRIPTIONS = {
    'get_corpus_status': 'Identify the current edition, source revisions and validation limits.',
    'list_publications': 'List publications available for discovery in this edition.',
    'get_table_of_contents': 'List readable sections in a publication of the expected edition.',
    'search': 'Find candidate entry points. Read full material before using a method.',
    'read_pattern': 'Read exact canonical pattern text; complete reading is the default.',
    'read_section': 'Read exact canonical section text in the expected edition.',
    'backlinks': 'Distinguish authored typed relations from literal text mentions.',
}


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


def make_mcp(library):
    from mcp.server.lowlevel import Server
    import mcp.types as types
    _bound_sdk_diagnostics()
    server = Server('AI Operations Manager', version=__version__,
                    instructions='English operations library. Internal local preview. Search snippets are not complete methods. Read complete bodies and preserve applicability and evidence limits.')
    schema = json.loads((Path(__file__).resolve().parents[1] / 'schemas/application-contract.schema.json').read_text())
    definitions = []
    for branch in schema['$defs']['request']['oneOf']:
        name = branch['properties']['tool']['const']
        definitions.append(types.Tool(name=name, description=DESCRIPTIONS[name],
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
        except AOMError:
            return types.CallToolResult(content=[types.TextContent(type='text', text='Unsupported library operation.')], isError=True)
        return types.CallToolResult(content=[types.TextContent(type='text', text=json.dumps(result, ensure_ascii=False))],
                                    structuredContent=result, isError=result['status'] != 'ok')
    return server


def create_app(store):
    from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
    from mcp.server.transport_security import TransportSecuritySettings
    from starlette.applications import Starlette
    from starlette.requests import Request
    from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse
    from starlette.routing import Route
    from starlette.middleware.trustedhost import TrustedHostMiddleware
    import anyio
    library = Library(Path(store))
    mcp = make_mcp(library)
    manager = StreamableHTTPSessionManager(mcp, stateless=True, json_response=True,
        security_settings=TransportSecuritySettings(allowed_hosts=['127.0.0.1:*', 'localhost:*', '[::1]:*'],
            allowed_origins=['http://127.0.0.1:*', 'http://localhost:*', 'http://[::1]:*']))

    _bound_sdk_diagnostics()

    class Transport:
        async def __call__(self, scope, receive, send):
            await manager.handle_request(scope, receive, send)

    @asynccontextmanager
    async def lifespan(app):
        async with manager.run():
            yield

    def page(title, content, snapshot='unavailable', status=200):
        body = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                '<title>' + escape(title) + '</title><style>body{max-width:72rem;margin:2rem auto;padding:0 1rem;font:17px/1.55 system-ui}pre{white-space:pre-wrap;overflow-wrap:anywhere}input{font:inherit;width:65%}</style>'
                '<body><nav><a href="/">AI Operations Manager</a> · Internal local preview</nav>'
                '<form action="/search"><label>Find a method <input name="q" maxlength="512"></label><button>Search</button></form>'
                '<p>Edition: <code>' + escape(snapshot) + '</code></p>' + content + '</body></html>')
        return HTMLResponse(body, status_code=status, headers={'Cache-Control': 'no-store', 'X-AOM-Snapshot': snapshot,
            'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'", 'X-Content-Type-Options': 'nosniff'})

    async def invoke(tool, args):
        return await anyio.to_thread.run_sync(library.call, {'tool': tool, 'arguments': args})

    def error(result):
        code = result['error']['code']
        status = 409 if code == 'snapshot_mismatch' else 404 if code == 'not_found' else 400 if code == 'invalid_argument' else 503
        return page('Library response', '<p>' + escape(result['error']['message']) + '</p>', result['snapshot'], status)

    async def home(request: Request):
        result = await invoke('list_publications', {})
        if result['status'] != 'ok': return error(result)
        links = ''.join('<li><a href="/publication/' + escape(p['id']) + '?' + urlencode({'snapshot': result['snapshot']}) + '">' + escape(p['title']) + '</a></li>' for p in result['data']['publications'])
        return page('AI Operations Manager', '<h1>Operations methods library</h1><ul>' + links + '</ul>', result['snapshot'])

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
        content = '<h1>Search results</h1>' + ('<ul>' + links + '</ul>' if links else '<p>No matching entry.</p>')
        cursor = result['data']['next_cursor']
        if cursor: content += '<a href="/search?' + escape(urlencode({'q': args['query'], 'cursor': cursor})) + '">Next page</a>'
        return page('Search', content, result['snapshot'])

    async def status(request):
        result = await invoke('get_corpus_status', {})
        return JSONResponse(result, status_code=200 if result['status'] == 'ok' else 503, headers={'Cache-Control': 'no-store'})

    app = Starlette(routes=[Route('/', home), Route('/publication/{publication}', contents), Route('/unit/{unit}', unit),
        Route('/search', search), Route('/status', status), Route('/mcp', Transport(), methods=['GET', 'POST', 'DELETE'])], lifespan=lifespan)
    app.state.library = library

    class LocalBoundary:
        def __init__(self, inner): self.inner = inner
        async def __call__(self, scope, receive, send):
            if scope['type'] == 'http':
                from urllib.parse import urlsplit
                headers = dict(scope.get('headers', []))
                origin = headers.get(b'origin')
                if origin:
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
    wrapped = LocalBoundary(TrustedHostMiddleware(app, allowed_hosts=['localhost', '127.0.0.1', '[::1]']))
    wrapped.state = app.state
    wrapped.router = app.router
    return wrapped


def run_http(store, port=8080):
    import uvicorn
    if type(port) is not int or not 1 <= port <= 65535:
        raise AOMError('invalid_argument', 'Port is outside the local listening range.')
    uvicorn.run(create_app(store), host='127.0.0.1', port=port, access_log=False, log_level='warning')


async def run_stdio(store):
    from mcp.server.stdio import stdio_server
    server = make_mcp(Library(Path(store)))
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())
