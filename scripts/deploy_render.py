#!/usr/bin/env python3
"""Admit a tested commit, deploy it once, then verify the same scenarios against the public MCP."""
from __future__ import annotations

import argparse
import base64
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

import httpx2

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from aom.admission import FLAGS
from aom.branding import MCP_DISPLAY_NAME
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


class DeployEnded(Refused):
    """Render reports a terminal state for this exact ID and commit."""


def command(args, timeout=20):
    try:
        result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=timeout, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        raise Refused(f'{args[0]} command did not return a successful response.') from exc
    return result.stdout.strip()


def github(path, selector, timeout=10):
    return command(['gh', 'api', '--hostname', 'github.com', '-H', 'Cache-Control: no-cache',
                    f'repos/{REPO}/{path}', '--jq', selector], timeout)


def service_record(service_id):
    rows = json.loads(command(['render', 'services', '--output', 'json']))
    matches = [r['service'] for r in rows if r.get('service', {}).get('id') == service_id]
    if len(matches) != 1:
        raise Refused('Expected exactly one matching Render service.')
    svc = matches[0]
    url = svc['serviceDetails'].get('url', '')
    if (svc['type'] != 'web_service' or svc['repo'] != f'https://github.com/{REPO}' or svc['branch'] != 'main'
            or svc.get('autoDeploy') != 'no' or svc.get('autoDeployTrigger') != 'off'
            or not re.fullmatch(r'https://[a-z0-9]+(?:-[a-z0-9]+)*\.onrender\.com', url)):
        raise Refused('Render did not identify a web service with manual deploys for this repository, main branch and provider origin.')
    return svc


def service_origin(service_id):
    return service_record(service_id)['serviceDetails']['url']


def service_configuration(service_id):
    """Bind observed deployment settings; never store commands or secret values."""
    svc = service_record(service_id)
    details = svc['serviceDetails']
    fields = {key: svc[key] for key in ('repo', 'branch', 'autoDeploy', 'autoDeployTrigger', 'rootDir')}
    fields.update({key: details[key] for key in
                   ('env', 'runtime', 'healthCheckPath', 'plan', 'region', 'numInstances')})
    fields.update({key: details['envSpecificDetails'][key] for key in ('buildCommand', 'startCommand')})
    return {'origin': details['url'], 'schema': 1,
            'sha256': sha256_bytes(canonical_bytes(fields)), 'covered_fields': sorted(fields),
            'unobserved': ['environment_variable_values', 'secret_files', 'provider_internal_configuration']}


