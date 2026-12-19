"""Bounded retrieval preserves exact text, per-item failures and edition identity."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from aom.admission import policy_record, record_disposition
from aom.build import build
from aom.common import response_json, sha256_bytes
from aom.editorial import EDITORIAL_GUIDANCE
from aom.library import Library
from aom.snapshot import AUTHORED_SELECTION_VERSION
from aom.store import activate, active_snapshot
from scripts.check_engineering_contracts import validate, schema_support

ROOT = Path(__file__).resolve().parents[1]
SDK = importlib.util.find_spec('mcp') is not None and importlib.util.find_spec('httpx2') is not None
if SDK:
    import httpx2
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client
    from aom.hosting import PublicHosting
    from aom.server import create_app

UNICODE_BODY = '# Exact Unicode material\n\n' + 'Строка 🚀 café e\u0301 "quoted" \\\n' * 80
GUIDE_BODY = '# Using the test library\n\nRead the complete selected material before applying it.\n'


def route_body(names=('first', 'second')):
    text = '# Diagnostic fixture\n\n<a id="FIX.G01:diagnostic-routes"></a>\n## Choose a question\n\n'
    for name in names:
        text += f'''<a id="FIX.G01:diagnostic-{name}"></a>
### Check {name}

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
| example_section | FIX.G01:contrast-{name} |

<a id="FIX.G01:contrast-{name}"></a>
### Constructed example {name}
The scope is unchanged; the relevant evidence can be reused.

'''
    return text


def response_bytes(response):
    return len(response_json(response).encode('utf-8'))


class EfficientReadingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='aom-efficient-reading-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source'
        self.store = self.root / 'store'
        shutil.copytree(ROOT / 'examples/i1/s1', self.source)
        self.selection = json.loads((self.source / 'selection.json').read_text())
        self.selection.update(
            scope='authored_internal_v1', format_version=AUTHORED_SELECTION_VERSION,
            unavailable_entries=[{'id': 'OM.P97', 'kind': 'pattern', 'status': 'planned',
                                  'reason': 'No canonical body has been admitted.'}])
        self.selection['publications'].append({
            'id': 'AOM.Library', 'title': 'Synthetic startup publication', 'version': '1.0', 'language': 'en'})
        guide = deepcopy(next(u for u in self.selection['units'] if u['metadata']['id'] == 'FIX.G01'))
        guide['path'] = 'corpus/en/OM.G05.md'
        guide['metadata'].update(id='OM.G05', publication='AOM.Library', relations=[])
        self.selection['units'].append(guide)
        (self.source / guide['path']).write_text(GUIDE_BODY, encoding='utf-8')
        (self.source / 'corpus/en/FIX.P01.md').write_text(UNICODE_BODY, encoding='utf-8')
        (self.source / 'corpus/en/FIX.G01.md').write_text(route_body(), encoding='utf-8')
        self.snapshot = self.build()
        activate(self.store, self.snapshot, None)
        self.library = Library(self.store, public_origin='https://library.example')
        self.schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())

    def build(self):
        (self.source / 'selection.json').write_text(json.dumps(self.selection), encoding='utf-8')
        return build(self.source, Path('selection.json'), self.store)['snapshot']

    def call(self, tool, **arguments):
        return self.library.call({'tool': tool, 'arguments': arguments})

    def batch_request(self, units=None, **arguments):
        return {'tool': 'read_materials', 'arguments': {
            'publication': 'FIX.LIBRARY', 'units': units or ['FIX.P01', 'FIX.M01'],
            'expected_snapshot': self.snapshot, **arguments}}

    def ok(self, response):
        self.assertEqual('ok', response['status'], response)
        return response['data']

    def error(self, response, code):
        self.assertEqual('error', response['status'], response)
        self.assertEqual(code, response['error']['code'], response)
        self.assertNotIn(str(self.store), json.dumps(response))

    def valid(self, request, response):
        self.assertEqual([], validate(request, self.schema['$defs']['request'], self.schema))
        self.assertEqual([], validate(response, self.schema['$defs']['response'], self.schema))

    def collect(self, request):
        texts, completed, seen_requests, pages = {}, [], set(), []
        bound = request['arguments'].get('max_bytes', 32768)
        for _ in range(128):
            serialized = json.dumps(request, sort_keys=True)
            self.assertNotIn(serialized, seen_requests, 'Continuation repeated without progress')
            seen_requests.add(serialized)
            response = self.library.call(request)
            data = self.ok(response)
            self.valid(request, response)
            self.assertLessEqual(response_bytes(response), bound)
            self.assertEqual(self.snapshot, response['snapshot'])
            pages.append(response)
            self.assertTrue(data['items'], 'An incomplete page must make visible progress')
            for item in data['items']:
                self.assertNotIn(item['id'], completed, 'A completed item was returned twice')
                if item['status'] == 'error':
                    completed.append(item['id'])
                    continue
                body = item['data']
                previous = texts.get(item['id'], '')
                self.assertEqual(len(previous), body['offset'])
                self.assertTrue(body['text'] or body['complete'])
                texts[item['id']] = previous + body['text']
                if body['complete']:
                    self.assertIsNone(body['next_offset'])
                    self.assertEqual(body['total_characters'], len(texts[item['id']]))
                    self.assertEqual(sha256_bytes(texts[item['id']].encode('utf-8')), body['selection_sha256'])
                    completed.append(item['id'])
                else:
                    self.assertEqual(len(texts[item['id']]), body['next_offset'])
            if data['complete']:
                self.assertIsNone(data['next_request'])
                self.assertNotIn('client_guidance', response)
                return texts, completed, pages
            self.assertIn('data.next_request', response['client_guidance'])
            request = data['next_request']
            self.assertEqual('read_materials', request['tool'])
            self.assertEqual(self.snapshot, request['arguments']['expected_snapshot'])
            self.assertEqual(bound, request['arguments']['max_bytes'])
            self.assertTrue(request['arguments']['cursor'])
        self.fail('Bounded retrieval failed to finish in 128 advancing pages')

    def test_unicode_byte_budgets_continue_without_gaps_or_changed_hashes(self):
        for detail in ('compact', 'full'):
            with self.subTest(detail=detail):
                request = self.batch_request(max_bytes=4096, detail_level=detail)
                texts, completed, pages = self.collect(request)
                self.assertGreater(len(pages), 1)
                self.assertEqual(['FIX.P01', 'FIX.M01'], completed)
                self.assertEqual(UNICODE_BODY, texts['FIX.P01'])
                expected = (self.source / 'corpus/en/FIX.M01.md').read_text()
                self.assertEqual(expected, texts['FIX.M01'])
                hashes = {item['data']['selection_sha256'] for page in pages
                          for item in page['data']['items'] if item['id'] == 'FIX.P01'}
                self.assertEqual({sha256_bytes(UNICODE_BODY.encode('utf-8'))}, hashes)

    def test_default_batch_is_compact_and_preserves_requested_order(self):
        request = self.batch_request(['FIX.M01', 'FIX.C01', 'FIX.P01'])
        texts, completed, pages = self.collect(request)
        self.assertEqual(request['arguments']['units'], completed)
        self.assertEqual(set(completed), set(texts))
        for page in pages:
            self.assertEqual('compact', page['data']['detail_level'])
            self.assertEqual(32768, page['data']['max_bytes'])

    def test_exact_material_batch_requires_an_explicit_snapshot(self):
        request = self.batch_request(max_bytes=4096)
        del request['arguments']['expected_snapshot']
        self.error(self.library.call(request), 'invalid_argument')
        self.assertTrue(validate(request, self.schema['$defs']['request'], self.schema))

    def test_sixteen_requested_units_and_error_only_pages_remain_bounded(self):
        units = [f'OM.UNKNOWN{number:02}' for number in range(16)]
        texts, completed, _ = self.collect(self.batch_request(units, max_bytes=4096))
        self.assertEqual({}, texts)
        self.assertEqual(units, completed)

    def test_corrupt_selected_body_is_an_item_failure_without_hiding_later_material(self):
        self.ok(self.library.call(self.batch_request()))
        (self.store / 'snapshots' / self.snapshot / 'content' / 'FIX.P01.md').write_text('Damaged body')
        response = self.library.call(self.batch_request())
        data = self.ok(response)
        self.assertEqual(['error', 'ok'], [item['status'] for item in data['items']])
        self.assertEqual('unavailable', data['items'][0]['error']['code'])
        self.assertEqual('FIX.M01', data['items'][1]['data']['id'])
        self.assertTrue(data['complete'])

    def test_unavailable_unknown_and_wrong_publication_are_per_item_errors(self):
        units = ['FIX.M01', 'OM.P97', 'OM.UNKNOWN', 'OM.G05', 'FIX.C01']
        request = self.batch_request(units)
        response = self.library.call(request)
        data = self.ok(response)
        self.valid(request, response)
        self.assertTrue(data['complete'])
        self.assertEqual(units, [item['id'] for item in data['items']])
        self.assertEqual(['ok', 'error', 'error', 'error', 'ok'], [item['status'] for item in data['items']])
        self.assertEqual(['unavailable', 'not_found', 'not_found'],
                         [item['error']['code'] for item in data['items'] if item['status'] == 'error'])
        self.assertTrue(all('data' not in item for item in data['items'] if item['status'] == 'error'))

    def test_single_reads_default_to_compact_and_offer_exact_full_metadata(self):
        cases = [('read_pattern', {'pattern_id': 'FIX.P01'}),
                 ('read_section', {'publication': 'FIX.LIBRARY', 'section': 'FIX.P01'})]
        for tool, args in cases:
            with self.subTest(tool=tool):
                args['expected_snapshot'] = self.snapshot
                default_response = self.call(tool, **args)
                default = self.ok(default_response)
                full = self.ok(self.call(tool, **args, detail_level='full'))
                compact_response = self.call(tool, **args, detail_level='compact')
                compact = self.ok(compact_response)
                self.assertEqual(compact, default)
                for key in ('text', 'citation', 'selection_sha256', 'content_sha256',
                            'offset', 'next_offset', 'source_range', 'complete'):
                    self.assertEqual(full[key], compact[key], key)
                self.assertEqual(UNICODE_BODY, compact['text'])
                self.assertLess(response_bytes(compact), response_bytes(full))
                for key in ('relations', 'source_refs', 'resolved_sources', 'citation'):
                    self.assertNotIn(key, compact['unit'])
                self.assertEqual(len(full['unit']['relations']), compact['unit']['relation_count'])
                self.assertEqual(len(full['unit']['source_refs']), compact['unit']['source_count'])
                metadata_request = compact['metadata_request']
                self.assertEqual({'tool': 'get_table_of_contents', 'arguments': {
                    'publication': 'FIX.LIBRARY', 'unit': 'FIX.P01', 'expected_snapshot': self.snapshot}},
                    metadata_request)
                self.assertEqual(full['unit'], self.ok(self.library.call(metadata_request))['unit'])
                self.valid({'tool': tool, 'arguments': args}, default_response)
                self.valid({'tool': tool, 'arguments': {**args, 'detail_level': 'compact'}}, compact_response)

    def test_invalid_batch_bounds_addresses_and_types_are_rejected(self):
        changes = [
            {'units': []}, {'units': ['FIX.P01', 'FIX.P01']}, {'units': ['FIX.P01:first']},
            {'units': [f'FIX.P{i:02}' for i in range(17)]}, {'units': 'FIX.P01'},
            {'units': [False]}, {'units': ['../secret']}, {'max_bytes': 4095},
            {'max_bytes': 131073}, {'max_bytes': True}, {'detail_level': 'brief'},
            {'publication': ''}, {'cursor': ''},
        ]
        for changed in changes:
            with self.subTest(changed=changed):
                request = self.batch_request()
                request['arguments'].update(changed)
                self.error(self.library.call(request), 'invalid_argument')
                self.assertTrue(validate(request, self.schema['$defs']['request'], self.schema))
        for missing in ('publication', 'units'):
            request = self.batch_request()
            del request['arguments'][missing]
            self.error(self.library.call(request), 'invalid_argument')

    def test_cursor_is_bound_to_order_publication_detail_budget_and_signature(self):
        page = self.ok(self.library.call(self.batch_request(max_bytes=4096)))
        continuation = page['next_request']
        self.assertIsNotNone(continuation)
        for changed in ({'units': ['FIX.M01', 'FIX.P01']}, {'publication': 'AOM.Library'},
                        {'detail_level': 'full'}, {'max_bytes': 8192}):
            with self.subTest(changed=changed):
                altered = deepcopy(continuation)
                altered['arguments'].update(changed)
                self.error(self.library.call(altered), 'invalid_argument')
        altered = deepcopy(continuation)
        cursor = altered['arguments']['cursor']
        altered['arguments']['cursor'] = cursor[:-1] + ('0' if cursor[-1] != '0' else '1')
        self.error(self.library.call(altered), 'invalid_argument')
        self.error(self.call('search', query='queue', cursor=cursor), 'invalid_argument')
        self.ok(self.library.call(continuation))

    def test_snapshot_switch_invalidates_continuation(self):
        continuation = self.ok(self.library.call(self.batch_request(max_bytes=4096)))['next_request']
        body = self.source / 'corpus/en/FIX.C01.md'
        body.write_text(body.read_text() + '\nChanged fixture edition.\n')
        newer = self.build()
        activate(self.store, newer, self.snapshot)
        self.error(self.library.call(continuation), 'snapshot_mismatch')
        continuation['arguments']['expected_snapshot'] = newer
        self.error(self.library.call(continuation), 'snapshot_mismatch')

    def test_one_batch_keeps_its_resolved_edition_across_a_promotion(self):
        old_model = (self.source / 'corpus/en/FIX.M01.md').read_text()
        (self.source / 'corpus/en/FIX.M01.md').write_text('# New model edition\n')
        newer = self.build()
        original = self.library._text
        promoted = False

        def promote_during_read(directory, unit):
            nonlocal promoted
            if not promoted:
                promoted = True
                activate(self.store, newer, self.snapshot)
            return original(directory, unit)

        with patch.object(self.library, '_text', side_effect=promote_during_read), \
                patch('aom.library.active_snapshot', wraps=active_snapshot) as resolve:
            response = self.library.call(self.batch_request())
        data = self.ok(response)
        self.assertEqual(1, resolve.call_count)
        self.assertEqual(self.snapshot, response['snapshot'])
        self.assertEqual([UNICODE_BODY, old_model], [item['data']['text'] for item in data['items']])
        self.assertEqual({self.snapshot}, {item['data']['citation']['snapshot'] for item in data['items']})
        self.assertEqual(newer, active_snapshot(self.store)[0])

    def test_withdrawal_policy_applies_to_batches_and_route_discovery(self):
        self.ok(self.library.call(self.batch_request()))  # Warm the handle before policy changes.
        record_disposition(self.store, self.snapshot, 'withdrawn_from_discovery', reason='Test decision.',
                           decision_ref='test:withdrawal', expected_revision=policy_record(self.store)['revision'])
        self.ok(self.library.call(self.batch_request()))
        self.error(self.call('get_table_of_contents', publication='FIX.LIBRARY', expected_snapshot=self.snapshot,
                             routes=['FIX.G01:diagnostic-first']), 'unavailable')
        record_disposition(self.store, self.snapshot, 'unavailable', reason='Test decision.',
                           decision_ref='test:withdrawal', expected_revision=policy_record(self.store)['revision'])
        self.error(self.library.call(self.batch_request()), 'unavailable')
        self.error(self.call('get_corpus_status', include_guide=True), 'unavailable')

    def test_route_batch_returns_full_views_in_order_and_retains_item_failures(self):
        routes = ['FIX.G01:diagnostic-second', 'FIX.G01:missing', 'FIX.G01:diagnostic-first']
        request = {'tool': 'get_table_of_contents', 'arguments': {
            'publication': 'FIX.LIBRARY', 'expected_snapshot': self.snapshot, 'routes': routes}}
        response = self.library.call(request)
        data = self.ok(response)
        self.valid(request, response)
        self.assertEqual('full', data['detail_level'])
        self.assertEqual(routes, [item['id'] for item in data['routes']])
        self.assertEqual('not_found', data['routes'][1]['error']['code'])
        for item in (data['routes'][0], data['routes'][2]):
            expected = self.ok(self.call('get_table_of_contents', publication='FIX.LIBRARY',
                                        expected_snapshot=self.snapshot, route=item['id']))
            self.assertEqual('ok', item['status'])
            self.assertEqual(expected, item['data'])
            self.assertTrue(item['data']['route']['fit_conditions'])
            self.assertTrue(item['data']['route']['exclusion_conditions'])

    def test_route_batch_rejects_unanchored_duplicates_oversize_and_conflicting_selectors(self):
        cases = [
            {'routes': []}, {'routes': ['FIX.G01']},
            {'routes': ['FIX.G01:diagnostic-first'] * 2},
            {'routes': [f'FIX.G01:diagnostic-{n}' for n in range(9)]},
            {'routes': ['FIX.G01:diagnostic-first'], 'unit': 'FIX.P01'},
            {'routes': ['FIX.G01:diagnostic-first'], 'route': 'FIX.G01:diagnostic-first'},
        ]
        for selectors in cases:
            with self.subTest(selectors=selectors):
                request = {'tool': 'get_table_of_contents', 'arguments': {
                    'publication': 'FIX.LIBRARY', 'expected_snapshot': self.snapshot, **selectors}}
                self.error(self.library.call(request), 'invalid_argument')
                self.assertTrue(validate(request, self.schema['$defs']['request'], self.schema))
        # Every field remains within the authored 2048-character limit;
        # it is the requested collection, not invalid source text, that is too large.
        fields = {'question_answered', 'result_and_use', 'fit_conditions', 'exclusion_conditions',
                  'discriminating_question', 'branch_consequences', 'reuse_or_stop'}
        lines = route_body(tuple(str(n) for n in range(8))).splitlines()
        for index, line in enumerate(lines):
            cells = [cell.strip() for cell in line.split('|')]
            if len(cells) == 4 and cells[1] in fields:
                lines[index] = '| ' + cells[1] + ' | ' + 'Ж' * 2048 + ' |'
        path = self.source / 'corpus/en/FIX.G01.md'
        path.write_text('\n'.join(lines) + '\n')
        newer = self.build()
        activate(self.store, newer, self.snapshot)
        result = self.call('get_table_of_contents', publication='FIX.LIBRARY', expected_snapshot=newer,
                           routes=[f'FIX.G01:diagnostic-{n}' for n in range(8)])
        self.error(result, 'invalid_argument')
        self.assertLessEqual(response_bytes(result), 131072)

    def test_startup_is_optional_compact_complete_and_snapshot_bound(self):
        plain = self.ok(self.call('get_corpus_status'))
        self.assertNotIn('startup', plain)
        request = {'tool': 'get_corpus_status', 'arguments': {'include_guide': True}}
        response = self.library.call(request)
        data = self.ok(response)
        self.valid(request, response)
        self.assertEqual(plain, {key: value for key, value in data.items() if key != 'startup'})
        self.assertLessEqual(response_bytes(response), 65536)
        startup = data['startup']
        self.assertEqual('AOM.Library', startup['publication'])
        self.assertEqual('compact', startup['detail_level'])
        self.assertEqual(65536, startup['max_bytes'])
        self.assertTrue(startup['complete'])
        self.assertIsNone(startup['next_request'])
        self.assertEqual(['OM.G05'], [item['id'] for item in startup['items']])
        guide = startup['items'][0]['data']
        self.assertEqual(GUIDE_BODY, guide['text'])
        self.assertEqual(self.snapshot, guide['citation']['snapshot'])
        self.assertEqual(sha256_bytes(GUIDE_BODY.encode()), guide['selection_sha256'])

    def test_long_startup_guide_counts_status_bytes_and_can_be_completed(self):
        body = '# Large startup guide\n\n' + 'Полный текст 🚀 со всеми условиями.\n' * 1500
        (self.source / 'corpus/en/OM.G05.md').write_text(body)
        newer = self.build()
        activate(self.store, newer, self.snapshot)
        response = self.call('get_corpus_status', include_guide=True)
        self.assertLessEqual(response_bytes(response), 65536)
        data = self.ok(response)['startup']
        self.assertEqual(65536, data['max_bytes'])
        self.assertFalse(data['complete'])
        pieces, requests = [], set()
        for _ in range(32):
            item, = data['items']
            self.assertEqual('ok', item['status'])
            self.assertEqual(sum(map(len, pieces)), item['data']['offset'])
            self.assertEqual(sha256_bytes(body.encode('utf-8')), item['data']['selection_sha256'])
            pieces.append(item['data']['text'])
            if data['complete']:
                self.assertEqual(body, ''.join(pieces))
                self.assertIsNone(data['next_request'])
                break
            request = data['next_request']
            serialized = json.dumps(request, sort_keys=True)
            self.assertNotIn(serialized, requests)
            requests.add(serialized)
            self.assertEqual(newer, request['arguments']['expected_snapshot'])
            self.assertEqual(65536, request['arguments']['max_bytes'])
            response = self.library.call(request)
            self.assertLessEqual(response_bytes(response), 65536)
            self.valid(request, response)
            data = self.ok(response)
        else:
            self.fail('Startup guide continuation failed to finish')

    def test_startup_keeps_the_status_edition_when_active_snapshot_changes(self):
        (self.source / 'corpus/en/OM.G05.md').write_text('# Changed guide\n')
        newer = self.build()
        original = self.library._text
        promoted = False

        def promote_during_read(directory, unit):
            nonlocal promoted
            if not promoted:
                promoted = True
                activate(self.store, newer, self.snapshot)
            return original(directory, unit)

        with patch.object(self.library, '_text', side_effect=promote_during_read), \
                patch('aom.library.active_snapshot', wraps=active_snapshot) as resolve:
            response = self.call('get_corpus_status', include_guide=True)
        startup = self.ok(response)['startup']
        self.assertEqual(1, resolve.call_count)
        self.assertEqual(self.snapshot, response['snapshot'])
        self.assertEqual(GUIDE_BODY, startup['items'][0]['data']['text'])
        self.assertEqual(self.snapshot, startup['items'][0]['data']['citation']['snapshot'])

    def test_missing_startup_guide_is_truthful_without_hiding_corpus_status(self):
        self.selection['units'] = [u for u in self.selection['units'] if u['metadata']['id'] != 'OM.G05']
        self.selection['publications'] = [p for p in self.selection['publications'] if p['id'] != 'AOM.Library']
        newer = self.build()
        activate(self.store, newer, self.snapshot)
        response = self.call('get_corpus_status', include_guide=True)
        data = self.ok(response)
        self.valid({'tool': 'get_corpus_status', 'arguments': {'include_guide': True}}, response)
        self.assertEqual(5, data['completeness']['available_units'])
        startup = data['startup']
        self.assertTrue(startup['complete'])
        self.assertIsNone(startup['next_request'])
        item, = startup['items']
        self.assertEqual('OM.G05', item['id'])
        self.assertEqual('error', item['status'])
        self.assertEqual('not_found', item['error']['code'])
        self.assertNotIn('data', item)

    def test_schema_covers_new_success_errors_and_continuations(self):
        self.assertEqual([], schema_support(self.schema))
        self.assertNotIn('Omitted means full', json.dumps(self.schema))
        self.assertNotIn('omitted detail remains full', self.schema['description'])
        self.assertIn('default to compact detail', self.schema['description'])
        section_detail = self.schema['$defs']['section_read_request']['properties']['arguments']['properties']['detail_level']['description']
        self.assertIn('Omitted means compact', section_detail)
        search_branch = next(b for b in self.schema['$defs']['request']['oneOf']
                             if b.get('properties', {}).get('tool', {}).get('const') == 'search')
        snap_desc = search_branch['properties']['arguments']['properties']['expected_snapshot']['description']
        self.assertIn('active edition', snap_desc)
        self.assertIn('initial search', snap_desc)
        request = self.batch_request(['OM.UNKNOWN', 'OM.P97', 'FIX.P01'], max_bytes=4096)
        texts, completed, _ = self.collect(request)
        self.assertEqual(['OM.UNKNOWN', 'OM.P97', 'FIX.P01'], completed)
        self.assertEqual(UNICODE_BODY, texts['FIX.P01'])


class PublicEfficientReadingTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='aom-public-efficient-reading-')
        cls.addClassCleanup(cls.temp.cleanup)
        cls.store = Path(cls.temp.name) / 'store'
        cls.snapshot = build(ROOT, Path('selections/public.json'), cls.store)['snapshot']
        activate(cls.store, cls.snapshot, None)
        cls.library = Library(cls.store, public_origin='https://efficient.example')

    def test_related_methods_from_authored_conditions_and_source_links(self):
        args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}

        def call(tool, **extra):
            request = {'tool': tool, 'arguments': {**args, **extra}}
            response = self.library.call(request)
            self.assertEqual('ok', response['status'])
            return response['data']

        def to(section, data):
            return next(r for r in data['related_methods'] if r['request']['arguments']['section'] == section)

        pattern = self.library.call({'tool': 'read_pattern', 'arguments': {
            'pattern_id': 'OM.P06', 'expected_snapshot': self.snapshot}})['data']
        from_constraint = to('OM.P13', pattern)
        self.assertEqual('continuation', from_constraint['kind'])
        self.assertEqual('A material unresolved intervention effect warrants an authorized distinguishing trial.',
                         from_constraint['condition'])
        self.assertEqual({'tool': 'read_section', 'arguments': {**args, 'section': 'OM.P13'}}, from_constraint['request'])
        target = self.library.call(from_constraint['request'])['data']
        self.assertTrue(target['complete'])
        self.assertEqual(0, target['offset'])
        self.assertEqual('OM.P13', target['id'])

        authority_section = 'OM.G16:parties-and-authority'
        objection = call('read_section', section='OM.P04:objection-short')
        authority = to(authority_section, objection)
        self.assertEqual('source_link', authority['kind'])
        self.assertEqual({'tool': 'read_section', 'arguments': {**args, 'section': authority_section}},
                         authority['request'])
        authority_read = self.library.call(authority['request'])['data']
        self.assertEqual(authority_section, authority_read['id'])
        self.assertTrue(authority_read['complete'])
        full_evidence = call('read_materials', units=['OM.P04'], max_bytes=131072)['items'][0]['data']
        self.assertEqual(authority, to(authority_section, full_evidence))

        route = call('read_section', section='OM.G18:decision-routes-and-reopen')
        self.assertEqual(141, to('OM.P13', route)['source_line'])
        self.assertEqual('source_link', to('OM.P13', route)['kind'])
        self.assertEqual('OM.G09:release-decision', to('OM.G09:release-decision', route)['request']['arguments']['section'])
        self.assertNotIn('related_methods', call('read_section', section='OM.G18', limit=200))
        self.assertEqual(from_constraint, to('OM.P13', call('get_table_of_contents', unit='OM.P06')))

        batch = call('read_materials', units=['OM.G18', 'OM.P22'], max_bytes=65536)
        self.assertTrue(batch['complete'])
        self.assertEqual('source_link', to('OM.P13', batch['items'][0]['data'])['kind'])
        from_indicators = to('OM.P13', batch['items'][1]['data'])
        self.assertEqual('continuation', from_indicators['kind'])
        self.assertIn('bounded comparison', from_indicators['condition'])
        self.assertEqual('OM.P13', self.library.call(from_indicators['request'])['data']['id'])
        schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())
        self.assertEqual([], validate(batch, schema['$defs']['read_materials_data'], schema))

    def test_related_methods_require_admitted_destinations_and_real_links(self):
        _, handle = self.library._admitted_handle()
        source = handle.units['OM.G18']
        path = handle.entries['OM.P13']['path'].rsplit('/', 1)[-1]
        body = f"""---
