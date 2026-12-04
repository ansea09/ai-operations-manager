"""Build immutable candidates through explicit JSON source admission profiles.

Serving verification lives in snapshot.py. The legacy verify_snapshot export is
retained for local callers; new runtime code must import the neutral module.
"""
from __future__ import annotations
from contextlib import closing
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile
from .common import AOMError, canonical_bytes, sha256_bytes
from .profiles import selection_identity
from .diagnostic import search_text
from .situations import situation_index_rows
from .snapshot import (SELECTION_VERSION, SNAPSHOT_VERSION, SUPPORTED_ENVELOPES,
                       RELATION_KINDS, literal_mention_rows, verify_snapshot, _fail, _json,
                       _relative_file, _unit, _row)

def _index(path, units, bodies, identity):
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("CREATE TABLE units (id TEXT PRIMARY KEY, kind TEXT, title TEXT, publication TEXT, unit_version TEXT, topics TEXT, citation TEXT, relations TEXT, content_path TEXT, text_sha256 TEXT, text TEXT)")
        connection.execute("CREATE VIRTUAL TABLE search_index USING fts5(id UNINDEXED, title, text, tokenize='porter unicode61')")
        connection.execute("CREATE TABLE literal_mentions (target TEXT NOT NULL, source TEXT NOT NULL, excerpt TEXT NOT NULL, PRIMARY KEY (target, source))")
        connection.execute("CREATE TABLE situation_cards (id TEXT PRIMARY KEY, kind TEXT NOT NULL, fit_sha256 TEXT NOT NULL, vocab_sha256 TEXT NOT NULL)")
        connection.execute("CREATE VIRTUAL TABLE situation_index USING fts5(id UNINDEXED, en_text, ru_text, tokenize='porter unicode61')")
        decoded = {}
        for unit, entry in zip(units, identity["admitted_entries"]):
            body = bodies[unit["id"]].decode("utf-8")
            decoded[unit["id"]] = body
            connection.execute("INSERT INTO units VALUES (?,?,?,?,?,?,?,?,?,?,?)", _row(unit, body))
            indexed = search_text(body, unit['id'], identity['index_rules_version'], entry['metadata'])
            connection.execute("INSERT INTO search_index (id,title,text) VALUES (?,?,?)", (unit["id"], unit["title"], indexed))
        unavailable_ids = [e["id"] for e in identity.get("unavailable_entries", [])]
        connection.executemany(
            "INSERT INTO literal_mentions (target,source,excerpt) VALUES (?,?,?)",
            literal_mention_rows(units, decoded, unavailable_ids),
        )
        card_rows, sit_fts_rows = situation_index_rows(units, identity["admitted_entries"])
        if card_rows:
            connection.executemany("INSERT INTO situation_cards (id,kind,fit_sha256,vocab_sha256) VALUES (?,?,?,?)", card_rows)
            connection.executemany("INSERT INTO situation_index (id,en_text,ru_text) VALUES (?,?,?)", sit_fts_rows)
        connection.execute("INSERT INTO search_index(search_index) VALUES ('integrity-check')")
        connection.execute("INSERT INTO situation_index(situation_index) VALUES ('integrity-check')")
    # Closing commits and leaves no WAL/journal in the candidate package.



def build(source_root: Path, selection: Path, store: Path) -> dict:
    """Build an explicitly selected candidate; never activate or publish it."""
    temporary = None
    try:
        source_argument = Path(source_root).absolute()
        source = source_argument.resolve()
        selected = Path(selection)
        if not selected.is_absolute():
            selected_relative = selected.as_posix()
        else:
            # Preserve the selected leaf for the symlink check while allowing
            # macOS's /var -> /private/var alias on the source-root itself.
            try:
                selected_relative = selected.relative_to(source_argument).as_posix()
            except ValueError:
                selected_relative = selected.relative_to(source).as_posix()
        selected = _relative_file(source, selected_relative)
        if Path(store).is_symlink():
            _fail("Snapshot storage must not be a symbolic link.")
        destination = Path(store).resolve()
        if source == destination or source.is_relative_to(destination) or destination.is_relative_to(source):
            _fail("Source and snapshot-store directories must not overlap.")
        identity, bodies = selection_identity(_json(selected), source)
        snapshot = sha256_bytes(canonical_bytes(identity))
        snapshots = destination / "snapshots"
        if snapshots.is_symlink():
            _fail("Snapshot storage must be a real directory.")
        snapshots.mkdir(parents=True, exist_ok=True)
        target = snapshots / snapshot
        if target.exists() or target.is_symlink():
            return verify_snapshot(target)
        temporary = Path(tempfile.mkdtemp(prefix=".build-", dir=snapshots))
        (temporary / "content").mkdir()
        units = [_unit(e, identity["scope"]) for e in identity["admitted_entries"]]
        artifacts = {}
        for unit in units:
            raw = bodies[unit["id"]]
            (temporary / unit["content_path"]).write_bytes(raw)
            artifacts[unit["content_path"]] = unit["text_sha256"]
        _index(temporary / "index.sqlite", units, bodies, identity)
        artifacts["index.sqlite"] = sha256_bytes((temporary / "index.sqlite").read_bytes())
        manifest = {"format_version": SUPPORTED_ENVELOPES[(identity["scope"], identity["schema_version"])], "snapshot": snapshot,
                    "built_at": datetime.now(timezone.utc).isoformat(), "content_identity": identity,
                    "units": units, "publications": identity["publications"], "artifacts": artifacts}
        (temporary / "manifest.json").write_bytes(canonical_bytes(manifest) + b"\n")
        verify_snapshot(temporary)
        # Flush complete candidate files before making the directory discoverable.
        for path in temporary.rglob("*"):
            if path.is_file():
                with path.open("rb") as stream:
                    os.fsync(stream.fileno())
        try:
            os.rename(temporary, target)
            temporary = None
        except OSError:
            # Another builder may have won the race with the same content identity.
            if not target.is_dir() or target.is_symlink():
                raise
            return verify_snapshot(target)
        return verify_snapshot(target)
    except AOMError:
        raise
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error) as exc:
        raise AOMError("invalid_argument", "The selected corpus could not be built.") from exc
    finally:
        if temporary is not None:
            shutil.rmtree(temporary)
