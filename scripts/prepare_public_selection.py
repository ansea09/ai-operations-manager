#!/usr/bin/env python3
"""Prepare a licensed library selection from an explicit path plan; never deploy it.

Install requirements-authoring.txt only to regenerate selection metadata. The
checked-in JSON selection builds with the standard-library runtime alone.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
for directory in (ROOT, ROOT/'scripts'):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))
from prepare_internal_selection import parse_metadata as _parse, mapped_metadata, selection_bytes, text
from aom.branding import BOOK_TITLE
from aom.common import AOMError, sha256_bytes
from aom.profiles import selection_identity
from aom.snapshot import PUBLIC_SCOPE, PUBLIC_SCOPES, PUBLIC_SELECTION_VERSION, PUBLIC_LICENSE_PATHS, _relative_file, _json

# A presentation-only server patch can serve the same cited library edition.
PUBLICATION = {'id':'AOM.Library','title':BOOK_TITLE,
               'version':'0.33.2','language':'en'}


def parse_metadata(raw):
    return _parse(raw, public=True)


def prepare_selection(source_root, source_revision, *, ids=None, all_units=False, plan=None):
    root=Path(source_root).resolve()
    if not text(source_revision) or bool(ids)==bool(all_units):
        raise ValueError('Specify a revision and either explicit IDs or all planned paths.')
    if ids and (len(set(ids))!=len(ids) or not all(text(x) for x in ids)):
        raise ValueError('Selected IDs must be unique strings.')
    relative=plan or ('public-package/corpus-plan.json' if (root/'public-package/corpus-plan.json').exists() else 'selections/public.json')
    declared=_json(_relative_file(root, relative))
    if not isinstance(declared,dict):raise ValueError('Plan must be a JSON object.')
    if set(declared)=={'schema_version','purpose','unit_paths','unavailable_entries'} and declared['schema_version']==1:
        paths=declared['unit_paths']
    elif declared.get('scope') in PUBLIC_SCOPES:
        paths=[u['path'] for u in declared['units']]
    else:
        raise ValueError('Unsupported explicit corpus plan.')
    if not isinstance(paths,list) or not paths or not all(isinstance(x,str) for x in paths) or len(set(paths))!=len(paths):
        raise ValueError('The plan must contain unique explicit paths.')
    catalog={}
    for relative in sorted(paths):
        path=_relative_file(root,relative, None if relative == 'corpus/bibliography.md' else ('corpus','en'))
        if path.suffix!='.md':raise ValueError('Only Markdown corpus bodies are selected.')
        raw=path.read_bytes();meta=parse_metadata(raw);uid=meta['id']
        if relative == 'corpus/bibliography.md' and uid != 'OM.G08':
            raise ValueError('The public bibliography must use the source catalogue identity OM.G08.')
        if uid in catalog:raise ValueError('Duplicate unit ID.')
        mapped=mapped_metadata(meta)
        mapped.update(publication=PUBLICATION['id'],author=meta['author'],license=meta['license'])
        catalog[uid]={'path':relative,'expected_body_sha256':sha256_bytes(raw),'metadata':mapped}
    selected=set(catalog) if all_units else set(ids)
    if selected-set(catalog):raise ValueError('A selected ID has no body in the explicit plan.')
    unavailable=[]
    for row in declared['unavailable_entries']:
        if row['id'] in catalog:
            # An earlier subset may list a currently selected body as unavailable.
            if row['status']=='planned':raise ValueError('A planned ID already has a body.')
            continue
        unavailable.append(dict(row))
    unavailable += [{'id':uid,'kind':catalog[uid]['metadata']['kind'],'status':'unavailable',
                     'reason':'Canonical body exists but is outside this explicit selection.'}
                    for uid in sorted(set(catalog)-selected)]
    result={'format_version':PUBLIC_SELECTION_VERSION,'scope':PUBLIC_SCOPE,
            'publications':[dict(PUBLICATION)],
            'source_revisions':[{'id':PUBLICATION['id'],'revision':source_revision}],
            'units':[catalog[uid] for uid in sorted(selected)],
            'unavailable_entries':sorted(unavailable,key=lambda x:x['id']),
            'license_files':[{'path':p,'sha256':sha256_bytes(_relative_file(root,p).read_bytes())}
                             for p in sorted(PUBLIC_LICENSE_PATHS)]}
    selection_identity(result,root)
    return result


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-root',type=Path,required=True)
    p.add_argument('--source-revision',required=True)
    p.add_argument('--plan',help='Explicit relative plan/selection path within source root')
    p.add_argument('--output',type=Path,required=True)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--all',action='store_true',dest='all_units');group.add_argument('--ids',nargs='+')
    args=p.parse_args(argv);temporary=None
    try:
        result=prepare_selection(args.source_root,args.source_revision,ids=args.ids,all_units=args.all_units,plan=args.plan)
        output=args.output.absolute();root=args.source_root.resolve()
        if output.suffix!='.json' or output.is_symlink() or output.resolve().is_relative_to(root/'corpus'):
            raise ValueError('Output must be JSON outside canonical corpus and not a symbolic link.')
        for parent in output.parents:
            if parent.is_symlink():raise ValueError('Output directory must not contain symbolic links.')
        output.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.selection-',delete=False) as f:
            temporary=Path(f.name);f.write(selection_bytes(result))
        os.replace(temporary,output);temporary=None
        print(json.dumps({'status':'prepared_public_library','units':len(result['units']),
                          'planned_or_unavailable':len(result['unavailable_entries']),'hosted_service_accepted':False}))
        return 0
    except (AOMError,OSError,ValueError,KeyError,TypeError,UnicodeError) as exc:
        print(json.dumps({'status':'error','message':str(exc)}),file=sys.stderr);return 1
    finally:
        if temporary is not None:temporary.unlink(missing_ok=True)

if __name__=='__main__':raise SystemExit(main())
