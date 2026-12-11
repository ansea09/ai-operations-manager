"""Discover and read an administrative profile without a local client skill."""
from pathlib import Path
import json
import tempfile
import unittest

from aom.build import build
from aom.library import Library
from aom.discovery import search_recovery
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]


class CaseTransactionProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        store = Path(cls.temp.name) / 'store'
        cls.snapshot = build(ROOT, ROOT / 'selections/public.json', store)['snapshot']
        activate(store, cls.snapshot, None)
        cls.library = Library(store)

    def call(self, tool, **arguments):
        return self.library.call({'tool': tool, 'arguments': arguments})

    def test_reader_wording_offers_pinned_profile_without_rewriting_input(self):
        for query in ('Our expense reimbursement was approved but has not arrived.',
                      'How do we handle an access request with incomplete evidence?',
                      'The payment instruction timed out; can we send it again?',
                      'Что делать с заявкой на доступ?',
                      'Нужно проверить возмещение расходов'):
            with self.subTest(query=query):
                result = self.call('search', query=query, expected_snapshot=self.snapshot)
                self.assertEqual('ok', result['status'])
                recovery = result['data']['recovery']
                self.assertEqual(query, recovery['effective_query'])
                entry = next(x for x in recovery['entry_terms'] if x['id'] == 'case-transaction')
                self.assertEqual(['OM.G16'], entry['source_sections'])
                for suggestion in recovery['suggestions']:
                    if suggestion.get('entry_id') != 'case-transaction':
                        continue
                    found = self.library.call(suggestion['request'])
                    self.assertEqual(self.snapshot, suggestion['request']['arguments']['expected_snapshot'])
                    self.assertEqual('OM.G16', found['data']['results'][0]['id'])

    def test_profile_filter_recovers_shared_method_and_complete_guide(self):
        result = self.call('search', query='OM.P04', kind='pattern', topic='case-transaction',
                           limit=3, detail_level='full', expected_snapshot=self.snapshot)['data']
        self.assertEqual([], result['results'])
        retry, guide = result['filter_context']['suggestions']
        self.assertEqual({'query':'OM.P04', 'kind':'pattern', 'limit':3, 'detail_level':'full',
                          'expected_snapshot':self.snapshot}, retry['request']['arguments'])
        found = self.library.call(retry['request'])
        self.assertEqual(['OM.P04'], [r['id'] for r in found['data']['results']])
        reading = self.library.call(guide['request'])['data']
        self.assertEqual('OM.G16', reading['id'])
        self.assertTrue(reading['complete'])
        self.assertEqual((ROOT/'corpus/en/overview/case-transaction-operations.md').read_text(), reading['text'])

    def test_entry_is_unavailable_without_its_source_and_ambiguous_words_do_not_select_it(self):
        dictionary = json.loads((ROOT/'corpus/en/contracts/search-entry-terms.json').read_text())
        sections = {s for e in dictionary['entries'] for s in e['source_sections']}
        for query in ('case', 'transaction', 'database transaction isolation', 'suitcase repair'):
            recovery = search_recovery({'query':query}, self.snapshot, empty=True, available_sections=sections)
            self.assertNotIn('case-transaction', [x['id'] for x in recovery['entry_terms']])
        unavailable = search_recovery({'query':'expense reimbursement'}, self.snapshot,
                                       empty=True, available_sections=sections-{'OM.G16'})
        self.assertNotIn('case-transaction', [x['id'] for x in unavailable['entry_terms']])

    def test_software_request_keeps_domain_choice_with_reader(self):
        data = self.call('search', query='Is our access request software release ready?',
                         expected_snapshot=self.snapshot)['data']
        recovery = data['recovery']
        entry = next(x for x in recovery['entry_terms'] if x['id'] == 'case-transaction')
        self.assertIn('software release belongs in Software Operations', entry['boundary'])
        routes = {x['section'] for x in recovery['suggestions'] if x['kind'] == 'question_route'}
        self.assertTrue({'OM.G09:choose-the-method','OM.G16'} <= routes)
