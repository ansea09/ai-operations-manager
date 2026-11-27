#!/usr/bin/env python3
"""Exercise the actual local CLI and emit bounded I1 acceptance evidence."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import shutil
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run_demo():
    observations = []
    with tempfile.TemporaryDirectory(prefix="aom-i1-demo-") as name:
        store = Path(name) / "store"

        def command(*args, request=None, failure=False):
            result = subprocess.run([sys.executable, "-B", "-m", "aom", *map(str, args)],
                cwd=ROOT, input=None if request is None else json.dumps(request),
                capture_output=True, text=True, timeout=30)
            if (result.returncode != 0) != failure:
                raise RuntimeError("Unexpected CLI exit during I1 demonstration: " + result.stdout)
            return json.loads(result.stdout)

        def build(edition):
            return command("build", "--source-root", ROOT / f"examples/i1/{edition}",
                           "--selection", "selection.json", "--store", store)

        def call(tool, **arguments):
            return command("call", "--store", store, request={"tool": tool, "arguments": arguments})

        first = build("s1"); s1 = first["snapshot"]
        assert build("s1")["snapshot"] == s1
        assert command("status", "--store", store)["status"] == "inactive"
        command("activate", "--store", store, "--snapshot", s1, "--expected-current", "none")
        found = call("search", query="queue", limit=1)
        assert found["status"] == "ok" and found["data"]["results"]
        text = call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1)["data"]
        canonical = (ROOT / "examples/i1/s1/corpus/en/FIX.P01.md").read_bytes()
        assert text["text"].encode("utf-8") == canonical
        cut = text["text"].index("🚀") + 1
        part1 = call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1, limit=cut)["data"]
        part2 = call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1, offset=part1["next_offset"])["data"]
        assert (part1["text"] + part2["text"]).encode("utf-8") == canonical
        observations.append({"check": "build_search_exact_read", "result": "satisfied",
            "snapshot": s1, "units": len(first["units"]), "full_text_sha256": hashlib.sha256(canonical).hexdigest(),
            "partial_read_split_codepoints": cut, "same_input_rebuild": "same_snapshot"})

        second = build("s2"); s2 = second["snapshot"]
        assert s1 != s2
        assert command("status", "--store", store)["state"]["snapshot"] == s1
        command("activate", "--store", store, "--snapshot", s2, "--expected-current", s1)
        stale = call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1, offset=cut)
        assert stale["error"]["code"] == "snapshot_mismatch"
        changed = call("search", query="revised-next-step")
        assert any(x["id"] == "FIX.P01" for x in changed["data"]["results"])

        # Failed build and rejected stale promotion preserve the exact pointer.
        before = (store / "current.json").read_bytes()
        command("build", "--source-root", ROOT / "examples/i1/s1", "--selection", "missing.json",
                "--store", store, failure=True)
        command("activate", "--store", store, "--snapshot", s1, "--expected-current", s1, failure=True)
        assert before == (store / "current.json").read_bytes()
        observations.append({"check": "promote_and_reject_stale_or_failed_candidate", "result": "satisfied",
                             "snapshot": s2, "old_continuation": stale["error"]["code"],
                             "failed_changes_preserve_pointer_bytes": True})

        empty = call("search", query="zzzzmissingfixturetoken")
        assert empty["status"] == "ok" and empty["data"]["results"] == []
        index = store / "snapshots" / s2 / "index.sqlite"
        backup = Path(name) / "index-backup.sqlite"
        shutil.copyfile(index, backup); index.unlink()
        outage = call("search", query="queue")
        assert outage["error"]["code"] == "unavailable"
        assert call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s2)["status"] == "ok"
        shutil.copyfile(backup, index)
        observations.append({"check": "search_outage_and_canonical_read", "result": "satisfied",
                             "healthy_no_match": "empty_results", "missing_index": "unavailable",
                             "canonical_read_with_missing_index": "ok"})

        command("rollback", "--store", store, "--snapshot", s1, "--expected-current", s2)
        restored = call("read_pattern", pattern_id="FIX.P01", expected_snapshot=s1)["data"]
        assert restored["text"].encode("utf-8") == canonical
        assert call("search", query="revised-next-step")["data"]["results"] == []
        observations.append({"check": "rollback", "result": "satisfied", "restored_snapshot": s1,
                             "original_bytes_restored": True, "new_marker_absent": True})

    return {"record_kind": "i1_local_cli_demonstration", "performed_at": datetime.now(timezone.utc).isoformat(),
            "environment": {"python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
                            "system": platform.system(), "machine": platform.machine()},
            "scope": "Actual local CLI over original synthetic fixtures; temporary stores removed after inspection.",
            "observations": observations,
            "not_assessed": ["public content admission", "MCP transport", "website", "remote clients",
                             "full A/B/C", "enterprise effect", "hostile filesystem writer", "power-loss recovery"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Save the completed result as JSON")
    args = parser.parse_args()
    result = run_demo()
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
