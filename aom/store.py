"""Serialized local promotion and rollback of verified immutable snapshots.

The supported administration environment is a local POSIX filesystem. A single
atomic current.json replacement is the visibility boundary. This is not a
distributed lock or a claim of crash durability on every filesystem.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import secrets
import stat
import tempfile

from .common import AOMError, canonical_bytes

SNAPSHOT_ID = re.compile(r"[0-9a-f]{64}\Z")
STATE_VERSION = "aom-i1-active-v1"


def _id(value):
    return isinstance(value, str) and SNAPSHOT_ID.fullmatch(value) is not None


def _root(store: Path, create=False) -> Path:
    root = Path(store)
    try:
        if root.is_symlink():
            raise AOMError("invalid_argument", "The store root must not be a symbolic link.")
        if create:
            root.mkdir(parents=True, exist_ok=True)
        if not root.is_dir():
            raise AOMError("unavailable", "The local store is unavailable.")
        return root.resolve()
    except OSError as exc:
        raise AOMError("unavailable", "The local store is unavailable.") from exc


def _regular(path: Path):
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            raise AOMError("unavailable", "Store metadata is not a regular file.")
    except OSError as exc:
        raise AOMError("unavailable", "Store metadata is unavailable.") from exc


def _state(root: Path):
    path = root / "current.json"
    if not path.exists() and not path.is_symlink():
        return None
    _regular(path)
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        fields = {"format_version", "snapshot", "previous_snapshot", "generation",
                  "activated_at", "operation", "history"}
        if (type(value) is not dict or set(value) != fields
                or value["format_version"] != STATE_VERSION
                or not _id(value["snapshot"])
                or (value["previous_snapshot"] is not None and not _id(value["previous_snapshot"]))
                or type(value["generation"]) is not int or value["generation"] < 1
                or type(value["activated_at"]) is not str
                or value["operation"] not in {"activate", "rollback"}
                or type(value["history"]) is not list
                or not all(_id(x) for x in value["history"])
                or len(set(value["history"])) != len(value["history"])
                or value["snapshot"] not in value["history"]
                or (value["previous_snapshot"] is not None
                    and value["previous_snapshot"] not in value["history"])):
            raise ValueError("invalid active state")
        return value
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise AOMError("unavailable", "Active snapshot metadata is invalid.") from exc


def _snapshot_path(root: Path, snapshot: str) -> Path:
    if not _id(snapshot):
        raise AOMError("invalid_argument", "A snapshot must be a SHA-256 identifier.")
    directory = root / "snapshots"
    path = directory / snapshot
    if directory.is_symlink() or path.is_symlink() or not path.is_dir():
        raise AOMError("unavailable", "The requested snapshot is unavailable.")
    return path


def active_snapshot(store: Path) -> tuple[str, Path]:
    """Resolve current.json once; the caller keeps this path for its whole call."""
    root = _root(store)
    state = _state(root)
    if state is None:
        raise AOMError("unavailable", "No snapshot has been activated.")
    return state["snapshot"], _snapshot_path(root, state["snapshot"])


def status(store: Path) -> dict:
    root = _root(store)
    state = _state(root)
    return {"status": "inactive" if state is None else "active", "state": state}


def cursor_secret(store: Path) -> bytes:
    path = _root(store) / ".cursor-key"
    _regular(path)
    try:
        value = path.read_bytes()
        if len(value) != 32:
            raise ValueError("invalid key size")
        return value
    except (OSError, ValueError) as exc:
        raise AOMError("unavailable", "Cursor support is unavailable.") from exc


@contextmanager
def _admin_lock(root: Path):
    # Refuse symlinks instead of following an arbitrary lock destination.
    fd = None
    try:
        fd = os.open(root / ".admin.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise AOMError("unavailable", "Administration lock is invalid.")
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    except OSError as exc:
        raise AOMError("unavailable", "Local snapshot administration failed.") from exc
    finally:
        if fd is not None:
            os.close(fd)


def _ensure_key(root: Path):
    path = root / ".cursor-key"
    if path.exists() or path.is_symlink():
        cursor_secret(root)
        return
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(secrets.token_bytes(32))
        stream.flush()
        os.fsync(stream.fileno())


def _replace_state(root: Path, state: dict):
    """Failures before os.replace leave the old pointer bytes untouched."""
    path = None
    try:
        fd, name = tempfile.mkstemp(prefix=".current-", dir=root)
        path = Path(name)
        with os.fdopen(fd, "wb") as stream:
            stream.write(canonical_bytes(state) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(path, root / "current.json")
        # The rename is already visible. Directory fsync failure must not be
        # misreported as an unchanged old snapshot; report durability separately.
        try:
            directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
            return True
        except OSError:
            return False
    finally:
        if path is not None and path.exists():
            path.unlink()


def activate(store: Path, snapshot: str, expected_current: str | None,
             *, rollback: bool = False) -> dict:
    """Compare current identity under lock, verify candidate, then publish once."""
    from .snapshot import verify_snapshot

    if not _id(snapshot) or (expected_current is not None and not _id(expected_current)):
        raise AOMError("invalid_argument", "A snapshot must be a SHA-256 identifier.")
    root = _root(store, create=True)
    with _admin_lock(root):
        old = _state(root)
        actual = old["snapshot"] if old else None
        if actual != expected_current:
            raise AOMError("snapshot_mismatch", "Active snapshot changed; inspect it before retrying.")
        if rollback and (old is None or snapshot not in old["history"]):
            raise AOMError("invalid_argument", "Rollback requires a previously activated snapshot.")
        from .admission import serving_policy, ensure_policy
        ensure_policy(root)
        if not serving_policy(root, snapshot)["activate"]:
            raise AOMError("unavailable", "Current disposition forbids activating this snapshot.")
        candidate = _snapshot_path(root, snapshot)
        manifest = verify_snapshot(candidate)
        if manifest["snapshot"] != snapshot:
            raise AOMError("unavailable", "Candidate identity does not match its directory.")
        _ensure_key(root)
        if snapshot == actual:
            return {"status": "unchanged", "state": old}
        history = list(old["history"]) if old else []
        if snapshot not in history:
            history.append(snapshot)
        state = {"format_version": STATE_VERSION, "snapshot": snapshot,
                 "previous_snapshot": actual, "generation": old["generation"] + 1 if old else 1,
                 "activated_at": datetime.now(timezone.utc).isoformat(),
                 "operation": "rollback" if rollback else "activate", "history": history}
        durable = _replace_state(root, state)
        return {"status": "activated", "state": state,
                "directory_sync": "completed" if durable else "not_confirmed"}
