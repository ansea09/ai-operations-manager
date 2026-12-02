"""Resolve exact historical reading links from the public release's verified receipts."""
from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path
from urllib.parse import quote

from .admission import FLAGS, policy_record
from .common import AOMError
from . import release_policy

ARCHIVE = Path(__file__).resolve().parents[1] / 'selections' / 'citation-archive.json'
FORMAT = 'aom-public-citation-archive-v1'
REPOSITORY = 'https://github.com/ansea09/ai-operations-manager'


@lru_cache(maxsize=1)
def _receipts():
    data = json.loads(ARCHIVE.read_bytes())
    if data['format'] != FORMAT:
        raise ValueError('Unsupported citation archive.')
    return data


def archived_source(store, tool, args):
    """An explicit exact read may recover an old citation, never authorize a new search."""
    if tool not in {'read_section', 'read_pattern'}:
        return None
    snapshot = args['expected_snapshot']
    selected = args['section'] if tool == 'read_section' else args['pattern_id']
    uid = selected.split(':', 1)[0]
    through = args.get('through')
    try:
        registry = _receipts()
        edition = registry['editions'].get(snapshot)
        if edition is None or uid not in edition['units']:
            return None
        if release_policy.managed(store):
            permitted = release_policy.decision(snapshot)['serve']
        else:
            # A local default for an unknown snapshot is insufficient archive permission.
            decision = policy_record(store)['decisions'].get(snapshot)
            permitted = decision is not None and FLAGS[decision['disposition']][0]
        if not permitted:
            return None
        source = registry['sources'][edition['units'][uid]]
        if tool == 'read_section' and args['publication'] != source['publication']:
            return None
        if tool == 'read_pattern' and source['kind'] != 'pattern':
            return None
        path = quote(source['path'], safe='/')
        url = f"{REPOSITORY}/blob/{edition['commit']}/{path}"
        if selected != uid:
            first = source['sections'].get(selected)
            last = source['sections'].get(through or selected)
            if first is None or last is None or last[0] < first[0]:
                return None
            url += f'?plain=1#L{first[0]}-L{last[1]}'
        elif through is not None:
            return None
        return {'url': url, 'content_sha256': source['sha256']}
    except (AOMError, OSError, ValueError, KeyError, TypeError):
        # Optional recovery cannot replace the authoritative snapshot_mismatch.
        return None
