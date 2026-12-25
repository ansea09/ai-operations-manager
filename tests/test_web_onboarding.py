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
                self.assertIn('aom-handbook', html)
                self.assertIn('gemini mcp add --transport http aom-handbook ', html)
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
        self.assertNotIn('href="/unit/OM.P15', only_c02)
        self.assertIn('<code>OM.P15</code>', only_c02)

        neither = ai_contrast_block({})
        self.assertNotIn('<a href=', neither)
        self.assertIn('<code>OM.C02</code>', neither)
        self.assertIn('<code>OM.P15</code>', neither)

    def test_layout_syncs_dynamic_origin_and_self_hosted_privacy_note(self):
        self_hosted = 'https://reader.example:8443/mcp'
        body = (
            '<input id="server-address" readonly value="' + self_hosted + '">'
            + first_question('plan-work', list(SCENARIOS), '')
        )
        rendered = layout('Connect', body, 'a' * 64, public=True, section='connect', official=False)
        self.assertIn(self_hosted, rendered)
        self.assertIn('codex mcp add aom-handbook --url ' + self_hosted, rendered)
        self.assertIn('claude mcp add --transport http aom-handbook ' + self_hosted, rendered)
        self.assertIn('gemini mcp add --transport http aom-handbook ' + self_hosted, rendered)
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
            'OM.P17': '/unit/OM.P17',
            'OM.P02': '/unit/OM.P02',
            'OM.C02': '/unit/OM.C02',
        }
        intro = home_introduction('/publication/AOM.Library', reading_urls, show_book=True)
        self.assertIn('class="privacy-strip"', intro)
        self.assertIn('No personal data collected', intro)
        self.assertIn('How to Use the Handbook', intro)
        self.assertIn('Five material types at a glance', intro)
        self.assertIn('Three places to start', intro)
        self.assertIn('Read a worked example (OM.C02) →', intro)
        self.assertIn('researchers', intro)
        self.assertIn('research labs', intro)
        self.assertNotIn('role="tablist"', intro)
        self.assertNotIn('data-copy-target=', intro)

        about = about_library('Contact the author')
        self.assertIn('class="privacy-note"', about)
        self.assertIn('No personal data processing', about)
        self.assertIn('researchers', about)
        self.assertIn('research labs', about)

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
        self.assertIn('min-height: 2.75rem;', css)
        self.assertIn('url("/assets/mark-light.svg")', css)
        self.assertIn('url("/assets/mark-dark.svg")', css)
        self.assertNotIn('.local-nav:has(details[open])', css)
        self.assertIn('grid-template-columns: repeat(6, minmax(0, 1fr))', css)
        self.assertIn('.at-a-glance', css)
        self.assertIn('.agent-spec-banner', css)
        self.assertIn('.genre-badge', css)
        self.assertIn('--text-reading: var(--text-body);', css)
        self.assertIn('--text-label: var(--text-ui);', css)
        self.assertIn('--space-section: clamp(3rem, 2.2rem + 2.5vw, 4.75rem);', css)
        self.assertIn('font: 600 var(--text-h2)/1.18 var(--serif);', css)
        self.assertIn('font: 500 var(--text-badge)/1.35 var(--sans);', css)
        self.assertIn('@media (max-width: 78rem)', css)
        self.assertIn('white-space: nowrap;', css)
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

    def test_type_scale_across_supported_viewport_widths(self):
        css = (ASSETS / 'library.css').read_text(encoding='utf-8')
        roles = ('hero', 'h1', 'h2', 'h3', 'body', 'ui', 'badge')
        number = r'([\d.]+)'
        clamps = []
        for role in roles:
            rule = rf'--text-{role}: clamp\({number}rem, {number}rem \+ {number}vw, {number}rem\)'
            match = re.search(rule, css)
            self.assertIsNotNone(match, role)
            clamps.append(tuple(map(float, match.groups())))

        end_sizes = {
            375: (44, 38, 30, 24, 19, 16.56, 14.5),
            1280: (86.4, 68, 40, 27, 21, 18, 15.5),
            1920: (86.4, 68, 40, 27, 21, 18, 15.5),
        }
        for width in range(320, 1921):
            sizes = [min(16 * high, max(16 * low, 16 * offset + slope * width / 100))
                     for low, offset, slope, high in clamps]
            if width in end_sizes:
                for size, expected in zip(sizes, end_sizes[width]):
                    self.assertAlmostEqual(size, expected, places=4)
            for role, larger, smaller in zip(roles, sizes, sizes[1:]):
                self.assertGreaterEqual(larger / smaller, 1.135, (role, width))
            _, _, h2, h3, body, ui, _ = sizes
            self.assertGreaterEqual(h3 - body, 5, width)
            self.assertGreaterEqual(h2 / ui, 1.81, width)
            self.assertLessEqual(h2 / ui, 40 / 18, width)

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
        self.assertEqual(7, len(groups))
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
        self.assertEqual('diagnose-case', faces['units']['OM.M02']['paired_scenario_id'])
        self.assertEqual('adm-1', faces['units']['OM.G16']['paired_scenario_id'])
        self.assertEqual('plan-sprint', faces['units']['OM.P10']['paired_scenario_id'])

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
            'Connect to Applied Operations Management Handbook for Knowledge Workers',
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
        self.assertIn('<meta property="og:title" content="Connect to Applied Operations Management Handbook for Knowledge Workers">', seo_html)
        self.assertNotIn(
            'Applied Operations Management Handbook for Knowledge Workers — Applied Operations Management Handbook for Knowledge Workers',
            seo_html,
        )
        self.assertIn('aria-label="Applied Operations Management Handbook for Knowledge Workers"', seo_html)
        self.assertIn('<span class="brand-full" aria-hidden="true">Applied Operations Management Handbook</span>', seo_html)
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

        # Route anchor includes entry_section when distinct from recommended_units, and plan-sprint includes OM.P10
        adm_html = first_question('adm-1', ['adm-1'], '')
        self.assertIn('AOM method route: scenario=adm-1 (', adm_html)
        sprint_html = first_question('plan-sprint', ['plan-sprint'], '')
        self.assertIn('AOM method route: scenario=plan-sprint (OM.G09:sprint-scope, OM.P07, OM.P08, OM.P10)', sprint_html)


    _CSS_NAMED_COLORS = frozenset({
        'aliceblue', 'antiquewhite', 'aqua', 'aquamarine', 'azure', 'beige', 'bisque', 'black',
        'blanchedalmond', 'blue', 'blueviolet', 'brown', 'burlywood', 'cadetblue', 'chartreuse',
        'chocolate', 'coral', 'cornflowerblue', 'cornsilk', 'crimson', 'cyan', 'darkblue',
        'darkcyan', 'darkgoldenrod', 'darkgray', 'darkgreen', 'darkgrey', 'darkkhaki',
        'darkmagenta', 'darkolivegreen', 'darkorange', 'darkorchid', 'darkred', 'darksalmon',
        'darkseagreen', 'darkslateblue', 'darkslategray', 'darkslategrey', 'darkturquoise',
        'darkviolet', 'deeppink', 'deepskyblue', 'dimgray', 'dimgrey', 'dodgerblue', 'firebrick',
        'floralwhite', 'forestgreen', 'fuchsia', 'gainsboro', 'ghostwhite', 'gold', 'goldenrod',
        'gray', 'green', 'greenyellow', 'grey', 'honeydew', 'hotpink', 'indianred', 'indigo',
        'ivory', 'khaki', 'lavender', 'lavenderblush', 'lawngreen', 'lemonchiffon', 'lightblue',
        'lightcoral', 'lightcyan', 'lightgoldenrodyellow', 'lightgray', 'lightgreen', 'lightgrey',
        'lightpink', 'lightsalmon', 'lightseagreen', 'lightskyblue', 'lightslategray',
        'lightslategrey', 'lightsteelblue', 'lightyellow', 'lime', 'limegreen', 'linen',
        'magenta', 'maroon', 'mediumaquamarine', 'mediumblue', 'mediumorchid', 'mediumpurple',
        'mediumseagreen', 'mediumslateblue', 'mediumspringgreen', 'mediumturquoise',
        'mediumvioletred', 'midnightblue', 'mintcream', 'mistyrose', 'moccasin', 'navajowhite',
        'navy', 'oldlace', 'olive', 'olivedrab', 'orange', 'orangered', 'orchid', 'palegoldenrod',
        'palegreen', 'paleturquoise', 'palevioletred', 'papayawhip', 'peachpuff', 'peru', 'pink',
        'plum', 'powderblue', 'purple', 'rebeccapurple', 'red', 'rosybrown', 'royalblue',
        'saddlebrown', 'salmon', 'sandybrown', 'seagreen', 'seashell', 'sienna', 'silver',
        'skyblue', 'slateblue', 'slategray', 'slategrey', 'snow', 'springgreen', 'steelblue',
        'tan', 'teal', 'thistle', 'tomato', 'turquoise', 'violet', 'wheat', 'white',
        'whitesmoke', 'yellow', 'yellowgreen',
    })

    _COLOR_BEARING_PROPS = frozenset({
        'color', 'background', 'background-color', 'background-image', 'border', 'border-top',
        'border-right', 'border-bottom', 'border-left', 'border-inline', 'border-inline-start',
        'border-inline-end', 'border-block', 'border-block-start', 'border-block-end',
        'border-color', 'border-top-color', 'border-right-color', 'border-bottom-color',
        'border-left-color', 'outline', 'outline-color', 'box-shadow', 'text-shadow',
        'text-decoration', 'text-decoration-color', 'fill', 'stroke', 'accent-color',
        'caret-color', 'column-rule', 'column-rule-color',
    })

    @classmethod
    def _find_css_design_token_violations(cls, css_text: str) -> list[str]:
        """Return design-contract violations (raw font-sizes, raw colors, named colors, hardcoded font families, or <44px interactive min-heights) outside :root and @media print."""
        uncommented = re.sub(r'/\*.*?\*/', '', css_text, flags=re.S)

        def strip_balanced_block(src: str, header_pattern: str) -> str:
            out = []
            pos = 0
            for m in re.finditer(header_pattern, src):
                if m.start() < pos:
                    continue
                out.append(src[pos:m.start()])
                brace_open = src.find('{', m.end() - 1)
                depth = 0
                idx = brace_open
                while idx < len(src):
                    if src[idx] == '{':
                        depth += 1
                    elif src[idx] == '}':
                        depth -= 1
                        if depth == 0:
                            pos = idx + 1
                            break
                    idx += 1
            out.append(src[pos:])
            return ''.join(out)

        body_css = strip_balanced_block(uncommented, r'@media\s*\(\s*prefers-color-scheme:\s*dark\s*\)\s*\{')
        body_css = strip_balanced_block(body_css, r'@media\s+print\s*\{')
        body_css = strip_balanced_block(body_css, r'(?<![\w-])(?::root)\s*\{')

        violations: list[str] = []

        # 1. Block raw #hex or functional rgb/hsl/hwb/lab/lch/oklab/oklch/light-dark color literals
        color_re = re.compile(
            r'(?:#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|light-dark)\s*\()',
            flags=re.I,
        )
        for m in color_re.finditer(body_css):
            snippet = body_css[max(0, m.start() - 35):min(len(body_css), m.end() + 35)].strip()
            violations.append(f'raw_color: {m.group(0)} in `{snippet}`')

        # 2. Block CSS named colors, untokenized font-size, hardcoded font-family, and <44px interactive min-heights
        allowed_em = {'1em', '.92em', '0.92em', '.82em', '0.82em'}
        allowed_families = {'var(--serif)', 'var(--sans)', 'var(--mono)', 'inherit'}
        interactive_sel_re = re.compile(
            r'(?:\.button|\bbutton\b|\.nav-cta|\.header-search-btn|\.header-search-field|'
            r'\.tab-label|\.site-foot\s+a|\.top-nav\s+a|\bsummary\b|\.facets\s+select|\.copy-row\s+input|\.search-pagination\s+a)'
        )

        for rule_match in re.finditer(r'([^{}]+)\{([^{}]*)\}', body_css):
            selector = ' '.join(rule_match.group(1).strip().split())
            decls = rule_match.group(2)
            is_interactive = bool(interactive_sel_re.search(selector))

            for decl_match in re.finditer(r'([\w-]+)\s*:\s*([^;{}]+);', decls):
                prop = decl_match.group(1).strip().lower()
                val = ' '.join(decl_match.group(2).strip().split())

                if prop in cls._COLOR_BEARING_PROPS or 'color-mix(' in val.lower():
                    stripped_vars = re.sub(r'var\(--[a-z0-9-]+\)', '', val, flags=re.I)
                    words = [w.lower() for w in re.findall(r'(?<![-\w])[a-zA-Z]+(?![-\w(])', stripped_vars)]
                    named_hits = [w for w in words if w in cls._CSS_NAMED_COLORS]
                    if named_hits:
                        violations.append(f'raw_named_color: `{prop}: {val};` ({named_hits[0]})')

                if prop == 'font-size':
                    if not (val == 'inherit' or val in allowed_em or re.fullmatch(r'var\(--text-[a-z0-9-]+\)', val)):
                        violations.append(f'raw_font_size: `{prop}: {val};`')
                elif prop == 'font-family':
                    if val not in allowed_families:
                        violations.append(f'raw_font_family: `{prop}: {val};`')
                elif prop == 'font':
                    if val == 'inherit':
                        continue
                    if not re.search(r'var\(--text-[a-z0-9-]+\)', val):
                        violations.append(f'raw_font_shorthand_size: `{prop}: {val};`')
                    if not any(fam in val for fam in ('var(--serif)', 'var(--sans)', 'var(--mono)')):
                        violations.append(f'raw_font_shorthand_family: `{prop}: {val};`')
                elif prop == 'min-height' and is_interactive:
                    m_rem = re.fullmatch(r'([0-9]*\.?[0-9]+)rem', val)
                    m_px = re.fullmatch(r'([0-9]*\.?[0-9]+)px', val)
                    if (m_rem and float(m_rem.group(1)) < 2.75) or (m_px and float(m_px.group(1)) < 44.0):
                        violations.append(f'sub_44px_touch_target: `{selector} {{ min-height: {val}; }}`')

        return violations

    @staticmethod
    def _find_python_inline_style_violations(py_text: str, label: str) -> list[str]:
        """Block inline style='...' attributes or embedded <style> blocks in Python HTML renderers."""
        violations: list[str] = []
        for m in re.finditer(r'(?:\bstyle\s*=\s*["\'][^"\']+["\']|<style\b[^>]*>)', py_text, flags=re.I):
            violations.append(f'inline_style:{label}:{m.group(0)}')
        return violations

    @staticmethod
    def _wcag_contrast_ratio(hex_fg: str, hex_bg: str) -> float:
        def to_lum(h: str) -> float:
            raw = h.strip().lstrip('#')
            if len(raw) == 3:
                raw = ''.join(ch * 2 for ch in raw)
            channels = []
            for idx in (0, 2, 4):
                c = int(raw[idx:idx + 2], 16) / 255.0
                channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
            return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]

        l1, l2 = to_lum(hex_fg), to_lum(hex_bg)
        return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)

    def test_design_system_token_guard_blocks_raw_font_sizes_and_colors(self):
        css = (ASSETS / 'library.css').read_text(encoding='utf-8')
        self.assertEqual([], self._find_css_design_token_violations(css))

        # 1. Zero inline style="..." or <style> tags across all aom/web*.py and feedback_routes.py modules
        for py_path in sorted((ROOT / 'aom').glob('*web*.py')) + [ROOT / 'aom/feedback_routes.py']:
            if py_path.exists():
                self.assertEqual(
                    [],
                    self._find_python_inline_style_violations(py_path.read_text(encoding='utf-8'), py_path.name),
                )

        # 2. 100% Light/Dark :root parity across ALL visual/color/shadow/gradient/asset custom properties
        uncommented = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
        dark_match = re.search(
            r'@media\s*\(\s*prefers-color-scheme:\s*dark\s*\)\s*\{\s*:root\s*\{([^}]*)\}\s*\}',
            uncommented,
            flags=re.S,
        )
        self.assertIsNotNone(dark_match)
        dark_map = {k: v.strip() for k, v in re.findall(r'(--[a-z0-9-]+)\s*:\s*([^;]+);', dark_match.group(1))}
        no_dark = uncommented[:dark_match.start()] + uncommented[dark_match.end():]
        light_match = re.search(r':root\s*\{([^}]*)\}', no_dark, flags=re.S)
        self.assertIsNotNone(light_match)
        light_map = {k: v.strip() for k, v in re.findall(r'(--[a-z0-9-]+)\s*:\s*([^;]+);', light_match.group(1))}

        light_visual_keys = {
            k for k, v in light_map.items()
            if re.search(r'(?:#[0-9a-fA-F]{3,8}|rgb|hsl|gradient|transparent|url\()', v, flags=re.I)
        }
        palette_roles = set('''
            --paper --sheet --wash --ink --heading --navy --navy-hover --slate --placeholder
            --tab --tab-text --rule --border-strong --quote-bar --btn-bg --btn-bg-hover --btn-ink
            --strip-bg --strip-ink --strip-border --strip-mark-border --brand-mark-url
            --badge-case-bg --badge-case-ink --badge-pattern-bg --badge-pattern-ink
            --badge-model-bg --badge-model-ink --badge-guide-bg --badge-guide-ink
            --badge-tradeoff-bg --badge-tradeoff-ink --badge-agent-bg --badge-agent-ink
            --deliverable-bg --deliverable-ink --deliverable-border --book-border --book-pages
            --book-shadow --card-shadow --book-mask --book-cover-grain --book-cover-frame --book-cover-spine
        '''.split())
        self.assertEqual(palette_roles, light_visual_keys)
        self.assertEqual(palette_roles, set(dark_map))

        # 3. Mathematical WCAG 2.2 AAA (>= 7.0:1) text contrast & UI (>= 3.0:1) border contrast across --paper, --sheet, and --wash
        text_tokens = ('--ink', '--heading', '--navy', '--navy-hover', '--slate', '--placeholder', '--tab-text')
        surface_tokens = ('--paper', '--sheet', '--wash')
        component_text_pairs = (
            ('--btn-ink', '--btn-bg'),
            ('--btn-ink', '--btn-bg-hover'),
            ('--strip-ink', '--strip-bg'),
            ('--deliverable-ink', '--deliverable-bg'),
            ('--badge-case-ink', '--badge-case-bg'),
            ('--badge-pattern-ink', '--badge-pattern-bg'),
            ('--badge-model-ink', '--badge-model-bg'),
            ('--badge-guide-ink', '--badge-guide-bg'),
            ('--badge-tradeoff-ink', '--badge-tradeoff-bg'),
            ('--badge-agent-ink', '--badge-agent-bg'),
        )
        for theme_name, palette in (('light', light_map), ('dark', dark_map)):
            for fg in text_tokens:
                for bg in surface_tokens:
                    ratio = self._wcag_contrast_ratio(palette[fg], palette[bg])
                    self.assertGreaterEqual(
                        ratio, 7.0, f'{theme_name} {fg} ({palette[fg]}) on {bg} ({palette[bg]}) = {ratio:.2f}:1 < 7.0:1'
                    )
            for fg, bg in component_text_pairs:
                ratio = self._wcag_contrast_ratio(palette[fg], palette[bg])
                self.assertGreaterEqual(
                    ratio, 7.0, f'{theme_name} {fg} ({palette[fg]}) on {bg} ({palette[bg]}) = {ratio:.2f}:1 < 7.0:1'
                )
            for bg in surface_tokens:
                ui_ratio = self._wcag_contrast_ratio(palette['--border-strong'], palette[bg])
                self.assertGreaterEqual(
                    ui_ratio, 3.0, f'{theme_name} --border-strong on {bg} = {ui_ratio:.2f}:1 < 3.0:1'
                )
            deliv_border_ratio = self._wcag_contrast_ratio(palette['--deliverable-border'], palette['--deliverable-bg'])
            self.assertGreaterEqual(deliv_border_ratio, 3.0)

        # 4. Semantic role-alias bindings (--text-reading on reading columns; --text-ui beneath --text-h2 in footer)
        for reading_sel in (r'\.reader-main', r'\.reading-body', r'\.info-page'):
            m_read = re.search(reading_sel + r'\s*\{([^}]*)\}', css)
            self.assertIsNotNone(m_read, f'Missing reading selector {reading_sel}')
            self.assertIn('var(--text-reading)', m_read.group(1))

        pub_block = re.search(r'\.publisher\s*\{([^}]*)\}', css)
        pub_nav_block = re.search(r'\.publisher-links nav a\s*\{([^}]*)\}', css)
        self.assertIsNotNone(pub_block)
        self.assertIsNotNone(pub_nav_block)
        self.assertIn('font-size: var(--text-ui);', pub_block.group(1))
        self.assertIn('font-size: var(--text-ui);', pub_nav_block.group(1))
        self.assertNotIn('.hero h1 em::after', css)
        self.assertRegex(css, r'\.hero\s+h1::after\s*\{[^}]*content:\s*"\."')

        # 5. Human prose UI selectors must not regress to monospace var(--mono)
        for selector in ('.deliverable-badge', '.read-time', '.at-a-glance-title',
                         '.agent-spec-banner-title', '.privacy-note-title', '.tab-group legend',
                         '.server-card small'):
            block_match = re.search(re.escape(selector) + r'\s*\{([^}]*)\}', css)
            self.assertIsNotNone(block_match, f'Missing selector {selector}')
            self.assertNotIn('var(--mono)', block_match.group(1), f'{selector} regressed to var(--mono)')

        # 6. Self-test the guard against 10 synthetic regressions (font-size, color, named color, touch target, inline style)
        for bad_snippet, expected_kind in (
            ('.rogue { font-size: 1.15rem; }', 'raw_font_size'),
            ('.rogue { font-size: clamp(1rem, 2vw, 1.4rem); }', 'raw_font_size'),
            ('.rogue { font: 600 18px/1.4 var(--sans); }', 'raw_font_shorthand_size'),
            ('.rogue { font-family: Inter, sans-serif; }', 'raw_font_family'),
            ('.rogue { color: #123456; }', 'raw_color'),
            ('.rogue { background: rgba(14, 36, 68, 0.5); }', 'raw_color'),
            ('.rogue { color: black; }', 'raw_named_color'),
            ('.rogue { background: color-mix(in srgb, white 50%, transparent); }', 'raw_named_color'),
            ('.header-search-btn { min-height: 2.25rem; }', 'sub_44px_touch_target'),
        ):
            flagged = self._find_css_design_token_violations(css + '\n' + bad_snippet)
            self.assertTrue(
                any(item.startswith(expected_kind) for item in flagged),
                f'Guard failed to catch {expected_kind} in: {bad_snippet} (got {flagged})',
            )
        self.assertTrue(
            self._find_python_inline_style_violations('<div style="color:#000">x</div>', 'web_routes.py')
        )

        # 7. Verify AGENTS.md carries the deontic/invariant Web Design System Contract
        agents_doc = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        self.assertIn('## Web Design System Contract', agents_doc)
        self.assertIn('Model Invariants', agents_doc)
        self.assertIn('Agent Obligations & CI Gate', agents_doc)
    def test_agent_indexing_manifests_and_mcp_tool_titles(self):
        import json
        import aom
        from aom.mcp_adapter import DESCRIPTIONS, TOOL_TITLES

        # 1. All 8 MCP tools must declare concise, non-draft human-readable titles
        self.assertEqual(set(DESCRIPTIONS.keys()), set(TOOL_TITLES.keys()))
        self.assertEqual(8, len(TOOL_TITLES))
        for name, title in TOOL_TITLES.items():
            with self.subTest(tool=name):
                self.assertTrue(isinstance(title, str) and 4 <= len(title) <= 60)
                self.assertNotRegex(title.lower(), r'\b(?:draft|preview)\b')

        # 2. Official MCP Registry server.json (2025-12-11 schema invariants & version lockstep)
        server_manifest = json.loads((ROOT / 'server.json').read_text(encoding='utf-8'))
        self.assertEqual(
            'https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json',
            server_manifest['$schema'],
        )
        self.assertEqual('tools.operationsmanagement/aom-handbook', server_manifest['name'])
        self.assertEqual('AOM Handbook', server_manifest['title'])
        self.assertEqual(aom.__version__, server_manifest['version'])
        self.assertTrue(1 <= len(server_manifest['description']) <= 100)
        self.assertEqual('https://operationsmanagement.tools/', server_manifest['websiteUrl'])
        self.assertEqual(
            {'url': 'https://github.com/ansea09/ai-operations-manager', 'source': 'github'},
            server_manifest['repository'],
        )
        self.assertEqual(
            [{'type': 'streamable-http', 'url': 'https://operationsmanagement.tools/mcp'}],
            server_manifest['remotes'],
        )
        self.assertGreaterEqual(len(server_manifest['icons']), 3)
        for icon in server_manifest['icons']:
            self.assertTrue(icon['src'].startswith('https://operationsmanagement.tools/'))
            self.assertLessEqual(len(icon['src']), 255)

        # 3. Glama maintainer manifest glama.json
        glama_manifest = json.loads((ROOT / 'glama.json').read_text(encoding='utf-8'))
        self.assertEqual('https://glama.ai/mcp/schemas/server.json', glama_manifest['$schema'])
        self.assertEqual(['ansea09'], glama_manifest['maintainers'])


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
            self.assertIn('codex mcp add aom-handbook --url https://reader.example:8443/mcp', connect.text)
            self.assertNotIn(PUBLIC_MCP_URL, connect.text)
            self.assertIn('This Applied Operations Management Handbook (AOM) instance does not request', connect.text)

            intro = await web.get('/introduction')
            self.assertEqual(200, intro.status_code)
            self.assertIn('href="/unit/OM.C02?publication=AOM.Library&amp;snapshot=' + self.snapshot + '"', intro.text)
            self.assertIn('href="/unit/OM.P17?publication=AOM.Library&amp;snapshot=' + self.snapshot + '"', intro.text)
            self.assertIn('This Applied Operations Management Handbook instance has no accounts', intro.text)

        official = create_app(self.store, public=PublicHosting('https://operationsmanagement.tools'))
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=official),
            base_url='https://operationsmanagement.tools',
        ) as web:
            connect = await web.get('/connect')
            self.assertEqual(200, connect.status_code)
            self.assertIn('operationsmanagement.tools</strong> and its author', connect.text)
            self.assertIn('codex mcp add aom-handbook --url ' + PUBLIC_MCP_URL, connect.text)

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
            # Home 5-screen & brand contracts
            home = await web.get('/')
            self.assertEqual(200, home.status_code)
            self.assertIn('<h1>Applied Operations Management <em>Handbook</em></h1>', home.text)
            self.assertIn('<span class="brand-full" aria-hidden="true">Applied Operations Management Handbook</span>', home.text)
            self.assertIn('AOM Handbook', home.text)
            self.assertIn('Ordinary AI vs AI + AOM Handbook', home.text)
            self.assertIn('/connect?scenario=pm-2', home.text)
            self.assertIn('All Knowledge Work (5)', home.text)
            self.assertIn('data-count="5"', home.text)
            self.assertNotIn('no JavaScript required', home.text)
            self.assertIn('How the handbook covers your work', home.text)
            self.assertIn('id="shared-knowledge-work"', home.text)
            self.assertIn('id="software-operations"', home.text)
            self.assertIn('id="case-transaction"', home.text)
            self.assertNotIn('Two operating profiles', home.text)
            self.assertNotIn('Six operating profiles', home.text)
            self.assertIn('Library edition 0.34.1', home.text)

            # Catalog metadata & llms.txt
            ai_cat = await web.get('/.well-known/ai-catalog.json')
            self.assertEqual(200, ai_cat.status_code)
            card = ai_cat.json()['entries'][0]['data']
            self.assertEqual('tools.operationsmanagement/aom-handbook', card['name'])
            self.assertEqual('AOM Handbook', card['title'])
            llms = await web.get('/llms.txt')
            self.assertTrue(llms.text.startswith('# Applied Operations Management Handbook for Knowledge Workers (AOM)'))

            # Bare evergreen /catalogue serves 200 OK directly (no 303 <-> canonical redirect loop)
            cat = await web.get('/catalogue')
            self.assertEqual(200, cat.status_code)
            self.assertIn('<link rel="canonical" href="https://operationsmanagement.tools/catalogue">', cat.text)
            self.assertIn('For Managers &amp; Teams (51)', cat.text)
            self.assertIn('For AI Agents &amp; Integrators (4)', cat.text)
            self.assertIn('55 materials in this edition: 51 for managers &amp; teams and 4 for AI agents &amp; integrators.', cat.text)
            self.assertIn('51 practical methods, calculation models, and worked examples.', home.text)
            self.assertIn('placeholder="Search 51 materials…"', home.text)
            self.assertIn('>Handbook (51)</a>', home.text)
            self.assertIn('class="genre-jumps"', cat.text)
            for rubric_heading in (
                'Start Here — Worked Examples <span class="rubric-count">(4)</span>',
                'Action Patterns <span class="rubric-count">(22)</span>',
                'Calculation &amp; Cause Models <span class="rubric-count">(13)</span>',
                'Industry &amp; Domain Guides <span class="rubric-count">(10)</span>',
                'Trade-off Comparisons <span class="rubric-count">(2)</span>',
            ):
                self.assertIn(rubric_heading, cat.text)
            self.assertIn('When you need this:', cat.text)
            self.assertIn('What you get:', cat.text)

            # G-06 /connect?scenario=pm-1 & inclusive knowledge-work scope on /, /introduction, /about
            intro = await web.get('/introduction')
            self.assertEqual(200, intro.status_code)
            about = await web.get('/about')
            self.assertEqual(200, about.status_code)
            for kw_page in (home, intro, about):
                self.assertIn('researchers', kw_page.text)
                self.assertIn('research labs', kw_page.text)
            llms_full = await web.get('/llms-full.txt')
            self.assertEqual(200, llms_full.status_code)
            for llm_doc in (llms, llms_full):
                self.assertIn('researchers', llm_doc.text)
                self.assertIn('research labs', llm_doc.text)
            conn = await web.get('/connect?scenario=pm-1')
            self.assertEqual(200, conn.status_code)
            for page_res in (home, cat, intro, conn):
                self.assertNotIn('55 practical methods', page_res.text)
                self.assertNotIn('55 operational methods', page_res.text)
                self.assertNotIn('Search 55 methods', page_res.text)
            self.assertEqual(1, len(re.findall(r'<input id="server-address"', conn.text)))
            self.assertEqual(10, len(re.findall(r'<input class="tab-input" type="radio" name="mcp-client" id="client-[a-z0-9-]+"', conn.text)))
            self.assertIn('&quot;aom-handbook&quot;', conn.text)
            self.assertIn('claude mcp add --transport http aom-handbook ', conn.text)
            self.assertIn('gemini mcp add --transport http aom-handbook ', conn.text)
            self.assertIn('codex mcp add aom-handbook --url ', conn.text)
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

            # Home unified showcase: 7 tabs (Core + 5 IT roles + Back-Office & Cases) without second showcase
            self.assertIn('id="scenario-showcase-heading"', home.text)
            self.assertNotIn('id="industry-showcase-heading"', home.text)
            self.assertIn('name="scenario-role"', home.text)
            self.assertNotIn('name="scenario-industry"', home.text)
            self.assertEqual(1, home.text.count('id="scenario-showcase-heading"'))
            self.assertIn('id="role-back-office"', home.text)
            self.assertIn('Back-Office &amp; Cases (3)', home.text)
            self.assertIn('/connect?scenario=adm-1', home.text)
            self.assertIn('/connect?scenario=adm-3', home.text)

            # /software-operations isolation: 5 IT roles only, zero core or Back-Office groups/scenarios
            sw = await web.get('/software-operations?snapshot=' + self.snapshot)
            self.assertEqual(200, sw.status_code)
            for it_slug in ('it-pm', 'delivery-lead', 'tech-lead', 'product-ops', 'pmo'):
                self.assertIn(f'id="role-{it_slug}"', sw.text)
            for excluded_slug in ('core', 'back-office'):
                self.assertNotIn(f'id="role-{excluded_slug}"', sw.text)
            self.assertNotIn('/connect?scenario=adm-1', sw.text)
            self.assertNotIn('name="scenario-industry"', sw.text)

            # G-06 /unit/OM.P15 (practitioner)
            p12 = await web.get('/unit/OM.P15')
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
                self.assertIn('<meta name="robots" content="noindex, follow">', spec.text)
                self.assertNotIn('"@type": "TechArticle"', spec.text)
                self.assertNotIn('<link rel="canonical"', spec.text)


            # Audit regressions: single <h1> on practitioner units, active nav on /unit, open Working questions on /search
            self.assertEqual(1, len(re.findall(r'<h1\b[^>]*>.*?</h1>', p12.text, flags=re.S)))
            self.assertIn('aria-current="page">Handbook (51)</a>', p12.text)

            # 0.34.1 contracts: .prompt-cue on practitioner OM.P21 vs absent on agent_spec OM.G05, relation labels on OM.P14, C-1 stale 0.34.0 link
            p21 = await web.get('/unit/OM.P21')
            self.assertEqual(200, p21.status_code)
            self.assertIn('<dd class="prompt-cue"><code>Use AOM method OM.P21 on my case</code></dd>', p21.text)
            g05 = await web.get('/unit/OM.G05')
            self.assertEqual(200, g05.status_code)
            self.assertIn('Using AOM Handbook', g05.text)
            self.assertNotIn('class="prompt-cue"', g05.text)
            p14 = await web.get('/unit/OM.P14')
            self.assertEqual(200, p14.status_code)
            self.assertIn('<dl class="relations-list">', p14.text)
            self.assertIn('Result passed forward:', p14.text)
            self.assertIn('Required result:', p14.text)
            self.assertNotIn('Needed result:', p14.text)
            from unittest.mock import patch
            outgoing_0340 = 'b097f99d422e8d2b7e6358400c932de0c5789528ce38b859b06de5cef99772a9'
            with (
                patch('aom.archives.release_policy.managed', return_value=True),
                patch(
                    'aom.archives.release_policy.decision',
                    return_value={'serve': True, 'discover': True, 'activate': True},
                ),
            ):
                stale_0340 = await web.get(
                    '/unit/OM.G05?publication=AOM.Library&snapshot=' + outgoing_0340
                )
            self.assertEqual(409, stale_0340.status_code)
            self.assertIn('Open the cited edition', stale_0340.text)
            self.assertIn('1d7ad1b374cfaeafd2ace861e433c1294de3a78b', stale_0340.text)

            stuck = await web.get('/search?q=stuck+handoff')
            self.assertEqual(200, stuck.status_code)
            self.assertNotIn('No material matched this situation under the current filters.', stuck.text)
            self.assertNotIn('<summary>Working questions and other choices</summary>', stuck.text)
            self.assertIn('Reconcile Handoffs and Recover Orphaned Work (OM.P15)', stuck.text)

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
            self.assertIn('<link rel="canonical" href="https://operationsmanagement.tools/unit/OM.P15">', p12.text)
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
            self.assertIn('<loc>https://operationsmanagement.tools/unit/OM.P15</loc>', sitemap_resp.text)
            self.assertIn('<loc>https://operationsmanagement.tools/connect?scenario=pm-1</loc>', sitemap_resp.text)
            for spec_id in ('OM.G04', 'OM.G05', 'OM.G08', 'OM.G17'):
                self.assertNotIn(f'<loc>https://operationsmanagement.tools/unit/{spec_id}</loc>', sitemap_resp.text)
            self.assertNotIn('snapshot=', sitemap_resp.text)

            og_img_resp = await web.get('/assets/og-card.png')
            self.assertEqual(200, og_img_resp.status_code)
            self.assertEqual('image/png', og_img_resp.headers['content-type'])

            # /software-operations & /search spacing wrappers
            self.assertIn('<section class="home-section"><h2>Software guides</h2>', sw.text)
            self.assertIn('<p><a href="/unit/OM.G09', sw.text)
            paged = await web.get('/search?q=work&limit=3')
            self.assertEqual(200, paged.status_code)
            self.assertIn('<p class="search-pagination"><a href="/search?', paged.text)
            self.assertNotIn('</article><p><a href="/unit/', paged.text)

            # G-06 /privacy (official, wrapped in .info-page.privacy-page)
            priv = await web.get('/privacy')
            self.assertEqual(200, priv.status_code)
            self.assertIn('<article class="info-page privacy-page">', priv.text)
            self.assertIn('<h1>Privacy Guarantee — No Personal Data Processing</h1>', priv.text)
            for node in ('AOM Application Server', 'Hosting &amp; TLS Edge', 'Google Fonts CDN',
                         'Your AI Client &amp; LLM Provider'):
                self.assertIn(node, priv.text)

    async def test_sep2127_server_cards_cors_etag_and_llms_full_discovery(self):
        import json
        import aom
        from aom.editorial import EDITORIAL_GUIDANCE, EDITORIAL_GUIDANCE_BRIEF
        from aom.mcp_adapter import TOOL_TITLES

        app = create_app(self.store, public=PublicHosting('https://operationsmanagement.tools'))
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=app),
            base_url='https://operationsmanagement.tools',
        ) as web:
            # 1. AI Catalog v1.0 + SEP-2127 Server Cards (/mcp/server-card & /.well-known/mcp/server-card.json)
            cat_res = await web.get('/.well-known/ai-catalog.json', headers={'Origin': 'https://claude.ai'})
            self.assertEqual(200, cat_res.status_code)
            self.assertEqual('*', cat_res.headers.get('access-control-allow-origin'))
            self.assertEqual('public, max-age=3600', cat_res.headers.get('cache-control'))
            self.assertTrue(cat_res.headers.get('etag'))
            cat_json = cat_res.json()
            self.assertEqual('1.0', cat_json['specVersion'])
            entry = cat_json['entries'][0]
            self.assertEqual('urn:air:operationsmanagement.tools:mcp:aom-handbook', entry['identifier'])
            self.assertEqual('application/mcp-server-card+json', entry['type'])

            catalog_cached = await web.get(
                '/.well-known/ai-catalog.json',
                headers={'If-None-Match': cat_res.headers['etag'], 'Origin': 'https://claude.ai'},
            )
            self.assertEqual(304, catalog_cached.status_code)
            self.assertEqual(b'', catalog_cached.content)

            registry = json.loads((ROOT / 'server.json').read_text(encoding='utf-8'))
            for key in ('name', 'title', 'version', 'description', 'websiteUrl', 'repository', 'remotes'):
                self.assertEqual(registry[key], entry['data'][key], key)

            for card_path in ('/mcp/server-card', '/.well-known/mcp/server-card.json'):
                with self.subTest(card_path=card_path):
                    opt = await web.options(card_path, headers={'Origin': 'https://claude.ai'})
                    self.assertEqual(204, opt.status_code)
                    self.assertEqual('*', opt.headers.get('access-control-allow-origin'))

                    card_res = await web.get(card_path, headers={'Origin': 'https://claude.ai'})
                    self.assertEqual(200, card_res.status_code)
                    self.assertIn('application/mcp-server-card+json', card_res.headers['content-type'])
                    self.assertEqual('*', card_res.headers.get('access-control-allow-origin'))
                    self.assertEqual('public, max-age=3600', card_res.headers.get('cache-control'))
                    etag = card_res.headers.get('etag')
                    self.assertTrue(etag)
                    card_body = card_res.json()
                    self.assertEqual(entry['data'], card_body)
                    self.assertEqual(aom.__version__, card_body['version'])
                    self.assertLessEqual(len(card_body['description']), 100)
                    self.assertEqual('https://operationsmanagement.tools/', card_body['websiteUrl'])
                    self.assertEqual('https://github.com/ansea09/ai-operations-manager', card_body['repository']['url'])

                    # ETag 304 Not Modified revalidation
                    not_mod = await web.get(card_path, headers={'If-None-Match': etag, 'Origin': 'https://claude.ai'})
                    self.assertEqual(304, not_mod.status_code)
                    self.assertEqual(b'', not_mod.content)

            # Cross-origin protection on /mcp itself MUST remain enforced (403)
            mcp_cross = await web.options('/mcp', headers={'Origin': 'https://claude.ai'})
            self.assertEqual(403, mcp_cross.status_code)

            # 2. Rich /llms.txt and /llms-full.txt
            llms = await web.get('/llms.txt')
            llms_full = await web.get('/llms-full.txt')
            self.assertEqual(200, llms.status_code)
            self.assertEqual(200, llms_full.status_code)
            for doc_res in (llms, llms_full):
                self.assertIsNone(re.search(r'[\u0400-\u04FF]', doc_res.text))
                for forbidden in (EDITORIAL_GUIDANCE, EDITORIAL_GUIDANCE_BRIEF):
                    self.assertNotIn(forbidden, doc_res.text)
                for tool_name, tool_title in TOOL_TITLES.items():
                    self.assertIn(tool_name, doc_res.text)
                    self.assertIn(tool_title, doc_res.text)
            self.assertIn('https://operationsmanagement.tools/mcp/server-card', llms.text)
            self.assertIn('https://operationsmanagement.tools/llms-full.txt', llms.text)
            self.assertIn('## 2. Guided Operational Scenarios (23 MCP Prompts)', llms_full.text)
            self.assertIn('## 3. Practitioner Handbook Chapters (51 Materials)', llms_full.text)
            self.assertIn('https://operationsmanagement.tools/unit/OM.P15', llms_full.text)
            self.assertIn('https://operationsmanagement.tools/connect?scenario=plan-sprint', llms_full.text)

        # 3. Self-hosted origin isolation on server-card & /llms-full.txt
        self_hosted = create_app(self.store, public=PublicHosting('https://reader.example:8443'))
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=self_hosted),
            base_url='https://reader.example:8443',
        ) as sh_web:
            sh_cat = (await sh_web.get('/.well-known/ai-catalog.json')).json()
            self.assertEqual('urn:air:reader.example:mcp:aom-handbook', sh_cat['entries'][0]['identifier'])
            sh_card = (await sh_web.get('/mcp/server-card')).json()
            self.assertEqual('https://reader.example:8443/mcp', sh_card['remotes'][0]['url'])
            self.assertNotIn('repository', sh_card)
            self.assertNotIn('operationsmanagement.tools', json.dumps(sh_card))
            sh_full = (await sh_web.get('/llms-full.txt')).text
            self.assertIn('https://reader.example:8443/mcp', sh_full)
            self.assertNotIn('https://operationsmanagement.tools', sh_full)


if __name__ == '__main__':
    unittest.main()
