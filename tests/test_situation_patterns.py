"""Situation choices cannot redefine, promote or replace a literal result."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from aom.admission import policy_record, record_disposition
from aom.build import build
from aom.library import Library
from aom.situations import RULES_PATH, fit_digest, situation_suggestions
from aom.store import activate
from scripts.check_engineering_contracts import validate


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = {
    'OM.P01': ('How do I recover the original intent of a request?',),
    'OM.P05': ('How do the premises support the claim?',),
    'OM.P03': ('What will the recipient accept before we start work?',),
    'OM.P11': ('They accepted only part of the order. Which obligations can we close?',),
    'OM.P04': ('Which records can we trust?',),
    'OM.P06': ('Why are shipments delayed?',),
    'OM.P07': ('Can we start with incomplete inputs?',),
    'OM.P08': ('Two queues share equipment. Can we release more jobs?',),
    'OM.P09': ('Which delivery date can we promise?',),
    'OM.P10': ('Which orders will the rush job displace?',),
    'OM.P12': ('Defer delivery or use another supplier?',),
    'OM.P13': ('Should we retain the pilot schedule?',),
    'OM.P14': ('Support calls are missing from our timesheet.',),
    'OM.P15': ('We sent the ticket. Who took over?',),
    'OM.P02': ('What problem would this new feature solve?',),
    'OM.P16': ('Which method should we choose for the task?',),
    'OM.P17': ('Map the process across departments.',),
    'OM.P18': ('Who reads the report?',),
    'OM.P19': ('Do they follow the new procedure?',),
    'OM.P20': ('When should we restart after the alert?',),
    'OM.P21': ('Can we add a project with the same specialists?',),
    'OM.P22': ('How should we choose operating metrics and targets for our service?',),
}


class SituationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.store = Path(temp.name)
        manifest = build(ROOT, Path('selections/public.json'), cls.store)
        cls.snapshot = manifest['snapshot']
        cls.entries = {row['id']: row for row in manifest['content_identity']['admitted_entries']}
        activate(cls.store, cls.snapshot, None)
        cls.lib = Library(cls.store)
        cls.schema = json.loads((ROOT/'schemas/application-contract.schema.json').read_bytes())

    def search(self, query, **options):
        return self.lib.call({'tool': 'search', 'arguments': {
            'query': query, 'expected_snapshot': self.snapshot, **options}})

    def suggestions(self, query, **options):
        result = self.search(query, **options)
        self.assertEqual('ok', result['status'])
        return result['data']['situation_suggestions']

    def test_conditions_come_only_from_the_admitted_pattern(self):
        vocabulary = json.loads(RULES_PATH.read_bytes())['units']
        self.assertEqual(set(self.entries), set(vocabulary))
        pattern_ids = {k for k, e in self.entries.items() if e['metadata']['kind'] == 'pattern'}
        self.assertEqual(pattern_ids, set(EXAMPLES))
        for uid, entry in self.entries.items():
            meta = entry['metadata']
            with self.subTest(uid=uid):
                self.assertEqual(fit_digest(meta), vocabulary[uid]['fit_sha256'])
                self.assertEqual(meta['kind'], vocabulary[uid]['kind'])
                self.assertLessEqual(set(vocabulary[uid]), {'kind', 'rules', 'exclude', 'focus', 'fit_sha256', 'en_terms'})
        for uid, examples in EXAMPLES.items():
            meta = self.entries[uid]['metadata']
            for query in examples:
                with self.subTest(uid=uid, query=query):
                    v = self.suggestions(query, kind='pattern')
                    self.assertEqual([], validate(v, self.schema['$defs']['situation_suggestions'], self.schema))
                    self.assertEqual('en', v['language'])
                    items = {c['unit']: c for c in v['candidates']}
                    self.assertIn(uid, items)
                    self.assertEqual('pattern', items[uid]['kind'])
                    self.assertEqual(meta['title'], items[uid]['title'])
                    self.assertEqual(meta['applicability'], items[uid]['when'])
                    self.assertEqual(meta['receiving_result'], items[uid]['work_product'])
                    args = items[uid]['request']['arguments']
                    self.assertEqual({'section': uid, 'publication': 'AOM.Library',
                                      'expected_snapshot': self.snapshot}, args)

    def test_new_urgent_task_finds_the_priority_decision(self):
        for query in ('What do we do when a new urgent task comes in?',):
            with self.subTest(query=query):
                first = self.suggestions(query)['candidates'][0]
                self.assertEqual('OM.P10', first['unit'])
                self.assertEqual(self.snapshot, first['request']['arguments']['expected_snapshot'])

    def test_exact_id_title_and_section_bypass_situation_search(self):
        for uid, entry in self.entries.items():
            for query in (uid, entry['metadata']['title']):
                with self.subTest(query=query):
                    data = self.search(query, limit=1)['data']
                    self.assertEqual(uid, data['results'][0]['id'])
                    self.assertNotIn('situation_suggestions', data)
        for query in ('OM.P15:procedure', 'OM.P15:missing', 'OM.P03', 'Procedure'):
            self.assertNotIn('situation_suggestions', self.search(query)['data'])
        self.assertNotIn('situation_suggestions', self.search('OM.P15', topic='flow-capacity')['data'])

    def test_first_page_only_and_no_change_to_literal_hits_or_cursor(self):
        query = "forecast promise"
        data = self.search(query, limit=1)['data']
        self.assertTrue(data['next_cursor'])
        self.assertTrue(data.pop('situation_suggestions')['candidates'])
        # Availability of the optional matcher must not affect literal search.
        with patch('aom.situations._index', side_effect=FileNotFoundError):
            fallback = self.search(query, limit=1)['data']
            self.assertEqual(data['results'], fallback['results'])
            self.assertEqual(data['total_matches'], fallback['total_matches'])
            self.assertEqual(data['next_cursor'], fallback['next_cursor'])
        page = self.search(query, limit=1, cursor=data['next_cursor'])['data']
        self.assertNotIn('situation_suggestions', page)
        self.assertEqual(data['total_matches'], page['total_matches'])

    def test_ambiguity_and_filters(self):
        deciding = self.suggestions('When is work done?')
        self.assertEqual('clarify', deciding['status'])
        self.assertEqual([], deciding['candidates'])
        self.assertEqual('OM.P03', self.suggestions(
            'When is work done? Agree what the recipient will accept before we start work.')['candidates'][0]['unit'])
        self.assertEqual('OM.P11', self.suggestions(
            'When is work done? They accepted part of the order. Can we close it?')['candidates'][0]['unit'])
        query = 'The work went missing. Untracked timesheet hours, and we sent the ticket without knowing who took over.'
        v = self.suggestions(query)
        self.assertEqual({'OM.P14', 'OM.P15'}, {row['unit'] for row in v['candidates']})
        self.assertEqual('clarify', v['status'])
        self.assertTrue(v['question'].endswith('?'))
        self.assertEqual(['OM.P14'], [x['unit'] for x in
                         self.suggestions(query, topic='flow-capacity', kind='pattern')['candidates']])
        guide_sugg = self.suggestions('Administrative case and transaction processing, expense reimbursement', kind='guide')
        self.assertEqual('suggested', guide_sugg['status'])
        self.assertTrue(all(c['kind'] == 'guide' for c in guide_sugg['candidates']))
        self.assertIn('OM.G16', [c['unit'] for c in guide_sugg['candidates']])
        undecided = self.suggestions('Our request is stuck. What should we check?')
        self.assertEqual('clarify', undecided['status'])
        self.assertEqual([], undecided['candidates'])
        self.assertTrue(undecided['question'])
        waiting = self.suggestions('The ticket is waiting for approval.')
        self.assertEqual('clarify', waiting['status'])
        self.assertEqual([], waiting['candidates'])
        self.assertTrue(waiting['question'])
        self.assertEqual('clarify', self.suggestions('Why is my request stuck?')['status'])
        answered = self.suggestions('Our request is stuck. We sent the ticket, and nobody knows who took over.')
        self.assertEqual('suggested', answered['status'])
        self.assertEqual('OM.P15', answered['candidates'][0]['unit'])

    def test_off_topic_and_known_boundaries(self):
        for query in ('Когда ближайшее полнолуние?', 'Who wrote War and Peace?',
                      'What is the weather forecast for Friday?', 'Which method is best for baking bread?',
                      'The weather forecast promises rain on Friday.', 'Прогноз погоды обещает снег к пятнице?',
                      'Сколько разных цифр в числе 1024?', 'Why did my request time out?',
                      'Время на звонки уже вошло в оценку работы.',
                      'Заявку приняли в очередь. Согласованный срок проверки завтра.',
                      'Не срочный заказ, сдвинуть на завтра?'):
            with self.subTest(query=query):
                data = self.suggestions(query)
                self.assertEqual('no_match', data['status'])
                self.assertEqual([], data['candidates'])
                self.assertTrue(data['message'])
                self.assertNotIn("question", data)

    def test_specificity_deduplication_and_upper_bound(self):
        query = ('Our reports disagree. Urgent jobs displace orders. We must promise a date. '
                 'Who uses the report? What should we keep after the pilot?')
        v = self.suggestions(query)
        self.assertEqual(3, len(v['candidates']))
        self.assertEqual(3, len({c['unit'] for c in v['candidates']}))
        self.assertEqual('suggested', v['status'])
        self.assertNotIn('question', v)
        self.assertEqual(v, self.suggestions(query))

    def test_missing_or_changed_applicability_cannot_borrow_a_rule(self):
        meta = deepcopy(self.entries['OM.P14'])
        meta['metadata']['applicability'] = 'Changed.'
        for subset in ({}, {'OM.P14': meta}):
            with self.subTest(subset=list(subset)):
                v = situation_suggestions('Untracked work', self.snapshot, subset)
                self.assertEqual([], v['candidates'])

    def test_limits_and_publication_policy_apply_before_suggestions(self):
        for query, kwargs in [('x ' * 35, {}), ('untracked work', {'expected_snapshot': 'a' * 64})]:
            self.assertEqual('error', self.search(query, **kwargs)['status'])
        def decide(disposition):
            record_disposition(self.store, self.snapshot, disposition, reason='Constructed test.',
                               decision_ref='test:situation', expected_revision=policy_record(self.store)['revision'])
        self.addCleanup(decide, 'available')
        for disposition in ('withdrawn_from_discovery', 'unavailable'):
            decide(disposition)
            reply = self.search('Untracked work')
            self.assertEqual("unavailable", reply["error"]["code"])
            self.assertNotIn("data", reply)

    def test_all_five_kinds_are_indexed_in_sqlite_and_suppress_default_empty_recovery(self):
        from contextlib import closing
        import sqlite3
        index_path = self.store / 'snapshots' / self.snapshot / 'index.sqlite'
        with closing(sqlite3.connect(index_path.as_uri() + '?mode=ro', uri=True)) as conn:
            count = conn.execute("SELECT COUNT(*) FROM situation_cards").fetchone()[0]
        self.assertEqual(55, count)
        probes = (
            ('processing administrative claims and customer record corrections', 'OM.G16', 'guide'),
            ('local squad autonomy versus central oversight governance', 'OM.T02', 'tradeoff'),
            ('why rigid KPI quotas distort honest reporting', 'OM.M13', 'model'),
            ('case study of release schedule recovery across shared verification windows', 'OM.C01', 'case'),
            ('telemetry signals across software deployment pipelines', 'OM.G18', 'guide'),
            ('walkthrough of batched deployment flow signals', 'OM.C04', 'case'),
        )
        for query, expected_uid, expected_kind in probes:
            with self.subTest(query=query):
                res = self.search(query)
                self.assertEqual('ok', res['status'])
                data = res['data']
                sugg = data['situation_suggestions']
                self.assertEqual([], validate(sugg, self.schema['$defs']['situation_suggestions'], self.schema))
                self.assertEqual('suggested', sugg['status'])
                by_id = {c['unit']: c for c in sugg['candidates']}
                self.assertIn(expected_uid, by_id)
                self.assertEqual(expected_kind, by_id[expected_uid]['kind'])
                self.assertNotIn('recovery', data)
                self.assertNotIn('browse_questions', data)
                self.assertNotIn('situation_entries', data)

    def test_phase2_quorum_bm25_rescues_multiword_english_and_supports_paging(self):
        query = 'reconciling scope forecasts and reliable promises'
        first = self.search(query, limit=1)
        self.assertEqual('ok', first['status'])
        self.assertGreater(first['data']['total_matches'], 1)
        self.assertTrue(first['data']['next_cursor'])
        second = self.search(query, limit=1, cursor=first['data']['next_cursor'])
        self.assertEqual('ok', second['status'])
        self.assertEqual(first['data']['total_matches'], second['data']['total_matches'])
        self.assertNotEqual(first['data']['results'][0]['id'], second['data']['results'][0]['id'])
        self.assertNotIn('situation_suggestions', second['data'])

    def test_operational_release_flow_queries_surface_target_methods_without_bibliography_first(self):
        cases = (
            ('release pipeline', {}, {'OM.P17'}),
            ('production line release', {}, {'OM.P17', 'OM.G09'}),
            ('batch size lead time', {}, {'OM.P08', 'OM.P04'}),
            ('cache reuse checks', {}, {'OM.M10'}),
            ('software release workflow', {'topic': 'software-operations'}, {'OM.G09', 'OM.P17'}),
            ('choose operating metrics and KPIs without gaming', {}, {'OM.P22'}),
            ('quarterly period review after a policy change with diverging metrics', {}, {'OM.P20'}),
            ('DORA deployment frequency change lead time CFR DRR telemetry', {}, {'OM.G18', 'OM.C04', 'OM.P22'}),
            ('EU DORA Regulation 2022/2554 emergency hotfix change evidence', {}, {'OM.G18', 'OM.G07', 'OM.P11'}),
            ('Scrum PBI versus Kanban work item SLE and flaky test rate', {}, {'OM.G18'}),
            ('AI coding faster but release lead time increased', {}, {'OM.M08', 'OM.G18', 'OM.C04'}),
            ('outage resolved but queue backlog does not shrink', {}, {'OM.P06', 'OM.M02'}),
            ('customers keep messaging back after ticket closed', {}, {'OM.M05', 'OM.P04', 'OM.P18'}),
            ('high sprint velocity but features still miss release date', {}, {'OM.P09', 'OM.M04'}),
        )
        for query, opts, expected_any in cases:
            with self.subTest(query=query, opts=opts):
                res = self.search(query, **opts)
                self.assertEqual('ok', res['status'])
                data = res['data']
                result_ids = [r['id'] for r in data['results'][:3]]
                if result_ids:
                    self.assertNotEqual('OM.G08', result_ids[0])
                sugg = data['situation_suggestions']
                self.assertEqual([], validate(sugg, self.schema['$defs']['situation_suggestions'], self.schema))
                self.assertEqual('suggested', sugg['status'])
                sugg_ids = [c['unit'] for c in sugg['candidates'][:3]]
                if opts.get('topic') == 'software-operations':
                    self.assertTrue(sugg.get('matched_across_library'))
                    self.assertIn('OM.P17', sugg_ids)
                    self.assertEqual(['OM.G09'], [r['id'] for r in data['results']])
                else:
                    self.assertNotIn('matched_across_library', sugg)
                self.assertTrue(set(result_ids + sugg_ids) & expected_any)
