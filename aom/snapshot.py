"""Neutral, versioned delivery contract for immutable local snapshots.

This module checks the consistency of synthetic I1, internal English and licensed
public snapshots, including archived public previews. Source adapters handle
editorial admission. The serving policy determines which edition can be served.
"""
from __future__ import annotations
from contextlib import closing
import json
from pathlib import Path, PurePosixPath
import re
import sqlite3
from urllib.parse import quote
from .common import AOMError, canonical_bytes, sha256_bytes
from .constraints import valid_identifier, valid_receiving_result, valid_topic
from .navigation import parse_sections, prose_start
from .diagnostic import INDEX_RULES, LEGACY_INDEX_RULES, search_text, validate_routes
from .situations import fit_digest

SELECTION_VERSION = "aom-i1-selection-v1"
SNAPSHOT_VERSION = "aom-i1-snapshot-v1"
AUTHORED_SELECTION_VERSION = "aom-internal-selection-v1"
AUTHORED_SNAPSHOT_VERSION = "aom-snapshot-v2"
PUBLIC_SELECTION_VERSION = "aom-public-selection-v1"
PUBLIC_SNAPSHOT_VERSION = "aom-snapshot-v3"
PUBLIC_SCOPE = "authored_public_library_v1"
LEGACY_PUBLIC_SCOPE = "authored_public_preview_v1"
PUBLIC_SCOPES = frozenset({PUBLIC_SCOPE, LEGACY_PUBLIC_SCOPE})
PUBLIC_LICENSE_PATHS = frozenset({"LICENSE", "LICENSING.md", "THIRD_PARTY_NOTICES.md",
                                "LICENSES/MIT.txt", "LICENSES/CC-BY-4.0.txt",
                                "LICENSES/MCP-Python-SDK-MIT.txt",
                                "corpus/bibliography.md"})
SUPPORTED_ENVELOPES = {
    ("synthetic_i1", SELECTION_VERSION): SNAPSHOT_VERSION,
    ("authored_internal_v1", AUTHORED_SELECTION_VERSION): AUTHORED_SNAPSHOT_VERSION,
    (PUBLIC_SCOPE, PUBLIC_SELECTION_VERSION): PUBLIC_SNAPSHOT_VERSION,
    (LEGACY_PUBLIC_SCOPE, PUBLIC_SELECTION_VERSION): PUBLIC_SNAPSHOT_VERSION,
}
HASH = re.compile(r"[0-9a-f]{64}\Z")
KINDS = {"model", "pattern", "guide", "tradeoff", "case"}
RELATIONS = {"explains", "illustrates", "shows_boundary", "tests_hypothesis",
             "uses_model", "requires_result", "continues_with", "offers_alternative"}
OPERATIONAL = {"requires_result", "continues_with", "offers_alternative"}
RELATION_KINDS = {
    "explains": (KINDS - {"case"}, KINDS),
    "illustrates": ({"case", "guide"}, KINDS),
    "shows_boundary": (KINDS, KINDS),
    "tests_hypothesis": ({"pattern"}, {"model"}),
    "uses_model": ({"pattern", "guide", "tradeoff"}, {"model"}),
    "requires_result": ({"pattern", "guide", "tradeoff"}, {"pattern"}),
    "continues_with": ({"pattern", "guide", "tradeoff"}, {"pattern", "guide", "tradeoff"}),
    "offers_alternative": ({"pattern", "guide", "tradeoff"}, {"pattern", "guide", "tradeoff"}),
}
METADATA_FIELDS = {"id", "kind", "title", "publication", "unit_version", "language",
                   "topics", "source_refs", "relations", "editorial_status",
                   "distribution", "intended_use", "applicability", "validation_refs"}
UNIT_COLUMNS = ("id", "kind", "title", "publication", "unit_version", "topics",
                "citation", "relations", "content_path", "text_sha256", "text")

def _fail(message, code="invalid_argument"):
    raise AOMError(code, message)


def _text(value):
    return isinstance(value, str) and bool(value.strip()) and "\x00" not in value


