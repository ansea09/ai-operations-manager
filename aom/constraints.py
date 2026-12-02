"""Shared addressability limits for authored content and application requests."""
from __future__ import annotations
import re

IDENTIFIER_LIMIT = 128
TOPIC_LIMIT = 128
IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9._-]{0,127}\Z")
IDENTIFIER_SCHEMA_PATTERN = r"^[A-Za-z][A-Za-z0-9._-]{0,127}(?![\s\S])"
SECTION_IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9._-]{0,127}(?::[A-Za-z0-9][A-Za-z0-9._-]{0,127})?\Z")
SECTION_IDENTIFIER_SCHEMA_PATTERN = r"^[A-Za-z][A-Za-z0-9._-]{0,127}(?::[A-Za-z0-9][A-Za-z0-9._-]{0,127})?(?![\s\S])"
TOPIC_SCHEMA_PATTERN = r"^[\s\S]{1,128}(?![\s\S])"


def valid_identifier(value):
    return isinstance(value, str) and IDENTIFIER.fullmatch(value) is not None


def valid_topic(value):
    return (isinstance(value, str) and 0 < len(value) <= TOPIC_LIMIT
            and bool(value.strip()) and "\x00" not in value)


def valid_receiving_result(kind, value):
    """An optional, authored sentence or paragraph for a method search result."""
    return (kind == "pattern" and isinstance(value, str) and bool(value.strip())
            and "\x00" not in value and len(value.splitlines()) == 1)


def valid_section_identifier(value):
    return isinstance(value, str) and SECTION_IDENTIFIER.fullmatch(value) is not None


QUERY_LIMIT = 512
TOKEN_LIMIT = 32
QUERY_INPUT_LIMIT = 4096
QUERY_INPUT_SCHEMA_PATTERN = r"^[\s\S]{1,4096}(?![\s\S])"


def query_limit_details(query):
    """Count input occurrences, before deduplication or SQLite tokenization."""
    received = {"characters": len(query), "terms": len(re.findall(r"[^\W_]+", query))}
    if received["characters"] <= QUERY_LIMIT and received["terms"] <= TOKEN_LIMIT:
        return None
    return {"reason": "query_limit_exceeded", "search_executed": False,
            "limits": {"max_characters": QUERY_LIMIT, "max_terms": TOKEN_LIMIT,
                       "max_input_characters": QUERY_INPUT_LIMIT},
            "received": received}
