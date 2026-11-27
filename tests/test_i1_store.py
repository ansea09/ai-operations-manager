"""Failure-boundary and concurrent-administrator tests for actual local state."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from aom.build import build
from aom.common import AOMError
from aom.store import activate, active_snapshot, cursor_secret, status

ROOT = Path(__file__).resolve().parents[1]


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = Path(self.temp.name) / "store"
        self.s1 = build(ROOT / "examples/i1/s1", Path("selection.json"), self.store)["snapshot"]
        self.s2 = build(ROOT / "examples/i1/s2", Path("selection.json"), self.store)["snapshot"]

    def pointer(self):
        return (self.store / "current.json").read_bytes()

    def test_build_does_not_activate_and_key_is_stable(self):
        self.assertEqual("inactive", status(self.store)["status"])
        activate(self.store, self.s1, None)
        before = self.pointer()
        secret = cursor_secret(self.store)
        self.assertEqual(32, len(secret))
        self.assertEqual("unchanged", activate(self.store, self.s1, self.s1)["status"])
        self.assertEqual(before, self.pointer())
        activate(self.store, self.s2, self.s1)
        self.assertEqual(secret, cursor_secret(self.store))
        self.assertEqual(0o600, (self.store / ".cursor-key").stat().st_mode & 0o777)

    def test_failed_pointer_replace_leaves_previous_bytes(self):
        activate(self.store, self.s1, None)
        before = self.pointer()
        with patch("aom.store.os.replace", side_effect=OSError("injected failure")):
            with self.assertRaises(AOMError):
                activate(self.store, self.s2, self.s1)
        self.assertEqual(before, self.pointer())
        self.assertFalse(list(self.store.glob(".current-*")))

    def test_directory_sync_failure_reports_already_visible_state(self):
        activate(self.store, self.s1, None)
        import aom.store as module
        actual_fsync = module.os.fsync
        import stat
        import os

        def fail_only_directory(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                raise OSError("injected directory sync failure")
            return actual_fsync(fd)

        with patch("aom.store.os.fsync", side_effect=fail_only_directory):
            result = activate(self.store, self.s2, self.s1)
        self.assertEqual("not_confirmed", result["directory_sync"])
        self.assertEqual(self.s2, active_snapshot(self.store)[0])

    def test_compare_current_rejects_stale_writer_without_change(self):
        activate(self.store, self.s1, None)
        activate(self.store, self.s2, self.s1)
        before = self.pointer()
        with self.assertRaises(AOMError) as error:
            activate(self.store, self.s1, self.s1)
        self.assertEqual("snapshot_mismatch", error.exception.code)
        self.assertEqual(before, self.pointer())

    def test_two_first_activations_cannot_both_win(self):
        def attempt(snapshot):
            try:
                return activate(self.store, snapshot, None)["state"]["snapshot"]
            except AOMError as error:
                return error.code

        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(attempt, [self.s1, self.s2]))
        self.assertEqual(1, outcomes.count("snapshot_mismatch"))
        state = status(self.store)["state"]
        self.assertEqual(1, state["generation"])
        self.assertIn(state["snapshot"], outcomes)

    def test_rollback_requires_history_and_revalidates_target(self):
        activate(self.store, self.s1, None)
        before = self.pointer()
        with self.assertRaises(AOMError):
            activate(self.store, self.s2, self.s1, rollback=True)
        self.assertEqual(before, self.pointer())
        activate(self.store, self.s2, self.s1)
        before = self.pointer()
        (self.store / "snapshots" / self.s1 / "index.sqlite").write_bytes(b"corrupt")
        with self.assertRaises(AOMError):
            activate(self.store, self.s1, self.s2, rollback=True)
        self.assertEqual(before, self.pointer())

    def test_pointer_symlink_is_not_followed(self):
        target = Path(self.temp.name) / "outside.json"
        target.write_text("private marker")
        (self.store / "current.json").symlink_to(target)
        with self.assertRaises(AOMError):
            activate(self.store, self.s1, None)
        self.assertEqual("private marker", target.read_text())


if __name__ == "__main__":
    unittest.main()