def _json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                _fail("Duplicate JSON property.")
            result[key] = value
        return result
    return json.loads(path.read_bytes().decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=lambda _: _fail("Non-finite JSON number."))


def _relative_file(root, relative, prefix=None):
    if not isinstance(relative, str) or "\\" in relative:
        _fail("Input path must be a relative POSIX path.")
    parts = PurePosixPath(relative).parts
    if not parts or relative != str(PurePosixPath(relative)) or any(p in {".", ".."} for p in parts):
        _fail("Input path is not canonical or contains traversal.")
    if PurePosixPath(relative).is_absolute() or (prefix and parts[:len(prefix)] != prefix):
        _fail("Input path is outside the allowed content directory.")
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink():
            _fail("Symbolic links are not accepted in snapshot inputs.")
    if not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
        _fail("A selected regular file is unavailable.")
    return path



def _publication(row):
    if not isinstance(row, dict) or set(row) != {"id", "title", "version", "language"}:
        _fail("Publication shape is invalid.")
    if not valid_identifier(row["id"]):
        _fail("Publication identifier is invalid or exceeds the shared bound.")
    if row["language"] != "en" or not all(_text(row[k]) for k in ("title", "version")):
        _fail("Publication metadata is invalid.")


def _metadata(row, publication_ids, scope="synthetic_i1"):
    """Validate the delivery shape, without any source-profile authoring gate."""
    fields = METADATA_FIELDS | ({"license", "author"} if scope in PUBLIC_SCOPES else set())
    if not isinstance(row, dict) or set(row) - {"receiving_result"} != fields:
        _fail("Unit metadata shape is invalid.")
    if "receiving_result" in row and not valid_receiving_result(row["kind"], row["receiving_result"]):
        _fail("A receiving result must be a non-empty paragraph on a pattern.")
    if not valid_identifier(row["id"]):
        _fail("Unit identifier is invalid or exceeds the shared bound.")
    if row["kind"] not in KINDS or row["publication"] not in publication_ids:
        _fail("Unknown content kind or publication.")
    if row["language"] != "en":
        _fail("Supported snapshots contain English material only.")
    if scope in PUBLIC_SCOPES:
        editorial_status = "published" if scope == PUBLIC_SCOPE else "draft"
        if (row["distribution"] != "public" or row["editorial_status"] != editorial_status
                or row["validation_refs"] != [] or row["license"] != "CC-BY-4.0"
                or row["author"] != "Anna Lubenchenko"):
            _fail(f"Public material must meet the {editorial_status} profile requirements for attribution, license and evidence metadata.")
    elif row["distribution"] != "internal_only" or row["editorial_status"] not in {"draft", "reviewed"}:
        _fail("This snapshot profile accepts internal material only.")
    for field in ("source_refs", "validation_refs"):
        values = row[field]
        if not isinstance(values, list) or not all(_text(v) for v in values) or len(set(values)) != len(values):
            _fail("Source and validation references must be unique strings.")
    if not row["source_refs"]:
        _fail("Source references are required; they are not verification evidence by themselves.")
    if not all(_text(row[k]) for k in ("title", "unit_version", "intended_use", "applicability")):
        _fail("Required unit metadata is empty.")
    if not isinstance(row["topics"], list) or not all(valid_topic(t) for t in row["topics"]) or len(set(row["topics"])) != len(row["topics"]):
        _fail("Topics must be unique non-empty strings within the shared bound.")
    if not isinstance(row["relations"], list):
        _fail("Relations must be a list.")
    for relation in row["relations"]:
        required = {"relation_type", "target", "note"}
        optional = {"condition", "result", "reuse_or_stop"}
        if not isinstance(relation, dict) or not required <= set(relation) or set(relation) - required - optional:
            _fail("Relation shape is invalid.")
        if relation["relation_type"] not in RELATIONS or not valid_identifier(relation["target"]):
            _fail("Relation kind or target is invalid.")
        if not all(_text(v) for v in relation.values()):
            _fail("Relation fields must be non-empty strings.")
        if relation["relation_type"] in OPERATIONAL and not optional <= set(relation):
            _fail("Operational relations require conditions and a receiving result.")


