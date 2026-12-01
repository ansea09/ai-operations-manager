"""Persistent public startup does not silently change an operator's edition."""
import importlib.util
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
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
    def test_additional_origins_configuration_is_explicit_and_rejects_empty_entries(self):
        good={'AOM_PUBLIC_ORIGIN':'https://library.example.org','AOM_STORE':str(self.store)}
        self.assertEqual((), START.configuration(good)[5])
        self.assertEqual((), START.configuration({**good,'AOM_ADDITIONAL_ORIGINS':''})[5])
        aliases=' https://alias.example.org, https://library.example.org,https://alias.example.org '
        self.assertEqual(('https://alias.example.org',), START.configuration({**good,'AOM_ADDITIONAL_ORIGINS':aliases})[5])
        for aliases in (' ', ',', 'https://alias.example.org,', ',https://alias.example.org',
                        'https://alias.example.org,,https://second.example.org', 'http://alias.example.org',
                        'https://*.example.org', 'https://alias.example.org/path'):
            with self.subTest(aliases=aliases),self.assertRaises(AOMError):
                START.configuration({**good,'AOM_ADDITIONAL_ORIGINS':aliases})
    def test_startup_passes_validated_origins_to_http_server(self):
        env={'AOM_PUBLIC_ORIGIN':'https://library.example.org','AOM_STORE':str(self.store),
             'AOM_ADDITIONAL_ORIGINS':'https://alias.example.org','AOM_RENDER_ORIGIN':'https://library.onrender.com',
             'AOM_BIND':'0.0.0.0','PORT':'9090'}
        with patch.dict(START.os.environ,env,clear=True),patch.object(START,'prepare',return_value='a'*64),\
             patch('aom.server.run_http') as run,patch('builtins.print'):
            self.assertEqual(0,START.main())
        run.assert_called_once_with(self.store,9090,public_origin=env['AOM_PUBLIC_ORIGIN'],
                                    additional_origins=('https://alias.example.org','https://library.onrender.com'),bind='0.0.0.0')
    def test_render_origin_is_explicit_single_validated_and_deduplicated(self):
        good={'AOM_PUBLIC_ORIGIN':'https://operationsmanagement.tools','AOM_STORE':str(self.store),
              'AOM_ADDITIONAL_ORIGINS':'https://www.operationsmanagement.tools',
              'AOM_RENDER_ORIGIN':'https://ai-operations-manager-e6nn.onrender.com'}
        self.assertEqual(('https://www.operationsmanagement.tools','https://ai-operations-manager-e6nn.onrender.com'),
                         START.configuration(good)[5])
        for duplicate in (good['AOM_PUBLIC_ORIGIN'],good['AOM_ADDITIONAL_ORIGINS']):
            with self.subTest(duplicate=duplicate):
                self.assertEqual(('https://www.operationsmanagement.tools',),
                                 START.configuration({**good,'AOM_RENDER_ORIGIN':duplicate})[5])
        for origin in ('http://library.onrender.com','https://*.onrender.com','https://user@library.onrender.com',
                       'https://library.onrender.com/','https://library.onrender.com?x=1',
                       'https://library.onrender.com,https://other.onrender.com',
                       ' https://library.onrender.com','https://library.onrender.com ',None):
            with self.subTest(origin=origin),self.assertRaises(AOMError):
                START.configuration({**good,'AOM_RENDER_ORIGIN':origin})
    def test_render_external_url_is_not_discovered_implicitly(self):
        env={'AOM_PUBLIC_ORIGIN':'https://library.example.org','AOM_STORE':str(self.store),
             'RENDER_EXTERNAL_URL':'https://library.onrender.com'}
        self.assertEqual((),START.configuration(env)[5])
        self.assertEqual((),START.configuration({**env,'AOM_RENDER_ORIGIN':''})[5])
    def test_cli_passes_repeatable_additional_origins(self):
        from aom.__main__ import main
        with patch('aom.server.run_http') as run:
            self.assertEqual(0,main(['serve','--store',str(self.store),'--public-origin','https://library.example.org',
                                     '--additional-origin','https://alias.example.org',
                                     '--additional-origin','https://second.example.org']))
        run.assert_called_once_with(self.store,8080,public_origin='https://library.example.org',
                                    additional_origins=['https://alias.example.org','https://second.example.org'],bind='127.0.0.1')
    def test_source_store_overlap_is_rejected(self):
        with self.assertRaises(AOMError):START.prepare(ROOT,ROOT/'should-not-be-created')
        self.assertFalse((ROOT/'should-not-be-created').exists())
    def test_refusal_reports_configuration_or_listener_without_leaking_inputs(self):
        env={'AOM_PUBLIC_ORIGIN':'https://library.example.org','AOM_STORE':str(self.store)}
        for phase in ('configuration', 'listener'):
            with self.subTest(phase=phase), patch.dict(START.os.environ,env,clear=True), \
                    patch.object(START,'prepare',return_value='a'*64), \
                    patch('aom.server.run_http',side_effect=OSError('private listener detail')), \
                    redirect_stdout(StringIO()), redirect_stderr(StringIO()) as error:
                if phase=='configuration': START.os.environ['AOM_PUBLIC_ORIGIN']='https://user:private-password@example.org'
                self.assertEqual(1,START.main())
                event=json.loads(error.getvalue())
                self.assertEqual('startup_refused',event['status'])
                self.assertEqual(phase,event['phase'])
                self.assertNotIn('private',error.getvalue())
                self.assertNotIn(str(self.store),error.getvalue())

if __name__=='__main__':unittest.main()
