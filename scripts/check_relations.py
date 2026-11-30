#!/usr/bin/env python3
"""Check the declared relation contract; prose compatibility still needs review.

The frontmatter reader deliberately accepts the corpus's flat relation records,
not arbitrary YAML. Unsupported serialization is reported instead of ignored.
"""
import argparse
import json
from pathlib import Path
import re
import sys


def relation_records(meta):
    if '\nrelations:\n' not in '\n'+meta:
        raise ValueError('missing relations block')
    block=('\n'+meta).split('\nrelations:\n',1)[1]
    block=re.split(r'\n[a-z_]+:',block,maxsplit=1)[0]
    rows=[]
    for line in block.splitlines():
        if not line.strip():
            continue
        new=re.fullmatch(r'  - type: (\S+)',line)
        if new:
            rows.append({'type':new[1]});continue
        field=re.fullmatch(r'    ([a-z_]+): (.+)',line)
        if not rows or not field or field[1] in rows[-1]:
            raise ValueError('unsupported or duplicate relation field')
        rows[-1][field[1]]=field[2]
    return rows


def validate_relations(units, planned_kinds, dictionary, contracts):
    errors=[];edges={};kinds={**planned_kinds,**{k:v['kind'] for k,v in units.items()}}
    if dictionary.get('schema_version')!=1 or dictionary.get('execution_status')!='not_an_execution_engine':
        errors.append('invalid relation dictionary version or execution status')
    types=dictionary.get('types',{})
    operational=dictionary.get('operational_fields',[])
    if set(operational)!={'condition','result','reuse_or_stop'}:
        errors.append('operational relation fields must preserve condition, result and reuse/stop')
    for name,definition in types.items():
        for field in ('source_to_target','use_rule'):
            if not isinstance(definition.get(field),str) or not definition[field].strip():
                errors.append(f'{name}: missing {field}')
        if not isinstance(definition.get('operational'),bool):
            errors.append(f'{name}: missing operational meaning')
        for field in ('source_kinds','target_kinds'):
            values=definition.get(field)
            if not isinstance(values,list) or not values or not set(values)<= {'model','pattern','guide','tradeoff','case'}:
                errors.append(f'{name}: invalid {field}')
    for source,unit in units.items():
        for row in unit['relations']:
            label=f"{source}/{row.get('type')}->{row.get('target')}"
            definition=types.get(row.get('type'))
            if definition is None:
                errors.append(label+': unknown relation type');continue
            if row.get('target') not in kinds:
                errors.append(label+': unknown target')
            if unit['kind'] not in definition['source_kinds'] or kinds.get(row.get('target')) not in definition['target_kinds']:
                errors.append(label+': incompatible source/target kinds')
            required=['type','target','note']+(operational if definition['operational'] else [])
            for field in required:
                if not isinstance(row.get(field),str) or not row[field].strip():
                    errors.append(label+f': missing {field}')
            if set(row)-set(['type','target','note']+operational):
                errors.append(label+': unknown relation field')
            key=(source,row.get('type'),row.get('target'))
            if key in edges:
                errors.append(label+': duplicate relation')
            edges[key]=row
    for row in contracts['contracts']:
        ref=row.get('metadata_edge',{})
        key=(ref.get('source'),ref.get('type'),ref.get('target'))
        label=f"continuation {row.get('source')}->{row.get('target')}"
        if key not in edges:
            errors.append(label+': missing metadata edge');continue
        if ref['type']=='requires_result':
            expected=(row['target'],'requires_result',row['source'])
            direction='target_result_to_source_input'
        elif ref['type']=='continues_with':
            expected=(row['source'],'continues_with',row['target'])
            direction='source_result_to_target_input'
        else:
            errors.append(label+': an explanatory/alternative link is not this continuation');continue
        if key!=expected or row.get('direction')!=direction:
            errors.append(label+': inconsistent producer/consumer direction')
    return errors


def check(root):
    errors=[];units={}
    paths = list((root/'corpus/en').rglob('*.md'))
    bibliography = root/'corpus/bibliography.md'
    if bibliography.is_file() and re.search(r'^id: OM\.G08$', bibliography.read_text(), re.M):
        paths.append(bibliography)
    for path in sorted(paths):
        meta=path.read_text().split('\n---\n',1)[0]
        fields=dict(re.findall(r'^([a-z_]+):[ \t]*(.*)$',meta,re.M))
        try:
            rows=relation_records(meta)
        except ValueError as exc:
            errors.append(f'{path.relative_to(root)}: {exc}');continue
        uid=fields['id']
        if uid in units:errors.append(f'duplicate ID: {uid}')
        units[uid]={'kind':fields['kind'],'relations':rows}
    dictionary=json.loads((root/'corpus/contracts/relation-types.json').read_text())
    contracts=json.loads((root/'corpus/contracts/pattern-continuations.json').read_text())
    public_selection = root/'selections/public.json'
    if public_selection.exists():
        selected = json.loads(public_selection.read_text())
        planned = {row['id']:row['kind'] for row in selected['unavailable_entries']}
    else:
        release=json.loads((root/'evaluations/release-coverage.json').read_text())
        planned={row['id']:row['kind'] for row in release['required_units']}
    errors+=validate_relations(units,planned,dictionary,contracts)
    return {'scope':'Relation fields, kinds and producer/consumer mapping; not semantic or agent validation',
            'units':len(units),'relations':sum(len(x['relations']) for x in units.values()),
            'types':len(dictionary['types']),'mapped_continuations':len(contracts['contracts']),'errors':errors}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args=p.parse_args()
    try:
        result=check(args.root.resolve())
    except (OSError,ValueError,KeyError,TypeError) as error:
        result={'errors':[str(error)]}
    print(json.dumps(result,indent=2))
    sys.exit(bool(result['errors']))
