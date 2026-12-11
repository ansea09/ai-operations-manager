"""Search recovery preserves literal results and offers bounded authored choices."""
import json
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from aom.build import build
from aom.discovery import DICTIONARY_PATH, recovery_needed
from aom.library import Library
from aom.search import SectionLookup
from aom.navigation import parse_sections, select_text
from aom.snapshot import AUTHORED_SELECTION_VERSION
from aom.store import activate
from scripts.check_engineering_contracts import validate, schema_support

ROOT = Path(__file__).resolve().parents[1]


class SearchDiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        store = Path(cls.temp.name) / "store"
        cls.snapshot = build(ROOT, Path("selections/public.json"), store)["snapshot"]
        activate(store, cls.snapshot, None)
        cls.library = Library(store, public_origin="https://library.example")

    def search(self, query, **arguments):
        response = self.library.call({"tool": "search", "arguments": {
            "query": query, "expected_snapshot": self.snapshot, **arguments}})
        self.assertEqual("ok", response["status"], response)
        return response["data"]

    def test_section_lookup_keeps_distinct_passages_and_direct_aliases(self):
        text = ('<a id="A:one"></a>\n<a id="A:alias"></a>\n## The choice\nFirst\n'
                '<a id="A:two"></a>\n## The choice\nSecond\n')
        lookup = SectionLookup({'A': parse_sections(text, 'A')})
        self.assertEqual(['A:one', 'A:two'], [s['id'] for s in lookup.matches('THE  choice')['A']])
        self.assertEqual('A:alias', lookup.matches('A:alias')['A'][0]['id'])
        self.assertFalse(lookup.matches('A:absent'))

    def test_repeated_heading_preserves_parent_context_counts_filters_and_paging(self):
        query = 'Procedure'
        data = self.search(query, limit=3, kind='pattern')
        total = data['total_matches']
        rows = data['results'][:]
        while data['next_cursor']:
            data = self.search(query, limit=3, kind='pattern', cursor=data['next_cursor'])
            self.assertEqual(total, data['total_matches'])
            rows.extend(data['results'])
        self.assertEqual(total, len({row['id'] for row in rows}))
        self.assertEqual(total, len(rows))
        exact = [r for r in rows if 'request' in r.get('matching_section', {})]
        self.assertGreater(len(exact), 1)
        self.assertEqual(exact, rows[:len(exact)])
        for row in exact:
            self.assertEqual(row['id'], row['matching_section']['parent_unit'])
        for filters in ({'kind': 'pattern'}, {'topic': 'manufacturing-operations'}):
            self.assertEqual(0, self.search('OM.G09:buffers', **filters)['total_matches'])
        self.assertEqual(0, self.search('OM.G09:incident')['total_matches'])

    def test_three_decisions_and_existing_routes(self):
        probes = [
            ('Which dependency blocks development and which blocks delivery?', 'OM.G09:portfolio-dependencies'),
            ('Can we build before the partner goes live?', 'OM.G09:portfolio-dependencies'),
            ('Should we start another project when the same specialists are already committed?',
             'OM.P21:enter-only-for-the-unresolved-cross-case-question'),
            ('Can we take on a new initiative while our engineers are booked?',
             'OM.P21:enter-only-for-the-unresolved-cross-case-question'),
            ('How much capacity should we reserve for incidents?', 'OM.G09:buffers'),
            ('How many hours do we set aside for outages?', 'OM.G09:buffers'),
            ('Can we promise the client a delivery date?', 'OM.G04:delivery-promise'),
            ('Should I chase an approval?', 'OM.G04:approval-wait'),
        ]
        counts = []
        for question, target in probes:
            with self.subTest(question=question):
                data = self.search(question)
                counts.append(data['total_matches'])
                card = data['question_routes'][0]
                self.assertEqual(target, card['section'])
                read = self.library.call(card['request'])
                self.assertIn(card['check'], read['data']['text'])
                for choice in card['choices']:
                    self.assertIn(choice['work_product'], read['data']['text'])
        self.assertTrue(any(counts[:6]))
        for query in ('incident reserve', 'Can we build before the partner goes live?'):
            card, = self.search(query, topic='software-operations')['question_routes']
            self.assertTrue(card['section'].startswith('OM.G09:'))
            self.assertEqual([], card['choices'])
        reserve = self.search('incident reserve')['question_routes'][0]
        self.assertIn('leave the amount open', reserve['check'])
        plan = self.search('Can the team fit another item into this sprint?')
        self.assertIn('OM.G05:plan-work', [r.get('matching_section', {}).get('id') for r in plan['results']])
        for query in ('dependency injection before build', 'reserve disk space for incident logs',
                      'start a project template for the same team'):
            self.assertNotIn('question_routes', self.search(query))

    def test_filter_recovery_preserves_query_snapshot_and_display_choice(self):
        data = self.search("QA", kind="pattern", topic="software-operations", detail_level="full", limit=3)
        self.assertEqual([], data["results"])
        recovery = data["recovery"]
        self.assertEqual("QA", recovery["original_query"])
        self.assertEqual("QA", recovery["effective_query"])
        self.assertEqual({"kind": "pattern", "topic": "software-operations"}, recovery["active_filters"])
        retry = next(row for row in recovery["suggestions"] if row["kind"] == "retry_without_filters")
        self.assertEqual({"tool": "search", "arguments": {"query": "QA", "limit": 3,
                         "detail_level": "full", "expected_snapshot": self.snapshot}}, retry["request"])
        response = self.library.call(retry["request"])
        self.assertEqual("ok", response["status"], response)
        self.assertTrue(response["data"]["results"])

        profile_only = self.search("noresultsxyz", topic="software-operations")
        actions = [row["request"] for key in ("filter_context", "recovery")
                   for row in profile_only[key]["suggestions"]]
        self.assertIn("no materials without filters", profile_only["recovery"]["notice"])
        self.assertFalse(any(row["arguments"].get("query") == "noresultsxyz" for row in actions))
        self.assertEqual(len(actions), len({json.dumps(action, sort_keys=True) for action in actions}))

    def test_publication_wide_facets_and_independent_profile_entry(self):
        response = self.library.call({"tool": "get_table_of_contents", "arguments": {
            "publication": "AOM.Library", "expected_snapshot": self.snapshot}})
        toc = response["data"]
        self.assertEqual("publication", toc["facets"]["count_scope"])
        expected = {"software-operations": "OM.G09", "manufacturing-operations": "OM.G10",
                    "marketplace-fulfillment": "OM.G11", "maintenance-field-service": "OM.G12",
                    "scheduled-walk-in-service": "OM.G15", "case-transaction": "OM.G16"}
        self.assertTrue(expected.keys().isdisjoint(row["value"] for row in toc["facets"]["topics"]))
        self.assertEqual(sum(row["count"] for row in toc["facets"]["kinds"]), len(toc["sections"]))
        self.assertEqual(expected.keys(), {profile["id"] for profile in toc["profiles"]})
        for profile in toc["profiles"]:
            resolved = self.library.call(profile["request"])
            self.assertEqual(expected[profile["id"]], resolved["data"]["id"])
            self.assertEqual(self.snapshot, resolved["snapshot"])
            self.assertTrue(resolved["data"]["complete"])

    def test_total_counts_filtered_matches_across_pages_and_legacy_profile(self):
        filters = {"kind": "pattern", "topic": "handoffs-acceptance"}
        all_rows = self.search("handoff", **filters)
        self.assertIsNone(all_rows["next_cursor"])
        expected = [row["id"] for row in all_rows["results"]]
        self.assertGreater(len(expected), 1)
        page = self.search("handoff", **filters, limit=1)
        seen = []
        while True:
            self.assertEqual(len(expected), page["total_matches"])
            seen.extend(row["id"] for row in page["results"])
            if page["next_cursor"] is None:
                break
            page = self.search("handoff", **filters, limit=1, cursor=page["next_cursor"])
        self.assertEqual(expected, seen)
        self.assertEqual(0, self.search("handoff", kind="pattern", topic="software-operations")["total_matches"])
        self.assertEqual(1, self.search("handoff", topic="software-operations")["total_matches"])
        self.assertEqual(1, self.search("OM.P15")["total_matches"])
        self.assertEqual(0, self.search("???")["total_matches"])

    def test_successful_empty_queries_include_actionable_pinned_routes(self):
        for query in ("unmatchablezzzzword", "почему задачи застревают", "???"):
            with self.subTest(query=query):
                data = self.search(query)
                self.assertEqual([], data["results"])
                self.assertIsNone(data["next_cursor"])
                self.assertEqual("compact", data["detail_level"])
                recovery = data["recovery"]
                self.assertEqual(query, recovery["effective_query"])
                self.assertEqual({}, recovery["active_filters"])
                self.assertEqual("no_literal_matches", recovery["reason"])
                routes = [row for row in recovery["suggestions"] if row["kind"] == "question_route"]
                self.assertEqual({"OM.G04:operating-questions", "OM.G09:choose-the-method", "OM.G10", "OM.G11", "OM.G12", "OM.G15", "OM.G16"},
                                 {row["section"] for row in routes})
                for row in routes:
                    self.assertEqual(self.snapshot, row["request"]["arguments"]["expected_snapshot"])
                    response = self.library.call(row["request"])
                    self.assertEqual("ok", response["status"], response)
                    self.assertTrue(response["data"]["complete"])
                self.assertIn("neither the absence", recovery["notice"])
                self.assertEqual("examples_to_choose_if_relevant", recovery["entry_mode"])

    def test_marketplace_wording_recovers_the_profile_and_line_side_supply_stays_in_manufacturing(self):
        for query in ("Our pickup point is full. Can we still promise tomorrow?",
                      "Our parcels miss the linehaul cutoff", "Why can't the customer collect their order?", "PVZ"):
            with self.subTest(query=query):
                data = self.search(query)
                recovery = data["recovery"]
                self.assertEqual(query, recovery["effective_query"])
                entry = next(entry for entry in recovery["entry_terms"] if entry["id"] == "marketplace-fulfillment")
                self.assertEqual(["OM.G11"], entry["source_sections"])
                matching = [choice["request"] for choice in recovery["suggestions"]
                            if choice.get("entry_id") == entry["id"]]
                self.assertTrue(matching)
                for request in matching:
                    result = self.library.call(request)
                    self.assertEqual("OM.G11", result["data"]["results"][0]["id"])
        plant = self.search("Where is the line-side kit for the next production run?")
        self.assertEqual("OM.G10", plant["results"][0]["id"])
        self.assertNotIn("marketplace-fulfillment", [
            entry["id"] for entry in plant.get("recovery", {}).get("entry_terms", [])])

    def test_former_plant_topic_offers_manufacturing_without_rewriting_literal_hits(self):
        data = self.search("OM.G10", topic="plant-warehouse-operations")
        self.assertEqual(0, data["total_matches"])
        self.assertEqual("plant-warehouse-operations", data["recovery"]["active_filters"]["topic"])
        context = data["filter_context"]
        self.assertIn("retired", context["notice"])
        retry, guide = context["suggestions"]
        self.assertEqual("OM.G10", guide["request"]["arguments"]["section"])
        self.assertNotIn("topic", retry["request"]["arguments"])
        self.assertEqual(["OM.G10"], [row["id"] for row in self.library.call(retry["request"])["data"]["results"]])
        self.assertEqual(self.snapshot, guide["request"]["arguments"]["expected_snapshot"])

    def test_maintenance_wording_offers_a_pinned_profile_without_inferring_restoration(self):
        for query in ("Can a technician visit tomorrow restore the pump?",
                      "How do we schedule preventive maintenance?", "The field service visit is complete"):
            with self.subTest(query=query):
                data = self.search(query)
                recovery = data["recovery"]
                self.assertEqual(query, recovery["effective_query"])
                entry = next(row for row in recovery["entry_terms"] if row["id"] == "maintenance-field-service")
                self.assertEqual(["OM.G12"], entry["source_sections"])
                self.assertIn("does not establish restoration", entry["boundary"])
                choices = [row for row in recovery["suggestions"] if row.get("entry_id") == entry["id"]]
                self.assertTrue(choices)
                for choice in choices:
                    request = choice["request"]
                    self.assertEqual(self.snapshot, request["arguments"]["expected_snapshot"])
                    found = self.library.call(request)
                    self.assertEqual("OM.G12", found["data"]["results"][0]["id"])

    def test_maintenance_locator_does_not_hide_shared_method_readings(self):
        data = self.search("OM.P08", topic="maintenance-field-service", kind="pattern")
        self.assertEqual([], data["results"])
        retry, guide = data["filter_context"]["suggestions"]
        self.assertEqual("OM.G12", guide["section"])
        self.assertEqual("pattern", retry["request"]["arguments"]["kind"])
        self.assertEqual("OM.P08", retry["request"]["arguments"]["query"])
        self.assertNotIn("topic", retry["request"]["arguments"])
        found = self.library.call(retry["request"])
        self.assertEqual(["OM.P08"], [row["id"] for row in found["data"]["results"]])

    def test_maintenance_entry_is_an_option_not_an_industry_diagnosis(self):
        data = self.search("Is our field service dispatch software release ready?")
        recovery = data["recovery"]
        entry = next(row for row in recovery["entry_terms"] if row["id"] == "maintenance-field-service")
        self.assertIn("software release belongs in Software Operations", entry["boundary"])
        routes = {row["section"] for row in recovery["suggestions"] if row["kind"] == "question_route"}
        self.assertIn("OM.G09:choose-the-method", routes)
        self.assertIn("OM.G12", routes)
        self.assertFalse(recovery_needed("pipeline maintenance", empty=False))
        plant = self.search("Where is the line-side kit for the next production run?")
        self.assertEqual("OM.G10", plant["results"][0]["id"])
        self.assertNotIn("maintenance-field-service", [
            row["id"] for row in plant.get("recovery", {}).get("entry_terms", [])])

    def test_scheduled_service_wording_offers_the_profile_without_changing_the_query(self):
        for query in ("Can we take a walk-in before the next appointment?",
                      "Does a no-show free the booked slot?",
                      "Does customer arrival establish joint availability?",
                      "Можно ли принять клиента без записи?",
                      "Клиент не пришёл на приём по записи"):
            with self.subTest(query=query):
                data = self.search(query)
                recovery = data["recovery"]
                self.assertEqual(query, recovery["effective_query"])
                entry = next(row for row in recovery["entry_terms"] if row["id"] == "scheduled-walk-in-service")
                self.assertEqual(["OM.G15"], entry["source_sections"])
                self.assertIn("permission to displace an existing appointment", entry["boundary"])
                choices = [row for row in recovery["suggestions"] if row.get("entry_id") == entry["id"]]
                self.assertTrue(choices)
                for choice in choices:
                    request = choice["request"]
                    self.assertEqual(self.snapshot, request["arguments"]["expected_snapshot"])
                    found = self.library.call(request)
                    self.assertEqual("OM.G15", found["data"]["results"][0]["id"])

    def test_scheduled_service_locator_keeps_shared_methods_available_without_the_topic(self):
        data = self.search("OM.P08", topic="scheduled-walk-in-service", kind="pattern", detail_level="full", limit=3)
        self.assertEqual([], data["results"])
        context = data["filter_context"]
        self.assertIn("does not include every method", context["notice"])
        retry, guide = context["suggestions"]
        self.assertEqual("OM.G15", guide["section"])
        self.assertEqual({"query": "OM.P08", "kind": "pattern", "detail_level": "full", "limit": 3,
                          "expected_snapshot": self.snapshot}, retry["request"]["arguments"])
        found = self.library.call(retry["request"])
        self.assertEqual(["OM.P08"], [row["id"] for row in found["data"]["results"]])
        reading = self.library.call(guide["request"])
        self.assertEqual("OM.G15", reading["data"]["id"])
        self.assertTrue(reading["data"]["complete"])

    def test_appointment_software_keeps_profile_choice_with_the_reader(self):
        data = self.search("Is our appointment scheduling software release ready?")
        recovery = data["recovery"]
        entry = next(row for row in recovery["entry_terms"] if row["id"] == "scheduled-walk-in-service")
        self.assertIn("software release belongs in Software Operations", entry["boundary"])
        routes = {row["section"] for row in recovery["suggestions"] if row["kind"] == "question_route"}
        self.assertTrue({"OM.G09:choose-the-method", "OM.G15"} <= routes)

    def test_handover_hints_do_not_expand_nonempty_literal_results(self):
        original = self.search("handover")
        alternative = self.search("handoff")
        self.assertTrue(original["results"])
        recovery = original["recovery"]
        self.assertEqual("handover", recovery["original_query"])
        self.assertEqual("handover", recovery["effective_query"])
        self.assertEqual("entry_wording_help", recovery["reason"])
        self.assertNotEqual([row["id"] for row in original["results"]],
                            [row["id"] for row in alternative["results"]])
        hints = [row for row in recovery["suggestions"] if row["kind"] == "english_query"]
        self.assertIn("handoff", [row["query"] for row in hints])
        self.assertIn("not universally required", recovery["entry_terms"][0]["boundary"])
        self.assertFalse(any(row["kind"] == "retry_without_filters" for row in recovery["suggestions"]))

    def test_entry_matching_is_bounded_and_word_based(self):
        self.assertTrue(recovery_needed("HAND OVER", empty=False))
        self.assertFalse(recovery_needed("handoverish", empty=False))
        data = self.search("handover qa vague request tooling repair lead time", topic="software-operations")
        self.assertLessEqual(len(data["recovery"]["entry_terms"]), 2)
        self.assertLessEqual(len(data["recovery"]["suggestions"]), 7)
        self.assertEqual("serving_release", data["recovery"]["dictionary"]["binding"])

    def test_compact_search_retains_selection_fields_and_full_read_path(self):
        compact = self.search("work request", limit=3)
        full = self.search("work request", limit=3, detail_level="full")
        self.assertEqual([row["id"] for row in full["results"]], [row["id"] for row in compact["results"]])
        self.assertLess(len(json.dumps(compact)), len(json.dumps(full)))
        for small, large in zip(compact["results"], full["results"]):
            self.assertEqual(small["citation"], large["citation"])
            self.assertIn("snapshot=" + self.snapshot, small["citation"]["url"])
            self.assertEqual(small["snippet"], large["snippet"])
            for key in ("id", "title", "kind", "publication", "unit_version", "intended_use", "applicability", "topics"):
                self.assertEqual(small["unit"][key], large["unit"][key])
            self.assertEqual(small["unit"]["relation_count"], len(large["unit"]["relations"]))
            self.assertEqual(small["unit"]["source_count"], len(large["unit"]["source_refs"]))
            self.assertIn("source_path", small["unit"])
            self.assertNotIn("resolved_sources", small["unit"])

    def test_problem_from_plain_language_opens_the_selected_model_and_preserves_empty_hits(self):
        query = "Our team is fully booked but customers wait longer every week xylophonic"
        data = self.search(query)
        route, = data["question_routes"]
        self.assertEqual("OM.G04:problem-late-orders", route["section"])
        for target in [route, *route["choices"]]:
            reply = self.library.call(target["request"])
            self.assertEqual("ok", reply["status"])
            self.assertEqual(self.snapshot, reply["snapshot"])
            self.assertTrue(reply["data"]["complete"])
            self.assertEqual(target.get("section", target.get("unit")), reply["data"]["section"])

    def test_request_to_describe_the_problem_opens_the_framing_question(self):
        query = "Help us describe the problem before choosing a solution."
        route, = self.search(query)["question_routes"]
        self.assertEqual("OM.G04:frame-the-problem", route["section"])
        reply = self.library.call(route["request"])
        self.assertEqual(self.snapshot, reply["snapshot"])
        self.assertTrue(reply["data"]["complete"])
        self.assertIn("Which difficulty should the sentence capture", reply["data"]["text"])

    def test_manual_directory_is_unranked_and_opens_current_sections(self):
        expected = {"delivery-promise", "unaccounted-work", "request-purpose", "approval-wait",
                    "diagnostic-assess-waiting", "problem-late-orders", "problem-expedite-displacement",
                    "problem-repeat-contact", "frame-the-problem", "portfolio-dependencies",
                    "identify-the-result", "product-investment", "project-report", "incident-priority",
                    "requirement-change", "sprint-scope", "release-quality", "assistant-action",
                    "replan-delivery", "programme-milestone", "architecture-transition",
                    "release-decision", "technical-debt", "compare-teams", "product-operations",
                    "buffers", "enter-only-for-the-unresolved-cross-case-question", "prepare-case-review",
                    "problem-persistent-backlog", "problem-ai-local-speedup", "problem-borrowed-metric-gain"}
        for query in ("glacier-marker", "What does the library contain?", "context " * 35):
            with self.subTest(query=query):
                response = self.library.call({"tool": "search", "arguments": {"query": query}})
                data = response.get("data") or response["error"]
                if "error" in response:
                    self.assertFalse(data["details"]["search_executed"])
                self.assertNotIn("question_routes", data)
                menu = data["browse_questions"]
                self.assertEqual(("publication", "reader_choice"), (menu["scope"], menu["selection"]))
                opened = set()
                for choice in menu["choices"]:
                    read = self.library.call(choice["request"])
                    self.assertEqual(self.snapshot, read["snapshot"])
                    self.assertTrue(read["data"]["complete"])
                    self.assertIn(choice["label"], read["data"]["text"])
                    opened.add(read["data"]["section"].split(":")[1])
                self.assertEqual(expected, opened)
        for query in ("OM.P09", "promised date"):
            self.assertNotIn("browse_questions", self.search(query))

    def test_optional_situation_entries_are_manual_and_independent_of_the_search(self):
        schema = json.loads((ROOT / "schemas/application-contract.schema.json").read_text())
        catalogue = self.library.call({"tool": "get_table_of_contents", "arguments": {
            "publication": "AOM.Library", "expected_snapshot": self.snapshot}})
        self.assertEqual([], validate(catalogue, schema["$defs"]["response"], schema))
        menu = catalogue["data"]["situation_entries"]
        self.assertEqual(("publication", "reader_choice"), (menu["scope"], menu["selection"]))
        guide = (ROOT / "corpus/en/overview/compose-patterns-through-receiving-results.md").read_text()
        starts = [("OM.G04:start-observation", "Describe what is happening"),
                  ("OM.G04:start-proposed-change", "Check a proposed change")]
        self.assertEqual(len(starts), len(menu["choices"]))
        for (section, label), choice in zip(starts, menu["choices"]):
            self.assertEqual({"label": label, "request": {"tool": "read_section", "arguments": {
                "publication": "AOM.Library", "section": section, "expected_snapshot": self.snapshot}}}, choice)
            read = self.library.call(choice["request"])
            self.assertEqual(self.snapshot, read["snapshot"])
            body = read["data"]
            self.assertTrue(body["complete"])
            self.assertEqual(section, body["section"])
            self.assertEqual(select_text(guide, "OM.G04", section)[0], body["text"])
            self.assertIn("## " + label, body["text"])

        for query, filters in [("glacier-marker", {}), ("???", {"kind": "pattern", "topic": "work-requests"}),
                               ("context " * 35, {})]:
            with self.subTest(query=query):
                response = self.library.call({"tool": "search", "arguments": {
                    "query": query, **filters, "expected_snapshot": self.snapshot}})
                self.assertEqual([], validate(response, schema["$defs"]["response"], schema))
                data = response.get("data") or response["error"]
                self.assertEqual(menu, data["situation_entries"])
                if len(query.split()) > 32:
                    self.assertFalse(data["details"]["search_executed"])
                else:
                    self.assertEqual((0, []), (data["total_matches"], data["results"]))
                    self.assertEqual(query, data["recovery"]["effective_query"])
                    self.assertEqual(filters, data["recovery"]["active_filters"])
                    self.assertIn("browse_questions", data)
        nonempty = self.search("Can we still promise Friday?")
        self.assertGreater(nonempty["total_matches"], 0)
        self.assertEqual("OM.G04:delivery-promise", nonempty["question_routes"][0]["section"])
        self.assertNotIn("situation_entries", nonempty)
        self.assertNotIn("situation_entries", self.search("OM.P02"))
        self.assertNotIn("situation_entries", self.search("Ground and Qualify a Work Request"))

    def test_dictionary_has_grounded_definitions_and_boundary_examples(self):
        dictionary = json.loads(DICTIONARY_PATH.read_text())
        self.assertTrue(dictionary["definition"])
        self.assertTrue(dictionary["maintenance_rule"])
        self.assertLessEqual(len(dictionary["entries"]), 14)
        for entry in dictionary["entries"]:
            for field in ("definition", "boundary", "ordinary_example", "boundary_example"):
                self.assertTrue(entry[field])
            self.assertLessEqual(len(entry["queries"]), 2)
            for section in entry["source_sections"]:
                response = self.library.call({"tool": "read_section", "arguments": {
                    "publication": "AOM.Library", "section": section, "expected_snapshot": self.snapshot}})
                self.assertEqual("ok", response["status"], response)

    def test_schema_admits_actual_compact_full_empty_and_wording_responses(self):
        schema = json.loads((ROOT / "schemas/application-contract.schema.json").read_text())
        self.assertEqual([], schema_support(schema))
        cases = [
            {"query": "work request"},
            {"query": "work request", "detail_level": "full"},
            {"query": "QA", "kind": "pattern", "topic": "software-operations"},
            {"query": "handover"},
            {"query": "OM.G10", "topic": "manufacturing-operations"},
            {"query": "OM.G11", "topic": "marketplace-fulfillment"},
            {"query": "OM.G12", "topic": "maintenance-field-service"},
            {"query": "OM.G15", "topic": "scheduled-walk-in-service"},
        ]
        for args in cases:
            with self.subTest(args=args):
                request = {"tool": "search", "arguments": {"expected_snapshot": self.snapshot, **args}}
                response = self.library.call(request)
                self.assertEqual("ok", response["status"], response)
                self.assertEqual([], validate(request, schema["$defs"]["request"], schema))
                self.assertEqual([], validate(response, schema["$defs"]["response"], schema))
                for suggestion in response["data"].get("recovery", {}).get("suggestions", []):
                    followup = suggestion["request"]
                    self.assertEqual(self.snapshot, followup["arguments"]["expected_snapshot"])
                    self.assertEqual([], validate(followup, schema["$defs"]["request"], schema))
                    result = self.library.call(followup)
                    self.assertEqual("ok", result["status"], result)
                    self.assertEqual([], validate(result, schema["$defs"]["response"], schema))

    def test_schema_rejects_invalid_detail_and_untyped_recovery_requests(self):
        schema = json.loads((ROOT / "schemas/application-contract.schema.json").read_text())
        request = {"tool": "search", "arguments": {"query": "QA", "kind": "pattern",
                   "topic": "software-operations", "expected_snapshot": self.snapshot}}
        response = self.library.call(request)
        mutations = [
            lambda value: value["data"].update(detail_level="brief"),
            lambda value: value["data"]["recovery"].update(active_filters=[]),
            lambda value: value["data"]["recovery"]["dictionary"].update(sha256="invalid"),
            lambda value: value["data"]["recovery"]["suggestions"][0]["request"].update(tool="read_pattern"),
            lambda value: value["data"]["recovery"]["suggestions"][0]["request"]["arguments"].pop("expected_snapshot"),
        ]
        for mutate in mutations:
            changed = deepcopy(response)
            mutate(changed)
            self.assertTrue(validate(changed, schema["$defs"]["response"], schema))
        request["arguments"]["detail_level"] = "brief"
        self.assertTrue(validate(request, schema["$defs"]["request"], schema))


