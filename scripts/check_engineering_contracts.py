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
         'search', 'read_pattern', 'read_section', 'read_materials', 'backlinks'}
KINDS = {'model', 'pattern', 'guide', 'tradeoff', 'case'}
OPERATIONAL = {'requires_result', 'continues_with', 'offers_alternative'}
HUMAN_FACE_BANLIST_RE = re.compile(
    r'(?i)(?:\b(?:receiving_result|method_fit|detail_level|read_section|read_materials|max_bytes|expected_snapshot|structuredContent|PolicyPin|access_log|include_guide)\b|data\.startup|Streamable HTTP|inquiry record|no JavaScript required)'
)
HUMAN_FACE_AUDIENCES = frozenset({'practitioner', 'agent_spec'})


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
    if request['tool'] == 'read_materials':
        normalized = dict(args, detail_level=args.get('detail_level', 'compact'),
                          max_bytes=args.get('max_bytes', 32768))
        return binding['tool'] != request['tool'] or any(
            binding.get(field) != normalized.get(field)
            for field in ('publication', 'units', 'detail_level', 'max_bytes'))
    return binding['tool'] != request['tool'] or any(
        binding.get(field) != args.get(field) for field in ('query', 'publication', 'kind', 'topic'))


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
        elif tool in ('get_table_of_contents', 'read_section', 'read_materials') and args['publication'] not in publications:
            expected_error = 'not_found'
        elif tool == 'search' and 'publication' in args and args['publication'] not in publications:
            expected_error = 'not_found'
        elif tool in ('read_pattern', 'read_section', 'backlinks'):
            uid = args.get('pattern_id', args.get('section', args.get('id')))
            if uid not in units:
                expected_error = 'not_found'
            elif tool == 'read_pattern' and units[uid]['kind'] != 'pattern':
                expected_error = 'invalid_argument'
                error = response.get('error', {})
                if error.get('details', {}).get('actual_kind') != units[uid]['kind']:
                    errors.append(f'{name}: wrong-kind error must identify the admitted material kind')
                corrected = {'publication': units[uid]['publication'], 'section': uid,
                             'expected_snapshot': context['snapshot']}
                corrected.update({key: args[key] for key in ('offset', 'limit', 'detail_level') if key in args})
                if error.get('next_request') != {'tool': 'read_section', 'arguments': corrected}:
                    errors.append(f'{name}: wrong-kind recovery changes the material, edition or reading options')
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
        if tool == 'read_materials':
            check_material_page(name, request, response, binding, bundle, units, errors)
        elif tool.startswith('read_'):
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
            if args.get('publication'):
                expected_ids = [i for i in expected_ids if units[i]['publication'] == args['publication']]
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
            if 'validation' in data:
                errors.append(f'{name}: corpus status includes a method-validation label')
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
        errors.append('fixtures do not cover exactly the eight planned operations')
    for sequence in bundle.get('material_read_sequences', []):
        exchanges = [cases[name]['exchange'] for name in sequence]
        for previous, following in zip(exchanges, exchanges[1:]):
            if previous['response']['data']['next_request'] != following['request']:
                errors.append(f'{sequence}: material sequence does not follow the exact next_request')
        if ('cursor' in exchanges[0]['request']['arguments']
                or not exchanges[-1]['response']['data']['complete']):
            errors.append(f'{sequence}: material sequence omits its beginning or completion')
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


