"""Current local operating dispositions, separate from immutable content identity.

These operator records never grant public-distribution rights. Missing records
preserve the internal-only I1 behavior. All mutations share the promotion lock.
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile

from .common import AOMError, canonical_bytes

FORMAT = 'aom-local-dispositions-v1'
FLAGS = {
    'available': (True, True, True),
    'corrected': (True, True, True),
    'withdrawn_from_discovery': (True, False, True),
    'republication_blocked': (True, True, False),
    'unavailable': (False, False, False),
}


def policy_record(store):
    from .store import _root, _regular, _id
    root = _root(store)
    path = root / 'dispositions.json'
    if not path.exists() and not path.is_symlink():
        if (root / '.policy-required').exists() or (root / '.policy-required').is_symlink():
            raise AOMError('unavailable', 'Current operating dispositions are missing.')
        return {'format_version': FORMAT, 'revision': 0, 'decisions': {}}
    _regular(path)
    try:
        record = json.loads(path.read_text(encoding='utf-8'))
        if (set(record) != {'format_version', 'revision', 'decisions'}
                or record['format_version'] != FORMAT
                or type(record['revision']) is not int or record['revision'] < 0
                or type(record['decisions']) is not dict):
            raise ValueError()
        for snapshot, item in record['decisions'].items():
            if (not _id(snapshot) or set(item) != {'disposition', 'reason', 'decision_ref', 'replacement', 'recorded_at'}
                    or item['disposition'] not in FLAGS
                    or not all(isinstance(item[k], str) and 0 < len(item[k]) <= 2048
                               for k in ('reason', 'decision_ref', 'recorded_at'))
                    or (item['replacement'] is not None and not _id(item['replacement']))
                    or (item['disposition'] == 'corrected' and item['replacement'] is None)):
                raise ValueError()
        return record
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise AOMError('unavailable', 'Current operating dispositions are invalid.') from exc


def ensure_policy(store):
    """Initialize once under the caller's admin lock; losing policy then fails closed."""
    from .store import _root, _regular
    root = _root(store)
    record = policy_record(root)
    path = root / 'dispositions.json'
    if not path.exists():
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(canonical_bytes(record) + b'\n'); stream.flush(); os.fsync(stream.fileno())
    marker = root / '.policy-required'
    if not marker.exists() and not marker.is_symlink():
        fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(b'Current dispositions are required.\n'); stream.flush(); os.fsync(stream.fileno())
    _regular(marker)
    return record


def serving_policy(store, snapshot):
    from .release_policy import managed, decision
    if managed(store):
        return decision(snapshot)
    record = policy_record(store)
    item = record['decisions'].get(snapshot, {'disposition': 'available', 'reason': 'Local operation only; hosted-service admission is separate.',
                                            'decision_ref': 'local-default', 'replacement': None, 'recorded_at': None})
    serve, discover, activate = FLAGS[item['disposition']]
    return dict(item, serve=serve, discover=discover, activate=activate, revision=record['revision'], hosting='local_only')


def record_disposition(store, snapshot, disposition, *, reason, decision_ref, expected_revision, replacement=None):
    from .store import _root, _id, _admin_lock, _snapshot_path
    from .release_policy import managed
    if managed(store):
        raise AOMError("invalid_argument", "Update the independent publication control record for this release.")
    if (not _id(snapshot) or disposition not in FLAGS
            or not all(isinstance(x, str) and x.strip() and len(x) <= 2048 for x in (reason, decision_ref))
            or type(expected_revision) is not int or expected_revision < 0
            or (replacement is not None and (not _id(replacement) or replacement == snapshot))
            or (disposition == 'corrected' and replacement is None)):
        raise AOMError('invalid_argument', 'Invalid local disposition decision.')
    root = _root(store)
    with _admin_lock(root):
        old = ensure_policy(root)
        if old['revision'] != expected_revision:
            raise AOMError('snapshot_mismatch', 'Operating dispositions changed; inspect them before retrying.')
        _snapshot_path(root, snapshot)
        if replacement is not None:
            _snapshot_path(root, replacement)
        item = {'disposition': disposition, 'reason': reason, 'decision_ref': decision_ref,
                'replacement': replacement, 'recorded_at': datetime.now(timezone.utc).isoformat()}
        record = {'format_version': FORMAT, 'revision': old['revision'] + 1,
                  'decisions': dict(old['decisions'], **{snapshot: item})}
        fd, name = tempfile.mkstemp(prefix='.dispositions-', dir=root)
        temp = Path(name)
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(canonical_bytes(record) + b'\n'); stream.flush(); os.fsync(stream.fileno())
            os.replace(temp, root / 'dispositions.json')
        finally:
            temp.unlink(missing_ok=True)
        return record