path: '[Metadata](../patterns/{path})'
---

~~~markdown
[Fenced example](../patterns/{path})
~~~

Leave `[Code](../patterns/{path})` and ![Image](../patterns/{path}) inert.
[Missing](../patterns/{path}#OM.P13:missing)
[Wrong parent](../patterns/{path}#OM.G09:release-decision)
[Not admitted](../patterns/withdrawn.md)
[External](https://example.org/{path})
[Admitted route](../patterns/{path})
"""
        routes = self.library._related_methods(source, body, handle, self.snapshot)
        self.assertEqual(['Admitted route'], [r['label'] for r in routes])
        pin = routes[0]['request']
        self.assertEqual('OM.P13', self.library.call(pin)['data']['id'])
        pin['arguments']['expected_snapshot'] = '0' * 64
        self.assertEqual('snapshot_mismatch', self.library.call(pin)['error']['code'])

    def test_all_public_toc_sections_offer_pinned_requests_within_response_bound(self):
        args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}

        def toc(**extra):
            response = self.library.call({'tool': 'get_table_of_contents', 'arguments': {**args, **extra}})
            self.assertLessEqual(response_bytes(response), 131072)
            return response

        publication = toc()
        self.assertEqual('ok', publication['status'])
        self.assertEqual(55, len(publication['data']['sections']))
        seen = set()
        for card in publication['data']['sections']:
            response = toc(unit=card['id'])
            self.assertEqual('ok', response['status'])
            for section in response['data']['sections']:
                self.assertEqual({'tool': 'read_section', 'arguments': {**args, 'section': section['id']}},
                                 section['request'])
                seen.add(section['id'])
        self.assertEqual(598, len(seen))
        self.assertIn('OM.G07:operating-roles-and-work', seen)

        sections = toc(unit='OM.G09')['data']['sections']
        release = next(section for section in sections if section['id'] == 'OM.G09:release-decision')
        delivered = self.library.call(release['request'])
        self.assertEqual('ok', delivered['status'])
        self.assertEqual(release['citation'], delivered['data']['citation'])
        missing = self.library.call({'tool': 'read_section', 'arguments': {
            **args, 'section': 'OM.G09:absent-from-this-edition'}})
        self.assertEqual('not_found', missing['error']['code'])
        self.assertEqual('not_found', toc(unit='OM.Z99')['error']['code'])

    def test_public_startup_delivers_canonical_guide_in_single_call(self):
        response = self.library.call({'tool': 'get_corpus_status', 'arguments': {'include_guide': True}})
        self.assertEqual('ok', response['status'], response)
        self.assertLessEqual(response_bytes(response), 65536)
        startup = response['data']['startup']
        self.assertEqual(65536, startup['max_bytes'])
        self.assertTrue(startup['complete'])
        self.assertIsNone(startup['next_request'])
        self.assertEqual(['OM.G05'], [item['id'] for item in startup['items']])
        guide = startup['items'][0]['data']
        full = self.library.call({'tool': 'read_section', 'arguments': {
            'publication': 'AOM.Library', 'section': 'OM.G05', 'expected_snapshot': self.snapshot}})['data']
        self.assertEqual(full['text'], guide['text'])
        self.assertEqual(full['selection_sha256'], guide['selection_sha256'])

    def test_public_startup_continuation_works_under_smaller_budget(self):
        with patch('aom.library.STARTUP_BATCH_BYTES', 8192):
            response = self.library.call({'tool': 'get_corpus_status', 'arguments': {'include_guide': True}})
            self.assertEqual('ok', response['status'], response)
            self.assertLessEqual(response_bytes(response), 8192)
            startup = response['data']['startup']
            self.assertFalse(startup['complete'])
            self.assertEqual(['OM.G05'], [item['id'] for item in startup['items']])
            guide = startup['items'][0]['data']
            pieces = [guide['text']]
            for _ in range(32):
                if startup['complete']:
                    break
                request = startup['next_request']
                self.assertEqual(self.snapshot, request['arguments']['expected_snapshot'])
                self.assertEqual(8192, request['arguments']['max_bytes'])
                response = self.library.call(request)
                self.assertEqual('ok', response['status'], response)
                self.assertLessEqual(response_bytes(response), 8192)
                startup = response['data']
                next_piece = startup['items'][0]['data']
                self.assertEqual(sum(map(len, pieces)), next_piece['offset'])
                pieces.append(next_piece['text'])
            else:
                self.fail('Public startup guide continuation failed to finish')
        full = self.library.call({'tool': 'read_section', 'arguments': {
            'publication': 'AOM.Library', 'section': 'OM.G05', 'expected_snapshot': self.snapshot}})['data']
        self.assertEqual(full['text'], ''.join(pieces))
        self.assertEqual(full['selection_sha256'], guide['selection_sha256'])

    @unittest.skipUnless(SDK, 'Install serving dependencies for actual MCP transport checks.')
    async def test_mcp_discovers_eight_tools_and_delivers_compact_application_response(self):
        from jsonschema import Draft202012Validator

        pinned = {'expected_snapshot': self.snapshot}
        samples = {
            'get_corpus_status': {'include_guide': True},
            'list_publications': {**pinned, 'limit': 1},
            'get_table_of_contents': {**pinned, 'publication': 'AOM.Library'},
            'search': {**pinned, 'query': 'work request', 'detail_level': 'compact'},
            'read_pattern': {**pinned, 'pattern_id': 'OM.P02', 'detail_level': 'compact'},
            'read_section': {**pinned, 'publication': 'AOM.Library', 'section': 'OM.G05'},
            'read_materials': {**pinned, 'publication': 'AOM.Library', 'units': ['OM.G05'],
                               'detail_level': 'compact', 'max_bytes': 4096},
            'backlinks': {**pinned, 'id': 'OM.P02'},
        }
        origin = 'https://efficient.example'
        app = create_app(self.store, public=PublicHosting(origin, burst=1000, rate_per_second=1000))
        async with app.router.lifespan_context(app):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=origin) as http:
                async with streamable_http_client(origin + '/mcp', http_client=http) as (read, write):
                    async with ClientSession(read, write) as client:
                        initialized = await client.initialize()
                        tools = (await client.list_tools()).tools
                        self.assertEqual({'get_corpus_status', 'list_publications', 'get_table_of_contents',
                                          'search', 'read_pattern', 'read_section', 'read_materials', 'backlinks'},
                                         {tool.name for tool in tools})
                        self.assertIn('read_materials', initialized.instructions)
                        for tool in tools:
                            self.assertIn('get_corpus_status(include_guide=true)', tool.description)
                            self.assertLess(len(tool.description), 1200)
                            with self.subTest(input_schema=tool.name):
                                schema = tool.input_schema
                                Draft202012Validator.check_schema(schema)
                                # Validate with only the schema sent by MCP. A reference
                                # into the server's unpublished contract cannot work here.
                                Draft202012Validator(schema).validate(samples[tool.name])
                                pending = [schema]
                                while pending:
                                    node = pending.pop()
                                    if isinstance(node, list):
                                        pending.extend(node)
                                    elif isinstance(node, dict):
                                        if '$ref' in node:
                                            reference = node['$ref']
                                            self.assertTrue(reference == '#' or reference.startswith('#/'), reference)
                                            target = schema
                                            for component in reference[2:].split('/') if reference != '#' else []:
                                                key = component.replace('~1', '/').replace('~0', '~')
                                                self.assertIn(key, target, reference)
                                                target = target[key]
                                        pending.extend(node.values())
                                if tool.name == 'read_section':
                                    detail_desc = schema['properties']['detail_level']['description']
                                    self.assertNotIn('Omitted means full', detail_desc)
                                    self.assertIn('Omitted means compact', detail_desc)
                                if tool.name == 'search':
                                    snap_desc = schema['properties']['expected_snapshot']['description']
                                    self.assertIn('active edition', snap_desc)
                                    self.assertIn('initial search', snap_desc)
                                if tool.name == 'read_materials':
                                    self.assertEqual('object', schema['type'])
                                    self.assertEqual({'publication', 'units', 'expected_snapshot'}, set(schema['required']))
                                    self.assertEqual({'publication', 'units', 'expected_snapshot', 'detail_level',
                                                      'max_bytes', 'cursor'}, set(schema['properties']))
                                    self.assertEqual('array', schema['properties']['units']['type'])
                        status = await client.call_tool('get_corpus_status', {})
                        self.assertFalse(status.is_error)
                        self.assertIsNone(status.structured_content)
                        self.assertEqual(1, len(status.content))
                        status_body = json.loads(status.content[0].text)
                        self.assertLess(len(status_body['client_guidance']), 1200)
                        self.assertEqual(EDITORIAL_GUIDANCE, status_body['editorial_guidance'])
                        started = await client.call_tool('get_corpus_status', {'include_guide': True})
                        self.assertFalse(started.is_error)
                        self.assertIsNone(started.structured_content)
                        self.assertEqual(1, len(started.content))
                        self.assertLessEqual(len(started.content[0].text.encode('utf-8')), 45000)
                        started_body = json.loads(started.content[0].text)
                        startup = started_body['data']['startup']
                        self.assertTrue(startup['complete'])
                        self.assertNotIn('client_guidance', started_body)
                        self.assertEqual(EDITORIAL_GUIDANCE, started_body['editorial_guidance'])
                        arguments = {'publication': 'AOM.Library', 'units': ['OM.G05'],
                                     'expected_snapshot': self.snapshot, 'max_bytes': 65536}
                        result = await client.call_tool('read_materials', arguments)
                        self.assertFalse(result.is_error)
                        self.assertIsNone(result.structured_content)
                        self.assertEqual(1, len(result.content))
                        self.assertLessEqual(len(result.content[0].text.encode('utf-8')), 65536)
                        result_body = json.loads(result.content[0].text)
                        self.assertEqual('compact', result_body['data']['detail_level'])
                        self.assertEqual('OM.G05', result_body['data']['items'][0]['id'])
                        self.assertNotIn('client_guidance', result_body)
                        request = {**arguments, 'units': ['OM.G09'], 'max_bytes': 8192}
                        text, next_offset = '', 0
                        while request:
                            response = await client.call_tool('read_materials', request)
                            self.assertFalse(response.is_error)
                            wire = response.content[0].text
                            self.assertLessEqual(len(wire.encode('utf-8')), 8192)
                            body = json.loads(wire)
                            page = body['data']['items'][0]['data']
                            self.assertEqual(next_offset, page['offset'])
                            text += page['text']
                            next_offset = page['next_offset']
                            if body['data']['complete']:
                                self.assertNotIn('client_guidance', body)
                                self.assertEqual(page['selection_sha256'], sha256_bytes(text.encode('utf-8')))
                                self.assertIsNone(body['data']['next_request'])
                                break
                            self.assertIn('data.next_request', body['client_guidance'])
                            following = body['data']['next_request']
                            self.assertEqual('read_materials', following['tool'])
                            self.assertEqual(self.snapshot, following['arguments']['expected_snapshot'])
                            self.assertGreater(next_offset, page['offset'])
                            request = following['arguments']


if __name__ == '__main__':
    unittest.main()
