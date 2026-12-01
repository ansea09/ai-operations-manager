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
_MAX_ENTRY_GROUPS = 2
_MAX_QUERIES_PER_ENTRY = 2


def _words(value):
    return tuple(word.casefold() for word in _WORDS.findall(value))


@lru_cache(maxsize=1)
def _dictionary():
    raw = DICTIONARY_PATH.read_bytes()
    value = json.loads(raw)
    if value["schema_version"] != "aom-search-entry-terms-v1":
        raise ValueError("Unsupported search entry vocabulary.")
    return value, hashlib.sha256(raw).hexdigest()


def question_routes():
    return _dictionary()[0]["routes"]


def profile_route(topic):
    if not topic:
        return None
    return next((route for route in question_routes() if route.get("topic") == topic), None)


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
        if len(found) == _MAX_ENTRY_GROUPS:
            break
    return found


def recovery_needed(query, *, empty):
    return empty or bool(_matching_entries(query, _dictionary()[0]))


def _question_route(route, snapshot):
    return {"kind": "question_route", "label": route["label"],
            "publication": "AOM.Library", "section": route["section"],
            "request": {"tool": "read_section", "arguments": {
                "publication": "AOM.Library", "section": route["section"],
                "expected_snapshot": snapshot}}}


def profile_filter_context(args, snapshot, *, available_sections, rejected=False):
    """Offer a pinned guide when present and an explicit retry across topics."""
    topic = args.get("topic")
    route = profile_route(topic)
    if not route:
        return None
    guide_available = route["section"] in available_sections
    suggestions = [_question_route(route, snapshot)] if guide_available else []
    notice = (f"The {topic} topic locates its application guide and does not include every method applicable to this work."
              if guide_available else f"The application guide for {topic} is unavailable in this snapshot.")
    if not rejected:
        retry_args = {key: value for key, value in args.items() if key not in ("topic", "cursor")}
        retry_args["expected_snapshot"] = snapshot
        retry_args.setdefault("detail_level", "compact")
        retry_args.setdefault("limit", 20)
        suggestions.append({"kind": "retry_without_profile_filter",
                            "label": "Retry the same query without the profile filter",
                            "request": {"tool": "search", "arguments": retry_args}})
    return {
        "topic": topic, "role": "profile_locator",
        "notice": notice + " Removing this topic keeps the same query and any other filters.",
        "suggestions": suggestions,
    }


def search_recovery(args, snapshot, *, empty, available_sections, rejected=False):
    """Offer optional choices, distinguishing rejected queries from empty searches."""
    dictionary, digest = _dictionary()
    query = args["query"]
    filters = {key: args[key] for key in ("kind", "topic") if key in args}
    entries = _matching_entries(query, dictionary)
    entry_mode = "matched_wording" if entries else "examples_to_choose_if_relevant"
    if not entries and (empty or rejected):
        entries = [entry for entry in dictionary["entries"]
                   if entry["id"] in dictionary["default_entry_ids"]][:_MAX_ENTRY_GROUPS]
    entries = [entry for entry in entries
               if any(section in available_sections for section in entry["source_sections"])]
    suggestions = []
    base = {"expected_snapshot": snapshot, "detail_level": args.get("detail_level", "compact"),
            "limit": args.get("limit", 20)}
    if empty and filters and not rejected:
        suggestions.append({"kind": "retry_without_filters", "label": "Retry the same query without filters",
                            "request": {"tool": "search", "arguments": {**base, "query": query}}})
    selected_profile = profile_route(args.get("topic"))
    for route in dictionary["routes"]:
        if selected_profile and route.get("topic") and route != selected_profile:
            continue
        if route["section"] in available_sections:
            suggestions.append(_question_route(route, snapshot))
    emitted_queries = set()
    for entry in entries:
        for suggested in entry["queries"][:_MAX_QUERIES_PER_ENTRY]:
            if suggested in emitted_queries or _words(suggested) == _words(query):
                continue
            emitted_queries.add(suggested)
            label = "Try English entry terms without filters: " if filters else "Try English entry terms: "
            suggestions.append({"kind": "english_query", "label": label + suggested,
                                "query": suggested, "entry_id": entry["id"],
                                "request": {"tool": "search", "arguments": {**base, "query": suggested}}})
    notice = ("The query exceeded a search limit and was rejected before literal search. "
              "No search was run. Choose a shorter English query or an available question route; "
              "these optional choices do not establish a cause or select a method.") if rejected else (
              dictionary["empty_result_rule"] if empty else
              "These entry terms are optional discovery choices. Search used the original query; a wording match does not select a method or establish a cause.")
    return {
        "reason": "query_limit_exceeded" if rejected else "no_literal_matches" if empty else "entry_wording_help",
        "original_query": query, "effective_query": None if rejected else query, "active_filters": filters,
        "notice": notice,
        "dictionary": {"version": dictionary["dictionary_version"], "sha256": digest,
                       "binding": "serving_release", "source_path": "corpus/en/contracts/search-entry-terms.json"},
        "entry_mode": entry_mode,
        "entry_terms": [{"id": entry["id"], "definition": entry["definition"],
                         "boundary": entry["boundary"],
                         "source_sections": [section for section in entry["source_sections"]
                                             if section in available_sections]} for entry in entries],
        "suggestions": suggestions,
    }
