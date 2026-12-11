"""Shared primitives for the local technical increment."""
from __future__ import annotations

import hashlib
import json


class AOMError(Exception):
    """An intentionally safe, English error for the application or local CLI."""

    def __init__(self, code: str, message: str, *, details=None, next_request=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details
        self.next_request = next_request

    def as_dict(self):
        error = {"code": self.code, "message": self.message}
        if self.details is not None:
            error["details"] = self.details
        if self.next_request is not None:
            error["next_request"] = self.next_request
        return error


def canonical_bytes(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def response_json(response: dict) -> str:
    if response.get('tool') == 'read_materials' and 'client_guidance' in response:
        # Leave room for both the continuation guidance and the material text.
        return json.dumps(response, ensure_ascii=False, separators=(',', ':'))
    return json.dumps(response, ensure_ascii=False)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()
