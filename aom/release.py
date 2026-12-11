"""Trusted local internal release packaging and compatible whole-package restore.

This is not a signed distribution format or an installer for arbitrary packages.
Restore executes the archived, locally trusted application. It requires the same
Python ABI/platform and already installed pinned dependencies, when a lock exists.
No dependency installation, endpoint exposure or public admission occurs here.
"""
from __future__ import annotations
import ast
from datetime import datetime, timezone
import importlib.metadata
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile

from .common import AOMError, canonical_bytes, sha256_bytes
from .snapshot import verify_snapshot, _json, PUBLIC_SCOPES

FORMAT = 'aom-local-release-v1'
RESTORE_FORMAT = 'aom-local-restoration-v1'
MODULES = frozenset({'__init__', '__main__', 'common', 'constraints', 'profiles',
                     'snapshot', 'build', 'library', 'navigation', 'search', 'situations', 'scenarios', 'guidance', 'editorial',
                     'store', 'admission', 'policy_document', 'release_policy', 'release', 'server', 'mcp_adapter', 'web_routes',
                     'hosting', 'discovery', 'reading', 'diagnostic', 'web', 'feedback_routes', 'archives', 'branding'})
# Include newer optional helpers without rejecting valid older archives.
REQUIRED_MODULES = MODULES - {'policy_document', 'release_policy', 'server', 'mcp_adapter', 'web_routes', 'search', 'situations', 'scenarios', 'guidance', 'editorial', 'navigation', 'hosting', 'discovery', 'reading', 'diagnostic', 'web', 'feedback_routes', 'archives', 'branding'}
REQUIRED_WEB_RESOURCES = (
    'aom/assets/library.css',
    'aom/assets/mark.svg',
    'aom/assets/connect.js',
)
MODULE_RESOURCES = {'discovery': ('corpus/en/contracts/search-entry-terms.json',),
                    'situations': ('corpus/en/contracts/pattern-situations.json',),
                    'branding': ('aom/assets/mark.svg',),
                    'scenarios': ('corpus/en/contracts/onboarding-scenarios.json',),
                    'web': (
                        'aom/assets/library.css',
                        'aom/assets/connect.js',
                        'aom/assets/mark.svg',
                        'aom/assets/mark-light.svg',
                        'aom/assets/mark-dark.svg',
                        'aom/assets/favicon-light-32.png',
                        'aom/assets/favicon-dark-32.png',
                        'aom/assets/apple-touch-icon.png',
                        'aom/assets/icon-512-light.png',
                        'aom/assets/icon-512-dark.png',
                        'aom/assets/handbook-mcp-light.webp',
                        'aom/assets/handbook-mcp-dark.webp',
                        'aom/assets/og-card.png',
                        'corpus/en/contracts/unit-human-faces.json',
                    )}
SCHEMA_PATH = 'app/schemas/application-contract.schema.json'
LOCK_PATH = 'app/requirements-serving.lock'
DEFAULT_CONFIGURATION = {'host': '127.0.0.1', 'port': 8080,
                         'scope': 'internal_only', 'transport': 'local'}
HASH = re.compile(r'[0-9a-f]{64}\Z')
PIN = re.compile(r'([A-Za-z0-9][A-Za-z0-9._-]*)==([A-Za-z0-9][A-Za-z0-9.!+_-]*)\Z')


def _fail(message):
    raise AOMError('unavailable', message)


def _host_runtime():
    return {'python_abi': f'{sys.version_info.major}.{sys.version_info.minor}',
            'implementation': sys.implementation.name,
            'system': platform.system(), 'machine': platform.machine()}


def _configuration(value=None):
    result = dict(DEFAULT_CONFIGURATION)
    if value is not None:
        if type(value) is not dict or set(value) - set(result):
            raise AOMError('invalid_argument', 'Unsupported local release configuration.')
        result.update(value)
    if (result['host'] != '127.0.0.1' or result['scope'] != 'internal_only'
            or result['transport'] != 'local' or type(result['port']) is not int
            or not 1 <= result['port'] <= 65535):
        raise AOMError('invalid_argument', 'Release configuration must remain local and internal.')
    return result


