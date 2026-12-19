"""Check the delivery of published library texts."""
from __future__ import annotations

import importlib.util
import json
import math
import re
from pathlib import Path
from statistics import mean, median
import subprocess
import sys
import tempfile
import unittest

from aom.build import build
from aom.library import Library
from aom.store import activate
from aom.common import sha256_bytes
from scripts.check_engineering_contracts import validate, schema_support

ROOT = Path(__file__).resolve().parents[1]
SELECTION = ROOT / "selections/public.json"
REVISION = "aom-0.34.0-knowledge-workers"
SPEC = importlib.util.spec_from_file_location("prepare_public_selection_for_tests", ROOT / "scripts/prepare_public_selection.py")
PREPARE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREPARE)
HAS_YAML = importlib.util.find_spec("yaml") is not None


class PublicCorpusDeliveryTests(unittest.TestCase):
    """These tests always run, including when PyYAML is not installed."""

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.store = Path(cls.temp.name) / "store"
        cls.selection = json.loads(SELECTION.read_text(encoding="utf-8"))
        cls.original = {u["metadata"]["id"]: (ROOT / u["path"]).read_bytes() for u in cls.selection["units"]}
        cls.manifest = build(ROOT, SELECTION, cls.store)
        cls.snapshot = cls.manifest["snapshot"]
        activate(cls.store, cls.snapshot, None)
        cls.library = Library(cls.store)

    def call(self, tool, **arguments):
        return self.library.call({"tool": tool, "arguments": arguments})

    def read(self, uid):
        return self.call("read_section", publication="AOM.Library", section=uid, expected_snapshot=self.snapshot)

    def test_reissued_pattern_numbers_resolve_by_edition(self):
        old_snapshot = "3db98d5e61c6a1ef90590bb360a84d0fbe38d9234c8968b49baa6a145c65ac52"
        archive = json.loads((ROOT / "selections/citation-archive.json").read_bytes())
        old_units = archive["editions"][old_snapshot]["units"]
        new_for_old = (3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 2, 16, 17, 18, 19, 20, 21, 22)
        current = {row["metadata"]["id"]: row["path"] for row in self.selection["units"]}
        for old_number, new_number in enumerate(new_for_old, 1):
            old_id, new_id = f"OM.P{old_number:02}", f"OM.P{new_number:02}"
            with self.subTest(old=old_id, current=new_id):
                cited_path = archive["sources"][old_units[old_id]]["path"]
                old_slug = Path(cited_path).name.removeprefix(old_id + "-")
                new_slug = old_slug.replace("frame-the-accepted-result", "frame-the-agreed-result")
                self.assertEqual(new_id + "-" + new_slug, Path(current[new_id]).name)
                read = self.call("read_pattern", pattern_id=new_id, expected_snapshot=self.snapshot)
                self.assertEqual("ok", read["status"])
                self.assertEqual(self.original[new_id], read["data"]["text"].encode("utf-8"))
        for uid, title in (("OM.P01", "Recover and Test the Initial Intent"), ("OM.P05", "Support the Claim")):
            read = self.call("read_pattern", pattern_id=uid, expected_snapshot=self.snapshot)
            self.assertEqual("ok", read["status"])
            self.assertIn(f"# {uid} — {title}", read["data"]["text"])

    def test_operating_roles_survive_the_request_and_handoff_routes(self):
        roles = self.read("OM.G07:operating-roles-and-work")
        self.assertEqual("ok", roles["status"], roles)
        for term in ("performer", "task owner", "project owner", "recipient", "decision maker"):
            self.assertIn(f"**{term}**", roles["data"]["text"].casefold())

        faces = json.loads((ROOT / "corpus/en/contracts/unit-human-faces.json").read_text())["units"]
        # Check the same contribution where P03 sends the reader back to P02.
        # Search terms, software workers and historical section IDs are not role claims.
        for uid in ("OM.P01", "OM.P02", "OM.P03", "OM.P04", "OM.P05", "OM.P16"):
            with self.subTest(unit=uid):
                text = self.original[uid].decode().casefold()
                self.assertIn("performer", text)
                for view in (text, faces[uid]["when_you_need_this"], faces[uid]["what_you_get"]):
                    self.assertNotRegex(view.casefold(), r"\b(?<!decision )(?:doer|worker|maker|builder)s?\b")

        patterns = [u["metadata"] for u in self.selection["units"] if u["metadata"]["kind"] == "pattern"]
        for meta in patterns:
            with self.subTest(unit=meta["id"]):
                body = self.original[meta["id"]].decode()
                self.assertNotRegex(body, r"(?i)\bdecision[ -](?:holder|owner)s?\b")
        handoff = next(r for m in patterns if m["id"] == "OM.P15"
                       for r in m["relations"] if r["target"] == "OM.P16")
        self.assertIn("person or service", handoff["result"])
        self.assertIn("any confirmed performer", handoff["result"])
        self.assertIn("unknown", handoff["result"])

    def test_retry_conditions_survive_independent_fields(self):
        contracts = json.loads((ROOT / "corpus/contracts/pattern-continuations.json").read_text())
        route = next(c for c in contracts["contracts"]
                     if (c["source"], c["target"]) == ("OM.P16", "OM.P04"))
        meta = next(u["metadata"] for u in self.selection["units"] if u["metadata"]["id"] == "OM.P16")
        edge = next(r for r in meta["relations"] if r["target"] == "OM.P04")
        self.assertEqual(edge["reuse_or_stop"], route["stop_or_reuse"])
        for field in ("receiver_use", "stop_or_reuse"):
            with self.subTest(field=field):
                sentence = next(s for s in route[field].split(".") if "Repeat only" in s)
                self.assertIn("confirmed nonexecution", sentence)
                self.assertIn("still owed", sentence)
                self.assertIn("authoriz" if field == "receiver_use" else "current authority", sentence)
                self.assertIn("defer a repeat", route[field])

    def test_prerelease_continuations_reach_the_intended_methods(self):
        rows = {r["metadata"]["id"]: r["metadata"]["relations"] for r in self.selection["units"]
                if r["metadata"]["kind"] == "pattern"}
        edges = {(uid, row["target"]) for uid, relations in rows.items() for row in relations
                 if row["relation_type"] == "continues_with"}
        expected = {("OM.P20", "OM.P06"), ("OM.P16", "OM.P04"), ("OM.P05", "OM.P12"),
                    ("OM.P05", "OM.P11"), ("OM.P05", "OM.P04"), ("OM.P11", "OM.P03"),
                    ("OM.P11", "OM.P04"), ("OM.P04", "OM.P20")}
        self.assertTrue(expected <= edges, expected - edges)
        for anchor in ("OM.P04:objection-short", "OM.P16:resume-short"):
            self.assertEqual("ok", self.read(anchor)["status"], anchor)
        for candidate in ("examine-a-material-objection", "resume-unfinished-work"):
            self.assertTrue((ROOT / "docs" / "trials" / f"{candidate}.md").is_file())
            self.assertFalse(any(candidate in unit["path"] for unit in self.selection["units"]))

    def test_public_navigation_responses_conform_to_the_application_schema(self):
        schema = json.loads((ROOT/'schemas/application-contract.schema.json').read_text())
        self.assertEqual([], schema_support(schema))
        library = Library(self.store, public_origin='https://library.example')
        common = dict(publication='AOM.Library', expected_snapshot=self.snapshot)
        sections = library.call({'tool':'get_table_of_contents', 'arguments':dict(common, unit='OM.P02')})['data']['sections']
        requests = [
            ('get_table_of_contents', common),
            ('get_table_of_contents', dict(common, unit='OM.P02')),
            ('read_section', dict(common, section=sections[0]['id'], through=sections[1]['id'])),
            ('search', dict(query='handoff', expected_snapshot=self.snapshot)),
            ('search', dict(query='promised date', expected_snapshot=self.snapshot)),
            ('backlinks', dict(id='OM.P02', expected_snapshot=self.snapshot))]
        for tool, arguments in requests:
            with self.subTest(tool=tool, unit=arguments.get('unit')):
                request = {'tool':tool, 'arguments':arguments}
                self.assertEqual([], validate(request, schema['$defs']['request'], schema))
                response = library.call(request)
                self.assertEqual('ok', response['status'])
                self.assertEqual([], validate(response, schema['$defs']['response'], schema))

    def test_known_items_remain_first_and_question_routes_open_the_pinned_material(self):
        for row in self.selection["units"]:
            unit = row["metadata"]
            for query in (unit["id"], unit["title"]):
                with self.subTest(query=query):
                    page = self.call("search", query=query, limit=1, expected_snapshot=self.snapshot)["data"]
                    self.assertEqual(unit["id"], page["results"][0]["id"])
                    self.assertNotIn("question_routes", page)
        for query in ("promised date", "untracked work", "waiting for approval",
                      "What problem is this request supposed to solve?"):
            with self.subTest(query=query):
                data = self.call("search", query=query, limit=1, expected_snapshot=self.snapshot)["data"]
                route, = data["question_routes"]
                for entry in [route, *route["choices"]]:
                    response = self.library.call(entry["request"])
                    self.assertEqual("ok", response["status"])
                    self.assertEqual(self.snapshot, response["snapshot"])
                    self.assertEqual(entry.get("section", entry.get("unit")), response["data"]["section"])

    def test_software_question_wording_opens_the_worked_case(self):
        for query, section in [
            ("requirements traceability", "OM.G13:requirement-change"),
            ("commitment reliability", "OM.G09:sprint-scope"),
            ("focus factor", "OM.G09:sprint-scope"),
            ("bug leakage", "OM.G09:release-quality"),
            ("Can the assistant send a customer update?", "OM.G14:assistant-action"),
        ]:
            with self.subTest(query=query):
                page = self.call("search", query=query, expected_snapshot=self.snapshot)["data"]
                route, = page["question_routes"]
                self.assertEqual(section, route["section"])
                read = self.library.call(route["request"])
                self.assertEqual(self.snapshot, read["snapshot"])
                self.assertTrue(read["data"]["complete"])
                self.assertEqual(section, read["data"]["section"])
                self.assertIn("Constructed example.", read["data"]["text"])
        for term in ("reliability", "focus", "leakage", "assistant", "customer update"):
            with self.subTest(term=term):
                page = self.call("search", query=term, expected_snapshot=self.snapshot)["data"]
                self.assertFalse(page.get("question_routes"))

    def test_software_reviews_from_two_languages_and_changed_conditions(self):
        cases = [
            ("OM.G13:replan-delivery", "Успеем поставить обещанный объём?",
             "Can we revisit the delivery forecast?", "Friday remains the agreed date",
             "without moving the second order"),
            ("OM.G13:programme-milestone", "Как задержка повлияет на этап программы?",
             "Will the programme delay affect our launch?", "Tuesday's calculation",
             "whether opening itself requires the live exchange"),
            ("OM.G09:architecture-transition", "Старая версия прочитает новые данные после отката?",
             "Will the old consumer read new events?", "unreadable orders",
             "including the recovery version"),
            ("OM.G09:release-decision", "Можно ли выпускать сборку после перенастройки?",
             "Should we expand the canary?", "hold the affected release decision",
             "inconclusive"),
            ("OM.G09:technical-debt", "Отложить поставку ради техдолга?",
             "Defer delivery for a platform upgrade?", "which customer commitment would move",
             "remaining compliant paths"),
            ("OM.G09:compare-teams", "Можно сопоставить время цикла двух команд?",
             "Compare lead times across teams", "ranking by delivery time is unsupported",
             "Missing timestamps stay unknown"),
            ("OM.G14:product-operations", "Помогает ли новый шаблон требований?",
             "Should we expand the PRD template?", "cannot yet recommend a wider rollout",
             "limited extension"),
        ]
        for section, ru, en, before, after in cases:
            for query in (ru, en):
                with self.subTest(query=query):
                    data = self.call("search", query=query, expected_snapshot=self.snapshot)["data"]
                    route = next(r for r in data["question_routes"] if r["section"] == section)
                    read = self.library.call(route["request"])
                    self.assertEqual(self.snapshot, read["snapshot"])
                    self.assertEqual(section, read["data"]["section"])
                    self.assertTrue(read["data"]["complete"])
                    first, update = read["data"]["text"].split("**Changed condition.**")
                    self.assertIn(before, first)
                    self.assertIn(after, update)
        for section, query in [
            ("OM.G09:portfolio-dependencies", "Что делать, пока зависимость не готова?"),
            ("OM.P21:enter-only-for-the-unresolved-cross-case-question",
             "Запустить ещё один проект общей командой?"),
            ("OM.G13:requirement-change", "Клиент попросил ещё один формат файла."),
            ("OM.G13:requirement-change", "После демо изменился объём?"),
            ("OM.G09:architecture-transition", "Как откатить миграцию, если формат события поменялся?"),
            ("OM.G13:replan-delivery", "Поставка задерживается. Что обещать заказчику?"),
            ("OM.P21:enter-only-for-the-unresolved-cross-case-question",
             "Потянем проект с теми же разработчиками?"),
        ]:
            with self.subTest(query=query):
                data = self.call("search", query=query, expected_snapshot=self.snapshot)["data"]
                self.assertIn(section, [r["section"] for r in data["question_routes"]])
        for query in ("архитектор", "CTO", "откат", "миграция данных", "Это не про техдолг",
                      "Что такое технический долг?", "Can we expand the release notes?",
                      "Как скачать шаблон требований для команды?"):
            with self.subTest(query=query):
                data = self.call("search", query=query, expected_snapshot=self.snapshot)["data"]
                self.assertFalse(data.get("question_routes"))

    def test_transition_evidence_and_limits_are_addressable(self):
        source = "OM.G08:FPF-SOFTWARE-TRANSITION-9d38fbf"
        for slug in ("architecture-transition", "release-decision"):
            self.assertIn("bibliography.md#" + source, self.read("OM.G09:" + slug)["data"]["text"])
        evidence = self.read(source)["data"]["text"]
        for pattern in ("CAD.4", "CAD.5", "SYSE.6", "SYSE.34", "SYSE.35", "SYSE.53"):
            self.assertIn("[" + pattern + "](https://github.com/ailev/FPF/blob/9d38fbf", evidence)
        self.assertIn("by analogy", evidence)

    def test_release_quality_limits_the_claim_in_search_and_in_the_worked_answer(self):
        page = self.call("search", query="bug leakage", expected_snapshot=self.snapshot)["data"]
        route, = page["question_routes"]
        self.assertEqual("OM.G09:release-quality", route["section"])
        self.assertIn("cannot establish whether overall release quality changed", route["check"])
        text = self.library.call(route["request"])["data"]["text"]
        guidance, example = text.split("**Constructed example.**", 1)
        self.assertIn(route["check"], guidance)
        self.assertIn("avoid a bare yes or no", guidance)
        note = example.split("**Note to the QA lead.** ", 1)[1]
        self.assertTrue(note.startswith("We can’t tell from these counts whether overall release quality changed."))
        self.assertIn("their share rose from 25% to 50%", note)
        self.assertIn("A falling share has the same limitation", note)
        self.assertIn("label them provisional", note)

    def test_startup_scenario_links_open_their_own_sections_in_order(self):
        guide = "OM.G05"
        chooser = guide + ":choose-a-scenario"
        sections = [guide + ":" + slug for slug in (
            "plan-work", "prepare-case-review", "plan-work", "answer-in-progress", "choose-the-operating-profile")]
        startup = self.call("get_corpus_status", include_guide=True)["data"]["startup"]
        first_text = startup["items"][0]["data"]["text"]
        menu = self.read(chooser)["data"]["text"]
        self.assertIn(menu, first_text)
        self.assertEqual(sections, re.findall(r"\]\(#(OM\.G05:[^)]+)\)", menu))
        for section in dict.fromkeys(sections):
            with self.subTest(section=section):
                response = self.read(section)
                self.assertEqual("ok", response["status"])
                self.assertEqual(self.snapshot, response["snapshot"])
                result = response["data"]
                self.assertTrue(result["complete"])
                self.assertEqual(section, result["section"])
                self.assertEqual(guide, result["parent_unit"])

    def test_every_authored_subsection_resolves_to_exact_canonical_positions(self):
        for uid, raw in self.original.items():
            text = raw.decode('utf-8')
            parts = self.call('get_table_of_contents', publication='AOM.Library', unit=uid,
                              expected_snapshot=self.snapshot)['data']['sections']
            # Check the published index against the authored anchors in source
            # order. A count alone misses a dropped and a duplicated section.
            anchors = re.findall(r'^<a id="([^"]+)"></a>$', text, re.MULTILINE)
            self.assertTrue(anchors, uid)
            self.assertEqual(len(anchors), len(set(anchors)), uid)
            self.assertEqual(anchors, [part['id'] for part in parts], uid)
            for part in parts:
                data = self.read(part['id'])['data']; span = data['source_range']
                self.assertEqual(text[span['start_character']:span['end_character']], data['text'])
                self.assertEqual(sha256_bytes(data['text'].encode()), data['selection_sha256'])
                self.assertEqual(sha256_bytes(raw), data['content_sha256'])
                self.assertEqual(uid, data['parent_unit'])
                self.assertEqual(uid, data['reading_context']['full_unit']['section'])
                self.assertEqual(text.count('\n', 0, span['start_character']) + 1, span['line_start'])

    def test_every_source_identifier_resolves_to_the_single_bibliography(self):
        cards = self.call('get_table_of_contents', publication='AOM.Library', expected_snapshot=self.snapshot)['data']['sections']
        references = set()
        for summary in cards:
            card = self.call('get_table_of_contents', publication='AOM.Library',
                             unit=summary['id'], expected_snapshot=self.snapshot)['data']['unit']
            self.assertEqual(summary['source_count'], len(card['source_refs']))
            self.assertEqual(summary['relation_count'], len(card['relations']))
            for field in ('id', 'title', 'kind', 'publication', 'unit_version', 'intended_use', 'applicability', 'topics'):
                self.assertEqual(summary[field], card[field])
            self.assertEqual(summary['source_path'], card['citation']['source_path'])
            self.assertEqual(summary, self.read(card['id'])['data']['unit'])
            self.assertEqual(card, self.call('read_section', publication='AOM.Library', section=card['id'],
                                             expected_snapshot=self.snapshot, detail_level='full')['data']['unit'])
            for source in card['resolved_sources']:
                if source['reference'].startswith('source:'):
                    self.assertEqual('catalogue', source['kind'], source)
                    self.assertEqual('OM.G08:' + source['reference'][7:], source['section'])
                    self.assertEqual(self.snapshot, source['expected_snapshot'])
                    self.assertEqual('ok', self.read(source['section'])['status'])
                    references.add(source['reference'])
        self.assertIn("source:AOM-PUBLIC-CORPUS", references)
        self.assertIn("source:FPF-OCE7-9d38fbf", references)
        self.assertEqual(42, len(references))
        # The other source IDs retain direct public URLs in admitted metadata.
        # Their authored IDs also remain individually addressable in the catalogue.
        authored = {ref for raw in self.original.values()
                    for ref in re.findall(r"^  - id: (.+)$", raw.decode('utf-8').split('---', 2)[1], re.M)}
        self.assertEqual(72, len(authored))
        for reference in authored:
            self.assertEqual('ok', self.read('OM.G08:' + reference)['status'], reference)

    def test_software_decisions_resolve_to_the_cited_standing_on_bits_pages(self):
        sources = {
            "OM.G09:two-level-release": ("bits-release", [17, 34, 35, 36, 38]),
            "OM.G09:help-or-replan": ("bits-constraint", [25, 27, 29, 30, 31, 44, 45, 46, 48]),
            "OM.G03:age-at-checkpoints": ("bits-age", [39, 62, 63, 64, 65]),
            "OM.G09:portfolio-dependencies": ("bits-dependencies", [54, 55, 56]),
            "OM.G09:critical-chain-software": ("bits-critical-chain", [49, 50]),
            "OM.P15:escalation-return": ("bits-escalation", [13, 67, 68, 69]),
        }
        book = "OM.G08:TENDON-STANDING-ON-BITS-2022"
        self.assertIn("978-99957-44-17-5", self.read(book)["data"]["text"])
        index = (ROOT / "examples/standing-on-bits-pages.html").read_text(encoding="utf-8")
        groups = dict(re.findall(r'<dt id="([^"]+)">[^<]+</dt>\s*<dd>(.*?)</dd>', index, re.S))
        self.assertCountEqual(groups, [source for source, _ in sources.values()])
        for decision, (source, printed_pages) in sources.items():
            with self.subTest(decision=decision):
                address = "OM.G08:" + source
                self.assertIn("bibliography.md#" + address, self.read(decision)["data"]["text"])
                passage = self.read(address)["data"]["text"]
                self.assertIn("](#" + book + ")", passage)
                self.assertIn("standing-on-bits-pages.html#" + source, passage)
                links = re.findall(r'<a href="standingonbits\.pdf#page=(\d+)">(\d+)</a>', groups[source])
                self.assertEqual([(printed + 1, printed) for printed in printed_pages],
                                 [(int(sheet), int(label)) for sheet, label in links])

    def test_software_dependency_and_portfolio_questions_have_separate_readings(self):
        dependency = self.read("OM.G09:portfolio-dependencies")["data"]["text"]
        comparison = self.read("OM.G09:portfolio-capacity-and-value")["data"]["text"]
        self.assertIn("compatible test double", dependency)
        self.assertIn("verify the real service", dependency)
        self.assertNotIn("specialist-hours", dependency)
        self.assertIn("11 specialist-hours", comparison)
        self.assertIn("Count a shared sale once", comparison)
        self.assertIn("bibliography.md#OM.G08:bits-dependencies", comparison)

    def test_checkpoint_example_uses_the_empirical_percentile_of_each_elapsed_time(self):
        text = self.read("OM.G03:age-at-checkpoints")["data"]["text"]
        elapsed = []
        for row in text.splitlines():
            if row.startswith("| To exit from "):
                cells = row.strip("|").split("|")
                values = list(map(float, cells[1:-1]))
                rank = math.ceil(0.8 * len(values))
                self.assertEqual(float(cells[-1]), sorted(values)[rank - 1])
                elapsed.append(values)
        self.assertEqual(3, len(elapsed))
        self.assertEqual((7, 4), (mean(elapsed[-1]), median(elapsed[-1])))
        stage_times = [elapsed[0]]
        for earlier, later in zip(elapsed, elapsed[1:]):
            stage_times.append([end - start for start, end in zip(earlier, later)])
        self.assertEqual(5, sum(sorted(stage)[3] for stage in stage_times))
        self.assertEqual(8, sorted(elapsed[-1])[3])

    def test_topic_filtering_precedes_pagination_and_is_independent_of_kind(self):
        def ids(**filters):
            result = []; cursor = None
            while True:
                args = dict(query='work', limit=3, expected_snapshot=self.snapshot, **filters)
                if cursor: args['cursor'] = cursor
                response = self.call('search', **args)
                self.assertEqual('ok', response['status'])
                result.extend(row['id'] for row in response['data']['results'])
                cursor = response['data']['next_cursor']
                if cursor is None: return result
        all_ids = ids()
        metadata = {u['metadata']['id']:u['metadata'] for u in self.selection['units']}
        for topic in sorted({t for m in metadata.values() for t in m['topics']}):
            with self.subTest(topic=topic):
                self.assertEqual([uid for uid in all_ids if topic in metadata[uid]['topics']], ids(topic=topic))
                self.assertEqual([uid for uid in all_ids if topic in metadata[uid]['topics'] and metadata[uid]['kind']=='pattern'],
                                 ids(topic=topic, kind='pattern'))

    def test_all_published_bodies_read_in_full_without_rewriting_frontmatter_or_status(self):
        self.assertEqual(55, len(self.selection["units"]))
        self.assertEqual(55, len(self.manifest["units"]))
        self.assertEqual("authored_public_library_v1", self.manifest["content_identity"]["scope"])
        for unit in self.selection["units"]:
            meta = unit["metadata"]
            with self.subTest(id=meta["id"]):
                response = self.read(meta["id"])
                self.assertEqual("ok", response["status"], response)
                self.assertTrue(response["data"]["complete"])
                self.assertIsNone(response["data"]["next_offset"])
                self.assertEqual(self.original[meta["id"]], response["data"]["text"].encode("utf-8"))
                self.assertEqual(self.original[meta["id"]], (ROOT / unit["path"]).read_bytes())
                self.assertTrue(response["data"]["text"].startswith("---\n"))
                self.assertNotIn("validation_refs:", response["data"]["text"].split("---", 2)[1])
                self.assertIn("editorial_status: published", response["data"]["text"])
                self.assertIn("distribution: public", response["data"]["text"])
                self.assertEqual(("published", "public", []),
                                 (meta["editorial_status"], meta["distribution"], meta["validation_refs"]))
        self.assertNotIn("validation", self.call("get_corpus_status")["data"])

    def test_dora_subprofile_and_case_preserve_homonym_scrum_and_batch_rules(self):
        g18 = self.read("OM.G18")["data"]["text"]
        body = g18.split("---\n", 2)[2].lstrip()
        first_para = body.split("\n\n", 2)[1]
        self.assertIn("DevOps Research and Assessment", first_para)
        self.assertIn("2022/2554", first_para)
        for marker in ("Deployment Frequency (`DF`)", "Change Lead Time (`CLT`)",
                       "Failed Deployment Recovery Time (`FDRT`)", "Change Fail Rate (`CFR`)",
                       "Deployment Rework Rate (`DRR`)", "Flaky test rate",
                       "Only when a team explicitly works under Scrum",
                       "never assert that `PBI` is the unit of flow"):
            self.assertIn(marker, g18)
        c04 = self.read("OM.C04")["data"]["text"]
        self.assertIn("55/2 115/2 85 110 3/5 2/5 45", c04)
        self.assertIn("Handheld Scanner v2", c04)

    def test_published_materials_omit_editorial_review_labels(self):
        # Include source notes in frontmatter as well as the reader's prose.
        labels = (
            "received editorial review",
            "does not requalify that source",
            "checked independently during authoring",
            "qualified guide findings",
            "ai operations manager design proposal",
            "authored proposals based on",
        )
        for unit_id, original in self.original.items():
            with self.subTest(unit=unit_id):
                body = " ".join(original.decode("utf-8").casefold().split())
                self.assertEqual([], [label for label in labels if label in body])

    def test_result_patterns_and_causal_models_are_readable_from_the_question_guide(self):
        self.assertEqual([], self.selection["unavailable_entries"])
        for uid in ("OM.M01", "OM.M04", "OM.M07", "OM.M08", "OM.P03", "OM.P11"):
            with self.subTest(uid=uid):
                self.assertIn(f"[{uid}](", self.original["OM.G04"].decode())
                item = self.read(uid)["data"]
                self.assertEqual("model" if uid.startswith("OM.M") else "pattern", item["kind"])
                self.assertTrue(item["complete"])
        self.assertEqual("not_found", self.read("OM.UNKNOWN")["error"]["code"])

    def test_handoff_query_retrieves_the_handoff_method_and_related_complete_bodies(self):
        # This input is the authored P15 teaching example, not an observed enterprise incident.
        trial_input = ("A developer completes a component and posts a review link. "
                       "The named team confirms receipt but has not accepted the review. "
                       "The applicable handoff rule requires an accepted reviewer or an owned review queue.")
        self.assertIn("handoff", trial_input)
        result = self.call("search", query="handoff", kind="pattern", limit=5)
        self.assertEqual("ok", result["status"], result)
        self.assertIn("OM.P15", [r["id"] for r in result["data"]["results"]])
        handoff = self.read("OM.P15")
        example = self.read("OM.P15:constructed-example-a-review-request-with-no-accepted-owner")
        self.assertEqual("ok", example["status"])
        heading = "## Constructed example: a review request with no one responsible for the next action"
        self.assertIn(heading, handoff["data"]["text"])
        self.assertIn(heading, example["data"]["text"])
        self.assertIn("neither is established", example["data"]["text"])
        relations = next(u["relations"] for u in self.manifest["units"] if u["id"] == "OM.P15")
        self.assertEqual({"OM.P14", "OM.P16", "OM.P17"}, {r["target"] for r in relations})
        for relation in relations:
            self.assertTrue(all(relation[k] for k in ("condition", "result", "reuse_or_stop")))
            response = self.read(relation["target"])
            self.assertTrue(response["data"]["complete"])
            self.assertEqual(self.original[relation["target"]], response["data"]["text"].encode("utf-8"))
        # No diagnosis, handoff repair or organizational improvement is inferred.

    def test_p21_start_authority_disposition_and_g02_handoff_continuation_are_explicit(self):
        p21_entry = self.read("OM.P21:enter-only-for-the-unresolved-cross-case-question")
        self.assertEqual("ok", p21_entry["status"])
        self.assertIn("does not by itself confer authority to choose among competing starts", p21_entry["data"]["text"])
        self.assertIn("leaving the contested start open and protecting current support commitments", p21_entry["data"]["text"])

        p21_proc = self.read("OM.P21:procedure")
        self.assertEqual("ok", p21_proc["status"])
        self.assertIn("leave the contested start open and keep current support commitments protected", p21_proc["data"]["text"])

        p19_full = self.read("OM.P19")
        self.assertEqual("ok", p19_full["status"])
        self.assertTrue(p19_full["data"]["complete"])

        g02_full = self.read("OM.G02")
        self.assertEqual("ok", g02_full["status"])
        self.assertIn("OM.P15, Reconcile Handoffs and Recover Orphaned Work", g02_full["data"]["text"])
        related = g02_full["data"].get("related_methods", [])
        continuations = {row["request"]["arguments"]["section"]: row for row in related if row.get("kind") == "continuation"}
        self.assertEqual({"OM.P13", "OM.P15"}, set(continuations))
        self.assertIn("cross-team handoff delays", continuations["OM.P15"]["condition"])
        self.assertIn("do not open handoff reconciliation for a local classification question", continuations["OM.P15"]["reuse_or_stop"])

    def test_current_source_revision_and_metadata_mapping_are_explicit(self):
        self.assertEqual([{"id": "AOM.Library", "revision": REVISION}], self.selection["source_revisions"])
        self.assertEqual([{"id": "AOM.Library", "title": "Applied Operations Management Handbook for Knowledge Workers",
                           "version": "0.34.0", "language": "en"}], self.selection["publications"])
        for unit in self.selection["units"]:
            with self.subTest(id=unit["metadata"]["id"]):
                self.assertTrue(unit["path"].startswith("corpus/en/") or (unit["metadata"]["id"] == "OM.G08" and unit["path"] == "corpus/bibliography.md"))
                self.assertTrue(unit["metadata"]["topics"])
                self.assertTrue(set(unit["metadata"]["topics"]) <= {"work-requests", "flow-capacity", "commitments-forecasting", "handoffs-acceptance", "practice-capability", "service-portfolio", "library-use", "software-operations", "case-transaction"})
                self.assertTrue(all(s.startswith(("source:", "https://")) for s in unit["metadata"]["source_refs"]))
                metadata = unit["metadata"]
                self.assertEqual(metadata["kind"] == "pattern", "receiving_result" in metadata)
                self.assertEqual(17 if metadata["kind"] == "pattern" else 16, len(metadata))


