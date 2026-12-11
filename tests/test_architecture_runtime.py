"""Runtime work bounds and immutable-handle regressions, using actual snapshots."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unicodedata
import unittest
from unittest.mock import patch

from aom.build import build
from aom.library import Library
from aom.snapshot import AUTHORED_SELECTION_VERSION, verify_index, verify_snapshot
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]


class ArchitectureRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source"
        shutil.copytree(ROOT / "examples/i1/s1", self.source)
        selection = json.loads((self.source / "selection.json").read_text())
        prototype = deepcopy(next(u for u in selection["units"] if u["metadata"]["kind"] == "pattern"))
        self.paged = []
        for number in range(24):
            unit = deepcopy(prototype)
            uid = f"FIX.PAGE{number:03}"
            unit["path"] = f"corpus/en/{uid}.md"
            unit["metadata"].update(id=uid, title="Paging example", relations=[],
                                    kind="pattern" if number % 2 == 0 else "guide",
                                    topics=["selected" if number % 3 == 0 else "other"])
            (self.source / unit["path"]).write_text("A sharedword example with identical search ranking.\n")
            selection["units"].append(unit)
            self.paged.append(unit["metadata"])
        (self.source / "selection.json").write_text(json.dumps(selection))
        self.store = self.root / "store"
        self.manifest = build(self.source, Path("selection.json"), self.store)
        self.snapshot = self.manifest["snapshot"]
        self.directory = self.store / "snapshots" / self.snapshot
        activate(self.store, self.snapshot, None)
        self.library = Library(self.store)
        self.pattern = next(u for u in self.manifest["units"] if u["id"] == "FIX.P01")

    def call(self, tool, library=None, **args):
        return (library or self.library).call({"tool": tool, "arguments": args})

    def read(self, **args):
        return self.call("read_pattern", pattern_id=self.pattern["id"], expected_snapshot=self.snapshot, **args)

    def ok(self, response):
        self.assertEqual("ok", response["status"], response)
        return response["data"]

    def error(self, response, code):
        self.assertEqual("error", response["status"], response)
        self.assertEqual(code, response["error"]["code"])
        self.assertNotIn(str(self.store), json.dumps(response))

    def test_warm_requests_do_not_reread_other_bodies_or_entire_index(self):
        with patch("aom.library.verify_snapshot", wraps=verify_snapshot) as verification:
            self.ok(self.call("get_corpus_status"))
            self.assertEqual(1, verification.call_count)
            reads = []
            original = Path.read_bytes
            def observe(path):
                reads.append(path)
                return original(path)
            with patch.object(Path, "read_bytes", observe):
                self.ok(self.call("get_corpus_status"))
                self.ok(self.read())
                self.ok(self.read(limit=7))
                page = self.ok(self.call("search", query="sharedword", limit=2))
            body_reads = [p for p in reads if p.parent.name == "content"]
            self.assertEqual(4, len(body_reads))
            self.assertEqual([self.pattern["id"] + ".md"] * 2, [p.name for p in body_reads[:2]])
            self.assertEqual(2, len(page["results"]))
            self.assertFalse(any(p.name == "index.sqlite" for p in reads))
            self.assertEqual(1, verification.call_count)

    def test_filters_are_applied_before_pagination_without_skipping_matches(self):
        expected = [u["id"] for u in self.paged if u["kind"] == "pattern" and "selected" in u["topics"]]
        actual, cursor = [], None
        while True:
            args = dict(query="sharedword", kind="pattern", topic="selected", limit=1 if not actual else 2)
            if cursor:
                args["cursor"] = cursor
            page = self.ok(self.call("search", **args))
            actual.extend(u["id"] for u in page["results"])
            cursor = page["next_cursor"]
            if cursor is None:
                break
        self.assertEqual(expected, actual)
        self.assertEqual(len(actual), len(set(actual)))
        self.assertEqual([], self.ok(self.call("search", query=expected[0], kind="guide"))["results"])
        self.assertEqual([], self.ok(self.call("search", query="sharedword", topic="not a topic"))["results"])

    def test_search_consumes_only_page_and_lookahead_ids_from_sql(self):
        self.ok(self.call("get_corpus_status"))
        original = sqlite3.connect
        observed = []
        class Rows:
            def __init__(self, cursor):
                self.cursor = cursor
            def __iter__(self):
                for row in self.cursor:
                    observed.append(row)
                    yield row
        class Connection:
            def __init__(self, *args, **kwargs):
                self.connection = original(*args, **kwargs)
            def execute(self, sql, parameters=()):
                cursor = self.connection.execute(sql, parameters)
                return Rows(cursor) if sql.startswith("SELECT u.id") else cursor
            def close(self):
                self.connection.close()
        with patch("aom.library.sqlite3.connect", Connection):
            page = self.ok(self.call("search", query="sharedword", limit=2))
        self.assertEqual(3, len(observed))
        self.assertEqual(2, len(page["results"]))
        self.assertIsNotNone(page["next_cursor"])

    def test_cursor_rejects_changed_serving_rules_with_unchanged_snapshot(self):
        cursor = self.ok(self.call("search", query="sharedword", limit=1))["next_cursor"]
        with patch("aom.library.CURSOR_RULES_VERSION", "changed-ranking-rules"):
            self.error(self.call("search", query="sharedword", cursor=cursor), "invalid_argument")
        self.ok(self.call("search", query="sharedword", cursor=cursor))

    def test_warm_selected_text_is_hashed_even_if_size_and_mtime_are_preserved(self):
        self.ok(self.read())
        path = self.directory / self.pattern["content_path"]
        before = path.stat()
        raw = path.read_bytes()
        path.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
        os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
        self.error(self.read(), "unavailable")

    def test_changed_manifest_is_revalidated_instead_of_reusing_cached_views(self):
        self.ok(self.call("get_corpus_status"))
        bad = deepcopy(self.manifest)
        bad["units"][0]["title"] = "Unhashed changed title"
        (self.directory / "manifest.json").write_text(json.dumps(bad))
        self.error(self.call("get_corpus_status"), "unavailable")

    def test_warm_index_outage_and_restoration_do_not_break_exact_read(self):
        self.ok(self.call("search", query="sharedword", limit=1))
        index = self.directory / "index.sqlite"
        original = index.read_bytes()
        index.unlink()
        self.error(self.call("search", query="nohits"), "unavailable")
        self.ok(self.read())
        index.write_bytes(b"corrupt")
        with patch("aom.library.verify_index", wraps=verify_index) as verification:
            self.error(self.call("search", query="nohits"), "unavailable")
            self.error(self.call("search", query="nohits"), "unavailable")
        self.assertEqual(1, verification.call_count)
        self.ok(self.read())
        index.write_bytes(original)
        self.ok(self.call("search", query="sharedword", limit=1))

    def test_selected_symlink_is_rejected_even_after_handle_warmup(self):
        self.ok(self.read())
        path = self.directory / self.pattern["content_path"]
        external = self.root / "same-content.md"
        external.write_bytes(path.read_bytes())
        path.unlink()
        path.symlink_to(external)
        self.error(self.read(), "unavailable")

    def test_returned_metadata_cannot_mutate_cached_manifest(self):
        first = self.ok(self.read())
        first["citation"]["source_refs"].append("caller mutation")
        second = self.ok(self.read())
        self.assertNotIn("caller mutation", second["citation"]["source_refs"])
        toc = self.ok(self.call("get_table_of_contents", publication=self.pattern["publication"], expected_snapshot=self.snapshot))
        toc["sections"].clear()
        repeat = self.ok(self.call("get_table_of_contents", publication=self.pattern["publication"], expected_snapshot=self.snapshot))
        self.assertEqual(len(self.manifest["units"]), len(repeat["sections"]))

    def test_inflight_reader_keeps_its_handle_during_concurrent_promotion(self):
        second = build(ROOT / "examples/i1/s2", ROOT / "examples/i1/s2/selection.json", self.store)
        entered, proceed = threading.Event(), threading.Event()
        original = self.library._dispatch
        def block_first(*args):
            if threading.current_thread().name.startswith("old-reader"):
                entered.set()
                if not proceed.wait(5):
                    raise AssertionError("Promotion did not release the in-flight reader")
            return original(*args)
        with patch.object(self.library, "_dispatch", side_effect=block_first):
            with ThreadPoolExecutor(max_workers=1, thread_name_prefix="old-reader") as executor:
                future = executor.submit(self.read)
                try:
                    self.assertTrue(entered.wait(5))
                    activate(self.store, second["snapshot"], self.snapshot)
                    current = self.call("get_corpus_status")
                    self.ok(current)
                    self.assertEqual(second["snapshot"], current["snapshot"])
                finally:
                    proceed.set()
                previous = future.result(timeout=5)
        self.ok(previous)
        self.assertEqual(self.snapshot, previous["snapshot"])
        self.assertEqual(self.pattern["text_sha256"], previous["data"]["content_sha256"])
        self.error(self.read(), "snapshot_mismatch")

    def test_known_planned_unit_is_distinct_from_unknown_and_readable_material(self):
        selected = json.loads((self.source / "selection.json").read_text())
        selected.update(scope="authored_internal_v1", format_version=AUTHORED_SELECTION_VERSION,
                        unavailable_entries=[{"id": "OM.P97", "kind": "pattern", "status": "planned", "reason": "No body yet."}])
        meta = next(u["metadata"] for u in selected["units"] if u["metadata"]["id"] == self.pattern["id"])
        meta["relations"].append({"relation_type": "explains", "target": "OM.P97", "note": "Declared next material."})
        (self.source / "selection.json").write_text(json.dumps(selected))
        authored = build(self.source, Path("selection.json"), self.store)
        snapshot = authored["snapshot"]
        activate(self.store, snapshot, self.snapshot)
        self.error(self.call("read_pattern", pattern_id="OM.P97", expected_snapshot=snapshot), "unavailable")
        self.error(self.call("read_section", publication=self.pattern["publication"], section="OM.P97", expected_snapshot=snapshot), "unavailable")
        self.error(self.call("read_pattern", pattern_id="OM.UNKNOWN", expected_snapshot=snapshot), "not_found")
        links = self.ok(self.call("backlinks", id="OM.P97", expected_snapshot=snapshot))["links"]
        self.assertTrue(any(link["source"] == self.pattern["id"] and link["target"] == "OM.P97" for link in links))
        toc = self.ok(self.call("get_table_of_contents", publication=self.pattern["publication"], expected_snapshot=snapshot))
        self.assertNotIn("OM.P97", {u["id"] for u in toc["sections"]})
        completeness = self.ok(self.call("get_corpus_status"))["completeness"]
        self.assertEqual(len(authored["units"]), completeness["available_units"])
        self.assertEqual(len(authored["units"]) + 1, completeness["required_units"])

    def test_handle_cache_is_bounded_and_evicted_snapshot_is_verified_again(self):
        self.ok(self.call("get_corpus_status"))
        body = self.source / "corpus/en/FIX.P01.md"
        current = self.snapshot
        for n in range(2):
            body.write_bytes(body.read_bytes() + f"New version {n}.\n".encode())
            candidate = build(self.source, Path("selection.json"), self.store)
            activate(self.store, candidate["snapshot"], current)
            current = candidate["snapshot"]
            self.ok(self.call("get_corpus_status"))
        self.assertEqual(2, len(self.library._handles))
        self.assertNotIn(self.snapshot, self.library._handles)
        activate(self.store, self.snapshot, current, rollback=True)
        with patch("aom.library.verify_snapshot", wraps=verify_snapshot) as verification:
            self.ok(self.read())
        self.assertEqual(1, verification.call_count)
        self.assertEqual(2, len(self.library._handles))


class PublicRuntimeBudgetTests(unittest.TestCase):
    """Hot-path read budgets and literal_mentions parity on the public corpus."""

    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temporary.name)
        cls.store = cls.root / "public-store"
        cls.manifest = build(ROOT, ROOT / "selections/public.json", cls.store)
        cls.snapshot = cls.manifest["snapshot"]
        cls.directory = cls.store / "snapshots" / cls.snapshot
        activate(cls.store, cls.snapshot, None)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def _call(self, library, tool, **args):
        response = library.call({"tool": tool, "arguments": args})
        self.assertEqual("ok", response["status"], response)
        return response

    def test_public_compact_search_skips_catalogue_and_reads_only_returned_units(self):
        library = Library(self.store)
        self._call(library, "get_corpus_status")
        original = Path.read_bytes

        def observe_reads(fn):
            reads = []
            def tracked(path):
                reads.append(path)
                return original(path)
            with patch.object(Path, "read_bytes", tracked):
                result = fn()
            content_reads = [p.stem for p in reads if p.parent.name == "content"]
            return result, reads, content_reads

        with patch.object(library, "_catalogue", wraps=library._catalogue) as catalogue_spy:
            page, all_reads, content_reads = observe_reads(
                lambda: self._call(library, "search", query="throughput", limit=2, detail_level="compact")["data"]
            )
        result_ids = [item["id"] for item in page["results"]]
        self.assertEqual(2, len(result_ids))
        self.assertNotIn("OM.G08", result_ids)
        self.assertEqual(0, catalogue_spy.call_count)
        self.assertEqual(result_ids, content_reads)
        self.assertFalse(any(p.name == "index.sqlite" for p in all_reads))

        _, _, default_reads = observe_reads(
            lambda: self._call(library, "read_pattern", pattern_id="OM.P08", expected_snapshot=self.snapshot)
        )
        self.assertEqual(0, default_reads.count("OM.G08"))
        self.assertEqual(["OM.P08"], default_reads)

        def warm_sequence():
            self._call(library, "get_corpus_status")
            self._call(library, "read_pattern", pattern_id="OM.P08", expected_snapshot=self.snapshot, detail_level="full")
            self._call(library, "read_pattern", pattern_id="OM.P08", expected_snapshot=self.snapshot, limit=7, detail_level="full")
            return self._call(library, "search", query="throughput", limit=2, detail_level="compact")["data"]

        _, _, first_reads = observe_reads(warm_sequence)
        self.assertEqual(1, first_reads.count("OM.G08"))
        self.assertEqual(5, len(first_reads))

        repeat_page, _, repeat_reads = observe_reads(warm_sequence)
        repeat_ids = [item["id"] for item in repeat_page["results"]]
        self.assertEqual(0, repeat_reads.count("OM.G08"))
        self.assertEqual(["OM.P08", "OM.P08"] + repeat_ids, repeat_reads)

        with patch("aom.search.unicodedata.normalize", wraps=unicodedata.normalize) as norm_spy:
            broad_page, _, broad_reads = observe_reads(
                lambda: self._call(library, "search", query="throughput", limit=20, detail_level="compact")["data"]
            )
        broad_ids = [item["id"] for item in broad_page["results"]]
        self.assertGreaterEqual(len(broad_ids), 2)
        self.assertEqual(broad_ids, broad_reads)
        self.assertLess(norm_spy.call_count, 500)

    def test_public_backlinks_literal_mentions_zero_markdown_reads_and_exact_parity(self):
        index = self.directory / "index.sqlite"
        with closing(sqlite3.connect(index.as_uri() + "?mode=ro", uri=True)) as connection:
            mention_count = connection.execute("SELECT COUNT(*) FROM literal_mentions").fetchone()[0]
        self.assertGreater(mention_count, 0)

        library = Library(self.store)
        self._call(library, "get_corpus_status")
        unit_ids = sorted(unit["id"] for unit in self.manifest["units"])
        self.assertGreaterEqual(len(unit_ids), 50)

        original = Path.read_bytes
        indexed_responses = {}
        reads = []

        def tracked(path):
            reads.append(path)
            return original(path)

        with patch.object(Path, "read_bytes", tracked):
            for uid in unit_ids:
                indexed_responses[uid] = self._call(library, "backlinks", id=uid, expected_snapshot=self.snapshot)

        content_reads = [p.stem for p in reads if p.parent.name == "content"]
        self.assertEqual([], content_reads)

        held = self.root / "inactive-index.sqlite"
        index.rename(held)
        try:
            for uid in unit_ids:
                fallback = self._call(library, "backlinks", id=uid, expected_snapshot=self.snapshot)
                self.assertEqual(indexed_responses[uid], fallback, f"Mismatch for backlinks({uid})")
        finally:
            held.rename(index)

        restored_reads = []
        def tracked_restored(path):
            restored_reads.append(path)
            return original(path)

        self._call(library, "backlinks", id="OM.P08", expected_snapshot=self.snapshot)
        with patch.object(Path, "read_bytes", tracked_restored):
            restored = self._call(library, "backlinks", id="OM.P08", expected_snapshot=self.snapshot)
        self.assertEqual(indexed_responses["OM.P08"], restored)
        self.assertEqual([], [p.stem for p in restored_reads if p.parent.name == "content"])


class ServerDecompositionTests(unittest.TestCase):
    """Verify MCP adapter isolation from web routes and Markdown rendering (ARR-06)."""

    def _run_python(self, code):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run(
            [sys.executable, "-B", "-c", code],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_mcp_adapter_and_server_import_without_web_or_markdown_dependencies(self):
        adapter_source = (ROOT / "aom/mcp_adapter.py").read_text(encoding="utf-8")
        self.assertNotIn("unit-human-faces.json", adapter_source)
        probe = (
            "import json, sys\n"
            "import aom.mcp_adapter, aom.server\n"
            "from aom.library import TOOLS\n"
            "forbidden = ['markdown_it', 'aom.reading', 'aom.web', 'aom.web_routes', 'starlette', 'uvicorn']\n"
            "loaded = [name for name in forbidden if name in sys.modules]\n"
            "reexports = {\n"
            "    'make_mcp': aom.server.make_mcp is aom.mcp_adapter.make_mcp,\n"
            "    'run_stdio': aom.server.run_stdio is aom.mcp_adapter.run_stdio,\n"
            "    'DESCRIPTIONS': aom.server.DESCRIPTIONS is aom.mcp_adapter.DESCRIPTIONS,\n"
            "}\n"
            "print(json.dumps({'loaded': loaded, 'reexports': reexports, 'tool_count': len(TOOLS)}))\n"
        )
        process = self._run_python(probe)
        self.assertEqual(0, process.returncode, process.stderr)
        payload = json.loads(process.stdout)
        self.assertEqual([], payload["loaded"])
        self.assertEqual({"make_mcp": True, "run_stdio": True, "DESCRIPTIONS": True}, payload["reexports"])
        self.assertEqual(8, payload["tool_count"])

    @unittest.skipUnless(importlib.util.find_spec("mcp") is not None, "MCP SDK not installed in this Python")
    def test_make_mcp_runs_when_markdown_it_and_reading_are_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            manifest = build(ROOT / "examples/i1/s1", ROOT / "examples/i1/s1/selection.json", store)
            activate(store, manifest["snapshot"], None)
            probe = (
                "import sys\n"
                "from pathlib import Path\n"
                "sys.modules['markdown_it'] = None\n"
                "sys.modules['aom.reading'] = None\n"
                "sys.modules['aom.web'] = None\n"
                "sys.modules['aom.web_routes'] = None\n"
                "orig_read_bytes = Path.read_bytes\n"
                "orig_read_text = Path.read_text\n"
                "def guard_bytes(self, *a, **kw):\n"
                "    assert self.name != 'unit-human-faces.json', f'Unexpected read: {self}'\n"
                "    return orig_read_bytes(self, *a, **kw)\n"
                "def guard_text(self, *a, **kw):\n"
                "    assert self.name != 'unit-human-faces.json', f'Unexpected read: {self}'\n"
                "    return orig_read_text(self, *a, **kw)\n"
                "Path.read_bytes = guard_bytes\n"
                "Path.read_text = guard_text\n"
                "from aom.library import Library, TOOLS\n"
                "from aom.mcp_adapter import make_mcp\n"
                f"server = make_mcp(Library(Path({str(store)!r})))\n"
                "assert server.name == 'AOM Handbook'\n"
                "assert server.title == 'AOM Handbook'\n"
                "assert len(TOOLS) == 8\n"
                "assert len(server.instructions.encode('utf-8')) <= 3300\n"
                "assert 'aom.server' not in sys.modules\n"
            )
            process = self._run_python(probe)
            self.assertEqual(0, process.returncode, process.stderr)


if __name__ == "__main__":
    unittest.main()
