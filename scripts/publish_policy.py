#!/usr/bin/env python3
"""Deliver fresh, signed decisions from the operator branch to one HTTPS origin."""
import argparse
from contextlib import contextmanager
import fcntl
from http.client import HTTPException, HTTPSConnection
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from aom.policy_document import FRESH_SECONDS, MAX_BYTES, parse_policy, signed_lease

BRANCH = "refs/heads/aom-publication-control"
ACCEPTED = "refs/aom-policy/accepted"
REFRESH_SECONDS = 10


@contextmanager
def confirmed_authority(repository, state, timeout):
    """Contact the writable authority on every renewal, including an unchanged head."""
    if not repository or repository.startswith("-"):
        raise ValueError("Invalid policy repository.")
    state = state.resolve()
    state.mkdir(mode=0o700, exist_ok=True)
    cache = state / "policy.git"
    deadline = time.monotonic() + timeout

    def git(*args, allow_missing=False):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Publication authority read timed out.")
        result = subprocess.run(["git", "--git-dir", str(cache), *args],
                                capture_output=True, timeout=remaining,
                                env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        if allow_missing and result.returncode == 1:
            return b""
        if result.returncode:
            raise ValueError("The publication authority could not be confirmed.")
        return result.stdout.strip()

    def policy_at(commit):
        blob = commit.decode("ascii") + ":policy.json"
        if int(git("cat-file", "-s", blob)) > MAX_BYTES:
            raise ValueError("Publication control exceeds its size limit.")
        return parse_policy(git("cat-file", "blob", blob))

    with (state / "publisher.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if not cache.exists():
            git("init", "--bare", "--quiet", str(cache))
        previous = git("rev-parse", "--verify", "--quiet", ACCEPTED, allow_missing=True)
        git("fetch", "--quiet", "--no-tags", "--", repository, BRANCH)
        head = git("rev-parse", "--verify", "FETCH_HEAD^{commit}")
        policy = policy_at(head)
        if previous and previous != head:
            git("merge-base", "--is-ancestor", previous.decode(), head.decode())
            old = policy_at(previous)
            if policy["revision"] < old["revision"] or (policy["revision"] == old["revision"] and policy != old):
                raise ValueError("The publication authority has conflicting revisions.")
        if previous != head:
            git("update-ref", ACCEPTED, head.decode(), previous.decode())
        yield policy


def read_authority(repository, state, timeout):
    with confirmed_authority(repository, state, timeout) as policy:
        return policy


def generate_key(path):
    key = Ed25519PrivateKey.generate()
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
        stream.write(key.private_bytes_raw())
        stream.flush()
        os.fsync(stream.fileno())
    return key.public_key().public_bytes_raw().hex()


def load_key(path):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077 or info.st_size != 32:
            raise ValueError("Use an owner-only, 32-byte signing key file.")
        return Ed25519PrivateKey.from_private_bytes(stream.read(32))


def put(destination, body, timeout):
    url = urlsplit(destination)
    if (url.scheme != "https" or not url.hostname or url.username is not None or url.password is not None
            or url.query or url.fragment or not url.path or url.port == 0):
        raise ValueError("Use an exact HTTPS publication destination.")
    headers = {"Content-Type": "application/json", "Cache-Control": "no-store"}
    token = os.environ.get("AOM_POLICY_WRITE_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    connection = HTTPSConnection(url.hostname, url.port, timeout=timeout)
    try:
        connection.request("PUT", url.path, body=body, headers=headers)
        response = connection.getresponse()
        if response.status not in (200, 201, 204):
            raise OSError("Publication delivery was not acknowledged.")
    finally:
        connection.close()


def deliver(args, key):
    # An intervening commit may supersede this read. Its lease starts before the read.
    started = time.monotonic()
    issued_at = int(time.time())
    with confirmed_authority(args.repository, args.state_dir, 8) as policy:
        if (time.time() < issued_at or time.time() >= issued_at + FRESH_SECONDS
                or time.monotonic() - started >= FRESH_SECONDS):
            raise TimeoutError("The authority read exceeded its freshness window.")
        body = signed_lease(policy, issued_at, key)
        put(args.destination, body, 3)
    return {"status": "delivered", "revision": policy["revision"], "expires_at": issued_at + FRESH_SECONDS}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    keys = commands.add_parser("keygen", help="Create a new issuer key and print its public verification key")
    keys.add_argument("--key", required=True, type=Path)
    push = commands.add_parser("deliver", help="Run one independent delivery worker for an origin")
    push.add_argument("--repository", required=True, help="The repository that receives operator pushes")
    push.add_argument("--state-dir", required=True, type=Path, help="Private persistent directory for this worker")
    push.add_argument("--key", required=True, type=Path)
    push.add_argument("--destination", required=True, help="Write URL for one atomically replaced HTTPS object")
    push.add_argument("--once", action="store_true")
    args = parser.parse_args(argv)
    errors = (OSError, HTTPException, subprocess.SubprocessError, ValueError)
    try:
        if args.command == "keygen":
            print(json.dumps({"verification_key": generate_key(args.key)}))
            return 0
        key = load_key(args.key)
    except errors as exc:
        print(json.dumps({"status": "configuration_refused", "reason": type(exc).__name__}), file=sys.stderr)
        return 1
    while True:
        started = time.monotonic()
        try:
            result = deliver(args, key)
        except errors as exc:
            result = {"status": "delivery_failed", "reason": type(exc).__name__}
        print(json.dumps(result), flush=True)
        if args.once:
            return 0 if result["status"] == "delivered" else 1
        time.sleep(max(0, REFRESH_SECONDS - (time.monotonic() - started)))


if __name__ == "__main__":
    raise SystemExit(main())
