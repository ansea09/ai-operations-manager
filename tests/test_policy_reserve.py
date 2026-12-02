"""Check bounded publication failover with an independent issuer and two delivery origins."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from aom import release_policy as reader
from aom.common import canonical_bytes, sha256_bytes
from aom.policy_document import FORMAT, signed_lease
from scripts import publish_policy as publisher

PRIMARY = "https://primary.example/policy.json"
RESERVE = "https://reserve.example/policy.json"
SNAPSHOT = "a" * 64


def document(revision, disposition="available"):
    return {"format": FORMAT, "revision": revision, "editions": {
        SNAPSHOT: {"disposition": disposition, "replacement": None}}}


class ReserveReaderTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.key = Ed25519PrivateKey.generate()
        stack.enter_context(patch.dict(os.environ, {
            "AOM_RELEASE_POLICY_URL": PRIMARY, "AOM_RELEASE_POLICY_RESERVE_URL": RESERVE,
            "AOM_RELEASE_POLICY_VERIFY_KEY": self.key.public_key().public_bytes_raw().hex()}))
        stack.enter_context(patch.multiple(reader, _source=None, _last=None, _expires=0, _signed_until=0,
                                          _retry_after=0, _last_failure=None, _lease_clock=reader._LeaseClock()))
        self.wall, self.tick = 1000, 50
        self.clock = stack.enter_context(patch.object(reader, "time"))
        self.clock.time.side_effect = lambda: self.wall
        self.clock.monotonic.side_effect = lambda: self.tick
        self.clock.sleep.side_effect = self.advance
        self.sources = {PRIMARY: self.lease(1), RESERVE: self.lease(1)}
        self.read = stack.enter_context(patch.object(reader, "_read_bytes", side_effect=self.request))

    def lease(self, revision, disposition="available", age=0):
        return signed_lease(document(revision, disposition), self.wall - age, self.key)

    def advance(self, seconds):
        self.wall += seconds
        self.tick += seconds

    def request(self, url, timeout, refresh, limit):
        value = self.sources[url]
        if isinstance(value, Exception):
            raise value
        return value

    def test_transient_failure_uses_reserve_including_startup_and_keeps_receipt_contract(self):
        self.sources[PRIMARY] = HTTPError(PRIMARY, 503, "", {}, None)
        decision = reader.wait_for_publication(SNAPSHOT)
        self.assertTrue(decision["activate"])
        self.assertEqual({"revision": 1, "sha256": sha256_bytes(canonical_bytes(document(1)))},
                         reader.policy_receipt())
        self.assertEqual([PRIMARY, RESERVE], [c.args[0] for c in self.read.call_args_list])

    def test_both_requests_share_a_deadline_and_a_slow_primary_leaves_time_for_reserve(self):
        def slow(url, timeout, refresh, limit):
            if url == PRIMARY:
                self.assertEqual(1, timeout)
                self.advance(timeout)
                raise TimeoutError()
            self.assertEqual(1, timeout)
            return self.sources[url]
        self.read.side_effect = slow
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.assertEqual(2, self.read.call_count)

    def test_fetching_an_old_statement_does_not_give_it_another_thirty_seconds(self):
        self.sources[PRIMARY] = self.lease(1, age=29)
        self.sources[RESERVE] = self.sources[PRIMARY]
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.advance(2)
        with self.assertRaises(reader.PublicationPolicyError) as denied:
            reader.decision(SNAPSHOT)
        self.assertEqual("policy_lease_expired", denied.exception.reason)
        self.advance(2)
        self.sources[RESERVE] = self.lease(2, "unavailable")
        self.assertFalse(reader.decision(SNAPSHOT)["serve"])

    def test_backwards_wall_clock_does_not_revive_an_expired_statement(self):
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.advance(31)
        self.wall -= 22
        with self.assertRaises(reader.PublicationPolicyError) as denied:
            reader.decision(SNAPSHOT)
        self.assertEqual("policy_lease_expired", denied.exception.reason)

    def test_reserve_recovers_after_clock_correction_only_on_a_new_signed_statement(self):
        self.sources[PRIMARY] = TimeoutError()
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.advance(1)
        self.wall += 49
        with self.assertRaises(reader.PublicationPolicyError) as error:
            reader.decision(SNAPSHOT)
        self.assertEqual("policy_lease_expired", error.exception.reason)
        self.advance(4)
        self.wall -= 49
        with self.assertRaises(reader.PublicationPolicyError) as error:
            reader.decision(SNAPSHOT)
        self.assertEqual("policy_lease_expired", error.exception.reason)
        self.advance(2)
        self.sources[RESERVE] = self.lease(1)
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.advance(30)
        self.sources[RESERVE] = self.lease(2, "unavailable")
        self.assertFalse(reader.decision(SNAPSHOT)["serve"])
        self.sources[PRIMARY] = self.lease(1)
        self.assertFalse(reader.decision(SNAPSHOT, refresh=True)["serve"])

    def test_clock_already_far_ahead_on_first_read_does_not_poison_bootstrap(self):
        self.wall += 3600
        with self.assertRaises(reader.PublicationPolicyError):
            reader.decision(SNAPSHOT)
        self.advance(3)
        self.wall -= 3600
        self.sources[RESERVE] = self.lease(1)
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])

    def test_fast_start_recovers_on_delayed_reserve_renewals_after_alignment(self):
        self.wall = 1027
        self.sources[PRIMARY] = signed_lease(document(1), 998, self.key)
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.sources[PRIMARY] = TimeoutError()
        receipts = []
        for elapsed in range(1, 122):
            self.tick, self.wall = 50 + elapsed, 1000 + elapsed
            # The issuer renews every ten seconds. Delivery takes four seconds.
            issued = (self.wall - 4) // 10 * 10
            self.sources[RESERVE] = signed_lease(document(2), issued, self.key)
            try:
                result = reader.decision(SNAPSHOT)
            except reader.PublicationPolicyError as error:
                self.assertEqual("policy_lease_expired", error.reason)
            else:
                if result["revision"] == 2 and result["serve"]:
                    receipts.append(elapsed)
        self.assertTrue(receipts, "The aligned reader never admitted a reserve renewal")
        self.assertLessEqual(receipts[0], 60)
        self.assertEqual(list(range(receipts[0], 122)), receipts)

    def test_rollback_does_not_extend_an_unseen_copy_already_issued_at_bootstrap(self):
        self.sources[PRIMARY] = self.lease(1, age=29)
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.advance(2)
        self.wall -= 20
        self.sources[PRIMARY] = TimeoutError()
        self.sources[RESERVE] = signed_lease(document(1), 972, self.key)
        with self.assertRaises(reader.PublicationPolicyError) as error:
            reader.decision(SNAPSHOT)
        self.assertEqual("policy_lease_expired", error.exception.reason)

    def test_correction_during_signature_verification_preserves_the_first_deadline(self):
        original = reader.read_lease
        self.wall = 1027
        self.sources[PRIMARY] = self.sources[RESERVE] = signed_lease(document(1), 998, self.key)

        def correct_after_verification(*args):
            result = original(*args)
            self.wall -= 27
            return result

        with patch.object(reader, "read_lease", side_effect=correct_after_verification):
            self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.advance(2)
        with self.assertRaises(reader.PublicationPolicyError) as error:
            reader.decision(SNAPSHOT)
        self.assertEqual("policy_lease_expired", error.exception.reason)

    def test_fast_start_never_reopens_a_withdrawal_on_clock_correction(self):
        self.wall = 1027
        self.sources[PRIMARY] = signed_lease(document(2, "unavailable"), 998, self.key)
        self.assertFalse(reader.decision(SNAPSHOT)["serve"])
        self.wall -= 27
        self.advance(40)
        self.sources[PRIMARY] = self.lease(1)
        self.sources[RESERVE] = self.lease(2, "unavailable")
        self.assertFalse(reader.decision(SNAPSHOT, refresh=True)["serve"])
        self.sources[RESERVE] = TimeoutError()
        with self.assertRaises(reader.PublicationPolicyError):
            reader.decision(SNAPSHOT, refresh=True)

    def test_small_forward_step_cannot_narrow_all_subsequent_windows(self):
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.advance(1)
        self.wall += 27
        self.assertTrue(reader.decision(SNAPSHOT, refresh=True)["serve"])
        self.wall -= 27
        self.advance(2)
        with self.assertRaises(reader.PublicationPolicyError) as error:
            reader.decision(SNAPSHOT)
        self.assertEqual("policy_lease_expired", error.exception.reason)
        self.advance(10)
        self.sources[RESERVE] = self.lease(1, age=3)
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])

    def test_refresh_failure_and_switching_origins_preserve_observed_lifetimes(self):
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])
        self.advance(1)
        self.wall += 20
        # Both issue times are valid at the fast wall, with different deadlines.
        for issued in (1001, 1006):
            self.sources[PRIMARY] = signed_lease(document(1), issued, self.key)
            self.assertTrue(reader.decision(SNAPSHOT, refresh=True)["serve"])
        self.sources[PRIMARY] = self.sources[RESERVE] = TimeoutError()
        with self.assertRaises(reader.PublicationPolicyError):
            reader.decision(SNAPSHOT, refresh=True)
        self.wall -= 20
        self.advance(10)
        self.sources[RESERVE] = signed_lease(document(1), 1001, self.key)
        with self.assertRaises(reader.PublicationPolicyError) as error:
            reader.decision(SNAPSHOT)
        self.assertEqual("policy_lease_expired", error.exception.reason)
        self.advance(2)
        self.sources[RESERVE] = self.lease(1)
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])

    def test_returning_primary_cannot_undo_a_withdrawal_seen_via_reserve(self):
        self.sources = {PRIMARY: OSError(), RESERVE: self.lease(2, "unavailable")}
        self.assertFalse(reader.decision(SNAPSHOT)["serve"])
        self.sources[PRIMARY] = self.lease(1)
        self.assertFalse(reader.decision(SNAPSHOT, refresh=True)["serve"])
        self.sources[RESERVE] = TimeoutError()
        with self.assertRaises(reader.PublicationPolicyError):
            reader.decision(SNAPSHOT, refresh=True)
        self.advance(31)
        self.sources[PRIMARY] = self.lease(3)
        self.assertTrue(reader.decision(SNAPSHOT)["serve"])

    def test_decision_denial_and_discovery_only_withdrawal_do_not_select_another_answer(self):
        for revision, disposition, serve in [(2, "withdrawn_from_discovery", True), (3, "unavailable", False)]:
            self.sources[PRIMARY] = self.lease(revision, disposition)
            result = reader.decision(SNAPSHOT, refresh=True)
            self.assertEqual(serve, result["serve"])
            self.assertFalse(result["discover"])
        self.assertEqual([PRIMARY, PRIMARY], [c.args[0] for c in self.read.call_args_list])

    def test_same_revision_conflict_is_not_masked_by_another_origin(self):
        reader.policy_receipt()
        self.sources[PRIMARY] = self.lease(1, "unavailable")
        self.read.reset_mock()
        with self.assertRaises(reader.PublicationPolicyError) as error:
            reader.decision(SNAPSHOT, refresh=True)
        self.assertEqual("policy_revision_conflict", error.exception.reason)
        self.assertEqual(1, self.read.call_count)

    def test_plain_unsigned_bad_signature_and_future_statements_fail_closed(self):
        other_key = Ed25519PrivateKey.generate()
        for body in (canonical_bytes(document(1)), signed_lease(document(1), self.wall, other_key),
                     self.lease(1, age=-100)):
            with self.subTest(), self.assertRaises(reader.PublicationPolicyError):
                self.sources[PRIMARY] = body
                reader.decision(SNAPSHOT, refresh=True)
        self.assertEqual([PRIMARY] * 3, [c.args[0] for c in self.read.call_args_list])

    def test_invalid_or_half_configured_reserve_never_uses_a_plain_permit(self):
        self.sources[PRIMARY] = canonical_bytes(document(1))
        for change in ({"AOM_RELEASE_POLICY_VERIFY_KEY": ""}, {"AOM_RELEASE_POLICY_RESERVE_URL": ""},
                       {"AOM_RELEASE_POLICY_VERIFY_KEY": "invalid"},
                       {"AOM_RELEASE_POLICY_RESERVE_URL": PRIMARY + ".copy"},
                       {"AOM_RELEASE_POLICY_RESERVE_URL": "http://secondary.example/policy"}):
            with self.subTest(change=change), patch.dict(os.environ, change), self.assertRaises(reader.PublicationPolicyError):
                reader.decision(SNAPSHOT, refresh=True)
        self.read.assert_not_called()


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.repo = self.root / "operator"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "aom-publication-control")
        self.state = self.root / "worker"

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=AOM Test", "-c", "user.email=aom@example.test",
                        "-c", "commit.gpgsign=false", *args], cwd=self.repo, capture_output=True, check=True)

    def record(self, policy):
        (self.repo / "policy.json").write_bytes(canonical_bytes(policy))
        self.git("add", "policy.json")
        self.git("commit", "-qm", "Publication decision")

    def test_live_authority_required_on_renewal_and_conflicts_survive_worker_restart(self):
        self.record(document(1))
        self.assertEqual(document(1), publisher.read_authority(str(self.repo), self.state, 5))
        with self.assertRaises(ValueError):
            publisher.read_authority(str(self.root / "offline"), self.state, 5)
        self.record(document(2, "unavailable"))
        self.assertEqual(document(2, "unavailable"), publisher.read_authority(str(self.repo), self.state, 5))
        self.record(document(2))
        with self.assertRaises(ValueError):
            publisher.read_authority(str(self.repo), self.state, 5)
        self.record(document(1))
        with self.assertRaises(ValueError):
            publisher.read_authority(str(self.repo), self.state, 5)

    def test_key_creation_does_not_replace_an_existing_key(self):
        path = self.root / "issuer"
        self.assertEqual(publisher.generate_key(path), publisher.load_key(path).public_key().public_bytes_raw().hex())
        with self.assertRaises(FileExistsError):
            publisher.generate_key(path)
        path.chmod(0o644)
        with self.assertRaises(ValueError):
            publisher.load_key(path)
