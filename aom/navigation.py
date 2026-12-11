"""Derived navigation over exact canonical Markdown; no source rewriting.

Only explicit, unit-qualified anchors create addresses. Heading containment,
source lines and character ranges are views of the admitted body, not new
snapshot identity fields. Legacy unanchored bodies remain completely readable.
"""
from __future__ import annotations

import posixpath
import re
from urllib.parse import quote, unquote, urlencode, urlsplit

from .common import AOMError
from .constraints import valid_section_identifier

_ANCHOR = re.compile(r'^\s{0,3}<a\s+id=["\']([^"\']+)["\']\s*>\s*</a>\s*$')
_HEADING = re.compile(r'^\s{0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$')
_FENCE = re.compile(r'^\s{0,3}(`{3,}|~{3,})(.*)$')
_FRONT = re.compile(r'\A\ufeff?[ \t]*---[ \t]*\r?\n.*?^[ \t]*---[ \t]*(?:\r?\n|\Z)', re.M | re.S)
_INLINE_LINK = re.compile(r'(?<![!\\])\[([^\[\]\n]+)\]\(([^\s()]+)\)')
_INLINE_CODE = re.compile(r'(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)')


def prose_start(text):
    match = _FRONT.match(text)
    return match.end() if match else 0


def source_range(text, start, end):
    """Code-point positions are zero-based/end-exclusive; lines are one-based."""
    return {'start_character': start, 'end_character': end,
            'line_start': text.count('\n', 0, start) + 1,
            'line_end': text.count('\n', 0, max(start, end - 1)) + 1}


def source_target(source_path, paths, destination):
    """Resolve an authored relative destination in the admitted catalogue."""
    if not source_path or not isinstance(destination, str):
        return None
    if any(ord(char) < 32 for char in destination) or '\\' in destination:
        return None
    try:
        parsed = urlsplit(destination)
    except ValueError:
        return None
    if parsed.scheme or parsed.netloc or parsed.path.startswith('/') or parsed.query:
        return None
    path = (posixpath.normpath(posixpath.join(posixpath.dirname(source_path), unquote(parsed.path)))
            if parsed.path else source_path)
    row = paths.get(path)
    return (row, unquote(parsed.fragment)) if row else None


