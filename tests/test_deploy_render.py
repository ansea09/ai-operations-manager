"""Exercise the operator's deployment gate without making network requests."""
from contextlib import contextmanager, ExitStack
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx2

from scripts import deploy_render as gate


SNAPSHOT = 'a' * 64
COMMIT = 'b' * 40
ORIGIN = 'https://test-library.onrender.com'
SERVICE = 'srv-aom1'
CONFIG = {'origin': ORIGIN, 'schema': 1, 'sha256': 'd' * 64,
          'covered_fields': ['startCommand'], 'unobserved': ['environment_variable_values']}
BASE = {'schema': 1, 'service': SERVICE, 'origin': ORIGIN, 'deploy_id': 'dep-old',
        'commit': '1' * 40, 'snapshot': '2' * 64, 'server_version': '0.26.0'}
POLICY = {'format': 'aom-publication-control-v1', 'revision': 3, 'editions': {
    SNAPSHOT: {'disposition': 'available', 'replacement': None}}}


def receipt(doc):
    return {'revision': doc['revision'], 'sha256': gate.sha256_bytes(gate.canonical_bytes(doc))}


class RenderPreflightTests(unittest.TestCase):
    def test_baseline_observation_is_read_only_and_rejects_reserved_service(self):
        args = SimpleNamespace(service=SERVICE, baseline_only=True, configuration_only=False, deploy=False, resume=False)
        with tempfile.TemporaryDirectory() as tmp:
            pending = Path(tmp) / 'pending'
            @contextmanager
            def lock(service):
                self.assertEqual(SERVICE, service)
                yield pending
            with patch.object(gate, 'service_lock', side_effect=lock), \
                    patch.object(gate, 'deployment_baseline', return_value=BASE) as observe, \
                    patch.object(gate, 'candidate_snapshot') as build, patch.object(gate, 'submit') as submit:
                self.assertEqual({'service': SERVICE, 'publication_base': BASE}, gate.run(args))
                pending.write_text('{}')
                with self.assertRaisesRegex(gate.Refused, 'reservation'): gate.run(args)
                self.assertEqual(1, observe.call_count)
                build.assert_not_called(); submit.assert_not_called()

    def test_configuration_observation_does_not_build_or_deploy(self):
        args = SimpleNamespace(service=SERVICE, configuration_only=True, deploy=False, resume=False)
        with patch.object(gate, 'service_configuration', return_value=CONFIG), \
                patch.object(gate, 'candidate_snapshot') as build, patch.object(gate, 'submit') as submit:
            self.assertEqual({'service': SERVICE, 'service_configuration': CONFIG}, gate.run(args))
            build.assert_not_called(); submit.assert_not_called()

    def test_scope_receipt_binds_frozen_configuration_and_package(self):
        identity = {'commit': COMMIT, 'snapshot': SNAPSHOT, 'service': SERVICE}
        binding = {'service_configuration': CONFIG, 'package_content_id': 'c' * 64, 'publication_base': BASE}
        result = {**identity, 'status': 'admitted', 'plan_sha256': 'f' * 64,
                  'release_policy': 'aom-release-scope-v2', 'configuration_sha256': CONFIG['sha256'],
                  'package_content_id': 'c' * 64, 'publication_base': BASE}
        with patch.object(gate.subprocess, 'run', return_value=SimpleNamespace(returncode=0, stdout=json.dumps(result))):
            self.assertEqual('f' * 64, gate.trial_receipt(Path('/controller'), 'admit', Path('/run'), identity, binding=binding))
            for changed in (None, {**binding, 'package_content_id': '0' * 64},
                            {**binding, 'publication_base': {**BASE, 'commit': '3' * 40}},
                            {**binding, 'service_configuration': {**CONFIG, 'sha256': '0' * 64}}):
                with self.subTest(binding=changed), self.assertRaises(gate.Refused):
                    gate.trial_receipt(Path('/controller'), 'admit', Path('/run'), identity, binding=changed)
        for old in ({**result, 'release_policy': 'aom-release-scope-v1'},
                    {k: v for k, v in result.items() if k != 'publication_base'}):
            with patch.object(gate.subprocess, 'run', return_value=SimpleNamespace(returncode=0, stdout=json.dumps(old))):
                with self.assertRaises(gate.Refused):
                    gate.trial_receipt(Path('/controller'), 'admit', Path('/run'), identity, binding=binding)

    def test_baseline_joins_provider_commit_and_served_edition(self):
        row = {'id': BASE['deploy_id'], 'status': 'live', 'commit': {'id': BASE['commit']}}
        with patch.object(gate, 'service_origin', return_value=ORIGIN), \
                patch.object(gate, 'served_identity', return_value={k: BASE[k] for k in ('snapshot', 'server_version')}), \
                patch.object(gate, 'deploy_history', return_value=[row]):
            self.assertEqual(BASE, gate.deployment_baseline(SERVICE))
        changed = {**row, 'id': 'dep-replaced'}
        with patch.object(gate, 'service_origin', return_value=ORIGIN), \
                patch.object(gate, 'served_identity', return_value={k: BASE[k] for k in ('snapshot', 'server_version')}), \
                patch.object(gate, 'deploy_history', side_effect=[[row], [changed]]):
            with self.assertRaisesRegex(gate.Refused, 'changed during observation'):
                gate.deployment_baseline(SERVICE)

    def test_baseline_refuses_missing_ambiguous_or_inflight_live_state(self):
        row = {'id': BASE['deploy_id'], 'status': 'live', 'commit': {'id': BASE['commit']}}
        for rows in ([], [row, row], [dict(row, status='deactivated')],
                     [row, dict(row, id='dep-next', status='build_in_progress')]):
            with self.subTest(rows=rows), patch.object(gate, 'service_origin', return_value=ORIGIN), \
                    patch.object(gate, 'deploy_history', return_value=rows), patch.object(gate, 'served_identity') as mcp:
                with self.assertRaises(gate.Refused): gate.deployment_baseline(SERVICE)
                mcp.assert_not_called()

    def test_unchanged_permit_in_newer_revision_works(self):
        with patch.object(gate, 'authority_policy', return_value=POLICY), \
                patch.object(gate, 'read_witness', return_value=receipt(POLICY)):
            self.assertEqual(receipt(POLICY), gate.matching_policy(ORIGIN, SNAPSHOT, 2, 5))

    def test_lag_waits_then_reads_both_views_again(self):
        current = receipt(POLICY)
        with patch.object(gate, 'authority_policy', return_value=POLICY) as authority, \
                patch.object(gate, 'read_witness', side_effect=[dict(current, revision=2), current]), \
                patch.object(gate.time, 'sleep'):
            self.assertEqual(current, gate.matching_policy(ORIGIN, SNAPSHOT, 3, 5))
            self.assertEqual(2, authority.call_count)

    def test_deadline_expires_while_render_serves_old_receipt(self):
        now = [0.]
        def sleep(seconds):
            now[0] += seconds
        with patch.object(gate, 'authority_policy', return_value=POLICY), \
                patch.object(gate, 'read_witness', return_value=dict(receipt(POLICY), revision=2)), \
                patch.object(gate.time, 'monotonic', side_effect=lambda: now[0]), \
                patch.object(gate.time, 'sleep', side_effect=sleep):
            with self.assertRaisesRegex(gate.Refused, 'deadline'):
                gate.matching_policy(ORIGIN, SNAPSHOT, 3, 2)

    def test_same_revision_other_digest_is_a_conflict(self):
        with patch.object(gate, 'authority_policy', return_value=POLICY), \
                patch.object(gate, 'read_witness', return_value={'revision': 3, 'sha256': '0' * 64}):
            with self.assertRaisesRegex(gate.Refused, 'same policy revision'):
                gate.matching_policy(ORIGIN, SNAPSHOT, 3, 5)

    def test_revocation_or_replacement_during_wait_stops_submission(self):
        for editions in ({}, {SNAPSHOT: {'disposition': 'republication_blocked', 'replacement': None}},
                         {'c' * 64: {'disposition': 'available', 'replacement': None}},
                         {SNAPSHOT: {'disposition': 'unavailable', 'replacement': 'd' * 64}}):
            with self.subTest(editions=editions), \
                    patch.object(gate, 'authority_policy', side_effect=[POLICY, dict(POLICY, revision=4, editions=editions)]), \
                    patch.object(gate, 'read_witness', return_value=dict(receipt(POLICY), revision=2)) as probe, \
                    patch.object(gate.time, 'sleep'):
                with self.assertRaises(gate.Refused):
                    gate.matching_policy(ORIGIN, SNAPSHOT, 3, 5)
                self.assertEqual(1, probe.call_count)

    def test_minimum_revision_and_inconsistent_authority(self):
        with patch.object(gate, 'authority_policy', return_value=POLICY), patch.object(gate, 'read_witness') as probe:
            with self.assertRaisesRegex(gate.Refused, 'older'):
                gate.matching_policy(ORIGIN, SNAPSHOT, 4, 5)
            probe.assert_not_called()
        changed = deepcopy(POLICY)
        changed['editions']['d' * 64] = {'disposition': 'available', 'replacement': None}
        with patch.object(gate, 'authority_policy', side_effect=[POLICY, changed]), \
                patch.object(gate, 'read_witness', return_value=dict(receipt(POLICY), revision=2)), \
                patch.object(gate.time, 'sleep'):
            with self.assertRaisesRegex(gate.Refused, 'without a revision increase'):
                gate.matching_policy(ORIGIN, SNAPSHOT, 3, 5)

    def test_probe_refuses_redirect_missing_or_malformed_receipt(self):
        for status, body in [(302, ''), (404, ''), (503, ''), (200, '{}'), (200, 'null'),
                             (200, '{"revision":true,"sha256":"'+'f'*64+'"}'),
                             (200, '{"revision":3,"revision":4,"sha256":"'+'f'*64+'"}'),
                             (200, 'x' * 1025)]:
            @contextmanager
            def mock_stream(method, url, **kwargs):
                self.assertEqual(('GET', ORIGIN + '/ops/publication-policy'), (method, url))
                self.assertFalse(kwargs['follow_redirects'])
                self.assertEqual('no-cache', kwargs['headers']['Cache-Control'])
                yield httpx2.Response(status, text=body)
            with self.subTest(status=status, body=body[:40]), patch.object(gate.httpx2, 'stream', mock_stream):
                with self.assertRaises((ValueError, gate.Refused)):
                    gate.read_witness(ORIGIN, 5)

    def test_service_id_origin_and_repository_must_match(self):
        service = {'type': 'web_service', 'id': SERVICE, 'repo': 'https://github.com/'+gate.REPO,
                   'branch': 'main', 'serviceDetails': {'url': ORIGIN}, 'autoDeploy': 'no', 'autoDeployTrigger': 'off'}
        with patch.object(gate, 'command', return_value=json.dumps([{'service': service}])):
            self.assertEqual(ORIGIN, gate.service_origin(SERVICE))
            with self.assertRaises(gate.Refused):
                gate.service_origin('srv-different')
        for key, value in [('repo', 'https://github.com/example/other'), ('branch', 'other'), ('autoDeploy', 'yes'), ('autoDeployTrigger', 'commit'),
                           ('serviceDetails', {'url': 'https://test-library.onrender.com.other.com'}),
                           ('serviceDetails', {'url': 'http://test-library.onrender.com'})]:
            with self.subTest(key=key), patch.object(gate, 'command', return_value=json.dumps([{'service': dict(service, **{key:value})}])):
                with self.assertRaises(gate.Refused):
                    gate.service_origin(SERVICE)

    def test_wrong_commit_or_dirty_candidate_does_not_build(self):
        with patch.object(gate, 'build_release') as build:
            for results in [['e' * 40], [COMMIT, 'M corpus/bibliography.md']]:
                with patch.object(gate, 'command', side_effect=results), self.assertRaises(gate.Refused):
                    gate.candidate_snapshot(COMMIT)
            build.assert_not_called()

    def test_service_configuration_tracks_startup_changes_without_disclosing_commands(self):
        service = {'repo': 'repo', 'branch': 'main', 'autoDeploy': 'no', 'autoDeployTrigger': 'off',
                   'rootDir': '', 'serviceDetails': {'url': ORIGIN, 'env': 'python', 'runtime': 'python',
                   'plan': 'starter', 'region': 'oregon', 'healthCheckPath': '/healthz', 'numInstances': 1,
                   'envSpecificDetails': {'buildCommand': 'build private-value', 'startCommand': 'start private-value'}}}
        with patch.object(gate, 'service_record', return_value=service):
            before = gate.service_configuration(SERVICE)
            service['serviceDetails']['envSpecificDetails']['startCommand'] += ' changed'
            after = gate.service_configuration(SERVICE)
            self.assertNotEqual(before['sha256'], after['sha256'])
            self.assertNotIn('private-value', json.dumps(after))
            self.assertIn('environment_variable_values', after['unobserved'])
            del service['serviceDetails']['runtime']
            with self.assertRaises(KeyError):
                gate.service_configuration(SERVICE)

    def test_inflight_or_duplicate_live_commit_blocks_submitting(self):
        for status in ['update_in_progress', 'queued', 'live']:
            with self.subTest(status=status), patch.object(gate, 'command', return_value=json.dumps([
                    {'id':'dep-a','status':status,'commit':{'id':COMMIT}}])):
                with self.assertRaises(gate.Refused):
                    gate.check_queue(SERVICE, COMMIT)


class ControlledReleaseTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.trials = self.root / 'trials'
        self.trials.mkdir()
        self.args = SimpleNamespace(service=SERVICE, commit=COMMIT, wait_seconds=5, deploy_wait_seconds=5,
                                    min_revision=3, deploy=True, resume=False,
                                    trial_run=self.trials, trial_controller=None)
        self.controller = self.root / 'controller' / 'scripts' / 'release_client_gate.py'
        self.controller.parent.mkdir(parents=True)
        self.controller.write_text("""import argparse, json
from pathlib import Path
parser = argparse.ArgumentParser()
parser.add_argument('phase')
for name in ('run','commit','snapshot','service'):
    parser.add_argument('--' + name)
parser.add_argument('--deploy-id')
parser.add_argument('--live-observed-at')
a = parser.parse_args()
run = Path(a.run)
with (run / 'phases').open('a') as f:
    print(a.phase, file=f)
if (run / ('fail-' + a.phase)).exists():
    raise SystemExit(1)
result = dict(commit=a.commit, snapshot=a.snapshot, service=a.service, plan_sha256='f'*64,
              status='admitted' if a.phase == 'admit' else 'public_verified')
if a.phase == 'public':
    assert a.deploy_id and a.live_observed_at
    result.update(deploy_id=a.deploy_id, live_observed_at=a.live_observed_at)
override = run / ('override-' + a.phase)
if override.exists():
    result.update(json.loads(override.read_text()))
print(json.dumps(result))
""")
        repo = self.controller.parents[1]
        def git(*args):
            return subprocess.check_output(['git', '-C', str(repo), *args], text=True).strip()
        git('init', '-q')
        git('add', 'scripts')
        git('-c', 'user.name=AOM test', '-c', 'user.email=test@invalid', '-c', 'commit.gpgsign=false',
            'commit', '-qm', 'test controller')
        self.config = self.root / 'config' / 'ai-operations-manager' / 'release-controller.json'
        self.config.parent.mkdir(parents=True, mode=0o700)
        self.config.write_text(json.dumps({'path': str(self.controller), 'revision': git('rev-parse', 'HEAD')}))
        stack.enter_context(patch.dict(os.environ, {'XDG_CONFIG_HOME': str(self.root/'config'),
                                                   'XDG_STATE_HOME': str(self.root/'state')}))
        self.build = stack.enter_context(patch.object(gate, 'candidate_snapshot', return_value=SNAPSHOT))
        self.configuration = stack.enter_context(patch.object(gate, 'service_configuration', return_value=CONFIG))
        self.baseline = stack.enter_context(patch.object(gate, 'deployment_baseline', return_value=BASE))
        self.package = stack.enter_context(patch.object(gate, 'package_identity', return_value='c' * 64))
        self.main = stack.enter_context(patch.object(gate, 'github', return_value=COMMIT))
        self.witness = stack.enter_context(patch.object(gate, 'matching_policy', return_value=receipt(POLICY)))
        self.created = []
        self.history = [{'id': 'dep-old', 'status': 'live', 'commit': {'id': '1'*40}}]
        self.status = 'live'
        self.unknown = False
        real_command = gate.command
        def provider(args, *a, **kw):
            if args[0] == 'git':
                return real_command(args, *a, **kw)
            self.assertEqual(['render', 'deploys'], args[:2])
            self.assertEqual(SERVICE, args[3])
            if args[2] == 'list':
                return json.dumps(self.history)
            self.assertEqual(['create', SERVICE, '--commit', COMMIT, '--confirm', '--output', 'json'], args[2:])
            self.assertEqual('submitting', self.record()['status'])
            self.assertTrue((gate.operator_state_dir() / (SERVICE + '.pending')).exists())
            self.created.append(args)
            self.history[-1]['status'] = 'deactivated'
            row = {'id': 'dep-new', 'status': self.status, 'commit': {'id': COMMIT}}
            self.history.insert(0, row)
            if self.unknown:
                raise gate.Refused('timeout')
            return json.dumps(row)
        stack.enter_context(patch.object(gate, 'command', side_effect=provider))

    def test_changed_published_base_after_admission_prevents_provider_write(self):
        self.baseline.side_effect = [BASE, {**BASE, 'deploy_id': 'dep-other'}]
        with self.assertRaisesRegex(gate.Refused, 'baseline changed'):
            gate.run(self.args)
        self.assertEqual([], self.created)
        self.assertFalse((self.trials / 'render-deployment.json').exists())
        self.assertFalse((gate.operator_state_dir() / (SERVICE + '.pending')).exists())

    def phases(self):
        path = self.trials / 'phases'
        return path.read_text().splitlines() if path.exists() else []

    def record(self):
        return json.loads((self.trials / 'render-deployment.json').read_text())

    def resume(self):
        self.args.deploy = False
        self.args.resume = True
        return gate.run(self.args)

    def test_dry_run_works_without_installed_controller_or_trials(self):
        self.args.deploy = False
        self.args.trial_run = None
        self.config.unlink()
        self.assertEqual('preflight_passed', gate.run(self.args)['status'])
        self.assertEqual([], self.created)
        self.assertEqual([], self.phases())

    def test_only_admitted_exact_release_goes_live_and_runs_public(self):
        result = gate.run(self.args)
        self.assertEqual(('public_verified', 'dep-new', 'f'*64),
                         (result['status'], result['deploy_id'], result['plan_sha256']))
        self.assertEqual(['admit', 'admit', 'public'], self.phases())
        self.assertEqual(1, len(self.created))
        self.assertEqual('public_verified', self.record()['status'])
        self.assertEqual('c' * 64, result['package_content_id'])
        self.assertEqual(CONFIG, result['service_configuration'])
        with self.assertRaisesRegex(gate.Refused, '--resume'):
            gate.run(self.args)
        self.assertEqual(1, len(self.created))

    def test_no_uninstalled_dirty_or_alternative_controller(self):
        self.args.trial_controller = self.root / 'other'
        with self.assertRaisesRegex(gate.Refused, 'installed'):
            gate.run(self.args)
        self.args.trial_controller = None
        self.controller.write_text('raise SystemExit(0)')
        with self.assertRaisesRegex(gate.Refused, 'clean'):
            gate.run(self.args)
        self.config.unlink()
        with self.assertRaisesRegex(gate.Refused, 'Install'):
            gate.run(self.args)
        self.assertEqual([], self.created)

    def test_candidate_denial_wrong_receipt_and_changed_policy_never_submit(self):
        flag = self.trials / 'fail-admit'
        flag.touch()
        with self.assertRaisesRegex(gate.Refused, 'admit'):
            gate.run(self.args)
        flag.unlink()
        override = self.trials / 'override-admit'
        for values in ({'commit': 'c'*40}, {'snapshot': '0'*64}, {'service': 'srv-other'},
                       {'status': 'public_verified'}, {'plan_sha256': 'no'}):
            with self.subTest(values=values):
                override.write_text(json.dumps(values))
                with self.assertRaisesRegex(gate.Refused, 'receipt'):
                    gate.run(self.args)
        override.unlink()
        self.witness.side_effect = gate.Refused('policy unavailable')
        with self.assertRaisesRegex(gate.Refused, 'policy unavailable'):
            gate.run(self.args)
        self.assertEqual([], self.created)

    def test_main_change_blocks_submission(self):
        self.main.side_effect = [COMMIT, 'c'*40]
        with self.assertRaisesRegex(gate.Refused, 'changed'):
            gate.run(self.args)
        self.assertEqual([], self.created)

    def test_package_or_configuration_change_before_submit_blocks_side_effect(self):
        for field, mock, before, after in (
                ('package', self.package, 'c' * 64, 'e' * 64),
                ('configuration', self.configuration, CONFIG, dict(CONFIG, sha256='e' * 64))):
            with self.subTest(field=field):
                mock.side_effect = [before, after]
                with self.assertRaisesRegex(gate.Refused, 'package or observed service configuration changed'):
                    gate.run(self.args)
                mock.side_effect = None
                self.assertEqual([], self.created)

    def test_configuration_change_after_live_retains_unresolved_run_without_redeploy(self):
        self.configuration.side_effect = [CONFIG, CONFIG, dict(CONFIG, sha256='e' * 64)]
        with self.assertRaisesRegex(gate.Refused, 'configuration changed'):
            gate.run(self.args)
        self.assertEqual('live_pending_public', self.record()['status'])
        self.assertEqual(1, len(self.created))
        self.configuration.side_effect = None
        self.configuration.return_value = dict(CONFIG, sha256='e' * 64)
        with self.assertRaisesRegex(gate.Refused, 'saved release identity'):
            self.resume()
        self.configuration.return_value = CONFIG
        self.assertEqual('public_verified', self.resume()['status'])
        self.assertEqual(1, len(self.created))

    def test_same_snapshot_does_not_allow_resuming_with_another_package(self):
        (self.trials / 'fail-public').touch()
        with self.assertRaises(gate.Refused):
            gate.run(self.args)
        self.package.return_value = 'e' * 64
        with self.assertRaisesRegex(gate.Refused, 'saved release identity'):
            self.resume()
        self.assertEqual(1, len(self.created))

    def test_pending_content_review_keeps_live_record_and_resumes_without_deploy(self):
        fail = self.trials / 'fail-public'
        fail.touch()
        with self.assertRaisesRegex(gate.Refused, 'public'):
            gate.run(self.args)
        self.assertEqual('live_pending_public', self.record()['status'])
        fail.unlink()
        override = self.trials / 'override-public'
        override.write_text(json.dumps({'plan_sha256': '0'*64}))
        with self.assertRaisesRegex(gate.Refused, 'frozen plan'):
            self.resume()
        for mismatch in ({'deploy_id':'dep-old'}, {'live_observed_at':'2025-01-01T00:00:00+00:00'}):
            override.write_text(json.dumps(mismatch))
            with self.assertRaisesRegex(gate.Refused, 'receipt'):
                self.resume()
        witness = self.record()['live_observed_at']
        mirror = self.trials / 'render-deployment.json'
        mirror.write_text(json.dumps(dict(self.record(), live_observed_at='2025-01-01T00:00:00+00:00')))
        override.unlink()
        self.assertEqual('public_verified', self.resume()['status'])
        self.assertEqual(witness, self.record()['live_observed_at'])
        self.assertEqual(1, len(self.created))

    def test_unknown_submission_reserves_service_across_runs_and_resumes_once(self):
        self.unknown = True
        with self.assertRaisesRegex(gate.Refused, 'unknown'):
            gate.run(self.args)
        self.assertEqual('submitting', self.record()['status'])
        other = self.root / 'other-run'
        other.mkdir()
        self.args.trial_run = other
        with self.assertRaisesRegex(gate.Refused, 'unresolved'):
            gate.run(self.args)
        self.args.trial_run = self.trials
        row = self.history.pop(0)
        with self.assertRaisesRegex(gate.Refused, 'no unique'):
            self.resume()
        self.history.extend([row, dict(row, id='dep-other')])
        with self.assertRaisesRegex(gate.Refused, 'no unique'):
            self.resume()
        self.history.pop()
        self.assertEqual('public_verified', self.resume()['status'])
        self.assertEqual(1, len(self.created))

    def test_no_public_on_failed_or_unconfirmed_live_deploy(self):
        self.status = 'build_failed'
        with self.assertRaisesRegex(gate.Refused, 'build_failed'):
            gate.run(self.args)
        self.assertNotIn('public', self.phases())
        with self.assertRaisesRegex(gate.Refused, 'No active service reservation'):
            self.resume()
        self.assertNotIn('public', self.phases())
        self.assertEqual(1, len(self.created))

    def test_wait_timeout_resumes_exact_id(self):
        self.status = 'build_in_progress'
        with patch.object(gate.time, 'monotonic', side_effect=[0., 6.]):
            with self.assertRaisesRegex(gate.Refused, 'not yet live'):
                gate.run(self.args)
        self.assertNotIn('public', self.phases())
        self.history[0]['status'] = 'live'
        self.history[0]['commit']['id'] = '0'*40
        with self.assertRaisesRegex(gate.Refused, 'deploy ID and commit'):
            self.resume()
        self.history[0]['commit']['id'] = COMMIT
        self.assertEqual('public_verified', self.resume()['status'])
        self.assertEqual(1, len(self.created))

    def test_service_lock_blocks_concurrent_invocation(self):
        with gate.service_lock(SERVICE):
            with self.assertRaisesRegex(gate.Refused, 'Another release'):
                gate.run(self.args)
        self.assertEqual([], self.created)


if __name__ == '__main__':
    unittest.main()
