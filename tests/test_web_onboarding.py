"""Tests for S-1 visual system, privacy note, and MCP onboarding presentation."""
from pathlib import Path
import re
import unittest

from aom.web import (
    CLIENT_GUIDES,
    PRIVACY_PROMPT_GUARD,
    SCENARIOS,
    about_library,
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

    def test_layout_includes_theme_color_meta_without_s2_external_links(self):
        html = layout('Title', '<p>Body</p>', 'a' * 64, public=True, section='home')
        self.assertIn('<meta name="theme-color" content="#f7f4eb" media="(prefers-color-scheme: light)">', html)
        self.assertIn('<meta name="theme-color" content="#0f1724" media="(prefers-color-scheme: dark)">', html)
        self.assertIn('<link rel="icon" type="image/svg+xml" href="/assets/mark.svg">', html)
        self.assertIn('<link rel="stylesheet" href="/assets/library.css">', html)
        self.assertNotIn('rel="preconnect"', html)
        self.assertNotIn('.png', html)
        self.assertNotIn('.webp', html)
        self.assertNotIn('connect.js', html)

        connect_html = layout('Connect', '<p>Body</p>', 'a' * 64, public=True, section='connect')
        self.assertIn('<script src="/assets/connect.js" defer></script>', connect_html)

    def test_first_question_renders_privacy_note_six_clients_prompt_modes_and_contrast(self):
        choices = list(SCENARIOS)
        for key in choices:
            with self.subTest(scenario=key):
                html = first_question(key, choices, '<a href="/unit/OM.C02">See the worked example</a>')
                self.assertIn('class="privacy-note"', html)
                self.assertIn('No personal data processing', html)
                self.assertIn('access_log=False', html)
                self.assertIn('Ordinary AI vs AI + AOM', html)
                self.assertIn('OM.C02', html)
                self.assertIn('OM.P12', html)
                self.assertIn('My case template', html)
                self.assertIn('60-second demo', html)
                self.assertIn('id="prompt-mode-my-case"', html)
                self.assertIn('id="prompt-mode-demo"', html)
                self.assertIn('id="copy-question"', html)
                self.assertIn('id="copy-demo-question"', html)
                self.assertIn('data-copy-target="question-text"', html)
                self.assertIn('data-copy-target="demo-question-text"', html)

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
        self.assertNotIn('data-copy-target=', intro)
        for slug, name, *_ in CLIENT_GUIDES:
            self.assertIn(f'id="client-{slug}"', intro)
            self.assertIn(name, intro)

        about = about_library('Contact the author')
        self.assertIn('class="privacy-note"', about)
        self.assertIn('No personal data processing', about)

    def test_visual_assets_match_s1_csp_and_theme_contracts(self):
        svg = (ASSETS / 'mark.svg').read_text(encoding='utf-8')
        self.assertIn('prefers-color-scheme: dark', svg)
        self.assertIn('#f7f4eb', svg)
        self.assertIn('#0f1724', svg)
        self.assertIn('#c85d32', svg)

        css = (ASSETS / 'library.css').read_text(encoding='utf-8')
        self.assertIn('prefers-color-scheme: dark', css)
        self.assertIn('#f7f4eb', css)
        self.assertIn('#0f1724', css)
        self.assertIn('#0e2444', css)
        self.assertIn('#164aa0', css)
        self.assertIn('#c85d32', css)
        self.assertIn('.book-art', css)
        self.assertIn('.privacy-note', css)
        self.assertIn('.contrast-grid', css)
        self.assertIn('url("/assets/mark.svg")', css)
        self.assertNotIn('mark-light.svg', css)
        self.assertNotIn('mark-dark.svg', css)
        # No active external CSS @import in S-1 while style-src is 'self'.
        uncommented = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
        self.assertNotIn('@import', uncommented)

        js = (ASSETS / 'connect.js').read_text(encoding='utf-8')
        self.assertIn('data-copy-target', js)
        self.assertIn('data-copy-status', js)
        self.assertIn('if (!button || !target) return', js)
        self.assertIn('copy-address', js)
        self.assertIn('copy-question', js)

    def test_privacy_doc_opens_with_no_personal_data_processing(self):
        doc = (ROOT / 'docs/privacy.md').read_text(encoding='utf-8')
        self.assertIn('<h2>No personal data processing</h2>', doc)
        self.assertLess(doc.index('<h2>No personal data processing</h2>'), doc.index('<h2>What you send</h2>'))
        self.assertIn('access_log=False', doc)
        self.assertIn('Render hosts the public library', doc)
        self.assertIn('public GitHub issues', doc)
        self.assertIn('mailto:', doc)
        self.assertIn('Do not send personal data', doc)


if __name__ == '__main__':
    unittest.main()
