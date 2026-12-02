"""Public edition decisions and short-lived statements from their operator."""
import json
import re

from .admission import FLAGS
from .common import canonical_bytes

FORMAT = "aom-publication-control-v1"
LEASE_FORMAT = "aom-publication-lease-v1"
FRESH_SECONDS = 30
MAX_BYTES = 65536
MAX_LEASE_BYTES = MAX_BYTES + 512
_HASH = re.compile("[0-9a-f]{64}")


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
    return validate_policy(doc)


def validate_policy(doc):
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


class ExpiredLease(ValueError):
    """The origin has an authentic statement outside its validity window."""

    def __init__(self, until):
        super().__init__("Publication lease expired.")
        self.until = until


def verification_key(value):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    if not _HASH.fullmatch(value):
        raise ValueError("Invalid publication verification key.")
    return Ed25519PublicKey.from_public_bytes(bytes.fromhex(value))


def signed_lease(policy, issued_at, private_key):
    payload = {"format": LEASE_FORMAT, "issued_at": issued_at, "policy": policy}
    signature = private_key.sign(canonical_bytes(payload)).hex()
    return canonical_bytes({**payload, "signature": signature})


def read_lease(raw, key, now):
    from cryptography.exceptions import InvalidSignature

    if len(raw) > MAX_LEASE_BYTES:
        raise ValueError("Publication lease exceeds its size limit.")
    try:
        payload = json.loads(raw, object_pairs_hook=_unique)
        if (not isinstance(payload, dict) or set(payload) != {"format", "issued_at", "policy", "signature"}
                or payload["format"] != LEASE_FORMAT or type(payload["issued_at"]) is not int
                or not isinstance(payload["signature"], str)
                or not re.fullmatch("[0-9a-f]{128}", payload["signature"])):
            raise ValueError("Invalid publication lease.")
        signature = bytes.fromhex(payload.pop("signature"))
        key.verify(signature, canonical_bytes(payload))
        doc = parse_policy(canonical_bytes(payload["policy"]))
    except (RecursionError, InvalidSignature) as exc:
        raise ValueError("Invalid publication lease.") from exc
    issued = payload["issued_at"]
    if issued > now or issued <= 0:
        raise ValueError("Publication lease has an invalid issue time.")
    until = issued + FRESH_SECONDS
    if now >= until:
        raise ExpiredLease(until)
    return doc, until
