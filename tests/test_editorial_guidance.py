"""Public editorial guidance stays in MCP presentation, outside source data."""
from contextlib import asynccontextmanager
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from aom.build import build
from aom.editorial import EDITORIAL_GUIDANCE, EDITORIAL_GUIDANCE_BRIEF
from aom.guidance import BOOTSTRAP, PARTIAL_STARTUP, response_guidance
from aom.library import Library
from aom.mcp_adapter import MAX_INITIALIZE_INSTRUCTIONS_BYTES
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]
MARKER = 'AOM editorial guidance v2.2.3 (not source text):'
BRIEF_MARKER = 'AOM editorial guidance v2.2.3 (brief; full text in get_corpus_status, not source text):'
SDK = importlib.util.find_spec('mcp') is not None and importlib.util.find_spec('httpx2') is not None
if SDK:
    import httpx2
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from mcp.client.streamable_http import streamable_http_client
    from aom.hosting import PublicHosting
    from aom.server import MANAGED_ORIGINS, create_app


@unittest.skipUnless(SDK, 'Install serving dependencies for actual MCP transport checks.')
class EditorialGuidanceTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='aom-editorial-guidance-')
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        cls.store = cls.root / 'store'
        cls.snapshot = build(ROOT, Path('selections/public.json'), cls.store)['snapshot']
        activate(cls.store, cls.snapshot, None)
        cls.origin = 'https://editorial.example'

    def setUp(self):
        self.app = create_app(self.store, public=PublicHosting(
            self.origin, burst=1000, rate_per_second=1000))

    @asynccontextmanager
    async def session(self, app=None, origin=None):
        app = app or self.app
        origin = origin or self.origin
        async with app.router.lifespan_context(app):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=origin) as http:
                async with streamable_http_client(origin + '/mcp', http_client=http) as (read, write):
                    async with ClientSession(read, write) as client:
                        initialized = await client.initialize()
                        yield client, initialized

    def assert_delivery(self, response, expected, *, editorial):
        self.assertIsNone(response.structured_content)
        self.assertEqual(1, len(response.content))
        self.assertEqual('text', response.content[0].type)
        self.assertEqual(expected['status'] != 'ok', response.is_error)
        if expected['tool'] == 'read_materials' and expected.get('data', {}).get('next_request'):
            self.assertIn('data.next_request', expected['client_guidance'])
        else:
            self.assertNotIn('client_guidance', expected)
        self.assertNotIn('editorial_guidance', expected)
        expected_envelope = dict(expected)
        hint = response_guidance(expected)
        if hint:
            expected_envelope['client_guidance'] = 'Client retrieval guidance (not source text): ' + hint
        if editorial:
            expected_envelope['editorial_guidance'] = EDITORIAL_GUIDANCE
        payload = json.loads(response.content[0].text)
        self.assertEqual(expected_envelope, payload)
        self.assertEqual(response.content[0].text, response.content[-1].text)
        if 'data' in payload:
            self.assertNotIn(MARKER, json.dumps(payload['data']))
            self.assertNotIn('client_guidance', payload['data'])
            self.assertNotIn('editorial_guidance', payload['data'])

    async def test_initialize_and_each_successful_status_deliver_separate_guidance(self):
        self.assertTrue(EDITORIAL_GUIDANCE.startswith(MARKER))
        self.assertTrue(EDITORIAL_GUIDANCE_BRIEF.startswith(BRIEF_MARKER))
        self.assertNotIn(MARKER, BOOTSTRAP)
        self.assertNotIn(BRIEF_MARKER, BOOTSTRAP)
        async with self.session() as (client, initialized):
            self.assertIn(BOOTSTRAP, initialized.instructions)
            self.assertEqual(1, initialized.instructions.count(EDITORIAL_GUIDANCE_BRIEF))
            self.assertNotIn(EDITORIAL_GUIDANCE, initialized.instructions)
            self.assertLess(initialized.instructions.index(BOOTSTRAP),
                            initialized.instructions.index(EDITORIAL_GUIDANCE_BRIEF))
            self.assertLessEqual(len(initialized.instructions.encode('utf-8')),
                                 MAX_INITIALIZE_INSTRUCTIONS_BYTES)
            for arguments in ({}, {'include_guide': False}, {'include_guide': True}, {}):
                with self.subTest(arguments=arguments):
                    expected = self.app.state.library.call({
                        'tool': 'get_corpus_status', 'arguments': arguments})
                    self.assertEqual('ok', expected['status'])
                    if arguments.get('include_guide'):
                        self.assertTrue(expected['data']['startup']['complete'])
                    response = await client.call_tool('get_corpus_status', arguments)
                    self.assert_delivery(response, expected, editorial=True)

    async def test_official_origins_keep_initialize_instructions_within_4kib_budget(self):
        for origin in MANAGED_ORIGINS:
            with self.subTest(origin=origin):
                app = create_app(self.store, public=PublicHosting(
                    origin, burst=1000, rate_per_second=1000))
                async with self.session(app, origin) as (_, initialized):
                    self.assertIn(BOOTSTRAP, initialized.instructions)
                    self.assertIn(EDITORIAL_GUIDANCE_BRIEF, initialized.instructions)
                    self.assertNotIn(EDITORIAL_GUIDANCE, initialized.instructions)
                    self.assertLessEqual(len(initialized.instructions.encode('utf-8')),
                                         MAX_INITIALIZE_INSTRUCTIONS_BYTES)

    async def test_partial_startup_preserves_hint_continuation_and_canonical_text(self):
        async with self.session() as (client, _):
            with patch('aom.library.STARTUP_BATCH_BYTES', 8192):
                request = {'tool': 'get_corpus_status', 'arguments': {'include_guide': True}}
                expected = self.app.state.library.call(request)
                response = await client.call_tool(request['tool'], request['arguments'])
                self.assert_delivery(response, expected, editorial=True)
                payload = json.loads(response.content[0].text)
                self.assertIn(PARTIAL_STARTUP, payload['client_guidance'])
                startup = payload['data']['startup']
                self.assertFalse(startup['complete'])
                pieces = [startup['items'][0]['data']['text']]
                for _ in range(32):
                    if startup['complete']:
                        break
                    request = startup['next_request']
                    self.assertEqual('read_materials', request['tool'])
                    self.assertEqual(self.snapshot, request['arguments']['expected_snapshot'])
                    expected = self.app.state.library.call(request)
                    response = await client.call_tool(request['tool'], request['arguments'])
                    self.assert_delivery(response, expected, editorial=False)
                    startup = json.loads(response.content[0].text)['data']
                    part = startup['items'][0]['data']
                    self.assertEqual(sum(map(len, pieces)), part['offset'])
                    pieces.append(part['text'])
                else:
                    self.fail('Startup continuation did not finish')
                self.assertIsNone(startup['next_request'])
                self.assertEqual((ROOT / 'corpus/en/overview/using-ai-operations-manager.md').read_text(),
                                 ''.join(pieces))

    async def test_other_tools_and_status_errors_receive_no_editorial_block(self):
        pinned = {'expected_snapshot': self.snapshot}
        samples = {
            'list_publications': pinned,
            'get_table_of_contents': {**pinned, 'publication': 'AOM.Library'},
            'search': {**pinned, 'query': 'work request'},
            'read_pattern': {**pinned, 'pattern_id': 'OM.P02'},
            'read_section': {**pinned, 'publication': 'AOM.Library', 'section': 'OM.G05'},
            'read_materials': {**pinned, 'publication': 'AOM.Library', 'units': ['OM.G05']},
            'backlinks': {**pinned, 'id': 'OM.P02'},
        }
        async with self.session() as (client, _):
            discovered = (await client.list_tools()).tools
            self.assertEqual(set(samples) | {'get_corpus_status'}, {tool.name for tool in discovered})
            for tool in discovered:
                dumped = json.dumps(tool.model_dump())
                self.assertNotIn(MARKER, dumped)
                self.assertNotIn(BRIEF_MARKER, dumped)
            cases = list(samples.items()) + [
                ('search', {**pinned, 'query': 'editorialguidanceabsentfixture'}),
                ('read_pattern', {**pinned, 'pattern_id': 'OM.UNKNOWN'}),
                ('get_corpus_status', {'include_guide': 'invalid'}),
            ]
            for name, arguments in cases:
                with self.subTest(tool=name, arguments=arguments):
                    expected = self.app.state.library.call({'tool': name, 'arguments': arguments})
                    response = await client.call_tool(name, arguments)
                    self.assert_delivery(response, expected, editorial=False)

        unavailable = create_app(self.root / 'empty-store')
        async with self.session(unavailable, 'http://localhost:8765') as (client, _):
            expected = unavailable.state.library.call({'tool': 'get_corpus_status', 'arguments': {}})
            self.assertEqual('error', expected['status'])
            self.assert_delivery(await client.call_tool('get_corpus_status', {}), expected, editorial=False)

    async def test_stdio_carries_the_same_editorial_boundary(self):
        params = StdioServerParameters(command=sys.executable,
            args=['-B', '-m', 'aom', 'stdio', '--store', str(self.store)], cwd=str(ROOT))
        library = Library(self.store)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as client:
                initialized = await client.initialize()
                self.assertIn(EDITORIAL_GUIDANCE_BRIEF, initialized.instructions)
                self.assertNotIn(EDITORIAL_GUIDANCE, initialized.instructions)
                self.assertLessEqual(len(initialized.instructions.encode('utf-8')),
                                     MAX_INITIALIZE_INSTRUCTIONS_BYTES)
                for arguments in ({}, {'include_guide': True}):
                    expected = library.call({'tool': 'get_corpus_status', 'arguments': arguments})
                    self.assert_delivery(await client.call_tool('get_corpus_status', arguments),
                                         expected, editorial=True)

    async def test_website_status_catalogue_and_llms_remain_free_of_editorial_guidance(self):
        async with self.app.router.lifespan_context(self.app):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app),
                                         base_url=self.origin) as http:
                for path in ('/', '/llms.txt', '/.well-known/ai-catalog.json', '/status',
                             '/connect', '/privacy',
                             '/publication/AOM.Library?snapshot=' + self.snapshot,
                             '/unit/OM.G05?publication=AOM.Library&snapshot=' + self.snapshot,
                             '/search?q=work+request'):
                    with self.subTest(path=path):
                        response = await http.get(path)
                        self.assertEqual(200, response.status_code)
                        self.assertNotIn(MARKER, response.text)
                        self.assertNotIn(BRIEF_MARKER, response.text)
                        self.assertNotIn(EDITORIAL_GUIDANCE, response.text)
                        self.assertNotIn(EDITORIAL_GUIDANCE_BRIEF, response.text)
                expected = self.app.state.library.call({'tool': 'get_corpus_status', 'arguments': {}})
                self.assertEqual(expected, (await http.get('/status')).json())

    def test_canonical_bodies_and_search_index_do_not_acquire_editorial_guidance(self):
        library = self.app.state.library
        selection = json.loads((ROOT / 'selections/public.json').read_text())
        for unit in selection['units']:
            uid = unit['metadata']['id']
            with self.subTest(unit=uid):
                source = (ROOT / unit['path']).read_bytes()
                self.assertNotIn(MARKER.encode(), source)
                result = library.call({'tool': 'read_section', 'arguments': {
                    'publication': unit['metadata']['publication'], 'section': uid,
                    'expected_snapshot': self.snapshot}})
                self.assertEqual('ok', result['status'])
                self.assertTrue(result['data']['complete'])
                self.assertEqual(source, result['data']['text'].encode())
        result = library.call({'tool': 'search', 'arguments': {
            'query': 'AOM editorial guidance', 'expected_snapshot': self.snapshot}})
        self.assertEqual('ok', result['status'])
        canonical_ids = {unit['metadata']['id'] for unit in selection['units']}
        for hit in result['data']['results']:
            self.assertIn(hit['id'], canonical_ids)
            self.assertNotIn(MARKER, json.dumps(hit))


if __name__ == '__main__':
    unittest.main()