def check_material_page(name, request, response, binding, bundle, units, errors):
    """Check constructed pages against canonical fixture bodies and declared cursors.

    Page boundaries are authored examples, not a production packing algorithm or
    a prediction of server cursor bytes. The oracle checks delivery invariants.
    """
    args, data = request['arguments'], response['data']
    normalized = {key: args[key] for key in ('publication', 'units', 'expected_snapshot')}
    normalized.update(detail_level=args.get('detail_level', 'compact'),
                      max_bytes=args.get('max_bytes', 32768))
    for key in ('publication', 'detail_level', 'max_bytes'):
        if not same_json(data[key], normalized[key]):
            errors.append(f'{name}: material batch changes {key}')
    if len(json.dumps(response, ensure_ascii=False).encode('utf-8')) > normalized['max_bytes']:
        errors.append(f'{name}: material batch exceeds its application JSON byte budget')
    position, offset = (binding['position'], binding['offset']) if binding else (0, 0)
    for index, item in enumerate(data['items']):
        if position >= len(args['units']) or item['id'] != args['units'][position]:
            errors.append(f'{name}: material items are missing, duplicated or out of request order')
            return
        uid = item['id']
        unit = units.get(uid)
        unavailable = unit is None or unit['publication'] != args['publication']
        expected_status = 'error' if unavailable else 'ok'
        if item['status'] != expected_status:
            errors.append(f'{name}: material item {uid} has incorrect status')
            return
        if unavailable:
            if item['error']['code'] != 'not_found':
                errors.append(f'{name}: unavailable material item must report not_found')
            position, offset = position + 1, 0
            continue
        read = item['data']
        end = offset + len(read['text'])
        complete = end == len(unit['text'])
        expected = {
            'id': uid, 'kind': unit['kind'], 'language': 'en', 'offset': offset,
            'text': unit['text'][offset:end], 'total_characters': len(unit['text']),
            'content_sha256': hashlib.sha256(unit['text'].encode('utf-8')).hexdigest(),
            'complete': complete, 'next_offset': None if complete else end,
        }
        for key, value in expected.items():
            if not same_json(read[key], value):
                errors.append(f'{name}: material item {uid} has incorrect read {key}')
        citation_errors(name, read['citation'], unit, errors)
        if not read['text'] and offset < len(unit['text']):
            errors.append(f'{name}: material item makes no text progress')
        if complete:
            position, offset = position + 1, 0
        else:
            offset = end
            if index != len(data['items']) - 1:
                errors.append(f'{name}: partial material must be the last item on its page')
    complete = position == len(args['units'])
    if data['complete'] != complete:
        errors.append(f'{name}: material batch loses items or has incorrect completion')
    following = data['next_request']
    if complete:
        if following is not None:
            errors.append(f'{name}: material batch continues after all requested items')
        return
    if following is None:
        errors.append(f'{name}: incomplete material batch is missing its continuation')
        return
    next_args = following['arguments']
    expected_args = dict(normalized, cursor=next_args['cursor'])
    next_binding = bundle['cursor_bindings'].get(next_args['cursor'])
    if (following['tool'] != 'read_materials' or next_args != expected_args
            or not next_binding or binding_mismatch(next_binding, request)
            or next_binding['snapshot'] != response['snapshot']
            or (next_binding['position'], next_binding['offset']) != (position, offset)):
        errors.append(f'{name}: material continuation changes identity, budget or text position')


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


