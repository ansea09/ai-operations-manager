#!/usr/bin/env python3
"""Prepare an explicit internal selection; never rewrite or publish its sources.

PyYAML is an optional authoring dependency. Building/reading the checked-in JSON
selection uses the standard-library core and does not import this module.
"""
from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from aom.common import AOMError
from aom.constraints import valid_receiving_result, valid_topic
from aom.diagnostic import without_receiving_result
from aom.profiles import selection_identity
from aom.snapshot import KINDS

PUBLICATION = {"id": "AOM.Internal", "title": "AI Operations Manager Internal Draft Library",
               "version": "0.12", "language": "en"}
REQUIRED_FIELDS = {"id", "kind", "title", "version", "language", "editorial_status",
                   "distribution", "intended_use", "applicability", "source_refs",
                   "validation_refs", "relations"}


def fail(message):
    raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and "\x00" not in value


def _loader():
    try:
        import yaml
    except ImportError as exc:
        raise ValueError("Install requirements-authoring.txt in an authoring environment to prepare YAML inputs.") from exc

    class UniqueSafeLoader(yaml.SafeLoader):
        pass

    def unique_mapping(loader, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                fail("YAML merge keys are unsupported; write explicit metadata.")
            key = loader.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                fail("YAML metadata keys must be strings.")
            if key in result:
                fail(f"Duplicate YAML key: {key}")
            result[key] = loader.construct_object(value_node, deep=deep)
        return result

    UniqueSafeLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)
    return yaml, UniqueSafeLoader


def parse_metadata(raw, *, public=False):
    """Parse only frontmatter; raw bytes remain the builder's canonical body."""
    body = raw.decode("utf-8")
    lines = body.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        fail("A selected Markdown file requires YAML frontmatter.")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        fail("YAML frontmatter has no closing delimiter.")
    yaml, loader = _loader()
    try:
        meta = yaml.load("".join(lines[1:end]), Loader=loader)
        if isinstance(meta, dict) and "receiving_result" in meta:
            projected = without_receiving_result("".join(lines[:end + 1]))
            remaining = yaml.load("".join(projected.splitlines(keepends=True)[1:-1]), Loader=loader)
            if remaining != {k: v for k, v in meta.items() if k != "receiving_result"}:
                fail("Write receiving_result as a separate top-level YAML scalar.")
    except yaml.YAMLError as exc:
        raise ValueError("Unsupported or malformed YAML frontmatter.") from exc
    if public and isinstance(meta, dict):
        # Older editions wrote an empty reference list into the reader's canonical text.
        # Normalize both representations to the same admission metadata.
        meta.setdefault("validation_refs", [])
    required = REQUIRED_FIELDS | ({"author", "license", "license_url"} if public else set())
    optional = {"updated", "topics", "receiving_result"}
    if not isinstance(meta, dict) or not required <= set(meta) or set(meta) - required - optional:
        fail("Unsupported or missing authored metadata field.")
    if "receiving_result" in meta and not valid_receiving_result(meta["kind"], meta["receiving_result"]):
        fail("A receiving result must be a non-empty paragraph on a pattern.")
    for key in required - {"applicability", "source_refs", "validation_refs", "relations"}:
        if not text(meta[key]):
            fail(f"Authored metadata requires a non-empty string: {key}")
    if not meta["id"].startswith("OM.") or meta["kind"] not in KINDS:
        fail("Only known English OM unit kinds are supported.")
    if (meta["language"], meta["editorial_status"], meta["distribution"], meta["validation_refs"]) != (
            "en", "published" if public else "draft", "public" if public else "internal_only", []):
        fail("Unsupported language, editorial status, distribution or evidence references for this profile.")
    if public and (meta["author"], meta["license"], meta["license_url"]) != (
            "Anna Lubenchenko", "CC-BY-4.0", "https://creativecommons.org/licenses/by/4.0/"):
        fail("Public-library attribution or license is unsupported.")
    if "updated" in meta and not (type(meta["updated"]) is date or text(meta["updated"])):
        fail("The preserved updated field must be a date or a non-empty string.")
    if not isinstance(meta["applicability"], list) or not meta["applicability"] or not all(text(x) for x in meta["applicability"]):
        fail("Applicability must be a non-empty list of strings.")
    if "topics" in meta and (not isinstance(meta["topics"], list) or not meta["topics"]
            or not all(valid_topic(value) for value in meta["topics"])
            or len(set(meta["topics"])) != len(meta["topics"])):
        fail("Authored topics must be unique non-empty strings within the shared bound.")
    refs = meta["source_refs"]
    if not isinstance(refs, list) or not refs:
        fail("Source references must be a non-empty list.")
    ids = set()
    for ref in refs:
        if (not isinstance(ref, dict) or "id" not in ref or set(ref) - {"id", "description", "url"}
                or not all(text(v) for v in ref.values()) or ref["id"] in ids):
            fail("Unsupported or duplicate source-reference metadata.")
        ids.add(ref["id"])
    if not isinstance(meta["relations"], list):
        fail("Relations must be a list.")
    for relation in meta["relations"]:
        if (not isinstance(relation, dict) or not {"type", "target", "note"} <= set(relation)
                or set(relation) - {"type", "target", "note", "condition", "result", "reuse_or_stop"}
                or not all(text(v) for v in relation.values())):
            fail("Unsupported relation metadata.")
    return meta