class SituationEditionTests(unittest.TestCase):
    def test_only_selected_sections_are_offered_after_activation_and_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, store = root / "source", root / "store"
            body = source / "corpus/en/OM.G04.md"
            body.parent.mkdir(parents=True)
            plan = json.loads((ROOT / "examples/i1/s1/selection.json").read_text())
            plan.update(scope="authored_internal_v1", format_version=AUTHORED_SELECTION_VERSION, unavailable_entries=[])
            plan["publications"][0]["id"] = "AOM.Library"
            guide = next(row for row in plan["units"] if row["metadata"]["kind"] == "guide")
            guide["metadata"].update(id="OM.G04", publication="AOM.Library")
            guide["path"] = "corpus/en/OM.G04.md"
            plan["units"] = [guide]
            (source / "selection.json").write_text(json.dumps(plan))
            body.write_text("# Guide\n")
            old = build(source, Path("selection.json"), store)["snapshot"]
            body.write_text('# Guide\n<a id="OM.G04:start-observation"></a>\n## Describe what is happening\n')
            partial = build(source, Path("selection.json"), store)["snapshot"]
            library = Library(store)
            previous = None
            for snapshot in (old, partial, old):
                activate(store, snapshot, previous)
                previous = snapshot
                for tool, args in [("get_table_of_contents", {"publication": "AOM.Library"}),
                                   ("search", {"query": "glacier-marker"}), ("search", {"query": "context " * 35})]:
                    with self.subTest(snapshot=snapshot, tool=tool, query=args.get("query")):
                        response = library.call({"tool": tool, "arguments": {**args, "expected_snapshot": snapshot}})
                        self.assertEqual(snapshot, response["snapshot"])
                        data = response.get("data") or response["error"]
                        if snapshot == old:
                            self.assertNotIn("situation_entries", data)
                        else:
                            choice, = data["situation_entries"]["choices"]
                            followup = choice["request"]
                            self.assertEqual("OM.G04:start-observation", followup["arguments"]["section"])
                            self.assertEqual(partial, followup["arguments"]["expected_snapshot"])
                            self.assertTrue(library.call(followup)["data"]["complete"])
            self.assertEqual("snapshot_mismatch", library.call(followup)["error"]["code"])