def inline_source_links(text, line_start):
    """Find inline links in canonical prose without a renderer dependency."""
    start = prose_start(text) if line_start == 1 else 0
    fence = None
    for number, line in enumerate(text[start:].splitlines(), line_start + text[:start].count('\n')):
        marker = _FENCE.fullmatch(line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= fence[1] and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = (marker[1][0], len(marker[1]))
            continue
        if line.startswith(('    ', '\t')):
            continue
        for match in _INLINE_LINK.finditer(_INLINE_CODE.sub('', line)):
            yield number, match[1], match[2]


def section_request(publication, section, snapshot):
    return {'tool': 'read_section', 'arguments': {
        'publication': publication, 'section': section, 'expected_snapshot': snapshot}}


def parse_sections(text, unit_id):
    """Return explicit section/alias addresses and their exact bounded spans.

    Anchors must precede an ATX h2-h6 heading (blank lines and aliases may
    intervene). All headings end same-or-deeper preceding sections, including
    unanchored headings. Code fences and YAML cannot manufacture addresses.
    """
    nodes, pending, seen = [], [], set()
    boundary = prose_start(text)
    position = 0
    fence = None
    for line in text.splitlines(keepends=True):
        start, position = position, position + len(line)
        if start < boundary:
            continue
        stripped = line.rstrip('\r\n')
        marker = _FENCE.fullmatch(stripped)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= fence[1] and not marker[2].strip():
                fence = None
            continue
        if marker:
            if pending:
                raise AOMError('invalid_argument', 'A section anchor must immediately precede its heading.')
            fence = (marker[1][0], len(marker[1]))
            continue
        anchor = _ANCHOR.fullmatch(stripped)
        if anchor:
            identifier = anchor[1]
            if not valid_section_identifier(identifier) or ':' not in identifier or identifier.split(':', 1)[0] != unit_id:
                raise AOMError('invalid_argument', 'An authored section address must belong to its exact unit.')
            if identifier in seen:
                raise AOMError('invalid_argument', 'Duplicate authored section address.')
            seen.add(identifier)
            pending.append((identifier, start))
            continue
        heading = _HEADING.fullmatch(stripped)
        if heading:
            level = len(heading[1])
            if pending and level < 2:
                raise AOMError('invalid_argument', 'An authored section address requires a level-two or deeper heading.')
            nodes.append({'ids': [item[0] for item in pending],
                          'start': pending[0][1] if pending else start,
                          'heading_start': start, 'level': level,
                          'title': heading[2].strip()})
            pending = []
        elif pending and stripped.strip():
            raise AOMError('invalid_argument', 'A section anchor must immediately precede its heading.')
    if pending:
        raise AOMError('invalid_argument', 'A section anchor has no heading.')
    result = []
    # Corpus units are bounded; a monotone stack avoids a quadratic heading scan.
    stack = []
    for node in nodes:
        while stack and stack[-1]['level'] >= node['level']:
            stack.pop()['end'] = node['start']
        stack.append(node)
    for node in stack:
        node['end'] = len(text)
    for node in nodes:
        for identifier in node['ids']:
            result.append({'id': identifier, 'key': identifier, 'title': node['title'],
                           'level': node['level'], 'parent_unit': unit_id,
                           'start': node['start'], 'end': node['end'],
                           'heading_start': node['heading_start']})
    return result


def select_text(text, unit_id, section, through=None, sections=None):
    """Select the original substring; offsets applied later are selection-local."""
    if section == unit_id:
        if through is not None:
            raise AOMError('invalid_argument', 'A range requires explicit start and end section addresses.')
        return text, source_range(text, 0, len(text))
    if section.split(':', 1)[0] != unit_id:
        raise AOMError('not_found', 'Section not found.')
    indexed = {s['id']: s for s in (sections if sections is not None else parse_sections(text, unit_id))}
    first = indexed.get(section)
    if first is None:
        raise AOMError('not_found', 'Section not found.')
    last = first
    if through is not None:
        if through.split(':', 1)[0] != unit_id or ':' not in through:
            raise AOMError('invalid_argument', 'A range must stay within one unit.')
        last = indexed.get(through)
        if last is None:
            raise AOMError('not_found', 'Range ending section not found.')
        if last['start'] < first['start']:
            raise AOMError('invalid_argument', 'A range ending section precedes its start.')
    return text[first['start']:last['end']], source_range(text, first['start'], last['end'])


def public_url(origin, unit, snapshot, section=None, through=None):
    if origin is None:
        return None
    query = {'publication': unit['publication'], 'snapshot': snapshot}
    if through is not None:
        query['through'] = through
    return origin.rstrip('/') + '/unit/' + quote(section or unit['id'], safe='') + '?' + urlencode(query)


def source_locator(unit, snapshot, section=None, origin=None):
    result = {'publication': unit['publication'], 'section': section or unit['id'], 'expected_snapshot': snapshot}
    url = public_url(origin, unit, snapshot, section)
    if url:
        result['url'] = url
    return result


def citation(unit, entry, snapshot, *, origin=None, section=None, through=None, span=None):
    result = dict(unit['citation'], section=section or unit['id'],
                  snapshot=snapshot, source_path=entry['path'])
    if span:
        result.update(line_start=span['line_start'], line_end=span['line_end'])
    if through:
        result['through'] = through
    url = public_url(origin, unit, snapshot, section, through)
    if url:
        result['url'] = url
    return result


def matching_section(text, snippet, sections):
    """Locate only a demonstrable original snippet; never guess from ranking."""
    needle = snippet.strip('…').strip()
    if not needle:
        return None
    expression = r'\s+'.join(re.escape(part) for part in needle.split())
    match = re.search(expression, text[prose_start(text):])
    if not match:
        return None
    start = prose_start(text) + match.start()
    end = prose_start(text) + match.end()
    containing = [s for s in sections if s['start'] <= start and end <= s['end']]
    return max(containing, key=lambda s: s['level']) if containing else None


def external_url(reference):
    try:
        value = urlsplit(reference)
        return value.scheme in {'https', 'http'} and bool(value.netloc) and not value.username and not value.password
    except ValueError:
        return False
