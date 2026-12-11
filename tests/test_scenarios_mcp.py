"""Tests for S-2 BROAD 0.31.0: scenarios, Zero-Text MCP Prompts, binary assets, Zero-JS showcases, and Envelope v1."""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from html import unescape
import importlib.util
import json
from pathlib import Path
import re
import shutil
import struct
import tempfile
from types import SimpleNamespace
import unittest
import zlib

import httpx2
from mcp import ClientSession, MCPError
from mcp.client.streamable_http import streamable_http_client
import mcp.types as types

from aom.admission import record_disposition
from aom.build import build
from aom.hosting import PublicHosting, STATIC_ASSET_PATHS
from aom.library import Library
from aom.release import pack_release, restore_release, verify_release
from aom.scenarios import available_scenarios, load_scenarios, toc_scenario_entries
from aom.server import create_app
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]
SPEC_PKG = importlib.util.spec_from_file_location('public_package_check', ROOT / 'scripts/check_public_package.py')
PKG_CHECK = importlib.util.module_from_spec(SPEC_PKG)
SPEC_PKG.loader.exec_module(PKG_CHECK)

SPEC_CONTRACTS = importlib.util.spec_from_file_location('engineering_contracts_check', ROOT / 'scripts/check_engineering_contracts.py')
CONTRACTS_CHECK = importlib.util.module_from_spec(SPEC_CONTRACTS)
SPEC_CONTRACTS.loader.exec_module(CONTRACTS_CHECK)

SPEC_PROBE = importlib.util.spec_from_file_location('probe_rollout_mod', ROOT / 'scripts/probe_rollout.py')
PROBE = importlib.util.module_from_spec(SPEC_PROBE)
SPEC_PROBE.loader.exec_module(PROBE)


