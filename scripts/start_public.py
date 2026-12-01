#!/usr/bin/env python3
"""Serve the public edition from a persistent store or an immutable build."""
from __future__ import annotations
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RENDER_SECRETS = Path('/etc/secrets')
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from aom.admission import serving_policy
from aom.build import build
from aom.common import AOMError, sha256_bytes
from aom.hosting import PublicHosting
from aom.release_policy import PublicationPolicyError
from aom.snapshot import PUBLIC_SCOPE, _relative_file
from aom.store import activate, status


class StartupFailure(AOMError):
    def __init__(self, phase, reason):
        super().__init__('unavailable', 'Public startup refused; inspect the reported phase and reason.')
        self.phase, self.reason = phase, reason


@contextmanager
def startup_phase(name):
    """Keep useful diagnoses without exposing exception text, paths or secrets."""
    try:
        yield
    except StartupFailure:
        raise
    except (AOMError, ValueError, OSError, TypeError, KeyError) as exc:
        if isinstance(exc, PublicationPolicyError):
            reason = exc.reason
        elif isinstance(exc, AOMError):
            reason = exc.code if exc.code in {'unavailable', 'invalid_argument', 'snapshot_mismatch'} else 'application_error'
        else:
            reason = 'io_error' if isinstance(exc, OSError) else 'invalid_configuration_or_artifact'
        raise StartupFailure(name, reason) from exc


def startup_event(event):
    print(json.dumps(event), file=sys.stderr, flush=True)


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


def configured_cursor_key(env):
    if 'AOM_CURSOR_KEY_FILE' not in env:
        return env.get('AOM_CURSOR_KEY_HEX')
    if 'AOM_CURSOR_KEY_HEX' in env:
        raise ValueError('Configure a single cursor key source.')
    path = Path(env['AOM_CURSOR_KEY_FILE'])
    if not path.is_absolute():
        raise ValueError('The cursor key file must use an absolute path.')
    if path.parent == RENDER_SECRETS and path.is_symlink():
        # Render projects secret files through links inside its managed mount.
        target = path.resolve(strict=True)
        if not target.is_relative_to(RENDER_SECRETS.resolve(strict=True)):
            raise ValueError('The mounted key must resolve inside the provider secret directory.')
        path = target
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError('The cursor key must come from a regular file.')
        return stream.read(66).decode('ascii').removesuffix('\n')


@contextmanager
def stage_release(source, release, store, cursor_key_hex):
    """Prepare a private process store, ignoring stale instance state under its parent."""
    from aom.release_policy import install_policy
    from scripts.build_release import release_snapshot

    with startup_phase('cursor_key'):
        if not isinstance(cursor_key_hex, str) or not re.fullmatch('[0-9a-fA-F]{64}', cursor_key_hex):
            raise ValueError('An explicit 32-byte cursor key is required.')
    with startup_phase('release_artifact'):
        source = Path(source).resolve()
        if not release or not isinstance(release, (str, Path)):
            raise ValueError('A public release directory is required.')
        release = source / release
        folder, manifest_hash = release_snapshot(source, release)
    with startup_phase('release_store'):
        store = Path(store)
        if not store.is_absolute() or store.is_symlink():
            raise ValueError('The instance store needs a real absolute directory.')
        store = store.resolve()
        if any(store.is_relative_to(p) or p.is_relative_to(store) for p in (source, release.resolve())):
            raise ValueError('The instance store must be separate from source and release files.')
        store.mkdir(parents=True, exist_ok=True, mode=0o700)
        temporary = tempfile.TemporaryDirectory(prefix='instance-', dir=store)
    with temporary:
        with startup_phase('release_store'):
            instance = Path(temporary.name)
            snapshot = folder.name
            destination = instance / 'snapshots' / snapshot
            shutil.copytree(folder, destination, symlinks=True)
            # Activate verifies all bodies and the index before publishing current.json.
            if sha256_bytes(_relative_file(destination, 'manifest.json').read_bytes()) != manifest_hash:
                raise ValueError('The staged public release differs from its build.')
            fd = os.open(instance / '.cursor-key', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as stream:
                stream.write(bytes.fromhex(cursor_key_hex))
        with startup_phase('publication_policy'):
            install_policy(instance, snapshot=snapshot, on_retry=startup_event)
        with startup_phase('release_activation'):
            activate(instance, snapshot, None)
            if not serving_policy(instance, snapshot)['serve']:
                raise AOMError('unavailable', 'Current operating disposition forbids serving this release.')
        yield instance, snapshot


def main():
    try:
        with startup_phase('configuration'):
            store, origin, bind, port, expected, additional_origins = configuration(os.environ)
        from aom.server import run_http
        if 'AOM_RELEASE_DIR' in os.environ:
            with startup_phase('release_configuration'):
                if expected not in {None, 'none'}:
                    raise ValueError('A fresh instance cannot have an expected predecessor.')
            with startup_phase('cursor_key'):
                cursor_key = configured_cursor_key(os.environ)
            with stage_release(ROOT, os.environ['AOM_RELEASE_DIR'], store,
                               cursor_key) as (instance, snapshot):
                print(json.dumps({'status': 'public_release_prepared', 'snapshot': snapshot}), flush=True)
                with startup_phase('listener'):
                    run_http(instance, port, public_origin=origin, additional_origins=additional_origins,
                             bind=bind, ready_snapshot=snapshot)
        else:
            with startup_phase('persistent_store'):
                snapshot = prepare(ROOT, store, expected)
            print(json.dumps({'status': 'public_source_prepared', 'snapshot': snapshot}), flush=True)
            with startup_phase('listener'):
                run_http(store, port, public_origin=origin, additional_origins=additional_origins, bind=bind)
        return 0
    except (AOMError, ValueError, OSError, TypeError, KeyError) as exc:
        # Never print paths, environment values, raw input, or an exception traceback.
        startup_event({'status': 'startup_refused',
                       'phase': exc.phase if isinstance(exc, StartupFailure) else 'startup',
                       'reason': exc.reason if isinstance(exc, StartupFailure) else 'unexpected_startup_error',
                       'message': 'Check the reported phase and reason before retrying the deployment.'})
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
