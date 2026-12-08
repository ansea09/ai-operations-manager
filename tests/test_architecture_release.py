"""Local release/restore regressions using disposable internal synthetic data."""
from __future__ import annotations
import ast
from copy import deepcopy
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from aom.admission import record_disposition, policy_record
from aom.build import build
from aom.common import AOMError, canonical_bytes, sha256_bytes
from aom.release import (MODULES, MODULE_RESOURCES, pack_release, verify_release, restore_release,
                         _publish_new)
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]


class LocalReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='aom-release-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.store = self.root / 'source-store'
        self.source = self.root / 'source-code'
        (self.source / 'aom').mkdir(parents=True)
        (self.source / 'schemas').mkdir()
        # The stdlib local-core trial intentionally has no serving dependency lock.
        # Separate tests exercise lock checks; no SDK installation is implied here.
        for module in MODULES:
            path = ROOT / 'aom' / (module + '.py')
            if path.exists():
                shutil.copyfile(path, self.source / 'aom' / path.name)
                for resource in MODULE_RESOURCES.get(module, ()):
                    destination = self.source / resource
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(ROOT / resource, destination)
        shutil.copyfile(ROOT / 'schemas/application-contract.schema.json', self.source / 'schemas/application-contract.schema.json')
        (self.source / 'aom/__init__.py').write_text('__version__ = "0.2.0-archived-test"\n')
        self.manifest = build(ROOT / 'examples/i1/s1', Path('selection.json'), self.store)
        self.snapshot = self.manifest['snapshot']
        activate(self.store, self.snapshot, None)
        self.bundle = self.root / 'release'
        self.destination = self.root / 'restored'

    def pack(self, **kwargs):
        return pack_release(self.store, self.snapshot, self.bundle, self.source, **kwargs)

    def record(self):
        return json.loads((self.bundle / 'release.json').read_text())

    def change_record(self, record):
        record['release_id'] = sha256_bytes(canonical_bytes(record['identity']))
        (self.bundle / 'release.json').write_bytes(canonical_bytes(record) + b'\n')

    def call_restored(self, request):
        process = subprocess.run([sys.executable, '-B', '-m', 'aom', 'call',
                                  '--store', str(self.destination / 'store')],
                                 cwd=self.destination / 'app', input=json.dumps(request),
                                 text=True, capture_output=True, timeout=15,
                                 env={'PATH': os.environ.get('PATH', ''), 'PYTHONDONTWRITEBYTECODE': '1'})
        self.assertEqual(0, process.returncode, process.stdout + process.stderr)
        return json.loads(process.stdout)

    def disposition(self, status):
        return record_disposition(self.store, self.snapshot, status, reason='Local trial policy.',
                                  decision_ref='test:release-policy', expected_revision=policy_record(self.store)['revision'])

    def test_fixed_allowlist_excludes_secrets_unrelated_code_and_private_material(self):
        secret = b'UNRELATED_PRIVATE_MARKER_123'
        for relative in ('aom/unrelated.py', 'research/private.md', '.env', 'scripts/configure_api.py', '.cursor-key'):
            path = self.source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(secret)
        record = self.pack()
        self.assertEqual(record, verify_release(self.bundle))
        files = record['identity']['files']
        self.assertNotIn('app/aom/unrelated.py', files)
        self.assertTrue(all('.cursor-key' not in name and 'dispositions.json' not in name for name in files))
        self.assertTrue(all(secret not in path.read_bytes() for path in self.bundle.rglob('*') if path.is_file()))
        self.assertTrue((self.store / '.cursor-key').exists())

    def test_release_identity_excludes_pack_time_and_policy_revision(self):
        first = self.pack()
        self.disposition('available')
        second = pack_release(self.store, self.snapshot, self.root / 'second-release', self.source)
        self.assertEqual(first['release_id'], second['release_id'])
        self.assertEqual(0, first['policy_observation']['revision'])
        self.assertEqual(1, second['policy_observation']['revision'])

    def test_current_archive_contains_exact_runtime_dependency_closure(self):
        record = self.pack()
        files = record['identity']['files']
        for module in ('navigation', 'hosting', 'discovery', 'reading'):
            self.assertIn(f'app/aom/{module}.py', files)
        for resource in ('corpus/en/contracts/search-entry-terms.json',
                         'corpus/en/contracts/unit-human-faces.json'):
            self.assertIn('app/' + resource, files)
            self.assertEqual((self.source / resource).read_bytes(), (self.bundle / 'app' / resource).read_bytes())
        for relative in files:
            if not relative.startswith('app/aom/') or not relative.endswith('.py'):
                continue
            archived = (self.bundle / relative).read_bytes()
            self.assertEqual((self.source / relative.removeprefix('app/')).read_bytes(), archived)
            # Include lazy imports: CLI restoration and HTTP serving share this archive.
            for node in ast.walk(ast.parse(archived)):
                if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module:
                    dependency = f'app/aom/{node.module.split(".")[0]}.py'
                    self.assertIn(dependency, files, f'{relative} imports missing {dependency}')

    def test_pack_rejects_missing_runtime_helper_or_resource(self):
        for relative in ('aom/discovery.py', 'aom/reading.py', 'corpus/en/contracts/search-entry-terms.json'):
            path = self.source / relative
            original = path.read_bytes()
            path.unlink()
            try:
                with self.subTest(relative=relative), self.assertRaises(AOMError):
                    self.pack()
                self.assertFalse(self.bundle.exists())
            finally:
                path.write_bytes(original)

    def test_restored_search_uses_archived_discovery_code_and_dictionary(self):
        record = self.pack()
        restore_release(self.bundle, self.destination, self.store)
        # The restored subprocess has a separate cwd and no PYTHONPATH; source
        # resources cannot accidentally satisfy a missing archive dependency.
        for query in ('queue', 'unmatchablezzzzword'):
            response = self.call_restored({'tool': 'search', 'arguments': {
                'query': query, 'expected_snapshot': self.snapshot}})
            self.assertEqual('ok', response['status'], response)
            self.assertEqual('compact', response['data']['detail_level'])
        dictionary = response['data']['recovery']['dictionary']
        self.assertEqual(record['identity']['files']['app/' + dictionary['source_path']], dictionary['sha256'])
        self.assertEqual([], response['data']['results'])

    def test_restored_archived_code_reads_exact_bytes_with_new_key(self):
        record = self.pack(configuration={'port': 8123})
        before = {p.relative_to(self.bundle).as_posix(): p.read_bytes() for p in self.bundle.rglob('*') if p.is_file()}
        result = restore_release(self.bundle, self.destination, self.store)
        self.assertEqual('restored', result['status'])
        self.assertEqual(record['release_id'], result['release_id'])
        self.assertEqual(record['identity']['code_identity'], result['code_identity'])
        for relative in record['identity']['files']:
            if relative.startswith('app/'):
                self.assertEqual((self.bundle / relative).read_bytes(),
                                 (self.destination / relative).read_bytes(), relative)
        self.assertEqual(self.snapshot, result['active_snapshot'])
        self.assertEqual(8123, json.loads((self.destination / 'settings.json').read_text())['port'])
        self.assertNotEqual((self.store / '.cursor-key').read_bytes(), (self.destination / 'store/.cursor-key').read_bytes())
        status = self.call_restored({'tool': 'get_corpus_status', 'arguments': {}})
        self.assertEqual('0.2.0-archived-test', status['data']['server_version'])
        response = self.call_restored({'tool': 'read_pattern', 'arguments': {'pattern_id': 'FIX.P01', 'expected_snapshot': self.snapshot}})
        self.assertEqual((ROOT / 'examples/i1/s1/corpus/en/FIX.P01.md').read_bytes(), response['data']['text'].encode('utf-8'))
        self.assertEqual(before, {p.relative_to(self.bundle).as_posix(): p.read_bytes() for p in self.bundle.rglob('*') if p.is_file()})

    def test_existing_destination_is_never_overwritten(self):
        self.pack()
        self.destination.mkdir()
        sentinel = self.destination / 'keep'
        sentinel.write_bytes(b'unchanged')
        with self.assertRaises(AOMError):
            restore_release(self.bundle, self.destination, self.store)
        self.assertEqual(b'unchanged', sentinel.read_bytes())
        before = (self.bundle / 'release.json').read_bytes()
        with self.assertRaises(AOMError):
            self.pack()
        self.assertEqual(before, (self.bundle / 'release.json').read_bytes())

    def test_atomic_publication_refuses_concurrent_destination_reservation(self):
        temporary = self.root / 'candidate'
        temporary.mkdir()
        (temporary / 'new').write_text('new')
        self.destination.mkdir()
        with self.assertRaises(FileExistsError):
            _publish_new(temporary, self.destination)
        self.assertTrue((temporary / 'new').exists())
        self.assertEqual([], list(self.destination.iterdir()))

    def test_tampered_artifact_is_rejected_without_destination(self):
        self.pack()
        (self.bundle / 'app/aom/common.py').write_text('tampered')
        with self.assertRaises(AOMError):
            verify_release(self.bundle)
        with self.assertRaises(AOMError):
            restore_release(self.bundle, self.destination, self.store)
        self.assertFalse(self.destination.exists())

    def test_unsupported_format_abi_scope_and_tuple_are_rejected(self):
        original = self.pack()
        mutations = [('format', 'future-release'), ('python', '0.0'), ('scope', 'public'), ('snapshot_format', 'future-snapshot')]
        for field, value in mutations:
            record = deepcopy(original)
            if field == 'format': record['format_version'] = value
            elif field == 'python': record['identity']['runtime']['python_abi'] = value
            elif field == 'scope': record['identity']['scope'] = value
            else: record['identity'][field] = value
            self.change_record(record)
            with self.subTest(field=field), self.assertRaises(AOMError):
                restore_release(self.bundle, self.destination, self.store)
            self.assertFalse(self.destination.exists())

    def test_current_revocation_overrules_archived_available_policy(self):
        record = self.pack()
        self.assertEqual('available', record['policy_observation']['disposition'])
        for status in ('republication_blocked', 'unavailable'):
            self.disposition(status)
            with self.subTest(status=status), self.assertRaises(AOMError):
                restore_release(self.bundle, self.destination, self.store)
            self.assertFalse(self.destination.exists())
            with self.assertRaises(AOMError):
                pack_release(self.store, self.snapshot, self.root / ('denied-' + status), self.source)

    def test_restore_copies_current_dispositions_and_binds_their_revision(self):
        self.pack()
        current = self.disposition('withdrawn_from_discovery')
        result = restore_release(self.bundle, self.destination, self.store)
        self.assertEqual(current['revision'], result['policy_observation']['revision'])
        self.assertEqual(current, policy_record(self.destination / 'store'))
        search = self.call_restored({'tool': 'search', 'arguments': {'query': 'queue'}})
        self.assertEqual('unavailable', search['error']['code'])
        direct = self.call_restored({'tool': 'read_pattern', 'arguments': {'pattern_id': 'FIX.P01', 'expected_snapshot': self.snapshot}})
        self.assertEqual('ok', direct['status'])

    def test_source_policy_lock_is_held_until_restoration_publication(self):
        self.pack()
        checked = []
        def publish(candidate, destination):
            fd = os.open(self.store / '.admin.lock', os.O_RDWR)
            try:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                checked.append(True)
            finally:
                os.close(fd)
            _publish_new(candidate, destination)
        with patch('aom.release._publish_new', side_effect=publish):
            restore_release(self.bundle, self.destination, self.store)
        self.assertEqual([True], checked)

    def test_unexpected_files_directories_and_symlinks_are_rejected(self):
        self.pack()
        extra = self.bundle / 'unexpected'
        for kind in ('file', 'directory', 'symlink'):
            if kind == 'file': extra.write_text('unexpected')
            elif kind == 'directory': extra.mkdir()
            else: extra.symlink_to(self.source / 'aom/common.py')
            with self.subTest(kind=kind), self.assertRaises(AOMError):
                verify_release(self.bundle)
            if kind == 'directory': extra.rmdir()
            else: extra.unlink()

    def test_allowlisted_source_symlink_is_not_followed(self):
        schema = self.source / 'schemas/application-contract.schema.json'
        schema.unlink()
        schema.symlink_to(ROOT / 'schemas/application-contract.schema.json')
        with self.assertRaises(AOMError):
            self.pack()
        self.assertFalse(self.bundle.exists())

    def test_exact_dependency_lock_is_checked_without_installation(self):
        lock = self.source / 'requirements-serving.lock'
        for invalid in ('mcp>=1', 'aom-deliberately-missing-dependency==999.0', 'mcp==1\nmcp==2'):
            lock.write_text(invalid + '\n')
            with self.subTest(lock=invalid), self.assertRaises(AOMError):
                self.pack()
            self.assertFalse(self.bundle.exists())
        lock.write_text('example-serving-package==1.2.3\n')
        with patch('aom.release.importlib.metadata.version', return_value='1.2.3'):
            record = self.pack()
            self.assertIsNotNone(record['identity']['dependency_lock_sha256'])
        with patch('aom.release.importlib.metadata.version', return_value='1.2.4'), self.assertRaises(AOMError):
            verify_release(self.bundle)

    def test_failed_archived_activation_cleans_temporary_destination(self):
        self.pack()
        failure = subprocess.CompletedProcess(args=[], returncode=1, stdout='failed', stderr='')
        with patch('aom.release.subprocess.run', return_value=failure), self.assertRaises(AOMError):
            restore_release(self.bundle, self.destination, self.store)
        self.assertFalse(self.destination.exists())
        self.assertEqual([], list(self.root.glob('.aom-restore-*')))

    def test_successful_looking_activation_without_actual_state_is_rejected(self):
        self.pack()
        claimed = subprocess.CompletedProcess(args=[], returncode=0,
                    stdout=json.dumps({'status': 'activated', 'state': {'snapshot': self.snapshot}}), stderr='')
        with patch('aom.release.subprocess.run', return_value=claimed), self.assertRaises(AOMError):
            restore_release(self.bundle, self.destination, self.store)
        self.assertFalse(self.destination.exists())
        self.assertEqual([], list(self.root.glob('.aom-restore-*')))

    def test_archived_restore_does_not_require_current_snapshot_profile_support(self):
        self.pack()
        # Simulate a newer operator runtime that dropped the archived profile.
        # The archived subprocess still imports its own bundled snapshot module.
        with patch('aom.release.verify_snapshot', side_effect=AOMError('unavailable', 'Current profile support removed.')):
            self.assertEqual(self.snapshot, verify_release(self.bundle)['identity']['snapshot'])
            restored = restore_release(self.bundle, self.destination, self.store)
        self.assertEqual(self.snapshot, restored['active_snapshot'])
        response = self.call_restored({'tool': 'read_pattern', 'arguments': {'pattern_id': 'FIX.P01', 'expected_snapshot': self.snapshot}})
        self.assertEqual('ok', response['status'])

    def test_configuration_cannot_expose_public_listener(self):
        for settings in ({'host': '0.0.0.0'}, {'scope': 'public'}, {'port': True}, {'transport': 'remote'}, {'unknown': 'field'}):
            with self.subTest(settings=settings), self.assertRaises(AOMError):
                self.pack(configuration=settings)
        self.assertFalse(self.bundle.exists())

    def test_legacy_three_asset_0300_bundle_verifies_and_restores(self):
        # Simulate a pre-0.31.0 archive whose web modules only reference the original 3 assets.
        self.pack()
        record = self.record()
        extra_assets = [
            'app/' + r for r in MODULE_RESOURCES['web']
            if r not in ('aom/assets/library.css', 'aom/assets/mark.svg', 'aom/assets/connect.js')
        ]
        for rel in extra_assets:
            (self.bundle / rel).unlink()
            record['identity']['files'].pop(rel, None)
        # Replace archived web/web_routes/library.css with minimal 0.30.0-like stubs referencing only the 3 assets.
        for rel, body in (
            ('app/aom/web.py', b'ASSETS = ("library.css", "mark.svg", "connect.js")\n'),
            ('app/aom/web_routes.py', b'ASSET_TYPES = ("library.css", "mark.svg", "connect.js")\n'),
            ('app/aom/assets/library.css', b':root { --brand-mark-url: url("/assets/mark.svg"); }\n'),
        ):
            (self.bundle / rel).write_bytes(body)
            record['identity']['files'][rel] = sha256_bytes(body)
        app_hashes = {k: v for k, v in record['identity']['files'].items() if k.startswith('app/')}
        record['identity']['code_identity'] = sha256_bytes(canonical_bytes(app_hashes))
        self.change_record(record)
        self.assertEqual(self.snapshot, verify_release(self.bundle)['identity']['snapshot'])
        restored = restore_release(self.bundle, self.destination, self.store)
        self.assertEqual('restored', restored['status'])
        self.assertEqual(self.snapshot, restored['active_snapshot'])


if __name__ == '__main__':
    unittest.main()