def _regular(path):
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            _fail('Release inputs must be regular files, without symbolic links.')
    except OSError as exc:
        raise AOMError('unavailable', 'A required release file is unavailable.') from exc
    return path


def _safe_file(root, relative):
    if not isinstance(relative, str) or '\\' in relative:
        _fail('Invalid release file locator.')
    locator = PurePosixPath(relative)
    if locator.is_absolute() or '..' in locator.parts or str(locator) != relative:
        _fail('Invalid release file locator.')
    path = root
    for part in locator.parts:
        path = path / part
        if path.is_symlink():
            _fail('Symbolic links are not accepted in release packages.')
    return _regular(path)


def _root(path):
    path = Path(path)
    if path.is_symlink() or not path.is_dir():
        _fail('Release root must be an existing real directory.')
    return path.resolve()


def _destination(path, forbidden=()):
    path = Path(path)
    if '..' in path.parts or path.name in {'', '.', '..'}:
        raise AOMError('invalid_argument', 'Use a new explicit destination directory.')
    parent = path.parent.resolve(strict=True)
    result = parent / path.name
    if result.exists() or result.is_symlink():
        raise AOMError('invalid_argument', 'Release destination already exists; no overwrite is allowed.')
    if any(result == root or result.is_relative_to(root) or root.is_relative_to(result)
           for root in forbidden):
        raise AOMError('invalid_argument', 'Release source and destination must not overlap.')
    return result


def _publish_new(temporary, destination):
    """Reserve an absent name, then atomically replace only our empty directory.

    The reservation serializes competing pack/restore calls for this destination.
    This local POSIX procedure assumes no hostile filesystem writer, like the
    snapshot store. It never replaces a pre-existing user directory or file.
    """
    destination.mkdir(mode=0o700, exist_ok=False)
    reserved = destination.lstat()
    try:
        current = destination.lstat()
        if (current.st_dev, current.st_ino) != (reserved.st_dev, reserved.st_ino):
            _fail('Release destination changed during publication.')
        os.rename(temporary, destination)
    except BaseException:
        try:
            current = destination.lstat()
            if (current.st_dev, current.st_ino) == (reserved.st_dev, reserved.st_ino):
                destination.rmdir()  # Never remove a directory filled by another actor.
        except OSError:
            pass
        raise


def _write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def _pins(raw):
    entries = {}
    for line in raw.decode('utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        matched = PIN.fullmatch(line)
        if matched is None:
            _fail('Serving dependencies require exact name==version pins.')
        name, version = matched.groups()
        name = re.sub(r'[-_.]+', '-', name).lower()
        if name in entries:
            _fail('Duplicate dependency pin.')
        entries[name] = version
    if not entries:
        _fail('A dependency lock must contain exact serving dependencies.')
    return entries


def _check_pins(raw):
    pins = _pins(raw)
    for name, version in pins.items():
        try:
            installed = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError as exc:
            raise AOMError('unavailable', 'A pinned serving dependency is not installed.') from exc
        if installed != version:
            _fail('Installed serving dependencies do not match the release lock.')
    return pins


def _code_version(raw):
    found = None
    for node in ast.parse(raw.decode('utf-8')).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '__version__' for t in node.targets):
            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                found = node.value.value
    if not found:
        _fail('Archived application version is not declared.')
    return found


def _policy_observation(record, policy):
    return {'revision': record['revision'], 'record_sha256': sha256_bytes(canonical_bytes(record)),
            'disposition': policy['disposition']}


