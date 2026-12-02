"""Read publication decisions from the operator's release-independent HTTPS source."""
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import secrets
import ssl
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .admission import FLAGS
from .common import AOMError, canonical_bytes, sha256_bytes

FRESH_SECONDS = 30
FETCH_TIMEOUT = 2
STARTUP_WAIT_SECONDS = 60
STARTUP_FETCH_TIMEOUT = 5
MAX_BYTES = 65536
FORMAT = "aom-publication-control-v1"
_HASH = re.compile("[0-9a-f]{64}")
_lock = threading.Lock()
_source = None
_last = None
_expires = 0.0
_retry_after = 0.0
_last_failure = None


class PublicationPolicyError(AOMError):
    """Safe startup diagnosis; the public API retains its generic error message."""

    def __init__(self, reason, *, retryable=False):
        super().__init__("unavailable", "Current release publication decisions are unavailable.")
        self.reason = reason
        self.retryable = retryable


def _http_failure(status):
    reason = f"policy_http_{status}" if type(status) is int and 100 <= status <= 599 else "policy_http_error"
    return PublicationPolicyError(reason, retryable=status in {408, 429, 500, 502, 503, 504})


def _failure(exc):
    if isinstance(exc, PublicationPolicyError):
        return exc
    if isinstance(exc, HTTPError):
        return _http_failure(exc.code)
    cause = exc.reason if isinstance(exc, URLError) else exc
    if isinstance(cause, ssl.SSLCertVerificationError):
        return PublicationPolicyError("policy_tls_verification_failed")
    if isinstance(cause, TimeoutError):
        return PublicationPolicyError("policy_fetch_timeout", retryable=True)
    if isinstance(exc, (OSError, HTTPException)):
        return PublicationPolicyError("policy_transport_error", retryable=True)
    return PublicationPolicyError("policy_document_invalid")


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


def _fetch(url, *, timeout=FETCH_TIMEOUT, refresh=False):
    try:
        target = urlsplit(url)
    except ValueError as exc:
        raise PublicationPolicyError("policy_configuration_invalid") from exc
    if (target.scheme != "https" or not target.hostname or target.username is not None
            or target.password is not None or target.fragment or target.query):
        raise PublicationPolicyError("policy_configuration_invalid")
    # A distinct CDN cache key each interval bounds reuse of a mutable branch.
    query = f"aom_interval={int(time.time()) // FRESH_SECONDS}"
    if refresh:
        # Startup retries must not reuse a CDN response that omitted the new edition.
        query += "&aom_refresh=" + secrets.token_hex(12)
    request = Request(f"{url}?{query}",
                      headers={"Accept": "application/json", "Cache-Control": "no-cache",
                               "User-Agent": "AI-Operations-Manager/publication-control"})
    deadline = time.monotonic() + timeout
    with build_opener(_NoRedirect).open(request, timeout=timeout) as response:
        if response.status != 200:
            raise _http_failure(response.status)
        length = response.getheader("Content-Length")
        expected = int(length) if length is not None else None
        if expected is not None and not 0 <= expected <= MAX_BYTES:
            raise PublicationPolicyError("policy_document_invalid")
        body = bytearray()
        while time.monotonic() < deadline and len(body) <= MAX_BYTES:
            chunk = response.read1(MAX_BYTES + 1 - len(body))
            if not chunk:
                if time.monotonic() >= deadline:
                    raise PublicationPolicyError("policy_fetch_timeout", retryable=True)
                if expected is not None and len(body) != expected:
                    raise PublicationPolicyError("policy_response_incomplete", retryable=True)
                return parse_policy(body)
            body.extend(chunk)
        if len(body) > MAX_BYTES:
            raise PublicationPolicyError("policy_document_invalid")
        raise PublicationPolicyError("policy_fetch_timeout", retryable=True)


def _current(*, refresh=False, timeout=FETCH_TIMEOUT):
    global _source, _last, _expires, _retry_after, _last_failure
    url = os.environ.get("AOM_RELEASE_POLICY_URL", "")
    if not url:
        raise PublicationPolicyError("policy_source_missing")
    with _lock:
        if _source != url:
            _source, _last, _expires, _retry_after = url, None, 0.0, 0.0
            _last_failure = None
        now = time.monotonic()
        if not refresh and _last is not None and now < _expires:
            return _last
        if not refresh and now < _retry_after:
            reason, retryable = _last_failure or ("policy_refresh_backoff", True)
            raise PublicationPolicyError(reason, retryable=retryable)
        try:
            latest = _fetch(url, timeout=timeout, refresh=refresh)
            if _last is not None and (latest["revision"] < _last["revision"]
                    or latest["revision"] == _last["revision"] and latest != _last):
                raise PublicationPolicyError("policy_revision_conflict")
        except (ValueError, OSError, HTTPException, AOMError) as exc:
            # A forced refresh failure also invalidates a still-fresh cached permit.
            _expires = 0.0
            _retry_after = time.monotonic() + 2
            failure = _failure(exc)
            # Cache safe values, not exceptions whose tracebacks retain request state.
            _last_failure = (failure.reason, failure.retryable)
            if failure is exc:
                raise
            raise failure from exc
        _last, _expires = latest, now + FRESH_SECONDS
        _retry_after, _last_failure = 0.0, None
        return latest


def install_policy(store, *, snapshot=None, on_retry=None):
    if snapshot is None:
        _current()
    else:
        wait_for_publication(snapshot, on_retry=on_retry)
    (Path(store) / ".release-policy").write_text(FORMAT + "\n", encoding="ascii")


def policy_receipt():
    """Identify the policy this process currently accepts under its normal TTL."""
    doc = _current()
    return {"revision": doc["revision"], "sha256": sha256_bytes(canonical_bytes(doc))}


def decision(snapshot, *, refresh=False, timeout=FETCH_TIMEOUT):
    doc = _current(refresh=refresh, timeout=timeout)
    item = doc["editions"].get(snapshot)
    if item is None:
        raise PublicationPolicyError("policy_snapshot_unlisted", retryable=True)
    serve, discover, activate = FLAGS[item["disposition"]]
    return dict(item, serve=serve, discover=discover, activate=activate,
                revision=doc["revision"], hosting="release_control")


def wait_for_publication(snapshot, *, on_retry=None):
    """Retry only transient startup failures; no listener or permit fallback exists."""
    started = time.monotonic()
    deadline = started + STARTUP_WAIT_SECONDS
    attempt = 0
    while True:
        attempt += 1
        try:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise PublicationPolicyError("policy_startup_deadline_exceeded")
            current = decision(snapshot, refresh=True,
                               timeout=min(STARTUP_FETCH_TIMEOUT, remaining))
            if not current['activate'] or not current['serve']:
                raise PublicationPolicyError("policy_activation_forbidden")
            if time.monotonic() >= deadline:
                raise PublicationPolicyError("policy_startup_deadline_exceeded")
            return current
        except PublicationPolicyError as exc:
            remaining = deadline - time.monotonic()
            if not exc.retryable or remaining <= 0:
                raise
            delay = min(2 ** min(attempt - 1, 3), remaining)
            if on_retry is not None:
                on_retry({'status': 'startup_retry', 'phase': 'publication_policy',
                          'reason': exc.reason, 'snapshot': snapshot, 'attempt': attempt,
                          'elapsed_seconds': round(time.monotonic() - started, 3),
                          'retry_in_seconds': round(delay, 3)})
            time.sleep(delay)
