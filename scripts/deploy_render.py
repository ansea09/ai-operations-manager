#!/usr/bin/env python3
"""Check the running Render service's publication policy before deploying an exact commit."""
from __future__ import annotations

import argparse
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from aom.admission import FLAGS
from aom.common import AOMError, canonical_bytes, sha256_bytes
from aom.policy_document import _unique, parse_policy
from scripts.build_release import build_release
from scripts.check_public_package import check

REPO = 'ansea09/ai-operations-manager'
POLICY_BRANCH = 'aom-publication-control'
DIGEST = re.compile('[0-9a-f]{64}')
FINISHED = {'live', 'deactivated', 'canceled', 'build_failed', 'pre_deploy_failed', 'update_failed'}


class Refused(Exception):
    """A safe operator-facing reason."""


def command(args, timeout=20):
    try:
        result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=timeout, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        raise Refused(f'{args[0]} command did not return a successful response.') from exc
    return result.stdout.strip()


def github(path, selector, timeout=10):
    return command(['gh', 'api', '--hostname', 'github.com', '-H', 'Cache-Control: no-cache',
                    f'repos/{REPO}/{path}', '--jq', selector], timeout)


def service_origin(service_id):
    rows = json.loads(command(['render', 'services', '--output', 'json']))
    matches = [r['service'] for r in rows if r.get('service', {}).get('id') == service_id]
    if len(matches) != 1:
        raise Refused('Expected exactly one matching Render service.')
    svc = matches[0]
    url = svc['serviceDetails'].get('url', '')
    if (svc['type'] != 'web_service' or svc['repo'] != f'https://github.com/{REPO}' or svc['branch'] != 'main'
            or not re.fullmatch(r'https://[a-z0-9]+(?:-[a-z0-9]+)*\.onrender\.com', url)):
        raise Refused('Render did not identify a web service for this repository, main branch and provider origin.')
    return url


def candidate_snapshot(commit):
    if not re.fullmatch('[0-9a-f]{40}', commit) or command(['git', 'rev-parse', 'HEAD']) != commit:
        raise Refused('Check out the exact full candidate commit.')
    if command(['git', 'status', '--porcelain=v1', '--untracked-files=all']):
        raise Refused('The candidate checkout must be clean.')
    check(ROOT)
    with tempfile.TemporaryDirectory(prefix='aom-render-candidate-') as temp:
        return build_release(ROOT, Path(temp) / 'release')


def authority_policy(timeout):
    repository = os.environ.get('AOM_OPERATOR_POLICY_REPOSITORY')
    if repository:
        from scripts.publish_policy import read_authority
        with tempfile.TemporaryDirectory(prefix='aom-policy-preflight-') as state:
            return read_authority(repository, Path(state), timeout)
    # The Contents API resolves the moving operator branch on each read; deploys cannot pin an old permit.
    encoded = github(f'contents/policy.json?ref={POLICY_BRANCH}', '.content', timeout)
    raw = base64.b64decode(''.join(encoded.split()), validate=True)
    return parse_policy(raw)


def read_witness(origin, timeout):
    deadline = time.monotonic() + timeout
    headers = {'Accept': 'application/json', 'Cache-Control': 'no-cache'}
    raw = bytearray()
    with httpx.stream('GET', origin + '/ops/publication-policy', headers=headers,
                      follow_redirects=False, timeout=timeout) as response:
        if response.status_code != 200:
            raise Refused(f'Render publication probe returned HTTP {response.status_code}.')
        for chunk in response.iter_bytes():
            if time.monotonic() >= deadline or len(raw) + len(chunk) > 1024:
                raise Refused('Render publication probe exceeded its response bounds.')
            raw.extend(chunk)
    value = json.loads(raw, object_pairs_hook=_unique)
    if (not isinstance(value, dict) or set(value) != {'revision', 'sha256'}
            or type(value['revision']) is not int or value['revision'] <= 0
            or not isinstance(value['sha256'], str) or not DIGEST.fullmatch(value['sha256'])):
        raise Refused('Render publication probe returned an invalid receipt.')
    return value


