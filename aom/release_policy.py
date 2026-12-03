"""Read publication decisions from the operator's release-independent HTTPS source."""
from http.client import HTTPException
import os
from pathlib import Path
import secrets
import ssl
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .admission import FLAGS
from .common import AOMError, canonical_bytes, sha256_bytes
from .policy_document import (FORMAT, FRESH_SECONDS, MAX_BYTES, MAX_LEASE_BYTES,
                              ExpiredLease, parse_policy, read_lease, verification_key)

FETCH_TIMEOUT = 2
STARTUP_WAIT_SECONDS = 60
STARTUP_FETCH_TIMEOUT = 5
_lock = threading.Lock()
_source = None
_last = None
_expires = 0.0
_signed_until = 0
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
        # urllib raises before the response context is entered. Release that
        # response before retrying or consulting a second policy source.
        try:
            exc.close()
        except OSError:
            pass  # A close failure must not change the received HTTP decision.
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


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def _origin(url):
    try:
        target = urlsplit(url)
        port = target.port
    except ValueError as exc:
        raise PublicationPolicyError("policy_configuration_invalid") from exc
    if (target.scheme != "https" or not target.hostname or target.username is not None
            or target.password is not None or target.fragment or target.query or port == 0):
        raise PublicationPolicyError("policy_configuration_invalid")
    return target.hostname, port or 443


def _read_bytes(url, timeout, refresh, limit):
    _origin(url)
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
        if expected is not None and not 0 <= expected <= limit:
            raise PublicationPolicyError("policy_document_invalid")
        body = bytearray()
        while time.monotonic() < deadline and len(body) <= limit:
            chunk = response.read1(limit + 1 - len(body))
            if not chunk:
                if time.monotonic() >= deadline:
                    raise PublicationPolicyError("policy_fetch_timeout", retryable=True)
                if expected is not None and len(body) != expected:
                    raise PublicationPolicyError("policy_response_incomplete", retryable=True)
                return body
            body.extend(chunk)
        if len(body) > limit:
            raise PublicationPolicyError("policy_document_invalid")
        raise PublicationPolicyError("policy_fetch_timeout", retryable=True)


def _fetch(url, *, timeout=FETCH_TIMEOUT, refresh=False):
    return parse_policy(_read_bytes(url, timeout, refresh, MAX_BYTES))


def _check_revision(doc):
    if _last is not None and (doc["revision"] < _last["revision"]
            or doc["revision"] == _last["revision"] and doc != _last):
        raise PublicationPolicyError("policy_revision_conflict")


class _LeaseClock:
    """Track signed windows for one authority. The caller holds _lock."""

    def __init__(self):
        self.issuer_offset = None
        self.initial_offset = None
        self.expired_until = 0
        self.deadlines = {}

    def now(self, tick):
        wall = time.time()
        return wall if self.issuer_offset is None else max(wall, tick + self.issuer_offset)

    def retire(self, until):
        if until > self.expired_until:
            self.expired_until = until
            self.deadlines = {end: tick for end, tick in self.deadlines.items() if end > until}

    def check(self, tick):
        now = self.now(tick)
        # Absolute expiry and the shortest observed monotonic lifetime both apply.
        expired = max((end for end, deadline in self.deadlines.items()
                       if now >= end or tick >= deadline), default=0)
        self.retire(expired)
        return now

    def accept(self, until, tick, verified_now):
        now = max(self.check(tick), verified_now)
        if until <= self.expired_until or now >= until:
            raise ExpiredLease(until)
        deadline = tick + (until - now)
        # All leases last the same number of seconds. A bound on a later expiry
        # also bounds an earlier one, even if it arrives from the other origin.
        for end, bound in self.deadlines.items():
            if until <= end:
                deadline = min(deadline, bound - (end - until))
        if tick >= deadline:
            raise ExpiredLease(until)

        issued_offset = (until - FRESH_SECONDS) - tick
        if self.issuer_offset is None:
            self.issuer_offset = issued_offset
            self.initial_offset = now - tick
        else:
            self.issuer_offset = max(self.issuer_offset, issued_offset)

        # Protect even an unseen copy that could already have been issued at
        # this reading. This wall observation applies only through that window.
        # A later local jump cannot advance it without issuer corroboration.
        observed = min(now, tick + max(self.initial_offset, self.issuer_offset))
        horizon = int(observed) + FRESH_SECONDS
        horizon_tick = tick + (horizon - observed)
        self.deadlines[horizon] = min(self.deadlines.get(horizon, horizon_tick), horizon_tick)
        self.deadlines[until] = deadline
        return deadline


