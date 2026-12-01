"""Read publication decisions from the operator's release-independent HTTPS source."""
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import threading
import time
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .admission import FLAGS
from .common import AOMError

FRESH_SECONDS = 30
FETCH_TIMEOUT = 2
MAX_BYTES = 65536
FORMAT = "aom-publication-control-v1"
_HASH = re.compile("[0-9a-f]{64}")
_lock = threading.Lock()
_source = None
_last = None
_expires = 0.0
_retry_after = 0.0


def _unavailable():
    return AOMError("unavailable", "Current release publication decisions are unavailable.")


def managed(store):
    marker = Path(store) / ".release-policy"
    return "AOM_RELEASE_DIR" in os.environ or marker.exists() or marker.is_symlink()


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate publication decision field.")
        result[key] = value
    return result


def parse_policy(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Publication control exceeds its size limit.")
    try:
        doc = json.loads(raw, object_pairs_hook=_unique)
    except RecursionError as exc:
        raise ValueError("Invalid publication control nesting.") from exc
    if (not isinstance(doc, dict) or set(doc) != {"format", "revision", "editions"}
            or doc["format"] != FORMAT or type(doc["revision"]) is not int
            or doc["revision"] < 1 or not isinstance(doc["editions"], dict)):
        raise ValueError("Invalid publication control record.")
    for snapshot, item in doc["editions"].items():
        if (not _HASH.fullmatch(snapshot) or not isinstance(item, dict)
                or set(item) != {"disposition", "replacement"}
                or not isinstance(item["disposition"], str) or item["disposition"] not in FLAGS):
            raise ValueError("Invalid edition disposition.")
        replacement = item["replacement"]
        if replacement is not None and (not isinstance(replacement, str)
                or not _HASH.fullmatch(replacement) or replacement == snapshot):
            raise ValueError("Invalid replacement edition.")
        if item["disposition"] == "corrected" and replacement is None:
            raise ValueError("Corrected edition requires a replacement.")
    return doc


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def _fetch(url):
    target = urlsplit(url)
    if (target.scheme != "https" or not target.hostname or target.username is not None
            or target.password is not None or target.fragment or target.query):
        raise ValueError("Configure one operator-controlled HTTPS publication URL.")
    # A distinct CDN cache key each interval bounds reuse of a mutable branch.
    request = Request(f"{url}?aom_interval={int(time.time()) // FRESH_SECONDS}",
                      headers={"Accept": "application/json", "Cache-Control": "no-cache",
                               "User-Agent": "AI-Operations-Manager/publication-control"})
    deadline = time.monotonic() + FETCH_TIMEOUT
    with build_opener(_NoRedirect).open(request, timeout=FETCH_TIMEOUT) as response:
        if response.status != 200:
            raise _unavailable()
        length = response.getheader("Content-Length")
        expected = int(length) if length is not None else None
        if expected is not None and not 0 <= expected <= MAX_BYTES:
            raise _unavailable()
        body = bytearray()
        while time.monotonic() < deadline and len(body) <= MAX_BYTES:
            chunk = response.read1(MAX_BYTES + 1 - len(body))
            if not chunk:
                if time.monotonic() >= deadline or (expected is not None and len(body) != expected):
                    raise _unavailable()
                return parse_policy(body)
            body.extend(chunk)
        raise _unavailable()


def _current():
    global _source, _last, _expires, _retry_after
    url = os.environ.get("AOM_RELEASE_POLICY_URL", "")
    if not url:
        raise _unavailable()
    with _lock:
        if _source != url:
            _source, _last, _expires, _retry_after = url, None, 0.0, 0.0
        now = time.monotonic()
        if _last is not None and now < _expires:
            return _last
        if now < _retry_after:
            raise _unavailable()
        try:
            latest = _fetch(url)
            if _last is not None and (latest["revision"] < _last["revision"]
                    or latest["revision"] == _last["revision"] and latest != _last):
                raise ValueError("Publication revision regressed or changed in place.")
        except (ValueError, OSError, HTTPException, AOMError) as exc:
            _retry_after = time.monotonic() + 2
            raise _unavailable() from exc
        _last, _expires = latest, now + FRESH_SECONDS
        return latest


def install_policy(store):
    _current()
    (Path(store) / ".release-policy").write_text(FORMAT + "\n", encoding="ascii")


def decision(snapshot):
    doc = _current()
    item = doc["editions"].get(snapshot)
    if item is None:
        raise AOMError("unavailable", "This edition has no current publication decision.")
    serve, discover, activate = FLAGS[item["disposition"]]
    return dict(item, serve=serve, discover=discover, activate=activate,
                revision=doc["revision"], hosting="release_control")