def matching_policy(origin, snapshot, min_revision, wait):
    deadline = time.monotonic() + wait
    previous = None
    last_seen = None

    def budget():
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            message = 'The policy views did not match before the deadline.'
            if previous and last_seen:
                message += f' Authority revision {previous["revision"]}, Render revision {last_seen["revision"]}.'
            raise Refused(message)
        return min(10, remaining)

    while True:
        policy = authority_policy(budget())
        revision = policy['revision']
        if revision < min_revision:
            raise Refused('The current authority is older than the required publication revision.')
        item = policy['editions'].get(snapshot)
        if not item:
            raise Refused('The current authority has no decision for the candidate snapshot.')
        serve, _, activate = FLAGS[item['disposition']]
        if not (serve and activate):
            raise Refused('The current authority forbids serving or activating the candidate.')
        expected = {'revision': revision, 'sha256': sha256_bytes(canonical_bytes(policy))}
        if previous and (revision < previous['revision'] or revision == previous['revision'] and expected != previous):
            raise Refused('The authority revision regressed or changed content without a revision increase.')
        previous = expected
        seen = read_witness(origin, budget())
        last_seen = seen
        budget()
        if seen == expected:
            return seen
        if seen['revision'] == revision:
            raise Refused('Render and the authority disagree at the same policy revision.')
        time.sleep(min(5, budget()))


def check_queue(service_id, commit):
    rows = json.loads(command(['render', 'deploys', 'list', service_id, '--output', 'json']))
    if not isinstance(rows, list) or not rows:
        raise Refused('Render returned no deployment history for the service.')
    for row in rows:
        deploy = row.get('deploy', row)
        if deploy['status'] not in FINISHED:
            raise Refused('Render has an unfinished or unrecognized deployment. Inspect it before submitting.')
        if deploy['status'] == 'live' and deploy['commit']['id'] == commit:
            raise Refused('The requested commit is already live on this service.')


def run(args):
    if not re.fullmatch(r'srv-[a-z0-9]+', args.service) or args.min_revision < 1 or not 1 <= args.wait_seconds <= 900:
        raise Refused('Supply a Render service ID, a positive minimum revision and a wait of 1–900 seconds.')
    snapshot = candidate_snapshot(args.commit)
    origin = service_origin(args.service)
    if args.deploy:
        if github('git/ref/heads/main', '.object.sha') != args.commit:
            raise Refused('The candidate is not the current main commit.')
        check_queue(args.service, args.commit)
    witness = matching_policy(origin, snapshot, args.min_revision, args.wait_seconds)
    result = {'commit': args.commit, 'snapshot': snapshot, 'service': args.service, 'origin': origin, 'policy': witness}
    if not args.deploy:
        return dict(result, status='preflight_passed')
    # The wait may outlive another operator's deployment or a change to main.
    if github('git/ref/heads/main', '.object.sha') != args.commit:
        raise Refused('Main changed while waiting. Recheck the intended candidate.')
    check_queue(args.service, args.commit)
    try:
        deploy = json.loads(command(['render', 'deploys', 'create', args.service, '--commit', args.commit,
                                     '--confirm', '--output', 'json'], timeout=45))
        if (not isinstance(deploy, dict) or not re.fullmatch(r'dep-[a-z0-9]+', deploy.get('id', ''))
                or deploy['commit']['id'] != args.commit or not isinstance(deploy['status'], str)):
            raise ValueError
    except (Refused, KeyError, TypeError, ValueError) as exc:
        raise Refused('Deployment submission outcome is unknown. Inspect Render history for this service and commit before retrying.') from exc
    return dict(result, status='submitted', deploy_id=deploy['id'], deploy_status=deploy['status'])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--service', required=True)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--min-revision', required=True, type=int, help='Revision of the operator decision or later')
    parser.add_argument('--wait-seconds', type=int, default=360, help='Maximum time to reconcile policy views (1–900)')
    parser.add_argument('--deploy', action='store_true', help='Submit the verified commit once; otherwise only check')
    try:
        print(json.dumps(run(parser.parse_args(argv))))
        return 0
    except Refused as exc:
        print(json.dumps({'status': 'refused', 'reason': str(exc)}), file=sys.stderr)
    except (AOMError, KeyError, TypeError, ValueError, OSError, httpx.HTTPError) as exc:
        print(json.dumps({'status': 'refused', 'reason': 'Unavailable or invalid preflight input.',
                          'error_type': type(exc).__name__}), file=sys.stderr)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
