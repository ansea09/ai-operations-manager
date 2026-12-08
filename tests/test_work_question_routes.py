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
        cls.paths = {row["metadata"]["id"]: ROOT / row["path"] for row in selected}

    def routes(self, query, **kwargs):
        return work_question_routes(query, self.sections, SNAPSHOT, units=self.units, **kwargs)

    def test_report_decisions_and_live_incidents_have_separate_routes(self):
        report = "OM.P16:project-report"
        incident = "OM.G09:incident-priority"
        for query, expected in [
            ("Should we stop a recurring report?", report),
            ("Could we simplify our monthly reports?", report),
            ("Should we keep or cancel this regular report?", report),
            ("What must we preserve when simplifying a periodic report?", report),
            ("Should we interrupt planned work for an incident?", incident),
            ("Should we interrupt planned work to respond to an operating signal?", incident),
            ("Can we pull an engineer off the sprint during an outage?", incident),
            ("The incident requires immediate response. Should we pause the release?", incident),
            ("How much capacity should we reserve for incidents?", "OM.G09:buffers"),
        ]:
            with self.subTest(query=query):
                route, = self.routes(query)
                self.assertEqual(expected, route["section"])
                if expected == incident:
                    self.assertIn("mandatory incident response now", route["check"])
                    choice, signal = route["choices"]
                    self.assertEqual("OM.P09", choice["unit"])
                    self.assertIn("rules leave a choice", choice["when"])
                    self.assertEqual("OM.P18", signal["unit"])
                    self.assertIn("unclear", signal["when"])
                if expected == report:
                    self.assertIn("reporting obligation", route["check"])
        for query in ("How do we automate a recurring report?",
                      "Simplify our recurring report generation script",
                      "How do we stop duplicate emails for the weekly report?",
                      "Should we pause the sprint for an incident drill?",
                      "How should we interpret operating signals?",
                      "Change the incident report template for the release",
                      "How long did the outage last?"):
            with self.subTest(query=query):
                self.assertTrue({incident, report}.isdisjoint(r["section"] for r in self.routes(query)))
        query = "Should we interrupt planned work for an incident?"
        self.assertEqual([], work_question_routes(query, self.sections - {incident},
                                                  SNAPSHOT, units=self.units))
        self.assertEqual([], self.routes(query, kind="case"))

    def test_release_complaints_and_reporting_questions(self):
        release = "OM.G09:identify-the-result"
        feature = "OM.G14:product-investment"
        contact = "OM.G04:problem-repeat-contact"
        report = "OM.P16:project-report"
        for card in self.cards:
            if card["section"] in {release, feature, contact, report}:
                with self.subTest(label=card["question"]):
                    self.assertEqual(card["section"], self.routes(card["question"])[0]["section"])
        for query, expected in [
            ("Can all tenants use the deployed version?", [release]),
            ("Has the update reached everyone?", [release]),
            ("Should we put off a feature because customers keep complaining?", [feature, contact]),
            ("Move a roadmap item for recurring complaints?", [feature, contact]),
            ("Why are we getting recurring customer complaints?", [contact]),
            ("Do we need this project report?", [report]),
            ("Who relies on our weekly status report?", [report]),
        ]:
            with self.subTest(query=query):
                self.assertEqual(expected, [r["section"] for r in self.routes(query)])
        for query in ("Did users receive the release notes?",
                      "Should we keep the feature after one complaint?",
                      "What font should we use in our project report template?",
                      "How do I create a reporting ritual?"):
            with self.subTest(query=query):
                self.assertTrue({release, feature, contact, report}.isdisjoint(
                    r["section"] for r in self.routes(query)))

        query = "Should we postpone the feature after repeated complaints?"
        guides = self.routes(query, kind="guide")
        self.assertEqual([feature, contact], [r["section"] for r in guides])
        self.assertTrue(all(not r["choices"] for r in guides))
        remaining = work_question_routes(query, self.sections - {feature}, SNAPSHOT, units=self.units)
        self.assertEqual([contact], [r["section"] for r in remaining])

    def test_manager_wording_leads_to_a_conditional_method_and_work_product(self):
        for query, first, other in [
            ("Sales wants to know when we can ship the release.", "OM.P06", "OM.P02"),
            ("Is the existing timeline realistic with our new scope?", "OM.P06", "OM.P02"),
            ("Do our timesheets capture the upkeep of the test environment?", "OM.P11", "OM.T01"),
            ("The request for another report is ambiguous.", "OM.P13", "OM.P14"),
            ("Help us describe the problem before choosing a solution.", "OM.P13", "OM.P02"),
            ("I'm not sure where to begin with this situation.", "OM.P13", "OM.P02"),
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
                      "Friday", "approval", "work request", "OM.P12", "UUID timestamp conversion",
                      "Where do I start learning Python?", "Describe the problem in my algebra homework."):
            with self.subTest(query=query):
                self.assertFalse(work_question_match(query))
                self.assertEqual([], self.routes(query))

    def test_problem_routes_preserve_competing_explanations_and_the_forecast_question(self):
        cases = [
            ("Customers are waiting longer even though everyone is busy", "problem-late-orders", ["OM.M02", "OM.P03"]),
            ("All our people are fully booked and customer deliveries are late", "problem-late-orders", ["OM.M02", "OM.P03"]),
            ("Can taking an urgent order displace earlier commitments?", "problem-expedite-displacement", ["OM.M06", "OM.P07"]),
            ("We close more tickets but customers still call back", "problem-repeat-contact", ["OM.M05", "OM.P02", "OM.P16"]),
            ("A customer called back after support marked the case resolved", "problem-repeat-contact", ["OM.M05", "OM.P02", "OM.P16"]),
            ("Outage resolved last week but our queue backlog does not shrink", "problem-persistent-backlog", ["OM.P03", "OM.M02"]),
            ("AI coding is faster but release lead time increased across the team", "problem-ai-local-speedup", ["OM.M08", "OM.G18", "OM.C04"]),
            ("Our local metric improved after borrowing shared capacity from platform", "problem-borrowed-metric-gain", ["OM.P18", "OM.M05", "OM.M03"]),
        ]
        for query, slug, expected in cases:
            with self.subTest(query=query):
                route = next(r for r in self.routes(query) if r["section"] == "OM.G04:" + slug)
                self.assertEqual(expected, [choice["unit"] for choice in route["choices"]])
                self.assertTrue(all(choice["when"] and choice["work_product"] for choice in route["choices"]))
        mixed = self.routes("We keep expediting orders and the promised dates keep slipping")
        self.assertEqual(["OM.G04:problem-expedite-displacement", "OM.G04:delivery-promise"],
                         [route["section"] for route in mixed])
        for query in ("busy", "ticket closed", "urgent order", "callback function for a closed ticket"):
            with self.subTest(query=query):
                self.assertFalse(any("problem-" in r["section"] for r in self.routes(query)))
        filtered = self.routes("Customers still call back after we close tickets", kind="pattern")
        self.assertEqual(["OM.P02", "OM.P16"], [c["unit"] for c in filtered[0]["choices"]])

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

    def test_approval_reminder_opens_the_available_decision_before_optional_methods(self):
        short = "OM.G04:approval-wait"
        detail = "OM.G04:diagnostic-assess-waiting"
        query = "Should I send a reminder for the approval?"
        sections = {short, detail}
        card, = work_question_routes(query, sections, SNAPSHOT, units=self.units)
        self.assertEqual(short, card["request"]["arguments"]["section"])
        expected_request = {"tool": "read_section", "arguments": {
            "publication": "AOM.Library", "section": detail, "expected_snapshot": SNAPSHOT}}
        self.assertEqual({"label": "Decide whether to follow up now", "request": expected_request},
                         card["decision_guide"])
        self.assertEqual(["OM.P12", "OM.P03"], [choice["unit"] for choice in card["choices"]])
        self.assertIn("keep the existing arrangement", card["check"])
        guide_only = {"OM.G04": self.units["OM.G04"]}
        guide_card, = work_question_routes(query, sections, SNAPSHOT, units=guide_only, kind="guide")
        self.assertEqual([], guide_card["choices"])
        self.assertEqual(card["decision_guide"], guide_card["decision_guide"])
        self.assertEqual([], work_question_routes(query, sections, SNAPSHOT, units=guide_only, kind="pattern"))
        self.assertNotIn("decision_guide", work_question_routes(query, {short}, SNAPSHOT, units=self.units)[0])
        for unrelated in ("Set a reminder for lunch", "How do I turn off reminder notifications?"):
            self.assertFalse(work_question_match(unrelated))

    def test_every_compact_route_agrees_with_its_canonical_readable_section(self):
        self.assertEqual(len(self.sections), len(self.cards))
        for card in self.cards:
            with self.subTest(route=card["section"]):
                uid = card["section"].partition(":")[0]
                guide = self.paths[uid].read_text()
                body, _ = select_text(guide, uid, card["section"], sections=parse_sections(guide, uid))
                self.assertIn(card["question"], body)
                self.assertIn(card["check"], body)
                for choice in card["choices"]:
                    self.assertIn(choice["when"], body)
                    self.assertIn(choice["work_product"], body)
                    if uid != choice["unit"]:
                        self.assertIn("[" + choice["unit"] + "](", body)
                    self.assertIn(choice["unit"], self.units)
