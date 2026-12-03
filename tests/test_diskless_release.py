"""Diskless releases carry immutable public bytes and stage isolated instances."""
from contextlib import contextmanager, redirect_stderr
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile
import unittest
from unittest.mock import patch

from aom.common import AOMError, sha256_bytes
from aom.library import Library
from aom.release_policy import FORMAT
from aom.store import cursor_secret, status
from scripts import build_release as builder, start_public as start

ROOT = Path(__file__).resolve().parents[1]
KEY = bytes(range(32)).hex()


class RuntimeTests(unittest.TestCase):
    def test_serving_pins_match_the_dependency_inventory(self):
        inventory = json.loads((ROOT / 'DEPENDENCIES.json').read_bytes())
        filename = 'requirements-serving.lock'
        raw = (ROOT / filename).read_bytes()
        receipt, = (ref for ref in inventory['requirements'] if ref['path'] == filename)
        self.assertEqual(sha256_bytes(raw), receipt['sha256'])
        pins = dict(line.split('==') for line in raw.decode().splitlines() if line and not line.startswith('#'))
        self.assertEqual(inventory['counts']['serving'], len(pins))
        self.assertEqual(pins, {item['name']: item['version'] for item in inventory['packages']
                                if item['requirement_file'] == filename})
        self.assertEqual(pins['mcp'], pins['mcp-types'])

    def test_blueprint_and_source_checks_use_the_project_interpreter(self):
        version = (ROOT / '.python-version').read_text().strip()
        self.assertRegex(version, r'^3\.\d+\.\d+$')
        self.assertIn(f"- key: PYTHON_VERSION\n        value: '{version}'", (ROOT / 'render.yaml').read_text())
        self.assertIn("python-version-file: '.python-version'", (ROOT / '.github/workflows/ci.yml').read_text())

    def test_release_command_refuses_a_different_interpreter_before_build(self):
        with patch.object(builder.platform, 'python_version', return_value='0.0.0'), \
                patch.object(builder, 'build_release') as build, redirect_stderr(StringIO()) as output:
            self.assertEqual(1, builder.main([]))
            build.assert_not_called()
            self.assertEqual({'status': 'python_version_mismatch'}, json.loads(output.getvalue()))


class DisklessReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        cls.source = cls.root / 'source'
        selection = json.loads((ROOT / builder.SELECTION).read_bytes())
        files = [builder.SELECTION, 'package-manifest.json']
        files += [row['path'] for key in ('license_files', 'units') for row in selection[key]]
        for name in files:
            target = cls.source / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        cls.release = cls.root / 'release'
        cls.snapshot = builder.build_release(cls.source, cls.release)

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.case = Path(temporary.name)
        self.store = self.case / 'store'

    @contextmanager
    def policy(self, editions):
        # A distinct control source per test avoids a prior reader's freshness cache.
        url = 'https://policy.example.org/' + self.case.name
        control = {'format': FORMAT, 'revision': 1, 'editions': {
            snapshot: {'disposition': disposition, 'replacement': None}
            for snapshot, disposition in editions.items()}}
        with patch.dict(os.environ, {'AOM_RELEASE_POLICY_URL': url}), \
                patch('aom.release_policy._fetch', return_value=control), \
                patch('aom.release_policy.time') as clock:
            now = [100.0]
            clock.monotonic.side_effect = lambda: now[0]
            clock.sleep.side_effect = lambda seconds: now.__setitem__(0, now[0] + seconds)
            yield

    def stage(self, release=None, key=KEY):
        return start.stage_release(self.source, release or self.release, self.store, key)

    def test_build_includes_only_public_snapshot_and_marker_and_never_overwrites(self):
        self.assertEqual({'release.json', self.snapshot}, {p.name for p in self.release.iterdir()})
        folder, manifest_hash = builder.release_snapshot(self.source, self.release)
        self.assertEqual(manifest_hash, sha256_bytes((folder / 'manifest.json').read_bytes()))
        manifest = builder.verify_snapshot(folder)
        self.assertEqual(builder.PUBLIC_SCOPE, manifest['content_identity']['scope'])
        self.assertEqual({'manifest.json', *manifest['artifacts']}, {
            p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()})
        with self.assertRaises(ValueError):
            builder.build_release(self.source, self.release)
        self.assertEqual(manifest_hash, sha256_bytes((folder / 'manifest.json').read_bytes()))

    def test_process_restart_and_overlap_use_stable_key_without_reusing_local_state(self):
        self.store.mkdir()
        (self.store / 'current.json').write_text('stale pointer from another process')
        query = {'tool': 'search', 'arguments': {'query': 'flow', 'limit': 1}}
        with self.policy({self.snapshot: 'available'}), patch('aom.store.secrets.token_bytes') as random_key, \
                patch('aom.build._index') as rebuild:
            with self.stage() as (first, snapshot):
                self.assertEqual(self.snapshot, snapshot)
                first_page = Library(first).call(query)['data']
                cursor = first_page['next_cursor']
                self.assertTrue(cursor)
                follow = {'tool': 'search', 'arguments': {**query['arguments'], 'cursor': cursor}}
                with self.stage() as (second, _):
                    self.assertNotEqual(first, second)
                    self.assertEqual(bytes.fromhex(KEY), cursor_secret(second))
                    self.assertEqual(0o600, stat.S_IMODE((second / '.cursor-key').stat().st_mode))
                    self.assertEqual(Library(first).call(follow)['data'], Library(second).call(follow)['data'])
            with self.stage() as (restarted, _):
                self.assertFalse(first.exists())
                self.assertEqual(1, status(restarted)['state']['generation'])
                self.assertEqual('ok', Library(restarted).call(follow)['status'])
            random_key.assert_not_called()
            rebuild.assert_not_called()
        self.assertEqual({'current.json'}, {p.name for p in self.store.iterdir()})

    def test_staging_rejects_archive_tampering_and_cleanup_precedes_listener(self):
        for kind in ('marker', 'index', 'extra', 'link', 'snapshot extra'):
            with self.subTest(kind=kind):
                copy = self.case / kind
                shutil.copytree(self.release, copy)
                folder = copy / self.snapshot
                if kind == 'marker':
                    marker = json.loads((copy / 'release.json').read_bytes())
                    marker['manifest_sha256'] = '0' * 64
                    (copy / 'release.json').write_text(json.dumps(marker))
                elif kind == 'index':
                    (folder / 'index.sqlite').write_bytes(b'wrong index')
                elif kind == 'extra':
                    (copy / 'current.json').write_text('operator history')
                elif kind == 'link':
                    (folder / 'index.sqlite').unlink()
                    (folder / 'index.sqlite').symlink_to(self.release / self.snapshot / 'index.sqlite')
                else:
                    (folder / '.cursor-key').write_bytes(b'unexpected secret')
                with self.policy({self.snapshot: 'available'}), self.assertRaises((AOMError, ValueError)):
                    with self.stage(copy):
                        self.fail('An unverified release reached the serving boundary.')
                self.assertFalse(self.store.exists() and list(self.store.iterdir()))

    def test_rollback_requires_matching_checkout_and_current_permission(self):
        old_source = self.case / 'old-source'
        shutil.copytree(self.source, old_source)
        selected = old_source / builder.SELECTION
        value = json.loads(selected.read_bytes())
        value['source_revisions'][0]['revision'] += '-other-release'
        selected.write_text(json.dumps(value))
        old_release = self.case / 'old-release'
        older = builder.build_release(old_source, old_release)
        self.assertNotEqual(older, self.snapshot)
        with self.policy({older: 'available', self.snapshot: 'available'}):
            for source, release, expected in (
                    (old_source, old_release, older), (self.source, self.release, self.snapshot),
                    (old_source, old_release, older)):
                with start.stage_release(source, release, self.store, KEY) as (instance, actual):
                    self.assertEqual(expected, actual)
                    self.assertEqual(actual, status(instance)['state']['snapshot'])
            with self.assertRaises(start.StartupFailure), self.stage(old_release):
                self.fail('A stale release was accepted for another checkout.')
            marker = json.loads((old_release / 'release.json').read_bytes())
            marker['selection_sha256'] = sha256_bytes((self.source / builder.SELECTION).read_bytes())
            (old_release / 'release.json').write_text(json.dumps(marker))
            with self.assertRaises(start.StartupFailure), self.stage(old_release):
                self.fail('A forged marker overrode the reviewed selection.')

    def test_start_refuses_absent_approval_revocation_or_missing_key_without_fallback(self):
        base = {'AOM_PUBLIC_ORIGIN': 'https://library.example.org', 'AOM_STORE': str(self.store),
                'AOM_RELEASE_DIR': str(self.release), 'AOM_CURSOR_KEY_HEX': KEY}
        configurations = [
            ({'AOM_RELEASE_DIR': ''}, {self.snapshot: 'available'}),
            ({'AOM_CURSOR_KEY_HEX': None}, {self.snapshot: 'available'}),
            ({'AOM_CURSOR_KEY_HEX': 'x' * 64}, {self.snapshot: 'available'}),
            ({'AOM_CURSOR_KEY_FILE': str(self.case / 'secret')}, {self.snapshot: 'available'}),
            ({'AOM_CURSOR_KEY_FILE': 'relative', 'AOM_CURSOR_KEY_HEX': None}, {self.snapshot: 'available'}),
            ({'AOM_CURSOR_KEY_FILE': str(self.case / 'missing'), 'AOM_CURSOR_KEY_HEX': None}, {self.snapshot: 'available'}),
            ({'AOM_EXPECTED_CURRENT': self.snapshot}, {self.snapshot: 'available'}),
            ({}, {}),
            ({}, {self.snapshot: 'republication_blocked'}),
            ({}, {self.snapshot: 'unavailable'}),
        ]
        for i, (changes, editions) in enumerate(configurations):
            env = {k: v for k, v in {**base, **changes}.items() if v is not None}
            with self.subTest(case=i), patch.dict(os.environ, env, clear=True), \
                    patch.object(start, 'ROOT', self.source), patch.object(start, 'prepare') as fallback, \
                    patch('aom.server.run_http') as run, redirect_stderr(StringIO()) as error, \
                    patch('aom.release_policy._last', None), self.policy(editions):
                self.assertEqual(1, start.main())
                run.assert_not_called()
                fallback.assert_not_called()
                self.assertNotIn(KEY, error.getvalue())
                self.assertNotIn(str(self.store), error.getvalue())
                refused = json.loads(error.getvalue().splitlines()[-1])
                self.assertEqual('startup_refused', refused['status'])
                self.assertIn(refused['phase'], {'release_artifact', 'cursor_key',
                                                'release_configuration', 'publication_policy'})
                self.assertNotEqual('unexpected_startup_error', refused['reason'])
        self.assertFalse(self.store.exists() and list(self.store.iterdir()))

    def test_key_file_accepts_one_trailing_newline_and_rejects_nonregular_or_malformed_input(self):
        path = self.case / 'cursor'
        env = {'AOM_CURSOR_KEY_FILE': str(path)}
        for suffix in ('', '\n'):
            path.write_text(KEY + suffix)
            self.assertEqual(KEY, start.configured_cursor_key(env))
        for material in (KEY + '\n\n', KEY + 'x' * 500, ' bad ', 'z' * 64):
            path.write_text(material)
            with self.assertRaises(start.StartupFailure), self.stage(key=start.configured_cursor_key(env)):
                self.fail('An invalid cursor key reached the serving boundary.')
        path.unlink()
        path.symlink_to(self.release / 'release.json')
        with self.assertRaises(OSError):
            start.configured_cursor_key(env)
        path.unlink()
        os.mkfifo(path)
        with self.assertRaises(ValueError):
            start.configured_cursor_key(env)

    def test_projected_render_key_stays_inside_the_secret_mount(self):
        mount = self.case / 'secrets'
        version = mount / '..revision'
        version.mkdir(parents=True)
        (version / 'cursor').write_text(KEY + '\n')
        (mount / '..data').symlink_to(version.name)
        cursor = mount / 'cursor'
        cursor.symlink_to('..data/cursor')
        env = {'AOM_CURSOR_KEY_FILE': str(cursor)}
        with patch.object(start, 'RENDER_SECRETS', mount):
            self.assertEqual(KEY, start.configured_cursor_key(env))
            outside = self.case / 'another-key'
            outside.write_text(KEY)
            cursor.unlink()
            cursor.symlink_to(outside)
            with self.assertRaises(ValueError):
                start.configured_cursor_key(env)

    def test_start_passes_exact_snapshot_to_readiness_and_stages_provider_key(self):
        env = {'AOM_PUBLIC_ORIGIN': 'https://library.example.org', 'AOM_STORE': str(self.store),
               'AOM_RELEASE_DIR': str(self.release), 'AOM_CURSOR_KEY_HEX': KEY}
        secret = self.case / 'provider-secret'
        secret.write_text(env.pop('AOM_CURSOR_KEY_HEX') + '\n')
        env['AOM_CURSOR_KEY_FILE'] = str(secret)
        observed = []

        def listen(store, port, *, ready_snapshot, **kwargs):
            observed.append((store, ready_snapshot, port, cursor_secret(store)))
            self.assertEqual(status(store)['state']['snapshot'], ready_snapshot)

        with patch.dict(os.environ, env, clear=True), self.policy({self.snapshot: 'available'}), \
                patch.object(start, 'ROOT', self.source), patch('aom.server.run_http', side_effect=listen), \
                patch('builtins.print'):
            self.assertEqual(0, start.main())
        self.assertEqual(1, len(observed))
        store, snapshot, port, key = observed[0]
        self.assertEqual((self.snapshot, 8080, bytes.fromhex(KEY)), (snapshot, port, key))
        self.assertFalse(store.exists())

    def test_one_startup_recovers_before_activation_and_listener(self):
        env = {'AOM_PUBLIC_ORIGIN': 'https://library.example.org', 'AOM_STORE': str(self.store),
               'AOM_RELEASE_DIR': str(self.release), 'AOM_CURSOR_KEY_HEX': KEY}
        missing = {'format': FORMAT, 'revision': 1, 'editions': {}}
        available = {'format': FORMAT, 'revision': 2, 'editions': {
            self.snapshot: {'disposition': 'available', 'replacement': None}}}
        responses = iter([TimeoutError('secret network detail'), missing, available])

        def fetch(*args, **kwargs):
            self.assertFalse(any(self.store.glob('instance-*/current.json')))
            run.assert_not_called()
            response = next(responses)
            if isinstance(response, Exception):
                raise response
            return response

        with patch.dict(os.environ, env, clear=True), self.policy({}), \
                patch.object(start, 'ROOT', self.source), patch('aom.server.run_http') as run, \
                patch('aom.release_policy._fetch', side_effect=fetch) as request, \
                patch('builtins.print') as output:
            self.assertEqual(0, start.main())
        self.assertEqual(3, request.call_count)
        run.assert_called_once()
        events = [json.loads(call.args[0]) for call in output.call_args_list]
        self.assertEqual(['startup_retry', 'startup_retry', 'public_release_prepared'],
                         [event['status'] for event in events])
        self.assertEqual(['policy_fetch_timeout', 'policy_snapshot_unlisted'],
                         [event['reason'] for event in events[:-1]])
        self.assertNotIn(KEY, json.dumps(events))
        self.assertNotIn('secret network detail', json.dumps(events))
        self.assertFalse(list(self.store.iterdir()))


if __name__ == '__main__':
    unittest.main()
