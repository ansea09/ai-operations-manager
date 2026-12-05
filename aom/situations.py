"""Optional bilingual situation choices alongside literal search. Never rewrite or store a query."""
from contextlib import closing
from functools import lru_cache
import json
from pathlib import Path
import re
import sqlite3

from .common import canonical_bytes, sha256_bytes
from .discovery import profile_route


RULES_PATH = Path(__file__).resolve().parents[1] / "corpus/en/contracts/pattern-situations.json"
MAX_CANDIDATES = 3
_WORDS = re.compile(r"[^\W_]+")
_RU = re.compile(r"[а-яё]", re.I)

_EN_STOP = frozenset({
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with", "by", "from", "at", "as",
    "is", "are", "was", "were", "be", "been", "being", "it", "its", "this", "that", "these", "those",
    "we", "our", "us", "you", "your", "they", "their", "them", "can", "could", "should", "would",
    "will", "shall", "may", "might", "must", "do", "does", "did", "have", "has", "had", "how",
    "what", "when", "where", "which", "who", "why", "if", "not", "no", "nor", "but", "into", "onto",
    "over", "under", "about", "after", "before", "between", "across", "through", "during", "without",
    "within", "than", "then", "so", "such", "more", "most", "some", "any", "all", "only", "own",
    "same", "too", "very", "just", "also", "best", "good", "new", "other", "another", "work",
})

_RU_STOP = frozenset({
    "и", "в", "во", "не", "что", "он", "на", "я", "с", "со", "как", "а", "то", "все", "она", "так",
    "его", "но", "да", "ты", "к", "у", "же", "вы", "за", "бы", "по", "только", "ее", "мне", "было",
    "вот", "от", "меня", "еще", "нет", "о", "из", "ему", "теперь", "когда", "даже", "ну", "вдруг",
    "ли", "если", "уже", "или", "ни", "быть", "был", "него", "до", "вас", "нибудь", "опять", "уж",
    "вам", "ведь", "там", "потом", "себя", "ничего", "ей", "может", "они", "тут", "где", "есть",
    "надо", "ней", "для", "мы", "тебя", "их", "чем", "была", "сам", "чтоб", "без", "будто", "чего",
    "раз", "тоже", "себе", "под", "будет", "ж", "тогда", "кто", "этот", "того", "потому", "этого",
    "какой", "совсем", "ним", "здесь", "этом", "один", "почти", "мой", "тем", "чтобы", "нее",
    "сейчас", "были", "куда", "зачем", "всех", "никогда", "можно", "при", "наконец", "два", "об",
    "другой", "хоть", "после", "над", "больше", "тот", "через", "эти", "нас", "про", "всего", "них",
    "какая", "много", "разве", "три", "эту", "моя", "впрочем", "хорошо", "свою", "этой", "перед",
    "иногда", "лучше", "чуть", "том", "нельзя", "такой", "им", "более", "всегда", "конечно", "всю",
    "между", "лишь", "нужно", "как", "это", "наш", "наша", "наши", "ваш", "ваша", "ваши", "при",
    "еще", "вообще", "просто", "очень", "какие", "каким", "каких", "если", "почему", "хотим",
})

_RU_SUFFIXES = (
    "иями", "ями", "ами", "иях", "ях", "ах", "ость", "ение", "ание", "ться", "тся",
    "ого", "его", "ому", "ему", "ыми", "ими", "ою", "ею", "ую", "юю", "ая", "яя",
    "ое", "ее", "ые", "ие", "ый", "ий", "ой", "ей", "ов", "ев", "ом", "ем", "ам", "ям",
    "ют", "ут", "ет", "ит", "ат", "ят", "ал", "ял", "ил", "ел", "ли", "ла", "ло",
    "ть", "ся", "сь", "а", "я", "у", "ю", "ы", "и", "е", "о", "ь", "й",
)


def fit_digest(metadata):
    """Recheck suggestions when the source's meaning or application conditions change."""
    fields = ("title", "intended_use", "applicability", "receiving_result")
    return sha256_bytes(canonical_bytes([metadata.get(key) for key in fields]))


def _ru_stem(word):
    """Deterministic lightweight Russian inflection stemmer for SQLite FTS5 indexing and query matching."""
    w = word.casefold().replace("ё", "е")
    if len(w) <= 4 or not _RU.search(w):
        return w
    for suffix in _RU_SUFFIXES:
        if w.endswith(suffix) and len(w) - len(suffix) >= 4:
            w = w[:-len(suffix)]
            break
    if w.endswith("енн") and len(w) - 3 >= 4:
        return w[:-3]
    if w.endswith("н") and len(w) - 1 >= 5:
        return w[:-1]
    return w


def _normalize_ru_text(text):
    tokens = []
    for raw in _WORDS.findall(text.casefold().replace("ё", "е")):
        if raw in _RU_STOP or len(raw) < 2:
            continue
        tokens.append(_ru_stem(raw) if _RU.search(raw) else raw)
    return " ".join(tokens)