def _license_files(rows):
    """Validate source-package references, not assets present in a snapshot.

    Their bytes are checked by source admission. The delivery identity binds
    those references but does not claim to carry or distribute the files.
    """
    if not isinstance(rows, list):
        _fail("Public source license references must be an explicit list.")
    paths = set()
    for row in rows:
        if (not isinstance(row, dict) or set(row) != {"path", "sha256"}
                or not isinstance(row["path"], str) or row["path"] not in PUBLIC_LICENSE_PATHS
                or row["path"] in paths or not isinstance(row["sha256"], str)
                or HASH.fullmatch(row["sha256"]) is None):
            _fail("Public source license reference is invalid or duplicated.")
        paths.add(row["path"])
    if paths != PUBLIC_LICENSE_PATHS:
        _fail("Public libraries require the complete software/content licensing pair and attribution files.")


def _unavailable_entries(rows, included_ids):
    if not isinstance(rows, list):
        _fail("Unavailable entries must be an explicit list.")
    seen = set(included_ids)
    for row in rows:
        if (not isinstance(row, dict) or set(row) != {"id", "kind", "status", "reason"}
                or not valid_identifier(row["id"]) or row["kind"] not in KINDS
                or row["status"] not in {"planned", "unavailable"} or not _text(row["reason"])):
            _fail("Unavailable entry shape is invalid.")
        if row["id"] in seen:
            _fail("A unit cannot be duplicated or both included and unavailable.")
        seen.add(row["id"])


def _unit(entry, scope="synthetic_i1"):
    meta = entry["metadata"]
    prefix = "aom-fixture" if scope == "synthetic_i1" else "aom-unit"
    version = meta["unit_version"] if scope == "synthetic_i1" else quote(meta["unit_version"], safe="")
    citation = {"publication": meta["publication"], "section": meta["id"],
                "unit_version": meta["unit_version"], "source_refs": meta["source_refs"],
                "uri": f"{prefix}:{meta['id']}@{version}"}
    links = [{"source": meta["id"], "citation": citation, "kind": "authored", **r}
             for r in meta["relations"]]
    return {k: meta[k] for k in ("id", "kind", "title", "publication", "unit_version", "topics")} | {
        "citation": citation, "relations": links,
        "content_path": f"content/{meta['id']}.md", "text_sha256": entry["canonical_text_sha256"]}


def _relation_endpoints(entries, unavailable=()):
    kinds = {entry["id"]: entry["metadata"]["kind"] for entry in entries}
    kinds.update({entry["id"]: entry["kind"] for entry in unavailable})
    for entry in entries:
        seen = set()
        for relation in entry["metadata"]["relations"]:
            target = relation["target"]
            if target not in kinds:
                _fail("Every relation target must be included or explicitly declared unavailable.")
            source_kinds, target_kinds = RELATION_KINDS[relation["relation_type"]]
            if kinds[entry["id"]] not in source_kinds or kinds[target] not in target_kinds:
                _fail("Relation endpoint kinds are incompatible.")
            key = (relation["relation_type"], target)
            if key in seen:
                _fail("Duplicate authored relation.")
            seen.add(key)


def _row(unit, body):
    values = dict(unit, text=body)
    return tuple(canonical_bytes(values[k]).decode("utf-8") if k in {"topics", "citation", "relations"}
                 else values[k] for k in UNIT_COLUMNS)


