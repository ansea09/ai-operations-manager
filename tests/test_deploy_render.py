"""Exercise the operator's deployment gate without making network requests."""
from contextlib import contextmanager
from copy import deepcopy
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx

from scripts import deploy_render as gate


SNAPSHOT = 'a' * 64
COMMIT = 'b' * 40
ORIGIN = 'https://test-library.onrender.com'
SERVICE = 'srv-aom1'
POLICY = {'format': 'aom-publication-control-v1', 'revision': 3, 'editions': {
    SNAPSHOT: {'disposition': 'available', 'replacement': None}}}


def receipt(doc):
    return {'revision': doc['revision'], 'sha256': gate.sha256_bytes(gate.canonical_bytes(doc))}


class RenderPreflightTests(unittest.TestCase):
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
                yield httpx.Response(status, text=body)
            with self.subTest(status=status, body=body[:40]), patch.object(gate.httpx, 'stream', mock_stream):
                with self.assertRaises((ValueError, gate.Refused)):
                    gate.read_witness(ORIGIN, 5)

    def test_service_id_origin_and_repository_must_match(self):
        service = {'type': 'web_service', 'id': SERVICE, 'repo': 'https://github.com/'+gate.REPO,
                   'branch': 'main', 'serviceDetails': {'url': ORIGIN}}
        with patch.object(gate, 'command', return_value=json.dumps([{'service': service}])):
            self.assertEqual(ORIGIN, gate.service_origin(SERVICE))
            with self.assertRaises(gate.Refused):
                gate.service_origin('srv-different')
        for key, value in [('repo', 'https://github.com/example/other'), ('branch', 'other'),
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

    def test_inflight_or_duplicate_live_commit_blocks_submitting(self):
        for status in ['update_in_progress', 'queued', 'live']:
            with self.subTest(status=status), patch.object(gate, 'command', return_value=json.dumps([
                    {'id':'dep-a','status':status,'commit':{'id':COMMIT}}])):
                with self.assertRaises(gate.Refused):
                    gate.check_queue(SERVICE, COMMIT)

    def test_check_only_and_single_submission(self):
        args = SimpleNamespace(service=SERVICE, commit=COMMIT, wait_seconds=5, min_revision=3, deploy=False)
        result = {'id': 'dep-example', 'status':'build_in_progress','commit':{'id':COMMIT}}
        with patch.object(gate, 'candidate_snapshot', return_value=SNAPSHOT), \
                patch.object(gate, 'service_origin', return_value=ORIGIN), \
                patch.object(gate, 'github', return_value=COMMIT), patch.object(gate, 'check_queue') as queue, \
                patch.object(gate, 'matching_policy', return_value=receipt(POLICY)) as observe, \
                patch.object(gate, 'command', return_value=json.dumps(result)) as submit:
            self.assertEqual('preflight_passed', gate.run(args)['status'])
            submit.assert_not_called()
            queue.assert_not_called()
            args.deploy = True
            self.assertEqual('dep-example', gate.run(args)['deploy_id'])
            self.assertEqual(2, observe.call_count)
            self.assertEqual(2, queue.call_count)
            submit.assert_called_once()
            self.assertEqual(SERVICE, submit.call_args.args[0][3])
            submit.reset_mock()
            submit.side_effect = gate.Refused('timeout')
            with self.assertRaisesRegex(gate.Refused, 'outcome is unknown'):
                gate.run(args)
            submit.assert_called_once()
            submit.reset_mock()
            observe.side_effect = gate.Refused('policy unavailable')
            with self.assertRaisesRegex(gate.Refused, 'policy unavailable'):
                gate.run(args)
            submit.assert_not_called()


if __name__ == '__main__':
    unittest.main()
