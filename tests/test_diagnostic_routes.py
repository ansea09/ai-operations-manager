"""Snapshot-bound selection, omission boundaries and public MCP delivery."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import jsonschema

from aom.build import build
from aom.common import AOMError
from aom.diagnostic import INDEX_RULES, LEGACY_INDEX_RULES, parse_routes, search_text
from aom.library import Library
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT/'schemas/application-contract.schema.json').read_text())
VALIDATOR = jsonschema.Draft202012Validator(SCHEMA)
def validate(exchange):
    VALIDATOR.validate({**exchange, 'text_response': json.dumps(exchange['response'])})


FIXTURE = '''# Guide

Evidence supports a bounded check of the current result.

<a id="FIX.G01:diagnostic-routes"></a>
## Select a question

<a id="FIX.G01:diagnostic-check"></a>
### Check the current result

| Field | Content |
| --- | --- |
| question_answered | Does the evidence cover the current result? |
| result_and_use | A bounded comparison for the receiving decision. |
| fit_conditions | Acceptance of the agreed result is the open question. |
| exclusion_conditions | The question concerns a different technical result. |
| discriminating_question | Does existing evidence cover this version? |
| branch_consequences | Reuse adequate evidence; inspect the changed premise otherwise. |
| reuse_or_stop | Stop when current scope is supported; unknown is not failed. |
| method_refs | FIX.P01 |
| example_section | FIX.G01:contrast-check |

<a id="FIX.G01:contrast-check"></a>
### A constructed pair
EXAMPLE_ONLY_TEXT. A: the contract is unchanged. B: one relevant condition changed.
'''


class RouteSourceTests(unittest.TestCase):
    def test_exact_fields_and_separate_example(self):
        route, = parse_routes(FIXTURE, 'FIX.G01')
        self.assertEqual(['FIX.P01'], route['method_refs'])
        self.assertEqual('FIX.G01:contrast-check', route['example_section'])
        self.assertNotIn('EXAMPLE_ONLY_TEXT', FIXTURE[route['start']:route['end']])
        self.assertEqual([], parse_routes('# Old guide\nNo declared routes.', 'FIX.G01'))

    def test_malformed_or_ambiguous_authored_tables_fail(self):
        variants = [
            FIXTURE.replace('| method_refs | FIX.P01 |', '| method_refs | FIX.P01, FIX.P01 |'),
            FIXTURE.replace('| fit_conditions |', '| question_answered |'),
            FIXTURE.replace('FIX.G01:contrast-check |', 'FIX.G01:missing |'),
            FIXTURE.replace('A bounded comparison for the receiving decision.', 'unescaped | cell'),
            FIXTURE.replace('| method_refs | FIX.P01 |', '| method_refs | ../path |'),
            FIXTURE.replace('| reuse_or_stop | Stop when current scope is supported; unknown is not failed. |\n', ''),
            FIXTURE.replace('| --- | --- |', '| : | ---:: |'),
            FIXTURE.replace('| Field | Content |', '```\n| Field | Content |').replace('\n<a id="FIX.G01:contrast-check"', '\n```\n<a id="FIX.G01:contrast-check"'),
        ]
        for body in variants:
            with self.subTest(body=body), self.assertRaises(AOMError):
                parse_routes(body, 'FIX.G01')

    def test_projection_is_explicit_and_preserves_legacy_text(self):
        self.assertEqual(FIXTURE, search_text(FIXTURE, 'FIX.G01', LEGACY_INDEX_RULES))
        projected = search_text(FIXTURE, 'FIX.G01', INDEX_RULES)
        self.assertNotIn('EXAMPLE_ONLY_TEXT', projected)
        self.assertNotIn('fit_conditions', projected)
        legacy = FIXTURE.replace('id="FIX.G01:diagnostic-routes"', 'id="FIX.G01:other"')
        self.assertEqual([], parse_routes(legacy, 'FIX.G01'))
        self.assertEqual(legacy, search_text(legacy, 'FIX.G01', INDEX_RULES))

    def test_only_admitted_top_level_method_result_leaves_search_text(self):
        before = "---\r\nnested:\r\n  receiving_result: nested example\r\n"
        after = "\r\ntitle: Retained\r\n---\r\nreceiving_result: part of prose\r\n"
        forms = ('receiving_result: An editorial sentence.',
                 "'receiving_result': >-\r\n  An editorial\r\n  sentence.",
                 '"receiving_result": "An editorial\r\n  sentence."')
        for rules in (LEGACY_INDEX_RULES, INDEX_RULES):
            for field in forms:
                text = before + field + '\r\n' + after
                with self.subTest(rules=rules, field=field):
                    self.assertEqual(text, search_text(text, 'FIX.P01', rules, {'kind': 'pattern'}))
                    self.assertEqual(before + after, search_text(text, 'FIX.P01', rules,
                                     {'kind': 'pattern', 'receiving_result': 'An editorial sentence.'}))
            raw = '# Unstructured body\nreceiving_result: part of prose\n'
            self.assertEqual(raw, search_text(raw, 'FIX.P01', rules, {'receiving_result': 'Editorial.'}))


class RouteSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.source = root/'source'; self.store = root/'store'
        shutil.copytree(ROOT/'examples/i1/s1', self.source)
        self.old = build(self.source, Path('selection.json'), self.store)['snapshot']
        (self.source/'corpus/en/FIX.G01.md').write_text(FIXTURE)
        self.new = build(self.source, Path('selection.json'), self.store)['snapshot']
        activate(self.store, self.old, None); activate(self.store, self.new, self.old)
        self.library = Library(self.store, public_origin='https://library.example')

    def test_admission_changes_the_search_index_without_rewriting_the_canonical_body(self):
        pattern = self.source / 'corpus/en/FIX.P01.md'
        original = pattern.read_text()
        body = '---\nreceiving_result: Quillshade report\n---\n' + original
        pattern.write_text(body)
        historical = build(self.source, Path('selection.json'), self.store)['snapshot']
        activate(self.store, historical, self.new)
        request = {'tool': 'search', 'arguments': {'query': 'quillshade'}}
        old_hits = self.library.call(request)['data']['results']
        self.assertEqual(['FIX.P01'], [hit['id'] for hit in old_hits])

        path = self.source / 'selection.json'
        selection = json.loads(path.read_text())
        method = next(u for u in selection['units'] if u['metadata']['id'] == 'FIX.P01')
        method['metadata']['receiving_result'] = 'Quillshade report'
        path.write_text(json.dumps(selection))
        current = build(self.source, path, self.store)['snapshot']
        activate(self.store, current, historical)
        self.assertEqual([], self.library.call(request)['data']['results'])
        self.assertEqual(body, (self.store / 'snapshots' / current / 'content/FIX.P01.md').read_text())

    def call(self, route=None, **extra):
        args = {'publication': 'FIX.LIBRARY', 'expected_snapshot': self.new, **extra}
        if route is not None:
            args['route'] = route
        request = {'tool': 'get_table_of_contents', 'arguments': args}
        result = self.library.call(request)
        validate({'request': request, 'response': result})
        return result

    def test_compact_directory_and_on_demand_product(self):
        ordinary = self.call()['data']
        self.assertNotIn('routes', ordinary)
        directory = self.call('FIX.G01')['data']
        self.assertEqual('compact', directory['detail_level'])
        self.assertNotIn('EXAMPLE_ONLY_TEXT', json.dumps(directory))
        item, = directory['routes']
        self.assertNotIn('fit_conditions', item)
        full = self.library.call(item['detail_request'])
        validate({'request': item['detail_request'], 'response': full})
        route = full['data']['route']
        self.assertIn('unknown is not failed', route['reuse_or_stop'])
        self.assertNotIn('EXAMPLE_ONLY_TEXT', json.dumps(route))
        self.assertEqual(self.new, route['citation']['snapshot'])
        self.assertIn(self.new, route['citation']['url'])
        method = route['method_basis'][0]
        self.assertEqual('available', method['availability'])
        self.assertEqual('read_section', method['read_request']['tool'])
        self.assertEqual('Synthetic technical verification only.', method['applicability'])
        for request in [route['example_request'], route['read_request'], method['read_request']]:
            self.assertEqual(self.new, request['arguments']['expected_snapshot'])
            result = self.library.call(request)
            validate({'request': request, 'response': result})
            self.assertEqual('ok', result['status'])
            self.assertTrue(result['data']['complete'])
        self.assertIn('EXAMPLE_ONLY_TEXT', self.library.call(route['example_request'])['data']['text'])

    def test_invalid_route_scope_and_mutually_exclusive_request(self):
        for route, extra, code in [
            ('FIX.G01:absent', {}, 'not_found'),
            ('FIX.P01', {}, 'not_found'),
            ('FIX.G01', {'expected_snapshot': self.old}, 'snapshot_mismatch'),
            ('FIX.G01', {'publication': 'OTHER'}, 'not_found'),
        ]:
            self.assertEqual(code, self.call(route, **extra)['error']['code'])
        for args in [{'route': 'FIX.G01', 'unit': 'FIX.G01'}, {'route': 'FIX.G01:../secret'}]:
            request = {'tool': 'get_table_of_contents', 'arguments': {
                'publication': 'FIX.LIBRARY', 'expected_snapshot': self.new, **args}}
            with self.assertRaises(jsonschema.ValidationError):
                validate({'request': request, 'response': self.library.call(request)})
            self.assertEqual('invalid_argument', self.library.call(request)['error']['code'])

    def test_old_edition_rollback_and_missing_route_support(self):
        activate(self.store, self.old, self.new, rollback=True)
        result = self.call('FIX.G01', expected_snapshot=self.old)
        self.assertEqual('unavailable', result['error']['code'])
        self.assertEqual('ok', self.call(expected_snapshot=self.old)['status'])
        activate(self.store, self.new, self.old)
        self.assertEqual('ok', self.call('FIX.G01')['status'])

    def test_build_rejects_a_dangling_method_reference(self):
        (self.source/'corpus/en/FIX.G01.md').write_text(FIXTURE.replace('| FIX.P01 |', '| FIX.UNKNOWN |'))
        with self.assertRaises(AOMError):
            build(self.source, Path('selection.json'), self.store)
        self.assertEqual('ok', self.call('FIX.G01')['status'])

    def test_route_text_is_integrity_checked_on_every_read(self):
        self.call('FIX.G01')
        path = self.store/'snapshots'/self.new/'content'/'FIX.G01.md'
        self.assertTrue(path.exists())
        path.write_text(FIXTURE.replace('unknown is not failed', 'unknown is failed'))
        self.assertEqual('unavailable', self.call('FIX.G01')['error']['code'])

    def test_search_and_snippet_use_the_same_projection(self):
        result = self.library.call({'tool': 'search', 'arguments': {'query': 'evidence', 'expected_snapshot': self.new}})
        guide = next(row for row in result['data']['results'] if row['id'] == 'FIX.G01')
        self.assertEqual('Evidence supports a bounded check of the current result.', guide['snippet'])
        omitted = self.library.call({'tool': 'search', 'arguments': {'query': 'EXAMPLE_ONLY_TEXT', 'expected_snapshot': self.new}})
        self.assertEqual([], omitted['data']['results'])

    def test_v1_reserved_looking_sections_remain_readable_without_new_validation(self):
        legacy = FIXTURE.replace('| method_refs | FIX.P01 |', '| method_refs | UNKNOWN |')
        (self.source/'corpus/en/FIX.G01.md').write_text(legacy)
        with patch('aom.profiles.INDEX_RULES', LEGACY_INDEX_RULES):
            snapshot = build(self.source, Path('selection.json'), self.store)['snapshot']
        activate(self.store, snapshot, self.new)
        self.assertEqual('unavailable', self.call('FIX.G01', expected_snapshot=snapshot)['error']['code'])
        read = self.library.call({'tool': 'read_section', 'arguments': {
            'publication': 'FIX.LIBRARY', 'section': 'FIX.G01', 'expected_snapshot': snapshot}})
        self.assertEqual(legacy, read['data']['text'])


class PublicRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(); cls.addClassCleanup(cls.temp.cleanup)
        cls.store = Path(cls.temp.name)/'store'
        cls.snapshot = build(ROOT, Path('selections/public.json'), cls.store)['snapshot']
        activate(cls.store, cls.snapshot, None)
        cls.library = Library(cls.store)

    def request(self, **extra):
        return {'tool': 'get_table_of_contents', 'arguments': {
            'publication': 'AOM.Library', 'expected_snapshot': self.snapshot, **extra}}

    def test_five_real_routes_complete_reads_and_compact_defaults(self):
        directory = self.library.call(self.request(route='OM.G04'))
        validate({'request': self.request(route='OM.G04'), 'response': directory})
        self.assertEqual(5, len(directory['data']['routes']))
        self.assertLess(len(json.dumps(directory).encode()), 8500)
        ordinary = self.library.call(self.request())['data']
        self.assertNotIn('routes', ordinary); self.assertNotIn('diagnostic_routes', ordinary)
        for item in directory['data']['routes']:
            result = self.library.call(item['detail_request'])
            validate({'request': item['detail_request'], 'response': result})
            route = result['data']['route']
            self.assertTrue(route['branch_consequences']); self.assertTrue(route['exclusion_conditions'])
            for req in [route['example_request']] + [m['read_request'] for m in route['method_basis']]:
                read = self.library.call(req)
                self.assertEqual('ok', read['status'], read)
                self.assertTrue(read['data']['complete'])
        detail = self.library.call(self.request(unit='OM.P13'))
        validate({'request': self.request(unit='OM.P13'), 'response': detail})
        self.assertEqual(['OM.G04:diagnostic-ground-request'], [r['id'] for r in detail['data']['diagnostic_routes']])
        self.assertNotIn('branch_consequences', json.dumps(detail['data']['diagnostic_routes']))

    def test_subset_keeps_unavailable_method_explicit_without_read_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)/'source'
            shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            selection = json.loads((source/'selections/public.json').read_text())
            selection['units'] = [u for u in selection['units'] if u['metadata']['id'] != 'OM.P13']
            selection['unavailable_entries'].append({'id': 'OM.P13', 'kind': 'pattern', 'status': 'unavailable', 'reason': 'Outside this test subset.'})
            (source/'selections/public.json').write_text(json.dumps(selection))
            store = Path(tmp)/'store'
            snapshot = build(source, Path('selections/public.json'), store)['snapshot']
            activate(store, snapshot, None)
            request = self.request(route='OM.G04:diagnostic-ground-request')
            request['arguments']['expected_snapshot'] = snapshot
            response = Library(store).call(request)
            validate({'request': request, 'response': response})
            self.assertEqual([{'id': 'OM.P13', 'availability': 'unavailable'}], response['data']['route']['method_basis'])


class RouteHTTPTests(unittest.IsolatedAsyncioTestCase):
    async def test_discovered_schema_and_actual_http_route_delivery(self):
        import httpx2
        from mcp import ClientSession
        from mcp.client.streamable_http import streamable_http_client
        from aom.server import create_app
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp)/'store'
            snapshot = build(ROOT, Path('selections/public.json'), store)['snapshot']
            activate(store, snapshot, None)
            app = create_app(store)
            async with app.router.lifespan_context(app):
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url='http://localhost:8080') as http:
                    async with streamable_http_client('http://localhost:8080/mcp', http_client=http) as (read, write):
                        async with ClientSession(read, write) as client:
                            init = await client.initialize()
                            self.assertIn('route="OM.G04"', init.instructions)
                            tools = (await client.list_tools()).tools
                            self.assertEqual(8, len(tools))
                            definition = next(t for t in tools if t.name == 'get_table_of_contents')
                            self.assertIn('route', definition.input_schema['properties'])
                            args = {'publication': 'AOM.Library', 'route': 'OM.G04', 'expected_snapshot': snapshot}
                            directory = await client.call_tool('get_table_of_contents', args)
                            self.assertIsNone(directory.structured_content)
                            directory_body = json.loads(directory.content[0].text)
                            self.assertEqual(5, len(directory_body['data']['routes']))
                            request = directory_body['data']['routes'][0]['detail_request']
                            full = await client.call_tool(request['tool'], request['arguments'])
                            self.assertIsNone(full.structured_content)
                            full_body = json.loads(full.content[0].text)
                            validate({'request': request, 'response': full_body})
                            self.assertEqual(snapshot, full_body['data']['route']['citation']['snapshot'])


if __name__ == '__main__':
    unittest.main()
