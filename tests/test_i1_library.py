"""Runtime tests of a built corpus, distinct from authored response fixtures."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from aom.build import build
from aom.common import AOMError
from aom.library import Library
from aom.store import activate


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("contract_checker_for_runtime_tests", ROOT / "scripts/check_engineering_contracts.py")
SCHEMA_CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCHEMA_CHECK)
SCHEMA = json.loads((ROOT / "schemas/application-contract.schema.json").read_text())


class LibraryRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = Path(self.temp.name) / "store"
        self.manifest = build(ROOT / "examples/i1/s1", ROOT / "examples/i1/s1/selection.json", self.store)
        self.snapshot = self.manifest["snapshot"]
        activate(self.store, self.snapshot, None)
        self.library = Library(self.store)
        self.pattern = next(u for u in self.manifest["units"] if u["kind"] == "pattern")
        self.pattern_text = (self.store / "snapshots" / self.snapshot / self.pattern["content_path"]).read_bytes().decode("utf-8")

    def call(self, tool, **args):
        response = self.library.call({"tool": tool, "arguments": args})
        self.assertEqual([], SCHEMA_CHECK.validate(response, SCHEMA["$defs"]["response"], SCHEMA), response)
        return response

    def read(self, **extra):
        return self.call("read_pattern", pattern_id=self.pattern["id"], expected_snapshot=self.snapshot, **extra)

    def assert_error(self, response, code):
        self.assertEqual("error", response["status"], response)
        self.assertEqual(code, response["error"]["code"], response)
        self.assertNotIn(str(self.store), json.dumps(response))

    def test_all_seven_operations_produce_schema_shaped_responses(self):
        self.assertEqual("ok", self.call("get_corpus_status")["status"])
        self.assertNotIn("validation", self.call("get_corpus_status")["data"])
        self.assertEqual("ok", self.call("list_publications")["status"])
        self.assertEqual("ok", self.call("get_table_of_contents", publication=self.pattern["publication"], expected_snapshot=self.snapshot)["status"])
        self.assertEqual("ok", self.call("search", query="queue")["status"])
        self.assertEqual("ok", self.read()["status"])
        self.assertEqual("ok", self.call("read_section", publication=self.pattern["publication"], section=self.pattern["id"], expected_snapshot=self.snapshot)["status"])
        self.assertEqual("ok", self.call("backlinks", id=self.pattern["id"], expected_snapshot=self.snapshot)["status"])

    def test_full_read_preserves_canonical_bytes_and_hash(self):
        data = self.read()["data"]
        self.assertEqual(self.pattern_text.encode("utf-8"), data["text"].encode("utf-8"))
        self.assertEqual(self.pattern["text_sha256"], data["content_sha256"])
        self.assertTrue(data["complete"])
        self.assertIsNone(data["next_offset"])

    def test_partial_reads_split_after_astral_character_and_reassemble(self):
        self.assertIn("🚀", self.pattern_text)
        split = self.pattern_text.index("🚀") + 1
        first = self.read(limit=split)["data"]
        last = self.read(offset=first["next_offset"])["data"]
        self.assertEqual(split, first["next_offset"])
        self.assertEqual(self.pattern_text[:split], first["text"])
        self.assertEqual(self.pattern_text.encode("utf-8"), (first["text"] + last["text"]).encode("utf-8"))
        self.assertFalse(first["complete"])
        self.assertTrue(last["complete"])
        self.assertEqual(first["content_sha256"], last["content_sha256"])

    def test_read_end_boundary_and_beyond(self):
        end = self.read(offset=len(self.pattern_text))["data"]
        self.assertEqual("", end["text"])
        self.assertTrue(end["complete"])
        self.assert_error(self.read(offset=len(self.pattern_text) + 1), "invalid_argument")

    def test_invalid_arguments_and_unknown_identifiers_are_distinct(self):
        for args in ({"limit": True}, {"offset": -1}, {"limit": 0}, {"limit": 1_000_001}):
            with self.subTest(args=args):
                self.assert_error(self.read(**args), "invalid_argument")
        for bad in ("../private", "FIX.P01\n", "/secret"):
            self.assert_error(self.call("read_pattern", pattern_id=bad, expected_snapshot=self.snapshot), "invalid_argument")
        self.assert_error(self.call("read_pattern", pattern_id="FIX.HIDDEN", expected_snapshot=self.snapshot), "not_found")
        self.assert_error(self.call("read_pattern", pattern_id=self.pattern["id"]), "invalid_argument")
        self.assert_error(self.call("read_pattern", pattern_id=self.pattern["id"], expected_snapshot="old"), "snapshot_mismatch")
        self.assert_error(self.call("search", query="\ud800"), "invalid_argument")

    def test_malformed_and_unknown_tool_have_safe_outer_failure(self):
        for request in (None, {}, {"tool": []}, {"tool": "write_file", "arguments": {}}):
            with self.subTest(request=request), self.assertRaises(AOMError) as raised:
                self.library.call(request)
            self.assertEqual("invalid_argument", raised.exception.code)
        self.assert_error(self.library.call({"tool": "search", "arguments": [], "extra": True}), "invalid_argument")

    def test_every_kind_reads_and_search_filter_is_effective(self):
        for unit in self.manifest["units"]:
            with self.subTest(kind=unit["kind"]):
                response = self.call("read_section", publication=unit["publication"], section=unit["id"], expected_snapshot=self.snapshot)
                self.assertEqual(unit["kind"], response["data"]["kind"])
                search = self.call("search", query=unit["id"], kind=unit["kind"])
                self.assertEqual([unit["id"]], [row["id"] for row in search["data"]["results"]])
        model = next(u for u in self.manifest["units"] if u["kind"] == "model")
        error = self.call("read_pattern", pattern_id=model["id"], expected_snapshot=self.snapshot,
                          detail_level="compact", limit=5, offset=2)
        self.assert_error(error, "invalid_argument")
        self.assertIn("model", error["error"]["message"])
        self.assertEqual("model", error["error"]["details"]["actual_kind"])
        self.assertEqual(error["error"]["next_request"], error["error"]["recovery"])
        recovery = error["error"]["recovery"]
        self.assertEqual(recovery, {"tool": "read_section", "arguments": {
            "publication": model["publication"], "section": model["id"], "expected_snapshot": self.snapshot,
            "detail_level": "compact", "limit": 5, "offset": 2}})
        self.assertEqual(self.call(recovery["tool"], **recovery["arguments"])["data"]["id"], model["id"])

    def test_real_fts_search_is_not_the_synthetic_contract_oracle(self):
        result = self.call("search", query="queue")
        self.assertGreaterEqual(len(result["data"]["results"]), 2)
        self.assertEqual([], self.call("search", query="unmatchablezzzzword")["data"]["results"])
        # The OR token is treated as text, not an FTS Boolean operator.
        self.assertEqual([], self.call("search", query="queue OR unmatchablezzzzword")["data"]["results"])
        self.assertEqual("ok", self.call("search", query='"; DROP TABLE units; --')["status"])
        self.assertEqual("ok", self.read()["status"])

    def test_search_pagination_is_stable_and_can_change_page_size(self):
        all_ids = [r["id"] for r in self.call("search", query="queue")["data"]["results"]]
        first = self.call("search", query="queue", limit=1)["data"]
        ids = [r["id"] for r in first["results"]]
        cursor = first["next_cursor"]
        self.assertIsNotNone(cursor)
        while cursor:
            data = Library(self.store).call({"tool": "search", "arguments": {"query": "queue", "limit": 2, "cursor": cursor}})["data"]
            ids.extend(r["id"] for r in data["results"])
            cursor = data["next_cursor"]
        self.assertEqual(all_ids, ids)
        self.assertEqual(len(ids), len(set(ids)))

    def test_signed_cursor_cannot_change_query_filters_or_payload(self):
        cursor = self.call("search", query="queue", limit=1)["data"]["next_cursor"]
        self.assertIsNotNone(cursor)
        for args in ({"query": "different"}, {"query": "queue", "kind": "pattern"}, {"query": "queue", "topic": "different"}):
            self.assert_error(self.call("search", cursor=cursor, **args), "invalid_argument")
        damaged = cursor[:-1] + ("0" if cursor[-1] != "0" else "1")
        self.assert_error(self.call("search", query="queue", cursor=damaged), "invalid_argument")
        self.assert_error(self.call("search", query="queue", cursor="not-a-cursor"), "invalid_argument")

    def test_snapshot_switch_rejects_old_read_and_cursor(self):
        cursor = self.call("search", query="queue", limit=1)["data"]["next_cursor"]
        second = build(ROOT / "examples/i1/s2", ROOT / "examples/i1/s2/selection.json", self.store)
        activate(self.store, second["snapshot"], self.snapshot)
        self.assert_error(self.read(), "snapshot_mismatch")
        self.assert_error(self.call("search", query="queue", cursor=cursor), "snapshot_mismatch")
        self.assertEqual(second["snapshot"], self.call("get_corpus_status")["snapshot"])

    def test_a_call_keeps_one_snapshot_if_activation_occurs_mid_call(self):
        second = build(ROOT / "examples/i1/s2", ROOT / "examples/i1/s2/selection.json", self.store)
        original = self.library._dispatch
        def switch_then_dispatch(*args):
            activate(self.store, second["snapshot"], self.snapshot)
            return original(*args)
        with patch.object(self.library, "_dispatch", side_effect=switch_then_dispatch):
            response = self.read()
        self.assertEqual(self.snapshot, response["snapshot"])
        self.assertEqual(self.pattern_text, response["data"]["text"])
        self.assertEqual(second["snapshot"], self.call("get_corpus_status")["snapshot"])

    def test_index_outage_does_not_look_like_empty_search_or_prevent_read(self):
        index = self.store / "snapshots" / self.snapshot / "index.sqlite"
        original = index.read_bytes()
        for damage in (None, b"not a sqlite database"):
            if damage is None:
                index.unlink()
            else:
                index.write_bytes(damage)
            self.assert_error(self.call("search", query="unmatchablezzzzword"), "unavailable")
            self.assertEqual(self.pattern_text, self.read()["data"]["text"])
            index.write_bytes(original)

    def test_changed_canonical_text_is_unavailable_without_path_disclosure(self):
        path = self.store / "snapshots" / self.snapshot / self.pattern["content_path"]
        path.write_bytes(path.read_bytes() + b"unexpected change")
        self.assert_error(self.read(), "unavailable")

    def test_unknown_publication_and_wrong_publication_do_not_return_a_unit(self):
        self.assert_error(self.call("get_table_of_contents", publication="FIX.UNKNOWN", expected_snapshot=self.snapshot), "not_found")
        self.assert_error(self.call("read_section", publication="FIX.UNKNOWN", section=self.pattern["id"], expected_snapshot=self.snapshot), "not_found")

    def test_backlinks_preserve_authored_and_literal_relations(self):
        authored = [(unit, link) for unit in self.manifest["units"] for link in unit["relations"]]
        self.assertTrue(authored, "The fixture must exercise authored relationships.")
        source, expected = authored[0]
        result = self.call("backlinks", id=expected["target"], expected_snapshot=self.snapshot)["data"]
        actual = next(link for link in result["links"] if link["kind"] == "authored"
                      and link["source"] == expected["source"]
                      and link["relation_type"] == expected["relation_type"])
        self.assertEqual({k: v for k, v in expected.items() if k != "citation"},
                         {k: v for k, v in actual.items() if k != "citation"})
        for field, value in expected["citation"].items():
            self.assertEqual(value, actual["citation"][field])
        self.assertEqual(self.snapshot, actual["citation"]["snapshot"])
        self.assertEqual("corpus/en/" + source["id"] + ".md", actual["citation"]["source_path"])
        for link in result["links"]:
            self.assertEqual(expected["target"], link["target"])
            if link["kind"] == "literal_mention":
                unit = next(u for u in self.manifest["units"] if u["id"] == link["source"])
                text = (self.store / "snapshots" / self.snapshot / unit["content_path"]).read_bytes().decode("utf-8")
                self.assertIn(link["excerpt"], text)

    def test_calls_do_not_mutate_the_store(self):
        def contents():
            return {str(p.relative_to(self.store)): p.read_bytes() for p in self.store.rglob("*") if p.is_file()}
        before = contents()
        self.call("get_corpus_status")
        self.read()
        self.call("search", query="queue", limit=1)
        self.assertEqual(before, contents())

    def test_missing_store_is_unavailable_and_not_created(self):
        missing = Path(self.temp.name) / "missing"
        response = Library(missing).call({"tool": "get_corpus_status", "arguments": {}})
        self.assert_error(response, "unavailable")
        self.assertEqual("unavailable", response["snapshot"])
        self.assertFalse(missing.exists())

    def test_make_snippet_preserves_ascii_and_unicode_folding(self):
        from aom.search import make_snippet
        ascii_punct = "First — with ’smart’ quotes.\n\nTarget throughput limit here."
        self.assertEqual("Target throughput limit here.", make_snippet(ascii_punct, ["throughput"]))
        unicode_text = "Intro paragraph.\n\nCombining cafe\u0301 and Stra\u00dfe match."
        self.assertEqual("Combining cafe\u0301 and Stra\u00dfe match.", make_snippet(unicode_text, ["cafe", "strasse"]))
        preferred = "First prose.\n\n## Use This When\n\nPreferred applicability paragraph."
        self.assertEqual("Preferred applicability paragraph.", make_snippet(preferred, []))

    def test_catalogue_is_lazy_for_compact_search_and_backlinks(self):
        from unittest.mock import patch
        with patch.object(self.library, "_catalogue", wraps=self.library._catalogue) as spy:
            self.assertEqual("ok", self.call("search", query="queue", detail_level="compact")["status"])
            self.assertEqual("ok", self.call("backlinks", id=self.pattern["id"], expected_snapshot=self.snapshot)["status"])
            self.assertEqual(0, spy.call_count)
            self.assertEqual("ok", self.call("search", query="queue", detail_level="full")["status"])
            self.assertEqual(1, spy.call_count)

    def test_backlinks_uses_index_and_falls_back_when_index_missing(self):
        from unittest.mock import patch
        expected = self.call("backlinks", id=self.pattern["id"], expected_snapshot=self.snapshot)
        self.assertEqual("ok", expected["status"])
        with patch.object(self.library, "_text", wraps=self.library._text) as spy:
            indexed = self.call("backlinks", id=self.pattern["id"], expected_snapshot=self.snapshot)
            self.assertEqual(expected, indexed)
            self.assertEqual(0, spy.call_count)
        index = self.store / "snapshots" / self.snapshot / "index.sqlite"
        original = index.read_bytes()
        try:
            index.unlink()
            fallback = self.call("backlinks", id=self.pattern["id"], expected_snapshot=self.snapshot)
            self.assertEqual(expected, fallback)
        finally:
            index.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
