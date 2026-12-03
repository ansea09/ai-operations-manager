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
from aom.situations import RULES_PATH, fit_digest, pattern_suggestions
from aom.store import activate
from scripts.check_engineering_contracts import validate


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = {
    'OM.P01': ('What will the recipient accept before we start work?',
               'Как до начала работы согласовать, какой результат примет заказчик?'),
    'OM.P08': ('They accepted only part of the order. Which obligations can we close?',
               'Заказчик принял только часть заказа. Что можно закрыть?'),
    'OM.P02': ('Which records can we trust?', 'Два показателя противоречат друг другу.'),
    'OM.P03': ('Why are shipments delayed?', 'Почему отгрузки опаздывают?'),
    'OM.P04': ('Can we start with incomplete inputs?', 'Можно начинать, если исходных данных пока нет?'),
    'OM.P05': ('Two queues share equipment. Can we release more jobs?', 'Один стенд на две очереди. Сколько запускать?'),
    'OM.P06': ('Which delivery date can we promise?', 'Какой срок обещать клиенту?'),
    'OM.P07': ('Which orders will the rush job displace?', 'Что придётся отложить ради срочного заказа?'),
    'OM.P09': ('Defer delivery or use another supplier?', 'Отдать заказ частями или привлечь другого поставщика?'),
    'OM.P10': ('Should we retain the pilot schedule?', 'Сохранить ли график после пилота?'),
    'OM.P11': ('Support calls are missing from our timesheet.', 'Работу сделали, но в отчёте её нет.'),
    'OM.P12': ('We sent the ticket. Who took over?', 'Задачу передали. Непонятно, кто её принял.'),
    'OM.P13': ('What problem would this new feature solve?', 'Зачем команде новый экран?'),
    'OM.P14': ('Which method should we choose for the task?', 'Как выбрать метод для этой задачи?'),
    'OM.P15': ('Map the process across departments.', 'Как проследить путь заявки до результата для клиента?'),
    'OM.P16': ('Who reads the report?', 'Кто пользуется отчётом после сдачи?'),
    'OM.P17': ('Do they follow the new procedure?', 'Сотрудники соблюдают новый регламент после обучения?'),
    'OM.P18': ('When should we restart after the alert?', 'Когда возобновлять работу после сигнала?'),
    'OM.P19': ('Can we add a project with the same specialists?', 'Можно запустить проект с учётом прежних обязательств?'),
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
        return result['data']['pattern_suggestions']

    def test_conditions_come_only_from_the_admitted_pattern(self):
        vocabulary = json.loads(RULES_PATH.read_bytes())['patterns']
        pattern_ids = {k for k, e in self.entries.items() if e['metadata']['kind'] == 'pattern'}
        self.assertEqual(pattern_ids, set(EXAMPLES))
        self.assertEqual(pattern_ids, set(vocabulary))
        for uid, examples in EXAMPLES.items():
            meta = self.entries[uid]['metadata']
            with self.subTest(uid=uid):
                self.assertEqual(fit_digest(meta), vocabulary[uid]['fit_sha256'])
                self.assertLessEqual(set(vocabulary[uid]), {'rules', 'exclude', 'focus', 'fit_sha256'})
            for language, query in zip(('en', 'ru'), examples):
                with self.subTest(uid=uid, query=query):
                    v = self.suggestions(query, kind='pattern')
                    self.assertEqual([], validate(v, self.schema['$defs']['pattern_suggestions'], self.schema))
                    self.assertEqual(language, v['language'])
                    items = {c['unit']: c for c in v['candidates']}
                    self.assertIn(uid, items)
                    self.assertEqual(meta['title'], items[uid]['title'])
                    self.assertEqual(meta['applicability'], items[uid]['when'])
                    args = items[uid]['request']['arguments']
                    self.assertEqual({'section': uid, 'publication': 'AOM.Library',
                                      'expected_snapshot': self.snapshot}, args)

    def test_exact_id_title_and_section_bypass_situation_search(self):
        for uid, entry in self.entries.items():
            for query in (uid, entry['metadata']['title']):
                with self.subTest(query=query):
                    data = self.search(query, limit=1)['data']
                    self.assertEqual(uid, data['results'][0]['id'])
                    self.assertNotIn('pattern_suggestions', data)
        for query in ('OM.P12:procedure', 'OM.P12:missing', 'OM.P01', 'Procedure'):
            self.assertNotIn('pattern_suggestions', self.search(query)['data'])
        self.assertNotIn('pattern_suggestions', self.search('OM.P12', topic='flow-capacity')['data'])

    def test_first_page_only_and_no_change_to_literal_hits_or_cursor(self):
        query = "forecast promise"
        data = self.search(query, limit=1)['data']
        self.assertTrue(data['next_cursor'])
        self.assertTrue(data.pop('pattern_suggestions')['candidates'])
        # Availability of the optional matcher must not affect literal search.
        with patch('aom.situations._index', side_effect=FileNotFoundError):
            self.assertEqual(data, self.search(query, limit=1)['data'])
        page = self.search(query, limit=1, cursor=data['next_cursor'])['data']
        self.assertNotIn('pattern_suggestions', page)
        self.assertEqual(data['total_matches'], page['total_matches'])

    def test_ambiguity_and_filters(self):
        deciding = self.suggestions('Что считать готовым?')
        self.assertEqual('clarify', deciding['status'])
        self.assertEqual([], deciding['candidates'])
        self.assertEqual('OM.P01', self.suggestions(
            'Что считать готовым? До запуска согласуем результат.')['candidates'][0]['unit'])
        self.assertEqual('OM.P08', self.suggestions(
            'Что считать готовым? Клиент подписал акт. Закрыть заказ?')['candidates'][0]['unit'])
        query = 'Не учли работу. Передали заявку, но неясно кто отвечает.'
        v = self.suggestions(query)
        self.assertEqual({'OM.P11', 'OM.P12'}, {row['unit'] for row in v['candidates']})
        self.assertEqual('clarify', v['status'])
        self.assertTrue(v['question'].endswith('?'))
        self.assertEqual(['OM.P11'], [x['unit'] for x in
                         self.suggestions(query, topic='flow-capacity')['candidates']])
        self.assertNotIn('pattern_suggestions', self.search(query, kind='guide')['data'])
        undecided = self.suggestions('У нас заявка зависла. Что проверить?')
        self.assertEqual('clarify', undecided['status'])
        self.assertEqual([], undecided['candidates'])
        self.assertTrue(undecided['question'])
        waiting = self.suggestions('Передали заявку на согласование, но ответа нет.')
        self.assertEqual('clarify', waiting['status'])
        self.assertEqual([], waiting['candidates'])
        self.assertTrue(waiting['question'])
        self.assertEqual('clarify', self.suggestions('Why is my request stuck?')['status'])
        answered = self.suggestions('Заявка зависла. Отправили заявку, неясно, кто принял работу.')
        self.assertEqual('suggested', answered['status'])
        self.assertEqual('OM.P12', answered['candidates'][0]['unit'])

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
        self.assertEqual('clarify', v['status'])
        self.assertTrue(v['question'].endswith('?'))
        self.assertEqual(v, self.suggestions(query))

    def test_missing_or_changed_applicability_cannot_borrow_a_rule(self):
        meta = deepcopy(self.entries['OM.P11'])
        meta['metadata']['applicability'] = 'Changed.'
        for subset in ({}, {'OM.P11': meta}):
            with self.subTest(subset=list(subset)):
                v = pattern_suggestions('Untracked work', self.snapshot, subset)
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
