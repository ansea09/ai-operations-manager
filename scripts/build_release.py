#!/usr/bin/env python3
"""Build the reviewed public snapshot and search index for a server deployment."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import platform
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from aom.build import build
from aom.common import AOMError, canonical_bytes, sha256_bytes
from aom.release import _publish_new
from aom.snapshot import HASH, PUBLIC_SCOPE, _json, _relative_file, verify_manifest, verify_snapshot

FORMAT = 'aom-public-build-v1'
SELECTION = 'selections/public.json'


def release_snapshot(source, release):
    """Check build provenance and its envelope before staging the immutable files."""
    if release.is_symlink() or not release.is_dir():
        raise ValueError('Public release directory is missing or invalid.')
    marker = _json(_relative_file(release, 'release.json'))
    hashes = {'snapshot', 'manifest_sha256', 'selection_sha256', 'source_package_sha256'}
    if (not isinstance(marker, dict) or set(marker) != hashes | {'format_version'}
            or marker['format_version'] != FORMAT
            or not all(isinstance(marker[k], str) and HASH.fullmatch(marker[k]) for k in hashes)):
        raise ValueError('Invalid public release marker.')
    snapshot = marker['snapshot']
    if {p.name for p in release.iterdir()} != {'release.json', snapshot}:
        raise ValueError('Unexpected public release contents.')
    folder = release / snapshot
    manifest = verify_manifest(folder)
    if (manifest['snapshot'] != snapshot or manifest['content_identity']['scope'] != PUBLIC_SCOPE
            or sha256_bytes(_relative_file(folder, 'manifest.json').read_bytes()) != marker['manifest_sha256']
            or sha256_bytes(_relative_file(source, SELECTION).read_bytes()) != marker['selection_sha256']
            or sha256_bytes(_relative_file(source, 'package-manifest.json').read_bytes()) != marker['source_package_sha256']):
        raise ValueError('Public release identity differs from the source build.')
    # An independently approved older snapshot may also appear in operating policy.
    # Match its admitted entries to this checkout even if a marker is re-created.
    selection = _json(_relative_file(source, SELECTION))
    identity = manifest['content_identity']
    expected = {
        'format_version': identity['schema_version'],
        'scope': PUBLIC_SCOPE,
        'units': [{'path': entry['path'], 'metadata': entry['metadata'],
                   'expected_body_sha256': entry['canonical_text_sha256']}
                  for entry in identity['admitted_entries']],
        **{key: identity[key] for key in ('source_revisions', 'publications', 'license_files', 'unavailable_entries')},
    }
    if not isinstance(selection, dict) or set(selection) != set(expected):
        raise ValueError('Unexpected public selection shape.')
    for key, value in expected.items():
        actual = selection[key]
        if isinstance(value, list) and isinstance(actual, list):
            actual, value = sorted(actual, key=canonical_bytes), sorted(value, key=canonical_bytes)
        if actual != value:
            raise ValueError('Snapshot differs from the reviewed public selection.')
    return folder, marker['manifest_sha256']


def build_release(source, destination):
    source = Path(source).resolve(strict=True)
    destination = Path(destination)
    if (destination.exists() or destination.is_symlink() or not destination.name
            or '..' in destination.parts):
        raise ValueError('Choose a new public release directory.')
    destination = destination.parent.resolve(strict=True) / destination.name
    if (source.is_relative_to(destination)
            or (destination.is_relative_to(source) and destination != source / '.aom-release')):
        raise ValueError('Use .aom-release or a destination outside the source checkout.')
    with tempfile.TemporaryDirectory(prefix='aom-build-store-') as storage:
        manifest = build(source, Path(SELECTION), Path(storage))
        if manifest['content_identity']['scope'] != PUBLIC_SCOPE:
            raise ValueError('A public release requires the reviewed public selection.')
        snapshot = manifest['snapshot']
        built = Path(storage) / 'snapshots' / snapshot
        marker = {
            'format_version': FORMAT,
            'snapshot': snapshot,
            'manifest_sha256': sha256_bytes((built / 'manifest.json').read_bytes()),
            'selection_sha256': sha256_bytes(_relative_file(source, SELECTION).read_bytes()),
            'source_package_sha256': sha256_bytes(_relative_file(source, 'package-manifest.json').read_bytes()),
        }
        with tempfile.TemporaryDirectory(prefix='.aom-publish-', dir=destination.parent) as temporary:
            candidate = Path(temporary) / 'release'
            candidate.mkdir()
            shutil.move(str(built), candidate / snapshot)
            (candidate / 'release.json').write_bytes(canonical_bytes(marker) + b'\n')
            folder, _ = release_snapshot(source, candidate)
            verify_snapshot(folder)
            _publish_new(candidate, destination)
    return snapshot


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / '.aom-release')
    args = parser.parse_args(argv)
    try:
        # Render's service environment can override the repository runtime.
        # Refuse a mismatched build before publishing a replacement instance.
        if platform.python_version() != (ROOT / '.python-version').read_text().strip():
            print(json.dumps({'status': 'python_version_mismatch'}), file=sys.stderr)
            return 1
        snapshot = build_release(ROOT, args.output)
        print(json.dumps({'status': 'public_release_built', 'snapshot': snapshot}))
        return 0
    except (AOMError, OSError, KeyError, ValueError, TypeError):
        print(json.dumps({'status': 'public_release_build_refused'}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