def package_identity():
    return check(ROOT)['content_id']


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
    with httpx2.stream('GET', origin + '/ops/publication-policy', headers=headers,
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


def deploy_history(service_id):
    rows = json.loads(command(['render', 'deploys', 'list', service_id, '--output', 'json']))
    if not isinstance(rows, list) or not rows:
        raise Refused('Render returned no deployment history for the service.')
    return [row.get('deploy', row) for row in rows]


def check_queue(service_id, commit):
    history = deploy_history(service_id)
    for deploy in history:
        if deploy['status'] not in FINISHED:
            raise Refused('Render has an unfinished or unrecognized deployment. Inspect it before submitting.')
        if deploy['status'] == 'live' and deploy['commit']['id'] == commit:
            raise Refused('The requested commit is already live on this service.')
    return [deploy['id'] for deploy in history]


def served_identity(origin):
    """Read the actual serving edition, independently of the provider's Git record."""
    import asyncio
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    async def read():
        async with asyncio.timeout(25), httpx2.AsyncClient(timeout=10, follow_redirects=False) as http:
            async with streamable_http_client(origin + '/mcp', http_client=http) as (incoming, outgoing):
                async with ClientSession(incoming, outgoing) as client:
                    server = (await client.initialize()).server_info
                    reply = await client.call_tool('get_corpus_status', {})
                    value = (json.loads(reply.content[0].text, object_pairs_hook=_unique)
                             if getattr(reply, 'content', None) else reply.structured_content)
                    known_name = (server.name == 'AI Operations Manager'
                                  or server.name == server.title == MCP_DISPLAY_NAME)
                    if (reply.is_error or not known_name or value.get('status') != 'ok'
                            or value.get('tool') != 'get_corpus_status'
                            or not DIGEST.fullmatch(value.get('snapshot', ''))
                            or value.get('data', {}).get('server_version') != server.version):
                        raise Refused('The public MCP returned an invalid serving identity.')
                    return {'snapshot': value['snapshot'], 'server_version': server.version}
    return asyncio.run(read())


def deployment_baseline(service):
    """Call while holding the service lock; no unfinished provider deployment is admissible."""
    origin = service_origin(service)

    def current():
        rows = deploy_history(service)
        live = [r for r in rows if r['status'] == 'live']
        if any(r['status'] not in FINISHED for r in rows) or len(live) != 1:
            raise Refused('A unique completed live deployment is required for the release baseline.')
        row = live[0]
        if not re.fullmatch(r'dep-[a-z0-9]+', row['id']) or not re.fullmatch('[0-9a-f]{40}', row['commit']['id']):
            raise Refused('Invalid provider baseline identity.')
        return {'deploy_id': row['id'], 'commit': row['commit']['id']}

    before = current()
    observed = served_identity(origin)
    if current() != before:
        raise Refused('The deployed base changed during observation. Reconcile the release plan.')
    return {'schema': 1, 'service': service, 'origin': origin, **before, **observed}


def atomic_json(path, data):
    # A killed operator process must leave either complete state or no provider write.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode='w') as stream:
        tmp = Path(stream.name)
        try:
            json.dump(data, stream)
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(tmp, path)
            fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        finally:
            tmp.unlink(missing_ok=True)


def operator_state_dir():
    return Path(os.environ.get('XDG_STATE_HOME', Path.home() / '.local/state')) / 'aom-render-releases'


@contextmanager
def service_lock(service):
    directory = operator_state_dir()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if directory.is_symlink() or directory.stat().st_uid != os.getuid() or directory.stat().st_mode & 0o022:
        raise Refused('The deployment reservation directory must be owned and writable only by the operator.')
    with (directory / (service + '.lock')).open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Refused('Another release command is active for this service.') from exc
        yield directory / (service + '.pending')


def trusted_controller(requested):
    directory = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')) / 'ai-operations-manager'
    config = directory / 'release-controller.json'
    if not config.is_file() or any(path.is_symlink() or path.stat().st_uid != os.getuid()
                                   or path.stat().st_mode & 0o022 for path in (directory, config)):
        raise Refused('Install the operator-owned release-controller.json before deploying.')
    pin = json.loads(config.read_text(), object_pairs_hook=_unique)
    authorized = Path(pin['path'])
    controller = authorized.resolve(strict=True)
    if (not authorized.is_absolute() or controller != authorized or controller.parts[-2:] != ('scripts', 'release_client_gate.py')
            or not re.fullmatch(r'[0-9a-f]{40}', pin['revision'])
            or requested is not None and Path(requested).resolve() != controller):
        raise Refused('The selected controller does not match the installed operator configuration.')
    repo = controller.parents[1]
    git = ['git', '-C', str(repo)]
    if (command([*git, 'rev-parse', '--show-toplevel']) != str(repo)
            or command([*git, 'rev-parse', 'HEAD']) != pin['revision']
            or command([*git, 'ls-files', '--error-unmatch', '--', 'scripts/release_client_gate.py']) != 'scripts/release_client_gate.py'
            or command([*git, 'status', '--porcelain=v1', '--untracked-files=all'])
            or command([*git, 'ls-files', '--others', '--ignored', '--exclude-standard', '--', 'scripts'])):
        raise Refused('Restore the clean release controller checkout at the pinned revision.')
    return controller, pin['revision']


def trial_receipt(controller, phase, run_dir, identity, expected_plan=None, live=None, binding=None):
    cmd = [sys.executable, '-B', str(controller), phase, '--run', str(run_dir),
           '--commit', identity['commit'], '--snapshot', identity['snapshot'], '--service', identity['service']]
    if live is not None:
        cmd.extend(['--deploy-id', live['deploy_id'], '--live-observed-at', live['live_observed_at']])
    # Preserve the controller's operator-facing diagnostics but keep its JSON out of provider logs.
    trial = subprocess.run(cmd, cwd=controller.parent, stdout=subprocess.PIPE, text=True)
    if trial.returncode:
        raise Refused(f'The {phase} client gate is incomplete or failed. Inspect the recorded trial run.')
    result = json.loads(trial.stdout, object_pairs_hook=_unique)
    if not isinstance(result, dict):
        raise Refused('The trial controller returned a non-object receipt.')
    if result.get('release_policy') is not None:
        if (result.get('release_policy') != 'aom-release-scope-v2' or binding is None
                or result.get('configuration_sha256') != binding['service_configuration']['sha256']
                or result.get('package_content_id') != binding['package_content_id']
                or result.get('publication_base') != binding.get('publication_base')
                or not isinstance(result.get('publication_base'), dict)):
            raise Refused('The scope-based admission differs from the package, configuration or published baseline.')
    expected = dict(identity, status={'admit': 'admitted', 'public': 'public_verified'}[phase])
    if live is not None:
        expected.update(live)
    if (not isinstance(result, dict) or any(result.get(key) != value for key, value in expected.items())
            or not isinstance(result.get('plan_sha256'), str) or not DIGEST.fullmatch(result['plan_sha256'])
            or expected_plan is not None and result['plan_sha256'] != expected_plan):
        raise Refused(f'The {phase} receipt does not match this release and its frozen plan.')
    return result['plan_sha256']


def submit(service, commit):
    try:
        deploy = json.loads(command(['render', 'deploys', 'create', service, '--commit', commit,
                                     '--confirm', '--output', 'json'], timeout=45))
        if (not isinstance(deploy, dict) or not re.fullmatch(r'dep-[a-z0-9]+', deploy.get('id', ''))
                or deploy['commit']['id'] != commit or not isinstance(deploy['status'], str)):
            raise ValueError
        return deploy['id']
    except (Refused, KeyError, TypeError, ValueError) as exc:
        raise Refused('Deployment submission outcome is unknown. Use --resume with the same run directory.') from exc


def wait_live(state, wait):
    deadline = time.monotonic() + wait
    while True:
        history = deploy_history(state['service'])
        matches = [row for row in history if row['id'] == state['deploy_id']]
        if len(matches) != 1 or matches[0]['commit']['id'] != state['commit']:
            raise Refused('Render could not confirm the recorded deploy ID and commit. Inspect and resume.')
        status = matches[0]['status']
        if status == 'live':
            if any(row['status'] == 'live' and row['id'] != state['deploy_id'] for row in history):
                raise Refused('Render reported multiple live deployments. Inspect and resume.')
            return
        if status in FINISHED:
            raise DeployEnded(f'The recorded deployment ended with status {status}.')
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise Refused('The recorded deployment is not yet live. Use --resume with the same run directory.')
        time.sleep(min(5, remaining))


def release(args, snapshot, configuration, package_id):
    if args.trial_run is None:
        raise Refused('Supply --trial-run and install the trusted release controller for a release.')
    run_dir = Path(args.trial_run).resolve(strict=True)
    controller, revision = trusted_controller(args.trial_controller)
    if (not run_dir.is_dir() or run_dir.is_relative_to(ROOT) or controller.is_relative_to(run_dir)
            or run_dir.is_relative_to(controller.parents[1])):
        raise Refused('Keep the trial directory separate from the release and controller checkouts.')
    identity = {'commit': args.commit, 'snapshot': snapshot, 'service': args.service}
    origin = configuration['origin']
    state_file = run_dir / 'render-deployment.json'
    with service_lock(args.service) as pending:
        reserved = json.loads(pending.read_text(), object_pairs_hook=_unique) if pending.exists() else None
        if reserved is not None and reserved['run'] != str(run_dir):
            raise Refused('An unresolved submission exists for this service. Resume its original run first.')
        if args.resume and reserved is None:
            raise Refused('No active service reservation matches this run. Inspect its recorded outcome.')
        if args.deploy and (reserved is not None or state_file.exists()):
            raise Refused('Use --resume for a recorded submission.')

        def save(state):
            # The operator reservation is authoritative. A crash between these writes leaves a repairable mirror.
            atomic_json(pending, {'run': str(run_dir), 'state': state})
            atomic_json(state_file, state)

        binding = dict(identity, origin=origin, min_revision=args.min_revision,
                       controller=str(controller), controller_revision=revision,
                       package_content_id=package_id, service_configuration=configuration,
                       publication_base=reserved['state'].get('publication_base') if args.resume else deployment_baseline(args.service))

        def unchanged():
            if package_identity() != package_id or service_configuration(args.service) != configuration:
                raise Refused('Candidate package or observed service configuration changed. Reconcile this run before release.')
        if args.resume:
            state = reserved['state']
            if any(state.get(k) != v for k, v in binding.items()):
                raise Refused('The saved release identity or controller changed.')
            trial_receipt(controller, 'admit', run_dir, identity, state['plan_sha256'], binding=binding)
            if 'deploy_id' not in state:
                matches = [row for row in deploy_history(args.service) if row['commit']['id'] == args.commit
                           and row['id'] not in state['prior_deploys']]
                if len(matches) != 1 or not re.fullmatch(r'dep-[a-z0-9]+', matches[0]['id']):
                    raise Refused('The uncertain submission has no unique matching deployment. Reconcile with Render.')
                state.update(deploy_id=matches[0]['id'], status='submitted')
                save(state)
        else:
            if github('git/ref/heads/main', '.object.sha') != args.commit:
                raise Refused('The candidate is not the current main commit.')
            check_queue(args.service, args.commit)
            plan = trial_receipt(controller, 'admit', run_dir, identity, binding=binding)
            witness = matching_policy(origin, snapshot, args.min_revision, args.wait_seconds)
            if trusted_controller(controller) != (controller, revision) or candidate_snapshot(args.commit) != snapshot:
                raise Refused('The local candidate or trial controller changed while waiting.')
            trial_receipt(controller, 'admit', run_dir, identity, plan, binding=binding)
            if github('git/ref/heads/main', '.object.sha') != args.commit:
                raise Refused('Main changed while waiting. Recheck the intended candidate.')
            prior = check_queue(args.service, args.commit)
            unchanged()
            if deployment_baseline(args.service) != binding['publication_base']:
                raise Refused('The published baseline changed after candidate checks. Freeze a new plan before deployment.')
            state = dict(binding, status='submitting', plan_sha256=plan, prior_deploys=prior, policy=witness,
                         submission_started_at=datetime.now(timezone.utc).isoformat())
            save(state)
            state.update(deploy_id=submit(args.service, args.commit), status='submitted')
            save(state)
        try:
            wait_live(state, args.deploy_wait_seconds)
            state.setdefault('live_observed_at', datetime.now(timezone.utc).isoformat())
            state['status'] = 'live_pending_public'
            save(state)
            if trusted_controller(controller) != (controller, revision):
                raise Refused('The installed trial controller changed during deployment.')
            live = {k: state[k] for k in ('deploy_id', 'live_observed_at')}
            trial_receipt(controller, 'public', run_dir, identity, state['plan_sha256'], live, binding=binding)
            wait_live(state, 0)
            unchanged()
        except DeployEnded:
            state['status'] = 'deployment_ended'
            save(state)
            pending.unlink(missing_ok=True)
            raise
        state['status'] = 'public_verified'
        save(state)
        pending.unlink(missing_ok=True)
        return {k: state[k] for k in ('status', 'deploy_id', 'live_observed_at', 'commit', 'snapshot', 'service',
                                     'package_content_id', 'service_configuration', 'plan_sha256', 'policy')}


def run(args):
    if getattr(args, 'baseline_only', False):
        if (not re.fullmatch(r'srv-[a-z0-9]+', args.service) or args.deploy or args.resume
                or getattr(args, 'configuration_only', False)):
            raise Refused('Baseline observation requires one service and no deployment action.')
        with service_lock(args.service) as pending:
            if pending.exists():
                raise Refused('Resolve the current service reservation before choosing a release baseline.')
            return {'service': args.service, 'publication_base': deployment_baseline(args.service)}
    if getattr(args, 'configuration_only', False):
        if not re.fullmatch(r'srv-[a-z0-9]+', args.service) or args.deploy or args.resume:
            raise Refused('Configuration observation requires one service and no deployment action.')
        return {'service': args.service, 'service_configuration': service_configuration(args.service)}
    if (not re.fullmatch(r'srv-[a-z0-9]+', args.service) or args.min_revision < 1
            or not 1 <= args.wait_seconds <= 900 or not 1 <= args.deploy_wait_seconds <= 3600):
        raise Refused('Supply a valid service, revision and bounded wait times.')
    snapshot = candidate_snapshot(args.commit)
    package_id = package_identity()
    configuration = service_configuration(args.service)
    origin = configuration['origin']
    if args.deploy or args.resume:
        return release(args, snapshot, configuration, package_id)
    witness = matching_policy(origin, snapshot, args.min_revision, args.wait_seconds)
    return dict(commit=args.commit, snapshot=snapshot, service=args.service, origin=origin,
                package_content_id=package_id, service_configuration=configuration,
                policy=witness, status='preflight_passed')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--service', required=True)
    parser.add_argument('--commit')
    parser.add_argument('--min-revision', type=int, help='Revision of the operator decision or later')
    parser.add_argument('--configuration-only', action='store_true', help='Read the observed configuration without building, publication preflight or deploying')
    parser.add_argument('--baseline-only', action='store_true', help='Observe the completed live deployment and actual MCP edition without deploying')
    parser.add_argument('--wait-seconds', type=int, default=360, help='Maximum time to reconcile policy views (1–900)')
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--deploy', action='store_true', help='Admit, submit once, wait for live and verify public trials')
    action.add_argument('--resume', action='store_true', help='Reconcile an existing submission and finish its public trials')
    parser.add_argument('--trial-run', type=Path, help='Private directory with the frozen plan and first answers')
    parser.add_argument('--trial-controller', type=Path, help='Optional cross-check against the installed trial controller')
    parser.add_argument('--deploy-wait-seconds', type=int, default=900, help='Wait for the exact deploy to go live (1–3600)')
    try:
        args = parser.parse_args(argv)
        if not (args.configuration_only or args.baseline_only) and (args.commit is None or args.min_revision is None):
            parser.error('--commit and --min-revision are required except for read-only configuration/baseline observation')
        print(json.dumps(run(args)))
        return 0
    except Refused as exc:
        print(json.dumps({'status': 'refused', 'reason': str(exc)}), file=sys.stderr)
    except (AOMError, KeyError, TypeError, ValueError, OSError, httpx2.HTTPError) as exc:
        print(json.dumps({'status': 'refused', 'reason': 'Unavailable or invalid preflight input.',
                          'error_type': type(exc).__name__}), file=sys.stderr)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