def _source_files(source):
    files = {}
    for name in sorted(MODULES):
        relative = f'aom/{name}.py'
        path = source / relative
        if name not in REQUIRED_MODULES and not path.exists() and not path.is_symlink():
            continue
        files['app/' + relative] = _safe_file(source, relative).read_bytes()
        for resource in MODULE_RESOURCES.get(name, ()):
            files['app/' + resource] = _safe_file(source, resource).read_bytes()
    files[SCHEMA_PATH] = _safe_file(source, 'schemas/application-contract.schema.json').read_bytes()
    lock = source / 'requirements-serving.lock'
    if lock.exists() or lock.is_symlink():
        files[LOCK_PATH] = _safe_file(source, 'requirements-serving.lock').read_bytes()
        _check_pins(files[LOCK_PATH])
    _check_runtime_dependencies(files)
    return files


def _check_runtime_dependencies(files):
    """Check local import and resource closure, including imports inside functions.

    Older cohesive runtimes can omit helpers they do not import. A mixed runtime
    cannot pass packaging or verification merely because a helper is optional
    in the envelope's historical allowlist. External packages follow the lock.
    """
    for name in MODULES:
        relative = f'app/aom/{name}.py'
        if relative not in files:
            continue
        try:
            tree = ast.parse(files[relative])
        except (SyntaxError, UnicodeError, ValueError) as exc:
            raise AOMError('unavailable', 'Archived runtime code cannot be inspected.') from exc
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module:
                dependency = f'app/aom/{node.module.split(".")[0]}.py'
                if dependency not in files:
                    _fail('Archived runtime is missing a local module dependency.')
        if name == 'web':
            web_sources = (
                files.get('app/aom/web.py', b'')
                + files.get('app/aom/web_routes.py', b'')
                + files.get('app/aom/assets/library.css', b'')
            )
            for resource in MODULE_RESOURCES['web']:
                if 'app/' + resource in files:
                    continue
                if resource in REQUIRED_WEB_RESOURCES or Path(resource).name.encode('ascii') in web_sources:
                    _fail('Archived runtime is missing a serving resource.')
        elif any('app/' + resource not in files for resource in MODULE_RESOURCES.get(name, ())):
            _fail('Archived runtime is missing a serving resource.')


def _snapshot_files(directory, manifest):
    prefix = f"snapshot/{manifest['snapshot']}/"
    paths = {'manifest.json', *manifest['artifacts']}
    return {prefix + name: _safe_file(directory, name).read_bytes() for name in sorted(paths)}


def _identity(files, manifest, configuration):
    hashes = {name: sha256_bytes(raw) for name, raw in sorted(files.items())}
    app_hashes = {name: digest for name, digest in hashes.items() if name.startswith('app/')}
    schema = json.loads(files[SCHEMA_PATH])
    return {'scope': 'internal_only', 'snapshot': manifest['snapshot'],
            'snapshot_format': manifest['format_version'],
            'selection_schema': manifest['content_identity']['schema_version'],
            'index_rules_version': manifest['content_identity']['index_rules_version'],
            'delivery_rules_version': manifest['content_identity']['delivery_rules_version'],
            'application_schema': schema['$id'],
            'server_version': _code_version(files['app/aom/__init__.py']),
            'runtime': _host_runtime(), 'configuration': configuration,
            'code_identity': sha256_bytes(canonical_bytes(app_hashes)),
            'dependency_lock_sha256': hashes.get(LOCK_PATH), 'files': hashes}


