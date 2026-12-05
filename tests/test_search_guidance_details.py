"""Discovery choices distinguish rejected searches, profile facets and evidence."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from aom.build import build
from aom.discovery import DICTIONARY_PATH, profile_filter_context, recovery_needed, search_recovery
from aom.library import Library
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "test-snapshot"


class SearchGuidanceHelperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dictionary = json.loads(DICTIONARY_PATH.read_text())
        cls.sections = {section for entry in cls.dictionary["entries"]
                        for section in entry["source_sections"]}

    def recover(self, query, *, empty=False, rejected=False, sections=None, **extra):
        return search_recovery({"query": query, **extra}, SNAPSHOT, empty=empty,
                               rejected=rejected,
                               available_sections=self.sections if sections is None else sections)

    def test_rejected_query_is_not_a_zero_match_or_repeat_request(self):
        query = "missing task description " * 80
        args = {"query": query, "kind": "pattern", "topic": "software-operations",
                "detail_level": "full", "limit": 3, "cursor": "old-cursor"}
        original = deepcopy(args)
        for empty in (False, True):
            recovery = search_recovery(args, SNAPSHOT, empty=empty, rejected=True,
                                       available_sections=self.sections)
            self.assertEqual("query_limit_exceeded", recovery["reason"])
            self.assertEqual(query, recovery["original_query"])
            self.assertIsNone(recovery["effective_query"])
            self.assertIn("No search was run", recovery["notice"])
            self.assertEqual({"kind": "pattern", "topic": "software-operations"}, recovery["active_filters"])
            self.assertTrue(recovery["suggestions"])
            for suggestion in recovery["suggestions"]:
                self.assertNotEqual("retry_without_filters", suggestion["kind"])
                request = suggestion["request"]
                self.assertEqual(SNAPSHOT, request["arguments"]["expected_snapshot"])
                self.assertNotIn("cursor", request["arguments"])
                if request["tool"] == "search":
                    self.assertNotEqual(query, request["arguments"]["query"])
                    self.assertLessEqual(len(request["arguments"]["query"].split()), 3)
                    self.assertEqual("full", request["arguments"]["detail_level"])
                    self.assertEqual(3, request["arguments"]["limit"])
        self.assertEqual(original, args)

    def test_rejected_unknown_wording_gets_bounded_examples(self):
        recovery = self.recover("unknownword " * 80, rejected=True)
        self.assertEqual("examples_to_choose_if_relevant", recovery["entry_mode"])
        self.assertEqual(set(self.dictionary["default_entry_ids"]),
                         {entry["id"] for entry in recovery["entry_terms"]})
        self.assertLessEqual(len(recovery["entry_terms"]), 2)
        self.assertLessEqual(sum(row["kind"] == "english_query" for row in recovery["suggestions"]), 4)

    def test_unavailable_routes_and_entry_sources_are_never_advertised(self):
        for query, rejected in (("missing task description", False), ("unknownword " * 80, True)):
            with self.subTest(query=query, rejected=rejected):
                recovery = self.recover(query, empty=True, rejected=rejected, sections=set())
                self.assertEqual([], recovery["suggestions"])
                self.assertEqual([], recovery["entry_terms"])
        available = {"OM.P14:result"}
        recovery = self.recover("parent task completion evidence", sections=available)
        self.assertEqual(["OM.P14:result"], recovery["entry_terms"][0]["source_sections"])
        self.assertFalse(any(row["kind"] == "question_route" for row in recovery["suggestions"]))

    def test_profile_notice_preserves_the_other_search_choices(self):
        args = {"query": "work request", "topic": "software-operations", "kind": "pattern",
                "detail_level": "full", "limit": 7, "cursor": "old-cursor",
                "expected_snapshot": "previous-snapshot"}
        original = deepcopy(args)
        context = profile_filter_context(args, SNAPSHOT, available_sections=self.sections)
        self.assertEqual("software-operations", context["topic"])
        self.assertEqual("profile_locator", context["role"])
        self.assertIn("does not include every method", context["notice"])
        retry, route = context["suggestions"]
        self.assertEqual("OM.G09:choose-the-method", route["section"])
        self.assertEqual("retry_without_profile_filter", retry["kind"])
        self.assertEqual({"tool": "search", "arguments": {
            "query": "work request", "kind": "pattern", "detail_level": "full",
            "limit": 7, "expected_snapshot": SNAPSHOT}}, retry["request"])
        self.assertEqual(original, args)

    def test_profile_notice_is_specific_and_respects_rejection_and_availability(self):
        for args in ({"query": "work request"}, {"query": "work request", "topic": "work-requests"}):
            self.assertIsNone(profile_filter_context(args, SNAPSHOT, available_sections=self.sections))
        args = {"query": "unknownword " * 80, "topic": "software-operations"}
        rejected = profile_filter_context(args, SNAPSHOT, available_sections=self.sections, rejected=True)
        self.assertEqual(["question_route"], [row["kind"] for row in rejected["suggestions"]])
        absent = profile_filter_context(args, SNAPSHOT, available_sections=set(), rejected=True)
        self.assertEqual([], absent["suggestions"])
        available_retry = profile_filter_context({"query": "task", "topic": "software-operations"},
                                                SNAPSHOT, available_sections=set())
        self.assertEqual(["retry_without_profile_filter"],
                         [row["kind"] for row in available_retry["suggestions"]])

    def test_independently_omitted_domain_profile_never_offers_a_missing_guide(self):
        for topic, other in (("manufacturing-operations", "OM.G11"), ("marketplace-fulfillment", "OM.G10"),
                             ("maintenance-field-service", "OM.G10"), ("scheduled-walk-in-service", "OM.G12")):
            args = {"query": "noresult", "topic": topic, "kind": "guide"}
            sections = {"OM.G04:operating-questions", other}
            with self.subTest(topic=topic):
                context = profile_filter_context(args, SNAPSHOT, available_sections=sections)
                self.assertIn("unavailable in this snapshot", context["notice"])
                self.assertEqual(["retry_without_profile_filter"], [row["kind"] for row in context["suggestions"]])
                retry = context["suggestions"][0]["request"]["arguments"]
                self.assertEqual(("noresult", "guide", SNAPSHOT),
                                 (retry["query"], retry["kind"], retry["expected_snapshot"]))
                self.assertNotIn("topic", retry)
                recovery = search_recovery(args, SNAPSHOT, empty=True, available_sections=sections)
                self.assertEqual(["OM.G04:operating-questions"],
                                 [row["section"] for row in recovery["suggestions"] if row["kind"] == "question_route"])

    def test_new_vocabulary_has_conditional_boundaries_and_negative_matches(self):
        cases = {"MISSING TASK DESCRIPTION": "missing-task-description",
                 "task has no description": "missing-task-description",
                 "parent task completion evidence": "completion-evidence",
                 "all child tasks done": "completion-evidence"}
        for query, entry_id in cases.items():
            with self.subTest(query=query):
                self.assertTrue(recovery_needed(query, empty=False))
                recovery = self.recover(query)
                self.assertEqual("entry_wording_help", recovery["reason"])
                self.assertEqual(query, recovery["effective_query"])
                self.assertIn(entry_id, {entry["id"] for entry in recovery["entry_terms"]})
                self.assertTrue(any(row["kind"] == "english_query" for row in recovery["suggestions"]))
        for query in ("task without descriptionish", "task description missingness",
                      "completion evidential", "parenthood tasks", "all subtasks undone", "task status done"):
            with self.subTest(query=query):
                self.assertFalse(recovery_needed(query, empty=False))
        entries = {entry["id"]: entry for entry in self.dictionary["entries"]}
        self.assertIn("parent request", entries["missing-task-description"]["boundary"])
        self.assertIn("status", entries["completion-evidence"]["boundary"])
        self.assertIn("completed child tasks alone do not establish", entries["completion-evidence"]["boundary"])
        self.assertIn("not an acceptance event", entries["completion-evidence"]["boundary"])
        self.assertLessEqual(len(entries), 14)
        self.assertIn("operating-arrangement", entries)
        self.assertIn("dora-and-service-telemetry", entries)
        self.assertIn("batch-and-flow-metrics", entries)
        self.assertTrue(all(len(entry["queries"]) <= 2 for entry in entries.values()))

    def test_scheduled_service_entry_uses_complete_phrases_and_available_sources(self):
        for query in ("WALK-IN", "no shows", "appointment slot", "joint availability",
                      "ЖИВАЯ ОЧЕРЕДЬ", "окно приёма", "неявка клиента"):
            with self.subTest(query=query):
                self.assertTrue(recovery_needed(query, empty=False))
                recovery = self.recover(query)
                entry = next(row for row in recovery["entry_terms"] if row["id"] == "scheduled-walk-in-service")
                self.assertEqual(["OM.G15"], entry["source_sections"])
                unavailable = self.recover(query, sections=self.sections - {"OM.G15"})
                self.assertNotIn("scheduled-walk-in-service", [row["id"] for row in unavailable["entry_terms"]])
        for query in ("appointmentish", "walk into the building", "arrival time", "database slot", "записной блокнот"):
            with self.subTest(query=query):
                self.assertFalse(recovery_needed(query, empty=False))


class SearchGuidanceLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        store = Path(cls.temp.name) / "store"
        cls.snapshot = build(ROOT, Path("selections/public.json"), store)["snapshot"]
        activate(store, cls.snapshot, None)
        cls.library = Library(store)

    def test_nonempty_parent_query_offers_completion_choices_without_adding_candidates(self):
        query = "parent task completion evidence"
        response = self.library.call({"tool": "search", "arguments": {
            "query": query, "expected_snapshot": self.snapshot}})
        self.assertEqual("ok", response["status"], response)
        data = response["data"]
        self.assertTrue(data["results"])
        self.assertNotIn("OM.P14", {row["id"] for row in data["results"]})
        self.assertEqual(query, data["recovery"]["effective_query"])
        choices = {row["query"]: row["request"] for row in data["recovery"]["suggestions"]
                   if row["kind"] == "english_query"}
        self.assertEqual({"completion evidence", "acceptance condition"}, set(choices))
        completion = self.library.call(choices["completion evidence"])
        self.assertEqual("ok", completion["status"], completion)
        self.assertIn("OM.P14", {row["id"] for row in completion["data"]["results"]})

    def test_new_vocabulary_source_sections_are_available_in_the_public_snapshot(self):
        dictionary = json.loads(DICTIONARY_PATH.read_text())
        for entry in dictionary["entries"]:
            if entry["id"] not in ("missing-task-description", "completion-evidence"):
                continue
            for section in entry["source_sections"]:
                with self.subTest(section=section):
                    response = self.library.call({"tool": "read_section", "arguments": {
                        "publication": "AOM.Library", "section": section,
                        "expected_snapshot": self.snapshot}})
                    self.assertEqual("ok", response["status"], response)


if __name__ == "__main__":
    unittest.main()
