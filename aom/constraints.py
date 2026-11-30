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


def valid_section_identifier(value):
    return isinstance(value, str) and SECTION_IDENTIFIER.fullmatch(value) is not None