def pack_release(store, snapshot, destination, source_root, configuration=None):
    """Package only allowlisted local code/schema/lock and one verified snapshot."""
    from .admission import serving_policy, policy_record
    from .store import _root as store_root, _admin_lock, _snapshot_path
    temporary = None
    try:
        source, store = _root(source_root), store_root(store)
        target = _destination(destination, (source, store))
        settings = _configuration(configuration)
        with _admin_lock(store):
            policy = serving_policy(store, snapshot)
            if not policy['activate']:
                _fail('Current disposition forbids packaging this snapshot for restoration.')
            policy_state = policy_record(store)
            folder = _snapshot_path(store, snapshot)
            manifest = verify_snapshot(folder)
            if manifest['content_identity']['scope'] in PUBLIC_SCOPES:
                _fail('Public libraries cannot use the internal recovery format: it omits required licensing and attribution assets. Preserve the complete source package instead.')
            files = _source_files(source) | _snapshot_files(folder, manifest)
            identity = _identity(files, manifest, settings)
            record = {'format_version': FORMAT,
                      'release_id': sha256_bytes(canonical_bytes(identity)), 'identity': identity,
                      'packed_at': datetime.now(timezone.utc).isoformat(),
                      'policy_observation': _policy_observation(policy_state, policy)}
            temporary = Path(tempfile.mkdtemp(prefix='.aom-release-', dir=target.parent))
            for name, raw in files.items():
                _write(temporary / name, raw)
            _write(temporary / 'release.json', canonical_bytes(record) + b'\n')
            verify_release(temporary)
            _publish_new(temporary, target)
            temporary = None
            return record
    except AOMError:
        raise
    except (OSError, ValueError, TypeError, KeyError, SyntaxError) as exc:
        raise AOMError('unavailable', 'The local release could not be packaged.') from exc
    finally:
        if temporary is not None:
            shutil.rmtree(temporary)


def _snapshot_envelope(raw_files, identity):
    """Check common package structure/hashes, without today's profile dispatch.

    Envelope v1 retains the manifest + index.sqlite + content/*.md layout. The
    archived runtime, not this verifier, decides which declared snapshot schema,
    source profile and semantic rules it supports.
    """
    prefix = f"snapshot/{identity['snapshot']}/"
    # This parser rejects duplicate JSON properties without opening an unlisted
    # path. All raw_files were already checked against the release byte hashes.
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                _fail('Duplicate snapshot manifest property.')
            result[key] = value
        return result
    manifest = json.loads(raw_files[prefix + 'manifest.json'], object_pairs_hook=unique)
    fields = {'format_version', 'snapshot', 'built_at', 'content_identity',
              'units', 'publications', 'artifacts'}
    if (type(manifest) is not dict or set(manifest) != fields
            or manifest['snapshot'] != identity['snapshot']
            or type(manifest['content_identity']) is not dict
            or manifest['snapshot'] != sha256_bytes(canonical_bytes(manifest['content_identity']))
            or not isinstance(manifest['format_version'], str) or not manifest['format_version']
            or not isinstance(manifest['built_at'], str)
            or type(manifest['units']) is not list or not manifest['units']
            or type(manifest['publications']) is not list):
        _fail('Archived snapshot envelope is invalid.')
    for field in ('schema_version', 'scope', 'index_rules_version', 'delivery_rules_version'):
        if not isinstance(manifest['content_identity'].get(field), str) or not manifest['content_identity'][field]:
            _fail('Archived snapshot version tuple is incomplete.')
    if manifest['content_identity']['scope'] in PUBLIC_SCOPES:
        _fail('The internal recovery format cannot carry public libraries without their licensing assets.')
    artifacts = manifest['artifacts']
    if type(artifacts) is not dict:
        _fail('Archived snapshot artifact inventory is invalid.')
    body_paths = set()
    for unit in manifest['units']:
        if type(unit) is not dict or not isinstance(unit.get('content_path'), str):
            _fail('Archived snapshot unit locator is invalid.')
        relative = unit['content_path']
        parts = PurePosixPath(relative).parts
        if (len(parts) != 2 or parts[0] != 'content' or not parts[1].endswith('.md')
                or '\\' in relative or relative != str(PurePosixPath(relative))
                or relative in body_paths or artifacts.get(relative) != unit.get('text_sha256')):
            _fail('Archived snapshot content inventory is invalid.')
        body_paths.add(relative)
    if set(artifacts) != body_paths | {'index.sqlite'}:
        _fail('Archived snapshot files exceed the release-envelope layout.')
    for relative, digest in artifacts.items():
        if not isinstance(digest, str) or HASH.fullmatch(digest) is None or identity['files'].get(prefix + relative) != digest:
            _fail('Archived snapshot artifact hashes disagree with the release.')
    return manifest