@unittest.skipUnless(HAS_YAML, "Optional PyYAML authoring dependency is not installed")
class PublicSelectionPreparationTests(unittest.TestCase):
    def setUp(self):
        self.p12 = next(u for u in json.loads(SELECTION.read_text())["units"] if u["metadata"]["id"] == "OM.P15")
        self.raw = (ROOT / self.p12["path"]).read_bytes()

    def test_regeneration_is_byte_stable(self):
        generated = PREPARE.prepare_selection(ROOT, REVISION, all_units=True)
        self.assertEqual(SELECTION.read_bytes(), PREPARE.selection_bytes(generated))
        self.assertEqual(generated, PREPARE.prepare_selection(ROOT, REVISION, all_units=True))

    def test_explicit_subset_keeps_known_missing_and_unselected_distinct(self):
        selection = PREPARE.prepare_selection(ROOT, REVISION, ids=["OM.P15", "OM.P14", "OM.P17"])
        self.assertEqual(["OM.P14", "OM.P15", "OM.P17"], [u["metadata"]["id"] for u in selection["units"]])
        absent = {u["id"]: u for u in selection["unavailable_entries"]}
        self.assertEqual("unavailable", absent["OM.P02"]["status"])
        self.assertEqual("unavailable", absent["OM.P11"]["status"])
        self.assertEqual("guide", absent["OM.G04"]["kind"])

    def test_missing_selection_duplicate_ids_and_missing_body_are_rejected(self):
        for kwargs in ({}, {"all_units": True, "ids": ["OM.P15"]},
                       {"ids": ["OM.P15", "OM.P15"]}, {"ids": ["OM.P98"]}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                PREPARE.prepare_selection(ROOT, REVISION, **kwargs)

    def test_duplicate_yaml_keys_are_rejected_at_all_depths(self):
        mutations = [self.raw.replace(b"id: OM.P15", b"id: OM.P15\nid: OM.P15", 1),
                     self.raw.replace(b"  - type: continues_with", b"  - type: continues_with\n    type: continues_with", 1)]
        for raw in mutations:
            with self.subTest(raw=raw[:50]), self.assertRaisesRegex(ValueError, "Duplicate YAML key"):
                PREPARE.parse_metadata(raw)

    def test_legacy_public_frontmatter_normalizes_to_the_current_metadata(self):
        legacy = self.raw.replace(b"kind: pattern", b"kind: pattern\nvalidation_refs: []", 1)
        self.assertEqual(PREPARE.parse_metadata(self.raw), PREPARE.parse_metadata(legacy))

    def test_receiving_result_is_optional_but_only_patterns_can_supply_prose(self):
        old = b"".join(line for line in self.raw.splitlines(keepends=True)
                       if not line.startswith(b"receiving_result:"))
        self.assertNotIn("receiving_result", PREPARE.parse_metadata(old))
        for row in (b"receiving_result: ''", b"receiving_result: [a, b]"):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "receiving result"):
                PREPARE.parse_metadata(old.replace(b"kind: pattern", b"kind: pattern\n" + row, 1))
        with self.assertRaisesRegex(ValueError, "receiving result"):
            PREPARE.parse_metadata(self.raw.replace(b"kind: pattern", b"kind: guide", 1))

    def test_unsupported_fields_and_status_claims_are_rejected(self):
        mutations = [self.raw.replace(b"kind: pattern", b"kind: pattern\nunknown: discarded", 1),
                     self.raw.replace(b"editorial_status: published", b"editorial_status: draft", 1),
                     self.raw.replace(b"editorial_status: published", b"editorial_status: reviewed", 1),
                     self.raw.replace(b"editorial_status: published", b"editorial_status: validated", 1),
                     self.raw.replace(b"distribution: public", b"distribution: approved_for_distribution", 1),
                     self.raw.replace(b"kind: pattern", b"kind: pattern\nvalidation_refs: [unperformed-eval]", 1),
                     self.raw.replace(b"  - type: continues_with", b"  - type: continues_with\n    unknown: discarded", 1)]
        for raw in mutations:
            with self.subTest(raw=raw[:50]), self.assertRaises(ValueError):
                PREPARE.parse_metadata(raw)

    def test_safe_loader_rejects_executable_yaml_tags(self):
        raw = self.raw.replace(b"id: OM.P15", b"id: !!python/object/apply:os.getcwd []", 1)
        with self.assertRaisesRegex(ValueError, "Unsupported or malformed YAML"):
            PREPARE.parse_metadata(raw)

    def test_cli_requires_explicit_selection_and_cannot_overwrite_a_body(self):
        command = [sys.executable, "-B", str(ROOT / "scripts/prepare_public_selection.py"),
                   "--source-root", str(ROOT), "--source-revision", REVISION,
                   "--output", str(ROOT / self.p12["path"])]
        self.assertEqual(2, subprocess.run(command, capture_output=True).returncode)
        rejected = subprocess.run(command + ["--ids", "OM.P15"], capture_output=True)
        self.assertEqual(1, rejected.returncode)
        self.assertEqual(self.raw, (ROOT / self.p12["path"]).read_bytes())
