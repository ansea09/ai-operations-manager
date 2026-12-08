#!/usr/bin/env python3
"""Verify a public source tree against its explicit file/hash/license manifest.

Refresh updates hashes for already declared paths only. It does not discover or
approve new files. The bounded private-marker scan supplements human review;
content identities detect changes but are not signatures or rights decisions.
Run with -B and keep virtual environments, stores and build outputs outside the
source directory. Only root Git metadata is ignored during tree inspection.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import tempfile
from urllib.parse import unquote, urlsplit
import zlib

MANIFEST = 'package-manifest.json'
MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_BINARY_ASSET_BYTES = 256 * 1024
MAX_MANIFEST_BYTES = 2 * 1024 * 1024
MAX_FILES = 2048
BINARY_ASSET_RE = re.compile(r'^aom/assets/[a-z0-9][a-z0-9._-]*\.(?:png|webp)\Z')
PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'
FORBIDDEN_PNG_CHUNKS = frozenset({b'tEXt', b'iTXt', b'zTXt', b'eXIf'})
FORBIDDEN_WEBP_CHUNKS = frozenset({b'EXIF', b'XMP ', b'XMP\x00'})
WEBP_IMAGE_CHUNKS = frozenset({b'VP8 ', b'VP8L'})
LICENSES = {'MIT', 'CC-BY-4.0', 'LicenseRef-License-Text', 'LicenseRef-Scoped-Notice'}
REQUIRED = {'LICENSE', 'LICENSING.md', 'THIRD_PARTY_NOTICES.md', 'README.md',
            'LICENSES/MIT.txt', 'LICENSES/CC-BY-4.0.txt',
            'LICENSES/MCP-Python-SDK-MIT.txt', 'corpus/bibliography.md',
            'selections/public.json'}
FORBIDDEN_PARTS = {'.git', '.hg', '.svn', '__pycache__', '.venv', 'venv', '.env',
                   '.DS_Store', 'node_modules'}
FORBIDDEN_ROOTS = {'research', 'evaluations', 'private', '.fpf-update'}
# Assemble literal markers so the scanner's source can itself be distributed.
PRIVATE_MARKERS = re.compile(
    r'(?i)(?:' + re.escape('/' + 'Users/') + r'[^/\s]+/|'
    + r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|'
    + r'gh[pousr]_[A-Za-z0-9]{30,}|sk-(?:proj-)?[A-Za-z0-9_-]{32,})')
HASH = re.compile(r'[0-9a-f]{64}\Z')
VERSION = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,79}\Z')


def reject(message):
    raise ValueError(message)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def relative_path(value):
    if not isinstance(value, str) or not value or '\\' in value:
        reject('Invalid source path.')
    path = PurePosixPath(value)
    if (path.is_absolute() or str(path) != value or any(ord(c) < 32 for c in value)
            or any(p in {'.', '..'} | FORBIDDEN_PARTS for p in path.parts)
            or path.parts[0] in FORBIDDEN_ROOTS):
        reject('Excluded or unsafe source path.')
    return path


def regular_file(root, name, limit=MAX_FILE_BYTES):
    path = root
    for part in relative_path(name).parts:
        path = path / part
        if path.is_symlink():
            reject('Symbolic links are not public source files.')
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        reject('Source is not a bounded regular file.')
    return path


def read_manifest(root):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                reject('Duplicate manifest key.')
            result[key] = value
        return result
    path = regular_file(root, MANIFEST, MAX_MANIFEST_BYTES)
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique,
                      parse_constant=lambda _: reject('Non-finite manifest value.'))


def license_for_path(path, license_name):
    if license_name not in LICENSES:
        reject('Unknown file license classification.')
    if path == 'LICENSE':
        expected = 'LicenseRef-Scoped-Notice'
    elif path.startswith('LICENSES/'):
        expected = 'LicenseRef-License-Text'
    elif path.endswith('.md'):
        expected = 'CC-BY-4.0'
    else:
        expected = 'MIT'
    if license_name != expected:
        reject('File license contradicts the declared software/text scope: ' + path)


def manifest_shape(manifest):
    if (not isinstance(manifest, dict)
            or set(manifest) != {'schema_version', 'package_version', 'files', 'content_id'}
            or type(manifest['schema_version']) is not int or manifest['schema_version'] != 1
            or not isinstance(manifest['package_version'], str)
            or VERSION.fullmatch(manifest['package_version']) is None
            or not isinstance(manifest['content_id'], str)
            or HASH.fullmatch(manifest['content_id']) is None
            or not isinstance(manifest['files'], list)
            or not 1 <= len(manifest['files']) <= MAX_FILES):
        reject('Unsupported package manifest.')
    names = []
    for row in manifest['files']:
        if not isinstance(row, dict) or set(row) != {'path', 'sha256', 'bytes', 'license'}:
            reject('Unsupported manifest file record.')
        name = str(relative_path(row['path']))
        if name == MANIFEST:
            reject('The manifest cannot hash itself.')
        if (not isinstance(row['sha256'], str) or HASH.fullmatch(row['sha256']) is None
                or type(row['bytes']) is not int or not 0 <= row['bytes'] <= MAX_FILE_BYTES
                or not isinstance(row['license'], str)):
            reject('Invalid source digest, size or license.')
        license_for_path(name, row['license'])
        names.append(name)
    if (names != sorted(names) or len(set(x.casefold() for x in names)) != len(names)
            or not REQUIRED <= set(names)):
        reject('File selection is duplicate, noncanonical or missing required notices.')
    for name in names:
        if any(str(p) in names for p in PurePosixPath(name).parents if str(p) != '.'):
            reject('Source file/directory collision.')
    return names


def check_tree(root, names):
    expected_files = set(names) | {MANIFEST}
    expected_dirs = {str(p) for name in names for p in PurePosixPath(name).parents if str(p) != '.'}
    actual = set()
    for folder, directories, files in os.walk(root, followlinks=False):
        for name in list(directories) + files:
            path = Path(folder) / name
            relative = path.relative_to(root).as_posix()
            if path.is_symlink():
                reject('Symbolic link in public source tree.')
            if relative == '.git':
                if name in directories:
                    directories.remove(name)
                elif not stat.S_ISREG(path.stat().st_mode):
                    reject('Unsupported root Git metadata object.')
                continue
            if name in directories:
                if relative not in expected_dirs:
                    reject('Unexpected directory in public source tree: ' + relative)
            else:
                if not stat.S_ISREG(path.stat().st_mode):
                    reject('Unsupported filesystem object in public source tree.')
                actual.add(relative)
    if actual != expected_files:
        extra = sorted(actual - expected_files)
        missing = sorted(expected_files - actual)
        reject('File set differs from the manifest: extra=' + repr(extra[:5])
               + ', missing=' + repr(missing[:5]))


def is_binary_asset(name):
    return BINARY_ASSET_RE.fullmatch(name) is not None


def safe_binary_asset(raw, name):
    if len(raw) > MAX_BINARY_ASSET_BYTES:
        reject(f'Binary asset exceeds 256 KiB limit: {name}')
    if PRIVATE_MARKERS.search(raw.decode('latin-1')):
        reject('Prohibited private marker or credential pattern in ' + name)
    if name.endswith('.png'):
        if len(raw) < 24 or raw[:8] != PNG_SIGNATURE:
            reject('Invalid PNG signature in ' + name)
        pos = 8
        chunks = []
        idat_bytes = 0
        while pos < len(raw):
            if pos + 12 > len(raw):
                reject('Truncated PNG chunk in ' + name)
            length, ctype = struct.unpack('>I4s', raw[pos:pos + 8])
            end = pos + 12 + length
            if end > len(raw):
                reject('PNG chunk exceeds file bounds in ' + name)
            expected_crc = struct.unpack('>I', raw[end - 4:end])[0]
            actual_crc = zlib.crc32(raw[pos + 4:end - 4]) & 0xffffffff
            if actual_crc != expected_crc:
                reject('Invalid PNG chunk CRC in ' + name)
            if ctype in FORBIDDEN_PNG_CHUNKS:
                reject(f'Forbidden PNG metadata chunk {ctype.decode("ascii", "replace")} in {name}')
            if ctype == b'IDAT':
                idat_bytes += length
            chunks.append(ctype)
            pos = end
            if ctype == b'IEND':
                break
        if not chunks or chunks[0] != b'IHDR' or chunks[-1] != b'IEND' or idat_bytes <= 0 or pos != len(raw):
            reject('Malformed PNG chunk structure in ' + name)
    elif name.endswith('.webp'):
        if len(raw) < 20 or raw[:4] != b'RIFF' or raw[8:12] != b'WEBP':
            reject('Invalid WebP RIFF signature in ' + name)
        riff_size = struct.unpack('<I', raw[4:8])[0]
        if riff_size != len(raw) - 8:
            reject('Invalid WebP RIFF length in ' + name)
        pos = 12
        has_image = False
        while pos < len(raw):
            if pos + 8 > len(raw):
                reject('Truncated WebP chunk in ' + name)
            ctype = raw[pos:pos + 4]
            length = struct.unpack('<I', raw[pos + 4:pos + 8])[0]
            end = pos + 8 + length + (length % 2)
            if end > len(raw):
                reject('WebP chunk exceeds file bounds in ' + name)
            if ctype in FORBIDDEN_WEBP_CHUNKS or ctype.startswith((b'EXIF', b'XMP')):
                reject(f'Forbidden WebP metadata chunk {ctype.decode("ascii", "replace")} in {name}')
            if ctype in WEBP_IMAGE_CHUNKS:
                has_image = True
            pos = end
        if not has_image or pos != len(raw):
            reject('Malformed WebP chunk structure in ' + name)
    else:
        reject('Unsupported binary asset extension: ' + name)


def safe_text(raw, name):
    try:
        body = raw.decode('utf-8')
    except UnicodeError as exc:
        raise ValueError('Source-only package requires UTF-8 text.') from exc
    if '\x00' in body or PRIVATE_MARKERS.search(body):
        reject('Prohibited private marker, credential pattern or NUL in ' + name)
    return body


def check_links(contents):
    targets = set(contents) | {MANIFEST}
    for name, raw in contents.items():
        if not name.endswith('.md'):
            continue
        body = raw.decode('utf-8')
        for target in re.findall(r'\]\((<[^>]+>|[^)\s]+)(?:\s+"[^"]*")?\)', body):
            target = target.strip('<>')
            scheme = urlsplit(target).scheme.lower()
            if scheme in {'http', 'https'}:
                continue
            if scheme:
                reject('Unsupported link scheme in ' + name)
            path, _, anchor = unquote(target).partition('#')
            joined = PurePosixPath(name).parent / path if path else PurePosixPath(name)
            normalized = os.path.normpath(str(joined))
            if normalized not in targets:
                reject('Unresolved or escaping local link in ' + name + ': ' + target)
            if anchor and normalized == 'corpus/bibliography.md':
                bib = contents[normalized].decode('utf-8')
                headings = [re.sub(r'[^a-z0-9 -]', '', h.lower()).replace(' ', '-')
                            for h in re.findall(r'^#+\s+(.+)$', bib, re.M)]
                if 'id="' + anchor + '"' not in bib and anchor not in headings:
                    reject('Unresolved bibliography anchor in ' + name)


def extract_module_version(raw):
    try:
        tree = ast.parse(raw.decode('utf-8'))
    except (SyntaxError, UnicodeError) as exc:
        raise ValueError('Cannot parse aom/__init__.py to verify __version__.') from exc
    for node in tree.body:
        value = None
        if isinstance(node, ast.Assign):
            if any(isinstance(t, ast.Name) and t.id == '__version__' for t in node.targets):
                value = node.value
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.target.id == '__version__':
                value = node.value
        if isinstance(value, ast.Constant) and isinstance(value.value, str) and value.value:
            return value.value
    reject('Missing string __version__ in aom/__init__.py.')


def check_package_version(manifest, contents):
    raw = contents.get('aom/__init__.py')
    if raw is None:
        return
    module_version = extract_module_version(raw)
    if manifest['package_version'] != module_version:
        reject(f"Package version mismatch: manifest has {manifest['package_version']!r}, "
               f"aom/__init__.py has {module_version!r}.")


def check(root, *, refresh=False):
    root = Path(root).resolve()
    manifest = read_manifest(root)
    names = manifest_shape(manifest)
    safe_text(canonical(manifest), MANIFEST)
    identity = {key: manifest[key] for key in ('schema_version', 'package_version', 'files')}
    if not refresh and digest(canonical(identity)) != manifest['content_id']:
        reject('Package content identity mismatch.')
    check_tree(root, names)
    contents = {}
    rows = []
    for row in manifest['files']:
        raw = regular_file(root, row['path']).read_bytes()
        if is_binary_asset(row['path']):
            safe_binary_asset(raw, row['path'])
        else:
            safe_text(raw, row['path'])
        actual = {**row, 'sha256': digest(raw), 'bytes': len(raw)}
        if not refresh and actual != row:
            reject('Source file differs from its manifest record: ' + row['path'])
        rows.append(actual)
        contents[row['path']] = raw
    check_links(contents)
    check_package_version(manifest, contents)
    identity['files'] = rows
    result = {**identity, 'content_id': digest(canonical(identity))}
    if refresh:
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=root, prefix='.manifest-', delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(json.dumps(result, ensure_ascii=False, indent=2).encode('utf-8') + b'\n')
            os.replace(temporary, root / MANIFEST)
            temporary = None
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--refresh', action='store_true',
                        help='Rehash already declared paths; never add or approve paths automatically.')
    args = parser.parse_args(argv)
    try:
        manifest = check(args.root, refresh=args.refresh)
        print(json.dumps({'status': 'refreshed' if args.refresh else 'verified',
                          'files': len(manifest['files']) + 1, 'content_id': manifest['content_id'],
                          'scope': 'source integrity and bounded privacy checks; not deployment acceptance'}))
        return 0
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        print(json.dumps({'status': 'error', 'message': str(exc)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