class SearchPublicationFilterTests(unittest.TestCase):
    def test_public_search_accepts_publication_and_rejects_unknown_publication(self):
        schema = json.loads((ROOT / "schemas/application-contract.schema.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / "store"
            snapshot = build(ROOT, Path("selections/public.json"), store)["snapshot"]
            activate(store, snapshot, None)
            library = Library(store)

            for args in (
                {"query": "handoff", "publication": "AOM.Library"},
                {"query": "OM.P15", "publication": "AOM.Library"},
                {"query": "QA", "publication": "AOM.Library", "kind": "pattern", "topic": "software-operations"},
                {"query": "zebrawidget948152", "publication": "AOM.Library"},
            ):
                with self.subTest(args=args):
                    request = {"tool": "search", "arguments": {"expected_snapshot": snapshot, **args}}
                    response = library.call(request)
                    self.assertEqual("ok", response["status"], response)
                    self.assertEqual([], validate(request, schema["$defs"]["request"], schema))
                    self.assertEqual([], validate(response, schema["$defs"]["response"], schema))
                    for item in response["data"]["results"]:
                        self.assertEqual("AOM.Library", item["citation"]["publication"])
                    for block in (response["data"].get("recovery"), response["data"].get("filter_context")):
                        if not block:
                            continue
                        for suggestion in block.get("suggestions", []):
                            followup = suggestion["request"]
                            self.assertEqual([], validate(followup, schema["$defs"]["request"], schema))
                            if followup["tool"] == "search":
                                self.assertEqual("AOM.Library", followup["arguments"].get("publication"))

            missing = library.call({"tool": "search", "arguments": {
                "query": "handoff", "publication": "UNKNOWN.PUB", "expected_snapshot": snapshot}})
            self.assertEqual("error", missing["status"])
            self.assertEqual("not_found", missing["error"]["code"])

    def test_multi_publication_search_scopes_results_cursors_and_aom_discovery(self):
        schema = json.loads((ROOT / "schemas/application-contract.schema.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, store = root / "source", root / "store"
            (source / "corpus/en").mkdir(parents=True)
            plan = json.loads((ROOT / "examples/i1/s1/selection.json").read_text())
            plan.update(scope="authored_internal_v1", format_version=AUTHORED_SELECTION_VERSION, unavailable_entries=[])
            plan["publications"] = [
                {"id": "AOM.Library", "title": "AOM", "version": "0.0.0-test", "language": "en"},
                {"id": "FIX.SUPPLEMENT", "title": "Supplement", "version": "0.0.0-test", "language": "en"},
            ]
            guide = deepcopy(next(row for row in plan["units"] if row["metadata"]["kind"] == "guide"))
            guide["metadata"].update(id="OM.G04", publication="AOM.Library", topics=["operations"])
            guide["path"] = "corpus/en/OM.G04.md"
            supp_one = deepcopy(next(row for row in plan["units"] if row["metadata"]["kind"] == "pattern"))
            supp_one["metadata"].update(id="SUP.P01", publication="FIX.SUPPLEMENT", title="Supplement First",
                                        topics=["operations"], relations=[])
            supp_one["path"] = "corpus/en/SUP.P01.md"
            supp_two = deepcopy(supp_one)
            supp_two["metadata"].update(id="SUP.P02", title="Supplement Second")
            supp_two["path"] = "corpus/en/SUP.P02.md"
            plan["units"] = [guide, supp_one, supp_two]
            (source / "selection.json").write_text(json.dumps(plan))
            (source / guide["path"]).write_text('# Guide\n<a id="OM.G04:start-observation"></a>\n## Shared token\nshared-token-marker\n')
            (source / supp_one["path"]).write_text("# Supplement First\nshared-token-marker\n")
            (source / supp_two["path"]).write_text("# Supplement Second\nshared-token-marker\n")

            snapshot = build(source, Path("selection.json"), store)["snapshot"]
            activate(store, snapshot, None)
            library = Library(store)

            both = library.call({"tool": "search", "arguments": {"query": "shared-token-marker", "expected_snapshot": snapshot}})
            self.assertEqual(["OM.G04", "SUP.P01", "SUP.P02"], sorted(r["id"] for r in both["data"]["results"]))

            supp_page = library.call({"tool": "search", "arguments": {
                "query": "shared-token-marker", "publication": "FIX.SUPPLEMENT", "limit": 1, "expected_snapshot": snapshot}})
            self.assertEqual("ok", supp_page["status"])
            self.assertEqual([], validate(supp_page, schema["$defs"]["response"], schema))
            self.assertEqual(2, supp_page["data"]["total_matches"])
            self.assertEqual(["FIX.SUPPLEMENT"], [r["citation"]["publication"] for r in supp_page["data"]["results"]])
            cursor = supp_page["data"]["next_cursor"]
            self.assertIsNotNone(cursor)

            next_page = library.call({"tool": "search", "arguments": {
                "query": "shared-token-marker", "publication": "FIX.SUPPLEMENT", "limit": 1,
                "cursor": cursor, "expected_snapshot": snapshot}})
            self.assertEqual("ok", next_page["status"])
            self.assertEqual(["SUP.P01", "SUP.P02"],
                             sorted(supp_page["data"]["results"][0]["id"] for supp_page in (supp_page, next_page)))

            for bad_args in (
                {"query": "shared-token-marker", "limit": 1, "cursor": cursor, "expected_snapshot": snapshot},
                {"query": "shared-token-marker", "publication": "AOM.Library", "limit": 1,
                 "cursor": cursor, "expected_snapshot": snapshot},
            ):
                mismatch = library.call({"tool": "search", "arguments": bad_args})
                self.assertEqual("invalid_argument", mismatch["error"]["code"])

            cross_id = library.call({"tool": "search", "arguments": {
                "query": "OM.G04", "publication": "FIX.SUPPLEMENT", "expected_snapshot": snapshot}})
            self.assertEqual("ok", cross_id["status"])
            self.assertEqual([], cross_id["data"]["results"])
            self.assertNotIn("situation_entries", cross_id["data"])
            self.assertNotIn("situation_suggestions", cross_id["data"])

            rejected = library.call({"tool": "search", "arguments": {
                "query": "context " * 35, "publication": "FIX.SUPPLEMENT", "expected_snapshot": snapshot}})
            self.assertEqual("invalid_argument", rejected["error"]["code"])
            self.assertNotIn("situation_entries", rejected["error"])
            self.assertNotIn("browse_questions", rejected["error"])


if __name__ == "__main__":
    unittest.main()