def _verify_manifest(snapshot_dir):
    folder = Path(snapshot_dir)
    if folder.is_symlink() or not folder.is_dir():
        _fail("Snapshot directory is unavailable.", "unavailable")
    manifest = _json(_relative_file(folder, "manifest.json"))
    required = {"format_version", "snapshot", "built_at", "content_identity", "units", "publications", "artifacts"}
    if not isinstance(manifest, dict) or set(manifest) != required:
        _fail("Snapshot manifest shape is unsupported.", "unavailable")
    identity = manifest["content_identity"]
    identity_fields = {"canonicalization_rule", "schema_version", "scope", "index_rules_version",
                       "delivery_rules_version", "publications", "source_revisions", "admitted_entries"}
    if not isinstance(identity, dict):
        _fail("Snapshot identity shape is unsupported.", "unavailable")
    envelope = (identity.get("scope"), identity.get("schema_version"))
    if envelope[0] == "authored_internal_v1" or envelope[0] in PUBLIC_SCOPES:
        identity_fields.add("unavailable_entries")
    if envelope[0] in PUBLIC_SCOPES:
        identity_fields.add("license_files")
    if set(identity) != identity_fields or SUPPORTED_ENVELOPES.get(envelope) != manifest["format_version"]:
        _fail("Snapshot format, content scope or schema is unsupported.", "unavailable")
    digest = sha256_bytes(canonical_bytes(identity))
    if manifest["snapshot"] != digest or not HASH.fullmatch(manifest["snapshot"]):
        _fail("Snapshot identity is invalid.", "unavailable")
    if HASH.fullmatch(folder.name) and folder.name != digest:
        _fail("Snapshot directory and identity disagree.", "unavailable")
    if identity["canonicalization_rule"] != "aom-content-json-v1" or identity["index_rules_version"] not in {INDEX_RULES, LEGACY_INDEX_RULES} or identity["delivery_rules_version"] != "aom-exact-codepoints-v1":
        _fail("Snapshot rule versions are unsupported.", "unavailable")
    if envelope[0] in PUBLIC_SCOPES:
        _license_files(identity["license_files"])
        if identity["license_files"] != sorted(identity["license_files"], key=lambda row: row["path"]):
            _fail("Public source license references are not canonical.", "unavailable")
    publications = identity["publications"]
    if not isinstance(publications, list) or not publications:
        _fail("Snapshot publications are missing.", "unavailable")
    for pub in publications:
        _publication(pub)
    pub_ids = {p["id"] for p in publications}
    if len(pub_ids) != len(publications) or publications != sorted(publications, key=lambda p: p["id"]):
        _fail("Snapshot publications are not canonical.", "unavailable")
    revisions = identity["source_revisions"]
    if not isinstance(revisions, list) or not revisions:
        _fail("Snapshot source revisions are missing.", "unavailable")
    for revision in revisions:
        if not isinstance(revision, dict) or set(revision) != {"id", "revision"} or not all(_text(v) for v in revision.values()):
            _fail("Snapshot source revision shape is invalid.", "unavailable")
    if len({r["id"] for r in revisions}) != len(revisions) or revisions != sorted(revisions, key=lambda r: r["id"]):
        _fail("Snapshot source revisions are not canonical.", "unavailable")
    entries = identity["admitted_entries"]
    if not isinstance(entries, list) or not entries or entries != sorted(entries, key=lambda e: (e["id"], e["path"])):
        _fail("Snapshot entries are missing or not canonically ordered.", "unavailable")
    ids, paths = set(), set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"id", "path", "metadata", "metadata_sha256", "canonical_text_sha256"}:
            _fail("Snapshot entry shape is invalid.", "unavailable")
        _metadata(entry["metadata"], pub_ids, identity["scope"])
        relative = PurePosixPath(entry["path"])
        bibliography = identity["scope"] in PUBLIC_SCOPES and entry["path"] == "corpus/bibliography.md" and entry["id"] == "OM.G08"
        if (relative.parts[:2] != ("corpus", "en") and not bibliography) or ".." in relative.parts or str(relative) != entry["path"] or "\\" in entry["path"] or relative.suffix != ".md":
            _fail("Snapshot source locator is invalid.", "unavailable")
        if entry["id"] != entry["metadata"]["id"] or entry["id"] in ids or entry["path"] in paths:
            _fail("Snapshot identifiers are inconsistent.", "unavailable")
        ids.add(entry["id"]); paths.add(entry["path"])
        if sha256_bytes(canonical_bytes(entry["metadata"])) != entry["metadata_sha256"] or not isinstance(entry["canonical_text_sha256"], str) or not HASH.fullmatch(entry["canonical_text_sha256"]):
            _fail("Snapshot metadata or text hash is invalid.", "unavailable")
    unavailable = identity.get("unavailable_entries", [])
    _unavailable_entries(unavailable, ids)
    if unavailable != sorted(unavailable, key=lambda e: e["id"]):
        _fail("Unavailable entries are not canonically ordered.", "unavailable")
    _relation_endpoints(entries, unavailable)
    units = [_unit(entry, identity["scope"]) for entry in entries]
    if manifest["units"] != units or manifest["publications"] != publications or not _text(manifest["built_at"]):
        _fail("Snapshot manifest views do not match the content identity.", "unavailable")
    artifacts = manifest["artifacts"]
    expected_files = {"index.sqlite"} | {u["content_path"] for u in units}
    if not isinstance(artifacts, dict) or set(artifacts) != expected_files or not all(isinstance(h, str) and HASH.fullmatch(h) for h in artifacts.values()):
        _fail("Snapshot artifact inventory is inconsistent.", "unavailable")
    if any(artifacts[u["content_path"]] != u["text_sha256"] for u in units):
        _fail("Snapshot text hashes disagree.", "unavailable")
    return manifest


