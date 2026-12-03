#!/usr/bin/env python3
"""Freeze selected constructed cases for the installed release-client controller; run no AI."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'docs/trials/semantic-cases.md'
ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,79}\Z')
UNIT = re.compile(r'OM\.[A-Z][0-9]{2}\Z')


def select(catalog, selected):
    raw = catalog.read_bytes()
    blocks = re.findall(r'^```json\n(.*?)^```\s*$', raw.decode('utf-8'), re.MULTILINE | re.DOTALL)
    if len(blocks) != 1:
        raise ValueError('Expected one JSON case catalog.')
    data = json.loads(blocks[0])
    if data.get('schema') != 1 or not isinstance(data.get('cases'), list) or not data['cases']:
        raise ValueError('Unsupported case catalog.')
    shared = data.get('shared_criteria')
    if (not isinstance(shared, dict) or not shared or
            not all(isinstance(k, str) and k.strip() and isinstance(v, str) and v.strip()
                    for k, v in shared.items())):
        raise ValueError('Missing shared review criteria.')
    cases = {}
    for case in data['cases']:
        if (not isinstance(case, dict) or set(case) != {'id', 'question_ru', 'required_reads', 'criteria'}
                or not isinstance(case['id'], str) or not ID.fullmatch(case['id']) or case['id'] in cases
                or not isinstance(case['question_ru'], str) or not case['question_ru'].strip()
                or not isinstance(case['criteria'], dict) or not case['criteria']
                or not all(isinstance(k, str) and k.strip() and isinstance(v, str) and v.strip()
                           for k, v in case['criteria'].items())
                or not isinstance(case['required_reads'], list) or not case['required_reads']
                or not all(isinstance(u, str) and UNIT.fullmatch(u) for u in case['required_reads'])):
            raise ValueError('Invalid or duplicate semantic case.')
        if set(shared) & case['criteria'].keys():
            raise ValueError('Shared review criteria must not be overridden by a case.')
        cases[case['id']] = {**case, 'criteria': {**case['criteria'], **shared}}
    if not selected or len(set(selected)) != len(selected) or not set(selected) <= cases.keys():
        raise ValueError('Select distinct known cases explicitly.')
    return {'catalog_sha256': hashlib.sha256(raw).hexdigest(), 'selected_cases': selected,
            'cases': [cases[key] for key in selected]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=CATALOG)
    parser.add_argument('--case', action='append', required=True, dest='cases')
    parser.add_argument('--output', type=Path, required=True, help='New private plan file, outside the source tree.')
    args = parser.parse_args()
    plan = select(args.catalog, args.cases)
    output = args.output.resolve()
    if output.is_relative_to(ROOT):
        parser.error('Keep a release plan outside the source checkout.')
    raw = (json.dumps(plan, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    with output.open('xb') as stream:
        stream.write(raw)
    print(json.dumps({'status': 'plan_prepared', 'plan_sha256': hashlib.sha256(raw).hexdigest(),
                      'selected_cases': args.cases, 'model_turns': 0}))


if __name__ == '__main__':
    main()