def _png_chunk(ctype: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(ctype + data) & 0xffffffff
    return struct.pack('>I4s', len(data), ctype) + data + struct.pack('>I', crc)


def _minimal_png(extra_chunks: list[bytes] = ()) -> bytes:
    ihdr = _png_chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
    idat = _png_chunk(b'IDAT', zlib.compress(b'\x00\x00\x00\x00'))
    iend = _png_chunk(b'IEND', b'')
    return b'\x89PNG\r\n\x1a\n' + ihdr + b''.join(extra_chunks) + idat + iend


def _minimal_webp(extra_chunks: list[bytes] = ()) -> bytes:
    vp8 = b'VP8 ' + struct.pack('<I', 4) + b'\x00\x00\x00\x00'
    payload = b'WEBP' + vp8 + b''.join(extra_chunks)
    return b'RIFF' + struct.pack('<I', len(payload)) + payload


class ScenariosAndMCPPromptsTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.store = Path(cls.tmp.name) / 'store'
        built = build(ROOT, Path('selections/public.json'), cls.store)
        cls.snapshot = built['snapshot']
        activate(cls.store, cls.snapshot, None)
        cls.contract = load_scenarios()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @asynccontextmanager
    async def mcp_session(self, app, origin='https://operationsmanagement.tools'):
        async with app.router.lifespan_context(app):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=origin) as http:
                async with streamable_http_client(origin + '/mcp', http_client=http) as (read, write):
                    async with ClientSession(read, write) as session:
                        init = await session.initialize()
                        yield session, init, http

    async def test_connect_and_mcp_prompts_parity_for_all_35_scenarios_and_2_aliases(self):
        origin = 'https://operationsmanagement.tools'
        app = create_app(
            self.store,
            public=PublicHosting(origin, burst=1000, rate_per_second=1000),
        )

        async with self.mcp_session(app, origin) as (session, init, web):
            self.assertIsNotNone(init.capabilities.prompts)
            tools = await session.list_tools()
            self.assertEqual(8, len(tools.tools))

            listed = await session.list_prompts()
            prompt_names = [p.name for p in listed.prompts]
            expected_names = ['aom-' + s['id'] for s in self.contract['scenarios']]
            self.assertEqual(35, len(prompt_names))
            self.assertEqual(expected_names, prompt_names)
            toc_res = await session.call_tool(
                'get_table_of_contents',
                {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot},
            )
            toc_data = json.loads(toc_res.content[0].text)['data']
            self.assertEqual(35, len(toc_data['scenarios']))
            self.assertEqual(
                [s['id'] for s in self.contract['scenarios']],
                [s['id'] for s in toc_data['scenarios']],
            )
            connect_root = await web.get('/connect')
            self.assertEqual(200, connect_root.status_code)
            self.assertIn('Switch working scenario (35 available)', connect_root.text)
            for p in listed.prompts:
                self.assertEqual(1, len(p.arguments))
                self.assertEqual('mode', p.arguments[0].name)
                self.assertFalse(p.arguments[0].required)

            self.assertEqual('aom-onboarding-scenarios-v2', self.contract['format_version'])
            for item in self.contract['scenarios']:
                sid = item['id']
                pname = 'aom-' + sid
                self.assertIn('human_face', item)
                self.assertIn('agent_face', item)
                self.assertEqual(item['human_face']['title'], item['title'])
                self.assertEqual(item['human_face']['summary'], item['summary'])
                self.assertEqual(item['human_face']['action_label'], item['action_label'])
                self.assertEqual(item['agent_face']['my_case_template'], item['my_case_template'])
                self.assertEqual(item['agent_face']['demo_prompt'], item['demo_prompt'])
                self.assertIn('Use the Applied Operations Management Handbook (AOM).', item['my_case_template'])
                self.assertIn('Use the Applied Operations Management Handbook (AOM).', item['demo_prompt'])
                res_default = await session.get_prompt(pname, None)
                res_my_case = await session.get_prompt(pname, {'mode': 'my_case'})
                res_demo = await session.get_prompt(pname, {'mode': 'demo'})
                self.assertEqual(res_default.messages[0].content.text, res_my_case.messages[0].content.text)
                self.assertIn(item['my_case_template'], res_my_case.messages[0].content.text)
                self.assertIn(self.snapshot, res_my_case.messages[0].content.text)
                self.assertIn(item['demo_prompt'], res_demo.messages[0].content.text)
                self.assertIn(self.snapshot, res_demo.messages[0].content.text)

                page = await web.get('/connect?scenario=' + sid)
                self.assertEqual(200, page.status_code)
                my_case_html = re.search(r'<pre id="question-text"[^>]*>(.*?)</pre>', page.text, re.S)
                demo_html = re.search(r'<pre id="demo-question-text"[^>]*>(.*?)</pre>', page.text, re.S)
                self.assertIsNotNone(my_case_html)
                self.assertIsNotNone(demo_html)
                rendered_my_case = unescape(my_case_html.group(1))
                rendered_demo = unescape(demo_html.group(1))
                self.assertIn(item['visible_prompt_body'], rendered_my_case)
                self.assertIn(f'AOM method route: scenario={sid} (', rendered_my_case)
                self.assertNotIn('read_materials', rendered_my_case)
                self.assertNotIn('max_bytes', rendered_my_case)
                self.assertIn(item['visible_demo_body'], rendered_demo)
                self.assertIn(f'AOM method route: scenario={sid} (', rendered_demo)
                self.assertNotIn('read_materials', rendered_demo)
                self.assertNotIn('max_bytes', rendered_demo)

            for alias, target in self.contract['aliases'].items():
                target_item = next(s for s in self.contract['scenarios'] if s['id'] == target)
                alias_prompt = await session.get_prompt('aom-' + alias, {'mode': 'my_case'})
                self.assertIn(target_item['my_case_template'], alias_prompt.messages[0].content.text)
                alias_page = await web.get('/connect?scenario=' + alias)
                self.assertEqual(200, alias_page.status_code)
                my_case_html = re.search(r'<pre id="question-text"[^>]*>(.*?)</pre>', alias_page.text, re.S)
                self.assertIn(target_item['visible_prompt_body'], unescape(my_case_html.group(1)))

    async def test_zero_text_prompt_rejects_arbitrary_arguments_without_echo(self):
        origin = 'https://library.example'
        app = create_app(self.store, public=PublicHosting(origin, burst=1000, rate_per_second=1000))
        secret_token = 'CONFIDENTIAL_CLIENT_ACME_99481'
        async with self.mcp_session(app, origin) as (session, _init, _web):
            bad_calls = [
                ('aom-plan-day', {'situation': secret_token}),
                ('aom-plan-day', {'mode': 'my_case', 'notes': secret_token}),
                ('aom-plan-day', {'mode': secret_token}),
                ('aom-' + secret_token, {'mode': 'my_case'}),
            ]
            for name, args in bad_calls:
                with self.subTest(name=name, args=args):
                    with self.assertRaises(MCPError) as ctx:
                        await session.get_prompt(name, args)
                    self.assertEqual(types.INVALID_PARAMS, ctx.exception.error.code)
                    self.assertNotIn(secret_token, str(ctx.exception))
                    self.assertEqual('Invalid request parameters', ctx.exception.error.message)

    async def test_dispositions_and_subset_filter_scenarios_and_prompts(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / 'store'
            built = build(ROOT, Path('selections/public.json'), store)
            snap = built['snapshot']
            activate(store, snap, None)
            library = Library(store)
            self.assertEqual(35, len(library.list_prompts()['prompts']))

            record_disposition(store, snap, 'unavailable', reason='test revocation', decision_ref='TEST-001', expected_revision=0)
            origin = 'https://revoked.example'
            revoked_app = create_app(store, public=PublicHosting(origin, burst=1000, rate_per_second=1000))
            async with self.mcp_session(revoked_app, origin) as (session, _init, _web):
                with self.assertRaises(MCPError):
                    await session.list_prompts()
                with self.assertRaises(MCPError):
                    await session.get_prompt('aom-plan-day', {'mode': 'my_case'})

            sub_src = Path(tmp) / 'sub_src'
            shutil.copytree(ROOT, sub_src, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            sub_store = Path(tmp) / 'sub_store'
            full_sel = json.loads((sub_src / 'selections/public.json').read_text(encoding='utf-8'))
            subset_sel = dict(full_sel)
            kept_ids = {'OM.G05', 'OM.P16'}
            subset_sel['units'] = [u for u in full_sel['units'] if u['metadata']['id'] in kept_ids]
            subset_sel['unavailable_entries'] = [
                {
                    'id': u['metadata']['id'],
                    'kind': u['metadata']['kind'],
                    'status': 'unavailable',
                    'reason': 'omitted in test subset',
                }
                for u in full_sel['units']
                if u['metadata']['id'] not in kept_ids
            ]
            subset_path = sub_src / 'selections/subset.json'
            subset_path.write_text(json.dumps(subset_sel), encoding='utf-8')
            sub_built = build(sub_src, Path('selections/subset.json'), sub_store)
            activate(sub_store, sub_built['snapshot'], None)
            sub_lib = Library(sub_store)
            sub_prompts = [p['name'] for p in sub_lib.list_prompts()['prompts']]
            self.assertEqual(['aom-plan-day'], sub_prompts)

            sub_app = create_app(sub_store, public=PublicHosting('https://reader.example', burst=1000, rate_per_second=1000))
            async with httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=sub_app),
                base_url='https://reader.example',
            ) as web:
                self.assertEqual(200, (await web.get('/connect?scenario=plan-day')).status_code)
                self.assertEqual(200, (await web.get('/connect?scenario=plan-work')).status_code)
                self.assertEqual(404, (await web.get('/connect?scenario=pm-1')).status_code)
                # Contextual link on OM.G05:answer-in-progress is hidden when answer-in-progress is not admitted.
                unavailable_sec = await web.get(
                    '/unit/OM.G05:answer-in-progress?publication=AOM.Library&snapshot=' + sub_built['snapshot']
                )
                self.assertEqual(200, unavailable_sec.status_code)
                self.assertNotIn('/connect?scenario=answer-in-progress', unavailable_sec.text)
                self.assertIn('class="nav-cta" href="/connect">Connect your AI →</a>', unavailable_sec.text)

            # Prompt-body reference check: pops-3 mentions OM.G09:identify-the-result even though OM.G09 is not in recommended_units.
            pops_src = Path(tmp) / 'pops_src'
            shutil.copytree(ROOT, pops_src, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            pops_store = Path(tmp) / 'pops_store'
            pops_sel = dict(full_sel)
            kept_pops = {'OM.G14', 'OM.P11', 'OM.C03'}
            pops_sel['units'] = [u for u in full_sel['units'] if u['metadata']['id'] in kept_pops]
            pops_sel['unavailable_entries'] = [
                {
                    'id': u['metadata']['id'],
                    'kind': u['metadata']['kind'],
                    'status': 'unavailable',
                    'reason': 'omitted in test subset',
                }
                for u in full_sel['units']
                if u['metadata']['id'] not in kept_pops
            ]
            (pops_src / 'selections/pops_subset.json').write_text(json.dumps(pops_sel), encoding='utf-8')
            pops_built = build(pops_src, Path('selections/pops_subset.json'), pops_store)
            activate(pops_store, pops_built['snapshot'], None)
            pops_lib = Library(pops_store)
            self.assertNotIn('aom-pops-3', [p['name'] for p in pops_lib.list_prompts()['prompts']])

    async def test_zero_js_showcases_csp_assets_and_privacy_parity(self):
        app = create_app(self.store, public=PublicHosting('https://operationsmanagement.tools', burst=1000, rate_per_second=1000))
        self_hosted = create_app(self.store, public=PublicHosting('https://reader.example', burst=1000, rate_per_second=1000))
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=app),
            base_url='https://operationsmanagement.tools',
        ) as web:
            home = await web.get('/')
            self.assertEqual(200, home.status_code)
            csp_home = home.headers['content-security-policy']
            self.assertIn("style-src 'self' https://fonts.googleapis.com", csp_home)
            self.assertIn("img-src 'self' data:", csp_home)
            self.assertIn("font-src https://fonts.gstatic.com", csp_home)
            self.assertNotIn('script-src', csp_home)
            self.assertIn('handbook-mcp-dark.webp', home.text)
            self.assertIn('handbook-mcp-light.webp', home.text)
            self.assertIn('width="800" height="800"', home.text)
            self.assertIn('class="privacy-strip"', home.text)
            for label in ('Core Tasks', 'IT PM', 'Delivery Lead', 'TechLead', 'Product Ops', 'PMO',
                          'Manufacturing', 'Fulfillment &amp; Pickup', 'Maintenance &amp; Field',
                          'Scheduled Service', 'Back-Office &amp; Cases'):
                self.assertIn(label, home.text)
            self.assertIn('/connect?scenario=pm-1', home.text)
            self.assertIn('/connect?scenario=mfg-1', home.text)

            sw = await web.get('/software-operations?snapshot=' + self.snapshot)
            self.assertEqual(200, sw.status_code)
            self.assertNotIn('script-src', sw.headers['content-security-policy'])
            self.assertIn('class="privacy-note"', sw.text)
            for label in ('IT PM', 'Delivery Lead', 'TechLead', 'Product Ops', 'PMO'):
                self.assertIn(label, sw.text)
            for ind_slug in ('manufacturing', 'fulfillment', 'maintenance', 'scheduled-service', 'back-office'):
                self.assertNotIn(f'id="role-{ind_slug}"', sw.text)
            self.assertIn('/connect?scenario=tl-1', sw.text)
            # ADR09: all 23 decision_entries preserved + 400 on extra query params
            self.assertEqual(23, len(re.findall(r'<div class="profiles">.*?</div>', sw.text, re.S)[0].split('<article>')) - 1
                             + len(re.findall(r'<div class="profiles">.*?</div>', sw.text, re.S)[1].split('<article>')) - 1)
            self.assertEqual(400, (await web.get('/software-operations?role=pm')).status_code)

            connect = await web.get('/connect')
            self.assertEqual(200, connect.status_code)
            self.assertIn("script-src 'self'", connect.headers['content-security-policy'])

            # All 17 static & root icon/robots/og-card assets served from RAM with ETag and 304 Not Modified
            self.assertEqual(17, len(STATIC_ASSET_PATHS))
            for asset_path in sorted(STATIC_ASSET_PATHS):
                res = await web.get(asset_path)
                self.assertEqual(200, res.status_code, asset_path)
                self.assertIn('etag', res.headers)
                res_304 = await web.get(asset_path, headers={'If-None-Match': res.headers['etag']})
                self.assertEqual(304, res_304.status_code, asset_path)

            priv = await web.get('/privacy')
            self.assertEqual(200, priv.status_code)
            self.assertIn('Zero-Text MCP Prompts', priv.text)
            self.assertIn('do not request or accept user situation text', priv.text)
            self.assertIn('fonts.googleapis.com', priv.text)
            self.assertIn('fonts.gstatic.com', priv.text)

            fb = await web.get('/feedback')
            self.assertEqual(200, fb.status_code)
            self.assertIn('Do not send personal data, names, company identifiers, or confidential records', fb.text)

        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=self_hosted),
            base_url='https://reader.example',
        ) as web_sh:
            priv_sh = await web_sh.get('/privacy')
            self.assertEqual(200, priv_sh.status_code)
            self.assertIn('<h2>No personal data processing</h2>', priv_sh.text)
            self.assertIn('Zero-Text MCP Prompts', priv_sh.text)
            self.assertIn('do not request or accept user situation text', priv_sh.text)
            self.assertIn('fonts.googleapis.com', priv_sh.text)
            self.assertIn('fonts.gstatic.com', priv_sh.text)


