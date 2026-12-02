"""A failed or conflicting local update must retain the selected reading edition."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import local_mcp as local
import test_public_package as fixtures


class LocalMCPTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.PublicPackageTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.source = self.fixture.root
        self.root = self.source.parent / 'client'
        self.snapshot = 'b' * 64
        self.addCleanup(patch.stopall)
        patch.object(local, 'runtime_check').start()
        self.command = patch.object(local, 'command', side_effect=self.respond).start()

    def respond(self, python, source, operation, *args):
        if operation == 'build':
            return {'snapshot': self.snapshot}
        if operation == 'activate':
            return {'status': 'activated'}
        if operation == 'status':
            return {'status': 'active', 'state': {'snapshot': self.snapshot}}
        raise AssertionError(operation)

    def prepare(self, **kwargs):
        return local.prepare(self.source, self.root, Path(sys.executable),
                             kwargs.pop('expected_current', 'none'), **kwargs)

    def test_success_pins_a_copied_source_and_the_exact_snapshot(self):
        result = self.prepare(expected_snapshot=self.snapshot)
        self.assertEqual(self.fixture.manifest['content_id'], local.selected(self.root))
        self.assertEqual(self.snapshot, result['snapshot'])
        self.assertTrue((self.root / 'editions' / result['edition'] / 'source' / 'README.md').is_file())
        self.assertEqual(result, local.inspect_edition(self.root, result['edition']))

    def test_wrong_snapshot_does_not_select_or_activate_the_candidate(self):
        with self.assertRaisesRegex(ValueError, 'requested remote edition'):
            self.prepare(expected_snapshot='c' * 64)
        self.assertIsNone(local.selected(self.root))
        self.assertFalse(any(call.args[2] == 'activate' for call in self.command.call_args_list))
        self.assertFalse(list((self.root / 'editions').iterdir()))

    def test_conflicting_expected_edition_preserves_existing_selection(self):
        result = self.prepare()
        before = (self.root / 'active.json').read_bytes()
        with self.assertRaisesRegex(ValueError, 'changed'):
            self.prepare()
        self.assertEqual(before, (self.root / 'active.json').read_bytes())
        self.assertEqual(result['edition'], local.selected(self.root))

    def test_changed_installed_source_prevents_startup(self):
        result = self.prepare()
        (self.root / 'editions' / result['edition'] / 'source' / 'README.md').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'differs'):
            local.inspect_edition(self.root, result['edition'])

    def test_wrong_active_store_is_not_accepted_as_the_pinned_edition(self):
        result = self.prepare()
        self.snapshot = 'd' * 64
        with self.assertRaisesRegex(ValueError, 'snapshot mismatch'):
            local.inspect_edition(self.root, result['edition'])

    def test_update_lock_does_not_overwrite_another_update(self):
        self.root.mkdir()
        lock = self.root / '.update-lock'
        lock.write_text('another update')
        with self.assertRaises(FileExistsError):
            self.prepare()
        self.assertEqual('another update', lock.read_text())


if __name__ == '__main__':
    unittest.main()