def check_onboarding_scenarios(root):
    """Validate corpus/en/contracts/onboarding-scenarios.json (G-02) against selections/public.json."""
    errors = []
    scenarios_path = root / 'corpus/en/contracts/onboarding-scenarios.json'
    if not scenarios_path.is_file():
        return ['onboarding-scenarios.json: missing contract file'], 0
    doc = json.loads(scenarios_path.read_text(encoding='utf-8'))
    if not isinstance(doc, dict) or doc.get('format_version') != 'aom-onboarding-scenarios-v2':
        return ['onboarding-scenarios.json: unsupported format_version (expected aom-onboarding-scenarios-v2)'], 0
    scenarios = doc.get('scenarios', [])
    groups = doc.get('groups', [])
    aliases = doc.get('aliases', {})
    if not isinstance(scenarios, list) or not scenarios:
        return ['onboarding-scenarios.json: scenarios must be a non-empty list'], 0
    if not isinstance(groups, list) or not groups:
        errors.append('onboarding-scenarios.json: groups must be a non-empty list')
    if not isinstance(aliases, dict):
        errors.append('onboarding-scenarios.json: aliases must be an object')
        aliases = {}
    group_ids = set()
    for group in groups:
        if not isinstance(group, dict):
            errors.append('onboarding-scenarios.json: group entry must be an object')
            continue
        gid = group.get('id')
        if not isinstance(gid, str) or not gid.strip():
            errors.append('onboarding-scenarios.json: group missing non-empty id')
            continue
        if group.get('kind') not in {'core', 'role', 'industry'}:
            errors.append(f'group {gid!r}: invalid kind {group.get("kind")!r}')
        for field in ('slug', 'label'):
            if not isinstance(group.get(field), str) or not group[field].strip():
                errors.append(f'group {gid!r}: missing non-empty {field}')
        group_ids.add(gid)

    selection_path = root / 'selections/public.json'
    selection = json.loads(selection_path.read_text(encoding='utf-8'))
    units = {
        (entry.get('id') or entry['metadata']['id']): entry
        for entry in selection.get('units', [])
        if entry.get('metadata', {}).get('publication') == 'AOM.Library'
    }
    checker_root = str(Path(__file__).resolve().parents[1])
    if checker_root not in sys.path:
        sys.path.insert(0, checker_root)
    from aom.navigation import parse_sections
    from aom.scenarios import FIRST_TURN_MODES, PRIVACY_PROMPT_GUARD, SCENARIO_ID_RE, scenario_references

    parsed_sections = {}
    unit_bytes = {}

    def get_unit_data(uid):
        if uid not in unit_bytes:
            raw = (root / units[uid]['path']).read_bytes()
            unit_bytes[uid] = len(raw)
            text = raw.decode('utf-8')
            parsed_sections[uid] = {sec['id'] for sec in parse_sections(text, uid)}
        return unit_bytes[uid], parsed_sections[uid]

    def check_ref(sid, ref, label):
        parent_uid, sep, _ = ref.partition(':')
        if parent_uid not in units:
            errors.append(f'{sid}: {label} parent {parent_uid!r} is not in selections/public.json')
            return
        _, sec_ids = get_unit_data(parent_uid)
        if sep and ref not in sec_ids:
            errors.append(f'{sid}: {label} {ref!r} does not exist in {parent_uid}')

    seen_ids = set()
    for item in scenarios:
        if not isinstance(item, dict):
            errors.append('onboarding-scenarios.json: scenario entry must be an object')
            continue
        sid = item.get('id')
        if not isinstance(sid, str) or SCENARIO_ID_RE.fullmatch(sid) is None:
            errors.append(f'onboarding-scenarios.json: invalid scenario id {sid!r}')
            continue
        if sid in seen_ids:
            errors.append(f'onboarding-scenarios.json: duplicate scenario id {sid}')
            continue
        seen_ids.add(sid)
        if item.get('kind') not in {'core', 'role', 'industry'}:
            errors.append(f'{sid}: invalid kind {item.get("kind")!r}')
        if item.get('group') not in group_ids:
            errors.append(f'{sid}: unknown group {item.get("group")!r}')
        human_face = item.get('human_face')
        if not isinstance(human_face, dict):
            errors.append(f'{sid}: missing human_face object')
        else:
            for field in ('role_label', 'title', 'summary', 'deliverable_badge', 'action_label', 'visible_prompt_body', 'visible_demo_body'):
                val = human_face.get(field)
                if not isinstance(val, str) or not val.strip():
                    errors.append(f'{sid}: human_face missing non-empty {field}')
                elif HUMAN_FACE_BANLIST_RE.search(val):
                    errors.append(f'{sid}: human_face.{field} contains banned internal protocol term')
        agent_face = item.get('agent_face')
        if not isinstance(agent_face, dict):
            errors.append(f'{sid}: missing agent_face object')
            continue
        if agent_face.get('first_turn_mode') not in FIRST_TURN_MODES:
            errors.append(f'{sid}: unsupported first_turn_mode {agent_face.get("first_turn_mode")!r}')
        max_bytes = agent_face.get('recommended_max_bytes')
        if type(max_bytes) is not int or not 4096 <= max_bytes <= 131072:
            errors.append(f'{sid}: recommended_max_bytes out of bounds')
        entry_section = agent_face.get('entry_section', '')
        if not isinstance(entry_section, str) or not entry_section:
            errors.append(f'{sid}: missing entry_section')
        else:
            check_ref(sid, entry_section, 'entry_section')
        rec_units = agent_face.get('recommended_units', [])
        if not isinstance(rec_units, list) or not rec_units:
            errors.append(f'{sid}: recommended_units must be a non-empty list')
        else:
            total_rec_bytes = 0
            for uid in rec_units:
                if uid not in units:
                    errors.append(f'{sid}: recommended unit {uid!r} is not in selections/public.json')
                else:
                    size, _ = get_unit_data(uid)
                    total_rec_bytes += size
            if type(max_bytes) is int and total_rec_bytes >= max_bytes:
                errors.append(f'{sid}: recommended_units ({total_rec_bytes} B) exceed recommended_max_bytes ({max_bytes} B)')
        template = agent_face.get('my_case_template', '')
        if not isinstance(template, str) or PRIVACY_PROMPT_GUARD not in template:
            errors.append(f'{sid}: my_case_template is missing exact Privacy Note guard')
        demo = agent_face.get('demo_prompt', '')
        if not isinstance(demo, str) or not demo.strip():
            errors.append(f'{sid}: demo_prompt must be non-empty')
        for ref in scenario_references(item):
            if ref != entry_section and ref not in rec_units:
                check_ref(sid, ref, 'prompt reference')
    for alias, target in aliases.items():
        if not isinstance(alias, str) or SCENARIO_ID_RE.fullmatch(alias) is None:
            errors.append(f'onboarding-scenarios.json: invalid alias {alias!r}')
        elif alias in seen_ids:
            errors.append(f'onboarding-scenarios.json: alias {alias!r} collides with a canonical scenario id')
        elif target not in seen_ids:
            errors.append(f'onboarding-scenarios.json: alias {alias!r} points to unknown scenario {target!r}')
    return errors, len(scenarios)


