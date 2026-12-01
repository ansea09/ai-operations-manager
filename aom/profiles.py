"""Explicit source admission adapters; never imported by the serving reader.

JSON sidecars select exact UTF-8 Markdown bodies. The public-library
adapter verifies pinned body and licensing-file bytes; this does not publish
anything, admit a hosted service or establish method validation.
"""
from __future__ import annotations
from pathlib import Path
import re
from .common import canonical_bytes, sha256_bytes
from .navigation import parse_sections
from .diagnostic import INDEX_RULES, LEGACY_INDEX_RULES
from .snapshot import (SELECTION_VERSION, AUTHORED_SELECTION_VERSION,
    PUBLIC_SELECTION_VERSION, PUBLIC_SCOPES,
    _fail, _text, _relative_file, _publication, _metadata, _unavailable_entries,
    _relation_endpoints, _license_files, HASH)


def _admit_metadata(row, publication_ids, scope):
    _metadata(row, publication_ids, scope)
    if scope == "synthetic_i1":
        if not re.fullmatch(r"FIX\.[A-Za-z0-9._-]+", row["id"]):
            _fail("I1 accepts only synthetic FIX identifiers.")
        if row["editorial_status"] != "draft" or row["source_refs"] != ["fixture:original-synthetic-text"] or row["validation_refs"] != []:
            _fail("I1 metadata must match the synthetic fixture profile.")
        if re.search(r"[\u0400-\u04ff]", canonical_bytes(row).decode("utf-8")):
            _fail("Fixture metadata violates the English text profile.")
        if any(not r["target"].startswith("FIX.") for r in row["relations"]):
            _fail("I1 relation targets must be synthetic FIX identifiers.")


def selection_identity(selection, source_root: Path):
    fields = {"format_version", "scope", "publications", "source_revisions", "units"}
    if not isinstance(selection, dict):
        _fail("Selection shape is invalid.")
    scope = selection.get("scope")
    if scope in PUBLIC_SCOPES:
        fields.update({"unavailable_entries", "license_files"})
        expected_version = PUBLIC_SELECTION_VERSION
    elif scope == "authored_internal_v1":
        fields.add("unavailable_entries")
        expected_version = AUTHORED_SELECTION_VERSION
    elif scope == "synthetic_i1":
        expected_version = SELECTION_VERSION
    else:
        _fail("Unsupported source admission profile.")
    if set(selection) != fields or selection["format_version"] != expected_version:
        _fail("Selection shape or version is invalid.")
    if scope in PUBLIC_SCOPES:
        _license_files(selection["license_files"])
        for reference in selection["license_files"]:
            raw = _relative_file(source_root, reference["path"]).read_bytes()
            if sha256_bytes(raw) != reference["sha256"]:
                _fail("Public source licensing or attribution file changed after selection.")
    pubs = selection["publications"]
    if not isinstance(pubs, list) or not pubs:
        _fail("At least one publication is required.")
    for p in pubs:
        _publication(p)
    pub_ids = {p["id"] for p in pubs}
    if len(pub_ids) != len(pubs):
        _fail("Duplicate publication identifier.")
    revisions = selection["source_revisions"]
    if not isinstance(revisions, list) or not revisions:
        _fail("Source revision records are required.")
    for revision in revisions:
        if not isinstance(revision, dict) or set(revision) != {"id", "revision"} or not all(_text(v) for v in revision.values()):
            _fail("Source revision shape is invalid.")
    if len({x["id"] for x in revisions}) != len(revisions):
        _fail("Duplicate source revision identifier.")
    if not isinstance(selection["units"], list) or not selection["units"]:
        _fail("An empty selection is not a usable snapshot.")
    entries, bodies, ids, paths = [], {}, set(), set()
    for selected in selection["units"]:
        selected_fields = {"path", "metadata"} | ({"expected_body_sha256"} if scope in PUBLIC_SCOPES else set())
        if not isinstance(selected, dict) or set(selected) != selected_fields:
            _fail("Selected entry shape is invalid.")
        meta, relative = selected["metadata"], selected["path"]
        _admit_metadata(meta, pub_ids, scope)
        bibliography = scope in PUBLIC_SCOPES and relative == "corpus/bibliography.md" and meta["id"] == "OM.G08"
        path = _relative_file(source_root, relative, None if bibliography else ("corpus", "en"))
        if path.suffix != ".md":
            _fail("Only Markdown bodies are supported by this adapter.")
        if meta["id"] in ids or relative in paths:
            _fail("Duplicate unit identifier or source path.")
        ids.add(meta["id"]); paths.add(relative)
        raw = path.read_bytes()
        if scope in PUBLIC_SCOPES:
            expected = selected["expected_body_sha256"]
            if not isinstance(expected, str) or HASH.fullmatch(expected) is None or sha256_bytes(raw) != expected:
                _fail("Public source body changed after the reviewed selection.")
        body = raw.decode("utf-8")
        if not body.strip() or "\x00" in body:
            _fail("Selected body is empty or contains a null character.")
        if scope == "synthetic_i1" and re.search(r"[\u0400-\u04ff]", body):
            _fail("Fixture body violates the English text profile.")
        parse_sections(body, meta["id"])
        bodies[meta["id"]] = raw
        entries.append({"id": meta["id"], "path": relative, "metadata": meta,
                        "metadata_sha256": sha256_bytes(canonical_bytes(meta)),
                        "canonical_text_sha256": sha256_bytes(raw)})
    unavailable = selection.get("unavailable_entries", [])
    _unavailable_entries(unavailable, ids)
    _relation_endpoints(entries, unavailable)
    has_routes = any(s['id'] == uid + ':diagnostic-routes'
                     for uid, raw in bodies.items() for s in parse_sections(raw.decode('utf-8'), uid))
    identity = {"canonicalization_rule": "aom-content-json-v1", "schema_version": expected_version,
                "scope": scope, "index_rules_version": INDEX_RULES if has_routes else LEGACY_INDEX_RULES,
                "delivery_rules_version": "aom-exact-codepoints-v1",
                "publications": sorted(pubs, key=lambda p: p["id"]),
                "source_revisions": sorted(revisions, key=lambda p: p["id"]),
                "admitted_entries": sorted(entries, key=lambda e: (e["id"], e["path"]))}
    if scope == "authored_internal_v1" or scope in PUBLIC_SCOPES:
        identity["unavailable_entries"] = sorted(unavailable, key=lambda e: e["id"])
    if scope in PUBLIC_SCOPES:
        identity["license_files"] = [dict(row) for row in sorted(selection["license_files"], key=lambda row: row["path"])]
    return identity, bodies
