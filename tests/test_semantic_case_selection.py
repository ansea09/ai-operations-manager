"""A trial plan freezes questions and review criteria without claiming answer quality."""
import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from scripts import select_semantic_cases as cases


class SemanticCaseSelectionTests(unittest.TestCase):
    def test_selected_plan_preserves_controller_inputs_and_source_identity(self):
        plan = cases.select(cases.CATALOG, ['release-unit', 'buffer-protection'])
        self.assertEqual(['release-unit', 'buffer-protection'], [c['id'] for c in plan['cases']])
        self.assertEqual(hashlib.sha256(cases.CATALOG.read_bytes()).hexdigest(), plan['catalog_sha256'])
        units = set()
        for path in (cases.ROOT / 'corpus/en').rglob('*.md'):
            units.update(re.findall(r'^id: (OM\.[A-Z][0-9]{2})$', path.read_text(), re.MULTILINE))
        for case in cases.select(cases.CATALOG, ['release-unit', 'request-case-work', 'done-versus-available',
                                               'buffer-protection', 'constraint-hypothesis', 'classification-decision'])['cases']:
            self.assertTrue(set(case['required_reads']) <= units)
            self.assertGreaterEqual(len(case['criteria']), 3)
            self.assertIn('source_provenance', case['criteria'])
            self.assertNotIn('result', case)

    def test_empty_unknown_duplicate_selection_and_damaged_catalog_are_rejected(self):
        for selected in ([], ['unknown'], ['release-unit', 'release-unit']):
            with self.subTest(selected=selected), self.assertRaises(ValueError):
                cases.select(cases.CATALOG, selected)
        plan = cases.select(cases.CATALOG, ['release-unit'])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'catalog.md'
            for mutate in (lambda d: d['cases'].append(copy.deepcopy(d['cases'][0])),
                           lambda d: d['cases'][0].update(criteria={}),
                           lambda d: d['cases'][0].update(required_reads=['made-up'])):
                data = {'schema': 1, 'cases': copy.deepcopy(plan['cases']),
                        'shared_criteria': {'provenance': 'Keep source attribution.'}}
                mutate(data)
                path.write_text('```json\n' + json.dumps(data) + '\n```\n')
                with self.assertRaises(ValueError):
                    cases.select(path, ['release-unit'])

    def test_cli_emits_controller_plan_without_overwriting_first_input(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'plan.json'
            command = [sys.executable, '-B', str(cases.ROOT / 'scripts/select_semantic_cases.py'),
                       '--case', 'release-unit', '--output', str(output)]
            first = subprocess.run(command, check=True, capture_output=True, text=True)
            receipt = json.loads(first.stdout)
            original = output.read_bytes()
            self.assertEqual(hashlib.sha256(original).hexdigest(), receipt['plan_sha256'])
            self.assertEqual(0, receipt['model_turns'])
            retry = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(0, retry.returncode)
            self.assertEqual(original, output.read_bytes())