def _verify_release(bundle):
    root = _root(bundle)
    record = _json(_safe_file(root, 'release.json'))
    if (type(record) is not dict or set(record) != {'format_version', 'release_id', 'identity', 'packed_at', 'policy_observation'}
            or record['format_version'] != FORMAT or not isinstance(record['packed_at'], str)):
        _fail('Unsupported release manifest.')
    identity = record['identity']
    fields = {'scope', 'snapshot', 'snapshot_format', 'selection_schema', 'index_rules_version',
              'delivery_rules_version', 'application_schema', 'server_version', 'runtime',
              'configuration', 'code_identity', 'dependency_lock_sha256', 'files'}
    if (type(identity) is not dict or set(identity) != fields or identity['scope'] != 'internal_only'
            or not isinstance(identity['snapshot'], str) or HASH.fullmatch(identity['snapshot']) is None
            or record['release_id'] != sha256_bytes(canonical_bytes(identity))):
        _fail('Release identity is invalid.')
    if identity['runtime'] != _host_runtime():
        _fail('Release Python ABI or platform is incompatible with this environment.')
    if identity['configuration'] != _configuration(identity['configuration']):
        _fail('Release configuration is incomplete.')
    observation = record['policy_observation']
    if (type(observation) is not dict or set(observation) != {'revision', 'record_sha256', 'disposition'}
            or type(observation['revision']) is not int or observation['revision'] < 0
            or not isinstance(observation['record_sha256'], str) or HASH.fullmatch(observation['record_sha256']) is None
            or not isinstance(observation['disposition'], str)):
        _fail('Release policy observation is invalid.')
    files = identity['files']
    if type(files) is not dict:
        _fail('Release file inventory is invalid.')
    allowed_resources = {'app/' + resource for resources in MODULE_RESOURCES.values() for resource in resources}
    allowed_app = {f'app/aom/{name}.py' for name in MODULES} | {SCHEMA_PATH, LOCK_PATH} | allowed_resources
    required_app = {f'app/aom/{name}.py' for name in REQUIRED_MODULES} | {SCHEMA_PATH}
    present_app = {p for p in files if isinstance(p, str) and p.startswith('app/')}
    if not required_app <= present_app or present_app - allowed_app:
        _fail('Release application files are outside the fixed allowlist.')
    expected_files = {'release.json'} | set(files)
    expected_dirs = {p.as_posix() for name in expected_files for p in PurePosixPath(name).parents if p.as_posix() != '.'}
    observed_files = set()
    for path in root.rglob('*'):
        relative = path.relative_to(root).as_posix()
        mode = path.lstat().st_mode
        if stat.S_ISREG(mode):
            observed_files.add(relative)
        elif stat.S_ISDIR(mode) and relative in expected_dirs:
            pass
        else:
            _fail('Release contains an unexpected directory, link or filesystem object.')
    if observed_files != expected_files:
        _fail('Release contains missing or unexpected files.')
    raw_files = {}
    for name, digest in files.items():
        if not isinstance(digest, str) or HASH.fullmatch(digest) is None:
            _fail('Release artifact hash is invalid.')
        raw = _safe_file(root, name).read_bytes()
        if sha256_bytes(raw) != digest:
            _fail('Release artifact integrity failed.')
        raw_files[name] = raw
    _check_runtime_dependencies(raw_files)
    prefix = f"snapshot/{identity['snapshot']}/"
    manifest = _snapshot_envelope(raw_files, identity)
    expected_snapshot = {prefix + name for name in {'manifest.json', *manifest['artifacts']}}
    if set(files) - present_app != expected_snapshot:
        _fail('Release snapshot inventory is invalid.')
    if identity != _identity(raw_files, manifest, identity['configuration']):
        _fail('Release tuple does not match its actual code, snapshot or settings.')
    if LOCK_PATH in raw_files:
        _check_pins(raw_files[LOCK_PATH])
    return record


