"""Tests for S-1 visual system, privacy note, and MCP onboarding presentation."""
from pathlib import Path
import re
import tempfile
import unittest

import httpx2

from aom.build import build
from aom.hosting import PublicHosting
from aom.scenarios import load_scenarios
from aom.server import create_app
from aom.store import activate
from aom.web import (
    CLIENT_GUIDES,
    GENERIC_MY_CASE_PROMPT,
    PRIVACY_PROMPT_GUARD,
    PUBLIC_MCP_URL,
    REPLY_EXAMPLE,
    SCENARIOS,
    about_library,
    ai_contrast_block,
    client_guides,
    connect_url,
    first_question,
    home_introduction,
    layout,
)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'aom/assets'


class WebOnboardingTests(unittest.TestCase):
    def test_connect_url_omits_first_question_fragment(self):
        for key in SCENARIOS:
            self.assertEqual('/connect?scenario=' + key, connect_url(key))
            self.assertNotIn('#first-question', connect_url(key))
        self.assertEqual('/connect', connect_url(None))
        self.assertEqual('/connect', connect_url('unknown-scenario'))

    def test_layout_includes_theme_color_meta_and_s2_fonts_and_icons(self):
        html = layout('Title', '<p>Body</p>', 'a' * 64, public=True, section='home')
        self.assertIn('<link rel="preconnect" href="https://fonts.googleapis.com">', html)
        self.assertIn('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>', html)
        self.assertIn('<meta name="theme-color" content="#f7f4eb" media="(prefers-color-scheme: light)">', html)
        self.assertIn('<meta name="theme-color" content="#0f1724" media="(prefers-color-scheme: dark)">', html)
        self.assertIn('<link rel="icon" type="image/svg+xml" href="/assets/mark.svg">', html)
        self.assertIn('<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-light-32.png" media="(prefers-color-scheme: light)">', html)
        self.assertIn('<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-dark-32.png" media="(prefers-color-scheme: dark)">', html)
        self.assertIn('<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">', html)
        self.assertIn('<link rel="stylesheet" href="/assets/library.css">', html)
        self.assertNotIn('connect.js', html)

        connect_html = layout('Connect', '<p>Body</p>', 'a' * 64, public=True, section='connect')
        self.assertIn('<script src="/assets/connect.js" defer></script>', connect_html)

    def test_first_question_renders_privacy_note_ten_clients_prompt_modes_and_contrast(self):
        self.assertEqual(10, len(CLIENT_GUIDES))
        choices = list(SCENARIOS)
        for key in choices:
            with self.subTest(scenario=key):
                html = first_question(key, choices, '<a href="/unit/OM.C02?snapshot=abc">See the worked example</a>')
                self.assertIn('class="privacy-note"', html)
                self.assertIn('No personal data processing', html)
                self.assertIn('access_log=False', html)
                self.assertIn('matched in memory only against the public methods index', html)
                self.assertIn('My case template', html)
                self.assertIn('60-second demo', html)
                self.assertIn('id="prompt-mode-my-case"', html)
                self.assertIn('id="prompt-mode-demo"', html)
                self.assertIn('id="copy-question"', html)
                self.assertIn('id="copy-demo-question"', html)
                self.assertIn('data-copy-target="question-text"', html)
                self.assertIn('data-copy-target="demo-question-text"', html)
                self.assertIn('<fieldset class="tab-group"><legend>Choose MCP client</legend>', html)
                self.assertIn('<fieldset class="tab-group"><legend>Choose prompt mode</legend>', html)
                self.assertIn('<details class="scenario-picker"', html)
                self.assertIn('operations-management', html)
                self.assertIn('gemini mcp add --transport http operations-management ', html)
                self.assertIn('@deepseek-ai/dsh-mcp-client', html)
                self.assertIn('transport: streamable-http', html)
                self.assertNotIn('Streamable HTTP', html)
                self.assertNotIn('ai-operations-manager', html)
                self.assertNotIn('role="tablist"', html)
                self.assertNotIn('npx -y', html)
                self.assertNotIn('mcp-remote', html)

                # In-page scenario switcher keeps #first-question anchor.
                for choice in choices:
                    self.assertIn(f'href="/connect?scenario={choice}#first-question"', html)

                prompts = re.findall(r'<pre id="question-text"[^>]*>([^<]+)</pre>', html)
                self.assertEqual(1, len(prompts))
                self.assertIn(PRIVACY_PROMPT_GUARD, prompts[0])

                for slug, name, *_ in CLIENT_GUIDES:
                    self.assertIn(f'id="client-{slug}"', html)
                    self.assertIn(name, html)
                    self.assertIn(f'data-copy-target="snippet-{slug}"', html)
                    self.assertIn(f'data-copy-status="status-{slug}"', html)

                if key != 'answer-in-progress':
                    self.assertNotIn('average completion time for closed requests', html)
                else:
                    self.assertIn('average completion time for closed requests', html)

    def test_first_question_with_none_scenario_separates_my_case_from_demo(self):
        html = first_question(None, [], '')
        prompts = re.findall(r'<pre id="question-text"[^>]*>([^<]+)</pre>', html)
        demos = re.findall(r'<pre id="demo-question-text"[^>]*>([^<]+)</pre>', html)
        self.assertEqual(1, len(prompts))
        self.assertEqual(1, len(demos))
        self.assertEqual(GENERIC_MY_CASE_PROMPT, prompts[0])
        self.assertIn(PRIVACY_PROMPT_GUARD, prompts[0])
        self.assertEqual(REPLY_EXAMPLE, demos[0])
        self.assertNotEqual(prompts[0], demos[0])

    def test_ai_contrast_block_only_links_available_snapshot_urls(self):
        only_c02 = ai_contrast_block({'OM.C02': '/unit/OM.C02?snapshot=s1'})
        self.assertIn('href="/unit/OM.C02?snapshot=s1"', only_c02)
        self.assertNotIn('href="/unit/OM.P12', only_c02)
        self.assertIn('<code>OM.P12</code>', only_c02)

        neither = ai_contrast_block({})
        self.assertNotIn('<a href=', neither)
        self.assertIn('<code>OM.C02</code>', neither)
        self.assertIn('<code>OM.P12</code>', neither)

    def test_layout_syncs_dynamic_origin_and_self_hosted_privacy_note(self):
        self_hosted = 'https://reader.example:8443/mcp'
        body = (
            '<input id="server-address" readonly value="' + self_hosted + '">'
            + first_question('plan-work', list(SCENARIOS), '')
        )
        rendered = layout('Connect', body, 'a' * 64, public=True, section='connect', official=False)
        self.assertIn(self_hosted, rendered)
        self.assertIn('codex mcp add operations-management --url ' + self_hosted, rendered)
        self.assertIn('claude mcp add --transport http operations-management ' + self_hosted, rendered)
        self.assertIn('gemini mcp add --transport http operations-management ' + self_hosted, rendered)
        self.assertIn('url: ' + self_hosted, rendered)
        self.assertIn('&quot;url&quot;: &quot;' + self_hosted + '&quot;', rendered)
        self.assertNotIn(PUBLIC_MCP_URL, rendered)
        self.assertIn('This Applied Operations Management Handbook (AOM) instance does not request, collect, store, or process personal data.', rendered)
        self.assertIn('operator’s privacy notice', rendered)
        self.assertNotIn('operationsmanagement.tools</strong> and its author', rendered)

        official_html = layout('Connect', body, 'a' * 64, public=True, section='connect', official=True)
        self.assertIn('operationsmanagement.tools</strong> and its author', official_html)

    def test_introduction_and_about_include_privacy_note_and_onboarding_blocks(self):
        reading_urls = {
            'OM.G05:plan-work': '/unit/OM.G05:plan-work',
            'OM.C02': '/unit/OM.C02',
            'OM.P12': '/unit/OM.P12',
        }
        intro = home_introduction('/publication/AOM.Library', reading_urls, show_book=True)
        self.assertIn('class="privacy-note"', intro)
        self.assertIn('No personal data processing', intro)
        self.assertIn('Ordinary AI vs AI + AOM', intro)
        self.assertIn('Worked example (OM.C02)', intro)
        self.assertIn('Handoff check (OM.P12)', intro)
        self.assertIn('class="client-tabs"', intro)
        self.assertIn('<fieldset class="tab-group"><legend>Choose MCP client</legend>', intro)
        self.assertNotIn('role="tablist"', intro)
        self.assertNotIn('data-copy-target=', intro)
        for slug, name, *_ in CLIENT_GUIDES:
            self.assertIn(f'id="client-{slug}"', intro)
            self.assertIn(name, intro)

        about = about_library('Contact the author')
        self.assertIn('class="privacy-note"', about)
        self.assertIn('No personal data processing', about)

    def test_visual_assets_match_s2_csp_and_theme_contracts(self):
        svg = (ASSETS / 'mark.svg').read_text(encoding='utf-8')
        self.assertIn('prefers-color-scheme: dark', svg)
        self.assertIn('#f7f4eb', svg)
        self.assertIn('#0f1724', svg)
        self.assertIn('#c85d32', svg)
        # Explicit light-theme presentation attributes survive CSP default-src 'none'.
        self.assertIn('<rect class="bg" fill="#f7f4eb"', svg)
        self.assertIn('<rect class="tab" fill="#c85d32"', svg)
        self.assertIn('<path class="cover" fill="#164aa0"', svg)
        self.assertIn('<path class="spine" fill="#0e2444"', svg)
        self.assertIn('<path class="cord" stroke="#0e2444"', svg)
        self.assertIn('<path class="plug" fill="#0e2444"', svg)

        for variant in ('mark-light.svg', 'mark-dark.svg'):
            variant_svg = (ASSETS / variant).read_text(encoding='utf-8')
            self.assertIn('fill="', variant_svg)
            self.assertIn('stroke="', variant_svg)

        css = (ASSETS / 'library.css').read_text(encoding='utf-8')
        self.assertIn('prefers-color-scheme: dark', css)
        self.assertIn('forced-colors: active', css)
        self.assertIn('outline: 2px solid ButtonText;', css)
        self.assertIn('#f7f4eb', css)
        self.assertIn('#0f1724', css)
        self.assertIn('#0e2444', css)
        self.assertIn('#164aa0', css)
        self.assertIn('#c85d32', css)
        self.assertIn('.theme-media', css)
        self.assertIn('.privacy-note', css)
        self.assertIn('.contrast-grid', css)
        self.assertIn('.site-foot a', css)
        self.assertIn('min-height: 44px;', css)
        self.assertIn('url("/assets/mark-light.svg")', css)
        self.assertIn('url("/assets/mark-dark.svg")', css)
        self.assertNotIn('.local-nav:has(details[open])', css)
        self.assertIn('grid-template-columns: repeat(6, minmax(0, 1fr))', css)
        self.assertIn('.at-a-glance', css)
        self.assertIn('.agent-spec-banner', css)
        self.assertIn('.genre-badge', css)
        self.assertNotIn('.agent-strip a:hover, .server-card a:hover {\n  color: var(--tab);', css)
        # Active external Google Fonts @import enabled in S-2 alongside CSP style-src.
        uncommented = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
        self.assertIn('@import url("https://fonts.googleapis.com/css2?', uncommented)

        js = (ASSETS / 'connect.js').read_text(encoding='utf-8')
        self.assertIn('data-copy-target', js)
        self.assertIn('data-copy-status', js)
        self.assertIn('if (!button || !target) return', js)
        self.assertIn('selection.rangeCount > 0', js)
        self.assertIn('Select and copy the text manually.', js)
        self.assertIn('copy-address', js)
        self.assertIn('copy-question', js)

    def test_privacy_doc_opens_with_no_personal_data_processing(self):
        doc = (ROOT / 'docs/privacy.md').read_text(encoding='utf-8')
        self.assertIn('<h1>Privacy Guarantee — No Personal Data Processing</h1>', doc)
        self.assertIn('<h2>No personal data processing</h2>', doc)
        self.assertLess(doc.index('<h2>No personal data processing</h2>'), doc.index('<h2>What you send</h2>'))
        self.assertIn('access_log=False', doc)
        self.assertIn('matched in memory only against the public methods index', doc)
        self.assertIn('Render hosts the public library', doc)
        self.assertIn('public GitHub issues', doc)
        self.assertIn('mailto:', doc)
        self.assertIn('Do not send personal data', doc)
        for node in ('AOM Application Server', 'Hosting &amp; TLS Edge (Render / Cloudflare)',
                     'Google Fonts CDN', 'Your AI Client &amp; LLM Provider'):
            self.assertIn(node, doc)

    def test_g08_css_zero_js_selectors_cover_all_clients_and_scenario_groups(self):
        css = (ASSETS / 'library.css').read_text(encoding='utf-8')
        fc_match = re.search(r'@media\s*\(forced-colors:\s*active\)\s*\{(.*?)\n\}', css, flags=re.S)
        self.assertIsNotNone(fc_match, 'Missing @media (forced-colors: active) block in library.css')
        fc_block = fc_match.group(1)
        base_css = css[:fc_match.start()] + css[fc_match.end():]

        clients = client_guides()
        self.assertEqual(10, len(clients))
        for slug, *_ in clients:
            with self.subTest(client=slug):
                checked_sel = f'#client-{slug}:checked ~ .tab-group label[for="client-{slug}"]'
                focus_sel = f'#client-{slug}:focus-visible ~ .tab-group label[for="client-{slug}"]'
                panel_sel = f'#client-{slug}:checked ~ .tab-panel[data-client-panel="{slug}"]'
                self.assertIn(checked_sel, base_css)
                self.assertIn(focus_sel, base_css)
                self.assertIn(checked_sel, fc_block)
                self.assertIn(panel_sel, base_css)

        groups = load_scenarios()['groups']
        self.assertEqual(11, len(groups))
        for group in groups:
            slug = group['slug']
            with self.subTest(group=slug):
                checked_sel = f'#role-{slug}:checked ~ .tab-group label[for="role-{slug}"]'
                focus_sel = f'#role-{slug}:focus-visible ~ .tab-group label[for="role-{slug}"]'
                panel_sel = f'#role-{slug}:checked ~ .role-panel[data-role-panel="{slug}"]'
                self.assertIn(checked_sel, base_css)
                self.assertIn(focus_sel, base_css)
                self.assertIn(checked_sel, fc_block)
                self.assertIn(panel_sel, base_css)



    def test_audit_remediations_css_faces_and_scenarios(self):
        css = (ASSETS / 'library.css').read_text(encoding='utf-8')
        self.assertIn('#question-text,\n#demo-question-text { font-family: var(--sans); }', css)
        self.assertIn('--deliverable-bg:', css)
        self.assertIn('border: 1px solid var(--deliverable-border);', css)
        self.assertIn('@media print {', css)

        import json
        faces = json.loads((ROOT / 'corpus/en/contracts/unit-human-faces.json').read_text(encoding='utf-8'))
        self.assertEqual('mfg-1', faces['units']['OM.G10']['paired_scenario_id'])
        self.assertEqual('ful-1', faces['units']['OM.G11']['paired_scenario_id'])
        self.assertEqual('mro-1', faces['units']['OM.G12']['paired_scenario_id'])
        self.assertEqual('svc-1', faces['units']['OM.G15']['paired_scenario_id'])
        self.assertEqual('adm-1', faces['units']['OM.G16']['paired_scenario_id'])
        self.assertEqual('plan-sprint', faces['units']['OM.P07']['paired_scenario_id'])

        # Strict English-only Web Human Face contract: 0 Cyrillic, 0 'Russian', 0 '(EN / RU)', 0 lang="ru"
        cyrillic_re = re.compile(r'[\u0400-\u04FF]')
        ru_mention_re = re.compile(r'(?i)(?:\brussian\b|\bEN\s*/\s*RU\b|lang=["\x27]ru\b)')
        for rel_path in (
            'aom/web.py',
            'aom/web_routes.py',
            'aom/reading.py',
            'aom/assets/library.css',
            'aom/assets/connect.js',
            'corpus/en/contracts/unit-human-faces.json',
            'corpus/en/contracts/onboarding-scenarios.json',
        ):
            candidate = ROOT / rel_path
            if candidate.is_file():
                text = candidate.read_text(encoding='utf-8')
                self.assertIsNone(cyrillic_re.search(text), f'Cyrillic leak in {rel_path}')
                self.assertIsNone(ru_mention_re.search(text), f'Russian mention leak in {rel_path}')

        # SEO, OpenGraph, Twitter Card, Canonical & JSON-LD layout contracts
        seo_html = layout(
            'Connect to Applied Operations Management Handbook',
            '<p>Body</p>',
            'a' * 64,
            public=True,
            official=True,
            section='connect',
            canonical_url='https://operationsmanagement.tools/connect',
            og_type='website',
            json_ld={'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'AOM'},
        )
        self.assertIn('<link rel="canonical" href="https://operationsmanagement.tools/connect">', seo_html)
        self.assertIn('<meta property="og:url" content="https://operationsmanagement.tools/connect">', seo_html)
        self.assertIn('<meta property="og:title" content="Connect to Applied Operations Management Handbook">', seo_html)
        self.assertNotIn('Applied Operations Management Handbook — Applied Operations Management Handbook', seo_html)
        self.assertIn('<meta property="og:image" content="https://operationsmanagement.tools/assets/og-card.png">', seo_html)
        self.assertIn('<meta property="og:image:width" content="1200">', seo_html)
        self.assertIn('<meta property="og:image:height" content="630">', seo_html)
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', seo_html)
        self.assertIn('<script type="application/ld+json">', seo_html)

        # JSON-LD escapes '<', '>', and '&' to prevent raw active markup injection
        xss_html = layout(
            'Unit',
            '<p>Body</p>',
            'a' * 64,
            public=True,
            official=True,
            json_ld={'@context': 'https://schema.org', '@type': 'TechArticle', 'headline': '<svg onload="alert(1)">'},
        )
        self.assertNotIn('<svg', xss_html)
        self.assertIn('\\u003csvg', xss_html)

        # Route anchor includes entry_section when distinct from recommended_units
        mfg_html = first_question('mfg-1', ['mfg-1'], '')
        self.assertIn('AOM method route: scenario=mfg-1 (OM.G10:release, OM.P03, OM.P05)', mfg_html)


class WebOnboardingRouteTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.store = Path(cls.tmp.name) / 'aom.sqlite3'
        built = build(ROOT, Path('selections/public.json'), cls.store)
        cls.snapshot = built['snapshot']
        activate(cls.store, cls.snapshot, None)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    async def test_connect_and_introduction_routes_reflect_instance_origin_and_official_flag(self):
        self_hosted = create_app(self.store, public=PublicHosting('https://reader.example:8443'))
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=self_hosted),
            base_url='https://reader.example:8443',
        ) as web:
            connect = await web.get('/connect')
            self.assertEqual(200, connect.status_code)
            self.assertIn('https://reader.example:8443/mcp', connect.text)
            self.assertIn('codex mcp add operations-management --url https://reader.example:8443/mcp', connect.text)
            self.assertNotIn(PUBLIC_MCP_URL, connect.text)
            self.assertIn('This Applied Operations Management Handbook (AOM) instance does not request', connect.text)

            intro = await web.get('/introduction')
            self.assertEqual(200, intro.status_code)
            self.assertIn('href="/unit/OM.C02?publication=AOM.Library&amp;snapshot=' + self.snapshot + '"', intro.text)
            self.assertIn('href="/unit/OM.P12?publication=AOM.Library&amp;snapshot=' + self.snapshot + '"', intro.text)
            self.assertIn('This Applied Operations Management Handbook (AOM) instance does not request', intro.text)

        official = create_app(self.store, public=PublicHosting('https://operationsmanagement.tools'))
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=official),
            base_url='https://operationsmanagement.tools',
        ) as web:
            connect = await web.get('/connect')
            self.assertEqual(200, connect.status_code)
            self.assertIn('operationsmanagement.tools</strong> and its author', connect.text)
            self.assertIn('codex mcp add operations-management --url ' + PUBLIC_MCP_URL, connect.text)

    async def test_g04_human_html_surfaces_have_zero_internal_protocol_leaks(self):
        banlist = re.compile(
            r'(?i)(?:\b(?:receiving_result|method_fit|detail_level|read_section|read_materials|max_bytes|expected_snapshot|structuredContent|PolicyPin|access_log|include_guide)\b|data\.startup|Streamable HTTP|inquiry record|no JavaScript required)'
        )
        agent_spec_href = re.compile(r'href="[^"]*/unit/OM\.G(?:04|05|08|17)\b')
        app = create_app(self.store, public=PublicHosting('https://operationsmanagement.tools'))
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=app),
            base_url='https://operationsmanagement.tools',
        ) as web:
            for path in ('/', '/publication/AOM.Library?snapshot=' + self.snapshot,
                         '/software-operations?snapshot=' + self.snapshot):
                with self.subTest(path=path):
                    resp = await web.get(path)
                    self.assertEqual(200, resp.status_code)
                    self.assertIn('<meta name="description" content="An open, zero-data handbook', resp.text)
                    self.assertIn('<meta property="og:description"', resp.text)
                    self.assertIn('<link rel="icon" href="/favicon.ico" sizes="32x32 64x64">', resp.text)
                    open_surface = re.sub(r'<details\b[^>]*>.*?</details>', '', resp.text, flags=re.S)
                    self.assertIsNone(banlist.search(open_surface), f'Banlist leak on {path}: {banlist.findall(open_surface)}')
                    if path == '/':
                        self.assertIsNone(agent_spec_href.search(resp.text))
                    if path.startswith('/publication/AOM.Library'):
                        practitioner_panel = resp.text.split('data-catalogue-panel="practitioner">', 1)[1].split('data-catalogue-panel="agent">', 1)[0]
                        self.assertIsNone(agent_spec_href.search(practitioner_panel))

            connect_resp = await web.get('/connect?scenario=pm-1')
            self.assertEqual(200, connect_resp.status_code)
            self.assertIn('<meta name="description" content="Catch hidden unpaid support', connect_resp.text)
            self.assertIn('<link rel="canonical" href="https://operationsmanagement.tools/connect?scenario=pm-1">', connect_resp.text)
            visible = re.sub(r'<details\b[^>]*>.*?</details>', '', connect_resp.text, flags=re.S)
            self.assertIsNone(banlist.search(visible), f'Banlist leak on visible /connect: {banlist.findall(visible)}')

    async def test_g06_connect_catalogue_unit_home_and_privacy_contracts(self):
        app = create_app(self.store, public=PublicHosting('https://operationsmanagement.tools'))
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=app),
            base_url='https://operationsmanagement.tools',
        ) as web:
            # Home 4-screen & brand contracts
            home = await web.get('/')
            self.assertEqual(200, home.status_code)
            self.assertIn('Applied Operations Management Handbook', home.text)
            self.assertIn('AOM Handbook', home.text)
            self.assertIn('Ordinary AI vs AI + AOM Handbook', home.text)
            self.assertIn('/connect?scenario=pm-2', home.text)
            self.assertIn('Core Tasks (5)', home.text)
            self.assertIn('data-count="5"', home.text)
            self.assertNotIn('no JavaScript required', home.text)
            self.assertIn('Six operating profiles — beyond software teams', home.text)
            self.assertIn('Library edition ', home.text)

            # Catalog metadata & llms.txt
            ai_cat = await web.get('/.well-known/ai-catalog.json')
            self.assertEqual(200, ai_cat.status_code)
            card = ai_cat.json()['entries'][0]['data']
            self.assertEqual('tools.operationsmanagement/ai-operations-manager', card['name'])
            self.assertEqual('Applied Operations Management Handbook', card['title'])
            llms = await web.get('/llms.txt')
            self.assertTrue(llms.text.startswith('# Applied Operations Management Handbook (AOM)'))

            # Dual-contour /catalogue -> /publication/AOM.Library
            cat = await web.get('/catalogue', follow_redirects=True)
            self.assertEqual(200, cat.status_code)
            self.assertIn('For Managers &amp; Teams (53)', cat.text)
            self.assertIn('For AI Agents &amp; Integrators (4)', cat.text)
            self.assertIn('57 materials in this edition: 53 for managers &amp; teams and 4 for AI agents &amp; integrators.', cat.text)
            self.assertIn('<strong>53 practical methods, calculation models, and worked cases</strong> (plus 4 AI routing specs)', home.text)
            self.assertIn('placeholder="Search 57 materials…"', home.text)
            for rubric_heading in (
                'Start Here — Worked Examples <span class="rubric-count">(4)</span>',
                'Action Patterns <span class="rubric-count">(20)</span>',
                'Calculation &amp; Cause Models <span class="rubric-count">(13)</span>',
                'Industry &amp; Domain Guides <span class="rubric-count">(14)</span>',
                'Trade-off Comparisons <span class="rubric-count">(2)</span>',
            ):
                self.assertIn(rubric_heading, cat.text)
            self.assertIn('When you need this:', cat.text)
            self.assertIn('What you get:', cat.text)

            # G-06 /connect?scenario=pm-1
            intro = await web.get('/introduction')
            self.assertEqual(200, intro.status_code)
            conn = await web.get('/connect?scenario=pm-1')
            self.assertEqual(200, conn.status_code)
            for page_res in (home, cat, intro, conn):
                self.assertNotIn('57 practical methods', page_res.text)
                self.assertNotIn('57 operational methods', page_res.text)
                self.assertNotIn('Search 57 methods', page_res.text)
            self.assertEqual(1, len(re.findall(r'<input id="server-address"', conn.text)))
            self.assertEqual(10, len(re.findall(r'<input class="tab-input" type="radio" name="mcp-client" id="client-[a-z0-9-]+"', conn.text)))
            self.assertIn('&quot;operations-management&quot;', conn.text)
            self.assertIn('claude mcp add --transport http operations-management ', conn.text)
            self.assertIn('gemini mcp add --transport http operations-management ', conn.text)
            self.assertIn('codex mcp add operations-management --url ', conn.text)
            self.assertIn('@deepseek-ai/dsh-mcp-client', conn.text)
            self.assertIn('transport: streamable-http', conn.text)
            self.assertNotIn('npx -y', conn.text)
            self.assertNotIn('mcp-remote', conn.text)
            open_connect = re.sub(r'<details\b[^>]*>.*?</details>', '', conn.text, flags=re.S)
            self.assertNotIn('Streamable HTTP', open_connect)
            self.assertEqual(1, len(re.findall(r'<pre id="question-text"', conn.text)))
            self.assertEqual(1, len(re.findall(r'<pre id="demo-question-text"', conn.text)))
            self.assertIn('My case template', conn.text)
            self.assertIn('60-second demo', conn.text)
            self.assertIn('<details class="scenario-picker"', conn.text)
            self.assertIn('<details id="connection-reference"', conn.text)

            # Home dual showcases: distinct radio_name & heading_id without DOM collisions
            self.assertIn('id="scenario-showcase-heading"', home.text)
            self.assertIn('id="industry-showcase-heading"', home.text)
            self.assertIn('name="scenario-role"', home.text)
            self.assertIn('name="scenario-industry"', home.text)
            self.assertEqual(1, home.text.count('id="scenario-showcase-heading"'))
            self.assertEqual(1, home.text.count('id="industry-showcase-heading"'))
            self.assertIn('/connect?scenario=mfg-1', home.text)
            self.assertIn('/connect?scenario=adm-3', home.text)

            # /software-operations isolation: IT roles only, zero industry groups or scenarios
            sw = await web.get('/software-operations?snapshot=' + self.snapshot)
            self.assertEqual(200, sw.status_code)
            for it_slug in ('it-pm', 'delivery-lead', 'tech-lead', 'product-ops', 'pmo'):
                self.assertIn(f'id="role-{it_slug}"', sw.text)
            for ind_slug in ('manufacturing', 'fulfillment', 'maintenance', 'scheduled-service', 'back-office'):
                self.assertNotIn(f'id="role-{ind_slug}"', sw.text)
            self.assertNotIn('/connect?scenario=mfg-1', sw.text)
            self.assertNotIn('/connect?scenario=ful-1', sw.text)
            self.assertNotIn('/connect?scenario=adm-1', sw.text)
            self.assertNotIn('name="scenario-industry"', sw.text)

            # G-06 /unit/OM.P12 (practitioner)
            p12 = await web.get('/unit/OM.P12')
            self.assertEqual(200, p12.status_code)
            self.assertIn('class="at-a-glance"', p12.text)
            self.assertIn('At a glance', p12.text)
            self.assertIn('When you need this', p12.text)
            self.assertIn('What you get', p12.text)
            self.assertIn('min read', p12.text)
            self.assertIn('<details class="unit-toc" open>', p12.text)
            self.assertNotIn('INTERNAL AI ROUTING SPECIFICATION', p12.text)
            self.assertIn('Library edition ', p12.text)

            # G-06 /unit/OM.G04 & /unit/OM.G05 (agent_spec)
            for uid in ('OM.G04', 'OM.G05'):
                spec = await web.get('/unit/' + uid)
                self.assertEqual(200, spec.status_code)
                self.assertIn('INTERNAL AI ROUTING SPECIFICATION', spec.text)
                self.assertIn('/connect?scenario=diagnose-case', spec.text)
                self.assertNotIn('class="at-a-glance"', spec.text)


            # Audit regressions: single <h1> on practitioner units, active nav on /unit, open Working questions on /search
            self.assertEqual(1, len(re.findall(r'<h1\b[^>]*>.*?</h1>', p12.text, flags=re.S)))
            self.assertIn('aria-current="page">Handbook (57)</a>', p12.text)

            stuck = await web.get('/search?q=stuck+handoff')
            self.assertEqual(200, stuck.status_code)
            self.assertNotIn('No material matched this situation under the current filters.', stuck.text)
            self.assertNotIn('<summary>Working questions and other choices</summary>', stuck.text)
            self.assertIn('Reconcile Handoffs and Recover Orphaned Work (OM.P12)', stuck.text)

            # Strict English-only live route check (even when visitor submits a non-ASCII query)
            non_en = await web.get('/search?q=%D0%B7%D0%B0%D1%81%D1%82%D1%80%D1%8F%D0%BB%D0%B0+%D0%B7%D0%B0%D0%B4%D0%B0%D1%87%D0%B0')
            self.assertEqual(200, non_en.status_code)
            self.assertIn('<h1>Search results</h1>', non_en.text)
            self.assertIn('Searching in another language?', non_en.text)
            self.assertNotIn('lang="ru"', non_en.text)
            stripped_echo = re.sub(r'value="[^"]*"', 'value=""', non_en.text)
            self.assertIsNone(re.search(r'[\u0400-\u04FF]', stripped_echo))
            for surface_html in (home.text, cat.text, conn.text, sw.text, p12.text, stuck.text, non_en.text):
                self.assertIsNone(re.search(r'(?i)(?:\brussian\b|\bEN\s*/\s*RU\b|lang=["\x27]ru\b)', surface_html))

            # SEO & Discovery contracts: unit canonical/JSON-LD, search noindex, /robots.txt, /sitemap.xml, /assets/og-card.png
            self.assertIn('<link rel="canonical" href="https://operationsmanagement.tools/unit/OM.P12">', p12.text)
            self.assertIn('<meta property="og:type" content="article">', p12.text)
            self.assertIn('"@type": "TechArticle"', p12.text)
            self.assertIn('One team says &#x27;we handed it over,&#x27;', p12.text)
            self.assertIn('<meta name="robots" content="noindex, follow">', stuck.text)

            robots_resp = await web.get('/robots.txt')
            self.assertEqual(200, robots_resp.status_code)
            self.assertIn('Disallow: /search', robots_resp.text)
            self.assertIn('Sitemap: https://operationsmanagement.tools/sitemap.xml', robots_resp.text)

            sitemap_resp = await web.get('/sitemap.xml')
            self.assertEqual(200, sitemap_resp.status_code)
            self.assertIn('<loc>https://operationsmanagement.tools/unit/OM.P12</loc>', sitemap_resp.text)
            self.assertIn('<loc>https://operationsmanagement.tools/connect?scenario=pm-1</loc>', sitemap_resp.text)
            for spec_id in ('OM.G04', 'OM.G05', 'OM.G08', 'OM.G17'):
                self.assertNotIn(f'<loc>https://operationsmanagement.tools/unit/{spec_id}</loc>', sitemap_resp.text)
            self.assertNotIn('snapshot=', sitemap_resp.text)

            og_img_resp = await web.get('/assets/og-card.png')
            self.assertEqual(200, og_img_resp.status_code)
            self.assertEqual('image/png', og_img_resp.headers['content-type'])

            # G-06 /privacy (official)
            priv = await web.get('/privacy')
            self.assertEqual(200, priv.status_code)
            self.assertIn('<h1>Privacy Guarantee — No Personal Data Processing</h1>', priv.text)
            for node in ('AOM Application Server', 'Hosting &amp; TLS Edge', 'Google Fonts CDN',
                         'Your AI Client &amp; LLM Provider'):
                self.assertIn(node, priv.text)


if __name__ == '__main__':
    unittest.main()