def _as_unavailable(function, *args, **kwargs):
    try:
        return function(*args, **kwargs)
    except AOMError as exc:
        if exc.code == "unavailable":
            raise
        raise AOMError("unavailable", "Snapshot validation failed.") from exc
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error) as exc:
        raise AOMError("unavailable", "Snapshot validation failed.") from exc


def verify_manifest(snapshot_dir: Path) -> dict:
    """Verify the manifest/identity only; this does not establish body/index health."""
    return _as_unavailable(_verify_manifest, snapshot_dir)


def _read_unit(folder, unit, sections=None):
    raw = _relative_file(Path(folder), unit["content_path"]).read_bytes()
    if sha256_bytes(raw) != unit["text_sha256"]:
        _fail("Canonical text integrity failed.", "unavailable")
    body = raw.decode("utf-8")
    if not body.strip() or "\x00" in body:
        _fail("Canonical text is invalid.", "unavailable")
    parsed = parse_sections(body, unit["id"])
    if sections is not None:
        sections[unit["id"]] = parsed
    return body


def read_unit(snapshot_dir: Path, unit: dict) -> str:
    """Read one canonical body, verifying its path, exact bytes and UTF-8 text."""
    return _as_unavailable(_read_unit, snapshot_dir, unit)


def literal_mention_rows(units, bodies, unavailable_ids=()):
    """Compute sorted (target, source, excerpt) rows for prose mentions outside YAML."""
    targets = sorted({u["id"] for u in units} | set(unavailable_ids))
    if not targets:
        return []
    combined = re.compile(
        r"(?<![A-Za-z0-9._-])(?:" + "|".join(re.escape(t) for t in sorted(targets, key=len, reverse=True)) + r")(?![A-Za-z0-9._-])"
    )
    rows = []
    for source in sorted(units, key=lambda u: u["id"]):
        sid = source["id"]
        text = bodies[sid]
        seen = set()
        for found in combined.finditer(text, prose_start(text)):
            target = found.group(0)
            if target == sid or target in seen:
                continue
            seen.add(target)
            rows.append((target, sid, text[max(0, found.start() - 50):found.end() + 80]))
    rows.sort()
    return rows