def verify_release(bundle):
    """Verify envelope/artifact hashes and host prerequisites, without executing code.

    Snapshot semantic compatibility belongs to the archived runtime. This check
    intentionally does not dispatch through the current snapshot validator.
    """
    try:
        return _verify_release(bundle)
    except AOMError:
        raise
    except (OSError, ValueError, TypeError, KeyError, SyntaxError) as exc:
        raise AOMError('unavailable', 'Local release verification failed.') from exc


def restore_release(bundle, destination, policy_store):
    """Restore trusted archived code/data/settings, subject to CURRENT dispositions."""
    from .admission import policy_record, serving_policy
    from .store import _root as store_root, _admin_lock
    temporary = None
    try:
        bundle = _root(bundle)
        record = verify_release(bundle)
        identity = record['identity']
        snapshot = identity['snapshot']
        policy_store = store_root(policy_store)
        target = _destination(destination, (bundle, policy_store))
        with _admin_lock(policy_store):
            policy = serving_policy(policy_store, snapshot)
            if not policy['activate']:
                _fail('Current disposition forbids restoring this snapshot.')
            current_policy = policy_record(policy_store)
            temporary = Path(tempfile.mkdtemp(prefix='.aom-restore-', dir=target.parent))
            for relative in identity['files']:
                if relative.startswith('app/'):
                    output = temporary / relative
                else:
                    suffix = PurePosixPath(relative).relative_to('snapshot')
                    output = temporary / 'store' / 'snapshots' / suffix
                raw = _safe_file(bundle, relative).read_bytes()
                if sha256_bytes(raw) != identity['files'][relative]:
                    _fail('Release changed during restoration.')
                _write(output, raw)
            new_store = temporary / 'store'
            if current_policy['revision'] > 0:
                _write(new_store / 'dispositions.json', canonical_bytes(current_policy) + b'\n')
            _write(temporary / 'settings.json', canonical_bytes(identity['configuration']) + b'\n')
            _write(temporary / 'release.json', canonical_bytes(record) + b'\n')
            environment = {'PATH': os.environ.get('PATH', ''), 'PYTHONDONTWRITEBYTECODE': '1'}
            process = subprocess.run([sys.executable, '-B', '-m', 'aom', 'activate',
                                      '--store', str(new_store), '--snapshot', snapshot,
                                      '--expected-current', 'none'],
                                     cwd=temporary / 'app', env=environment,
                                     capture_output=True, text=True, timeout=30)
            if process.returncode != 0:
                _fail('The archived runtime could not activate its restored snapshot.')
            activated = json.loads(process.stdout)
            actual_state = _json(_safe_file(new_store, 'current.json'))
            if (activated.get('status') != 'activated' or activated.get('state', {}).get('snapshot') != snapshot
                    or type(actual_state) is not dict or actual_state.get('snapshot') != snapshot
                    or type(actual_state.get('generation')) is not int or actual_state['generation'] < 1):
                _fail('The archived runtime did not establish the intended restored snapshot.')
            # Keep the source admin lock until the completed destination is visible:
            # archived evidence is never allowed to override a concurrent revocation.
            result = {'format_version': RESTORE_FORMAT, 'status': 'restored',
                      'release_id': record['release_id'], 'code_identity': identity['code_identity'],
                      'active_snapshot': actual_state['snapshot'], 'active_state_generation': actual_state['generation'],
                      'configuration': identity['configuration'],
                      'runtime': identity['runtime'],
                      'policy_observation': _policy_observation(current_policy, policy),
                      'activation_directory_sync': activated.get('directory_sync', 'not_confirmed'),
                      'restored_at': datetime.now(timezone.utc).isoformat()}
            _write(temporary / 'restoration.json', canonical_bytes(result) + b'\n')
            _publish_new(temporary, target)
            temporary = None
            return result
    except AOMError:
        raise
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        raise AOMError('unavailable', 'The trusted local release could not be restored.') from exc
    finally:
        if temporary is not None:
            shutil.rmtree(temporary)
