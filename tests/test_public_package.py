"""The public manifest is an explicit boundary, not a directory-discovery policy."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('public_package_check', ROOT / 'scripts/check_public_package.py')
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


class PublicPackageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / 'source'
        self.root.mkdir()
        rows = []
        for name in sorted(CHECK.REQUIRED):
            raw = b'# Synthetic fixture\n'
            if name == 'README.md':
                raw += b'[Manifest](package-manifest.json)\n[Bibliography](corpus/bibliography.md#synthetic-fixture)\n'
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            license_name = ('LicenseRef-Scoped-Notice' if name == 'LICENSE'
                            else 'LicenseRef-License-Text' if name.startswith('LICENSES/')
                            else 'CC-BY-4.0' if name.endswith('.md') else 'MIT')
            rows.append({'path': name, 'sha256': CHECK.digest(raw), 'bytes': len(raw), 'license': license_name})
        self.manifest = {'schema_version': 1, 'package_version': 'synthetic-fixture', 'files': rows}
        self.save()

    def save(self):
        identity = {key: self.manifest[key] for key in ('schema_version', 'package_version', 'files')}
        self.manifest['content_id'] = CHECK.digest(CHECK.canonical(identity))
        (self.root / CHECK.MANIFEST).write_text(json.dumps(self.manifest), encoding='utf-8')

    def row(self, name):
        return next(row for row in self.manifest['files'] if row['path'] == name)

    def test_exact_source_tree_and_root_git_metadata_are_supported(self):
        original = CHECK.check(self.root)
        (self.root / '.git').mkdir()
        (self.root / '.git' / 'config').write_text('private repository metadata is not read or included')
        self.assertEqual(original, CHECK.check(self.root))
        self.assertNotIn('.git/config', {row['path'] for row in original['files']})

    def test_changed_source_cannot_pass_with_an_old_digest(self):
        (self.root / 'README.md').write_bytes(b'# Changed\n')
        with self.assertRaisesRegex(ValueError, 'differs from its manifest'):
            CHECK.check(self.root)

    def test_refresh_updates_only_declared_safe_paths(self):
        (self.root / 'README.md').write_bytes(b'# Changed\n')
        result = CHECK.check(self.root, refresh=True)
        self.assertEqual(self.row('README.md')['license'], 'CC-BY-4.0')
        self.assertEqual(result, CHECK.check(self.root))
        self.assertNotEqual(result['content_id'], self.manifest['content_id'])

    def test_refresh_will_not_admit_an_unlisted_file_or_directory(self):
        original = (self.root / CHECK.MANIFEST).read_bytes()
        for mode in ('file', 'directory'):
            path = self.root / 'unreviewed'
            if mode == 'file':
                path.write_text('new material')
            else:
                path.mkdir()
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                CHECK.check(self.root, refresh=True)
            self.assertEqual(original, (self.root / CHECK.MANIFEST).read_bytes())
            path.rmdir() if mode == 'directory' else path.unlink()

    def test_new_file_requires_an_explicit_valid_manifest_entry(self):
        path = self.root / 'new.md'
        path.write_text('# New authored text\n')
        self.manifest['files'].append({'path': 'new.md', 'sha256': '0' * 64, 'bytes': 0, 'license': 'CC-BY-4.0'})
        self.manifest['files'].sort(key=lambda row: row['path'])
        self.save()
        CHECK.check(self.root, refresh=True)
        self.assertEqual(CHECK.check(self.root)['files'][-2]['path'], 'new.md')

    def test_missing_license_asset_is_not_silently_dropped(self):
        for name in ('LICENSES/MIT.txt', 'LICENSES/CC-BY-4.0.txt', 'THIRD_PARTY_NOTICES.md'):
            rows = self.manifest['files']
            self.manifest['files'] = [row for row in rows if row['path'] != name]
            self.save()
            with self.subTest(name=name), self.assertRaises(ValueError):
                CHECK.check(self.root, refresh=True)
            self.manifest['files'] = rows
        self.save()

    def test_text_cannot_be_relabelled_as_software(self):
        self.row('README.md')['license'] = 'MIT'
        self.save()
        with self.assertRaisesRegex(ValueError, 'contradicts'):
            CHECK.check(self.root, refresh=True)

    def test_traversal_history_and_noncanonical_paths_are_rejected(self):
        original = copy.deepcopy(self.manifest)
        paths = ('../outside', '/absolute', 'a/../b', 'a\\b', 'a//b', '.git/config',
                 'research/source.md', 'evaluations/answers.json', 'private/note.md')
        for name in paths:
            self.manifest = copy.deepcopy(original)
            self.row('README.md')['path'] = name
            self.save()
            with self.subTest(name=name), self.assertRaises(ValueError):
                CHECK.check(self.root, refresh=True)

    def test_duplicate_paths_and_case_aliases_are_rejected(self):
        row = copy.deepcopy(self.row('README.md'))
        for name in ('README.md', 'readme.md'):
            row['path'] = name
            self.manifest['files'].append(copy.deepcopy(row))
            self.manifest['files'].sort(key=lambda item: item['path'])
            self.save()
            with self.subTest(name=name), self.assertRaises(ValueError):
                CHECK.check(self.root, refresh=True)
            self.manifest['files'].remove(row)

    def test_selected_symlinks_and_symlinked_directories_are_rejected(self):
        path = self.root / 'LICENSE'
        raw = path.read_bytes()
        other = self.root.parent / 'outside'
        other.write_bytes(raw)
        path.unlink()
        path.symlink_to(other)
        with self.assertRaisesRegex(ValueError, 'Symbolic link'):
            CHECK.check(self.root)
        path.unlink()
        path.write_bytes(raw)
        folder = self.root / 'LICENSES'
        destination = self.root.parent / 'outside-directory'
        folder.rename(destination)
        folder.symlink_to(destination, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'Symbolic link'):
            CHECK.check(self.root)

    def test_bounded_privacy_checks_apply_even_when_refreshing_hashes(self):
        markers = ('/' + 'Users/' + 'sample/private.txt',
                   'ghp_' + 'x' * 36, 'sk-' + 'x' * 36,
                   '-----BEGIN ' + 'PRIVATE KEY-----', 'nul\x00')
        for marker in markers:
            (self.root / 'README.md').write_text(marker)
            with self.subTest(kind=marker[:3]), self.assertRaisesRegex(ValueError, 'Prohibited'):
                CHECK.check(self.root, refresh=True)

    def test_manifest_metadata_is_scanned_too(self):
        self.manifest['package_version'] = 'sk-' + 'x' * 36
        self.save()
        with self.assertRaisesRegex(ValueError, 'Prohibited'):
            CHECK.check(self.root, refresh=True)

    def test_local_links_must_be_deliverable_and_cannot_execute(self):
        for target in ('missing.md', '../outside.md', 'file:///private/example.txt',
                       'javascript:alert(1)', 'corpus/bibliography.md#absent'):
            (self.root / 'README.md').write_text('[Target](' + target + ')\n')
            with self.subTest(target=target), self.assertRaises(ValueError):
                CHECK.check(self.root, refresh=True)

    def test_manifest_identity_duplicate_keys_and_self_hash_are_rejected(self):
        path = self.root / CHECK.MANIFEST
        data = copy.deepcopy(self.manifest)
        data['content_id'] = '0' * 64
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'identity mismatch'):
            CHECK.check(self.root)
        path.write_text('{"schema_version":1,"schema_version":1}')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            CHECK.check(self.root)
        self.manifest['files'].append({'path': CHECK.MANIFEST, 'sha256': '0' * 64,
                                       'bytes': 0, 'license': 'MIT'})
        self.manifest['files'].sort(key=lambda row: row['path'])
        self.save()
        with self.assertRaisesRegex(ValueError, 'cannot hash itself'):
            CHECK.check(self.root, refresh=True)

    def test_package_version_must_match_aom_module_version(self):
        init_path = self.root / 'aom/__init__.py'
        init_path.parent.mkdir(parents=True, exist_ok=True)
        raw = b'__version__ = "synthetic-fixture"\n'
        init_path.write_bytes(raw)
        self.manifest['files'].append({
            'path': 'aom/__init__.py',
            'sha256': CHECK.digest(raw),
            'bytes': len(raw),
            'license': 'MIT',
        })
        self.manifest['files'].sort(key=lambda row: row['path'])
        self.save()
        self.assertEqual('synthetic-fixture', CHECK.check(self.root)['package_version'])

        mismatched = b'__version__ = "0.99.0"\n'
        init_path.write_bytes(mismatched)
        self.row('aom/__init__.py')['sha256'] = CHECK.digest(mismatched)
        self.row('aom/__init__.py')['bytes'] = len(mismatched)
        self.save()
        with self.assertRaisesRegex(ValueError, 'Package version mismatch'):
            CHECK.check(self.root)
        with self.assertRaisesRegex(ValueError, 'Package version mismatch'):
            CHECK.check(self.root, refresh=True)

        missing = b'"""No version constant."""\n'
        init_path.write_bytes(missing)
        self.row('aom/__init__.py')['sha256'] = CHECK.digest(missing)
        self.row('aom/__init__.py')['bytes'] = len(missing)
        self.save()
        with self.assertRaisesRegex(ValueError, 'Missing string __version__'):
            CHECK.check(self.root)

    def test_repository_package_version_matches_module_version(self):
        import aom
        result = CHECK.check(ROOT)
        self.assertEqual(aom.__version__, result['package_version'])


if __name__ == '__main__':
    unittest.main()
