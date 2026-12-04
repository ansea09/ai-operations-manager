"""Literal search terms, phrase ranking and canonical Markdown excerpts.

Snippets are discovery aids, not rewritten methods. Full reads keep their
canonical bytes, including front matter, independent of this presentation.
"""
from __future__ import annotations

from itertools import combinations
import re
import unicodedata

SNIPPET_LIMIT = 240
_WORDS = re.compile(r"[^\W_]+")
_NON_ASCII_WORD = re.compile(r"[^\x00-\x7f\W_]")
_FRONT_MATTER = re.compile(r"\A\ufeff?[ \t]*---[ \t]*\r?\n.*?^[ \t]*---[ \t]*(?:\r?\n|\Z)", re.M | re.S)


def search_terms(query):
    """Deduplicate exact literal terms; SQLite retains its own token semantics."""
    return list(dict.fromkeys(term.lower() for term in _WORDS.findall(query)))


def search_phrase_query(terms):
    """Any adjacent literal pair is ranking evidence, never an extra candidate.

    The terms have already been tokenized and deduplicated by search_terms.
    NEAR(..., 0) recognizes adjacency in either order using SQLite's token
    semantics. All unordered pairs make the signal invariant to AND-term order.
    A single MATCH checks the alternatives, bounded by the request's 32 terms
    (496 pairs), without transferring candidate bodies to Python.
    """
    return " OR ".join('NEAR("' + left + '" "' + right + '", 0)'
                       for left, right in combinations(sorted(terms), 2))


def _fold(word):
    # Used only to locate an excerpt, never to broaden the SQL result set.
    if word.isascii():
        return word.lower()
    return "".join(c for c in unicodedata.normalize("NFD", word.casefold())
                   if not unicodedata.combining(c))


def _paragraphs(text):
    text = _FRONT_MATTER.sub("", text, count=1)
    lines, preferred = [], False
    for line in text.splitlines():
        if re.fullmatch(r'\s*<a id="[A-Za-z][A-Za-z0-9._:-]*"></a>\s*', line):
            continue
        heading = re.match(r"^\s{0,3}#{1,6}\s+(.+)", line)
        if not line.strip() or heading or re.match(r"^\s*(```|~~~)", line):
            if lines:
                yield " ".join(lines), preferred
                lines = []
            if heading:
                preferred = heading[1].strip().rstrip("#").strip().casefold() in {
                    "use this when", "when to use", "applicability"}
        else:
            lines.append(line.strip())
    if lines:
        yield " ".join(lines), preferred


class SectionLookup:
    """Authored addresses for one verified snapshot. Never persist a reader's query."""

    def __init__(self, sections):
        self.addresses = {}
        self.headings = {}
        for uid, rows in sections.items():
            seen = set()
            for row in rows:
                self.addresses[row["id"]] = row
                # Aliases open by their own ID. Show the same passage only once.
                if row["start"] not in seen:
                    seen.add(row["start"])
                    title = self._normalize(row["title"])
                    self.headings.setdefault(title, {}).setdefault(uid, []).append(row)

    @staticmethod
    def _normalize(title):
        return " ".join(title.casefold().split())

    def matches(self, query):
        if row := self.addresses.get(query):
            return {row["parent_unit"]: [row]}
        return self.headings.get(self._normalize(query), {})


def make_snippet(text, terms):
    """Prefer a matching paragraph; fall back to applicability or first prose.

    Whitespace is collapsed for display. Query terms rank paragraphs by distinct
    coverage, with applicability as a tie-breaker. No invented summary is added.
    Only a selected result's already verified canonical body is inspected.
    """
    wanted = {_fold(t) for t in terms}
    ascii_pattern = (
        re.compile(r"(?<![^\W_])(?:" + "|".join(re.escape(w) for w in sorted(wanted, key=len, reverse=True)) + r")(?![^\W_])", re.ASCII | re.IGNORECASE)
        if wanted and all(w.isascii() for w in wanted)
        else None
    )
    best, best_hits, best_score = "", [], (-1, False)
    for paragraph, preferred in _paragraphs(text):
        if not wanted:
            hits = []
            score = (0, preferred)
        elif ascii_pattern is not None and not _NON_ASCII_WORD.search(paragraph):
            hits = [(match.start(), match.end(), match[0].lower())
                    for match in ascii_pattern.finditer(paragraph)]
            score = (len({hit[2] for hit in hits}), preferred)
        else:
            hits = []
            seen = set()
            for match in _WORDS.finditer(paragraph):
                folded = _fold(match[0])
                if folded in wanted:
                    hits.append((match.start(), match.end(), folded))
                    seen.add(folded)
            score = (len(seen), preferred)
        if score > best_score:
            best, best_hits, best_score = paragraph, hits, score
            if not wanted and preferred:
                break
    if len(best) <= SNIPPET_LIMIT:
        return best
    # Leave room for both ellipses and retain context before the first match.
    width = SNIPPET_LIMIT - 2
    # A match near the paragraph end still needs a useful amount of context.
    start = min(max(0, (best_hits[0][0] if best_hits else 0) - 60),
                len(best) - width)
    if start:
        boundary = best.find(" ", start, start + 60)
        if boundary >= 0:
            start = boundary + 1
    end = min(len(best), start + width)
    if end < len(best):
        boundary = best.rfind(" ", start, end)
        if boundary > start:
            end = boundary
    return ("…" if start else "") + best[start:end] + ("…" if end < len(best) else "")
