"""Published library texts: delivery checks, not agent or practitioner evaluation."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from aom.build import build
from aom.library import Library
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]
SELECTION = ROOT / "selections/public.json"
REVISION = "aom-0.6.0-library-release"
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

    def test_all_34_bodies_read_in_full_without_rewriting_frontmatter_or_status(self):
        self.assertEqual(34, len(self.selection["units"]))
        self.assertEqual(34, len(self.manifest["units"]))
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
                self.assertIn("editorial_status: published", response["data"]["text"])
                self.assertIn("distribution: public", response["data"]["text"])
                self.assertEqual(("published", "public", []),
                                 (meta["editorial_status"], meta["distribution"], meta["validation_refs"]))
        self.assertEqual({"scope": "Application of methods to operational tasks.",
                          "status": "passed", "evidence_refs": []},
                         self.call("get_corpus_status")["data"]["validation"])

    def test_planned_body_is_unavailable_while_unknown_id_is_not_found(self):
        absent = {u["id"]: u for u in self.selection["unavailable_entries"]}
        self.assertEqual(8, len(absent))
        self.assertEqual("planned", absent["OM.P08"]["status"])
        self.assertEqual("pattern", absent["OM.P08"]["kind"])
        self.assertNotIn("OM.P08", self.original)
        self.assertEqual("unavailable", self.read("OM.P08")["error"]["code"])
        self.assertEqual("not_found", self.read("OM.UNKNOWN")["error"]["code"])

    def test_handoff_query_retrieves_p12_and_related_complete_bodies(self):
        # This input is the authored P12 teaching example, not an observed enterprise incident.
        trial_input = ("A developer completes a component and posts a review link. "
                       "The named team confirms receipt but has not accepted the review. "
                       "The applicable handoff rule requires an accepted reviewer or an owned review queue.")
        self.assertIn("handoff", trial_input)
        result = self.call("search", query="handoff", kind="pattern", limit=5)
        self.assertEqual("ok", result["status"], result)
        self.assertIn("OM.P12", [r["id"] for r in result["data"]["results"]])
        p12 = self.read("OM.P12")
        self.assertIn("## Constructed example: a review request with no accepted owner", p12["data"]["text"])
        self.assertIn("neither is established", p12["data"]["text"])
        relations = next(u["relations"] for u in self.manifest["units"] if u["id"] == "OM.P12")
        self.assertEqual({"OM.P11", "OM.P15"}, {r["target"] for r in relations})
        for relation in relations:
            self.assertTrue(all(relation[k] for k in ("condition", "result", "reuse_or_stop")))
            response = self.read(relation["target"])
            self.assertTrue(response["data"]["complete"])
            self.assertEqual(self.original[relation["target"]], response["data"]["text"].encode("utf-8"))
        # No diagnosis, handoff repair or organizational improvement is inferred.

    def test_current_source_revision_and_metadata_mapping_are_explicit(self):
        self.assertEqual([{"id": "AOM.Library", "revision": REVISION}], self.selection["source_revisions"])
        self.assertEqual([{"id": "AOM.Library", "title": "AI Operations Manager",
                           "version": "0.6.0", "language": "en"}], self.selection["publications"])
        for unit in self.selection["units"]:
            with self.subTest(id=unit["metadata"]["id"]):
                self.assertTrue(unit["path"].startswith("corpus/en/"))
                self.assertEqual(["operations"], unit["metadata"]["topics"])
                self.assertTrue(all(s.startswith(("source:", "https://")) for s in unit["metadata"]["source_refs"]))
                self.assertEqual(16, len(unit["metadata"]))


@unittest.skipUnless(HAS_YAML, "Optional PyYAML authoring dependency is not installed")
class PublicSelectionPreparationTests(unittest.TestCase):
    def setUp(self):
        self.p12 = next(u for u in json.loads(SELECTION.read_text())["units"] if u["metadata"]["id"] == "OM.P12")
        self.raw = (ROOT / self.p12["path"]).read_bytes()

    def test_regeneration_is_byte_stable(self):
        generated = PREPARE.prepare_selection(ROOT, REVISION, all_units=True)
        self.assertEqual(SELECTION.read_bytes(), PREPARE.selection_bytes(generated))
        self.assertEqual(generated, PREPARE.prepare_selection(ROOT, REVISION, all_units=True))

    def test_explicit_subset_keeps_known_missing_and_unselected_distinct(self):
        selection = PREPARE.prepare_selection(ROOT, REVISION, ids=["OM.P12", "OM.P11", "OM.P15"])
        self.assertEqual(["OM.P11", "OM.P12", "OM.P15"], [u["metadata"]["id"] for u in selection["units"]])
        absent = {u["id"]: u for u in selection["unavailable_entries"]}
        self.assertEqual("unavailable", absent["OM.P13"]["status"])
        self.assertEqual("planned", absent["OM.P08"]["status"])
        self.assertEqual("guide", absent["OM.G04"]["kind"])

    def test_missing_selection_duplicate_ids_and_missing_body_are_rejected(self):
        for kwargs in ({}, {"all_units": True, "ids": ["OM.P12"]},
                       {"ids": ["OM.P12", "OM.P12"]}, {"ids": ["OM.P08"]}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                PREPARE.prepare_selection(ROOT, REVISION, **kwargs)

    def test_duplicate_yaml_keys_are_rejected_at_all_depths(self):
        mutations = [self.raw.replace(b"id: OM.P12", b"id: OM.P12\nid: OM.P12", 1),
                     self.raw.replace(b"  - type: continues_with", b"  - type: continues_with\n    type: continues_with", 1)]
        for raw in mutations:
            with self.subTest(raw=raw[:50]), self.assertRaisesRegex(ValueError, "Duplicate YAML key"):
                PREPARE.parse_metadata(raw)

    def test_unsupported_fields_and_status_claims_are_rejected(self):
        mutations = [self.raw.replace(b"kind: pattern", b"kind: pattern\nunknown: discarded", 1),
                     self.raw.replace(b"editorial_status: published", b"editorial_status: draft", 1),
                     self.raw.replace(b"editorial_status: published", b"editorial_status: reviewed", 1),
                     self.raw.replace(b"editorial_status: published", b"editorial_status: validated", 1),
                     self.raw.replace(b"distribution: public", b"distribution: approved_for_distribution", 1),
                     self.raw.replace(b"validation_refs: []", b"validation_refs: [unperformed-eval]", 1),
                     self.raw.replace(b"  - type: continues_with", b"  - type: continues_with\n    unknown: discarded", 1)]
        for raw in mutations:
            with self.subTest(raw=raw[:50]), self.assertRaises(ValueError):
                PREPARE.parse_metadata(raw)

    def test_safe_loader_rejects_executable_yaml_tags(self):
        raw = self.raw.replace(b"id: OM.P12", b"id: !!python/object/apply:os.getcwd []", 1)
        with self.assertRaisesRegex(ValueError, "Unsupported or malformed YAML"):
            PREPARE.parse_metadata(raw)

    def test_cli_requires_explicit_selection_and_cannot_overwrite_a_body(self):
        command = [sys.executable, "-B", str(ROOT / "scripts/prepare_public_selection.py"),
                   "--source-root", str(ROOT), "--source-revision", REVISION,
                   "--output", str(ROOT / self.p12["path"])]
        self.assertEqual(2, subprocess.run(command, capture_output=True).returncode)
        rejected = subprocess.run(command + ["--ids", "OM.P12"], capture_output=True)
        self.assertEqual(1, rejected.returncode)
        self.assertEqual(self.raw, (ROOT / self.p12["path"]).read_bytes())
