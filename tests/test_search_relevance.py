"""Search behavior: public discovery tasks and independent constructed texts."""
from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from aom.build import build
from aom.library import Library
from aom.search import make_snippet
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]


class SearchRelevanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        source = Path(cls.temp.name) / "source"
        shutil.copytree(ROOT / "examples/i1/s1", source)
        selection = json.loads((source / "selection.json").read_text())
        prototype = selection["units"][0]
        examples = {
            "FIX.TITLE": ("Choose an approach", "Use this approach to investigate a rareterm."),
            "FIX.BODY": ("Maintenance notes", "approach rareterm " * 40),
            "FIX.BOTH": ("Repair widget safely", "Repair a widget following the agreed procedure."),
            "FIX.ONE": ("Repair notes", "repair widget " * 40),
            "FIX.ACCENT": ("Café operations", "Inspect the service under the agreed conditions."),
            "FIX.ISTANBUL": ("Istanbul operations", "Inspect the service under the agreed conditions."),
            "FIX.TIEA": ("Identical title", "An identical tieword example."),
            "FIX.TIEB": ("Identical title", "An identical tieword example."),
            "FIX.CONNECTED": ("Inspection manual", "Inspect the harbor amber outcome.\n\n" + "Background context. " * 80),
            "FIX.SCATTERED": ("Operating notes", ("harbor " + "separate " * 8 + "amber " + "separate " * 8 + "outcome. Further discussion. ") * 20),
            "FIX.HARBOR": ("Harbor inspection", "Inspect amber; then review the outcome."),
            "FIX.INCOMPLETE": ("Another manual", "harbor amber"),
            "FIX.LONG": ("Limit fixture", " ".join("token%02d" % n for n in range(32))),
        }
        for uid, (title, body) in examples.items():
            unit = deepcopy(prototype)
            unit["path"] = "corpus/en/" + uid + ".md"
            unit["metadata"].update(id=uid, title=title, kind="pattern", relations=[])
            if uid == "FIX.CONNECTED":
                unit["metadata"].update(kind="guide", topics=["phrase-fixture"])
            (source / unit["path"]).write_text(body)
            selection["units"].append(unit)
        (source / "selection.json").write_text(json.dumps(selection))
        cls.store = Path(cls.temp.name) / "store"
        cls.manifest = build(source, Path("selection.json"), cls.store)
        activate(cls.store, cls.manifest["snapshot"], None)
        cls.library = Library(cls.store)

    def search(self, query, **extra):
        response = self.library.call({"tool": "search", "arguments": {"query": query, **extra}})
        self.assertEqual("ok", response["status"], response)
        return response["data"]

    def ids(self, query, **extra):
        return [r["id"] for r in self.search(query, **extra)["results"]]

    def test_title_relevance_outweighs_repeated_incidental_body_mentions(self):
        self.assertEqual(["FIX.TITLE", "FIX.BODY"], self.ids("approach rareterm"))

    def test_older_pattern_without_an_authored_work_product_keeps_its_search_card(self):
        for detail in ("compact", "full"):
            with self.subTest(detail=detail):
                row, = self.search("FIX.P01", detail_level=detail)["results"]
                self.assertEqual("FIX.P01", row["id"])
                self.assertTrue(row["snippet"])
                self.assertNotIn("method_fit", row)

    def test_more_distinct_title_matches_rank_first(self):
        self.assertEqual(["FIX.BOTH", "FIX.ONE"], self.ids("repair widget"))

    def test_connected_terms_beat_repeated_scattered_mentions_after_title_matches(self):
        self.assertEqual(["FIX.HARBOR", "FIX.CONNECTED", "FIX.SCATTERED"],
                         self.ids("harbor amber outcome"))
        # Phrase evidence must not add a document missing another AND term.
        self.assertNotIn("FIX.INCOMPLETE", self.ids("harbor amber outcome"))

    def test_and_term_order_case_and_repetition_do_not_change_phrase_ranking(self):
        expected = self.ids("harbor amber outcome")
        for terms in permutations(["harbor", "amber", "outcome"]):
            self.assertEqual(expected, self.ids(" ".join(terms)))
        self.assertEqual(expected, self.ids("AMBER harbor amber OUTCOME harbor"))

    def test_phrase_ranking_preserves_filters_exact_ids_and_paging(self):
        self.assertEqual(["FIX.HARBOR", "FIX.SCATTERED"],
                         self.ids("harbor amber outcome", kind="pattern"))
        self.assertEqual(["FIX.CONNECTED"],
                         self.ids("harbor amber outcome", topic="phrase-fixture"))
        self.assertEqual(["FIX.CONNECTED"], self.ids("FIX.CONNECTED"))
        self.assertEqual([], self.ids("FIX.CONNECTED", kind="pattern"))
        expected = self.ids("harbor amber outcome")
        result, cursor = [], None
        for _ in expected:
            arguments = {"limit": 1}
            if cursor:
                arguments["cursor"] = cursor
            with patch.object(self.library, "_text", wraps=self.library._text) as read:
                page = self.search("harbor amber outcome", **arguments)
            # Ranking reads no canonical bodies beyond the selected page.
            self.assertEqual(1, read.call_count)
            result.extend(row["id"] for row in page["results"])
            cursor = page["next_cursor"]
        self.assertEqual(expected, result)
        self.assertIsNone(cursor)

    def test_phrase_query_supports_the_maximum_term_count(self):
        terms = ["token%02d" % n for n in range(32)]
        self.assertEqual(["FIX.LONG"], self.ids(" ".join(terms)))
        self.assertEqual(["FIX.LONG"], self.ids(" ".join(reversed(terms))))

    def test_repeated_case_variants_do_not_change_ranking(self):
        self.assertEqual(self.ids("approach rareterm"), self.ids("APPROACH approach rareterm APPROACH"))

    def test_sqlite_token_boundaries_and_diacritics_are_preserved(self):
        self.assertEqual(["FIX.ACCENT"], self.ids("CAFE service"))
        for query in ("Istanbul service", "İstanbul service"):
            self.assertEqual(["FIX.ISTANBUL"], self.ids(query))
        self.assertEqual(["FIX.TITLE", "FIX.BODY"], self.ids("approaches rareterm"))
        self.assertEqual([], self.ids("approach OR unmatchablezzzzword"))

    def test_ties_remain_deterministic_across_pages(self):
        first = self.search("tieword", limit=1)
        second = self.search("tieword", limit=3, cursor=first["next_cursor"])
        self.assertEqual(["FIX.TIEA", "FIX.TIEB"], [r["id"] for r in first["results"] + second["results"]])

    def test_pre_change_cursor_cannot_continue_new_order(self):
        with patch("aom.library.CURSOR_RULES_VERSION", "aom-read-order-and-cursor-v4"):
            cursor = self.search("approach rareterm", limit=1)["next_cursor"]
        result = self.library.call({"tool": "search", "arguments": {"query": "approach rareterm", "cursor": cursor}})
        self.assertEqual("invalid_argument", result["error"]["code"])

    def test_cursor_binds_detail_level_and_normalizes_the_default(self):
        first = self.search("tieword", limit=1)
        second = self.search("tieword", cursor=first["next_cursor"], detail_level="compact")
        self.assertEqual(["FIX.TIEB"], [row["id"] for row in second["results"]])
        for changes in ({"detail_level": "full"}, {"kind": "pattern"},
                        {"topic": "queue"}, {"query": "identical"}):
            result = self.library.call({"tool": "search", "arguments": {
                "query": "tieword", "cursor": first["next_cursor"], **changes}})
            self.assertEqual("invalid_argument", result["error"]["code"], result)

    def test_unknown_detail_level_is_not_silently_coerced(self):
        for value in ("summary", "FULL", "", None, 1):
            response = self.library.call({"tool": "search", "arguments": {
                "query": "tieword", "detail_level": value}})
            self.assertEqual("invalid_argument", response["error"]["code"], response)

    def test_fixture_empty_result_does_not_offer_absent_public_routes(self):
        data = self.search("unmatchablezzzzword")
        self.assertEqual([], data["results"])
        self.assertEqual([], data["recovery"]["suggestions"])
        self.assertEqual([], data["recovery"]["entry_terms"])


