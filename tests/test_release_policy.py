"""A marked release consults current operator decisions independently of its bytes."""
from contextlib import ExitStack
from http.client import IncompleteRead
from io import BytesIO
import json
import os
from pathlib import Path
import ssl
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit

from aom import release_policy as policy
from aom.admission import record_disposition, serving_policy
from aom.build import build
from aom.common import AOMError, canonical_bytes, sha256_bytes
from aom.library import Library
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://control.example/editions.json'


class Response(BytesIO):
    status = 200

    def __init__(self, raw, length=None):
        super().__init__(raw)
        self.length = length

    def getheader(self, name):
        return self.length if name == 'Content-Length' else None


class ReleasePolicyTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.store = Path(stack.enter_context(tempfile.TemporaryDirectory())) / 'store'
        stack.enter_context(patch.dict(os.environ, {'AOM_RELEASE_POLICY_URL': URL}))
        os.environ.pop('AOM_RELEASE_DIR', None)
        self.snapshot = build(ROOT / 'examples/i1/s1', Path('selection.json'), self.store)['snapshot']
        activate(self.store, self.snapshot, None)
        self.library = Library(self.store)
        stack.enter_context(patch.multiple(policy, _source=None, _last=None, _expires=0.0,
                                          _retry_after=0.0, _last_failure=None))
        self.now = 100
        clock = stack.enter_context(patch.object(policy, 'time'))
        clock.monotonic.side_effect = lambda: self.now
        clock.time.return_value = 900
        self.clock = clock
        clock.sleep.side_effect = lambda seconds: setattr(self, 'now', self.now + seconds)
        self.open = stack.enter_context(patch.object(policy, 'build_opener')).return_value.open
        self.open.side_effect = lambda *args, **kwargs: Response(self.raw, str(len(self.raw)))
        self.publish(1, 'available')
        policy.install_policy(self.store)

    def publish(self, revision, disposition):
        self.raw = json.dumps({'format': policy.FORMAT, 'revision': revision, 'editions': {
            self.snapshot: {'disposition': disposition, 'replacement': None}}}).encode()

    def call(self, tool):
        args = {'query': 'queue'} if tool == 'search' else {'pattern_id': 'FIX.P01'}
        return self.library.call({'tool': tool, 'arguments': dict(args, expected_snapshot=self.snapshot)})

    def assert_closed(self):
        with self.assertRaises(AOMError) as refused:
            serving_policy(self.store, self.snapshot)
        self.assertEqual('unavailable', refused.exception.code)
        self.assertEqual('unavailable', self.call('read_pattern')['error']['code'])

    def test_receipt_identifies_the_same_policy_snapshot_as_runtime_decisions(self):
        original = policy.policy_receipt()
        self.assertEqual({'revision': 1, 'sha256': sha256_bytes(canonical_bytes(json.loads(self.raw)))}, original)
        self.assertNotEqual(sha256_bytes(self.raw), original['sha256'])
        self.publish(2, 'withdrawn_from_discovery')
        self.assertEqual(original, policy.policy_receipt())
        self.assertEqual(1, self.open.call_count)
        self.now += policy.FRESH_SECONDS
        updated = policy.policy_receipt()
        self.assertEqual({'revision': 2, 'sha256': sha256_bytes(canonical_bytes(json.loads(self.raw)))}, updated)
        self.assertEqual(updated['revision'], policy.decision(self.snapshot)['revision'])
        self.now += policy.FRESH_SECONDS
        self.open.side_effect = OSError('offline')
        with self.assertRaises(policy.PublicationPolicyError):
            policy.policy_receipt()

    def test_warm_reads_follow_policy_refresh_without_changing_release_bytes(self):
        folder = self.store / 'snapshots' / self.snapshot
        original = {p.relative_to(folder): p.read_bytes() for p in folder.rglob('*') if p.is_file()}
        self.assertEqual('ok', self.call('search')['status'])
        self.publish(2, 'withdrawn_from_discovery')
        self.now += policy.FRESH_SECONDS - 1
        self.assertEqual('ok', self.call('search')['status'])
        self.assertEqual(1, self.open.call_count)
        self.now += 1
        self.assertEqual('unavailable', self.call('search')['error']['code'])
        self.assertEqual('ok', self.call('read_pattern')['status'])
        self.publish(3, 'unavailable')
        self.now += policy.FRESH_SECONDS
        self.assertEqual('unavailable', self.call('read_pattern')['error']['code'])
        self.publish(4, 'available')
        self.now += policy.FRESH_SECONDS
        self.assertEqual('ok', self.call('read_pattern')['status'])
        self.assertEqual(original, {p.relative_to(folder): p.read_bytes() for p in folder.rglob('*') if p.is_file()})
        for call in self.open.call_args_list:
            request = call.args[0]
            self.assertEqual('GET', request.get_method())
            self.assertIsNone(request.data)
            self.assertEqual(URL + '?aom_interval=30', request.full_url)

    def test_missing_control_source_unlisted_snapshot_and_local_override_do_not_grant_access(self):
        with self.assertRaises(AOMError):
            serving_policy(self.store, '0' * 64)
        local = self.store / 'dispositions.json'
        before = local.read_bytes()
        with self.assertRaises(AOMError) as refused:
            record_disposition(self.store, self.snapshot, 'available', reason='Local override',
                               decision_ref='test', expected_revision=0)
        self.assertEqual('invalid_argument', refused.exception.code)
        self.assertEqual(before, local.read_bytes())
        del os.environ['AOM_RELEASE_POLICY_URL']
        self.assert_closed()
        marker = self.store / '.release-policy'
        marker.unlink()
        marker.symlink_to(self.store / 'missing')
        self.assert_closed()

    def test_changed_or_older_revision_fails_until_a_consistent_revision_returns(self):
        self.publish(2, 'withdrawn_from_discovery')
        self.now += policy.FRESH_SECONDS
        self.assertEqual('unavailable', self.call('search')['error']['code'])
        for revision in (1, 2):
            with self.subTest(revision=revision):
                self.publish(revision, 'available')
                self.now += policy.FRESH_SECONDS
                self.assert_closed()
        self.now += policy.FRESH_SECONDS
        self.publish(2, 'withdrawn_from_discovery')
        self.assertEqual('ok', self.call('read_pattern')['status'])
        self.assertEqual('unavailable', self.call('search')['error']['code'])

    def test_upstream_failure_never_reuses_an_expired_permit(self):
        self.assertEqual('ok', self.call('read_pattern')['status'])
        self.now += policy.FRESH_SECONDS
        success = self.open.side_effect
        self.open.side_effect = OSError('offline')
        self.assert_closed()
        self.open.side_effect = success
        self.publish(2, 'unavailable')
        self.assert_closed()
        self.assertEqual(2, self.open.call_count)
        self.now += 2
        self.assertEqual('unavailable', self.call('read_pattern')['error']['code'])
        self.assertEqual(3, self.open.call_count)

    def test_malformed_or_incomplete_publication_response_fails_closed(self):
        body = json.loads(self.raw)
        malformed = [b'{}', b'{', self.raw.replace(b'"revision": 1', b'"revision": 1,"revision": 1'),
                     b'[' * 2000 + b']' * 2000, b' ' * (policy.MAX_BYTES + 1),
                     json.dumps(dict(body, revision=True)).encode(), self.raw.replace(b'available', b'unknown'),
                     self.raw.replace(b'available', b'corrected')]
        for i, value in enumerate(malformed):
            with self.subTest(malformed=i):
                self.raw = value
                self.now += policy.FRESH_SECONDS
                self.assert_closed()
        self.publish(2, 'available')
        self.now += policy.FRESH_SECONDS
        self.open.side_effect = lambda *args, **kwargs: Response(self.raw, str(len(self.raw) + 1))
        self.assert_closed()
        self.now += policy.FRESH_SECONDS
        response = Response(self.raw)
        self.open.side_effect = lambda *args, **kwargs: response
        with patch.object(response, 'read1', side_effect=IncompleteRead(b'partial')):
            self.assert_closed()

    def test_a_slow_stream_cannot_refresh_an_expired_permit(self):
        self.now += policy.FRESH_SECONDS
        response = Response(self.raw)

        def receive(size):
            self.now += 1
            return response.read(1)

        response.read1 = receive
        self.open.side_effect = lambda *args, **kwargs: response
        self.assert_closed()

    def test_a_new_insecure_or_unreachable_source_cannot_reuse_the_old_one(self):
        for url in ('http://control.example/editions.json', 'https://user:password@control.example/policy',
                    'https://control.example/policy#other', 'https://control.example/policy?token=unknown'):
            with self.subTest(url=url):
                os.environ['AOM_RELEASE_POLICY_URL'] = url
                self.assert_closed()
        self.assertEqual(1, self.open.call_count)
        os.environ['AOM_RELEASE_POLICY_URL'] = 'https://other.example/decisions.json'
        self.open.side_effect = OSError('new source offline')
        self.assert_closed()
        self.assertEqual(2, self.open.call_count)

    def test_startup_recovers_from_timeout_and_unlisted_edition_with_fresh_requests(self):
        empty = json.dumps({'format': policy.FORMAT, 'revision': 2, 'editions': {}}).encode()
        self.publish(3, 'available')
        self.open.reset_mock()
        self.open.side_effect = [TimeoutError('private transport detail'), Response(empty), Response(self.raw)]
        events = []
        result = policy.wait_for_publication(self.snapshot, on_retry=events.append)
        self.assertTrue(result['activate'])
        self.assertEqual(3, result['revision'])
        self.assertEqual(103, self.now)
        self.assertEqual(['policy_fetch_timeout', 'policy_snapshot_unlisted'], [e['reason'] for e in events])
        self.assertEqual([1, 2], [e['retry_in_seconds'] for e in events])
        requests = self.open.call_args_list
        self.assertEqual(3, len(requests))
        keys = [parse_qs(urlsplit(call.args[0].full_url).query) for call in requests]
        self.assertTrue(all(set(key) == {'aom_interval', 'aom_refresh'} for key in keys))
        self.assertEqual(3, len({key['aom_refresh'][0] for key in keys}))
        self.assertTrue(all(call.kwargs['timeout'] == policy.STARTUP_FETCH_TIMEOUT for call in requests))
        self.assertNotIn('private transport detail', json.dumps(events))

    def test_startup_stops_at_budget_without_reusing_an_earlier_permit(self):
        self.open.reset_mock()
        self.open.side_effect = OSError('offline')
        events = []
        with self.assertRaises(policy.PublicationPolicyError) as refused:
            policy.wait_for_publication(self.snapshot, on_retry=events.append)
        self.assertEqual('policy_startup_deadline_exceeded', refused.exception.reason)
        self.assertEqual(100 + policy.STARTUP_WAIT_SECONDS, self.now)
        self.assertLess(self.open.call_count, 15)
        self.assertTrue(events)
        self.assert_closed()

    def test_startup_checks_deadline_after_fetch_and_reduces_final_attempt_timeout(self):
        observed = []

        def timeout(*args, **kwargs):
            observed.append(kwargs['timeout'])
            self.now += kwargs['timeout']
            raise TimeoutError()

        self.open.side_effect = timeout
        with patch.object(policy, 'STARTUP_WAIT_SECONDS', 37), self.assertRaises(policy.PublicationPolicyError):
            policy.wait_for_publication(self.snapshot)
        self.assertEqual(137, self.now)
        self.assertLess(observed[-1], policy.STARTUP_FETCH_TIMEOUT)
        self.assertTrue(all(0 < timeout <= policy.STARTUP_FETCH_TIMEOUT for timeout in observed))

        def late_response(*args, **kwargs):
            self.now += policy.STARTUP_WAIT_SECONDS
            return Response(self.raw)

        self.open.side_effect = late_response
        with self.assertRaises(policy.PublicationPolicyError):
            policy.wait_for_publication(self.snapshot)

    def test_startup_does_not_retry_invalid_control_tls_or_explicit_denial(self):
        cases = [(Response(b'{}'), 'policy_document_invalid'),
                 (URLError(ssl.SSLCertVerificationError('private certificate detail')), 'policy_tls_verification_failed'),
                 (HTTPError(URL, 403, 'private response', {}, None), 'policy_http_403')]
        for disposition in ('unavailable', 'republication_blocked'):
            self.publish(2, disposition)
            cases.append((Response(self.raw), 'policy_activation_forbidden'))
        for response, reason in cases:
            with self.subTest(reason=reason), patch.multiple(policy, _last=None, _expires=0.0):
                self.open.reset_mock()
                self.clock.sleep.reset_mock()
                self.open.side_effect = [response]
                events = []
                with self.assertRaises(policy.PublicationPolicyError) as refused:
                    policy.wait_for_publication(self.snapshot, on_retry=events.append)
                self.assertEqual(reason, refused.exception.reason)
                self.assertEqual(1, self.open.call_count)
                self.clock.sleep.assert_not_called()
                self.assertEqual([], events)

    def test_startup_cannot_bypass_revision_monotonicity_or_missing_source(self):
        self.publish(1, 'withdrawn_from_discovery')
        with self.assertRaises(policy.PublicationPolicyError) as refused:
            policy.wait_for_publication(self.snapshot)
        self.assertEqual('policy_revision_conflict', refused.exception.reason)
        self.clock.sleep.assert_not_called()
        del os.environ['AOM_RELEASE_POLICY_URL']
        with self.assertRaises(policy.PublicationPolicyError) as refused:
            policy.wait_for_publication(self.snapshot)
        self.assertEqual('policy_source_missing', refused.exception.reason)
        self.clock.sleep.assert_not_called()

    def test_startup_retries_service_unavailable_but_honors_subsequent_denial(self):
        self.publish(2, 'republication_blocked')
        self.open.reset_mock()
        unavailable = HTTPError(URL, 503, 'private upstream failure', {}, None)
        self.open.side_effect = [unavailable, Response(self.raw)]
        with self.assertRaises(policy.PublicationPolicyError) as refused:
            policy.wait_for_publication(self.snapshot)
        self.assertTrue(unavailable.closed)
        self.assertEqual('policy_activation_forbidden', refused.exception.reason)
        self.assertEqual(2, self.open.call_count)
        self.assertEqual(101, self.now)
