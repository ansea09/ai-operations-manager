"""Public ingress tests use synthetic transport requests and published library content."""
from contextlib import asynccontextmanager
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
import asyncio
import importlib.util
import json
import logging
from pathlib import Path
import re
import tempfile
import threading
import unittest
from unittest.mock import patch

from aom.admission import record_disposition
from aom.build import build
from aom.common import AOMError
from aom.hosting import PublicHosting, PublicBoundary, TokenBucket, HEADER_LIMIT, URI_LIMIT, MAX_PUBLIC_ORIGINS
from aom.library import Library
from aom.snapshot import PUBLIC_SCOPE
from aom.store import activate, active_snapshot

ROOT = Path(__file__).resolve().parents[1]
SDK = importlib.util.find_spec('mcp') is not None and importlib.util.find_spec('httpx2') is not None
if SDK:
    import httpx2
    from mcp import Client, ClientSession
    from mcp.client.streamable_http import streamable_http_client
    from aom.server import create_app, run_http


class HostingSettingsTests(unittest.TestCase):
    def test_origin_is_exact_https_authority_without_wildcards_or_credentials(self):
        for origin in ('http://library.example', 'https://*.example', 'https://user@library.example',
                       'https://library.example/', 'https://library.example?q=1', 'https://library.example#x',
                       'https://library.example:0', 'https://library.example:65536', 'https://Library.example',
                       'https://bad..example', 'https://-bad.example', None):
            with self.subTest(origin=origin), self.assertRaises(AOMError):
                PublicHosting(origin)
        self.assertEqual(('library.example', 'library.example:443'), PublicHosting('https://library.example').authorities)
        self.assertEqual(('library.example:8443',), PublicHosting('https://library.example:8443').authorities)

    def test_additional_origins_are_validated_deduplicated_bounded_and_immutable(self):
        aliases = ['https://alias.example', 'https://library.example', 'https://alias.example']
        settings = PublicHosting('https://library.example', additional_origins=aliases)
        aliases.append('https://unconfigured.example')
        self.assertEqual(('https://alias.example',), settings.additional_origins)
        self.assertEqual(('https://library.example', 'https://alias.example'), settings.origins)
        self.assertEqual(('library.example', 'alias.example'), settings.hostnames)
        self.assertEqual(('library.example', 'library.example:443', 'alias.example', 'alias.example:443'), settings.authorities)
        with self.assertRaises(FrozenInstanceError):
            settings.additional_origins = ()
        invalid = ('http://alias.example', 'https://*.example', 'https://user@alias.example',
                   'https://alias.example/', 'https://alias.example?x=1', 'https://Alias.example',
                   'https://alias.example:0', 'https://alias.example:65536', 'https://alias.example:0443',
                   'https://alias..example', 'https://alias.example\n', '', None)
        for origin in invalid:
            with self.subTest(origin=origin), self.assertRaises(AOMError):
                PublicHosting(settings.origin, additional_origins=(origin,))
        for aliases in ('https://alias.example', None, {'https://alias.example'}):
            with self.subTest(aliases=aliases), self.assertRaises(AOMError):
                PublicHosting(settings.origin, additional_origins=aliases)
        aliases = tuple('https://alias' + str(i) + '.example' for i in range(MAX_PUBLIC_ORIGINS))
        self.assertEqual(MAX_PUBLIC_ORIGINS, len(PublicHosting(settings.origin, additional_origins=aliases[:-1]).origins))
        with self.assertRaises(AOMError):
            PublicHosting(settings.origin, additional_origins=aliases)

    def test_origin_lookup_preserves_configured_ports_and_rejects_unknown_authorities(self):
        settings = PublicHosting('https://library.example', additional_origins=(
            'https://library.example:443', 'https://library.example:8443', 'https://alias.example:9443'))
        self.assertEqual(('library.example', 'library.example:443', 'library.example:8443', 'alias.example:9443'), settings.authorities)
        self.assertEqual('https://library.example', settings.origin_for_authority('library.example:443'))
        self.assertEqual('https://library.example:8443', settings.origin_for_authority('library.example:8443'))
        self.assertEqual('https://alias.example:9443', settings.origin_for_authority('alias.example:9443'))
        for authority in ('alias.example', 'alias.example:443', 'library.example:8444', 'evil.example'):
            with self.subTest(authority=authority), self.assertRaises(AOMError):
                settings.origin_for_authority(authority)

    def test_limits_cannot_be_nonfinite_unbounded_or_boolean(self):
        for kwargs in ({'rate_per_second': float('inf')}, {'rate_per_second': True},
                       {'health_rate_per_second': 0}, {'health_burst': True},
                       {'receive_timeout': 0}, {'burst': 0}, {'max_concurrent': 129},
                       {'max_pattern_searches': 0}, {'max_pattern_searches': 129}, {'max_pattern_searches': True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(AOMError):
                PublicHosting('https://library.example', **kwargs)

    def test_bucket_has_bounded_burst_and_monotonic_refill(self):
        clock = [1.0]
        bucket = TokenBucket(2, 2, lambda: clock[0])
        self.assertTrue(bucket.take()); self.assertTrue(bucket.take()); self.assertFalse(bucket.take())
        clock[0] += .5
        self.assertTrue(bucket.take()); self.assertFalse(bucket.take())
        clock[0] -= 1
        self.assertFalse(bucket.take())


@unittest.skipUnless(SDK, 'Install serving dependencies to exercise public HTTP.')
class PublicHTTPTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.store = Path(self.temp.name) / 'store'
        self.public = build(ROOT, ROOT/'selections/public.json', self.store)['snapshot']
        self.internal = build(ROOT/'examples/i1/s1', Path('selection.json'), self.store)['snapshot']
        activate(self.store, self.public, None)
        self.settings = PublicHosting('https://library.example', burst=1000, rate_per_second=1000,
                                      health_rate_per_second=1000, health_burst=1000)
        self.app = create_app(self.store, public=self.settings)

    def web(self, app=None, origin=None, headers=None):
        return httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app or self.app),
                                 base_url=origin or self.settings.origin, headers=headers)

    @asynccontextmanager
    async def session(self):
        async with self.app.router.lifespan_context(self.app):
            async with self.web() as http:
                async with streamable_http_client(self.settings.origin+'/mcp', http_client=http) as (read, write):
                    async with ClientSession(read, write) as client:
                        await client.initialize()
                        yield client

    def payload(self, response):
        self.assertIsNone(response.structured_content)
        return json.loads(response.content[0].text)

    async def test_discover_and_initialize_open_the_same_source(self):
        async with self.app.router.lifespan_context(self.app), self.web() as http:
            reads = []
            for mode, protocol in (('auto', '2026-07-28'), ('legacy', '2025-11-25')):
                transport = streamable_http_client(self.settings.origin + '/mcp', http_client=http)
                async with Client(transport, mode=mode, read_timeout_seconds=5) as client:
                    self.assertEqual(protocol, client.protocol_version)
                    self.assertEqual('AOM Handbook', client.server_info.name)
                    self.assertEqual('AOM Handbook', client.server_info.title)
                    tools = await client.list_tools()
                    self.assertEqual(8, len(tools.tools))
                    self.assertTrue(all(tool.annotations.read_only_hint for tool in tools.tools))
                    handoff = self.payload(await client.call_tool('search', {
                        'query': 'We sent the ticket. Who took over?',
                        'topic': 'software-operations',
                        'kind': 'pattern',
                    }))
                    self.assertEqual(0, handoff['data']['total_matches'])
                    suggestions = handoff['data']['situation_suggestions']
                    self.assertEqual('suggested', suggestions['status'])
                    self.assertEqual('OM.P15', suggestions['candidates'][0]['unit'])
                    result = await client.call_tool('search', {'query': 'We sent the ticket. Who took over?'})
                    self.assertFalse(result.is_error)
                    body = self.payload(result)
                    self.assertEqual(self.public, body['snapshot'])
                    choice = body['data']['situation_suggestions']['candidates'][0]
                    self.assertEqual('OM.P15', choice['unit'])
                    self.assertEqual('pattern', choice['kind'])
                    request = choice['request']
                    reply = await client.call_tool(request['tool'], request['arguments'])
                    reply_body = self.payload(reply)
                    self.assertEqual(self.public, reply_body['snapshot'])
                    self.assertTrue(reply_body['data']['complete'])
                    reads.append(reply_body['data']['text'])
            self.assertEqual(reads[0], reads[1])

    async def test_public_client_reads_exact_body_without_authentication(self):
        selection = json.loads((ROOT/'selections/public.json').read_text())
        unit = next(x for x in selection['units'] if x['metadata']['id']=='OM.P15')
        async with self.session() as client:
            tools = await client.list_tools(); self.assertEqual(8, len(tools.tools))
            result = self.payload(await client.call_tool('read_pattern', {'pattern_id':'OM.P15','expected_snapshot':self.public}))
            self.assertEqual('ok', result['status']); self.assertTrue(result['data']['complete'])
            self.assertEqual((ROOT/unit['path']).read_bytes(), result['data']['text'].encode())
        async with self.web() as web:
            home = await web.get('/'); self.assertIn('Public methods handbook', home.text)
            connection = await web.get('/connect'); self.assertIn('https://library.example/mcp', connection.text)
            self.assertIn('https://library.example/healthz', connection.text)
            self.assertNotIn('ai-operations-manager-e6nn.onrender.com/healthz', connection.text)
            self.assertNotRegex((home.text + connection.text).lower(), r'\b(?:preview|draft\s+(?:edition|library|release|version|site))\b')
            self.assertIn('/skills/operations-manager/SKILL.md', connection.text)
            companion = connection.text.split('<h2 id="fpf-tools">', 1)[1].split('</p>', 1)[0]
            self.assertIn('works on its own', companion)
            self.assertIn('href="https://fpf.tools/connect"', companion)
            codex_verify = connection.text.split('<h2 id="codex">', 1)[1].split('<h2', 1)[0]
            self.assertNotIn('fpf.tools', re.search(r'<pre\b[^>]*>(.*?)</pre>', codex_verify, re.S).group(1))
            self.assertIn('https://github.com/ansea09/ai-operations-manager/blob/main/corpus/en/overview/compose-patterns-through-receiving-results.md', connection.text)
            self.assertNotIn('href="/unit/OM.G04', connection.text)
            self.assertEqual({'ready':True}, (await web.get('/healthz')).json())
            self.assertEqual(200, (await web.get('/privacy')).status_code)

    async def test_both_public_addresses_serve_website_health_and_mcp(self):
        primary = 'https://operationsmanagement.tools'
        alias = 'https://ai-operations-manager-e6nn.onrender.com'
        settings = PublicHosting(primary, additional_origins=(alias,), burst=1000, rate_per_second=1000)
        app = create_app(self.store, public=settings)
        async with app.router.lifespan_context(app):
            for origin in settings.origins:
                with self.subTest(origin=origin):
                    async with self.web(app, origin, {'Origin': origin}) as http:
                        home = await http.get('/'); self.assertEqual(200, home.status_code)
                        self.assertIn('Applied Operations Management Handbook', home.text)
                        connection = await http.get('/connect', headers={
                            'Forwarded': 'host=evil.example;proto=http', 'X-Forwarded-Host': 'evil.example',
                            'X-Forwarded-Proto': 'http'})
                        self.assertEqual(200, connection.status_code)
                        self.assertIn('id="server-address" readonly value="' + origin + '/mcp"', connection.text)
                        codex_section = connection.text.split('<h2 id="codex">', 1)[1].split('<h2', 1)[0]
                        prompt = re.search(r'<pre\b[^>]*>(.*?)</pre>', codex_section, re.S).group(1)
                        self.assertIn('Connect to Applied Operations Management Handbook (AOM) at ' + origin + '/mcp ', prompt)
                        self.assertIn('discover the MCP endpoint', prompt)
                        self.assertIn('get_corpus_status with no arguments', prompt)
                        self.assertIn(primary + '/healthz', prompt)
                        self.assertIn(alias + '/healthz', prompt)
                        claude_section = connection.text.split('<h2 id="claude">', 1)[1].split('<h2', 1)[0]
                        claude_prompt = re.search(r'<pre\b[^>]*>(.*?)</pre>', claude_section, re.S).group(1)
                        self.assertIn('Use the AOM Handbook connector for ' + origin + '/mcp.', claude_prompt)
                        self.assertIn('No sign-in', claude_prompt)
                        self.assertIn('get_corpus_status with no arguments', claude_prompt)
                        self.assertIn(primary + '/healthz', claude_prompt)
                        self.assertIn(alias + '/healthz', claude_prompt)
                        self.assertNotIn('evil.example', connection.text)
                        material = await http.get('/unit/OM.C02', headers={'X-Forwarded-Host': 'evil.example'})
                        self.assertEqual(200, material.status_code)
                        self.assertIn('href="' + primary + '/unit/OM.C02"', material.text)
                        self.assertIn('href="' + primary + '/unit/OM.C02?publication=AOM.Library&amp;snapshot=' +
                                      self.public + '"', material.text)
                        self.assertNotIn('evil.example', material.text)
                        self.assertEqual({'ready': True}, (await http.get('/healthz')).json())
                        self.assertEqual(self.public, (await http.get('/status')).json()['snapshot'])
                        async with streamable_http_client(origin+'/mcp', http_client=http) as (read, write):
                            async with ClientSession(read, write) as client:
                                initialized = await client.initialize()
                                self.assertEqual('0.34.1', initialized.server_info.version)
                                status = self.payload(await client.call_tool('get_corpus_status', {}))
                                self.assertEqual('ok', status['status']); self.assertEqual(self.public, status['snapshot'])
                                result = self.payload(await client.call_tool('read_pattern', {'pattern_id': 'OM.P15', 'expected_snapshot': self.public}))
                                self.assertTrue(result['data']['complete'])

    async def test_mcp_endpoint_probes_on_both_paths(self):
        allowed = {'GET', 'HEAD', 'POST', 'OPTIONS'}
        async with self.web() as http:
            for path in ('/mcp', '/mcp/'):
                with self.subTest(path=path):
                    head = await http.head(path)
                    options = await http.options(path)
                    self.assertEqual(200, head.status_code)
                    self.assertEqual(204, options.status_code)
                    self.assertEqual(allowed, set(options.headers['Allow'].split(', ')))
                    for response in (head, options):
                        self.assertEqual(b'', response.content)
                        self.assertNotIn('Location', response.headers)
                        self.assertNotIn('WWW-Authenticate', response.headers)
                        self.assertNotIn('Access-Control-Allow-Origin', response.headers)
                    for method in ('DELETE', 'PUT'):
                        response = await http.request(method, path)
                        self.assertEqual(405, response.status_code)
                        self.assertEqual(allowed, set(response.headers['Allow'].split(', ')))
                    for method in ('HEAD', 'OPTIONS'):
                        rejected = await http.request(method, path, headers={'Origin': 'https://untrusted.example'})
                        self.assertEqual(403, rejected.status_code)

    async def test_discover_and_connect_with_only_a_domain(self):
        import re
        settings = PublicHosting(self.settings.origin, additional_origins=('https://alias.example:9443',))
        app = create_app(self.store, public=settings)
        async with app.router.lifespan_context(app):
            for origin in settings.origins:
                async with self.web(app, origin, {'X-Forwarded-Host': 'untrusted.example'}) as http:
                    home = await http.get('/')
                    self.assertIn('<h1>Applied Operations Management <em>Handbook</em></h1>', home.text)
                    self.assertIn('Accept', home.headers['vary'])
                    catalog_path = re.fullmatch(r'<([^>]+)>; rel="ai-catalog"', home.headers['link'])[1]
                    self.assertIn(f'rel="ai-catalog" href="{catalog_path}"', home.text)
                    catalog = await http.get(catalog_path)
                    self.assertEqual('application/ai-catalog+json', catalog.headers['content-type'])
                    entry, = catalog.json()['entries']
                    self.assertEqual('application/mcp-server-card+json', entry['type'])
                    inline_png, raster_png, mark = entry['data']['icons']
                    self.assertTrue(inline_png['src'].startswith('data:image/png;base64,'))
                    self.assertLess(len(inline_png['src']), 10240)
                    self.assertEqual('image/png', inline_png['mimeType'])
                    self.assertEqual(['64x64'], inline_png['sizes'])
                    self.assertEqual(origin + '/favicon.png', raster_png['src'])
                    self.assertEqual(raster_png['mimeType'], (await http.get(raster_png['src'])).headers['content-type'])
                    self.assertEqual(origin + '/assets/mark.svg', mark['src'])
                    self.assertEqual(mark['mimeType'], (await http.get(mark['src'])).headers['content-type'])
                    ico_res = await http.get('/favicon.ico')
                    self.assertEqual(200, ico_res.status_code)
                    self.assertEqual('image/x-icon', ico_res.headers['content-type'])
                    self.assertEqual(b'\x00\x00\x01\x00\x02\x00', ico_res.content[:6])
                    self.assertEqual('cross-origin', ico_res.headers.get('cross-origin-resource-policy'))
                    self.assertEqual(200, (await http.get('/apple-touch-icon.png')).status_code)
                    self.assertEqual(200, (await http.get('/robots.txt')).status_code)
                    remote, = entry['data']['remotes']
                    self.assertEqual({'type': 'streamable-http', 'url': origin + '/mcp'}, remote)
                    guide = await http.get('/llms.txt')
                    self.assertIn(remote['url'], guide.text)
                    for url in (origin + '/', remote['url']):
                        async with streamable_http_client(url, http_client=http) as (read, write):
                            async with ClientSession(read, write) as client:
                                initialized = await client.initialize()
                                self.assertEqual(initialized.server_info.version, entry['data']['version'])
                                srv_inline, srv_png, srv_svg = initialized.server_info.icons
                                self.assertTrue(srv_inline.src.startswith('data:image/png;base64,'))
                                self.assertEqual(settings.origin + '/favicon.png', srv_png.src)
                                self.assertEqual(settings.origin + '/assets/mark.svg', srv_svg.src)
                                result = self.payload(await client.call_tool('get_corpus_status', {}))
                                self.assertEqual('ok', result['status'])
                                self.assertEqual(self.public, result['snapshot'])

    async def test_root_keeps_reading_and_transport_boundaries(self):
        async with self.web() as http:
            for accept, media in (
                ('*/*', 'text/html'), ('text/html,text/event-stream', 'text/html'),
                ('text/event-stream;q=0', 'text/html'), ('text/event-stream', 'text/event-stream'),
                ('text/html;q=0.1, text/event-stream;q=0.8', 'text/event-stream'),
            ):
                with self.subTest(accept=accept):
                    response = await http.head('/', headers={'Accept': accept})
                    self.assertEqual(200, response.status_code)
                    self.assertIn(media, response.headers['content-type'])
                    self.assertIn('Accept', response.headers['vary'])
            self.assertEqual(204, (await http.options('/')).status_code)
            invalid = await http.post('/', json={'private': 'invalid envelope'})
            self.assertEqual(400, invalid.status_code)
            self.assertEqual(-32600, invalid.json()['error']['code'])
            self.assertEqual(403, (await http.post('/', headers={'Origin': 'https://untrusted.example'})).status_code)
            self.assertEqual(413, (await http.post('/', content=b'x'*65537)).status_code)

    async def test_mcp_trailing_slash_validates_and_serves_rpc_without_redirect(self):
        async with self.app.router.lifespan_context(self.app):
            async with self.web() as http:
                # A client following redirects could hide a downgrade behind a TLS proxy.
                self.assertFalse(http.follow_redirects)
                invalid = await http.post('/mcp/', json={'private': 'invalid envelope'})
                self.assertEqual(400, invalid.status_code)
                self.assertEqual(-32600, invalid.json()['error']['code'])
                async with streamable_http_client(self.settings.origin + '/mcp/', http_client=http) as (read, write):
                    async with ClientSession(read, write) as client:
                        await client.initialize()
                        result = self.payload(await client.call_tool('get_corpus_status', {}))
                        self.assertEqual('ok', result['status'])
                        self.assertEqual(self.public, result['snapshot'])

    async def test_publication_policy_receipt_is_read_only_and_not_cached_by_clients(self):
        path = '/ops/publication-policy'
        receipt = {'revision': 2, 'sha256': 'a' * 64}
        async with self.web() as web:
            with patch('aom.release_policy.policy_receipt', return_value=receipt) as read:
                response = await web.get(path)
                self.assertEqual(404, response.status_code)
                self.assertEqual('no-store', response.headers['Cache-Control'])
                (self.store / '.release-policy').touch()
                for method, target, data, expected in (
                    ('GET', path + '?snapshot=example', None, 400),
                    ('GET', path, b'unexpected body', 400),
                    ('POST', path, None, 405),
                ):
                    with self.subTest(method=method, target=target):
                        response = await web.request(method, target, content=data)
                        self.assertEqual(expected, response.status_code)
                        self.assertEqual('no-store', response.headers['Cache-Control'])
                read.assert_not_called()
                response = await web.get(path)
                self.assertEqual(200, response.status_code)
                self.assertEqual(receipt, response.json())
                self.assertEqual('no-store', response.headers['Cache-Control'])
                read.assert_called_once_with()
                read.side_effect = AOMError('unavailable', 'Upstream details')
                response = await web.get(path)
                self.assertEqual(503, response.status_code)
                self.assertEqual(b'', response.content)
                self.assertEqual('no-store', response.headers['Cache-Control'])

    async def test_release_health_checks_the_exact_edition_and_detects_warm_data_loss(self):
        release = create_app(self.store, public=self.settings, ready_snapshot=self.public)
        wrong = create_app(self.store, public=self.settings, ready_snapshot='0' * 64)
        async with self.web(wrong) as web:
            self.assertEqual(503, (await web.get('/healthz')).status_code)
        async with self.web(release) as web:
            self.assertEqual({'ready': True}, (await web.get('/healthz')).json())
            _, directory = active_snapshot(self.store)
            for path in (directory / 'index.sqlite', directory / 'content' / 'OM.G05.md'):
                with self.subTest(path=path.name):
                    original = path.read_bytes()
                    path.write_bytes(b'corrupt')
                    self.assertEqual(200, (await web.get('/status')).status_code)
                    response = await web.get('/healthz')
                    self.assertEqual(503, response.status_code)
                    self.assertEqual({'ready': False}, response.json())
                    path.write_bytes(original)
                    self.assertEqual(200, (await web.get('/healthz')).status_code)
            (self.store / 'current.json').unlink()
            self.assertEqual(503, (await web.get('/healthz')).status_code)

    async def test_release_health_rejects_wrong_search_hits_and_partial_or_altered_text(self):
        release = create_app(self.store, public=self.settings, ready_snapshot=self.public)
        library = release.state.library
        original = library._call

        def changed(request):
            result = original(request)
            if request['tool'] == tool:
                result['data'].update(overrides)
            return result

        cases = [('search', {'results': []}), ('search', {'results': [{'id': 'OM.P15'}]}),
                 ('read_section', {'complete': False}), ('read_section', {'offset': 1}),
                 ('read_section', {'text': 'wrong', 'total_characters': 5})]
        async with self.web(release) as web:
            for tool, overrides in cases:
                with self.subTest(tool=tool, overrides=overrides), patch.object(library, '_call', side_effect=changed):
                    self.assertEqual(503, (await web.get('/healthz')).status_code)
            with patch.object(library, '_call', wraps=original) as calls:
                self.assertEqual(200, (await web.get('/healthz')).status_code)
            by_tool = {item.args[0]['tool']: item.args[0]['arguments'] for item in calls.call_args_list}
            self.assertEqual({'query': 'Using AOM Handbook', 'limit': 1,
                              'expected_snapshot': self.public}, by_tool['search'])
            self.assertEqual({'publication': 'AOM.Library', 'section': 'OM.G05',
                              'expected_snapshot': self.public}, by_tool['read_section'])

    async def test_release_health_respects_withdrawal_and_full_unavailability(self):
        release = create_app(self.store, public=self.settings, ready_snapshot=self.public)
        args = {'publication': 'AOM.Library', 'snapshot': self.public}
        async with self.web(release) as web:
            self.assertEqual(200, (await web.get('/healthz')).status_code)
            record_disposition(self.store, self.public, 'withdrawn_from_discovery',
                               reason='Withdraw discovery', decision_ref='test', expected_revision=0)
            self.assertEqual(503, (await web.get('/search', params={'q': 'queue'})).status_code)
            self.assertEqual(503, (await web.get('/unit/OM.G05')).status_code)
            pinned = await web.get('/unit/OM.G05', params=args)
            self.assertEqual(200, pinned.status_code)
            self.assertIn('Cite this edition', pinned.text)
            self.assertNotIn('Share current material', pinned.text)
            wrong_kind = release.state.library.call({'tool': 'read_pattern', 'arguments': {
                'pattern_id': 'OM.C02', 'expected_snapshot': self.public}})
            self.assertEqual('not_found', wrong_kind['error']['code'])
            self.assertNotIn('recovery', wrong_kind['error'])
            self.assertNotIn('next_request', wrong_kind['error'])
            for partial in ({'publication': args['publication']}, {'snapshot': self.public}, {'snapshot': 'stale'}):
                with self.subTest(partial=partial):
                    hidden = await web.get('/unit/OM.G05', params=partial)
                    self.assertEqual(503, hidden.status_code)
                    self.assertNotIn('id="canonical-text"', hidden.text)
            self.assertEqual(200, (await web.get('/healthz')).status_code)
            record_disposition(self.store, self.public, 'unavailable',
                               reason='Withdraw all reads', decision_ref='test', expected_revision=1)
            self.assertEqual(503, (await web.get('/unit/OM.G05', params=args)).status_code)
            self.assertEqual(503, (await web.get('/unit/OM.G05')).status_code)
            self.assertEqual(503, (await web.get('/healthz')).status_code)

    async def test_stale_unit_links_respect_publication_disposition_and_scope(self):
        stale = {'publication': 'AOM.Library', 'snapshot': '0' * 64}
        async with self.web() as web:
            for revision, disposition, code in (
                (0, 'withdrawn_from_discovery', 409), (1, 'unavailable', 503)
            ):
                record_disposition(self.store, self.public, disposition, reason='Acceptance check',
                                   decision_ref='test', expected_revision=revision)
                response = await web.get('/unit/OM.G05', params=stale)
                self.assertEqual(code, response.status_code)
                self.assertNotIn('href="/unit/', response.text)
            activate(self.store, self.internal, self.public)
            response = await web.get('/unit/OM.G05', params=stale)
            self.assertEqual(503, response.status_code)
            self.assertNotIn('href="/unit/', response.text)
            self.assertNotIn(self.internal, response.text)

    async def test_archived_selection_resolves_the_same_original_lines_on_html_and_mcp(self):
        old = 'e6cd3de81b68a70c8bf3881f3d2a12bef5f4fb63cef4c0b54b7c11e6ddd3c562'
        commit = 'ae45bac3fd2238861a081f5c7c20fddfcb8bfdce'
        digest = 'cb821dde96bbb8332fd4a79381c68c272085075282155ea941f3ebcd1c757208'
        base = f'https://github.com/ansea09/ai-operations-manager/blob/{commit}/'
        guide = base + 'corpus/en/overview/using-ai-operations-manager.md'
        section, through = 'OM.G05:ask-the-author', 'OM.G05:choose-the-operating-profile'
        target = guide + '?plain=1#L59-L76'
        publication = 'AOM.Library'
        args = {'section': section, 'through': through, 'publication': publication, 'expected_snapshot': old}
        params = {'snapshot': old, 'through': through, 'publication': publication}
        permit = {'disposition': 'available', 'replacement': None}
        policy = {'editions': {self.public: permit, old: permit}, 'revision': 1}
        (self.store / '.release-policy').touch()
        with patch('aom.release_policy._current', return_value=policy):
            async with self.web() as web, self.session() as client:
                page = await web.get('/unit/' + section, params=params)
                self.assertEqual(409, page.status_code)
                self.assertIn(f'href="{target}"', page.text)
                self.assertIn(digest, page.text)
                self.assertIn('Open the current edition', page.text)
                reply = await client.call_tool('read_section', args)
                self.assertTrue(reply.is_error)
                self.assertIsNone(reply.structured_content)
                self.assertEqual(1, len(reply.content))
                reply_body = json.loads(reply.content[0].text)
                self.assertEqual('snapshot_mismatch', reply_body['error']['code'])
                self.assertIn(target, reply_body['client_guidance'])
                self.assertIn(digest, reply_body['client_guidance'])
                pattern = await client.call_tool('read_pattern', {'pattern_id': 'OM.P02', 'expected_snapshot': old})
                self.assertEqual(1, len(pattern.content))
                self.assertIn(base + 'corpus/en/patterns/OM.P02-', json.loads(pattern.content[0].text)['client_guidance'])
                withdrawn = await client.call_tool('read_pattern', {'pattern_id': 'OM.P12', 'expected_snapshot': old})
                self.assertEqual(1, len(withdrawn.content))
                self.assertNotIn('/blob/', json.loads(withdrawn.content[0].text)['client_guidance'])
                page = await web.get('/unit/OM.P12', params={'snapshot': old, 'publication': publication})
                self.assertEqual(409, page.status_code)
                self.assertNotIn('Open the cited edition', page.text)
                for change in ({'publication': 'Other'}, {'section': 'OM.G05:missing'},
                               {'section': through, 'through': section}, {'section': 'OM.G05'},
                               {'through': 'OM.P12:use'}, {'expected_snapshot': '0' * 64}):
                    with self.subTest(change=change):
                        mismatch = await client.call_tool('read_section', {**args, **change})
                        self.assertEqual(1, len(mismatch.content))
                        self.assertNotIn('/blob/', json.loads(mismatch.content[0].text).get('client_guidance', ''))
                wrong_kind = await client.call_tool('read_pattern', {'pattern_id': 'OM.G05', 'expected_snapshot': old})
                self.assertEqual(1, len(wrong_kind.content))
                self.assertNotIn('/blob/', json.loads(wrong_kind.content[0].text).get('client_guidance', ''))

    async def test_historical_links_require_permission_for_that_edition(self):
        old = 'e6cd3de81b68a70c8bf3881f3d2a12bef5f4fb63cef4c0b54b7c11e6ddd3c562'
        params = {'snapshot': old, 'publication': 'AOM.Library'}
        args = {'expected_snapshot': old, 'section': 'OM.G05', 'publication': 'AOM.Library'}
        permitted = {'disposition': 'available', 'replacement': None}
        policy = {'editions': {self.public: permitted}, 'revision': 1}
        async with self.web() as web, self.session() as client:
            # The permissive default for local active snapshots cannot admit an archive.
            self.assertNotIn('Open the cited edition', (await web.get('/unit/OM.G05', params=params)).text)
            (self.store / '.release-policy').touch()
            with patch('aom.release_policy._current', return_value=policy):
                for disposition, offers_link in ((None, False), ('withdrawn_from_discovery', True),
                                                 ('unavailable', False)):
                    with self.subTest(disposition=disposition):
                        if disposition:
                            policy['editions'][old] = {'disposition': disposition, 'replacement': None}
                        response = await web.get('/unit/OM.G05', params=params)
                        self.assertEqual(409, response.status_code)
                        self.assertEqual(offers_link, 'Open the cited edition' in response.text)
                        reply = await client.call_tool('read_section', args)
                        self.assertEqual(1, len(reply.content))
                        self.assertEqual(offers_link, '/blob/' in json.loads(reply.content[0].text).get('client_guidance', ''))
                policy['editions'][old] = permitted
                policy['editions'][self.public] = {'disposition': 'unavailable', 'replacement': None}
                response = await web.get('/unit/OM.G05', params=params)
                self.assertEqual(503, response.status_code)
                self.assertNotIn('Open the cited edition', response.text)

    async def test_publisher_footer_links_author_sources_and_current_edition_from_reading_pages(self):
        origin = 'https://operationsmanagement.tools'
        app = create_app(self.store, public=PublicHosting(origin, burst=1000, rate_per_second=1000))
        async with self.web(app, origin) as web:
            status = (await web.get('/status')).json()
            data = status['data']
            built = datetime.fromisoformat(data['built_at']).astimezone(timezone.utc)
            params = {'snapshot': self.public, 'publication': 'AOM.Library'}
            for path in ('/', '/introduction', '/publication/AOM.Library', '/unit/OM.G04', '/search?q=handoff',
                         '/about', '/editions', '/connect', '/privacy'):
                with self.subTest(path=path):
                    response = await web.get(path, params=params if path.startswith(('/unit/', '/publication/')) else None)
                    self.assertEqual(200, response.status_code)
                    footer = response.text.split('<footer', 1)[1].split('</footer>', 1)[0]
                    self.assertIn('href="https://www.linkedin.com/in/anna-lubenchenko-8b79b9151/">Anna Lubenchenko</a>', footer)
                    for href in ('/about', '/privacy', '/editions', 'https://github.com/ansea09/ai-operations-manager',
                                 'https://github.com/ansea09/ai-operations-manager/blob/main/LICENSING.md'):
                        self.assertIn('href="' + href + '"', footer)
                    self.assertIn(f'{built:%Y-%m-%d %H:%M:%S} UTC</time>', footer)
                    self.assertIn(f'{data["completeness"]["available_units"]} materials', footer)
            about = await web.get('/about')
            self.assertIn('id="author"', about.text)
            self.assertIn('ai-operations-manager/issues', about.text)
            editions = await web.get('/editions')
            self.assertIn(data['source_revisions'][0]['revision'], editions.text)
            self.assertIn('href="/status"', editions.text)
            # A publication switch between the page read and the footer lookup must not mix editions.
            read = app.state.library.call
            def change_edition(request):
                if request['tool'] == 'get_corpus_status':
                    return {**status, 'snapshot': 'a' * 64}
                return read(request)
            with patch.object(app.state.library, 'call', side_effect=change_edition):
                page = await web.get('/unit/OM.G04', params=params)
            self.assertEqual(self.public, page.headers['X-AOM-Snapshot'])
            self.assertIn('Edition details are temporarily unavailable.', page.text)
            self.assertNotIn('Snapshot created', page.text)

    async def test_privacy_is_available_during_corpus_failure_and_scoped_to_operator(self):
        primary = 'https://operationsmanagement.tools'
        alias = 'https://ai-operations-manager-e6nn.onrender.com'
        settings = PublicHosting(primary, additional_origins=(alias,))
        managed = create_app(self.store, public=settings)
        notice = (ROOT / 'docs/privacy.md').read_text(encoding='utf-8')
        activate(self.store, self.internal, self.public)
        for origin in settings.origins:
            async with self.web(managed, origin) as web:
                self.assertEqual(503, (await web.get('/healthz')).status_code)
                response = await web.get('/privacy')
                self.assertEqual(200, response.status_code)
                self.assertIn(notice, response.text)
                self.assertIn('ai-operations-manager/issues', response.text)
                self.assertNotIn('X-AOM-Snapshot', response.headers)
                self.assertNotIn(self.internal, response.text)
                self.assertIn('rel="author"', response.text)
                self.assertNotIn('Snapshot created', response.text)
                self.assertEqual(503, (await web.get('/editions')).status_code)
                self.assertEqual('no-store', response.headers['Cache-Control'])
                self.assertEqual(403, (await web.get('/privacy', headers={'Origin':'https://unknown.example'})).status_code)
                with patch.object(managed.state.library, 'call', side_effect=RuntimeError('unavailable')):
                    notice_only = await web.get('/privacy')
                self.assertEqual(200, notice_only.status_code)
                self.assertIn('Edition details are temporarily unavailable.', notice_only.text)
        async with self.web(headers={'X-Forwarded-Host':'operationsmanagement.tools'}) as web:
            response = await web.get('/privacy')
            self.assertEqual(200, response.status_code)
            self.assertIn('operator of this instance', response.text)
            self.assertNotIn('Render hosts the public library', response.text)
            self.assertNotIn('rel="author"', response.text)

    async def test_dual_origins_reject_spoofed_hosts_and_origins_for_health_and_mcp(self):
        settings = PublicHosting(self.settings.origin, additional_origins=('https://alias.example',), health_burst=4)
        app = create_app(self.store, public=settings)
        cases = [([('Host', 'evil.example'), ('X-Forwarded-Host', 'alias.example')], 400),
                 ([('Host', 'evil.example'), ('Forwarded', 'host=alias.example;proto=https')], 400),
                 ([('Host', 'alias.example.evil.example')], 400),
                 ([('Host', 'www.alias.example')], 400),
                 ([('Host', 'alias.example:8443')], 400),
                 ([('Host', 'alias.example'), ('Host', 'library.example')], 400),
                 ([('Origin', 'https://evil.example')], 403),
                 ([('Origin', 'https://alias.example.evil.example')], 403),
                 ([('Origin', 'https://alias.example:8443')], 403),
                 ([('Origin', 'https://alias.example/')], 403),
                 ([('Origin', 'null')], 403),
                 ([('Origin', settings.origin), ('Origin', 'https://alias.example')], 403)]
        async with self.web(app, 'https://alias.example') as http:
            for headers, expected in cases:
                for path in ('/healthz', '/mcp'):
                    with self.subTest(headers=headers, path=path):
                        self.assertEqual(expected, (await http.get(path, headers=headers)).status_code)
            for origin in settings.origins:
                self.assertEqual(200, (await http.get('/healthz', headers={'Origin': origin})).status_code)
            self.assertEqual(200, (await http.get('/healthz')).status_code)
            self.assertEqual(200, (await http.get('/healthz', headers={'Host': 'alias.example:443'})).status_code)

    async def test_nondefault_ports_remain_isolated_for_website_health_and_mcp(self):
        settings = PublicHosting('https://library.example:8443', additional_origins=('https://alias.example:9443',))
        app = create_app(self.store, public=settings)
        async with app.router.lifespan_context(app):
            for origin in settings.origins:
                async with self.web(app, origin, {'Origin': origin}) as http:
                    connection = await http.get('/connect')
                    self.assertIn('id="server-address" readonly value="' + origin + '/mcp"', connection.text)
                    self.assertEqual(200, (await http.get('/healthz')).status_code)
                    async with streamable_http_client(origin+'/mcp', http_client=http) as (read, write):
                        async with ClientSession(read, write) as client:
                            await client.initialize()
                            self.assertEqual('ok', self.payload(await client.call_tool('get_corpus_status', {}))['status'])
                    for authority in ('library.example', 'library.example:443', 'alias.example', 'alias.example:443',
                                      'library.example:9443', 'alias.example:8443'):
                        with self.subTest(authority=authority):
                            self.assertEqual(400, (await http.get('/healthz', headers={'Host': authority})).status_code)
                    self.assertEqual(403, (await http.get('/healthz', headers={'Origin': 'https://alias.example'})).status_code)

    async def test_internal_promotion_blocks_all_public_reading_routes_and_tools(self):
        async with self.session() as client:
            activate(self.store, self.internal, self.public)
            result = self.payload(await client.call_tool('get_corpus_status', {}))
            self.assertEqual('unavailable', result['error']['code']); self.assertEqual('unavailable', result['snapshot'])
            self.assertNotIn('FIX.', json.dumps(result))
            async with self.web() as web:
                for path in ('/', '/introduction', '/search?q=queue', '/unit/OM.C02',
                             '/unit/FIX.P01?publication=FIX.LIBRARY', '/status', '/healthz', '/connect'):
                    with self.subTest(path=path):
                        response = await web.get(path); self.assertEqual(503, response.status_code)
                        self.assertNotIn(self.internal, response.text)
            activate(self.store, self.public, self.internal, rollback=True)
            result = self.payload(await client.call_tool('get_corpus_status', {}))
            self.assertEqual('ok', result['status'])

    async def test_admission_and_read_use_one_resolved_snapshot(self):
        library = Library(self.store, required_scope=PUBLIC_SCOPE)
        original = library._handle
        def resolving_then_switching(snapshot, directory):
            handle = original(snapshot, directory)
            activate(self.store, self.internal, self.public)
            return handle
        with patch.object(library, '_handle', side_effect=resolving_then_switching):
            result = library.call({'tool':'list_publications','arguments':{}})
        self.assertEqual('ok', result['status']); self.assertEqual(self.public, result['snapshot'])
        self.assertNotIn('FIX.', json.dumps(result))
        rejected = library.call({'tool':'list_publications','arguments':{}})
        self.assertEqual('unavailable', rejected['snapshot']); self.assertEqual('error', rejected['status'])

    async def test_host_origin_duplicates_and_forwarded_values_cannot_bypass_boundary(self):
        cases = [([('Host','evil.example')],400),
                 ([('Host','evil.example'),('X-Forwarded-Host','library.example')],400),
                 ([('Host','library.example'),('Host','evil.example')],400),
                 ([('Origin','https://evil.example')],403),
                 ([('Origin','https://library.example/extra')],403),
                 ([('Origin','https://user@library.example')],403),
                 ([('Origin','null')],403),
                 ([('Origin','https://library.example'),('Origin','https://evil.example')],403)]
        async with self.web() as web:
            for headers, status in cases:
                with self.subTest(headers=headers):
                    self.assertEqual(status, (await web.get('/healthz', headers=headers)).status_code)
            self.assertEqual(200, (await web.get('/healthz', headers={'Origin':self.settings.origin})).status_code)
            self.assertEqual(200, (await web.get('/healthz')).status_code)

    async def test_body_header_and_uri_limits_and_admin_absence(self):
        async with self.web() as web:
            self.assertEqual(413, (await web.post('/mcp', content=b'x'*65537)).status_code)
            self.assertEqual(431, (await web.get('/', headers={'X-Large':'x'*HEADER_LIMIT})).status_code)
            self.assertEqual(414, (await web.get('/search?q='+'x'*URI_LIMIT)).status_code)
            for path in ('/activate','/rollback','/disposition','/admin'):
                with self.subTest(path=path):self.assertEqual(404,(await web.post(path,json={})).status_code)

    async def test_reader_and_health_rate_limits_are_independent_across_public_hosts(self):
        alias = 'https://alias.example'
        settings = PublicHosting(self.settings.origin, additional_origins=(alias,),
                                 burst=1, rate_per_second=.001, health_burst=1, health_rate_per_second=.001)
        app = create_app(self.store, public=settings, ready_snapshot=self.public)
        async with self.web(app) as web:
            self.assertEqual(200, (await web.get('/status')).status_code)
            self.assertEqual(429, (await web.get(alias + '/status')).status_code)
            self.assertEqual(429, (await web.post('/healthz')).status_code)
            self.assertEqual({'ready': True}, (await web.get('/healthz')).json())
            response = await web.head(alias + '/healthz')
            self.assertEqual(429, response.status_code)
            self.assertEqual('1', response.headers['Retry-After'])

    async def test_health_checks_edition_with_reader_and_thread_capacity_occupied(self):
        import anyio

        settings = PublicHosting(self.settings.origin, max_concurrent=1, health_burst=20)
        app = create_app(self.store, public=settings, ready_snapshot=self.public)
        library = app.state.library
        original = library._call
        entered, release = threading.Event(), threading.Event()

        def hold_first_reader(request):
            if not entered.is_set():
                entered.set()
                if not release.wait(10):
                    raise TimeoutError('Reader was not released.')
            return original(request)

        threads = anyio.to_thread.current_default_thread_limiter()
        previous_limit = threads.total_tokens
        threads.total_tokens = 1
        self.addCleanup(setattr, threads, 'total_tokens', previous_limit)
        async with self.web(app) as web:
            async def check(ready):
                response = await asyncio.wait_for(web.get('/healthz'), 3)
                self.assertEqual(200 if ready else 503, response.status_code)
                self.assertEqual({'ready': ready}, response.json())

            with patch.object(library, '_call', side_effect=hold_first_reader):
                reader = asyncio.create_task(web.get('/status'))
                try:
                    self.assertTrue(await asyncio.to_thread(entered.wait, 3))
                    self.assertEqual(503, (await web.get('/status')).status_code)
                    await check(True)
                    _, directory = active_snapshot(self.store)
                    for path in (directory / 'index.sqlite', directory / 'content' / 'OM.G05.md',
                                 directory / 'content' / 'OM.G14.md'):
                        with self.subTest(path=path.name):
                            data = path.read_bytes()
                            try:
                                path.write_bytes(b'corrupt')
                                await check(False)
                            finally:
                                path.write_bytes(data)
                            await check(True)
                    record_disposition(self.store, self.public, 'unavailable', reason='Withdraw reading',
                                       decision_ref='test', expected_revision=0)
                    await check(False)
                    record_disposition(self.store, self.public, 'available', reason='Restore reading',
                                       decision_ref='test', expected_revision=1)
                    await check(True)
                finally:
                    release.set()
                    self.assertEqual(200, (await reader).status_code)

    async def test_only_one_health_check_runs_while_readers_keep_their_slots(self):
        app = create_app(self.store, public=PublicHosting(self.settings.origin, max_concurrent=1, health_burst=5),
                         ready_snapshot=self.public)
        library = app.state.library
        original = library._check_ready
        entered, release = threading.Event(), threading.Event()

        def hold_check(snapshot):
            entered.set()
            if not release.wait(10):
                raise TimeoutError('Health check was not released.')
            return original(snapshot)

        async with self.web(app) as web:
            with patch.object(library, '_check_ready', side_effect=hold_check):
                first = asyncio.create_task(web.get('/healthz'))
                try:
                    self.assertTrue(await asyncio.to_thread(entered.wait, 3))
                    response = await web.head('/healthz')
                    self.assertEqual(503, response.status_code)
                    self.assertEqual('1', response.headers['Retry-After'])
                    self.assertEqual(200, (await web.get('/status')).status_code)
                    self.assertFalse(library.ready(self.public))
                finally:
                    release.set()
                    self.assertEqual(200, (await first).status_code)
            self.assertEqual(200, (await web.get('/healthz')).status_code)

    async def test_slow_body_times_out_and_releases_slot(self):
        app = create_app(self.store, public=PublicHosting(self.settings.origin, receive_timeout=.01))
        async def slow():
            await asyncio.sleep(.05)
            yield b'{}'
        async with self.web(app) as web:
            self.assertEqual(408,(await web.post('/mcp',content=slow())).status_code)
            self.assertEqual(200,(await web.get('/healthz')).status_code)
        self.assertEqual(0,app.active)

    async def test_pattern_search_leaves_eight_places_for_reading_and_exact_lookups(self):
        alias = 'https://alias.example'
        settings = PublicHosting(self.settings.origin, additional_origins=(alias,))
        self.assertEqual((24, 16), (settings.max_concurrent, settings.max_pattern_searches))
        app = create_app(self.store, public=settings, ready_snapshot=self.public)
        library = app.state.library
        question = 'We sent the ticket. Who took over?'
        read_args = {'publication': 'AOM.Library', 'section': 'OM.G09'}
        original = library._dispatch
        ready = {key: threading.Event() for key in ('search', 'read_section')}
        resume = threading.Event()
        lock = threading.Lock()
        counts = {'search': 0, 'read_section': 0}

        def hold(tool, args, *rest):
            if ((tool == 'search' and args['query'] == question) or
                    (tool == 'read_section' and args['section'] == 'OM.G09')):
                with lock:
                    counts[tool] += 1
                    if counts[tool] == {'search': 16, 'read_section': 8}[tool]:
                        ready[tool].set()
                if not resume.wait(15):
                    raise TimeoutError('The test did not release the group.')
            return original(tool, args, *rest)

        async with app.router.lifespan_context(app), self.web(app) as web:
            async def mcp(name, args, url='/mcp'):
                return await web.post(url, headers={'Accept': 'application/json, text/event-stream',
                                                    'MCP-Protocol-Version': '2025-11-25'},
                    json={'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {
                        'name': name, 'arguments': dict(args, expected_snapshot=self.public)}})

            def data(response):
                self.assertEqual(200, response.status_code)
                rpc_result = response.json()['result']
                self.assertNotIn('structuredContent', rpc_result)
                body = json.loads(rpc_result['content'][0]['text'])
                self.assertEqual(('ok', self.public), (body['status'], body['snapshot']))
                return body['data']

            first_page = data(await mcp('search', {'query': 'work', 'limit': 1}))
            cursor = first_page['next_cursor']
            self.assertTrue(cursor)
            jobs = []
            with patch.object(library, '_dispatch', side_effect=hold):
                try:
                    # A browser search and all HTTP aliases use the same limit.
                    jobs.append(asyncio.create_task(web.get('/search', params={'q': question})))
                    for i in range(15):
                        jobs.append(asyncio.create_task(mcp('search', {'query': question},
                                                            ('/', '/mcp/', alias + '/mcp')[i % 3])))
                    self.assertTrue(await asyncio.to_thread(ready['search'].wait, 5))
                    for url in ('/', '/mcp', alias + '/mcp/'):
                        response = await mcp('search', {'query': 'PRIVATE_EXTRA_QUESTION', 'kind': 'pattern'}, url)
                        self.assertEqual(503, response.status_code)
                        self.assertEqual('1', response.headers['Retry-After'])
                        self.assertEqual('no-store', response.headers['Cache-Control'])
                        self.assertIn('Pattern search is busy', response.text)
                        self.assertNotIn('PRIVATE_EXTRA_QUESTION', response.text)
                    response = await web.get(alias + '/search', params={'q': question})
                    self.assertEqual(503, response.status_code)
                    for query in ('OM.P11', 'Verify Acceptance and Closure'):
                        result = data(await mcp('search', {'query': query}))
                        self.assertEqual('OM.P11', result['results'][0]['id'])
                        self.assertNotIn('situation_suggestions', result)
                    self.assertEqual(200, (await web.get('/search', params={'q': 'OM.P11'})).status_code)
                    self.assertTrue(data(await mcp('search', {'query': 'work', 'limit': 1, 'cursor': cursor}))['results'])
                    for i in range(8):
                        jobs.append(asyncio.create_task(mcp('read_section', read_args)))
                    self.assertTrue(await asyncio.to_thread(ready['read_section'].wait, 5))
                    self.assertEqual(24, app.active)
                    self.assertEqual(503, (await web.get('/status')).status_code)
                    self.assertEqual({'ready': True}, (await web.get(alias + '/healthz')).json())
                finally:
                    resume.set()
                    results = await asyncio.gather(*jobs)
            self.assertEqual(200, results[0].status_code)
            for result in results[1:16]:
                self.assertEqual('OM.P15', data(result)['situation_suggestions']['candidates'][0]['unit'])
            text = (self.store / 'snapshots' / self.public / 'content/OM.G09.md').read_bytes()
            for result in results[16:]:
                material = data(result)
                self.assertTrue(material['complete'])
                self.assertEqual(text, material['text'].encode())
            self.assertEqual({'search': 16, 'read_section': 8}, counts)
            self.assertEqual(0, app.active)
            self.assertEqual('OM.P15', data(await mcp('search', {'query': question}))['situation_suggestions']['candidates'][0]['unit'])

    async def test_cancelled_pattern_worker_keeps_capacity_until_it_exits(self):
        app = create_app(self.store, public=PublicHosting(self.settings.origin, max_pattern_searches=1))
        library = app.state.library
        entered, release, finished = threading.Event(), threading.Event(), threading.Event()
        original_search, original_call = library._search, library.call
        query = 'A different situation'

        def search(directory, units, args, *rest):
            if args['query'] == query:
                entered.set()
                if not release.wait(10):
                    raise TimeoutError('The test did not release the worker.')
                raise AOMError('unavailable', 'Test failure.')
            return original_search(directory, units, args, *rest)

        def track(request):
            try:
                return original_call(request)
            finally:
                if request['arguments'].get('query') == query:
                    finished.set()

        with patch.object(library, '_search', side_effect=search), patch.object(library, 'call', side_effect=track):
            async with self.web(app) as web:
                task = asyncio.create_task(web.get('/search', params={'q': query}))
                try:
                    self.assertTrue(await asyncio.to_thread(entered.wait, 3))
                    task.cancel()
                    with self.assertRaises(asyncio.CancelledError):
                        await task
                    self.assertEqual(0, app.active)
                    busy = await web.get('/search', params={'q': 'Another situation'})
                    self.assertEqual(503, busy.status_code)
                    self.assertEqual(200, (await web.get('/search', params={'q': 'OM.P11'})).status_code)
                finally:
                    release.set()
                    self.assertTrue(await asyncio.to_thread(finished.wait, 3))
                self.assertEqual(200, (await web.get('/search', params={'q': 'Another situation'})).status_code)

    async def test_concurrency_rejects_without_queuing_and_releases_slot(self):
        entered=asyncio.Event(); release=asyncio.Event()
        async def inner(scope,receive,send):
            entered.set(); await release.wait()
            await send({'type':'http.response.start','status':200,'headers':[]})
            await send({'type':'http.response.body','body':b'ok'})
        app=PublicBoundary(inner, PublicHosting(self.settings.origin,max_concurrent=1))
        async with self.web(app) as web:
            first=asyncio.create_task(web.get('/')); await entered.wait()
            response=await web.get('/'); self.assertEqual(503,response.status_code)
            release.set(); self.assertEqual(200,(await first).status_code)
        self.assertEqual(0,app.active)

    async def test_unexpected_tool_failure_does_not_reflect_or_log_input(self):
        marker='PRIVATE_FAILURE_MARKER'
        async with self.session() as client:
            with patch.object(self.app.state.library,'call',side_effect=RuntimeError(marker)):
                result=await client.call_tool('get_corpus_status',{})
            self.assertTrue(result.is_error); self.assertNotIn(marker,str(result))

    async def test_worker_capacity_is_released_by_worker_completion(self):
        library=Library(self.store,required_scope=PUBLIC_SCOPE,worker_limit=1)
        entered=threading.Event(); release=threading.Event(); outcomes=[]
        request={'tool':'get_corpus_status','arguments':{}}
        def work(value):
            entered.set(); release.wait(2)
            return {'status':'completed'}
        with patch.object(library,'_call',side_effect=work):
            thread=threading.Thread(target=lambda:outcomes.append(library.call(request)))
            thread.start()
            try:
                self.assertTrue(entered.wait(1))
                busy=library.call(request)
                self.assertEqual('unavailable',busy['error']['code'])
                self.assertEqual([],outcomes)
            finally:
                release.set(); thread.join(2)
            self.assertFalse(thread.is_alive())
            self.assertEqual('completed',library.call(request)['status'])

    async def test_private_operator_notes_are_not_public_status(self):
        marker='PRIVATE_OPERATOR_NOTE'
        record_disposition(self.store,self.public,'available',reason=marker,
                           decision_ref=marker,expected_revision=0)
        async with self.session() as client:
            result=self.payload(await client.call_tool('get_corpus_status',{}))
            self.assertEqual('ok',result['status']); self.assertNotIn(marker,json.dumps(result))
            self.assertNotIn('decision_ref',json.dumps(result))

    async def test_unverified_internal_manifest_does_not_disclose_snapshot_identifier(self):
        activate(self.store,self.internal,self.public)
        (self.store/'snapshots'/self.internal/'manifest.json').unlink()
        async with self.web() as web:
            response=await web.get('/status')
        self.assertEqual(503,response.status_code); self.assertNotIn(self.internal,response.text)
        self.assertEqual('unavailable',response.json()['snapshot'])

    async def test_unexpected_http_failure_has_bounded_diagnostics(self):
        marker='PRIVATE_HTTP_FAILURE'
        async def failing(scope,receive,send):raise RuntimeError(marker)
        app=PublicBoundary(failing,self.settings)
        with self.assertLogs('aom.hosting',level='WARNING') as captured:
            async with self.web(app) as web:response=await web.get('/')
        self.assertEqual(503,response.status_code); self.assertNotIn(marker,response.text)
        self.assertNotIn(marker,str(captured.output)); self.assertTrue(all(r.exc_info is None for r in captured.records))

    async def test_static_assets_use_separate_in_memory_quota_without_starving_readers(self):
        settings = PublicHosting(self.settings.origin, rate_per_second=1.0, burst=1, max_concurrent=1)
        app = create_app(self.store, public=settings)
        async with self.web(app) as web:
            first = await web.get('/status')
            self.assertEqual(200, first.status_code)
            self.assertEqual(429, (await web.get('/status')).status_code)
            css = await web.get('/assets/library.css')
            self.assertEqual(200, css.status_code)
            self.assertIn('#0e2444', css.text)
            self.assertIn('etag', css.headers)
            head = await web.head('/assets/library.css')
            self.assertEqual(200, head.status_code)
            self.assertEqual(b'', head.content)
            self.assertEqual(str(len(css.content)), head.headers.get('content-length'))
            cached = await web.get('/assets/library.css', headers={'If-None-Match': css.headers['etag']})
            self.assertEqual(304, cached.status_code)
            self.assertEqual(429, (await web.get('/assets/unknown')).status_code)
            bad_host = await web.get('/assets/library.css', headers={'Host': 'evil.example'})
            self.assertEqual(400, bad_host.status_code)

    async def test_non_loopback_bind_requires_explicit_public_profile(self):
        with self.assertRaises(AOMError):run_http(self.store,bind='0.0.0.0')
        with self.assertRaises(AOMError):run_http(self.store,additional_origins=('https://alias.example',))
        with patch('uvicorn.run') as runner:
            run_http(self.store,public_origin=self.settings.origin,additional_origins=('https://alias.example',),bind='0.0.0.0')
        kwargs=runner.call_args.kwargs
        self.assertEqual('0.0.0.0',kwargs['host']); self.assertFalse(kwargs['access_log'])
        self.assertFalse(kwargs['proxy_headers']); self.assertEqual(48,kwargs['limit_concurrency'])
        app = runner.call_args.args[0]
        self.assertEqual((self.settings.origin, 'https://alias.example'), app.settings.origins)

if __name__=='__main__':unittest.main()
