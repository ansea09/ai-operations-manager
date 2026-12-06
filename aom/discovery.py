"""Authored, bounded search recovery; never an implicit query expansion.

The dictionary is a versioned serving resource distributed with this release.
Its version and digest are reported separately from the immutable corpus
snapshot. Only routes verified in that snapshot become actionable requests.
"""
from __future__ import annotations

from functools import lru_cache
import hashlib
import json
import posixpath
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


def discovery_sources():
    dictionary = _dictionary()[0]
    sources = {}
    for row in dictionary["routes"] + dictionary["working_questions"]:
        uid, _, subsection = row["section"].partition(":")
        sources[uid] = bool(subsection) or sources.get(uid, False)
    return sources


def profile_route(topic):
    if not topic:
        return None
    return next((route for route in question_routes()
                 if route.get("topic") == topic or topic in route.get("former_topics", ())), None)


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


@lru_cache(maxsize=1)
def _question_word_forms():
    return {variant: base for base, variants in _dictionary()[0]["word_forms"].items()
            for variant in variants}


def _word_sequence(value):
    # Boundary spaces make a contiguous phrase exact, including at either end.
    forms = _question_word_forms()
    return " " + " ".join(forms.get(word, word) for word in _words(value)) + " "


@lru_cache(maxsize=1)
def _question_index():
    """Compile authored phrases once; never cache a reader's question."""
    def phrases(values):
        return tuple(_word_sequence(value) for value in values)

    index = []
    for card in _dictionary()[0]["working_questions"]:
        clues = [tuple(phrases(group) for group in rule) for rule in card["clues"]]
        index.append((card, phrases(card["phrases"]), clues, phrases(card["exclude"])))
    return index


def _matching_questions(query):
    words = _word_sequence(query)

    def has_any(phrases):
        return any(phrase in words for phrase in phrases)

    for card, aliases, clues, excluded in _question_index():
        if has_any(excluded):
            continue
        if has_any(aliases) or any(all(has_any(group) for group in rule) for rule in clues):
            yield card


def work_question_match(query):
    return next(_matching_questions(query), None) is not None


def _read_section(section, snapshot):
    return {"tool": "read_section", "arguments": {
        "publication": "AOM.Library", "section": section, "expected_snapshot": snapshot}}


SOFTWARE_OVERVIEW = "OM.G09:software-subprofiles"


def software_decisions(text, entries, addresses, snapshot):
    """Project question links from the selected overview, never from another edition."""
    paths = {e["path"]: e["metadata"] for e in entries.values()
             if e["metadata"]["publication"] == "AOM.Library"}
    origin = entries["OM.G09"]["path"]
    choices = []
    for line in text.splitlines():
        match = re.fullmatch(r"- \[([^\]]+\?)\]\(([^\s)]+)\) (.+)", line)
        if not match:
            continue
        label, destination, result = match.groups()
        path, _, fragment = destination.partition("#")
        path = posixpath.normpath(posixpath.join(posixpath.dirname(origin), path)) if path else origin
        target = paths.get(path)
        if not target or target["kind"] not in {"guide", "pattern"}:
            continue
        uid = target["id"]
        if fragment and addresses.get(fragment, {}).get("parent_unit") != uid:
            continue
        request = _read_section(fragment or uid, snapshot)
        request["arguments"]["detail_level"] = "compact"
        choices.append({"label": label, "result": result, "kind": target["kind"], "request": request})
    return choices


def kind_label(kind, *, plural=True):
    singular = "Worked example" if kind == "case" else kind.capitalize()
    return singular + ("s" if plural else "")


_FALLBACK_SOFTWARE_SUBPROFILES = (
    ('OM.G13', 'What can we promise this customer?'),
    ('OM.G14', 'Should we invest in a change for this customer group?'),
    ('OM.G18', 'How should we use flow and DORA metrics?'),
)


def software_subprofiles(units, snapshot, decisions=None):
    """Offer only software decision guides readable in this publication and edition."""
    if decisions is not None:
        candidates, seen = [], set()
        for entry in decisions:
            if entry.get('kind') != 'guide':
                continue
            uid = entry['request']['arguments']['section'].split(':', 1)[0]
            if uid != 'OM.G09' and uid not in seen:
                seen.add(uid)
                candidates.append((uid, entry['label']))
    else:
        candidates = _FALLBACK_SOFTWARE_SUBPROFILES
    choices = []
    for uid, question in candidates:
        unit = units.get(uid)
        if unit and unit['publication'] == 'AOM.Library' and unit['kind'] == 'guide':
            choices.append({'question': question, 'label': unit['title'], 'request': _read_section(uid, snapshot)})
    return choices


