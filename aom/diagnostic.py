"""Selection views derived from bounded tables in exact canonical guide text.

The reserved ``diagnostic-`` section prefix defines route format v1; the
``diagnostic-routes`` section is its directory. Conditions are authored text,
not executable predicates or findings about a caller's enterprise.
"""
from __future__ import annotations
import re

from .common import AOMError
from .constraints import valid_identifier
from .navigation import parse_sections

ROUTE_SCHEMA = 'aom-diagnostic-routes-v1'
LEGACY_INDEX_RULES = 'sqlite-fts5-unicode61-v1'
INDEX_RULES = 'sqlite-fts5-unicode61-diagnostic-projection-v2'
TEXT_FIELDS = ('question_answered', 'result_and_use', 'fit_conditions',
               'exclusion_conditions', 'discriminating_question',
               'branch_consequences', 'reuse_or_stop')
FIELDS = frozenset((*TEXT_FIELDS, 'method_refs', 'example_section'))


def _invalid():
    raise AOMError('invalid_argument', 'Canonical diagnostic route structure or reference is invalid.')


def parse_routes(text, unit_id):
    """Parse one two-column Field/Content table per explicitly anchored route.

    No YAML/code-fence pseudo-anchors, implicit headings, source mutation or
    mutable side files. Existing guides without reserved routes yield no view.
    """
    sections = parse_sections(text, unit_id)
    by_id = {section['id']: section for section in sections}
    prefix = unit_id + ':diagnostic-'
    chosen = [section for section in sections
              if section['id'].startswith(prefix) and section['id'] != prefix + 'routes']
    if not chosen or prefix + 'routes' not in by_id:
        return []
    if len(chosen) > 32:
        _invalid()
    routes = []
    for section in chosen:
        table, rows = [], []
        for line in text[section['heading_start']:section['end']].splitlines():
            if line.lstrip().startswith(('```', '~~~')):
                _invalid()
            if line.strip().startswith('|'):
                table.append(line.strip())
            elif table:
                rows.append(table)
                table = []
        if table:
            rows.append(table)
        if len(rows) != 1:
            _invalid()
        cells = []
        for line in rows[0]:
            if not line.endswith('|'):
                _invalid()
            pair = [cell.strip() for cell in line[1:-1].split('|')]
            if len(pair) != 2:
                _invalid()
            cells.append(pair)
        if (len(cells) != len(FIELDS) + 2 or cells[0] != ['Field', 'Content']
                or any(re.fullmatch(r':?-{3,}:?', part) is None for part in cells[1])):
            _invalid()
        fields = {}
        for name, value in cells[2:]:
            name = name.strip('`')
            if name not in FIELDS or name in fields or not value or len(value) > 2048:
                _invalid()
            fields[name] = value
        if set(fields) != FIELDS:
            _invalid()
        refs = [value.strip() for value in fields.pop('method_refs').split(',')]
        if (not refs or len(refs) > 16 or len(set(refs)) != len(refs)
                or any(not valid_identifier(value) for value in refs)):
            _invalid()
        example = fields.pop('example_section')
        target = by_id.get(example)
        if (target is None or not example.startswith(unit_id + ':contrast-')
                or target['start'] < section['end'] and target['end'] > section['start']):
            _invalid()
        routes.append({'id': section['id'], 'title': section['title'], **fields,
                       'method_refs': refs, 'example_section': example,
                       'start': section['start'], 'end': section['end']})
    return routes


def validate_routes(text, unit, units, unavailable=()):
    """Check references against the same snapshot, including known unavailable IDs."""
    routes = parse_routes(text, unit['id'])
    absent = set(unavailable)
    if routes and unit['kind'] != 'guide':
        _invalid()
    for route in routes:
        for uid in route['method_refs']:
            target = units.get(uid)
            if target is None:
                if uid not in absent:
                    _invalid()
            elif target['publication'] != unit['publication']:
                _invalid()
    return routes


def route_request(publication, route, snapshot):
    return {'tool': 'get_table_of_contents', 'arguments': {
        'publication': publication, 'route': route, 'expected_snapshot': snapshot}}


def summary(route, publication, snapshot):
    return {key: route[key] for key in ('id', 'title', 'question_answered', 'result_and_use')} | {
        'detail_request': route_request(publication, route['id'], snapshot)}


def without_receiving_result(text):
    """Drop one top-level scalar from the opening YAML block, retaining all prose."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != '---':
        return text
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == '---'), None)
    if end is None:
        return text
    # Compare the mapping's indentation, so nested fields and scalar examples survive.
    root = next((line for line in lines[1:end] if line.strip() and not line.lstrip().startswith('#')), '')
    indent = len(root) - len(root.lstrip(' '))
    for start in range(1, end):
        line = lines[start]
        if line.startswith(' ' * indent) and re.match(
                r'''(?:receiving_result|'receiving_result'|"receiving_result")[ \t]*:''', line[indent:]):
            stop = start + 1
            while stop < end and (not lines[stop].strip() or lines[stop].startswith(' ' * (indent + 1))):
                stop += 1
            while stop > start + 1 and not lines[stop - 1].strip():
                stop -= 1
            return ''.join(lines[:start] + lines[stop:])
    return text


def search_text(text, unit_id, rules, metadata=None):
    """Keep discovery-only content out of method-search ranking.

    Canonical bodies remain exact. Historical editions without admitted
    receiving-result metadata retain their original projection under either rule.
    """
    if metadata and 'receiving_result' in metadata:
        text = without_receiving_result(text)
    if rules == LEGACY_INDEX_RULES:
        return text
    if rules != INDEX_RULES:
        _invalid()
    sections = parse_sections(text, unit_id)
    if not any(s['id'] == unit_id + ':diagnostic-routes' for s in sections):
        return text
    spans = sorted((s['start'], s['end']) for s in sections
                   if s['id'].startswith((unit_id + ':diagnostic-', unit_id + ':contrast-')))
    parts, position = [], 0
    for start, end in spans:
        if end <= position:
            continue
        parts.append(text[position:max(start, position)])
        parts.append('\n\n')
        position = end
    parts.append(text[position:])
    return ''.join(parts)