class BinaryAssetGateTests(unittest.TestCase):
    def test_valid_clean_png_and_webp_pass(self):
        PKG_CHECK.safe_binary_asset(_minimal_png(), 'aom/assets/sample.png')
        PKG_CHECK.safe_binary_asset(_minimal_webp(), 'aom/assets/sample.webp')

    def test_rejects_metadata_chunks_and_oversized_or_malformed_assets(self):
        with self.assertRaisesRegex(ValueError, 'Forbidden PNG metadata chunk tEXt'):
            PKG_CHECK.safe_binary_asset(_minimal_png([_png_chunk(b'tEXt', b'Comment\x00hello')]), 'aom/assets/bad.png')
        with self.assertRaisesRegex(ValueError, 'Forbidden PNG metadata chunk eXIf'):
            PKG_CHECK.safe_binary_asset(_minimal_png([_png_chunk(b'eXIf', b'MM\x00*')]), 'aom/assets/bad-exif.png')
        with self.assertRaisesRegex(ValueError, 'Forbidden WebP metadata chunk EXIF'):
            exif = b'EXIF' + struct.pack('<I', 4) + b'1234'
            PKG_CHECK.safe_binary_asset(_minimal_webp([exif]), 'aom/assets/bad.webp')
        with self.assertRaisesRegex(ValueError, 'Forbidden WebP metadata chunk XMP'):
            xmp = b'XMP ' + struct.pack('<I', 4) + b'<x/>'
            PKG_CHECK.safe_binary_asset(_minimal_webp([xmp]), 'aom/assets/bad-xmp.webp')
        with self.assertRaisesRegex(ValueError, '256 KiB'):
            PKG_CHECK.safe_binary_asset(b'\x89PNG\r\n\x1a\n' + b'0' * (256 * 1024), 'aom/assets/huge.png')
        with self.assertRaisesRegex(ValueError, 'Invalid PNG signature'):
            PKG_CHECK.safe_binary_asset(b'not-a-png-file-at-all-123456', 'aom/assets/fake.png')
        # PNG without IDAT payload must fail
        ihdr = _png_chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
        iend = _png_chunk(b'IEND', b'')
        with self.assertRaisesRegex(ValueError, 'Malformed PNG'):
            PKG_CHECK.safe_binary_asset(b'\x89PNG\r\n\x1a\n' + ihdr + iend, 'aom/assets/no-idat.png')
        # WebP with only VP8X header and no VP8 /VP8L image chunk must fail
        vp8x = b'VP8X' + struct.pack('<I', 10) + b'\x00' * 10
        vp8x_only = b'RIFF' + struct.pack('<I', 4 + len(vp8x)) + b'WEBP' + vp8x
        with self.assertRaisesRegex(ValueError, 'Malformed WebP'):
            PKG_CHECK.safe_binary_asset(vp8x_only, 'aom/assets/vp8x-only.webp')
        self.assertFalse(PKG_CHECK.is_binary_asset('docs/image.png'))
        self.assertTrue(PKG_CHECK.is_binary_asset('aom/assets/favicon-light-32.png'))


