"""Authored, bounded search recovery; never an implicit query expansion.

The dictionary is a versioned serving resource distributed with this release.
Its version and digest are reported separately from the immutable corpus
snapshot. Only routes verified in that snapshot become actionable requests.
"""
from __future__ import annotations

from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re

DICTIONARY_PATH = Path(__file__).resolve().parents[1] / "corpus/en/contracts/search-entry-terms.json"
_WORDS = re.compile(r"[^\W_]+")


def _words(value):
    return tuple(word.casefold() for word in _WORDS.findall(value))


@lru_cache(maxsize=1)
def _dictionary():
    raw = DICTIONARY_PATH.read_bytes()
    value = json.loads(raw)
    if value["schema_version"] != "aom-search-entry-terms-v1":
        raise ValueError("Unsupported search entry vocabulary.")
    return value, hashlib.sha256(raw).hexdigest()


def _matching_entries(query, dictionary):
    words = _words(query)
    found = []
    for entry in dictionary["entries"]:
        for term in entry["input_terms"]:
            phrase = _words(term)
            if phrase and any(words[start:start + len(phrase)] == phrase
                              for start in range(len(words) - len(phrase) + 1)):
                found.append(entry)
                break
        if len(found) == 2:
            break
    return found


def recovery_needed(query, *, empty):
    return empty or bool(_matching_entries(query, _dictionary()[0]))


def search_recovery(args, snapshot, *, empty, available_sections):
    """Return suggestions the caller may choose, with the original search intact."""
    dictionary, digest = _dictionary()
    query = args["query"]
    filters = {key: args[key] for key in ("kind", "topic") if key in args}
    entries = _matching_entries(query, dictionary)
    entry_mode = "matched_wording" if entries else "examples_to_choose_if_relevant"
    if not entries and empty:
        entries = [entry for entry in dictionary["entries"]
                   if entry["id"] in dictionary["default_entry_ids"]][:2]
    entries = [entry for entry in entries
               if any(section in available_sections for section in entry["source_sections"])]
    suggestions = []
    base = {"expected_snapshot": snapshot, "detail_level": args.get("detail_level", "compact"),
            "limit": args.get("limit", 20)}
    if empty and filters:
        suggestions.append({"kind": "retry_without_filters", "label": "Retry the same query without filters",
                            "request": {"tool": "search", "arguments": {**base, "query": query}}})
    for route in dictionary["routes"]:
        if route["section"] in available_sections:
            suggestions.append({"kind": "question_route", "label": route["label"],
                                "publication": "AOM.Library", "section": route["section"],
                                "request": {"tool": "read_section", "arguments": {
                                    "publication": "AOM.Library", "section": route["section"],
                                    "expected_snapshot": snapshot}}})
    emitted_queries = set()
    for entry in entries:
        for suggested in entry["queries"][:2]:
            if suggested in emitted_queries or _words(suggested) == _words(query):
                continue
            emitted_queries.add(suggested)
            label = "Try English entry terms without filters: " if filters else "Try English entry terms: "
            suggestions.append({"kind": "english_query", "label": label + suggested,
                                "query": suggested, "entry_id": entry["id"],
                                "request": {"tool": "search", "arguments": {**base, "query": suggested}}})
    return {
        "reason": "no_literal_matches" if empty else "entry_wording_help",
        "original_query": query, "effective_query": query, "active_filters": filters,
        "notice": dictionary["empty_result_rule"] if empty else
                  "These entry terms are optional discovery choices. Search used the original query; a wording match does not select a method or establish a cause.",
        "dictionary": {"version": dictionary["dictionary_version"], "sha256": digest,
                       "binding": "serving_release", "source_path": "corpus/en/contracts/search-entry-terms.json"},
        "entry_mode": entry_mode,
        "entry_terms": [{"id": entry["id"], "definition": entry["definition"],
                         "boundary": entry["boundary"],
                         "source_sections": [section for section in entry["source_sections"]
                                             if section in available_sections]} for entry in entries],
        "suggestions": suggestions,
    }