def work_question_routes(query, available_sections, snapshot, *, units, kind=None, topic=None):
    """Offer grounded routes separately from literal retrieval, respecting active filters."""
    def matches_filters(unit):
        return (not kind or unit["kind"] == kind) and (not topic or topic in unit["topics"])

    routes = []
    for card in _matching_questions(query):
        section = card["section"]
        if section not in available_sections:
            continue
        choices = []
        for choice in card["choices"]:
            uid = choice["unit"]
            unit = units.get(uid)
            if unit is None or unit["publication"] != "AOM.Library":
                continue
            if not matches_filters(unit):
                continue
            choices.append({**choice, "title": unit["title"], "request": _read_section(uid, snapshot)})
        route = {"section": section, "question": card["question"], "check": card["check"],
                 "request": _read_section(section, snapshot), "choices": choices}
        guide = card.get("decision_guide")
        if guide and guide["section"] in available_sections:
            unit = units.get(guide["section"].partition(":")[0])
            if unit and unit["publication"] == "AOM.Library" and (choices or matches_filters(unit)):
                route["decision_guide"] = {"label": guide["label"],
                                           "request": _read_section(guide["section"], snapshot)}
        source = units.get(section.partition(":")[0])
        standalone = (card.get("standalone") and source and source["publication"] == "AOM.Library"
                      and matches_filters(source))
        if choices or "decision_guide" in route or standalone:
            routes.append(route)
            if len(routes) >= _MAX_ENTRY_GROUPS:
                break
    return routes


def situation_entries(available_sections, snapshot):
    """Two optional starting points, each admitted by its canonical section in this edition."""
    starts = (("OM.G04:start-observation", "Describe what is happening"),
              ("OM.G04:start-proposed-change", "Check a proposed change"))
    choices = [{"label": label, "request": _read_section(section, snapshot)}
               for section, label in starts if section in available_sections]
    if choices:
        return {"scope": "publication", "selection": "reader_choice", "choices": choices}


def browse_questions(available_sections, snapshot):
    """An unranked publication directory, independent of submitted wording and filters."""
    choices = [{"label": card["question"], "request": _read_section(card["section"], snapshot)}
               for card in _dictionary()[0]["working_questions"] if card["section"] in available_sections]
    if choices:
        return {"scope": "publication", "selection": "reader_choice", "choices": choices}


def recovery_needed(query, *, empty):
    return empty or bool(_matching_entries(query, _dictionary()[0]))


def _question_route(route, snapshot):
    return {"kind": "question_route", "label": route["label"],
            "publication": "AOM.Library", "section": route["section"],
            "request": _read_section(route["section"], snapshot)}


def _retry(kind, label, args, count=None):
    suggestion = {"kind": kind, "label": label, "request": {"tool": "search", "arguments": args}}
    if count is not None:
        noun = "material" if count == 1 else "materials"
        suggestion.update(label=f"{label} ({count} {noun})", total_matches=count)
    return suggestion


def profile_filter_context(args, snapshot, *, available_sections, rejected=False, counts=None):
    """Offer a pinned guide when present and an explicit retry across topics."""
    topic = args.get("topic")
    route = profile_route(topic)
    if not route:
        return None
    guide_available = route["section"] in available_sections
    suggestions = [_question_route(route, snapshot)] if guide_available else []
    notice = (f"The {topic} topic locates its application guide and does not include every method applicable to this work."
              if guide_available else f"The application guide for {topic} is unavailable in this snapshot.")
    if topic in route.get("former_topics", ()):
        notice = (f"The {topic} filter was retired. Plant stock and line-side supply are covered by "
                  f"{route['topic']}. Literal search uses the filter as submitted." if guide_available else notice)
    count = counts["kind" if "kind" in args else "all"] if counts is not None else None
    if not rejected and count != 0:
        retry_args = {key: value for key, value in args.items() if key not in ("topic", "cursor")}
        retry_args["expected_snapshot"] = snapshot
        retry_args.setdefault("detail_level", "compact")
        retry_args.setdefault("limit", 20)
        suggestions.insert(0, _retry("retry_without_profile_filter",
                                     "Retry the same query without the profile filter", retry_args, count))
    return {
        "topic": topic, "role": "profile_locator",
        "notice": notice + " Removing this topic keeps the same query and any other filters.",
        "suggestions": suggestions,
    }


def search_recovery(args, snapshot, *, empty, available_sections, rejected=False, counts=None):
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
    if "publication" in args:
        base["publication"] = args["publication"]
    if empty and filters and not rejected:
        retry = {**base, "query": query}
        if counts is not None and len(filters) == 2:
            if counts["kind"]:
                label = "Remove the topic and keep " + kind_label(args["kind"]).lower()
                suggestions.append(_retry("retry_without_topic", label, {**retry, "kind": args["kind"]}, counts["kind"]))
            if counts["topic"]:
                label = "Remove the material type and keep " + args["topic"].replace("-", " ")
                suggestions.append(_retry("retry_without_kind", label, {**retry, "topic": args["topic"]}, counts["topic"]))
        if counts is None or counts["all"]:
            suggestions.append(_retry("retry_without_filters", "Retry the same query without filters",
                                      retry, counts["all"] if counts is not None else None))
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
    if selected_profile:
        context = profile_filter_context(args, snapshot, available_sections=available_sections,
                                         rejected=rejected, counts=counts)
        offered = [suggestion["request"] for suggestion in context["suggestions"]]
        suggestions = [suggestion for suggestion in suggestions if suggestion["request"] not in offered]
    notice = ("The query exceeded a search limit and was rejected before literal search. "
              "No search was run. Choose a shorter English query or an available question route; "
              "these optional choices do not establish a cause or select a method.") if rejected else (
              dictionary["empty_result_rule"] if empty else
              "These entry terms are optional discovery choices. Search used the original query; a wording match does not select a method or establish a cause.")
    if empty and filters and counts is not None and not counts["all"]:
        notice = ("These words also match no materials without filters. Try a shorter English question "
                  "or choose a working question below.")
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
