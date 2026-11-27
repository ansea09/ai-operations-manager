"""Independent I1 acceptance through the real CLI, without builder helper calls.

These local synthetic tests do not establish MCP wire compatibility, public
admission, production durability or an enterprise outcome.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples" / "i1"


class I1CommandLineAcceptance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="aom-i1-acceptance-")
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        self.store = self.work / "store"
        self.environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_API_KEY"):
            self.environment.pop(key, None)

    def cli(self, *arguments, request=None, succeeds=True, raw=None):
        process = subprocess.run(
            [sys.executable, "-B", "-m", "aom", *map(str, arguments)],
            cwd=ROOT,
            env=self.environment,
            input=raw if raw is not None else (
                json.dumps(request, ensure_ascii=False) if request is not None else None
            ),
            text=True,
            capture_output=True,
            timeout=20,
        )
        if succeeds:
            self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        else:
            self.assertNotEqual(process.returncode, 0, process.stdout + process.stderr)
        self.assertNotIn("Traceback", process.stderr + process.stdout)
        self.assertEqual(process.stderr, "", process.stderr)
        try:
            result = json.loads(process.stdout)
        except ValueError:
            self.fail(f"CLI did not return one JSON object: {process.stdout!r}")
        self.assertIsInstance(result, dict)
        return result

    def build(self, revision="s1", *, source=None, store=None, succeeds=True):
        source = source or EXAMPLES / revision
        return self.cli(
            "build", "--source-root", source,
            "--selection", source / "selection.json",
            "--store", store or self.store, succeeds=succeeds,
        )

    def activate(self, snapshot, expected="none", *, rollback=False, succeeds=True):
        return self.cli(
            "rollback" if rollback else "activate", "--store", self.store,
            "--snapshot", snapshot, "--expected-current", expected,
            succeeds=succeeds,
        )

    def call(self, tool, **arguments):
        return self.cli("call", "--store", self.store,
                        request={"tool": tool, "arguments": arguments})

    def current_bytes(self):
        return (self.store / "current.json").read_bytes()

    def source_pattern(self, revision="s1", *, source=None):
        source = source or EXAMPLES / revision
        selection = json.loads((source / "selection.json").read_text())
        unit = next(item for item in selection["units"]
                    if item.get("metadata", item)["id"] == "FIX.P01")
        return (source / unit["path"]).read_bytes()

    def test_build_search_read_promote_and_restore_through_cli(self):
        first = self.build()
        s1 = first["snapshot"]
        self.assertRegex(s1, r"^[0-9a-f]{64}$")
        self.assertFalse((self.store / "current.json").exists())
        self.assertEqual(self.cli("status", "--store", self.store)["status"], "inactive")

        # Fresh build at a different location, not reuse of an existing directory.
        other_source = self.work / "independent-source"
        shutil.copytree(EXAMPLES / "s1", other_source)
        repeat = self.build(source=other_source, store=self.work / "independent-store")
        self.assertEqual(repeat["snapshot"], s1)

        self.activate(s1)
        canonical = self.source_pattern()
        text = canonical.decode("utf-8")
        complete = self.call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1)
        self.assertEqual(complete["status"], "ok")
        self.assertEqual(complete["data"]["text"].encode("utf-8"), canonical)
        self.assertEqual(complete["data"]["content_sha256"], hashlib.sha256(canonical).hexdigest())
        self.assertTrue(complete["data"]["complete"])

        split = text.index("🚀") + 1
        start = self.call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1, limit=split)
        end = self.call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1, offset=split)
        self.assertFalse(start["data"]["complete"])
        self.assertEqual(start["data"]["next_offset"], split)
        self.assertEqual(start["data"]["text"], text[:split])
        self.assertEqual((start["data"]["text"] + end["data"]["text"]).encode("utf-8"), canonical)
        self.assertEqual(end["data"]["total_characters"], len(text))

        found = self.call("search", query="queue", expected_snapshot=s1, limit=1)
        self.assertEqual(found["status"], "ok")
        self.assertEqual(len(found["data"]["results"]), 1)
        cursor = found["data"]["next_cursor"]
        self.assertIsInstance(cursor, str)
        empty = self.call("search", query="unfindablezqxv", expected_snapshot=s1)
        self.assertEqual(empty["data"]["results"], [])

        before_build = self.current_bytes()
        s2 = self.build("s2")["snapshot"]
        self.assertNotEqual(s1, s2)
        self.assertEqual(before_build, self.current_bytes())
        self.activate(s2, s1)
        stale_read = self.call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1, offset=split)
        self.assertEqual(stale_read["error"]["code"], "snapshot_mismatch")
        stale_cursor = self.call("search", query="queue", cursor=cursor)
        self.assertEqual(stale_cursor["error"]["code"], "snapshot_mismatch")
        current = self.call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s2)
        self.assertEqual(current["data"]["text"].encode("utf-8"), self.source_pattern("s2"))
        self.assertNotEqual(current["data"]["text"], text)

        restored = self.activate(s1, s2, rollback=True)
        self.assertEqual(restored["state"]["snapshot"], s1)
        self.assertEqual(restored["state"]["operation"], "rollback")
        restored_read = self.call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1)
        self.assertEqual(restored_read["data"]["text"].encode("utf-8"), canonical)

    def test_failed_build_and_stale_promotion_preserve_active_pointer(self):
        s1 = self.build()["snapshot"]
        self.activate(s1)
        s2 = self.build("s2")["snapshot"]
        self.activate(s2, s1)
        before = self.current_bytes()

        invalid = self.work / "invalid-source"
        shutil.copytree(EXAMPLES / "s1", invalid)
        selection = json.loads((invalid / "selection.json").read_text())
        selection["units"][0]["path"] = "../outside.md"
        (invalid / "selection.json").write_text(json.dumps(selection))
        failure = self.build(source=invalid, succeeds=False)
        self.assertEqual(failure["status"], "error")
        self.assertEqual(before, self.current_bytes())

        stale = self.activate(s1, s1, succeeds=False)
        self.assertEqual(stale["error"]["code"], "snapshot_mismatch")
        self.assertEqual(before, self.current_bytes())
        self.assertNotIn(str(self.work), json.dumps(failure))

    def test_corrupt_candidate_and_corrupt_rollback_are_rejected(self):
        s1 = self.build()["snapshot"]
        self.activate(s1)
        s2 = self.build("s2")["snapshot"]
        s2_index = self.store / "snapshots" / s2 / "index.sqlite"
        index_bytes = s2_index.read_bytes()
        s2_index.write_bytes(b"not an SQLite index")
        before = self.current_bytes()
        failure = self.activate(s2, s1, succeeds=False)
        self.assertEqual(failure["error"]["code"], "unavailable")
        self.assertEqual(before, self.current_bytes())

        s2_index.write_bytes(index_bytes)
        self.activate(s2, s1)
        before = self.current_bytes()
        (self.store / "snapshots" / s1 / "index.sqlite").write_bytes(b"damaged old index")
        failure = self.activate(s1, s2, rollback=True, succeeds=False)
        self.assertEqual(failure["error"]["code"], "unavailable")
        self.assertEqual(before, self.current_bytes())

    def test_missing_search_index_is_not_an_empty_result(self):
        snapshot = self.build()["snapshot"]
        self.activate(snapshot)
        before = self.current_bytes()
        index = self.store / "snapshots" / snapshot / "index.sqlite"
        index.unlink()
        response = self.call("search", query="queue", expected_snapshot=snapshot)
        self.assertEqual(response["error"]["code"], "unavailable")
        read = self.call("read_pattern", pattern_id="FIX.P01", expected_snapshot=snapshot)
        self.assertEqual(read["data"]["text"].encode("utf-8"), self.source_pattern())
        self.assertFalse(index.exists(), "A read-only call must not create an empty database")
        self.assertEqual(before, self.current_bytes())

    def test_read_boundaries_and_invalid_json(self):
        snapshot = self.build()["snapshot"]
        self.activate(snapshot)
        length = len(self.source_pattern().decode("utf-8"))
        end = self.call("read_pattern", pattern_id="FIX.P01", expected_snapshot=snapshot, offset=length)
        self.assertEqual(end["data"]["text"], "")
        self.assertTrue(end["data"]["complete"])
        self.assertIsNone(end["data"]["next_offset"])
        beyond = self.call("read_pattern", pattern_id="FIX.P01", expected_snapshot=snapshot, offset=length + 1)
        self.assertEqual(beyond["error"]["code"], "invalid_argument")
        malformed = self.cli("call", "--store", self.store, raw="{", succeeds=False)
        self.assertEqual(malformed["error"]["code"], "invalid_argument")


if __name__ == "__main__":
    unittest.main()
