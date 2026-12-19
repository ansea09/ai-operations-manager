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
    'OM.P01': ('How do I recover the original intent of a request?', 'Как восстановить исходную цель просьбы?'),
    'OM.P05': ('How do the premises support the claim?', 'Как обосновать тезис из этих посылок?'),
    'OM.P03': ('What will the recipient accept before we start work?',
               'Как до начала работы согласовать, какой результат примет заказчик?'),
    'OM.P11': ('They accepted only part of the order. Which obligations can we close?',
               'Заказчик принял только часть заказа. Что можно закрыть?'),
    'OM.P04': ('Which records can we trust?', 'Два показателя противоречат друг другу.'),
    'OM.P06': ('Why are shipments delayed?', 'Почему отгрузки опаздывают?'),
    'OM.P07': ('Can we start with incomplete inputs?', 'Можно начинать, если исходных данных пока нет?'),
    'OM.P08': ('Two queues share equipment. Can we release more jobs?', 'Один стенд на две очереди. Сколько запускать?'),
    'OM.P09': ('Which delivery date can we promise?', 'Какой срок обещать клиенту?'),
    'OM.P10': ('Which orders will the rush job displace?', 'Что придётся отложить ради срочного заказа?'),
    'OM.P12': ('Defer delivery or use another supplier?', 'Отдать заказ частями или привлечь другого поставщика?'),
    'OM.P13': ('Should we retain the pilot schedule?', 'Сохранить ли график после пилота?'),
    'OM.P14': ('Support calls are missing from our timesheet.', 'Работу сделали, но в отчёте её нет.'),
    'OM.P15': ('We sent the ticket. Who took over?', 'Задачу передали. Непонятно, кто её принял.'),
    'OM.P02': ('What problem would this new feature solve?', 'Зачем команде новый экран?'),
    'OM.P16': ('Which method should we choose for the task?', 'Как выбрать метод для этой задачи?'),
    'OM.P17': ('Map the process across departments.', 'Как проследить путь заявки до результата для клиента?'),
    'OM.P18': ('Who reads the report?', 'Кто пользуется отчётом после сдачи?'),
    'OM.P19': ('Do they follow the new procedure?', 'Сотрудники соблюдают новый регламент после обучения?'),
    'OM.P20': ('When should we restart after the alert?', 'Когда возобновлять работу после сигнала?'),
    'OM.P21': ('Can we add a project with the same specialists?', 'Можно запустить проект с учётом прежних обязательств?'),
    'OM.P22': ('How should we choose operating metrics and targets for our service?', 'Как выбрать и настроить систему показателей и целей для сервиса?'),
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
                self.assertLessEqual(set(vocabulary[uid]), {'kind', 'rules', 'exclude', 'focus', 'fit_sha256', 'en_terms', 'ru_terms'})
        for uid, examples in EXAMPLES.items():
            meta = self.entries[uid]['metadata']
            for language, query in zip(('en', 'ru'), examples):
                with self.subTest(uid=uid, query=query):
                    v = self.suggestions(query, kind='pattern')
                    self.assertEqual([], validate(v, self.schema['$defs']['situation_suggestions'], self.schema))
                    self.assertEqual(language, v['language'])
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
        for query in ('What do we do when a new urgent task comes in?',
                      'Добавили новую срочную задачу. Что делать?'):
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
        deciding = self.suggestions('Что считать готовым?')
        self.assertEqual('clarify', deciding['status'])
        self.assertEqual([], deciding['candidates'])
        self.assertEqual('OM.P03', self.suggestions(
            'Что считать готовым? До запуска согласуем результат.')['candidates'][0]['unit'])
        self.assertEqual('OM.P11', self.suggestions(
            'Что считать готовым? Клиент подписал акт. Закрыть заказ?')['candidates'][0]['unit'])
        query = 'Не учли работу. Передали заявку, но неясно кто отвечает.'
        v = self.suggestions(query)
        self.assertEqual({'OM.P14', 'OM.P15'}, {row['unit'] for row in v['candidates']})
        self.assertEqual('clarify', v['status'])
        self.assertTrue(v['question'].endswith('?'))
        self.assertEqual(['OM.P14'], [x['unit'] for x in
                         self.suggestions(query, topic='flow-capacity', kind='pattern')['candidates']])
        guide_sugg = self.suggestions('Обработка административных дел и транзакций, компенсация расходов', kind='guide')
        self.assertEqual('suggested', guide_sugg['status'])
        self.assertTrue(all(c['kind'] == 'guide' for c in guide_sugg['candidates']))
        self.assertIn('OM.G16', [c['unit'] for c in guide_sugg['candidates']])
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
            ('Обработка административных дел и транзакций, компенсация расходов', 'OM.G16', 'guide'),
            ('Локальная автономия команд или общий контроль и надзор?', 'OM.T02', 'tradeoff'),
            ('Почему жёсткие KPI и плановые цели искажают отчётность?', 'OM.M13', 'model'),
            ('Пример разбора восстановления релиза при общем тестировании', 'OM.C01', 'case'),
            ('Телеметрия конвейера поставки ПО и сигналов сервиса', 'OM.G18', 'guide'),
            ('Сквозной разбор сигналов потока и пакетной выкладки ПО', 'OM.C04', 'case'),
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
            ('производственная линия релизов', {}, {'OM.P17'}),
            ('release pipeline', {}, {'OM.P17'}),
            ('production line release', {}, {'OM.P17', 'OM.G09'}),
            ('batch size lead time', {}, {'OM.P08', 'OM.P04'}),
            ('cache reuse checks', {}, {'OM.M10'}),
            ('software release workflow', {'topic': 'software-operations'}, {'OM.G09', 'OM.P17'}),
            ('choose operating metrics and KPIs without gaming', {}, {'OM.P22'}),
            ('как выбрать систему метрик и целей для команды', {}, {'OM.P22'}),
            ('quarterly period review after a policy change with diverging metrics', {}, {'OM.P20'}),
            ('разобрать итоги квартала и разнонаправленные показатели после смены политики', {}, {'OM.P20'}),
            ('DORA deployment frequency change lead time CFR DRR telemetry', {}, {'OM.G18', 'OM.C04', 'OM.P22'}),
            ('настроить DORA метрики поставки и время восстановления FDRT', {}, {'OM.G18', 'OM.P22'}),
            ('EU DORA Regulation 2022/2554 emergency hotfix change evidence', {}, {'OM.G18', 'OM.G07', 'OM.P11'}),
            ('Scrum PBI versus Kanban work item SLE and flaky test rate', {}, {'OM.G18'}),
            ('метрики ИИ-разработки размер PR и сдвиг очереди ревью', {}, {'OM.G18', 'OM.M08'}),
            ('AI coding faster but release lead time increased', {}, {'OM.M08', 'OM.G18', 'OM.C04'}),
            ('outage resolved but queue backlog does not shrink', {}, {'OM.P06', 'OM.M02'}),
            ('специалист вышел из отпуска но очередь задач не уменьшается', {}, {'OM.P06', 'OM.M02'}),
            ('почему клиенты снова пишут после закрытия тикета', {}, {'OM.M05', 'OM.P04', 'OM.P18'}),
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

    def test_ru_stem_aligns_noun_and_adjective_stems(self):
        from aom.situations import _ru_stem
        self.assertEqual('релиз', _ru_stem('релизов'))
        self.assertEqual('релиз', _ru_stem('релизный'))
        self.assertEqual('производств', _ru_stem('производство'))
        self.assertEqual('производств', _ru_stem('производственная'))
        self.assertEqual('обмен', _ru_stem('обмен'))