_lease_clock = _LeaseClock()


def _replicated(primary, reserve, key_hex, timeout):
    if _origin(primary) == _origin(reserve):
        raise PublicationPolicyError("policy_configuration_invalid")
    try:
        key = verification_key(key_hex)
    except ValueError as exc:
        raise PublicationPolicyError("policy_configuration_invalid") from exc
    deadline = time.monotonic() + timeout
    for index, url in enumerate((primary, reserve)):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise PublicationPolicyError("policy_fetch_timeout", retryable=True)
        try:
            raw = _read_bytes(url, remaining if index else remaining / 2, True, MAX_LEASE_BYTES)
            checked_at = time.monotonic()
            checked_now = _lease_clock.check(checked_at)
            doc, until = read_lease(raw, key, checked_now)
            if _last is not None and doc["revision"] < _last["revision"]:
                raise PublicationPolicyError("policy_replica_behind", retryable=True)
            _check_revision(doc)
            tick = time.monotonic()
            if tick >= deadline:
                raise PublicationPolicyError("policy_fetch_timeout", retryable=True)
            verified_now = checked_now + (tick - checked_at)
            return doc, until, _lease_clock.accept(until, tick, verified_now)
        except ExpiredLease as exc:
            _lease_clock.retire(exc.until)
            if index:
                raise PublicationPolicyError("policy_lease_expired", retryable=True) from exc
        except (ValueError, OSError, HTTPException, AOMError) as exc:
            failure = _failure(exc)
            if index or not failure.retryable:
                if failure is exc:
                    raise
                raise failure from exc


def _current(*, refresh=False, timeout=FETCH_TIMEOUT):
    global _source, _last, _expires, _signed_until, _retry_after, _last_failure, _lease_clock
    url = os.environ.get("AOM_RELEASE_POLICY_URL", "")
    reserve = os.environ.get("AOM_RELEASE_POLICY_RESERVE_URL", "")
    key_hex = os.environ.get("AOM_RELEASE_POLICY_VERIFY_KEY", "")
    if not url:
        raise PublicationPolicyError("policy_source_missing")
    with _lock:
        source = (url, reserve, key_hex)
        if _source != source:
            _source, _last, _expires, _signed_until, _retry_after = source, None, 0.0, 0, 0.0
            _last_failure = None
            _lease_clock = _LeaseClock()
        now = time.monotonic()
        if _signed_until:
            _lease_clock.check(now)
        if (not refresh and _last is not None and now < _expires
                and (not _signed_until or _signed_until > _lease_clock.expired_until)):
            return _last
        if not refresh and now < _retry_after:
            reason, retryable = _last_failure or ("policy_refresh_backoff", True)
            raise PublicationPolicyError(reason, retryable=retryable)
        try:
            if bool(reserve) != bool(key_hex):
                raise PublicationPolicyError("policy_configuration_invalid")
            if reserve:
                latest, until, deadline = _replicated(url, reserve, key_hex, timeout)
                expires = min(now + FRESH_SECONDS, deadline)
            else:
                latest = _fetch(url, timeout=timeout, refresh=refresh)
                _check_revision(latest)
                until, expires = 0, now + FRESH_SECONDS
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
        _last, _expires, _signed_until = latest, expires, until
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