def _query_tokens(query):
    """Return deduplicated (en_tokens, ru_tokens) with stopwords stripped."""
    en_tokens, ru_tokens = [], []
    seen_en, seen_ru = set(), set()
    for raw in _WORDS.findall(query.casefold().replace("ё", "е")):
        if len(raw) < 2:
            continue
        if _RU.search(raw):
            if raw not in _RU_STOP:
                stem = _ru_stem(raw)
                if stem not in seen_ru:
                    seen_ru.add(stem)
                    ru_tokens.append(stem)
        elif raw.isascii():
            if raw not in _EN_STOP and raw not in seen_en:
                seen_en.add(raw)
                en_tokens.append(raw)
    return en_tokens, ru_tokens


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
    """Cache only the release vocabulary. Never cache a reader's query."""
    raw = RULES_PATH.read_bytes()
    vocab_sha256 = sha256_bytes(raw)
    resource = json.loads(raw)
    if resource["schema_version"] != 2:
        raise ValueError("Unsupported situation vocabulary.")
    cards = resource["units"]
    for card in cards.values():
        if "rules" in card:
            if any(len(rule) < 2 for rule in card["rules"]):
                raise ValueError("A single clue cannot select a unit.")
            card["rules"] = [tuple(map(_group, rule)) for rule in card["rules"]]
        else:
            card["rules"] = []
        if card.get("exclude"):
            card["exclude"] = _group(card["exclude"])
    for item in resource["clarifications"]:
        item["phrases"] = _group(item["phrases"])
    return cards, resource["clarifications"], vocab_sha256


def situation_index_rows(units, admitted_entries):
    """Build deterministic situation_cards and situation_index rows for admitted AOM.Library units."""
    try:
        cards, _, vocab_sha256 = _index()
    except (OSError, ValueError):
        return [], []
    entry_by_id = {e["id"]: e for e in admitted_entries}
    card_rows, fts_rows = [], []
    for unit in units:
        uid = unit["id"]
        if unit["publication"] != "AOM.Library" or uid not in cards:
            continue
        card = cards[uid]
        meta = entry_by_id[uid]["metadata"]
        if fit_digest(meta) != card["fit_sha256"] or meta["kind"] != card["kind"]:
            continue
        card_rows.append((uid, meta["kind"], card["fit_sha256"], vocab_sha256))
        en_text = card.get("en_terms", "")
        ru_text = _normalize_ru_text(card.get("ru_terms", ""))
        fts_rows.append((uid, en_text, ru_text))
    return card_rows, fts_rows


