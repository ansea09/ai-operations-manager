"""Mutation regressions for failures the synthetic contract checker must detect."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('aom_contract_checks', ROOT/'scripts/check_engineering_contracts.py')
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


class ContractMutationTests(unittest.TestCase):
    def setUp(self):
        self.schema, self.bundle, self.relations = checks.load(ROOT)

    def case(self, case_id):
        return next(c for c in self.bundle['cases'] if c['id'] == case_id)

    def assert_rejected(self, phrase):
        # Keep the two representations synchronized so a semantic mutation cannot
        # be rejected solely because the readable rendering became stale.
        for case in self.bundle['cases']:
            exchange = case['exchange']
            exchange['text_response'] = json.dumps(exchange['response'], ensure_ascii=False, indent=2)
        errors = checks.check_bundle(self.schema, self.bundle, self.relations)
        self.assertTrue(any(phrase in e for e in errors), errors)

    def test_valid_examples(self):
        self.assertEqual([], checks.check_bundle(self.schema, self.bundle, self.relations))

    def test_premature_completion(self):
        self.case('CT09-read-first-part')['exchange']['response']['data']['complete'] = True
        self.assert_rejected('incorrect read complete')

    def test_mixed_snapshot(self):
        self.case('CT10-read-last-part')['exchange']['response']['snapshot'] = 'fixture-snapshot-2'
        self.assert_rejected('mixes snapshot')

    def test_read_gap(self):
        self.case('CT10-read-last-part')['exchange']['response']['data']['offset'] += 1
        self.assert_rejected('overlap or gap')

    def test_modified_canonical_text(self):
        data = self.case('CT08-read-pattern')['exchange']['response']['data']
        data['text'] = data['text'].replace('café', 'cafe')
        self.assert_rejected('incorrect read text')

    def test_hash_of_partial_text_is_not_hash_of_unit(self):
        self.case('CT09-read-first-part')['exchange']['response']['data']['content_sha256'] = '0'*64
        self.assert_rejected('incorrect read content_sha256')

    def test_corrupt_index_is_not_empty_search(self):
        response = deepcopy(self.case('CT07-empty-search')['exchange']['response'])
        self.case('CT21-corrupt-index')['exchange']['response'] = response
        self.assert_rejected("expected 'unavailable'")

    def test_cursor_cannot_change_query(self):
        response = deepcopy(self.case('CT05-search-next')['exchange']['response'])
        self.case('CT17-cursor-query-mismatch')['exchange']['response'] = response
        self.assert_rejected("expected 'invalid_argument'")

    def test_private_id_is_not_searchable(self):
        self.case('CT04-search-first')['exchange']['response']['data']['results'][0]['id'] = 'FIX.PRIVATE'
        self.assert_rejected('search exposes unavailable ID')

    def test_internal_path_cannot_be_added_to_error(self):
        self.case('CT22-non-admitted-id')['exchange']['response']['error']['path'] = '/private/source'
        self.assert_rejected('oneOf matched 0 branches')

    def test_wrong_kind_recovery_preserves_the_selected_read(self):
        error = self.case('CT32-read-pattern-with-model-id')['exchange']['response']['error']
        error['next_request']['arguments']['section'] = 'FIX.P01'
        self.assert_rejected('wrong-kind recovery changes the material')

    def test_wrong_kind_error_must_report_the_actual_kind(self):
        error = self.case('CT32-read-pattern-with-model-id')['exchange']['response']['error']
        error['details']['actual_kind'] = 'guide'
        self.assert_rejected('wrong-kind error must identify the admitted material kind')

    def test_relation_cannot_be_silently_reversed(self):
        link = self.case('CT15-backlinks')['exchange']['response']['data']['links'][0]
        link['source'], link['target'] = link['target'], link['source']
        self.assert_rejected('backlink direction')

    def test_text_true_is_not_integer_one(self):
        exchange = self.case('CT08-read-pattern')['exchange']
        text = json.loads(exchange['text_response'])
        text['data']['complete'] = 1
        exchange['text_response'] = json.dumps(text)
        errors = checks.check_bundle(self.schema, self.bundle, self.relations)
        self.assertTrue(any('textual and structured' in e for e in errors), errors)

    def test_boolean_is_not_integer_limit(self):
        request = {'tool':'search', 'arguments':{'query':'synthetic','limit':True}}
        self.assertTrue(checks.validate(request, self.schema['$defs']['request'], self.schema))

    def test_utf16_length_is_not_code_point_length(self):
        unit = next(u for u in self.bundle['canonical_units'] if u['id'] == 'FIX.P01')
        utf16_length = len(unit['text'].encode('utf-16-le')) // 2
        self.assertNotEqual(len(unit['text']), utf16_length)
        self.case('CT08-read-pattern')['exchange']['response']['data']['total_characters'] = utf16_length
        self.assert_rejected('incorrect read total_characters')

    def test_identifier_cannot_end_in_newline(self):
        request = {'tool':'read_pattern', 'arguments':{'pattern_id':'FIX.P01\n','expected_snapshot':'fixture-snapshot-1'}}
        self.assertTrue(checks.validate(request, self.schema['$defs']['request'], self.schema))

    def test_unknown_schema_keyword_is_not_ignored(self):
        self.schema['unevaluatedProperties'] = False
        errors = checks.check_bundle(self.schema, self.bundle, self.relations)
        self.assertTrue(any('unsupported schema keyword' in e for e in errors), errors)

    def test_diagnostic_choice_and_array_bounds_are_checked(self):
        arguments = {'publication': 'AOM.Library', 'expected_snapshot': 'snapshot', 'route': 'OM.G04'}
        request = {'tool': 'get_table_of_contents', 'arguments': arguments}
        self.assertEqual([], checks.validate(request, self.schema['$defs']['request'], self.schema))
        arguments['unit'] = 'OM.P02'
        self.assertTrue(checks.validate(request, self.schema['$defs']['request'], self.schema))
        arrays = {'type': 'array', 'minItems': 1, 'maxItems': 2, 'uniqueItems': True, 'items': {'type': 'string'}}
        self.assertEqual([], checks.validate(['A', 'B'], arrays, arrays))
        for value in ([], ['A', 'A'], ['A', 'B', 'C']):
            self.assertTrue(checks.validate(value, arrays, arrays))

    def test_material_batch_cannot_lose_a_requested_item(self):
        self.case('CT31-read-materials-last')['exchange']['response']['data']['items'].pop(1)
        self.assert_rejected('material items are missing, duplicated or out of request order')

    def test_material_batch_cannot_reorder_requested_items(self):
        items = self.case('CT31-read-materials-last')['exchange']['response']['data']['items']
        items[0], items[1] = items[1], items[0]
        self.assert_rejected('material items are missing, duplicated or out of request order')

    def test_material_batch_keeps_explicit_unavailable_item(self):
        self.case('CT31-read-materials-last')['exchange']['response']['data']['items'].pop()
        self.assert_rejected('material batch loses items or has incorrect completion')

    def test_material_batch_preserves_canonical_unicode_text(self):
        read = self.case('CT30-read-materials-first')['exchange']['response']['data']['items'][0]['data']
        read['text'] = read['text'].replace('café', 'cafe')
        self.assert_rejected('material item FIX.P01 has incorrect read text')

    def test_material_batch_hash_identifies_the_complete_body(self):
        read = self.case('CT30-read-materials-first')['exchange']['response']['data']['items'][0]['data']
        read['content_sha256'] = '0' * 64
        self.assert_rejected('material item FIX.P01 has incorrect read content_sha256')

    def test_material_batch_cannot_skip_characters_on_resume(self):
        read = self.case('CT31-read-materials-last')['exchange']['response']['data']['items'][0]['data']
        read['offset'] += 1
        self.assert_rejected('material item FIX.P01 has incorrect read offset')

    def test_material_batch_cannot_complete_a_partial_item(self):
        read = self.case('CT30-read-materials-first')['exchange']['response']['data']['items'][0]['data']
        read['complete'], read['next_offset'] = True, None
        self.assert_rejected('material item FIX.P01 has incorrect read complete')

    def test_material_continuation_preserves_requested_units(self):
        following = self.case('CT30-read-materials-first')['exchange']['response']['data']['next_request']
        following['arguments']['units'].reverse()
        self.assert_rejected('material continuation changes identity, budget or text position')

    def test_material_continuation_cursor_preserves_text_position(self):
        self.bundle['cursor_bindings']['fixture-materials-part-2']['offset'] += 1
        self.assert_rejected('material continuation changes identity, budget or text position')

    def test_material_batch_budget_counts_the_entire_application_response(self):
        response = self.case('CT31-read-materials-last')['exchange']['response']
        response['data']['items'][-1]['error']['message'] = 'x' * 32768
        self.assert_rejected('material batch exceeds its application JSON byte budget')

    def test_onboarding_scenarios_allow_industry_kind_and_reject_unknown_kind(self):
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            shutil.copytree(ROOT / 'corpus', fake_root / 'corpus')
            shutil.copytree(ROOT / 'selections', fake_root / 'selections')
            scenarios_path = fake_root / 'corpus/en/contracts/onboarding-scenarios.json'
            doc = json.loads(scenarios_path.read_text(encoding='utf-8'))
            doc['groups'][-1]['kind'] = 'industry'
            target_group = doc['groups'][-1]['id']
            for item in doc['scenarios']:
                if item['group'] == target_group:
                    item['kind'] = 'industry'
            scenarios_path.write_text(json.dumps(doc), encoding='utf-8')
            errors, count = checks.check_onboarding_scenarios(fake_root)
            self.assertEqual([], errors)
            self.assertEqual(len(doc['scenarios']), count)

            doc['groups'][-1]['kind'] = 'unsupported'
            doc['scenarios'][0]['kind'] = 'unsupported'
            scenarios_path.write_text(json.dumps(doc), encoding='utf-8')
            bad_errors, _ = checks.check_onboarding_scenarios(fake_root)
            self.assertTrue(any('group ' in e and 'invalid kind' in e for e in bad_errors), bad_errors)
            self.assertTrue(any(doc['scenarios'][0]['id'] in e and 'invalid kind' in e for e in bad_errors), bad_errors)


if __name__ == '__main__':
    unittest.main()
