"""Persistent public startup does not silently change an operator's edition."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from aom.admission import record_disposition, policy_record
from aom.build import build
from aom.common import AOMError
from aom.store import activate, status
ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('public_startup',ROOT/'scripts/start_public.py')
START=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(START)

class PublicStartupTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.store=Path(self.temp.name)/'store'
    def test_first_boot_and_restart_preserve_snapshot_generation_policy_and_key(self):
        snapshot=START.prepare(ROOT,self.store)
        state=status(self.store);policy=(self.store/'dispositions.json').read_bytes();key=(self.store/'.cursor-key').read_bytes()
        self.assertEqual(START.prepare(ROOT,self.store),snapshot)
        self.assertEqual(status(self.store),state)
        self.assertEqual((self.store/'dispositions.json').read_bytes(),policy)
        self.assertEqual((self.store/'.cursor-key').read_bytes(),key)
    def test_changed_active_edition_requires_matching_expected_current(self):
        old=build(ROOT/'examples/i1/s1',Path('selection.json'),self.store)['snapshot']
        activate(self.store,old,None)
        for expected in (None,'none','f'*64):
            with self.subTest(expected=expected),self.assertRaises(AOMError):START.prepare(ROOT,self.store,expected)
            self.assertEqual(status(self.store)['state']['snapshot'],old)
        new=START.prepare(ROOT,self.store,old);self.assertNotEqual(old,new)
    def test_unavailable_disposition_is_never_reset_by_restart(self):
        snapshot=START.prepare(ROOT,self.store)
        record_disposition(self.store,snapshot,'unavailable',reason='Synthetic withdrawal',decision_ref='test',expected_revision=0)
        before=policy_record(self.store)
        with self.assertRaises(AOMError):START.prepare(ROOT,self.store)
        self.assertEqual(policy_record(self.store),before)
    def test_concurrent_switch_is_rejected_by_cas(self):
        old=build(ROOT/'examples/i1/s1',Path('selection.json'),self.store)['snapshot'];activate(self.store,old,None)
        other=build(ROOT/'examples/i1/s2',Path('selection.json'),self.store)['snapshot']
        original=START.activate
        def racing(store,snapshot,expected):
            original(store,other,old)
            return original(store,snapshot,expected)
        with patch.object(START,'activate',side_effect=racing),self.assertRaises(AOMError):START.prepare(ROOT,self.store,old)
        self.assertEqual(status(self.store)['state']['snapshot'],other)
    def test_configuration_refuses_missing_origin_store_and_invalid_bind_port(self):
        good={'AOM_PUBLIC_ORIGIN':'https://library.example.org','AOM_STORE':str(self.store)}
        self.assertEqual(START.configuration(good)[2:4],('127.0.0.1',8080))
        for changes in ({'AOM_PUBLIC_ORIGIN':''},{'AOM_STORE':'relative'},{'AOM_BIND':'*'},{'PORT':'65536'},{'PORT':'1;bad'},{'AOM_EXPECTED_CURRENT':'bad'}):
            with self.subTest(changes=changes),self.assertRaises((ValueError,AOMError)):START.configuration({**good,**changes})
    def test_source_store_overlap_is_rejected(self):
        with self.assertRaises(AOMError):START.prepare(ROOT,ROOT/'should-not-be-created')
        self.assertFalse((ROOT/'should-not-be-created').exists())

if __name__=='__main__':unittest.main()