class ReleaseEnvelopeV1Tests(unittest.TestCase):
    def test_pack_verify_and_restore_release_preserve_envelope_v1(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            store = tmp_path / 'store'
            built = build(ROOT / 'examples/i1/s1', Path('selection.json'), store)
            snap = built['snapshot']
            activate(store, snap, None)

            bundle = tmp_path / 'bundle'
            record = pack_release(store, snap, bundle, ROOT)
            self.assertIn('app/aom/scenarios.py', record['identity']['files'])
            self.assertIn('app/corpus/en/contracts/onboarding-scenarios.json', record['identity']['files'])
            self.assertIn('app/corpus/en/contracts/unit-human-faces.json', record['identity']['files'])
            self.assertIn('app/aom/assets/handbook-mcp-dark.webp', record['identity']['files'])
            verify_release(bundle)

            restored_dir = tmp_path / 'restored'
            restored = restore_release(bundle, restored_dir, store)
            self.assertEqual('restored', restored['status'])
            self.assertEqual(snap, restored['active_snapshot'])


class ScenariosV2AndHumanFacesGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.store = Path(cls.tmp.name) / 'store'
        built = build(ROOT, Path('selections/public.json'), cls.store)
        cls.snapshot = built['snapshot']
        activate(cls.store, cls.snapshot, None)
        cls.library = Library(cls.store)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_toc_scenario_entries_and_available_scenarios_preserve_v2_and_flat_fields(self):
        snapshot, handle = self.library._admitted_handle(require_discover=True)
        catalog = available_scenarios(handle.units, handle.lookup.addresses, snapshot)
        self.assertEqual('aom-onboarding-scenarios-v2', catalog['format_version'])
        self.assertEqual(35, len(catalog['scenarios']))

        toc_entries = toc_scenario_entries(handle.units, handle.lookup.addresses, snapshot)
        self.assertEqual(35, len(toc_entries))
        self.assertEqual(
            [s['id'] for s in catalog['scenarios']],
            [e['id'] for e in toc_entries],
        )
        expected_keys = {
            'id', 'prompt_name', 'kind', 'group', 'title', 'summary',
            'entry_section', 'recommended_units', 'recommended_max_bytes',
            'first_turn_mode', 'entry_request', 'bundle_request',
        }
        for entry in toc_entries:
            self.assertEqual(expected_keys, set(entry))
            self.assertEqual('read_section', entry['entry_request']['tool'])
            self.assertEqual(snapshot, entry['entry_request']['arguments']['expected_snapshot'])
            self.assertEqual(entry['entry_section'], entry['entry_request']['arguments']['section'])
            self.assertEqual('read_materials', entry['bundle_request']['tool'])
            self.assertEqual(snapshot, entry['bundle_request']['arguments']['expected_snapshot'])
            self.assertEqual(entry['recommended_units'], entry['bundle_request']['arguments']['units'])
            self.assertEqual(entry['recommended_max_bytes'], entry['bundle_request']['arguments']['max_bytes'])

    def test_g02_and_g04_gates_pass_and_reject_banlist_leaks(self):
        scenario_errors, scenario_count = CONTRACTS_CHECK.check_onboarding_scenarios(ROOT)
        self.assertEqual([], scenario_errors)
        self.assertEqual(35, scenario_count)

        face_errors, face_count = CONTRACTS_CHECK.check_unit_human_faces(ROOT)
        self.assertEqual([], face_errors)
        self.assertEqual(59, face_count)

        # G-05: aom/scenarios.py must never reference unit-human-faces.json
        scenarios_src = (ROOT / 'aom/scenarios.py').read_text(encoding='utf-8')
        self.assertNotIn('unit-human-faces.json', scenarios_src)

        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            shutil.copytree(ROOT / 'corpus/en/contracts', fake_root / 'corpus/en/contracts')
            shutil.copytree(ROOT / 'selections', fake_root / 'selections')
            faces_path = fake_root / 'corpus/en/contracts/unit-human-faces.json'
            faces = json.loads(faces_path.read_text(encoding='utf-8'))
            faces['units']['OM.P03']['what_you_get'] += ' Uses read_materials and detail_level.'
            faces_path.write_text(json.dumps(faces), encoding='utf-8')
            leaked_errors, _ = CONTRACTS_CHECK.check_unit_human_faces(fake_root)
            self.assertTrue(any('banlist' in err for err in leaked_errors), leaked_errors)


class RolloutProbePromptsUnitTests(unittest.IsolatedAsyncioTestCase):
    async def test_setup_operation_prompts_list_valid_and_invalid(self):
        trace = PROBE.ProbeTrace()
        context = {'endpoint': 'https://operationsmanagement.tools/mcp', 'sample': 1, 'attempt': 1}
        good_client = SimpleNamespace(
            list_prompts=lambda: asyncio.sleep(0, result=SimpleNamespace(prompts=[SimpleNamespace(name='aom-plan-day')])),
        )
        bad_client = SimpleNamespace(
            list_prompts=lambda: asyncio.sleep(0, result=SimpleNamespace(prompts=[SimpleNamespace(name='other-prompt')])),
        )
        empty_client = SimpleNamespace(
            list_prompts=lambda: asyncio.sleep(0, result=SimpleNamespace(prompts=[])),
        )
        self.assertTrue(await PROBE.setup_operation(good_client, context, 'prompts/list', trace))
        self.assertTrue(await PROBE.setup_operation(empty_client, context, 'prompts/list', trace, require_prompts=False))
        self.assertFalse(await PROBE.setup_operation(empty_client, context, 'prompts/list', trace, require_prompts=True))
        self.assertFalse(await PROBE.setup_operation(bad_client, context, 'prompts/list', trace))
