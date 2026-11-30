"""Bounded query rejection respects admission, continuation and response contracts."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from aom.admission import record_disposition
from aom.build import build
from aom.constraints import query_limit_details
from aom.library import Library
from aom.snapshot import PUBLIC_SCOPE
from aom.store import activate
from scripts.check_engineering_contracts import schema_support, validate

ROOT = Path(__file__).resolve().parents[1]


class QueryRecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.store = Path(cls.temp.name) / "public"
        cls.snapshot = build(ROOT, Path("selections/public.json"), cls.store)["snapshot"]
        activate(cls.store, cls.snapshot, None)
        cls.internal_store = Path(cls.temp.name) / "internal"
        cls.internal_snapshot = build(ROOT / "examples/i1/s1", Path("selection.json"),
                                      cls.internal_store)["snapshot"]
        activate(cls.internal_store, cls.internal_snapshot, None)
        cls.schema = json.loads((ROOT / "schemas/application-contract.schema.json").read_text())

    def setUp(self):
        self.library = Library(self.store, required_scope=PUBLIC_SCOPE)

    def request(self, query, **args):
        return {"tool": "search", "arguments": {"query": query, **args}}

    def assert_schema(self, value, definition="response"):
        self.assertEqual([], validate(value, self.schema["$defs"][definition], self.schema))

    def rejected(self, query, **args):
        request = self.request(query, **args)
        self.assert_schema(request, "request")
        with patch.object(self.library, "_search") as search, \
                patch.object(self.library, "_checked_index") as checked_index:
            response = self.library.call(request)
        search.assert_not_called()
        checked_index.assert_not_called()
        self.assertEqual("error", response["status"], response)
        self.assertEqual("invalid_argument", response["error"]["code"])
        self.assertEqual(self.snapshot, response["snapshot"])
        self.assertNotIn("data", response)
        error = response["error"]
        self.assertEqual("query_limit_exceeded", error["details"]["reason"])
        self.assertIs(False, error["details"]["search_executed"])
        self.assertEqual({"max_characters": 512, "max_terms": 32,
                          "max_input_characters": 4096}, error["details"]["limits"])
        self.assertEqual(query, error["recovery"]["original_query"])
        self.assertIsNone(error["recovery"]["effective_query"])
        self.assertEqual("query_limit_exceeded", error["recovery"]["reason"])
        self.assert_schema(response)
        return response

    def test_33_term_occurrences_are_rejected_before_search_not_deduplicated(self):
        for query in (" ".join("t%d" % n for n in range(33)),
                      " ".join(["QA"] * 33), "_".join(["QA"] * 33),
                      "_".join(["ёж"] * 33), "e\u0301_" * 33):
            with self.subTest(query=query):
                response = self.rejected(query)
                self.assertEqual({"characters": len(query), "terms": 33},
                                 response["error"]["details"]["received"])

    def test_character_recovery_includes_513_and_hard_boundary_4096(self):
        for character, size, terms in (("x", 513, 1), ("я", 2048, 1),
                                       ("я", 4096, 1), ("!", 513, 0)):
            with self.subTest(character=character, size=size):
                response = self.rejected(character * size)
                self.assertEqual({"characters": size, "terms": terms},
                                 response["error"]["details"]["received"])

    def test_4097_characters_are_rejected_without_loading_or_echoing_content(self):
        query = "я" * 4097
        request = self.request(query)
        self.assertTrue(validate(request, self.schema["$defs"]["request"], self.schema))
        with patch.object(self.library, "_handle") as handle, \
                patch.object(self.library, "_search") as search:
            response = self.library.call(request)
        handle.assert_not_called()
        search.assert_not_called()
        self.assertEqual("invalid_argument", response["error"]["code"])
        self.assertEqual("unavailable", response["snapshot"])
        self.assertEqual({"code", "message"}, set(response["error"]))
        self.assertNotIn(query, json.dumps(response, ensure_ascii=False))
        self.assert_schema(response)

    def test_normal_boundaries_and_unicode_occurrences_still_execute(self):
        cases = ["x" * 512, "_".join(["QA"] * 32), "_".join(["ёж"] * 32),
                 "e\u0301_" * 32, "漢字" * 32, "___"]
        for query in cases:
            with self.subTest(query=query):
                self.assertIsNone(query_limit_details(query))
                with patch.object(self.library, "_search", wraps=self.library._search) as search:
                    response = self.library.call(self.request(query))
                self.assertEqual(1, search.call_count)
                self.assertEqual("ok", response["status"], response)
                self.assert_schema(response)
        separated = "_".join(["ёж"] * 33)
        self.assertEqual(33, query_limit_details(separated)["received"]["terms"])

    def test_snapshot_mismatch_precedes_actionable_query_recovery(self):
        with patch.object(self.library, "_search") as search, \
                patch.object(self.library, "_discovery_sections") as routes:
            response = self.library.call(self.request("word " * 33, expected_snapshot="old-edition"))
        search.assert_not_called()
        routes.assert_not_called()
        self.assertEqual("snapshot_mismatch", response["error"]["code"])
        self.assertEqual({"code", "message"}, set(response["error"]))
        self.assert_schema(response)

    def test_invalid_or_stale_cursor_precedes_actionable_query_recovery(self):
        args = {"query": "word " * 33}
        stale = self.library._cursor("search", args, "old-edition", 1)
        for cursor, expected in (("invalid-cursor", "invalid_argument"),
                                 (stale, "snapshot_mismatch")):
            with self.subTest(cursor=cursor), \
                    patch.object(self.library, "_search") as search, \
                    patch.object(self.library, "_discovery_sections") as routes:
                response = self.library.call(self.request(args["query"], cursor=cursor))
            search.assert_not_called()
            routes.assert_not_called()
            self.assertEqual(expected, response["error"]["code"])
            self.assertEqual({"code", "message"}, set(response["error"]))
            self.assert_schema(response)

    def test_unadmitted_snapshot_never_exposes_recovery_or_its_identity(self):
        library = Library(self.internal_store, required_scope=PUBLIC_SCOPE)
        with patch.object(library, "_search") as search, \
                patch.object(library, "_discovery_sections") as routes:
            response = library.call(self.request("word " * 33))
        search.assert_not_called()
        routes.assert_not_called()
        self.assertEqual("unavailable", response["error"]["code"])
        self.assertEqual("unavailable", response["snapshot"])
        self.assertNotIn(self.internal_snapshot, json.dumps(response))
        self.assertEqual({"code", "message"}, set(response["error"]))
        self.assert_schema(response)

    def test_discovery_policy_is_checked_before_recovery_and_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            store = Path(temp) / "store"
            shutil.copytree(self.store, store)
            record_disposition(store, self.snapshot, "withdrawn_from_discovery",
                               reason="Constructed recovery gate check.",
                               decision_ref="test:query-recovery", expected_revision=0)
            library = Library(store, required_scope=PUBLIC_SCOPE)
            for missing_policy in (False, True):
                if missing_policy:
                    (store / "dispositions.json").unlink()
                with self.subTest(missing_policy=missing_policy), \
                        patch.object(library, "_search") as search, \
                        patch.object(library, "_discovery_sections") as routes:
                    response = library.call(self.request("word " * 33))
                search.assert_not_called()
                routes.assert_not_called()
                self.assertEqual("unavailable", response["error"]["code"])
                self.assertEqual({"code", "message"}, set(response["error"]))
                self.assert_schema(response)

    def test_rejected_suggestions_are_pinned_valid_choices_with_no_invalid_retry(self):
        response = self.rejected("missing task description " * 20, kind="pattern",
                                 topic="software-operations", detail_level="full", limit=3)
        error = response["error"]
        suggestions = error["recovery"]["suggestions"] + error["filter_context"]["suggestions"]
        self.assertTrue(suggestions)
        for suggestion in suggestions:
            with self.subTest(kind=suggestion["kind"]):
                self.assertNotIn(suggestion["kind"], {"retry_without_filters", "retry_without_profile_filter"})
                request = suggestion["request"]
                self.assertEqual(self.snapshot, request["arguments"]["expected_snapshot"])
                self.assertNotIn("cursor", request["arguments"])
                self.assert_schema(request, "request")
                if request["tool"] == "search":
                    self.assertIsNone(query_limit_details(request["arguments"]["query"]))
                    self.assertEqual(3, request["arguments"]["limit"])
                    self.assertEqual("full", request["arguments"]["detail_level"])
                result = self.library.call(request)
                self.assertEqual("ok", result["status"], result)
                self.assert_schema(result)

    def test_profile_filter_context_is_valid_for_nonempty_default_requests(self):
        response = self.library.call(self.request("software", topic="software-operations"))
        self.assertEqual("ok", response["status"], response)
        self.assertTrue(response["data"]["results"])
        self.assertEqual("profile_locator", response["data"]["filter_context"]["role"])
        self.assert_schema(response)
        retry = next(row["request"] for row in response["data"]["filter_context"]["suggestions"]
                     if row["kind"] == "retry_without_profile_filter")
        self.assertEqual("software", retry["arguments"]["query"])
        self.assertNotIn("topic", retry["arguments"])
        self.assertEqual(self.snapshot, retry["arguments"]["expected_snapshot"])
        self.assert_schema(retry, "request")

    def test_error_and_empty_response_schema_variants_are_not_interchangeable(self):
        self.assertEqual([], schema_support(self.schema))
        rejected = self.rejected("word " * 33)
        normal = self.library.call(self.request("unmatchablezzzzword"))
        self.assertEqual("ok", normal["status"], normal)
        self.assertEqual([], normal["data"]["results"])
        self.assertEqual("no_literal_matches", normal["data"]["recovery"]["reason"])
        self.assert_schema(normal)
        changed = deepcopy(normal)
        changed["data"]["recovery"]["effective_query"] = None
        self.assertTrue(validate(changed, self.schema["$defs"]["response"], self.schema))
        mutations = [
            lambda value: value["error"]["recovery"].update(effective_query="word"),
            lambda value: value["error"]["recovery"].update(reason="no_literal_matches"),
            lambda value: value["error"]["details"].update(search_executed=True),
            lambda value: value["error"].update(code="unavailable"),
            lambda value: value.update(status="ok"),
            lambda value: value["error"].pop("details"),
        ]
        for mutate in mutations:
            changed = deepcopy(rejected)
            mutate(changed)
            self.assertTrue(validate(changed, self.schema["$defs"]["response"], self.schema))


if __name__ == "__main__":
    unittest.main()
