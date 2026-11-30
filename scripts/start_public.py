#!/usr/bin/env python3
"""Start one explicit public edition using a persistent, separately stored state."""
from __future__ import annotations
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from aom.admission import serving_policy
from aom.build import build
from aom.common import AOMError
from aom.hosting import PublicHosting
from aom.snapshot import PUBLIC_SCOPE
from aom.store import activate, status


def configuration(env):
    origin = env.get('AOM_PUBLIC_ORIGIN', '')
    additional_text = env.get('AOM_ADDITIONAL_ORIGINS', '')
    additional_origins = tuple(value.strip() for value in additional_text.split(',')) if additional_text else ()
    render_origin = env.get('AOM_RENDER_ORIGIN', '')
    if render_origin != '':
        additional_origins += (render_origin,)
    hosting = PublicHosting(origin, additional_origins=additional_origins)
    store = Path(env.get('AOM_STORE', ''))
    if not store.is_absolute():
        raise ValueError('AOM_STORE must be an absolute directory outside the source checkout.')
    bind = env.get('AOM_BIND', '127.0.0.1')
    if bind not in {'127.0.0.1', '0.0.0.0'}:
        raise ValueError('AOM_BIND must be loopback or the explicit provider-ingress bind.')
    port_text = env.get('PORT', '8080')
    if not re.fullmatch('[0-9]{1,5}', port_text) or not 1 <= int(port_text) <= 65535:
        raise ValueError('PORT must be an integer between 1 and 65535.')
    expected = env.get('AOM_EXPECTED_CURRENT')
    if expected is not None and expected != 'none' and not re.fullmatch('[0-9a-f]{64}', expected):
        raise ValueError('AOM_EXPECTED_CURRENT must be none or a snapshot SHA-256.')
    return store, origin, bind, int(port_text), expected, hosting.additional_origins


def prepare(source, store, expected=None):
    source, store = Path(source).resolve(), Path(store)
    selected = json.loads((source / 'selections/public.json').read_text())
    if selected.get('scope') != PUBLIC_SCOPE:
        raise ValueError('The startup selection must use the explicit public library profile.')
    manifest = build(source, Path('selections/public.json'), store)
    snapshot = manifest['snapshot']
    current_state = status(store)['state']
    current = current_state['snapshot'] if current_state else None
    if current != snapshot:
        # First activation is allowed only for a fresh store. A later edition
        # requires the operator to name the observed predecessor explicitly.
        authorized = expected == current if current is not None else expected in {None, 'none'}
        if not authorized:
            raise AOMError('snapshot_mismatch', 'A different snapshot is active. Inspect local status and set AOM_EXPECTED_CURRENT explicitly before changing editions.')
        activate(store, snapshot, current)
    if not serving_policy(store, snapshot)['serve']:
        raise AOMError('unavailable', 'The current operating disposition forbids serving this edition.')
    return snapshot


def main():
    try:
        store, origin, bind, port, expected, additional_origins = configuration(os.environ)
        snapshot = prepare(ROOT, store, expected)
        print(json.dumps({'status': 'public_source_prepared', 'snapshot': snapshot}), flush=True)
        from aom.server import run_http
        run_http(store, port, public_origin=origin, additional_origins=additional_origins, bind=bind)
        return 0
    except (AOMError, ValueError, OSError, TypeError, KeyError):
        # Never print paths, environment values, raw input, or an exception traceback.
        print(json.dumps({'status': 'startup_refused', 'message': 'Check public origin, bind, persistent store, bundled selection, current snapshot and operating disposition.'}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
