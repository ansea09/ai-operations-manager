"""Architecture regressions for addressability and source/delivery separation."""
from __future__ import annotations
import ast
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from aom.build import build
from aom.common import AOMError, canonical_bytes, sha256_bytes
from aom.constraints import IDENTIFIER_LIMIT, TOPIC_LIMIT, valid_identifier, valid_topic
from aom.snapshot import (verify_snapshot, verify_manifest, read_unit,
                          AUTHORED_SELECTION_VERSION, AUTHORED_SNAPSHOT_VERSION)

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('architecture_contract_checker', ROOT / 'scripts/check_engineering_contracts.py')
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)
SCHEMA = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())


class SnapshotArchitectureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='aom-architecture-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source'
        self.store = self.root / 'store'
        shutil.copytree(ROOT / 'examples/i1/s1', self.source)
        self.selection = json.loads((self.source / 'selection.json').read_text())

    def candidate(self, selection=None):
        (self.source / 'selection.json').write_text(json.dumps(selection or self.selection, ensure_ascii=False))
        return build(self.source, Path('selection.json'), self.store)

    def folder(self, manifest):
        return self.store / 'snapshots' / manifest['snapshot']

    def authored(self):
        selected = deepcopy(self.selection)
        selected['scope'] = 'authored_internal_v1'
        selected['format_version'] = AUTHORED_SELECTION_VERSION
        selected['unavailable_entries'] = []
        for unit in selected['units']:
            meta = unit['metadata']
            meta['id'] = meta['id'].replace('FIX.', 'OM.')
            meta['source_refs'] = ['test:authored-sidecar']
            meta['validation_refs'] = ['test:unassessed-reference-retained-as-data']
            for relation in meta['relations']:
                relation['target'] = relation['target'].replace('FIX.', 'OM.')
        return selected

    def replace_id(self, selected, old, new):
        for unit in selected['units']:
            if unit['metadata']['id'] == old:
                unit['metadata']['id'] = new
            for relation in unit['metadata']['relations']:
                if relation['target'] == old:
                    relation['target'] = new

    def test_shared_identifier_and_topic_bounds_match_application_schema(self):
        for length, accepted in [(1, True), (IDENTIFIER_LIMIT, True), (IDENTIFIER_LIMIT + 1, False), (130, False)]:
            value = 'X' * length
            request = {'tool': 'read_pattern', 'arguments': {'pattern_id': value, 'expected_snapshot': 'test-snapshot'}}
            with self.subTest(length=length):
                self.assertEqual(accepted, valid_identifier(value))
                self.assertEqual(accepted, not CHECKER.validate(request, SCHEMA['$defs']['request'], SCHEMA))
        for length, accepted in [(TOPIC_LIMIT, True), (TOPIC_LIMIT + 1, False), (130, False)]:
            value = 't' * length
            request = {'tool': 'search', 'arguments': {'query': 'queue', 'topic': value}}
            self.assertEqual(accepted, valid_topic(value))
            self.assertEqual(accepted, not CHECKER.validate(request, SCHEMA['$defs']['request'], SCHEMA))

    def test_build_rejects_unaddressable_ids_publications_and_topics(self):
        for field in ('id', 'publication', 'topic'):
            for length in (129, 130):
                selected = deepcopy(self.selection)
                if field == 'id':
                    self.replace_id(selected, 'FIX.P01', 'FIX.' + 'X' * (length - 4))
                elif field == 'publication':
                    old = selected['publications'][0]['id']
                    selected['publications'][0]['id'] = 'P' * length
                    for unit in selected['units']:
                        if unit['metadata']['publication'] == old:
                            unit['metadata']['publication'] = 'P' * length
                else:
                    selected['units'][0]['metadata']['topics'].append('t' * length)
                with self.subTest(field=field, length=length), self.assertRaises(AOMError):
                    self.candidate(selected)
        self.assertFalse((self.store / 'current.json').exists())

    def test_addressability_boundary_is_admitted_and_exactly_readable(self):
        selected = deepcopy(self.selection)
        identifier = 'FIX.' + 'X' * (IDENTIFIER_LIMIT - 4)
        self.replace_id(selected, 'FIX.P01', identifier)
        old = selected['publications'][0]['id']
        selected['publications'][0]['id'] = 'P' * IDENTIFIER_LIMIT
        for item in selected['units']:
            if item['metadata']['publication'] == old:
                item['metadata']['publication'] = 'P' * IDENTIFIER_LIMIT
            item['metadata']['topics'].append('t' * TOPIC_LIMIT)
        manifest = self.candidate(selected)
        unit = next(u for u in manifest['units'] if u['id'] == identifier)
        self.assertEqual((self.source / 'corpus/en/FIX.P01.md').read_bytes(), read_unit(self.folder(manifest), unit).encode('utf-8'))

    def test_existing_i1_identities_and_citations_are_preserved(self):
        expected = {'s1': 'e1e4477b985e9f0d5ceb530268050cd139a367f484264706f6ff4085fffab562',
                    's2': 'd90a25b506972c942882cba2775b2d7da81c8712d56924a2e8e6fd91e270cd35'}
        for revision, snapshot in expected.items():
            manifest = build(ROOT / 'examples/i1' / revision, Path('selection.json'), self.root / revision)
            self.assertEqual(snapshot, manifest['snapshot'])
            self.assertTrue(all(u['citation']['uri'].startswith('aom-fixture:') for u in manifest['units']))

    def test_authored_internal_profile_keeps_metadata_and_exact_body(self):
        selected = self.authored()
        manifest = self.candidate(selected)
        self.assertEqual(AUTHORED_SNAPSHOT_VERSION, manifest['format_version'])
        self.assertEqual('authored_internal_v1', manifest['content_identity']['scope'])
        self.assertEqual([], manifest['content_identity']['unavailable_entries'])
        for entry in manifest['content_identity']['admitted_entries']:
            original = next(u['metadata'] for u in selected['units'] if u['metadata']['id'] == entry['id'])
            self.assertEqual(original, entry['metadata'])
        unit = next(u for u in manifest['units'] if u['id'] == 'OM.P03')
        self.assertTrue(unit['citation']['uri'].startswith('aom-unit:'))
        self.assertEqual((self.source / 'corpus/en/FIX.P01.md').read_bytes(), read_unit(self.folder(manifest), unit).encode('utf-8'))
        self.assertEqual(manifest, verify_snapshot(self.folder(manifest)))

    def test_authored_profile_cannot_grant_public_distribution(self):
        for status in ('approved_for_distribution', 'public', 'licensed'):
            selected = self.authored()
            selected['units'][0]['metadata']['distribution'] = status
            with self.subTest(status=status), self.assertRaises(AOMError):
                self.candidate(selected)

    def test_planned_relation_target_is_declared_but_never_packaged(self):
        selected = self.authored()
        missing = next(u for u in selected['units'] if u['metadata']['kind'] == 'model')
        selected['units'].remove(missing)
        meta = missing['metadata']
        selected['unavailable_entries'] = [{'id': meta['id'], 'kind': 'model', 'status': 'planned', 'reason': 'Body is not included in this trial.'}]
        manifest = self.candidate(selected)
        self.assertNotIn(meta['id'], {u['id'] for u in manifest['units']})
        self.assertEqual(selected['unavailable_entries'], manifest['content_identity']['unavailable_entries'])
        self.assertFalse((self.folder(manifest) / 'content' / (meta['id'] + '.md')).exists())
        self.assertTrue(any(r['target'] == meta['id'] for u in manifest['units'] for r in u['relations']))

    def test_missing_undeclared_wrong_kind_or_overlapping_target_is_rejected(self):
        selected = self.authored()
        missing = next(u for u in selected['units'] if u['metadata']['kind'] == 'model')
        selected['units'].remove(missing)
        with self.assertRaises(AOMError):
            self.candidate(selected)
        selected['unavailable_entries'] = [{'id': missing['metadata']['id'], 'kind': 'case', 'status': 'planned', 'reason': 'Wrong kind.'}]
        with self.assertRaises(AOMError):
            self.candidate(selected)
        selected = self.authored()
        selected['unavailable_entries'] = [{'id': selected['units'][0]['metadata']['id'], 'kind': 'pattern', 'status': 'planned', 'reason': 'Overlaps an included unit.'}]
        with self.assertRaises(AOMError):
            self.candidate(selected)

    def test_unavailable_status_changes_identity_and_is_not_validation(self):
        selected = self.authored()
        selected['unavailable_entries'] = [{'id': 'OM.M99', 'kind': 'model', 'status': 'planned', 'reason': 'No body yet.'}]
        first = self.candidate(selected)
        selected['unavailable_entries'][0]['status'] = 'unavailable'
        second = self.candidate(selected)
        self.assertNotEqual(first['snapshot'], second['snapshot'])
        self.assertEqual(first['units'], second['units'])

    def test_neutral_verifier_has_no_authoring_or_builder_dependency(self):
        tree = ast.parse((ROOT / 'aom/snapshot.py').read_text())
        imports = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
        self.assertNotIn('profiles', imports)
        self.assertNotIn('build', imports)
        # The profile gate is not called while inspecting an existing package.
        manifest = self.candidate(self.authored())
        with patch('aom.profiles._admit_metadata', side_effect=AssertionError('authoring gate in serving verification')):
            self.assertEqual(manifest, verify_snapshot(self.folder(manifest)))

    def test_manifest_only_check_does_not_claim_body_health(self):
        manifest = self.candidate()
        folder = self.folder(manifest)
        body = folder / manifest['units'][0]['content_path']
        body.write_bytes(b'damaged after build')
        original = Path.read_bytes
        def manifest_only(path):
            self.assertEqual('manifest.json', path.name)
            return original(path)
        with patch.object(Path, 'read_bytes', manifest_only):
            self.assertEqual(manifest, verify_manifest(folder))
        with self.assertRaises(AOMError):
            verify_snapshot(folder)
        with self.assertRaises(AOMError):
            read_unit(folder, manifest['units'][0])

    def test_unsupported_snapshot_schema_is_rejected_before_serving(self):
        manifest = self.candidate(self.authored())
        folder = self.folder(manifest)
        bad = deepcopy(manifest)
        bad['content_identity']['schema_version'] = 'unsupported-next-schema'
        bad['snapshot'] = sha256_bytes(canonical_bytes(bad['content_identity']))
        (folder / 'manifest.json').write_bytes(canonical_bytes(bad))
        with self.assertRaises(AOMError):
            verify_manifest(folder)


if __name__ == '__main__':
    unittest.main()
