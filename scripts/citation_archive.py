#!/usr/bin/env python3
"""Record immutable public Git sources and verify old citations before releasing a successor."""
from __future__ import annotations

import argparse
import fcntl
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from aom.archives import ARCHIVE, FORMAT
from aom.common import canonical_bytes, sha256_bytes
from aom.navigation import parse_sections, source_range
from aom.profiles import selection_identity
from aom.snapshot import HASH, PUBLIC_SCOPES

SELECTION = 'selections/public.json'
SOURCE_PATHS = [SELECTION, 'corpus', 'LICENSE', 'LICENSES', 'LICENSING.md', 'THIRD_PARTY_NOTICES.md']
COMMIT = re.compile(r'[0-9a-f]{40}\Z')


def source_receipt(commit):
    if not COMMIT.fullmatch(commit):
        raise ValueError('Use the full SHA of a published Git commit.')
    if subprocess.check_output(['git', '-C', str(ROOT), 'cat-file', '-t', commit], text=True).strip() != 'commit':
        raise ValueError('The citation source must be a Git commit.')
    tree = subprocess.check_output(['git', '-C', str(ROOT), 'archive', commit, '--', *SOURCE_PATHS])
    with tempfile.TemporaryDirectory() as temp, tarfile.open(fileobj=io.BytesIO(tree)) as archive:
        if any(not (item.isfile() or item.isdir()) for item in archive.getmembers()):
            raise ValueError('Expected regular public source files and directories.')
        folder = Path(temp)
        archive.extractall(folder, filter='data')
        identity, bodies = selection_identity(json.loads((folder / SELECTION).read_bytes()), folder)
    if identity['scope'] not in PUBLIC_SCOPES:
        raise ValueError('Only admitted public selections have archive receipts.')
    units, sources = {}, {}
    for entry in identity['admitted_entries']:
        uid = entry['id']
        metadata = entry['metadata']
        text = bodies[uid].decode('utf-8')
        source = {'publication': metadata['publication'], 'kind': metadata['kind'],
                  'path': entry['path'], 'sha256': entry['canonical_text_sha256']}
        # A move or metadata change can give identical file bytes a different address.
        key = sha256_bytes(canonical_bytes([uid, source]))
        sections = {}
        for section in parse_sections(text, uid):
            span = source_range(text, section['start'], section['end'])
            sections[section['id']] = [span['line_start'], span['line_end']]
        sources[key] = {**source, 'sections': sections}
        units[uid] = key
    return sha256_bytes(canonical_bytes(identity)), {'commit': commit, 'units': units}, sources


def empty_registry():
    return {'format': FORMAT, 'editions': {}, 'sources': {}}


def add(registry, expected, commit):
    snapshot, edition, sources = source_receipt(commit)
    if snapshot != expected:
        raise ValueError(f'{commit} identifies {snapshot}, expected {expected}.')
    ancestor = subprocess.run(['git', '-C', str(ROOT), 'merge-base', '--is-ancestor', commit, 'HEAD'])
    if ancestor.returncode:
        raise ValueError(f'{commit} must be reachable from the release history.')
    previous = registry['editions'].get(snapshot)
    if previous is not None and previous != edition:
        raise ValueError(f'{snapshot} already has an immutable source receipt.')
    registry['editions'][snapshot] = edition
    registry['sources'].update(sources)


def verify(registry, previous=None):
    rebuilt = empty_registry()
    for snapshot, entry in registry['editions'].items():
        add(rebuilt, snapshot, entry['commit'])
    if rebuilt != registry:
        raise ValueError('Archive data differs from its pinned sources.')
    if previous:
        old, _, _ = source_receipt(previous)
        path = ARCHIVE.relative_to(ROOT).as_posix()
        if subprocess.check_output(['git', '-C', str(ROOT), 'ls-tree', previous, '--', path]):
            baseline = json.loads(subprocess.check_output(['git', '-C', str(ROOT), 'show', f'{previous}:{path}']))
            for snapshot, receipt in baseline['editions'].items():
                if rebuilt['editions'].get(snapshot) != receipt:
                    raise ValueError(f'Preserve the existing source receipt for {snapshot}.')
        current, _ = selection_identity(json.loads((ROOT / SELECTION).read_bytes()), ROOT)
        if old != sha256_bytes(canonical_bytes(current)) and old not in rebuilt['editions']:
            raise ValueError(f'Record predecessor {old} from {previous} before changing the served edition.')


def run(additions, previous):
    if not additions:
        registry = json.loads(ARCHIVE.read_bytes())
        verify(registry, previous)
        return registry
    # Serialize the read/merge/replace sequence; never overwrite a concurrent addition.
    directory = os.open(ARCHIVE.parent, os.O_RDONLY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        registry = json.loads(ARCHIVE.read_bytes()) if ARCHIVE.exists() else empty_registry()
        for expected, commit in additions:
            if not HASH.fullmatch(expected):
                raise ValueError('Use the full expected snapshot SHA-256.')
            add(registry, expected, commit)
        verify(registry, previous)
        with tempfile.NamedTemporaryFile(dir=ARCHIVE.parent, delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write((json.dumps(registry, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode())
                stream.flush()
                os.fsync(stream.fileno())
                os.chmod(temporary, 0o644)
                os.replace(temporary, ARCHIVE)
            finally:
                temporary.unlink(missing_ok=True)
        return registry
    finally:
        os.close(directory)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--add', nargs=2, action='append', metavar=('SNAPSHOT', 'COMMIT'),
                        help='Record a verified published edition. Repeat for a backfill.')
    parser.add_argument('--previous', help='Require a receipt when replacing the public edition in this commit.')
    args = parser.parse_args()
    registry = run(args.add, args.previous)
    print(f"Verified {len(registry['editions'])} editions and {len(registry['sources'])} distinct source records.")