def _walk_strings(value, path='$'):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _walk_strings(item, f'{path}/{key}')
    elif isinstance(value, list):
        for idx, item in enumerate(value):
            yield from _walk_strings(item, f'{path}/{idx}')


def check_unit_human_faces(root):
    """Validate corpus/en/contracts/unit-human-faces.json and scenario human_face banlist (G-04)."""
    errors = []
    faces_path = root / 'corpus/en/contracts/unit-human-faces.json'
    if not faces_path.is_file():
        return ['unit-human-faces.json: missing contract file'], 0
    doc = json.loads(faces_path.read_text(encoding='utf-8'))
    if not isinstance(doc, dict) or doc.get('format_version') != 'aom-unit-human-faces-v1':
        return ['unit-human-faces.json: unsupported format_version (expected aom-unit-human-faces-v1)'], 0
    if doc.get('publication') != 'AOM.Library':
        errors.append(f'unit-human-faces.json: unexpected publication {doc.get("publication")!r}')
    face_units = doc.get('units')
    if not isinstance(face_units, dict) or not face_units:
        return errors + ['unit-human-faces.json: units must be a non-empty object'], 0

    selection_path = root / 'selections/public.json'
    selection = json.loads(selection_path.read_text(encoding='utf-8'))
    public_ids = {
        (entry.get('id') or entry['metadata']['id'])
        for entry in selection.get('units', [])
        if entry.get('metadata', {}).get('publication') == 'AOM.Library'
    }
    face_ids = set(face_units)
    missing_ids = sorted(public_ids - face_ids)
    extra_ids = sorted(face_ids - public_ids)
    if missing_ids:
        errors.append(f'unit-human-faces.json: missing public unit IDs: {", ".join(missing_ids)}')
    if extra_ids:
        errors.append(f'unit-human-faces.json: unexpected unit IDs not in selections/public.json: {", ".join(extra_ids)}')

    scenarios_path = root / 'corpus/en/contracts/onboarding-scenarios.json'
    scenario_ids = set()
    if scenarios_path.is_file():
        scenarios_doc = json.loads(scenarios_path.read_text(encoding='utf-8'))
        for item in scenarios_doc.get('scenarios', []):
            if isinstance(item, dict) and isinstance(item.get('id'), str):
                scenario_ids.add(item['id'])
                human_face = item.get('human_face')
                if isinstance(human_face, dict):
                    for path, text in _walk_strings(human_face, f'scenarios/{item["id"]}/human_face'):
                        match = HUMAN_FACE_BANLIST_RE.search(text)
                        if match:
                            errors.append(f'onboarding-scenarios.json: {path} matches banlist term {match.group(0)!r}')

    for uid, entry in sorted(face_units.items()):
        if not isinstance(entry, dict):
            errors.append(f'unit-human-faces.json: {uid} entry must be an object')
            continue
        if entry.get('audience') not in HUMAN_FACE_AUDIENCES:
            errors.append(f'unit-human-faces.json: {uid} has invalid audience {entry.get("audience")!r}')
        for field in ('human_rubric', 'when_you_need_this', 'what_you_get'):
            val = entry.get(field)
            if not isinstance(val, str) or not val.strip():
                errors.append(f'unit-human-faces.json: {uid} missing non-empty {field}')
        minutes = entry.get('reading_minutes')
        if type(minutes) is not int or minutes <= 0:
            errors.append(f'unit-human-faces.json: {uid} reading_minutes must be a positive integer')
        paired = entry.get('paired_scenario_id')
        if paired is not None and (not isinstance(paired, str) or paired not in scenario_ids):
            errors.append(f'unit-human-faces.json: {uid} has invalid paired_scenario_id {paired!r}')

    for path, text in _walk_strings(doc, 'unit-human-faces'):
        match = HUMAN_FACE_BANLIST_RE.search(text)
        if match:
            errors.append(f'unit-human-faces.json: {path} matches banlist term {match.group(0)!r}')

    return errors, len(face_units)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        schema, bundle, relations = load(args.root)
        errors = check_bundle(schema, bundle, relations)
        scenario_errors, scenario_count = check_onboarding_scenarios(args.root)
        errors.extend(scenario_errors)
        face_errors, face_count = check_unit_human_faces(args.root)
        errors.extend(face_errors)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'Contract package could not be checked: {exc}', file=sys.stderr)
        return 1
    print(json.dumps({'scope':'synthetic application schemas and invariants only',
                      'operations':len(TOOLS),'exchanges':len(bundle['cases']),
                      'scenarios':scenario_count,
                      'unit_human_faces':face_count,
                      'errors':errors,'server_conformance':'not_run'}, indent=2))
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
