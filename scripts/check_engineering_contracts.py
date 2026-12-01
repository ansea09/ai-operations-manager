#!/usr/bin/env python3
"""Check the authored application schema subset and synthetic exchange invariants.

This is not a general JSON Schema implementation, MCP client, server simulator,
or runtime conformance test. Unsupported schema keywords fail explicitly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

SUPPORTED = {'$schema', '$id', 'title', 'description', '$defs', '$ref', 'type',
             'properties', 'required', 'additionalProperties', 'items',
             'enum', 'const', 'oneOf', 'anyOf', 'not', 'minimum', 'minLength', 'pattern',
             'minItems', 'maxItems', 'uniqueItems'}
TOOLS = {'get_corpus_status', 'list_publications', 'get_table_of_contents',
         'search', 'read_pattern', 'read_section', 'backlinks'}
KINDS = {'model', 'pattern', 'guide', 'tradeoff', 'case'}
OPERATIONAL = {'requires_result', 'continues_with', 'offers_alternative'}


def schema_support(schema, path='$'):
    errors = []
    if not isinstance(schema, dict):
        return [f'{path}: schema must be an object in this checked subset']
    for key in set(schema) - SUPPORTED:
        errors.append(f'{path}: unsupported schema keyword {key}')
    for key in ('properties', '$defs'):
        for name, child in schema.get(key, {}).items():
            errors.extend(schema_support(child, f'{path}/{key}/{name}'))
    if 'items' in schema:
        errors.extend(schema_support(schema['items'], f'{path}/items'))
    if 'not' in schema:
        errors.extend(schema_support(schema['not'], f'{path}/not'))
    for key in ('oneOf', 'anyOf'):
        for n, child in enumerate(schema.get(key, [])):
            errors.extend(schema_support(child, f'{path}/{key}/{n}'))
    return errors


def same_json(left, right):
    # JSON booleans must not pass an integer enum/constant check.
    return type(left) is type(right) and left == right


def validate(value, schema, root, path='$'):
    """Evaluate only the documented keywords used by the committed schema."""
    if '$ref' in schema:
        ref = schema['$ref']
        if not ref.startswith('#/$defs/') or ref.count('/') != 2:
            return [f'{path}: unsupported reference {ref}']
        target = root.get('$defs', {}).get(ref.split('/')[-1])
        if target is None:
            return [f'{path}: missing reference {ref}']
        return validate(value, target, root, path)
    errors = []
    if 'not' in schema and not validate(value, schema['not'], root, path):
        errors.append(f'{path}: forbidden schema matched')
    for key in ('oneOf', 'anyOf'):
        if key in schema:
            matches = sum(not validate(value, child, root, path) for child in schema[key])
            if (key == 'oneOf' and matches != 1) or (key == 'anyOf' and matches == 0):
                errors.append(f'{path}: {key} matched {matches} branches')
    expected = schema.get('type')
    types = {'object': dict, 'array': list, 'string': str, 'integer': int,
             'boolean': bool, 'null': type(None)}
    if expected is not None and (expected not in types or type(value) is not types[expected]):
        return errors + [f'{path}: expected {expected}']
    if 'const' in schema and not same_json(value, schema['const']):
        errors.append(f'{path}: constant mismatch')
    if 'enum' in schema and not any(same_json(value, item) for item in schema['enum']):
        errors.append(f'{path}: value outside enum')
    if type(value) is dict:
        properties = schema.get('properties', {})
        for key in schema.get('required', []):
            if key not in value:
                errors.append(f'{path}: missing {key}')
        if schema.get('additionalProperties') is False:
            for key in value.keys() - properties.keys():
                errors.append(f'{path}: unexpected {key}')
        for key, item in value.items():
            if key in properties:
                errors.extend(validate(item, properties[key], root, f'{path}/{key}'))
    if type(value) is list:
        if len(value) < schema.get('minItems', 0) or len(value) > schema.get('maxItems', len(value)):
            errors.append(f'{path}: array length outside bounds')
        if schema.get('uniqueItems') and any(same_json(item, other)
                for n, item in enumerate(value) for other in value[:n]):
            errors.append(f'{path}: duplicate array item')
        if 'items' in schema:
            for n, item in enumerate(value):
                errors.extend(validate(item, schema['items'], root, f'{path}/{n}'))
    if type(value) is str:
        if len(value) < schema.get('minLength', 0):
            errors.append(f'{path}: string too short')
        if 'pattern' in schema and re.search(schema['pattern'], value) is None:
            errors.append(f'{path}: pattern mismatch')
    if type(value) is int and value < schema.get('minimum', value):
        errors.append(f'{path}: below minimum')
    return errors


def binding_mismatch(binding, request):
    args = request['arguments']
    return binding['tool'] != request['tool'] or any(
        binding.get(field) != args.get(field) for field in ('query', 'kind', 'topic'))


def check_bundle(schema, bundle, relation_types):
    errors = schema_support(schema)
    if errors:
        return errors
    units = {u['id']: u for u in bundle['canonical_units']}
    cases = {c['id']: c for c in bundle['cases']}
    if len(units) != len(bundle['canonical_units']):
        errors.append('canonical units: duplicate ID')
    if len(cases) != len(bundle['cases']):
        errors.append('cases: duplicate ID')
    if {u['kind'] for u in units.values()} != KINDS:
        errors.append('canonical units must exercise all five supported kinds')
    if set(units) & set(bundle['unavailable_ids']):
        errors.append('non-admitted fixture ID appears in visible canonical units')
    publications = {p['id']: p for p in bundle['publications']}
    tools_seen = set()

    for case in cases.values():
        name = case['id']
        exchange = case['exchange']
        request, response = exchange['request'], exchange['response']
        context = case['context']
        args = request['arguments']
        tool = request['tool']
        tools_seen.add(tool)
        request_errors = validate(request, schema['$defs']['request'], schema)
        if bool(request_errors) == case['request_schema_valid']:
            errors.append(f'{name}: unexpected request schema outcome')
        response_errors = validate(response, schema['$defs']['response'], schema)
        errors.extend(f'{name}: {e}' for e in response_errors)
        try:
            text_object = json.loads(exchange['text_response'])
            if json.dumps(text_object, sort_keys=True) != json.dumps(response, sort_keys=True):
                errors.append(f'{name}: textual and structured response values differ')
        except (ValueError, TypeError):
            errors.append(f'{name}: textual response is not the specified readable JSON representation')
        if response_errors:
            continue  # The remaining checks require the declared response shape.
        if response['tool'] != tool:
            errors.append(f'{name}: response tool differs from request')
        if response['snapshot'] != context['snapshot']:
            errors.append(f'{name}: response does not identify the serving snapshot')
        expected_error = None
        binding = bundle['cursor_bindings'].get(args.get('cursor'))
        if request_errors:
            expected_error = 'invalid_argument'
        elif args.get('expected_snapshot', context['snapshot']) != context['snapshot']:
            expected_error = 'snapshot_mismatch'
        elif 'cursor' in args and binding is None:
            expected_error = 'invalid_argument'
        elif binding and binding['snapshot'] != context['snapshot']:
            expected_error = 'snapshot_mismatch'
        elif binding and binding_mismatch(binding, request):
            expected_error = 'invalid_argument'
        elif tool == 'search' and context['index_state'] != 'healthy':
            expected_error = 'unavailable'
        elif tool in ('get_table_of_contents', 'read_section') and args['publication'] not in publications:
            expected_error = 'not_found'
        elif tool in ('read_pattern', 'read_section', 'backlinks'):
            uid = args.get('pattern_id', args.get('section', args.get('id')))
            if uid not in units or (tool == 'read_pattern' and units[uid]['kind'] != 'pattern'):
                expected_error = 'not_found'
            elif tool == 'read_section' and units[uid]['publication'] != args['publication']:
                expected_error = 'not_found'
            elif tool.startswith('read_') and args.get('offset', 0) > len(units[uid]['text']):
                expected_error = 'invalid_argument'
        actual_error = response.get('error', {}).get('code')
        if actual_error != expected_error:
            errors.append(f'{name}: error classification {actual_error!r}, expected {expected_error!r}')
        if response['status'] == 'error':
            continue
        data = response['data']
        if tool.startswith('read_'):
            uid = args.get('pattern_id', args.get('section'))
            if uid not in units:
                continue
            unit = units[uid]
            offset = args.get('offset', 0)
            end = min(len(unit['text']), offset + args.get('limit', len(unit['text'])))
            checks = {
                'id': uid, 'kind': unit['kind'], 'offset': offset,
                'text': unit['text'][offset:end], 'total_characters': len(unit['text']),
                'content_sha256': hashlib.sha256(unit['text'].encode('utf-8')).hexdigest(),
                'complete': end == len(unit['text']),
                'next_offset': None if end == len(unit['text']) else end,
            }
            for key, expected in checks.items():
                if not same_json(data[key], expected):
                    errors.append(f'{name}: incorrect read {key}')
            citation_errors(name, data['citation'], unit, errors)
        elif tool == 'search':
            # This is a fixed synthetic oracle, not a production search algorithm.
            expected_ids = sorted(units) if args['query'] == 'synthetic' else []
            if args.get('kind'):
                expected_ids = [i for i in expected_ids if units[i]['kind'] == args['kind']]
            if args.get('topic'):
                expected_ids = [i for i in expected_ids if args['topic'] in units[i]['topics']]
            position = binding['position'] if binding else 0
            stop = position + args.get('limit', len(expected_ids))
            expected_page = expected_ids[position:stop]
            if [e['id'] for e in data['results']] != expected_page:
                errors.append(f'{name}: synthetic search page differs from expected visible IDs')
            check_next(name, data['next_cursor'], stop, len(expected_ids), request, context, bundle, errors)
            for entry in data['results']:
                if entry['id'] not in units:
                    errors.append(f'{name}: search exposes unavailable ID')
                    continue
                unit = units[entry['id']]
                if entry['kind'] != unit['kind'] or entry['title'] != unit['title']:
                    errors.append(f'{name}: search changes title or kind')
                if entry['snippet'] not in unit['text']:
                    errors.append(f'{name}: search snippet is not canonical content')
                citation_errors(name, entry['citation'], unit, errors)
        elif tool == 'list_publications':
            position = binding['position'] if binding else 0
            expected = sorted(publications.values(), key=lambda p: p['id'])
            stop = position + args.get('limit', len(expected))
            if data['publications'] != expected[position:stop]:
                errors.append(f'{name}: publication page/order differs from canonical fixture catalog')
            check_next(name, data['next_cursor'], stop, len(expected), request, context, bundle, errors)
        elif tool == 'get_table_of_contents':
            expected = [{'id':u['id'], 'title':u['title'], 'kind':u['kind']}
                        for u in sorted(units.values(), key=lambda u:u['id'])
                        if u['publication'] == args['publication']]
            if data != {'publication':args['publication'], 'sections':expected}:
                errors.append(f'{name}: table of contents changes IDs, titles, kinds or order')
        elif tool == 'get_corpus_status':
            if data['completeness']['available_units'] != len(units):
                errors.append(f'{name}: status count differs from visible fixture units')
            if data['validation']['status'] != 'not_run' or data['validation']['evidence_refs']:
                errors.append(f'{name}: synthetic status invents executed server validation')
        elif tool == 'backlinks':
            if data['id'] != args['id']:
                errors.append(f'{name}: backlinks changed the queried ID')
            for link in data['links']:
                if link['target'] != args['id'] or link['source'] not in units:
                    errors.append(f'{name}: backlink direction or visible source is wrong')
                    continue
                citation_errors(name, link['citation'], units[link['source']], errors)
                if link['kind'] == 'literal_mention':
                    if link['excerpt'] not in units[link['source']]['text']:
                        errors.append(f'{name}: literal mention is not present in the canonical source')
                else:
                    rule = relation_types['types'][link['relation_type']]
                    if units[link['source']]['kind'] not in rule['source_kinds'] or units[link['target']]['kind'] not in rule['target_kinds']:
                        errors.append(f'{name}: authored relation has incompatible endpoint kinds')
                    if link['relation_type'] in OPERATIONAL and not all(link.get(k) for k in ('condition','result','reuse_or_stop')):
                        errors.append(f'{name}: operational relation loses its use conditions')
    if tools_seen != TOOLS:
        errors.append('fixtures do not cover exactly the seven planned operations')
    for sequence in bundle['read_sequences']:
        rows = [cases[i]['exchange']['response'] for i in sequence]
        identity = {(r['snapshot'],r['data']['id'],r['data']['content_sha256']) for r in rows}
        if len(identity) != 1:
            errors.append(f'{sequence}: read sequence mixes snapshot, unit or hash')
            continue
        offset = 0
        for n, row in enumerate(rows):
            data = row['data']
            if data['offset'] != offset:
                errors.append(f'{sequence}: overlap or gap between read portions')
            offset += len(data['text'])
            if data['complete'] != (n == len(rows)-1):
                errors.append(f'{sequence}: premature or missing completion')
        joined = ''.join(r['data']['text'] for r in rows)
        unit = units[rows[0]['data']['id']]
        if joined.encode('utf-8') != unit['text'].encode('utf-8'):
            errors.append(f'{sequence}: concatenated UTF-8 bytes differ from canonical text')
    return errors


def citation_errors(name, citation, unit, errors):
    if (citation['publication'],citation['section'],citation['unit_version']) != (unit['publication'],unit['id'],unit['version']):
        errors.append(f'{name}: citation identity or version differs from canonical unit')
    if citation['source_refs'] != ['fixture:original-synthetic-text']:
        errors.append(f'{name}: synthetic citation invents source evidence')


def check_next(name, cursor, stop, total, request, context, bundle, errors):
    if stop >= total:
        if cursor is not None:
            errors.append(f'{name}: unexpected continuation after final page')
        return
    binding = bundle['cursor_bindings'].get(cursor)
    if not binding or binding['position'] != stop or binding['snapshot'] != context['snapshot'] or binding_mismatch(binding, request):
        errors.append(f'{name}: continuation does not preserve snapshot, query, filters and position')


def load(root):
    return (json.loads((root/'schemas/application-contract.schema.json').read_text()),
            json.loads((root/'contracts/fixtures/application-exchanges.json').read_text()),
            json.loads((root/'corpus/contracts/relation-types.json').read_text()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        schema, bundle, relations = load(args.root)
        errors = check_bundle(schema, bundle, relations)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'Contract package could not be checked: {exc}', file=sys.stderr)
        return 1
    print(json.dumps({'scope':'synthetic application schemas and invariants only',
                      'operations':len(TOOLS),'exchanges':len(bundle['cases']),
                      'errors':errors,'server_conformance':'not_run'}, indent=2))
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
