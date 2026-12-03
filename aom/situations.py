"""Optional pattern choices alongside literal search. Never rewrite or store a query."""
from functools import lru_cache
import json
from pathlib import Path
import re

from .common import canonical_bytes, sha256_bytes


RULES_PATH = Path(__file__).resolve().parents[1] / "corpus/en/contracts/pattern-situations.json"
MAX_CANDIDATES = 3
_WORDS = re.compile(r"[^\W_]+")
_RU = re.compile(r"[а-яё]", re.I)


def fit_digest(metadata):
    """Recheck suggestions when the source's meaning or application conditions change."""
    fields = ("title", "intended_use", "applicability", "receiving_result")
    return sha256_bytes(canonical_bytes([metadata.get(key) for key in fields]))


def _group(phrases):
    # Only reviewed dictionary words can have a trailing * for inflected forms.
    # The reader's query is plain text, never a regular expression.
    variants = []
    for phrase in phrases:
        terms = []
        for word in phrase.casefold().replace("ё", "е").split():
            stem = word.removesuffix("*")
            if not _WORDS.fullmatch(stem) or (word.endswith("*") and len(stem) < 3):
                raise ValueError("Invalid situation search term.")
            terms.append(re.escape(stem) + (r"[^ ]*" if word.endswith("*") else ""))
        if not terms:
            raise ValueError("Empty situation search term.")
        variants.append(" ".join(terms))
    if not variants:
        raise ValueError("Empty situation search group.")
    return re.compile(r"(?:^| )(?:" + "|".join(variants) + r")(?= |$)")


@lru_cache(maxsize=1)
def _index():
    """Cache only the release vocabulary. Match at least two distinct clues per rule."""
    resource = json.loads(RULES_PATH.read_bytes())
    if resource["schema_version"] != 1:
        raise ValueError("Unsupported situation vocabulary.")
    cards = resource["patterns"]
    for card in cards.values():
        if any(len(rule) < 2 for rule in card["rules"]):
            raise ValueError("A single clue cannot select a pattern.")
        card["rules"] = [tuple(map(_group, rule)) for rule in card["rules"]]
        if card.get("exclude"):
            card["exclude"] = _group(card["exclude"])
    for item in resource["clarifications"]:
        item["phrases"] = _group(item["phrases"])
    return cards, resource["clarifications"]


def _question(ids, cards, language):
    actions = [cards[uid]["focus"][language] for uid in ids]
    if language == "ru":
        return "Что нужно сделать в первую очередь — " + ", ".join(actions[:-1]) + " или " + actions[-1] + "?"
    return "What do you need to do first — " + ", ".join(actions[:-1]) + " or " + actions[-1] + "?"


def _rule_candidates(query, language, eligible):
    """Return ordered IDs and an optional question, never source text or links."""
    cards, clarifications = _index()
    words = " ".join(_WORDS.findall(query.casefold().replace("ё", "е")))
    usable = set()
    matches = {}
    for uid, card in cards.items():
        if uid not in eligible or fit_digest(eligible[uid]) != card["fit_sha256"]:
            continue
        if card.get("exclude") and card["exclude"].search(words):
            continue
        usable.add(uid)
        # Prefer more specific rules. Keep a single entry per pattern.
        strength = max((len(rule) for rule in card["rules"]
                        if all(group.search(words) for group in rule)), default=0)
        if strength:
            matches[uid] = strength

    if not matches:
        for item in clarifications:
            if set(item["units"]) <= usable and item["phrases"].search(words):
                return [], item["question"][language]

    ids = sorted(matches, key=lambda uid: -matches[uid])[:MAX_CANDIDATES]
    if len(ids) > 1:
        for item in clarifications:
            if set(ids) == set(item["units"]):
                return ids, item["question"][language]
        return ids, _question(ids, cards, language)
    return ids, None


def pattern_suggestions(query, snapshot, entries, *, topic=None):
    """Project suggestions from the same admitted edition as the literal search."""
    language = "ru" if _RU.search(query) else "en"
    eligible = {uid: e["metadata"] for uid, e in entries.items()
                if e["metadata"]["kind"] == "pattern" and e["metadata"]["publication"] == "AOM.Library"
                and (topic is None or topic in e["metadata"]["topics"])}
    try:
        ids, question = _rule_candidates(query, language, eligible)
    except (OSError, ValueError):
        # An unreadable or unsupported optional vocabulary is not a negative
        # match. Leave the literal results and existing working questions intact.
        return None
    # A matcher cannot supply titles, applicability conditions or read targets.
    result = {"language": language, "candidates": []}
    for uid in list(dict.fromkeys(i for i in ids if i in eligible))[:MAX_CANDIDATES]:
        meta = eligible[uid]
        result["candidates"].append({
            "unit": uid, "title": meta["title"], "when": meta["applicability"],
            "request": {"tool": "read_section", "arguments": {
                "publication": "AOM.Library", "section": uid, "expected_snapshot": snapshot}}
        })
    if question:
        return dict(result, status="clarify", question=question)
    if result["candidates"]:
        return dict(result, status="suggested")
    message = ("Для этой формулировки и выбранных фильтров подходящего паттерна не нашлось."
               if language == "ru" else "No pattern matched this situation under the current filters.")
    return dict(result, status="no_match", message=message)
