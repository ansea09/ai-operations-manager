#!/usr/bin/env python3
"""Prepare, inspect and run an explicit local AOM edition. No network at startup."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from check_public_package import check

HASH = re.compile(r'[a-f0-9]{64}\Z')


def atomic_json(path, value):
    fd, temporary = tempfile.mkstemp(prefix='.pointer-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(value, stream, indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@contextmanager
def update_lock(root):
    path = root / '.update-lock'
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.close(fd)
        yield
    finally:
        path.unlink()


def selected(root):
    pointer = root / 'active.json'
    if not pointer.exists():
        return None
    if pointer.is_symlink():
        raise ValueError('The local edition pointer must be a regular file.')
    value = json.loads(pointer.read_text())['edition']
    if not isinstance(value, str) or not HASH.fullmatch(value):
        raise ValueError('Invalid local edition identity.')
    return value


def command(python, source, *args):
    result = subprocess.run([str(python), '-B', '-m', 'aom', *map(str, args)],
        cwd=source, text=True, capture_output=True, timeout=60)
    if result.returncode:
        raise ValueError('Local AOM command failed: ' + args[0])
    return json.loads(result.stdout)


def runtime_check(python, source):
    # Check exact serving pins without changing a shared environment on update.
    code = '''import importlib.metadata as m, pathlib, sys
for line in pathlib.Path(sys.argv[1]).read_text().splitlines():
 if line and not line.startswith('#'):
  name, expected = line.split('==')
  if m.version(name) != expected: raise SystemExit('Serving dependency mismatch: '+name)
'''
    subprocess.run([str(python), '-B', '-c', code, str(source / 'requirements-serving.lock')],
                   check=True, capture_output=True, timeout=20)


def prepare(source, root, python, expected_current, expected_snapshot=None, source_revision=None):
    source, root = source.resolve(), root.resolve()
    # Keep the venv interpreter path: resolving its symlink would select system Python.
    python = python.absolute()
    if source == root or source.is_relative_to(root) or root.is_relative_to(source):
        raise ValueError('Source and installed client directories must not overlap.')
    manifest = check(source)
    runtime_check(python, source)
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    editions = root / 'editions'
    editions.mkdir(exist_ok=True, mode=0o700)
    edition = manifest['content_id']
    with update_lock(root):
        if selected(root) != (None if expected_current == 'none' else expected_current):
            raise ValueError('Local edition changed; inspect status before updating.')
        target = editions / edition
        if not target.exists():
            with tempfile.TemporaryDirectory(prefix='.prepare-', dir=editions) as temporary:
                stage = Path(temporary)
                copied = stage / 'source'
                copied.mkdir()
                for relative in ['package-manifest.json', *[f['path'] for f in manifest['files']]]:
                    dest = copied / relative
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source / relative, dest)
                check(copied)  # Detect a source change during copying.
                built = command(python, copied, 'build', '--source-root', copied,
                                '--selection', 'selections/public.json', '--store', stage / 'store')
                snapshot = built['snapshot']
                if expected_snapshot is not None and snapshot != expected_snapshot:
                    raise ValueError('Local snapshot does not match the requested remote edition.')
                command(python, copied, 'activate', '--store', stage / 'store',
                        '--snapshot', snapshot, '--expected-current', 'none')
                metadata = {'edition': edition, 'snapshot': snapshot,
                            'package_version': manifest['package_version'], 'python': str(python),
                            'prepared_at': datetime.now(timezone.utc).isoformat(),
                            'source_revision': source_revision,
                            'remote_freshness': 'not_checked_at_startup'}
                atomic_json(stage / 'installation.json', metadata)
                os.rename(stage, target)
        metadata = inspect_edition(root, edition)
        if expected_snapshot is not None and metadata['snapshot'] != expected_snapshot:
            raise ValueError('Installed snapshot differs from the requested edition.')
        atomic_json(root / 'active.json', {'edition': edition})
        return metadata


def inspect_edition(root, edition):
    target = root / 'editions' / edition
    if target.is_symlink() or (target / 'source').is_symlink() or (target / 'store').is_symlink():
        raise ValueError('Installed edition paths must not be symbolic links.')
    manifest = check(target / 'source')
    metadata = json.loads((target / 'installation.json').read_text())
    if manifest['content_id'] != edition or metadata['edition'] != edition:
        raise ValueError('Local package identity mismatch.')
    runtime_check(Path(metadata['python']), target / 'source')
    status = command(metadata['python'], target / 'source', 'status', '--store', target / 'store')
    if status.get('status') != 'active' or status.get('state', {}).get('snapshot') != metadata['snapshot']:
        raise ValueError('Local active snapshot mismatch.')
    return metadata


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    sub = parser.add_subparsers(dest='action', required=True)
    install = sub.add_parser('prepare')
    install.add_argument('--source-root', type=Path, required=True)
    install.add_argument('--python', type=Path, required=True)
    install.add_argument('--expected-current', required=True)
    install.add_argument('--expected-snapshot')
    install.add_argument('--source-revision')
    sub.add_parser('status')
    sub.add_parser('run')
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.action == 'prepare':
        result = prepare(args.source_root, root, args.python, args.expected_current,
                         args.expected_snapshot, args.source_revision)
    else:
        edition = selected(root)
        if edition is None:
            raise ValueError('No local edition; prepare one explicitly first.')
        result = inspect_edition(root, edition)
        if args.action == 'run':
            target = root / 'editions' / edition
            os.chdir(target / 'source')
            os.execv(result['python'], [result['python'], '-B', '-m', 'aom', 'stdio',
                                     '--store', str(target / 'store')])
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as error:
        raise SystemExit(f'Local AOM not changed/started: {type(error).__name__}: {error}')
