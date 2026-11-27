"""Behavioral tests for the real synthetic-input builder and verifier."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from aom.build import build, verify_snapshot, RELATION_KINDS
from aom.common import AOMError, canonical_bytes, sha256_bytes

ROOT = Path(__file__).resolve().parents[1]


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source"
        shutil.copytree(ROOT / "examples/i1/s1", self.source)
        self.store = self.root / "store"

    def selection(self):
        return json.loads((self.source / "selection.json").read_text())

    def save(self, selected):
        (self.source / "selection.json").write_text(json.dumps(selected, ensure_ascii=False))

    def candidate(self):
        return build(self.source, Path("selection.json"), self.store)

    def assert_build_rejected(self):
        with self.assertRaises(AOMError):
            self.candidate()
        self.assertFalse((self.store / "current.json").exists())

    def test_real_build_is_reproducible_across_source_and_store_locations(self):
        first = self.candidate()
        other = self.root / "other-source"
        shutil.copytree(self.source, other)
        second = build(other, other / "selection.json", self.root / "other-store")
        self.assertEqual(first["snapshot"], second["snapshot"])
        self.assertEqual(first["content_identity"], second["content_identity"])
        self.assertEqual(first["artifacts"], second["artifacts"])
        self.assertFalse((self.store / "current.json").exists())
        self.assertEqual(first, verify_snapshot(self.store / "snapshots" / first["snapshot"]))

    def test_reordering_selected_units_does_not_change_identity(self):
        first = self.candidate()
        selection = self.selection(); selection["units"].reverse(); self.save(selection)
        self.assertEqual(first, self.candidate())

    def test_body_and_semantic_metadata_each_change_snapshot(self):
        first = self.candidate()
        body = self.source / "corpus/en/FIX.P01.md"
        body.write_bytes(body.read_bytes() + b"Changed condition.\n")
        second = self.candidate()
        selection = self.selection()
        selection["units"][0]["metadata"]["applicability"] += " New fixture condition."
        self.save(selection)
        third = self.candidate()
        self.assertEqual(3, len({x["snapshot"] for x in (first, second, third)}))

    def test_exact_bytes_preserve_crlf_and_unicode(self):
        body = self.source / "corpus/en/FIX.P01.md"
        raw = body.read_bytes().replace(b"\n", b"\r\n")
        body.write_bytes(raw)
        manifest = self.candidate()
        actual = (self.store / "snapshots" / manifest["snapshot"] / "content/FIX.P01.md").read_bytes()
        self.assertEqual(raw, actual)
        self.assertIn("🚀".encode(), actual)

    def test_duplicate_id_or_path_is_rejected(self):
        original = self.selection()
        for field in ["id", "path"]:
            selected = deepcopy(original)
            if field == "id":
                selected["units"][1]["metadata"]["id"] = selected["units"][0]["metadata"]["id"]
            else:
                selected["units"][1]["path"] = selected["units"][0]["path"]
            self.save(selected)
            self.assert_build_rejected()

    def test_unselected_files_are_not_packaged(self):
        (self.source / "corpus/en/unselected.md").write_text("EXCLUDED_MARKER")
        manifest = self.candidate()
        files = self.store / "snapshots" / manifest["snapshot"]
        self.assertTrue(all(b"EXCLUDED_MARKER" not in p.read_bytes() for p in files.rglob("*") if p.is_file()))

    def test_traversal_and_non_corpus_paths_are_rejected(self):
        original = self.selection()
        for path in ["../secret.md", "research/private.md", "/tmp/secret.md", "corpus/en/../private.md"]:
            selected = deepcopy(original); selected["units"][0]["path"] = path; self.save(selected)
            self.assert_build_rejected()

    def test_symlink_source_or_store_is_rejected(self):
        body = self.source / "corpus/en/FIX.P01.md"
        external = self.root / "external.md"; external.write_bytes(body.read_bytes())
        body.unlink(); body.symlink_to(external)
        self.assert_build_rejected()
        body.unlink(); body.write_bytes(external.read_bytes())
        real_store = self.root / "real-store"; real_store.mkdir(); self.store.symlink_to(real_store, target_is_directory=True)
        self.assert_build_rejected()

    def test_non_fixture_corpus_and_forged_admission_are_rejected(self):
        original = self.selection()
        for key, value in [("id", "OM.P01"), ("distribution", "approved_for_distribution"), ("validation_refs", ["passed"]), ("language", "ru")]:
            selected = deepcopy(original); selected["units"][0]["metadata"][key] = value; self.save(selected)
            self.assert_build_rejected()

    def test_non_utf8_and_empty_body_are_rejected(self):
        body = self.source / "corpus/en/FIX.P01.md"
        for raw in [b"\xff", b"\n\t"]:
            body.write_bytes(raw); self.assert_build_rejected()

    def test_index_failure_does_not_replace_existing_snapshot_or_pointer(self):
        first = self.candidate()
        (self.store / "current.json").write_text('{"unchanged":"pointer"}')
        before = (self.store / "current.json").read_bytes()
        body = self.source / "corpus/en/FIX.P01.md"; body.write_bytes(body.read_bytes() + b"new\n")
        with patch("aom.build._index", side_effect=OSError("injected build failure")):
            self.assert_build_rejected_with_pointer(before)
        self.assertEqual([first["snapshot"]], sorted(p.name for p in (self.store / "snapshots").iterdir()))

    def assert_build_rejected_with_pointer(self, before):
        with self.assertRaises(AOMError):
            self.candidate()
        self.assertEqual(before, (self.store / "current.json").read_bytes())

    def test_index_corruption_is_unavailable_but_canonical_reads_can_be_verified(self):
        manifest = self.candidate(); folder = self.store / "snapshots" / manifest["snapshot"]
        (folder / "index.sqlite").write_bytes(b"corrupt")
        with self.assertRaises(AOMError) as caught:
            verify_snapshot(folder)
        self.assertEqual("unavailable", caught.exception.code)
        self.assertEqual(manifest, verify_snapshot(folder, check_index=False))
        (folder / "index.sqlite").unlink()
        self.assertEqual(manifest, verify_snapshot(folder, check_index=False))

    def test_corrupted_existing_snapshot_is_not_overwritten(self):
        manifest = self.candidate(); folder = self.store / "snapshots" / manifest["snapshot"]
        (folder / "content/FIX.P01.md").write_bytes(b"damaged")
        with self.assertRaises(AOMError):
            self.candidate()
        self.assertEqual(b"damaged", (folder / "content/FIX.P01.md").read_bytes())

    def test_manifest_views_and_unexpected_files_cannot_bypass_identity(self):
        manifest = self.candidate(); folder = self.store / "snapshots" / manifest["snapshot"]
        bad = deepcopy(manifest); bad["units"][0]["title"] = "Unhashed edit"
        (folder / "manifest.json").write_bytes(canonical_bytes(bad))
        with self.assertRaises(AOMError):
            verify_snapshot(folder)
        (folder / "manifest.json").write_bytes(canonical_bytes(manifest))
        (folder / "unexpected.txt").write_text("unselected")
        with self.assertRaises(AOMError):
            verify_snapshot(folder)

    def test_relation_endpoints_are_checked(self):
        selected = self.selection()
        selected["units"][0]["metadata"]["relations"][0]["target"] = "FIX.C01"
        self.save(selected); self.assert_build_rejected()

    def test_endpoint_rules_match_existing_authored_vocabulary(self):
        rules = json.loads((ROOT / "corpus/contracts/relation-types.json").read_text())["types"]
        expected = {k: (set(v["source_kinds"]), set(v["target_kinds"])) for k, v in rules.items()}
        self.assertEqual(expected, RELATION_KINDS)


if __name__ == "__main__":
    unittest.main()