class SnippetTests(unittest.TestCase):
    def test_section_anchors_are_locators_not_excerpt_text(self):
        body = '# Method\n\n<a id="OM.P02:queue"></a>\n## Use this when\n\nInspect the queue before changing release.\n'
        self.assertEqual('Inspect the queue before changing release.', make_snippet(body, ['queue']))
        self.assertNotIn('<a ', make_snippet(body, []))

    TEXT = ("---\nid: FIX.P01\nkeyword: metadataonly\nlicense: CC-BY-4.0\n---\n\n"
            "# A method title\n\nThis is an authored draft.\n\n"
            "## Use this when\n\nA receiver needs a usable result before proceeding.\n\n"
            "## Procedure\n\nCheck the queue and preserve the receiver's acceptance condition.\n")

    def test_query_selects_body_context_instead_of_yaml(self):
        self.assertEqual("Check the queue and preserve the receiver's acceptance condition.",
                         make_snippet(self.TEXT, ["queue"]))

    def test_exact_id_or_metadata_only_hit_uses_applicability(self):
        for terms in ([], ["metadataonly"]):
            self.assertEqual("A receiver needs a usable result before proceeding.", make_snippet(self.TEXT, terms))

    def test_late_match_has_context_and_is_bounded(self):
        text = "# Example\n\n" + "Earlier context. " * 80 + "Inspect the bottleneck before acting. " + "Later context. " * 30
        snippet = make_snippet(text, ["bottleneck"])
        self.assertIn("bottleneck", snippet)
        self.assertLessEqual(len(snippet), 240)
        self.assertTrue(snippet.startswith("…"))
        self.assertTrue(snippet.endswith("…"))

    def test_final_word_match_keeps_context_instead_of_a_short_tail(self):
        text = "Earlier context. " * 40 + "Inspect the bottleneck."
        snippet = make_snippet(text, ["bottleneck"])
        self.assertIn("Inspect the bottleneck.", snippet)
        self.assertGreater(len(snippet), 180)
        self.assertLessEqual(len(snippet), 240)
        self.assertTrue(snippet.startswith("…"))
        self.assertFalse(snippet.endswith("…"))

    def test_case_and_diacritics_locate_original_text(self):
        text = "# Example\n\nOpening statement.\n\nThe Café supplies a usable service."
        self.assertEqual("The Café supplies a usable service.", make_snippet(text, ["cafe"]))

    def test_plain_text_and_windows_frontmatter_are_supported(self):
        self.assertEqual("Short plain text.", make_snippet("Short plain text.", []))
        self.assertNotIn("metadataonly", make_snippet(self.TEXT.replace("\n", "\r\n"), ["metadataonly"]))
        spaced = self.TEXT.replace("---\n", "  --- \n")
        self.assertEqual("A receiver needs a usable result before proceeding.", make_snippet(spaced, ["metadataonly"]))


class PublicSearchDiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        store = Path(cls.temp.name) / "store"
        cls.manifest = build(ROOT, Path("selections/public.json"), store)
        activate(store, cls.manifest["snapshot"], None)
        cls.library = Library(store)

    def test_pattern_keeps_its_own_result_when_continuation_is_outside_the_publication(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, store = Path(tmp) / "source", Path(tmp) / "store"
            shutil.copytree(ROOT / "corpus", source / "corpus")
            plan = json.loads((ROOT / "selections/public.json").read_text())
            for reference in plan["license_files"]:
                destination = source / reference["path"]
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / reference["path"], destination)
            p11 = next(u for u in plan["units"] if u["metadata"]["id"] == "OM.P14")
            p12 = next(u["metadata"] for u in plan["units"] if u["metadata"]["id"] == "OM.P15")
            plan["publications"].append(dict(plan["publications"][0], id="Second.Publication"))
            p11["metadata"]["publication"] = "Second.Publication"
            previous = None
            for target in ("other publication", "unavailable"):
                with self.subTest(target=target):
                    if target == "unavailable":
                        plan["units"].remove(p11)
                        plan["unavailable_entries"].append({
                            "id": "OM.P14", "kind": "pattern", "status": "unavailable",
                            "reason": "Omitted from this test edition."})
                    (source / "selection.json").write_text(json.dumps(plan))
                    snapshot = build(source, Path("selection.json"), store)["snapshot"]
                    activate(store, snapshot, previous)
                    previous = snapshot
                    answer = Library(store).call({"tool": "search", "arguments": {
                        "query": "OM.P15", "expected_snapshot": snapshot}})
                    self.assertEqual("ok", answer["status"], answer)
                    hit, = answer["data"]["results"]
                    self.assertEqual({"when": p12["applicability"], "work_product": p12["receiving_result"]},
                                     hit["method_fit"])

    def test_named_discovery_tasks_retrieve_the_intended_entry_first(self):
        cases = {"method selection": "OM.P16", "next step": "OM.P16",
                 "task framing": "OM.P02", "work request": "OM.P02",
                 "capacity": "OM.P08", "practice change": "OM.P13",
                 "handoff": "OM.P15", "expedite": "OM.P10"}
        for query, expected in cases.items():
            with self.subTest(query=query):
                response = self.library.call({"tool": "search", "arguments": {"query": query, "kind": "pattern", "limit": 5}})
                self.assertEqual("ok", response["status"], response)
                results = response["data"]["results"]
                self.assertEqual(expected, results[0]["id"])
                for row in results:
                    self.assertTrue(row["snippet"])
                    self.assertLessEqual(len(row["snippet"]), 240)
                    self.assertFalse(row["snippet"].startswith("---"))
                    self.assertNotIn("license: CC-BY-4.0", row["snippet"])

    def test_unfiltered_public_queries_retain_useful_first_candidates(self):
        cases = {
            # A general completion-evidence question can need qualification
            # (P04) or a prepared continuation (P16); it does not prescribe P16.
            "completion evidence": {"OM.P04", "OM.P16"}, "task completion evidence": "OM.P16",
            "resource window": {"OM.P08", "OM.P06", "OM.M11", "OM.P16"}, "QA result handoff": "OM.P15",
            "contract acceptance": "OM.P02", "work request missing": "OM.P02",
            "readiness admission": "OM.P07", "service fallback": "OM.P12",
            "capacity": "OM.P08", "practice adoption": "OM.P19",
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                response = self.library.call({"tool": "search", "arguments": {"query": query, "limit": 5}})
                self.assertEqual("ok", response["status"], response)
                ids = [row["id"] for row in response["data"]["results"]]
                if isinstance(expected, set):
                    self.assertTrue(expected.intersection(ids), ids)
                else:
                    self.assertIn(expected, ids)
                reversed_query = " ".join(reversed(query.split()))
                reversed_response = self.library.call({"tool": "search", "arguments": {"query": reversed_query, "limit": 5}})
                self.assertEqual(ids, [row["id"] for row in reversed_response["data"]["results"]])

    def test_usage_examples_do_not_displace_operating_candidates(self):
        # A usage-guide example once became the first hit for both questions.
        # Keep such examples in the serving vocabulary, outside canonical G05.
        for query in ("missing task description", "parent task completion evidence"):
            response = self.library.call({"tool": "search", "arguments": {"query": query, "limit": 3}})
            self.assertEqual("ok", response["status"], response)
            self.assertNotIn("OM.G05", [row["id"] for row in response["data"]["results"]])
            self.assertEqual("entry_wording_help", response["data"]["recovery"]["reason"])

    def test_ranking_cannot_supply_absent_terms_or_infer_semantic_fit(self):
        response = self.library.call({"tool": "search", "arguments": {
            "query": "parent task completion evidence", "limit": 100}})
        self.assertEqual("ok", response["status"], response)
        ids = [row["id"] for row in response["data"]["results"]]
        self.assertIn("OM.P02", ids)
        self.assertNotIn("OM.P16", ids)  # The public P16 text does not contain "parent".
        response = self.library.call({"tool": "search", "arguments": {
            "query": "missing task description", "limit": 100}})
        self.assertEqual("ok", response["status"], response)
        # P02 does match, but its scattered terms do not warrant a lexical boost.
        self.assertIn("OM.P02", [row["id"] for row in response["data"]["results"]])

    def test_software_entry_queries_and_bounded_reformulations(self):
        cases = json.loads((ROOT / "docs/search-entry-cases.json").read_text())
        for case in cases["positive"]:
            with self.subTest(query=case["query"]):
                arguments = {"query": case["query"], "kind": case["kind"], "limit": 5,
                             "expected_snapshot": self.manifest["snapshot"]}
                response = self.library.call({"tool": "search", "arguments": arguments})
                self.assertEqual("ok", response["status"], response)
                candidates = [r["id"] for r in response["data"]["results"][:case["within_first"]]]
                if case["expected_candidate"] not in candidates and case.get("reformulation"):
                    arguments["query"] = case["reformulation"]
                    response = self.library.call({"tool": "search", "arguments": arguments})
                    self.assertEqual("ok", response["status"], response)
                    candidates = [r["id"] for r in response["data"]["results"][:case["within_first"]]]
                self.assertIn(case["expected_candidate"], candidates)

    def test_entry_guidance_does_not_turn_and_search_into_semantic_expansion(self):
        # Truly unrelated terms below quorum remain empty; entry guidance never injects results.
        for query in ("astrophotography", "xylophonic astrophotography", "approach OR unmatchablezzzzword"):
            with self.subTest(query=query):
                response = self.library.call({"tool": "search", "arguments": {"query": query, "limit": 5}})
                self.assertEqual("ok", response["status"], response)
                self.assertEqual([], response["data"]["results"])

    def test_guide_filter_recovery_and_complete_canonical_text(self):
        case = json.loads((ROOT / "docs/search-entry-cases.json").read_text())["guide"]
        response = self.library.call({"tool": "search", "arguments": {"query": case["query"], "kind": "pattern"}})
        self.assertEqual("ok", response["status"], response)
        self.assertNotIn(case["expected_candidate"], [r["id"] for r in response["data"]["results"]])
        response = self.library.call({"tool": "search", "arguments": {"query": case["query"], "kind": case["kind"]}})
        self.assertEqual(case["expected_candidate"], response["data"]["results"][0]["id"])
        response = self.library.call({"tool": "read_section", "arguments": {
            "publication": "AOM.Library", "section": case["expected_candidate"],
            "expected_snapshot": self.manifest["snapshot"]}})
        self.assertEqual("ok", response["status"], response)
        self.assertTrue(response["data"]["complete"])
        self.assertIsNone(response["data"]["next_offset"])
        self.assertEqual((ROOT / "corpus/en/overview/compose-patterns-through-receiving-results.md").read_text(),
                         response["data"]["text"])

    def test_exact_id_snippet_preserves_independent_complete_read(self):
        snapshot = self.manifest["snapshot"]
        result = self.library.call({"tool": "search", "arguments": {"query": "OM.P16"}})["data"]["results"][0]
        full = self.library.call({"tool": "read_pattern", "arguments": {"pattern_id": "OM.P16", "expected_snapshot": snapshot}})["data"]
        self.assertTrue(result["snippet"].startswith("The purpose is sufficiently clear"))
        self.assertTrue(full["complete"])
        self.assertTrue(full["text"].startswith("---\n"))
        self.assertEqual((ROOT / "corpus/en/patterns/OM.P16-select-a-method-and-prepare-the-next-step.md").read_bytes(), full["text"].encode())


if __name__ == "__main__":
    unittest.main()
