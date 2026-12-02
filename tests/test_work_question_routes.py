"""Intent routes must resolve in their selected edition and preserve alternatives."""
import json
from pathlib import Path
import unittest

from aom.discovery import DICTIONARY_PATH, work_question_match, work_question_routes
from aom.navigation import parse_sections, select_text

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "3" * 64


class WorkingQuestionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = json.loads(DICTIONARY_PATH.read_text())["working_questions"]
        cls.sections = {card["section"] for card in cls.cards}
        selected = json.loads((ROOT / "selections/public.json").read_text())["units"]
        cls.units = {row["metadata"]["id"]: row["metadata"] for row in selected}

    def routes(self, query, **kwargs):
        return work_question_routes(query, self.sections, SNAPSHOT, units=self.units, **kwargs)

    def test_manager_wording_leads_to_a_conditional_method_and_work_product(self):
        for query, first, other in [
            ("Sales wants to know when we can ship the release.", "OM.P06", "OM.P02"),
            ("Is the existing timeline realistic with our new scope?", "OM.P06", "OM.P02"),
            ("Do our timesheets capture the upkeep of the test environment?", "OM.P11", "OM.T01"),
            ("The request for another report is ambiguous.", "OM.P13", "OM.P14"),
            ("A sponsor asked for a feature; who would actually use it?", "OM.P13", "OM.P14"),
            ("promised date", "OM.P06", "OM.P02"),
            ("Can we still promise Friday?", "OM.P06", "OM.P02"),
            ("Do we have enough people to ship next week?", "OM.P06", "OM.P02"),
            ("Where did the developers' time go?", "OM.P11", "OM.T01"),
            ("What was the effort of maintaining the build system?", "OM.P11", "OM.T01"),
            ("untracked work", "OM.P11", "OM.T01"),
            ("What problem is this request supposed to solve?", "OM.P13", "OM.P14"),
            ("Who will use the result of this ticket?", "OM.P13", "OM.P14"),
            ("waiting for approval", "OM.P12", "OM.P03"),
            ("Who owns the review queue now that the package was submitted?", "OM.P12", "OM.P03"),
        ]:
            with self.subTest(query=query):
                self.assertTrue(work_question_match(query))
                card, = self.routes(query)
                self.assertTrue(card["check"])
                self.assertEqual([first, other], [v["unit"] for v in card["choices"]])
                self.assertEqual(card["section"], card["request"]["arguments"]["section"])
                for choice in card["choices"]:
                    self.assertTrue(choice["when"] and choice["work_product"])
                    self.assertEqual(self.units[choice["unit"]]["title"], choice["title"])
                    self.assertEqual({"tool": "read_section", "arguments": {
                        "publication": "AOM.Library", "section": choice["unit"],
                        "expected_snapshot": SNAPSHOT}}, choice["request"])

    def test_general_handoff_starts_with_receipt_and_due_time(self):
        for query in ("The package was sent yesterday. Who should pick it up?",
                      "Who should pick up the work after we send it?",
                      "The permit packet left our desk yesterday. Should we chase it?",
                      "handover"):
            with self.subTest(query=query):
                route, = self.routes(query)
                self.assertEqual("OM.G04:diagnostic-assess-waiting", route["section"])
                self.assertIn("accepted responsibility for this version", route["question"])
                self.assertIn("due", route["check"])
                self.assertEqual(["OM.P12"], [choice["unit"] for choice in route["choices"]])
        route, = self.routes("I handed it over for approval. Who owns the next step?")
        self.assertEqual("OM.G04:approval-wait", route["section"])

    def test_a_signal_or_a_similar_token_does_not_identify_a_decision(self):
        for query in ("javascript promise all returns a date", "date picker release friday",
                      "untracked workforce", "schedule a meeting with our customer",
                      "How do I parse an HTTP request to fix this issue?",
                      "What is the release date of this guide?", "Where can I log in to the tool?", "what problem does the HTTP request solve",
                      "developer tooling command reference", "time zones in the build pipeline",
                      "Friday", "approval", "work request", "OM.P12", "UUID timestamp conversion"):
            with self.subTest(query=query):
                self.assertFalse(work_question_match(query))
                self.assertEqual([], self.routes(query))

    def test_missing_units_sections_and_active_filters_bound_the_options(self):
        query = "untracked work"
        self.assertEqual([], work_question_routes(query, set(), SNAPSHOT, units=self.units))
        self.assertEqual([], work_question_routes(query, self.sections, SNAPSHOT, units={}))
        selected = {**self.units["OM.T01"], "title": "Capability in the selected edition"}
        one = work_question_routes(query, self.sections, SNAPSHOT, units={"OM.T01": selected})
        self.assertEqual(["OM.T01"], [c["unit"] for c in one[0]["choices"]])
        self.assertEqual(selected["title"], one[0]["choices"][0]["title"])
        self.assertEqual(["OM.P11"], [c["unit"] for c in self.routes(query, kind="pattern")[0]["choices"]])
        self.assertEqual([], self.routes(query, topic="software-operations", kind="pattern"))
        self.assertLessEqual(len(self.routes("untracked work, waiting for approval and a promised date")), 2)

    def test_every_compact_route_agrees_with_its_canonical_readable_section(self):
        guide = (ROOT / "corpus/en/overview/compose-patterns-through-receiving-results.md").read_text()
        sections = parse_sections(guide, "OM.G04")
        self.assertEqual(len(self.sections), len(self.cards))
        for card in self.cards:
            with self.subTest(route=card["section"]):
                body, _ = select_text(guide, "OM.G04", card["section"], sections=sections)
                self.assertIn(card["question"], body)
                self.assertIn(card["check"], body)
                for choice in card["choices"]:
                    self.assertIn(choice["when"], body)
                    self.assertIn(choice["work_product"], body)
                    self.assertIn("[" + choice["unit"] + "](", body)
                    self.assertIn(choice["unit"], self.units)