def _verify_index(folder, manifest, bodies=None):
    folder = Path(folder)
    index = _relative_file(folder, "index.sqlite")
    if sha256_bytes(index.read_bytes()) != manifest["artifacts"]["index.sqlite"]:
        _fail("Search index integrity failed.", "unavailable")
    units = manifest["units"]
    if bodies is None:
        bodies = {u["id"]: _read_unit(folder, u) for u in units}
    with closing(sqlite3.connect(index.resolve().as_uri() + "?mode=ro", uri=True)) as connection:
        if connection.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            _fail("Search index is corrupt.", "unavailable")
        rows = connection.execute("SELECT " + ",".join(UNIT_COLUMNS) + " FROM units ORDER BY id").fetchall()
        if rows != [_row(u, bodies[u["id"]]) for u in units]:
            _fail("Search rows disagree with canonical content.", "unavailable")
        fts = connection.execute("SELECT id,title,text FROM search_index ORDER BY id").fetchall()
        identity = manifest['content_identity']
        expected = [(u['id'], u['title'], search_text(bodies[u['id']], u['id'],
                     identity['index_rules_version'], entry['metadata']))
                    for u, entry in zip(units, identity['admitted_entries'])]
        if fts != expected:
            _fail("FTS rows disagree with canonical content.", "unavailable")
        has_mentions = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='literal_mentions'"
        ).fetchone() is not None
        if has_mentions:
            mentions = connection.execute(
                "SELECT target,source,excerpt FROM literal_mentions ORDER BY target,source"
            ).fetchall()
            unavailable_ids = [e["id"] for e in identity.get("unavailable_entries", [])]
            if mentions != literal_mention_rows(units, bodies, unavailable_ids):
                _fail("Literal mention rows disagree with canonical content.", "unavailable")
        has_situations = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='situation_cards'"
        ).fetchone() is not None
        if has_situations:
            entry_by_id = {e["id"]: e for e in identity["admitted_entries"]}
            card_rows = connection.execute(
                "SELECT id,kind,fit_sha256 FROM situation_cards ORDER BY id"
            ).fetchall()
            fts_ids = [r[0] for r in connection.execute("SELECT id FROM situation_index ORDER BY id").fetchall()]
            if [r[0] for r in card_rows] != fts_ids:
                _fail("Situation index rows disagree with situation cards.", "unavailable")
            for uid, kind, digest in card_rows:
                entry = entry_by_id.get(uid)
                if entry is None or entry["metadata"]["kind"] != kind or fit_digest(entry["metadata"]) != digest:
                    _fail("Situation card disagrees with admitted canonical metadata.", "unavailable")


def verify_index(snapshot_dir: Path, manifest: dict) -> None:
    """Verify the derived index against a previously verified manifest and bodies."""
    return _as_unavailable(_verify_index, snapshot_dir, manifest)


def _verify_snapshot(snapshot_dir, check_index, sections):
    folder = Path(snapshot_dir)
    manifest = _verify_manifest(folder)
    expected_files = {"manifest.json", "index.sqlite"} | {u["content_path"] for u in manifest["units"]}
    actual_files = set()
    for path in folder.rglob("*"):
        if path.is_symlink():
            _fail("Snapshot contains a symbolic link.", "unavailable")
        if path.is_file():
            actual_files.add(path.relative_to(folder).as_posix())
        elif not path.is_dir():
            _fail("Snapshot contains an unsupported filesystem object.", "unavailable")
        elif path.relative_to(folder).as_posix() != "content":
            _fail("Snapshot contains an unexpected directory.", "unavailable")
    if actual_files - expected_files or expected_files - actual_files - ({"index.sqlite"} if not check_index else set()):
        _fail("Snapshot package contains missing or unexpected files.", "unavailable")
    bodies = {u["id"]: _read_unit(folder, u, sections) for u in manifest["units"]}
    units = {unit['id']: unit for unit in manifest['units']}
    unavailable = {entry['id'] for entry in manifest['content_identity'].get('unavailable_entries', [])}
    if manifest['content_identity']['index_rules_version'] == INDEX_RULES:
        for unit in manifest['units']:
            validate_routes(bodies[unit['id']], unit, units, unavailable)
    if check_index:
        _verify_index(folder, manifest, bodies)
    return manifest


def verify_snapshot(snapshot_dir: Path, check_index: bool = True, *, sections=None) -> dict:
    """Verify a whole immutable candidate without performing source admission."""
    return _as_unavailable(_verify_snapshot, snapshot_dir, check_index, sections)