def _bm25_candidates(en_tokens, ru_tokens, eligible, usable, vocab_sha256, cards, index_path=None):
    """Query prebuilt SQLite situation_index (or ephemeral memory fallback) with >= 2 distinct token hits."""
    if not en_tokens and not ru_tokens:
        return []

    def _run(connection):
        ranked = []
        for col, tokens in (("en_text", en_tokens), ("ru_text", ru_tokens)):
            if not tokens:
                continue
            min_hits = 2 if len(tokens) >= 2 else 1
            # For a single token, require at least 5 chars to avoid generic 3-4 letter noise.
            if min_hits == 1 and len(tokens[0]) < 5:
                continue
            or_expr = " OR ".join(f'{col} : "' + t.replace('"', '""') + '"' for t in tokens)
            hit_exprs = [f'{col} : "' + t.replace('"', '""') + '"' for t in tokens]
            hit_sum = " + ".join(
                "CASE WHEN situation_index.rowid IN (SELECT rowid FROM situation_index "
                "WHERE situation_index MATCH ?) THEN 1 ELSE 0 END" for _ in hit_exprs
            )
            sql = (
                "SELECT situation_index.id, (" + hit_sum + ") AS hits, bm25(situation_index) AS score "
                "FROM situation_index "
                "JOIN situation_cards AS c ON c.id = situation_index.id "
                "WHERE situation_index MATCH ? AND (" + hit_sum + ") >= ? "
                "ORDER BY hits DESC, score ASC, situation_index.id ASC LIMIT 12"
            )
            rows = connection.execute(sql, (*hit_exprs, or_expr, *hit_exprs, min_hits)).fetchall()
            for uid, hits, score in rows:
                if uid in usable and uid in eligible:
                    # Single-token matches need a strong IDF score (very specific domain term).
                    if hits == 1 and score > -3.5:
                        continue
                    ranked.append((uid, hits, score))
        ranked.sort(key=lambda row: (-row[1], row[2], row[0]))
        return list(dict.fromkeys(row[0] for row in ranked))

    if index_path is not None and Path(index_path).is_file():
        with closing(sqlite3.connect(Path(index_path).resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            conn.execute("PRAGMA query_only=ON")
            has_table = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='situation_cards'"
            ).fetchone()
            if has_table:
                row = conn.execute("SELECT vocab_sha256 FROM situation_cards LIMIT 1").fetchone()
                if row and row[0] == vocab_sha256:
                    return _run(conn)

    # Ephemeral fallback when called without a store (e.g. unit tests) or on an older snapshot index.
    with closing(sqlite3.connect(":memory:")) as conn:
        conn.execute("CREATE TABLE situation_cards (id TEXT PRIMARY KEY, kind TEXT NOT NULL, fit_sha256 TEXT NOT NULL, vocab_sha256 TEXT NOT NULL)")
        conn.execute("CREATE VIRTUAL TABLE situation_index USING fts5(id UNINDEXED, en_text, ru_text, tokenize='porter unicode61')")
        for uid in sorted(usable):
            card = cards[uid]
            conn.execute("INSERT INTO situation_cards VALUES (?,?,?,?)", (uid, eligible[uid]["kind"], card["fit_sha256"], vocab_sha256))
            conn.execute("INSERT INTO situation_index VALUES (?,?,?)", (uid, card.get("en_terms", ""), _normalize_ru_text(card.get("ru_terms", ""))))
        return _run(conn)


def _select_candidates(query, language, eligible, index_path=None):
    """Return ordered IDs and an optional clarification question, never source text or links."""
    cards, clarifications, vocab_sha256 = _index()
    words = " ".join(_WORDS.findall(query.casefold().replace("ё", "е")))
    usable = set()
    rule_matches = {}
    for uid, card in cards.items():
        if uid not in eligible or fit_digest(eligible[uid]) != card["fit_sha256"]:
            continue
        if card.get("exclude") and card["exclude"].search(words):
            continue
        usable.add(uid)
        strength = max((len(rule) for rule in card["rules"]
                        if all(group.search(words) for group in rule)), default=0)
        if strength:
            rule_matches[uid] = strength

    # Curated ambiguity fork with no resolved rule match: ask the clarifying question directly.
    if not rule_matches:
        for item in clarifications:
            if set(item["units"]) <= usable and item["phrases"].search(words):
                return [], item["question"][language]

    rule_ids = sorted(rule_matches, key=lambda uid: (-rule_matches[uid], uid))

    # Curated competing fork when multiple pattern rules include an exact fork pair.
    if len(rule_ids) > 1:
        top_rule_set = set(rule_ids[:MAX_CANDIDATES])
        for item in clarifications:
            if set(item["units"]).issubset(top_rule_set):
                pair = [uid for uid in rule_ids if uid in item["units"]][:MAX_CANDIDATES]
                return pair, item["question"][language]

    en_tokens, ru_tokens = _query_tokens(query)
    bm25_ids = _bm25_candidates(en_tokens, ru_tokens, eligible, usable, vocab_sha256, cards, index_path=index_path)

    # Reciprocal Rank Fusion: curated rule matches carry higher weight, supplemented by bilingual BM25.
    scores = {}
    for rank, uid in enumerate(rule_ids, start=1):
        scores[uid] = scores.get(uid, 0.0) + 2.0 / (60.0 + rank)
    for rank, uid in enumerate(bm25_ids, start=1):
        scores[uid] = scores.get(uid, 0.0) + 1.0 / (60.0 + rank)

    ids = sorted(scores, key=lambda uid: (-scores[uid], uid))[:MAX_CANDIDATES]
    return ids, None


def situation_suggestions(query, snapshot, entries, *, index_path=None, topic=None, kind=None):
    """Project bilingual situation suggestions from the same admitted edition as the literal search."""
    language = "ru" if _RU.search(query) else "en"
    across_library = topic is not None and profile_route(topic) is not None
    eligible = {
        uid: e["metadata"] for uid, e in entries.items()
        if e["metadata"]["publication"] == "AOM.Library"
        and (kind is None or e["metadata"]["kind"] == kind)
        and (topic is None or across_library or topic in e["metadata"]["topics"])
    }
    try:
        ids, question = _select_candidates(query, language, eligible, index_path=index_path)
    except (OSError, ValueError, sqlite3.Error):
        # An unreadable or unsupported optional vocabulary is not a negative
        # match. Leave the literal results and existing working questions intact.
        return None

    result = {"language": language, "candidates": []}
    if across_library:
        result["matched_across_library"] = True
    for uid in list(dict.fromkeys(i for i in ids if i in eligible))[:MAX_CANDIDATES]:
        meta = eligible[uid]
        candidate = {
            "unit": uid,
            "kind": meta["kind"],
            "title": meta["title"],
            "when": meta["applicability"],
            "request": {"tool": "read_section", "arguments": {
                "publication": "AOM.Library", "section": uid, "expected_snapshot": snapshot}},
        }
        if meta.get("receiving_result"):
            candidate["work_product"] = meta["receiving_result"]
        result["candidates"].append(candidate)

    if question:
        return dict(result, status="clarify", question=question)
    if result["candidates"]:
        return dict(result, status="suggested")
    message = (
        "Для этой формулировки и выбранных фильтров подходящего материала не нашлось."
        if language == "ru"
        else "No material matched this situation under the current filters."
    )
    return dict(result, status="no_match", message=message)


# Compatibility alias for internal callers during migration.
pattern_suggestions = situation_suggestions