def mapped_metadata(meta):
    mapped = {"id": meta["id"], "kind": meta["kind"], "title": meta["title"],
            "publication": PUBLICATION["id"], "unit_version": meta["version"],
            "language": meta["language"], "editorial_status": meta["editorial_status"],
            "distribution": meta["distribution"], "intended_use": meta["intended_use"],
            "applicability": "\n".join(meta["applicability"]), "topics": list(meta.get("topics", ["operations"])),
            "source_refs": [ref.get("url", "source:" + ref["id"]) for ref in meta["source_refs"]],
            "validation_refs": list(meta["validation_refs"]),
            "relations": [{("relation_type" if k == "type" else k): v for k, v in r.items()}
                          for r in meta["relations"]]}
    if "receiving_result" in meta:
        mapped["receiving_result"] = meta["receiving_result"]
    return mapped


def _safe_file(source_root, relative):
    current = source_root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            fail("Symbolic links are not accepted in authored inputs.")
    if not current.is_file() or not current.resolve().is_relative_to(source_root):
        fail("An authored input is not a regular file within the source root.")
    return current


def prepare_selection(source_root, source_revision, *, ids=None, all_units=False):
    if not text(source_revision):
        fail("A non-empty source revision is required.")
    if bool(ids) == bool(all_units):
        fail("Choose explicit --ids or --all, but not both.")
    if ids is not None and (not all(text(i) for i in ids) or len(set(ids)) != len(ids)):
        fail("Selected IDs must be unique non-empty strings.")
    source_root = Path(source_root).resolve()
    corpus = source_root / "corpus/en"
    for part in (source_root / "corpus", corpus):
        if part.is_symlink() or not part.is_dir():
            fail("The authored corpus must be a real corpus/en directory.")
    catalog = {}
    # This traversal is confined to corpus/en and never follows a directory link.
    for directory, dirs, names in os.walk(corpus, followlinks=False):
        for name in dirs:
            if (Path(directory) / name).is_symlink():
                fail("Symbolic links are not accepted in authored inputs.")
        for name in sorted(names):
            if not name.endswith(".md"):
                continue
            relative = (Path(directory) / name).relative_to(source_root)
            path = _safe_file(source_root, relative)
            meta = parse_metadata(path.read_bytes())
            if meta["id"] in catalog:
                fail("Duplicate authored unit identifier.")
            catalog[meta["id"]] = {"path": relative.as_posix(), "metadata": mapped_metadata(meta)}
    if not catalog:
        fail("No authored units are available.")
    selected_ids = set(catalog) if all_units else set(ids)
    if selected_ids - set(catalog):
        fail("A selected ID has no canonical body in corpus/en.")
    register_path = _safe_file(source_root, Path("evaluations/release-coverage.json"))
    registry = json.loads(register_path.read_text(encoding="utf-8"))["required_units"]
    known = {uid: unit["metadata"]["kind"] for uid, unit in catalog.items()}
    registered = set()
    for item in registry:
        if (not isinstance(item, dict) or set(item) != {"id", "kind", "materialization"}
                or not text(item["id"]) or item["kind"] not in KINDS
                or item["materialization"] not in {"planned", "available"} or item["id"] in registered):
            fail("Unsupported or duplicate required-unit registry entry.")
        registered.add(item["id"])
        if item["id"] in known and known[item["id"]] != item["kind"]:
            fail("The required-unit registry and authored body disagree on kind.")
        known[item["id"]] = item["kind"]
    unavailable = [{"id": uid, "kind": known[uid],
                    "status": "unavailable" if uid in catalog else "planned",
                    "reason": ("Canonical body exists but is outside this explicit selection." if uid in catalog
                               else "Required unit is planned; no canonical body is present in corpus/en.")}
                   for uid in sorted(set(known) - selected_ids)]
    result = {"format_version": "aom-internal-selection-v1", "scope": "authored_internal_v1",
              "publications": [dict(PUBLICATION)],
              "source_revisions": [{"id": "AOM.Internal", "revision": source_revision}],
              "units": [catalog[uid] for uid in sorted(selected_ids)],
              "unavailable_entries": unavailable}
    selection_identity(result, source_root)
    return result


def selection_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--source-revision", required=True)
    parser.add_argument("--output", type=Path, required=True)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--ids", nargs="+")
    selection.add_argument("--all", action="store_true", dest="all_units")
    args = parser.parse_args(argv)
    temporary = None
    try:
        result = prepare_selection(args.source_root, args.source_revision, ids=args.ids, all_units=args.all_units)
        output = args.output.absolute()
        corpus = args.source_root.resolve() / "corpus/en"
        if output.is_symlink() or output.resolve().is_relative_to(corpus):
            fail("Selection output must not replace a canonical corpus file or symbolic link.")
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".selection-", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(selection_bytes(result))
        os.replace(temporary, output)
        temporary = None
        print(json.dumps({"status": "prepared_internal_selection", "units": len(result["units"]),
                          "unavailable_entries": len(result["unavailable_entries"]),
                          "public_admission": False}))
        return 0
    except (AOMError, OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}), file=sys.stderr)
        return 1
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
