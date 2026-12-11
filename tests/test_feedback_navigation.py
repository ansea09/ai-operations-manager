"""Check contact discovery, truthful availability and user-controlled submission."""
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from aom.admission import record_disposition
from aom.build import build
from aom.feedback_routes import FeedbackRoutes
from aom.store import activate

try:
    import httpx2
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client
except ImportError:
    httpx2 = None

from aom.hosting import PublicHosting
from aom.server import create_app

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://operationsmanagement.tools'
ALIAS = 'https://ai-operations-manager-e6nn.onrender.com'
FORK = 'https://library.example'
MAILBOX = 'ask+ops@example.org'


class PageLinks(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.forms = []
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        fields = dict(attributes)
        if tag == 'a' and 'href' in fields:
            self.links.append(fields['href'])
        if tag == 'form':
            self.forms.append(fields)


class ConfigurationTests(unittest.TestCase):
    def test_invalid_addresses_keep_only_public_questions_on_official_instance(self):
        for email in ['help@example.org?subject=case', 'help@example.org,other@example.org',
                      'help%0Abcc@example.org', 'x..y@example.org', 'staff@example.org\nBcc: other@example.org']:
            with self.subTest(email=email), patch.dict(os.environ, {'AOM_FEEDBACK_EMAIL': email}, clear=True):
                with self.assertLogs(level='WARNING'):
                    routes = FeedbackRoutes.from_environment(official=True)
                self.assertEqual('', routes.email)
                self.assertIn('GitHub', routes.guidance(ORIGIN))
                self.assertNotIn('14 calendar days', routes.guidance(ORIGIN))
                self.assertNotIn(email, routes.guidance(ORIGIN))

    def test_unconfigured_forks_never_route_questions_to_the_library_author(self):
        with patch.dict(os.environ, {}, clear=True):
            routes = FeedbackRoutes.from_environment(official=False)
            self.assertFalse(routes.enabled)
            self.assertEqual('', routes.guidance(FORK))
        with patch.dict(os.environ, {'AOM_FEEDBACK_EMAIL': MAILBOX}, clear=True):
            self.assertFalse(FeedbackRoutes.from_environment(official=False).enabled)
        with patch.dict(os.environ, {'AOM_FEEDBACK_RECIPIENT': 'Example operator',
                                     'AOM_FEEDBACK_EMAIL': MAILBOX, 'AOM_FEEDBACK_PUBLIC_REPO': 'owner/..'}, clear=True):
            with self.assertLogs(level='WARNING'):
                routes = FeedbackRoutes.from_environment(official=False)
            self.assertEqual('', routes.repo)
            self.assertEqual('Ask the operator', routes.contact_label)
            self.assertIn(FORK + '/feedback', routes.guidance(FORK))
            self.assertNotIn('GitHub', routes.guidance(FORK))
            self.assertNotIn('14 calendar days', routes.guidance(FORK))
        with patch.dict(os.environ, {'AOM_FEEDBACK_RECIPIENT': 'Example operator', 'AOM_FEEDBACK_EMAIL': MAILBOX,
                                     'AOM_FEEDBACK_14_DAY_REPLY': '1'}, clear=True):
            routes = FeedbackRoutes.from_environment(official=False)
            self.assertIn('14 calendar days', routes.guidance(FORK))


@unittest.skipUnless(httpx2, 'Install serving dependencies for the contact HTTP and MCP tests.')
class ContactTests(unittest.IsolatedAsyncioTestCase):
    async def test_material_question_carries_only_the_public_unit_id_to_the_contact_page(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'AOM_FEEDBACK_EMAIL': MAILBOX}, clear=True):
            store = Path(tmp) / 'store'
            snapshot = build(ROOT, Path('selections/public.json'), store)['snapshot']
            activate(store, snapshot, None)
            app = create_app(store, public=PublicHosting(ORIGIN, burst=1000, rate_per_second=1000))
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN) as web:
                for section, kind in (('OM.C02', 'case'), ('OM.C02:answer-the-hour-5-question', 'case'),
                                      ('OM.M05', 'model'), ('OM.G09', 'guide'), ('OM.P15', 'method'), ('OM.P11', 'method'),
                                      ('OM.T01', 'trade-off')):
                    with self.subTest(section=section):
                        uid = section.split(':')[0]
                        material = await web.get('/unit/' + section, params={'publication': 'AOM.Library', 'snapshot': snapshot})
                        self.assertEqual(200, material.status_code)
                        self.assertIn(f'href="/feedback?material={uid}">Ask about this {kind}</a>', material.text)
                context = await web.get('/feedback?material=OM.C02&q=private-case-marker')
                self.assertEqual(200, context.status_code)
                self.assertIn('Your question is about the case', context.text)
                self.assertIn('Reconstructing a Flow from Events', context.text)
                self.assertIn('Mention the public AOM case OM.C02.', context.text)
                self.assertIn('enter <code>OM.C02</code> in the optional material field', context.text)
                links = PageLinks(context.text).links
                self.assertIn('mailto:' + MAILBOX, links)
                self.assertTrue(all('OM.C02' not in url for url in links if url.startswith(('https://github.com/', 'mailto:'))))
                self.assertNotIn('private-case-marker', context.text)
                for query in ('material=OM.Z999', 'material=OM.P98', 'material=OM.C02%3Aanswer-the-hour-5-question',
                              'material=OM.C02&material=OM.M05', 'material=private-case-marker'):
                    with self.subTest(query=query):
                        generic = await web.get('/feedback?' + query)
                        self.assertEqual(200, generic.status_code)
                        self.assertNotIn('Your question is about the', generic.text)
                        self.assertNotIn('private-case-marker', generic.text)
                record_disposition(store, snapshot, 'withdrawn_from_discovery', reason='Test discovery',
                                   decision_ref='test', expected_revision=0)
                generic = await web.get('/feedback?material=OM.C02')
                self.assertNotIn('OM.C02', generic.text)
                self.assertIn('mailto:' + MAILBOX, PageLinks(generic.text).links)

    async def test_free_email_can_be_read_without_the_corpus_and_opens_a_blank_draft(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'AOM_FEEDBACK_EMAIL': MAILBOX}, clear=True):
            app = create_app(Path(tmp), public=PublicHosting(ORIGIN))
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN) as web:
                response = await web.get('/feedback?q=private-case-marker')
                self.assertEqual(200, response.status_code)
                self.assertEqual('no-referrer', response.headers['Referrer-Policy'])
                self.assertNotIn('X-AOM-Snapshot', response.headers)
                self.assertNotIn('private-case-marker', response.text)
                page = PageLinks(response.text)
                self.assertEqual(['mailto:' + MAILBOX], [url for url in page.links if url.startswith('mailto:')])
                self.assertFalse(page.forms)
                main = response.text.split('<main ', 1)[1].split('</main>', 1)[0]
                self.assertIn('id="private"', main)
                self.assertIn('within 14 calendar days of receiving your email', main)
                self.assertIn('copy the address', main)
                self.assertIn('your sending address', main)
                self.assertIn('review it and send it', main)
                self.assertIn('requires your approval of the text', main)
                self.assertLess(main.index('Draft the email with your AI assistant'), main.index('mailto:'))
                self.assertIn('one question', main)
                github = 'https://github.com/ansea09/ai-operations-manager/issues/new?template='
                self.assertIn(github + 'question.yml', page.links)
                self.assertIn(github + 'outcome.yml', page.links)
                self.assertEqual(405, (await web.post('/feedback', content=b'case')).status_code)

    async def test_missing_email_never_offers_a_private_channel_or_response_time(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            for origin in (ORIGIN, FORK):
                with self.subTest(origin=origin):
                    app = create_app(Path(tmp), public=PublicHosting(origin))
                    async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=origin) as web:
                        response = await web.get('/feedback')
                        self.assertEqual(200, response.status_code)
                        self.assertNotIn('mailto:', response.text)
                        self.assertNotIn('14 calendar days', response.text)
                        self.assertEqual(origin == ORIGIN, 'Private email is unavailable' in response.text)
                        self.assertEqual(origin == ORIGIN, 'question.yml' in response.text)
                        self.assertEqual(origin == ORIGIN, '/feedback' in (await web.get('/llms.txt')).text)

    async def test_discover_from_real_mcp_session_and_method_without_a_local_skill(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'AOM_FEEDBACK_EMAIL': MAILBOX}, clear=True):
            store = Path(tmp) / 'store'
            snapshot = build(ROOT, Path('selections/public.json'), store)['snapshot']
            activate(store, snapshot, None)
            app = create_app(store, public=PublicHosting(ORIGIN, additional_origins=(ALIAS,),
                                                         burst=1000, rate_per_second=1000))
            async with app.router.lifespan_context(app):
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ALIAS) as web:
                    async with streamable_http_client(ALIAS + '/mcp', http_client=web) as (read, write):
                        async with ClientSession(read, write) as client:
                            init = await client.initialize()
                            for fragment in (ORIGIN + '/feedback', MAILBOX, '14 calendar days', 'in the user’s language',
                                             'review and send the message themselves'):
                                self.assertIn(fragment, init.instructions)
                            tools = (await client.list_tools()).tools
                            self.assertEqual(8, len(tools))
                            self.assertTrue(all(tool.annotations.read_only_hint for tool in tools))
                            status = await client.call_tool('get_corpus_status', {})
                            self.assertIsNone(status.structured_content)
                            self.assertEqual(1, len(status.content))
                            status_body = json.loads(status.content[0].text)
                            self.assertEqual('ok', status_body['status'])
                            self.assertNotIn('/feedback', json.dumps(status_body['data']))
                            self.assertIn(ORIGIN + '/feedback', status_body['client_guidance'])
                            self.assertIn(MAILBOX, status_body['client_guidance'])
                            guide = await client.call_tool('read_section', {
                                'publication': 'AOM.Library', 'section': 'OM.G05', 'expected_snapshot': snapshot})
                            self.assertIsNone(guide.structured_content)
                            guide_body = json.loads(guide.content[0].text)
                            self.assertEqual('ok', guide_body['status'])
                            self.assertTrue(guide_body['data']['complete'])
                            self.assertIn('OM.G05:ask-the-author', guide_body['data']['text'])
                    for path in ('/', '/about', '/unit/OM.P16'):
                        params = {'publication': 'AOM.Library', 'snapshot': snapshot} if path.startswith('/unit/') else {}
                        response = await web.get(path, params=params)
                        self.assertEqual(200, response.status_code)
                        self.assertIn('/feedback', PageLinks(response.text).links)


if __name__ == '__main__':
    unittest.main()
