"""Current disposition decisions govern reads, promotion and rollback separately."""
import json
from pathlib import Path
import tempfile
import unittest

from aom.admission import record_disposition, serving_policy, policy_record
from aom.build import build
from aom.common import AOMError
from aom.library import Library
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.store = Path(self.temp.name) / 'store'
        self.s1 = build(ROOT/'examples/i1/s1', Path('selection.json'), self.store)['snapshot']
        self.s2 = build(ROOT/'examples/i1/s2', Path('selection.json'), self.store)['snapshot']
        activate(self.store, self.s1, None)
        self.library = Library(self.store)

    def decide(self, value, snapshot=None, replacement=None):
        return record_disposition(self.store, snapshot or self.s1, value, reason='Constructed acceptance decision.',
            decision_ref='test:decision', expected_revision=policy_record(self.store)['revision'], replacement=replacement)

    def read(self):
        return self.library.call({'tool':'read_pattern', 'arguments':{'pattern_id':'FIX.P01','expected_snapshot':self.s1}})

    def test_current_withdrawal_bypasses_warm_snapshot_cache(self):
        self.assertEqual('ok', self.read()['status'])
        self.decide('unavailable')
        self.assertEqual('unavailable', self.read()['error']['code'])
        self.decide('available')
        self.assertEqual('ok', self.read()['status'])
        self.assertEqual('local_only', serving_policy(self.store, self.s1)['hosting'])

    def test_discovery_withdrawal_preserves_direct_read(self):
        self.decide('withdrawn_from_discovery')
        self.assertEqual('ok', self.read()['status'])
        response = self.library.call({'tool':'search', 'arguments':{'query':'queue'}})
        self.assertEqual('unavailable', response['error']['code'])

    def test_republication_block_does_not_silently_remove_current_read(self):
        self.decide('republication_blocked')
        self.assertEqual('ok', self.read()['status'])
        activate(self.store, self.s2, self.s1)
        before = (self.store/'current.json').read_bytes()
        with self.assertRaises(AOMError): activate(self.store, self.s1, self.s2, rollback=True)
        self.assertEqual(before, (self.store/'current.json').read_bytes())

    def test_missing_or_invalid_current_policy_fails_closed(self):
        self.assertEqual('ok', self.read()['status'])
        (self.store/'dispositions.json').unlink()
        self.assertEqual('unavailable', self.read()['error']['code'])
        with self.assertRaises(AOMError): activate(self.store,self.s2,self.s1)
        (self.store/'dispositions.json').write_text('{}')
        self.assertEqual('unavailable',self.read()['error']['code'])

    def test_compare_revision_preserves_newer_decision(self):
        self.decide('unavailable')
        before=(self.store/'dispositions.json').read_bytes()
        with self.assertRaises(AOMError):
            record_disposition(self.store,self.s1,'available',reason='stale',decision_ref='test',expected_revision=0)
        self.assertEqual(before,(self.store/'dispositions.json').read_bytes())

    def test_correction_requires_known_distinct_replacement(self):
        with self.assertRaises(AOMError): self.decide('corrected')
        result=self.decide('corrected',replacement=self.s2)
        self.assertEqual(self.s2,result['decisions'][self.s1]['replacement'])
        self.assertEqual('ok',self.read()['status'])


if __name__ == '__main__': unittest.main()
