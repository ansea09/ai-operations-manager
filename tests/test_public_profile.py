"""Public library admission and archived-preview compatibility; no method validation."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from aom.build import build
from aom.common import AOMError, canonical_bytes, sha256_bytes
from aom.library import Library
from aom.profiles import selection_identity
from aom.release import pack_release
from aom.snapshot import (PUBLIC_LICENSE_PATHS, PUBLIC_SCOPE, LEGACY_PUBLIC_SCOPE,
                          PUBLIC_SELECTION_VERSION, PUBLIC_SNAPSHOT_VERSION,
                          AUTHORED_SELECTION_VERSION, verify_snapshot)
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]


class PublicLibraryProfileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='aom-public-profile-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source'
        self.store = self.root / 'store'
        shutil.copytree(ROOT / 'examples/i1/s1', self.source)
        self.selection = json.loads((self.source / 'selection.json').read_text())
        self.selection.update(scope=PUBLIC_SCOPE, format_version=PUBLIC_SELECTION_VERSION,
                              unavailable_entries=[], license_files=[])
        for relative in sorted(PUBLIC_LICENSE_PATHS):
            path = self.source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('Synthetic licensing-reference fixture: ' + relative + '\n')
            self.selection['license_files'].append({'path': relative, 'sha256': sha256_bytes(path.read_bytes())})
        for entry in self.selection['units']:
            meta = entry['metadata']
            meta.update(id=meta['id'].replace('FIX.', 'OM.'), distribution='public', editorial_status='published',
                        license='CC-BY-4.0', author='Anna Lubenchenko', source_refs=['test:constructed-public-body'])
            for relation in meta['relations']:
                relation['target'] = relation['target'].replace('FIX.', 'OM.')
            path = self.source / entry['path']
            path.write_bytes(path.read_bytes() + b'\nAuthor: Anna Lubenchenko. License: CC-BY-4.0.\n')
            entry['expected_body_sha256'] = sha256_bytes(path.read_bytes())

    def candidate(self, selection=None):
        (self.source / 'selection.json').write_text(json.dumps(selection or self.selection))
        return build(self.source, Path('selection.json'), self.store)

    def folder(self, manifest):
        return self.store / 'snapshots' / manifest['snapshot']

    def test_exact_published_read_and_bound_source_references(self):
        manifest = self.candidate()
        self.assertEqual(PUBLIC_SNAPSHOT_VERSION, manifest['format_version'])
        self.assertEqual('authored_public_library_v1', manifest['content_identity']['scope'])
        self.assertTrue(all(e['metadata']['editorial_status'] == 'published'
                            for e in manifest['content_identity']['admitted_entries']))
        self.assertEqual(self.selection['license_files'], manifest['content_identity']['license_files'])
        self.assertFalse((self.folder(manifest) / 'LICENSE').exists())
        activate(self.store, manifest['snapshot'], None)
        library = Library(self.store)
        for selected in self.selection['units']:
            result = library.call({'tool': 'read_section', 'arguments': {
                'publication': selected['metadata']['publication'], 'section': selected['metadata']['id'],
                'expected_snapshot': manifest['snapshot']}})
            self.assertEqual('ok', result['status'])
            self.assertEqual((self.source / selected['path']).read_bytes(), result['data']['text'].encode('utf-8'))
            admitted = next(e for e in manifest['content_identity']['admitted_entries'] if e['id'] == selected['metadata']['id'])
            self.assertEqual(selected['metadata'], admitted['metadata'])
        status = library.call({'tool': 'get_corpus_status', 'arguments': {}})
        self.assertEqual({'scope': 'Application of methods to operational tasks.',
                          'status': 'passed', 'evidence_refs': []}, status['data']['validation'])

    def test_stale_body_hash_rejected_before_build_publishes_candidate(self):
        path = self.source / self.selection['units'][0]['path']
        path.write_bytes(path.read_bytes() + b'Changed source.\n')
        with self.assertRaisesRegex(AOMError, 'changed after'):
            self.candidate()
        self.assertFalse((self.store / 'snapshots').exists())

    def test_stale_license_hash_rejected(self):
        (self.source / 'LICENSES/CC-BY-4.0.txt').write_text('Changed license fixture.\n')
        with self.assertRaisesRegex(AOMError, 'changed after'):
            self.candidate()

    def test_complete_license_and_attribution_set_required(self):
        for relative in PUBLIC_LICENSE_PATHS:
            selected = deepcopy(self.selection)
            selected['license_files'] = [r for r in selected['license_files'] if r['path'] != relative]
            with self.subTest(missing=relative), self.assertRaises(AOMError):
                self.candidate(selected)

    def test_license_references_cannot_escape_or_duplicate(self):
        for path in ('../LICENSE', '/tmp/LICENSE', 'LICENSES/../LICENSE', 'research/private.md', 'LICENSES\\MIT.txt'):
            selected = deepcopy(self.selection)
            selected['license_files'][0]['path'] = path
            with self.subTest(path=path), self.assertRaises(AOMError):
                self.candidate(selected)
        selected = deepcopy(self.selection)
        selected['license_files'].append(deepcopy(selected['license_files'][0]))
        with self.assertRaises(AOMError):
            self.candidate(selected)

    def test_selected_body_and_license_symlinks_are_rejected(self):
        for relative in (self.selection['units'][0]['path'], 'LICENSES/MIT.txt'):
            path = self.source / relative
            original = path.read_bytes()
            outside = self.root / 'outside.txt'
            outside.write_bytes(original)
            path.unlink()
            path.symlink_to(outside)
            try:
                with self.subTest(path=relative), self.assertRaises(AOMError):
                    self.candidate()
            finally:
                path.unlink()
                path.write_bytes(original)

    def test_source_body_path_cannot_escape(self):
        for path in ('../secret.md', '/tmp/secret.md', 'research/private.md', 'corpus/en/../private.md'):
            selected = deepcopy(self.selection)
            selected['units'][0]['path'] = path
            with self.subTest(path=path), self.assertRaises(AOMError):
                self.candidate(selected)

    def test_public_metadata_cannot_claim_validation_or_omit_attribution(self):
        for field, value in (('distribution', 'internal_only'), ('license', 'MIT'),
                             ('author', ''), ('editorial_status', 'draft'),
                             ('editorial_status', 'reviewed'), ('editorial_status', 'validated'),
                             ('validation_refs', ['test:invented-validation'])):
            selected = deepcopy(self.selection)
            selected['units'][0]['metadata'][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(AOMError):
                self.candidate(selected)

    def legacy_selection(self):
        selected = deepcopy(self.selection)
        selected['scope'] = LEGACY_PUBLIC_SCOPE
        for entry in selected['units']:
            entry['metadata']['editorial_status'] = 'draft'
        return selected

    def test_legacy_public_drafts_can_be_restored_read_and_rolled_back(self):
        legacy = self.candidate(self.legacy_selection())
        self.assertEqual(LEGACY_PUBLIC_SCOPE, legacy['content_identity']['scope'])
        self.assertTrue(all(e['metadata']['editorial_status'] == 'draft'
                            for e in legacy['content_identity']['admitted_entries']))
        # Restore the preserved source package with its licensing assets, then
        # reproduce its original snapshot with the current compatible builder.
        archived = self.root / 'archived-source'
        shutil.copytree(self.source, archived)
        shutil.rmtree(self.source)
        restored_store = self.root / 'restored-store'
        restored = build(archived, Path('selection.json'), restored_store)
        self.assertEqual(legacy['snapshot'], restored['snapshot'])
        restored_folder = restored_store / 'snapshots' / restored['snapshot']
        self.assertEqual(restored, verify_snapshot(restored_folder))
        activate(restored_store, restored['snapshot'], None)
        current = deepcopy(self.selection)
        (archived / 'selection.json').write_text(json.dumps(current))
        published = build(archived, Path('selection.json'), restored_store)
        activate(restored_store, published['snapshot'], restored['snapshot'])
        rollback = activate(restored_store, restored['snapshot'], published['snapshot'], rollback=True)
        self.assertEqual('rollback', rollback['state']['operation'])
        library = Library(restored_store, required_scope=PUBLIC_SCOPE)
        for selected in self.selection['units']:
            result = library.call({'tool': 'read_section', 'arguments': {
                'publication': selected['metadata']['publication'], 'section': selected['metadata']['id'],
                'expected_snapshot': restored['snapshot']}})
            self.assertEqual('ok', result['status'], result)
            self.assertEqual((archived / selected['path']).read_bytes(), result['data']['text'].encode('utf-8'))
        status = library.call({'tool': 'get_corpus_status', 'arguments': {}})
        self.assertEqual('not_run', status['data']['validation']['status'])
        self.assertEqual([], status['data']['validation']['evidence_refs'])

    def test_legacy_profile_retains_status_licensing_and_body_hash_constraints(self):
        selected = self.legacy_selection()
        for field, value in (('editorial_status', 'published'), ('editorial_status', 'reviewed'),
                             ('editorial_status', 'validated'), ('license', 'MIT'),
                             ('validation_refs', ['test:invented-validation'])):
            invalid = deepcopy(selected)
            invalid['units'][0]['metadata'][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(AOMError):
                selection_identity(invalid, self.source)
        for field in ('license_files', 'unavailable_entries'):
            invalid = deepcopy(selected)
            del invalid[field]
            with self.subTest(missing=field), self.assertRaises(AOMError):
                selection_identity(invalid, self.source)
        invalid = deepcopy(selected)
        invalid['units'][0]['expected_body_sha256'] = '0' * 64
        with self.assertRaisesRegex(AOMError, 'changed after'):
            selection_identity(invalid, self.source)
        invalid = deepcopy(selected)
        invalid['license_files'][0]['sha256'] = '0' * 64
        with self.assertRaisesRegex(AOMError, 'changed after'):
            selection_identity(invalid, self.source)

    def test_unknown_public_scope_and_wrong_selection_schema_are_rejected(self):
        for scope in (PUBLIC_SCOPE, LEGACY_PUBLIC_SCOPE):
            selected = self.legacy_selection() if scope == LEGACY_PUBLIC_SCOPE else deepcopy(self.selection)
            selected['format_version'] = AUTHORED_SELECTION_VERSION
            with self.subTest(scope=scope), self.assertRaises(AOMError):
                self.candidate(selected)
        selected = deepcopy(self.selection)
        selected['scope'] = 'authored_public_library_v2'
        with self.assertRaises(AOMError):
            self.candidate(selected)

    def test_old_profiles_cannot_admit_public_metadata(self):
        for scope, version in (('authored_internal_v1', AUTHORED_SELECTION_VERSION),
                               ('synthetic_i1', 'aom-i1-selection-v1')):
            selected = deepcopy(self.selection)
            selected.update(scope=scope, format_version=version)
            del selected['license_files']
            if scope == 'synthetic_i1':
                del selected['unavailable_entries']
            for entry in selected['units']:
                del entry['expected_body_sha256']
                del entry['metadata']['license']
                del entry['metadata']['author']
            with self.subTest(scope=scope), self.assertRaises(AOMError):
                self.candidate(selected)

    def test_bound_license_change_changes_identity_and_unselected_files_do_not(self):
        before, _ = selection_identity(self.selection, self.source)
        (self.source / 'unselected-private.txt').write_text('NON_SELECTED_MARKER')
        after, _ = selection_identity(self.selection, self.source)
        self.assertEqual(before, after)
        reference = self.selection['license_files'][0]
        path = self.source / reference['path']
        path.write_bytes(path.read_bytes() + b'Updated attribution.\n')
        reference['sha256'] = sha256_bytes(path.read_bytes())
        changed, _ = selection_identity(self.selection, self.source)
        self.assertNotEqual(sha256_bytes(canonical_bytes(before)), sha256_bytes(canonical_bytes(changed)))

    def test_neutral_verifier_needs_no_source_admission_or_source_files(self):
        manifest = self.candidate()
        shutil.rmtree(self.source)
        with patch('aom.profiles._admit_metadata', side_effect=AssertionError('authoring gate used')):
            self.assertEqual(manifest, verify_snapshot(self.folder(manifest)))

    def test_neutral_verifier_rejects_rehashed_invalid_public_metadata(self):
        for scope, invalid_status in ((PUBLIC_SCOPE, 'draft'), (LEGACY_PUBLIC_SCOPE, 'published')):
            selected = self.legacy_selection() if scope == LEGACY_PUBLIC_SCOPE else self.selection
            original_manifest = self.candidate(selected)
            for field, value in (('license', 'MIT'), ('editorial_status', invalid_status),
                                 ('editorial_status', 'reviewed'), ('editorial_status', 'validated'),
                                 ('validation_refs', ['test:invented-validation'])):
                manifest = deepcopy(original_manifest)
                entry = manifest['content_identity']['admitted_entries'][0]
                entry['metadata'][field] = value
                entry['metadata_sha256'] = sha256_bytes(canonical_bytes(entry['metadata']))
                manifest['snapshot'] = sha256_bytes(canonical_bytes(manifest['content_identity']))
                changed = self.folder(manifest)
                shutil.copytree(self.folder(original_manifest), changed)
                (changed / 'manifest.json').write_bytes(canonical_bytes(manifest))
                with self.subTest(scope=scope, field=field, value=value), self.assertRaises(AOMError):
                    verify_snapshot(changed)

    def test_internal_recovery_bundle_refuses_all_public_profiles_without_licenses(self):
        current = None
        for selected in (self.selection, self.legacy_selection()):
            manifest = self.candidate(selected)
            activate(self.store, manifest['snapshot'], current)
            current = manifest['snapshot']
            target = self.root / ('bundle-' + selected['scope'])
            with self.subTest(scope=selected['scope']), self.assertRaisesRegex(AOMError, 'licensing'):
                pack_release(self.store, manifest['snapshot'], target, ROOT)
            self.assertFalse(target.exists())


if __name__ == '__main__':
    unittest.main()
