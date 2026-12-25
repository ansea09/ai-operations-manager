"""Reader routes expose one canonical corpus through useful, safe navigation."""
from copy import deepcopy
from html import escape
from html.parser import HTMLParser
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from aom.build import build
from aom.diagnostic import parse_routes
from aom.hosting import PublicHosting
from aom.navigation import select_text
from aom.store import activate

ROOT = Path(__file__).resolve().parents[1]
SDK = importlib.util.find_spec('mcp') is not None and importlib.util.find_spec('httpx2') is not None
if SDK:
    import httpx2
    from aom.server import create_app


class ReaderHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.card_ids = []
        self.canonical = []
        self.in_canonical = False
        self.tags = []
        self.labels = []
        self.in_link = False
        self.action = None
        self.in_summary = False
        self.actions = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        if tag == 'details' and attrs.get('id') in ('share-material', 'cite-edition'):
            self.action = {'label': '', 'links': [], 'text': ''}
            self.actions[attrs['id']] = self.action
        if tag == 'summary':
            self.in_summary = True
        if tag == 'a' and 'href' in attrs:
            self.links.append(attrs['href'])
            self.labels.append('')
            self.in_link = True
            if self.action is not None:
                self.action['links'].append(attrs['href'])
        if tag == 'article' and 'data-unit' in attrs:
            self.card_ids.append(attrs['data-unit'])
        if tag == 'pre' and attrs.get('id') == 'canonical-text':
            self.in_canonical = True

    def handle_endtag(self, tag):
        if tag == 'details':
            self.action = None
        if tag == 'summary':
            self.in_summary = False
        if tag == 'pre':
            self.in_canonical = False
        if tag == 'a':
            self.in_link = False

    def handle_data(self, data):
        if self.action is not None:
            self.action['text'] += data
            if self.in_summary:
                self.action['label'] += data
        if self.in_canonical:
            self.canonical.append(data)
        if self.in_link:
            self.labels[-1] += data

    def href_for(self, label):
        href, = [url for text, url in zip(self.labels, self.links, strict=True) if text == label]
        return href


@unittest.skipUnless(SDK, 'Install serving dependencies for reader routes.')
class InformationHostingTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = Path(self.temp.name) / 'store'
        self.snapshot = build(ROOT, Path('selections/public.json'), self.store)['snapshot']
        activate(self.store, self.snapshot, None)
        self.settings = PublicHosting('https://reader.example', burst=1000, rate_per_second=1000)
        self.app = create_app(self.store, public=self.settings)
        self.selection = json.loads((ROOT / 'selections/public.json').read_text())
        self.units = {unit['metadata']['id']: unit for unit in self.selection['units']}

    def web(self):
        return httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app), base_url=self.settings.origin)

    def params(self, **extra):
        return {'publication': 'AOM.Library', 'snapshot': self.snapshot, **extra}

    def html(self, response):
        self.assertEqual(200, response.status_code, response.text)
        self.assertEqual(self.snapshot, response.headers['X-AOM-Snapshot'])
        parser = ReaderHTML()
        parser.feed(response.text)
        return parser

    def source(self, uid):
        return (ROOT / self.units[uid]['path']).read_text()

    def share_and_cite(self, page, origin=None):
        links = []
        for key, label in [('share-material', 'Share current material'), ('cite-edition', 'Cite this edition')]:
            action = page.actions[key]
            self.assertEqual(label, action['label'])
            link, = action['links']
            self.assertEqual(link, page.href_for(link))
            address = urlsplit(link)
            self.assertEqual(origin or self.settings.origin, f'{address.scheme}://{address.netloc}')
            links.append(link)
        return links

    async def test_home_offers_all_entry_guides_and_real_topic_facets(self):
        async with self.web() as web:
            response = await web.get('/')
            page = self.html(response)
            catalogue_response = await web.get('/publication/AOM.Library', params=self.params())
            catalogue_page = self.html(catalogue_response)
        for role in ('it pms', 'delivery leads', 'tech leads', 'researchers'):
            self.assertIn(role, response.text.lower())
        for uid in ('OM.C02', 'OM.P15', 'OM.G06', 'OM.G07'):
            self.assertTrue(any(urlsplit(url).path == '/unit/' + uid for url in page.links), uid)
        for uid in ('OM.G04', 'OM.G05', 'OM.G06', 'OM.G07', 'OM.G08'):
            self.assertTrue(any(urlsplit(url).path == '/unit/' + uid for url in catalogue_page.links), uid)
        for topic in ('work-requests', 'flow-capacity', 'commitments-forecasting',
                      'handoffs-acceptance', 'practice-capability', 'service-portfolio', 'library-use'):
            self.assertTrue(any(parse_qs(urlsplit(url).query).get('topic') == [topic] for url in catalogue_page.links), topic)
        self.assertIn('name="kind"', catalogue_response.text)
        self.assertIn('name="topic"', catalogue_response.text)
        self.assertNotRegex(response.text.lower(), r'\b(?:preview|draft\s+(?:edition|library|release|version|site))\b')
        self.assertIn('Software &amp; Product Operations', response.text)
        self.assertIn('Shared Knowledge-Work Methods', response.text)
        self.assertNotIn('<option value="software-operations"', catalogue_response.text)
        self.assertIn('Filter counts cover the full publication', catalogue_response.text)
        async with self.web() as web:
            g06_page = self.html(await web.get('/unit/OM.G06', params=self.params()))
            g04_page = self.html(await web.get('/unit/OM.G04', params=self.params()))
        route = next(url for url in g06_page.links if urlsplit(url).path == '/unit/OM.G09:choose-the-method')
        self.assertEqual([self.snapshot], parse_qs(urlsplit(route).query)['snapshot'])
        self.assertFalse(any(urlsplit(url).path == '/unit/OM.G04:operating-questions' for url in g06_page.links))
        agent_route = next(url for url in g04_page.links if urlsplit(url).path == '/unit/OM.G04:operating-questions')
        self.assertEqual([self.snapshot], parse_qs(urlsplit(agent_route).query)['snapshot'])

    async def test_home_software_card_ends_with_full_guide_link_and_opens_profile(self):
        async with self.web() as web:
            home = await web.get('/')
            self.html(home)
            _, software_card = home.text.split('<article class="handbook-card" id="software-operations">', 1)
            software_card = software_card.split('</article>', 1)[0]
            description = (
                'Dedicated profile for IT PMs, Delivery Leads, Tech Leads, Product Ops, and PMO: customer commitments, '
                'product investments, architecture transitions, and five-metric DORA telemetry.'
            )
            cta_label = 'Open Software Operations →'
            guide_label = 'Read the complete Software Operations guide'
            self.assertIn('<p>' + description + '</p>', software_card)
            self.assertTrue(software_card.endswith(cta_label + '</a></p>'))
            self.assertIn('OM.G09', software_card)
            card = ReaderHTML()
            card.feed(software_card)
            self.assertEqual(['Software & Product Operations', cta_label], card.labels)
            overview, cta_href = card.links
            self.assertEqual(overview, cta_href)
            self.assertEqual('/software-operations', urlsplit(overview).path)
            self.assertEqual([self.snapshot], parse_qs(urlsplit(overview).query)['snapshot'])
            profile = self.html(await web.get(overview))
            guide = profile.href_for(guide_label)
            self.assertEqual('/unit/OM.G09', urlsplit(guide).path)
            self.assertEqual([self.snapshot], parse_qs(urlsplit(guide).query)['snapshot'])
            self.assertEqual(self.source('OM.G09'), ''.join(self.html(await web.get(guide)).canonical))
            for uid, question in [('OM.G13', 'What can we promise this customer?'),
                                  ('OM.G14', 'Should we invest in a change for this customer group?'),
                                  ('OM.G18', 'How should we use flow and DORA metrics?')]:
                title = self.units[uid]['metadata']['title']
                self.assertIn(question, self.source('OM.G09'))
                url = profile.href_for(question + ' ' + title)
                self.assertEqual('/unit/' + uid, urlsplit(url).path)
                self.assertEqual([self.snapshot], parse_qs(urlsplit(url).query)['snapshot'])
                self.assertEqual(self.source(uid), ''.join(self.html(await web.get(url)).canonical))

    async def test_home_card_opens_the_introduction_and_its_reading_and_connection_links(self):
        async with self.web() as web:
            response = await web.get('/')
            home = self.html(response)
            (label, link), = [(label, url) for label, url in zip(home.labels, home.links, strict=True)
                              if urlsplit(url).path == '/introduction']
            title = 'New here?'
            self.assertIn(title, label)
            self.assertTrue(label.split(title, 1)[1].strip(), 'Include the summary in the clickable link.')
            landmarks = ('Applied Operations Management <em>Handbook</em>', 'Ordinary AI vs AI + AOM Handbook',
                         'Start with a working scenario', 'How the handbook covers your work')
            positions = [response.text.index(landmark) for landmark in landmarks]
            self.assertEqual(sorted(positions), positions)

            guide = await web.get(link)
            introduction = self.html(guide)
            for text in ('How to Use the Handbook', 'Two ways to work with it',
                         'Five material types at a glance', 'Three places to start'):
                self.assertNotIn(text, response.text)
                self.assertIn(text, guide.text)
            catalogue = await web.get(introduction.href_for('Browse the handbook →'), follow_redirects=True)
            self.assertEqual('/publication/AOM.Library', catalogue.url.path)
            self.assertEqual(self.snapshot, catalogue.url.params['snapshot'])
            self.assertEqual(set(self.units), set(self.html(catalogue).card_ids))

            connect_urls = {url for text, url in zip(introduction.labels, introduction.links, strict=True)
                            if text == 'Connect your AI →'}
            self.assertEqual({'/connect'}, connect_urls)
            connect = await web.get('/connect')
            self.assertEqual('/connect', connect.url.path)
            self.assertEqual(200, connect.status_code)
            self.assertIn('Connect your MCP client', connect.text)
            self.assertIn(self.settings.origin + '/mcp', connect.text)
            connection = self.html(connect)
            self.assertEqual('#first-question', connection.href_for('Try a working question'))
            self.assertIn('using the Applied Operations Management Handbook (AOM).', connect.text)
            self.assertIn('AOM method route: scenario=diagnose-case', connect.text)
            self.assertNotIn('Read OM.G04:start-observation', connect.text)
            self.assertNotIn('average completion time for closed requests', connect.text)
            reply = await web.get(connection.href_for("Answer 'when will this be ready?' without fake dates"))
            self.assertIn('average completion time for closed requests', reply.text)
            self.assertIn('when their open request will be ready', reply.text)
            self.assertIn('What can I tell them now, and what should I check first?', reply.text)
            self.assertEqual(introduction.href_for('Read a worked example (OM.C02) →'),
                             self.html(reply).href_for('See the worked example'))

            case = await web.get(introduction.href_for('Read a worked example (OM.C02) →'))
            self.assertEqual('/unit/OM.C02', case.url.path)
            self.assertEqual(self.snapshot, case.url.params['snapshot'])
            self.assertEqual(self.source('OM.C02'), ''.join(self.html(case).canonical))

    async def test_introduction_offers_assistant_scenarios_after_the_definition(self):
        async with self.web() as web:
            response = await web.get('/introduction')
            introduction = self.html(response)
            landmarks = (
                'is an open library of practical operations methods',
                'Two ways to work with it',
                'Five material types at a glance',
                'Three places to start',
            )
            positions = [response.text.index(item) for item in landmarks]
            self.assertEqual(sorted(positions), positions)
            self.assertIn('/connect', introduction.links)
            for uid in ('OM.P17', 'OM.P02', 'OM.C02'):
                self.assertTrue(any(urlsplit(url).path == '/unit/' + uid for url in introduction.links))

    async def test_scenario_action_and_header_keep_the_task_through_connection(self):
        actions = {
            'plan-work': ('Start a plan with my assistant', 'usable day plan'),
            'answer-in-progress': ('Prepare a reply with my assistant', 'Leave the message unsent'),
            'prepare-case-review': ('Prepare a case review with my assistant', 'one-page meeting brief'),
        }
        async with self.web() as web:
            direct = self.html(await web.get('/connect'))
            choices = [link for link in direct.links if urlsplit(link).path == '/connect' and '?' in link]
            self.assertEqual(23, len(choices))
            self.assertIn('/connect?scenario=plan-day#first-question', choices)
            self.assertIn('/connect?scenario=answer-in-progress#first-question', choices)
            self.assertIn('/connect?scenario=prep-meeting#first-question', choices)
            for key, (action, product) in actions.items():
                with self.subTest(key=key):
                    path = '/unit/OM.G05:' + key + '?publication=AOM.Library&snapshot=' + self.snapshot
                    section = self.html(await web.get(path + '&private=PRIVATE_MARKER'))
                    target = section.href_for(action)
                    self.assertEqual('/connect?scenario=' + key, target)
                    self.assertEqual(target, section.href_for('Connect your AI →'))
                    response = await web.get(target)
                    reader = self.html(response)
                    self.assertIn('id="server-address" readonly value="' + self.settings.origin + '/mcp"', response.text)
                    self.assertEqual('#first-question', reader.href_for('Return to your prompt'))
                    prompt, = re.findall(r'<pre id="question-text"[^>]*>([^<]+)</pre>', response.text)
                    self.assertIn(product, prompt)
                    self.assertIn('only general terms', prompt)
                    self.assertNotIn('PRIVATE_MARKER', response.text)
                    self.assertIn('Copy prompt</button>', response.text)
                    self.assertIn('<noscript>', response.text)
                    self.assertEqual('no-referrer', response.headers['referrer-policy'])
            for path in ('/unit/OM.G05', '/unit/OM.G05:choose-a-scenario',
                         '/unit/OM.G05:plan-work?through=OM.G05:answer-in-progress'):
                self.assertEqual('/connect', self.html(await web.get(path)).href_for('Connect your AI →'))

    async def test_invalid_scenario_is_never_echoed_or_silently_replaced(self):
        async with self.web() as web:
            for query in ('scenario=', 'scenario=PRIVATE_MARKER', 'scenario=plan-work&scenario=answer-in-progress'):
                response = await web.get('/connect?' + query)
                self.assertEqual(400, response.status_code)
                self.assertNotIn('PRIVATE_MARKER', response.text)
                self.assertNotIn('id="question-text"', response.text)
                self.assertIn('href="/connect">Open the connection guide', response.text)

    async def test_home_card_and_introduction_work_for_an_edition_without_situations_or_case(self):
        subset = build(ROOT / 'examples/i1/s1', Path('selection.json'), self.store)['snapshot']
        activate(self.store, subset, self.snapshot)
        app = create_app(self.store)
        async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url='http://localhost') as web:
            response = await web.get('/')
            self.assertEqual(200, response.status_code)
            home = ReaderHTML()
            home.feed(response.text)
            card, = [url for url in home.links if urlsplit(url).path == '/introduction']
            response = await web.get(card)
            self.assertEqual(200, response.status_code)
            self.assertEqual(subset, response.headers['X-AOM-Snapshot'])
            self.assertNotIn('assistant-scenarios', response.text)
            introduction = ReaderHTML()
            introduction.feed(response.text)
            catalogue = await web.get(introduction.href_for('Browse the handbook →'), follow_redirects=True)
            self.assertEqual(200, catalogue.status_code)
            self.assertEqual(subset, catalogue.headers['X-AOM-Snapshot'])
            connect_urls = {url for text, url in zip(introduction.labels, introduction.links, strict=True)
                            if text == 'Connect your AI →'}
            self.assertEqual({'/connect'}, connect_urls)
            connect = await web.get('/connect')
            self.assertEqual(200, connect.status_code)
            self.assertIn('What can I tell them now, and what should I check first?', connect.text)
            self.assertNotIn('See the worked example', connect.text)
            self.assertNotIn('/connect?scenario=', connect.text)
            unavailable = await web.get('/connect?scenario=plan-work')
            self.assertEqual(404, unavailable.status_code)
            self.assertIn('unavailable in the current edition', unavailable.text)
            self.assertNotIn('id="question-text"', unavailable.text)
        for page in (home, introduction):
            self.assertFalse(any(urlsplit(url).path.startswith('/unit/OM.') for url in page.links))
        for label in ('Investigate an observed problem (OM.P17) →', 'Assess a proposed change →',
                      'Read a worked example (OM.C02) →'):
            self.assertNotIn(label, introduction.labels)

    async def test_situation_starts_open_the_exact_sections_from_each_entry_point(self):
        async with self.web() as web:
            for path, args in [('/introduction', {}), ('/publication/AOM.Library', self.params()),
                               ('/search', {'q': 'glacier-marker', 'kind': 'pattern'})]:
                with self.subTest(path=path):
                    response = await web.get(path, params=args)
                    page = self.html(response)
                    if path == '/introduction':
                        self.assertIn('<h2>Three places to start</h2>', response.text)
                        self.assertIn('Unsure where work is stalling?', response.text)
                        for uid, label in [('OM.P17', 'Investigate an observed problem (OM.P17) →'),
                                           ('OM.P02', 'Assess a proposed change →')]:
                            url = page.href_for(label)
                            self.assertEqual('/unit/' + uid, urlsplit(url).path)
                            self.assertEqual({'publication': ['AOM.Library'], 'snapshot': [self.snapshot]},
                                             parse_qs(urlsplit(url).query))
                            read = self.html(await web.get(url))
                            self.assertEqual(self.source(uid), ''.join(read.canonical))
                    else:
                        self.assertIn('<h2>Start with your situation</h2>', response.text)
                        starts = [
                            ('OM.G04:start-observation', 'Describe what is happening'),
                            ('OM.G04:start-proposed-change', 'Check a proposed change'),
                        ]
                        for sid, label in starts:
                            url = page.href_for(label)
                            self.assertEqual('/unit/' + sid, urlsplit(url).path)
                            self.assertEqual({'publication': ['AOM.Library'], 'snapshot': [self.snapshot]},
                                             parse_qs(urlsplit(url).query))
                            read = self.html(await web.get(url))
                            expected, _ = select_text(self.source('OM.G04'), 'OM.G04', sid)
                            self.assertEqual(expected, ''.join(read.canonical))
                            for next_section in ('diagnostic-ground-request', 'diagnostic-prepare-next-step'):
                                self.assertTrue(any(urlsplit(link).path == '/unit/OM.G04:' + next_section
                                                    for link in read.links))

    async def test_approval_search_and_short_page_open_the_same_waiting_decision(self):
        short = 'OM.G04:approval-wait'
        decision = 'OM.G04:diagnostic-assess-waiting'
        label = 'Decide whether to follow up now'
        async with self.web() as web:
            response = await web.get('/search', params={'q': 'waiting for approval', 'snapshot': self.snapshot})
            search = self.html(response)
            decision_url = search.href_for(label)
            self.assertEqual('/unit/' + decision, urlsplit(decision_url).path)
            self.assertEqual({'publication': ['AOM.Library'], 'snapshot': [self.snapshot]},
                             parse_qs(urlsplit(decision_url).query))
            for uid in ('OM.P15', 'OM.P06'):
                method_label = self.units[uid]['metadata']['title'] + ' (' + uid + ')'
                self.assertLess(search.labels.index(label), search.labels.index(method_label))

            short_urls = {url for url in search.links if urlsplit(url).path == '/unit/' + short}
            self.assertEqual(1, len(short_urls))
            short_page = await web.get(short_urls.pop())
            self.html(short_page)
            body = ReaderHTML()
            body.feed(short_page.text.split('<div class="reading-body">', 1)[1].split('</div>', 1)[0])
            self.assertIn(decision_url, body.links)
            selected = self.html(await web.get(decision_url))
            expected, _ = select_text(self.source('OM.G04'), 'OM.G04', decision)
            self.assertEqual(expected, ''.join(selected.canonical))

            filtered = await web.get('/search', params={'q': 'waiting for approval', 'kind': 'guide',
                                                        'snapshot': self.snapshot})
            self.assertEqual(decision_url, self.html(filtered).href_for(label))
            self.assertNotIn('<ul></ul>', filtered.text)

    async def test_library_chrome_and_filter_only_search_use_the_active_edition(self):
        async with self.web() as web:
            home = await web.get('/')
            self.assertIn('href="/assets/library.css"', home.text)
            self.assertEqual('no-referrer', home.headers['referrer-policy'])
            css = await web.get('/assets/library.css')
            self.assertIn('#0e2444', css.text)
            self.assertIn('no-cache', css.headers['cache-control'])
            cached = await web.get('/assets/library.css', headers={'If-None-Match': css.headers['etag']})
            self.assertEqual(304, cached.status_code)
            self.assertEqual(404, (await web.get('/assets/unknown')).status_code)
            for path in ('/catalogue', '/search'):
                redirect = await web.get(path, params={'kind': 'guide', 'topic': 'flow-capacity'})
                target = urlsplit(redirect.headers['location'])
                self.assertEqual('/publication/AOM.Library', target.path)
                self.assertEqual({'snapshot': [self.snapshot], 'kind': ['guide'], 'topic': ['flow-capacity']},
                                 parse_qs(target.query))
                self.assertIn('OM.G04', self.html(await web.get(redirect.headers['location'])).card_ids)
            read = await web.get('/unit/OM.G04:start-observation', params=self.params())
            self.assertIn('<h1>Describe what is happening</h1>', read.text)
            self.assertNotIn('<h2>Describe what is happening</h2>', read.text)
            self.assertNotIn('script-src', read.headers['content-security-policy'])
            connect = await web.get('/connect')
            self.assertIn('id="server-address" readonly', connect.text)
            self.assertIn('src="/assets/connect.js"', connect.text)

    async def test_catalogue_type_and_topic_are_independent_filters(self):
        async with self.web() as web:
            requests = self.html(await web.get('/publication/AOM.Library', params=self.params(topic='work-requests')))
            models = self.html(await web.get('/publication/AOM.Library', params=self.params(kind='model')))
            self.assertIn('OM.P02', requests.card_ids)
            self.assertIn('OM.P16', requests.card_ids)
            self.assertNotIn('OM.M03', requests.card_ids)
            self.assertIn('OM.M03', models.card_ids)
            self.assertNotIn('OM.P02', models.card_ids)
            for args in ({'topic': 'unknown-topic'}, {'kind': 'unknown-kind'}):
                invalid = await web.get('/publication/AOM.Library', params=self.params(**args))
                self.assertEqual(400, invalid.status_code)
                self.assertIn('Unknown catalogue filter', invalid.text)

    async def test_empty_catalogue_offers_each_nonempty_filter_and_distinguishes_case_uses(self):
        async with self.web() as web:
            response = await web.get('/catalogue', params={'kind': 'case', 'topic': 'library-use'},
                                     follow_redirects=True)
            empty = self.html(response)
            self.assertFalse(empty.card_ids)
            self.assertIn('No worked examples about library use in this edition', response.text)
            for label, filters, count in [
                ('See all 4 worked examples', {'kind': ['case']}, 4),
                ('See all 7 materials about library use', {'topic': ['library-use']}, 7),
            ]:
                link = empty.href_for(label)
                self.assertEqual({'snapshot': [self.snapshot], **filters}, parse_qs(urlsplit(link).query))
                self.assertEqual(count, len(self.html(await web.get(link)).card_ids))
            for label, target in [('Prepare a review of your own situation', 'OM.G05:prepare-case-review'),
                                  ('Handle an application, claim or other administrative case', 'OM.G16')]:
                link = empty.href_for(label)
                self.assertEqual('/unit/' + target, urlsplit(link).path)
                self.assertTrue(self.html(await web.get(link)).canonical)

    async def test_profile_entry_and_legacy_bookmark_remain_distinct_from_subjects(self):
        async with self.web() as web:
            catalogue = await web.get('/publication/AOM.Library', params=self.params())
            self.assertIn('I work in IT', catalogue.text)
            self.assertNotIn('<option value="software-operations"', catalogue.text)
            old = await web.get('/publication/AOM.Library', params=self.params(topic='software-operations'))
            self.assertEqual(['OM.G09'], self.html(old).card_ids)
            self.assertIn('Browse without the profile filter', old.text)
            old = await web.get('/publication/AOM.Library', params=self.params(topic='software-operations', kind='pattern'))
            self.assertEqual([], self.html(old).card_ids)
            self.assertIn('No patterns about software operations profile', old.text)

    async def test_complete_read_preserves_source_and_exposes_sections_relations_sources(self):
        async with self.web() as web:
            response = await web.get('/unit/OM.P02', params=self.params())
            page = self.html(response)
            self.assertEqual(self.source('OM.P02'), ''.join(page.canonical))
            self.assertIn('reading-body', response.text)
            self.assertIn('View source — exact canonical Markdown', response.text)
            self.assertIn(hashlib.sha256(self.source('OM.P02').encode()).hexdigest(), response.text)
            sections = [url for url in page.links if urlsplit(url).path.startswith('/unit/OM.P02:')]
            self.assertTrue(sections)
            self.assertIn('Connected contributions', response.text)
            self.assertIn('Result passed forward:', response.text)
            self.assertIn('Reuse or stop:', response.text)
            self.assertIn('Sources and attribution', response.text)
            self.assertIn('Select a Method and Prepare the Next Step (OM.P16)', response.text)
            self.assertIn('AOM operating-guide synthesis', response.text)
            self.assertTrue(any(urlsplit(url).path.startswith('/unit/OM.G08') for url in page.links))
            selected = self.html(await web.get(sections[0]))
            selected_text = ''.join(selected.canonical)
            self.assertIn(selected_text, self.source('OM.P02'))
            self.assertNotEqual(selected_text, self.source('OM.P02'))
            self.assertTrue(any(urlsplit(url).path == '/unit/OM.P02' for url in selected.links))

    async def test_short_case_address_and_citation_open_the_same_current_text(self):
        path = '/unit/OM.C02'
        async with self.web() as web:
            page = self.html(await web.get(path))
            share, cite = map(urlsplit, self.share_and_cite(page))
            self.assertEqual((path, ''), (share.path, share.query))
            self.assertEqual(path, cite.path)
            self.assertEqual({'publication': ['AOM.Library'], 'snapshot': [self.snapshot]}, parse_qs(cite.query))
            self.assertIn(self.units['OM.C02']['metadata']['unit_version'], page.actions['cite-edition']['text'])
            self.assertEqual(self.source('OM.C02'), ''.join(page.canonical))
            for link in (share, cite):
                read = self.html(await web.get(link.geturl()))
                self.assertEqual(page.canonical, read.canonical)
            self.assertEqual(404, (await web.get('/unit/OM.UNKNOWN')).status_code)
            self.assertEqual(400, (await web.get(path, params=self.params(snapshot=''))).status_code)
            for key, value in self.params(through='OM.C02').items():
                with self.subTest(duplicated=key):
                    params = list(self.params(through='OM.C02').items()) + [(key, value)]
                    invalid = await web.get(path, params=params)
                    self.assertEqual(400, invalid.status_code)
                    self.assertNotIn('canonical-text', invalid.text)

    async def test_saved_share_follows_an_edition_change_while_citation_keeps_its_snapshot(self):
        fixtures = ROOT / 'examples/i1'
        old, new = [build(fixtures / name, Path('selection.json'), self.store)['snapshot'] for name in ('s1', 's2')]
        activate(self.store, old, self.snapshot)
        path = '/unit/FIX.P01'
        app = create_app(self.store)
        async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url='http://localhost') as web:
            before = await web.get(path, params={'publication': 'FIX.LIBRARY', 'snapshot': old})
            self.assertEqual(200, before.status_code)
            page = ReaderHTML()
            page.feed(before.text)
            share, cite = self.share_and_cite(page, 'http://localhost')
            self.assertEqual({'publication': ['FIX.LIBRARY']}, parse_qs(urlsplit(share).query))
            self.assertEqual((fixtures / 's1/corpus/en/FIX.P01.md').read_text(), ''.join(page.canonical))
            original = app.state.library.call
            resolved = []

            def switch_after_lookup(request):
                result = original(request)
                if request['tool'] == 'list_publications':
                    resolved.append(result['snapshot'])
                    if len(resolved) == 1:
                        activate(self.store, new, old)
                return result

            with patch.object(app.state.library, 'call', side_effect=switch_after_lookup):
                current = await web.get(share)
            self.assertEqual([old, new], resolved)
            self.assertEqual(200, current.status_code)
            self.assertEqual(new, current.headers['X-AOM-Snapshot'])
            updated = ReaderHTML()
            updated.feed(current.text)
            self.assertEqual((fixtures / 's2/corpus/en/FIX.P01.md').read_text(), ''.join(updated.canonical))
            stale = await web.get(cite)
            self.assertEqual(409, stale.status_code)
            self.assertIn(old, stale.text)
            mismatch = ReaderHTML()
            mismatch.feed(stale.text)
            self.assertFalse(mismatch.canonical)
            current_link = mismatch.href_for('Open the current edition of FIX.P01')
            self.assertEqual(new, (await web.get(current_link)).headers['X-AOM-Snapshot'])

    async def test_subsection_range_preserves_named_selection_and_current_edition(self):
        keys = re.findall(r'<a id="(OM.P02:[A-Za-z0-9._-]+)"></a>', self.source('OM.P02'))
        self.assertGreaterEqual(len(keys), 2)
        async with self.web() as web:
            response = await web.get('/unit/' + keys[0], params=self.params(through=keys[1]))
            page = self.html(response)
            self.assertIn('through <code>' + keys[1], response.text)
            self.assertIn(''.join(page.canonical), self.source('OM.P02'))
            share, cite = self.share_and_cite(page)
            self.assertEqual('/unit/' + keys[0], urlsplit(share).path)
            self.assertEqual({'through': [keys[1]]}, parse_qs(urlsplit(share).query))
            self.assertEqual('/unit/' + keys[0], urlsplit(cite).path)
            self.assertEqual({'through': [keys[1]], 'publication': ['AOM.Library'], 'snapshot': [self.snapshot]},
                             parse_qs(urlsplit(cite).query))
            for link in (share, cite):
                self.assertEqual(page.canonical, self.html(await web.get(link)).canonical)
            for url in (url for url in page.links if url != share):
                if urlsplit(url).path.startswith(('/unit/', '/publication/')):
                    self.assertEqual([self.snapshot], parse_qs(urlsplit(url).query)['snapshot'])

    async def test_current_material_and_citation_land_on_the_same_text(self):
        async with self.web() as web:
            for uid in ('OM.P15', 'OM.C02', 'OM.M05'):
                with self.subTest(uid=uid):
                    short = '/unit/' + uid
                    current = self.html(await web.get(short))
                    share, citation = self.share_and_cite(current)
                    self.assertEqual((short, ''), (urlsplit(share).path, urlsplit(share).query))
                    self.assertEqual(''.join(current.canonical), self.source(uid))
                    self.assertEqual(parse_qs(urlsplit(citation).query),
                                     {'publication': ['AOM.Library'], 'snapshot': [self.snapshot]})
                    self.assertEqual(current.canonical, self.html(await web.get(citation)).canonical)
            for params in ({'publication': 'AOM.Library'}, {'snapshot': self.snapshot}):
                self.assertEqual(''.join(self.html(await web.get('/unit/OM.C02', params=params)).canonical),
                                 self.source('OM.C02'))
            for path, params, status in (('/unit/OM.UNKNOWN', {}, 404), ('/unit/OM.C02', {'publication': 'UNKNOWN'}, 404),
                                         ('/unit/OM.C02:missing', {}, 404), ('/unit/OM.M01', {}, 200),
                                         ('/unit/OM.C02', {'snapshot': 'old'}, 409),
                                         ('/unit/OM.C02', {'snapshot': ''}, 400)):
                with self.subTest(path=path, params=params):
                    self.assertEqual((await web.get(path, params=params)).status_code, status)

    async def test_current_address_follows_a_material_into_another_publication(self):
        short = '/unit/OM.C02'
        source = Path(self.temp.name) / 'next-edition'
        selection = self.selection
        for row in selection['units'] + selection['license_files']:
            target = source / row['path']
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / row['path']).read_bytes())
        new_publication = 'AOM.Second'
        selection['publications'].append({**selection['publications'][0], 'id': new_publication})
        self.units['OM.C02']['metadata']['publication'] = new_publication
        (source / 'selection.json').write_text(json.dumps(selection))
        next_snapshot = build(source, Path('selection.json'), self.store)['snapshot']
        async with self.web() as web:
            first = self.html(await web.get(short))
            activate(self.store, next_snapshot, self.snapshot)
            self.snapshot = next_snapshot
            current = self.html(await web.get(short))
            self.assertEqual(first.canonical, current.canonical)
            share, citation = self.share_and_cite(current)
            self.assertEqual({'publication': [new_publication]}, parse_qs(urlsplit(share).query))
            self.assertEqual({'publication': [new_publication], 'snapshot': [next_snapshot]},
                             parse_qs(urlsplit(citation).query))
            self.assertEqual(current.canonical, self.html(await web.get(citation)).canonical)
            self.assertEqual(409, (await web.get(self.share_and_cite(first)[1])).status_code)

    async def test_relative_bibliography_and_guide_links_resolve_to_canonical_units(self):
        async with self.web() as web:
            response = await web.get('/unit/OM.G04', params=self.params())
            page = self.html(response)
            self.assertIn('Links from this text', response.text)
            bibliography = [url for url in page.links if urlsplit(url).path == '/unit/OM.G08']
            self.assertTrue(bibliography)
            source_page = self.html(await web.get(bibliography[0]))
            self.assertEqual(self.source('OM.G08'), ''.join(source_page.canonical))
            self.assertFalse(any('/../' in url or url.endswith('.md') for url in page.links if url.startswith('/')))
            self.assertIn('table', page.tags)
            self.assertTrue(any('OM.G09)' in label and len(label) > 20 for label in page.labels))

    async def test_question_routes_read_exact_authored_selection_with_readable_table(self):
        async with self.web() as web:
            for sid in ('OM.G04:operating-questions', 'OM.G09:choose-the-method'):
                response = await web.get('/unit/' + sid, params=self.params())
                page = self.html(response)
                selected = ''.join(page.canonical)
                self.assertIn(selected, self.source(sid.split(':')[0]))
                self.assertNotEqual(selected, self.source(sid.split(':')[0]))
                self.assertIn('table', page.tags)
                self.assertIn('Selected section:', response.text)
                self.assertTrue(any(urlsplit(url).path == '/unit/' + sid.split(':')[0] for url in page.links))

    async def test_diagnostic_reader_leads_with_the_authored_choice_on_each_reading_surface(self):
        routes = parse_routes(self.source('OM.G04'), 'OM.G04')
        self.assertEqual(len(routes), 5)
        async with self.web() as web:
            complete = await web.get('/unit/OM.G04', params=self.params())
            self.assertEqual(''.join(self.html(complete).canonical), self.source('OM.G04'))
            for route in routes:
                section = await web.get('/unit/' + route['id'], params=self.params())
                canonical = ''.join(self.html(section).canonical)
                self.assertIn('| discriminating_question |', canonical)
                self.assertIn(canonical, self.source('OM.G04'))
                question = escape(route['discriminating_question'])
                choices = escape(route['branch_consequences'])
                for page in (section, complete):
                    start = page.text.index('<p><strong>' + question + '</strong></p>')
                    end = page.text.index('</details>', start)
                    visible, disclosure = page.text[start:end].split('<details>', 1)
                    self.assertIn(choices, visible)
                    self.assertNotIn('exclusion_conditions', visible)
                    self.assertIn('<td>exclusion_conditions</td>', disclosure)

    async def test_empty_filtered_search_offers_query_preserving_clear_and_question_routes(self):
        async with self.web() as web:
            response = await web.get('/search', params={'q': 'QA', 'kind': 'pattern',
                'topic': 'software-operations', 'snapshot': self.snapshot})
            page = self.html(response)
            self.assertFalse(page.card_ids)
            clear = [url for url in page.links if urlsplit(url).path == '/search'
                     and parse_qs(urlsplit(url).query).get('q') == ['QA']]
            self.assertEqual(3, len(clear))
            self.assertIn('No material matched all the search words and filters.', response.text)
            self.assertEqual(1, sum(urlsplit(url).path == '/unit/OM.G09:choose-the-method' for url in page.links))
            self.assertEqual(['pattern'], parse_qs(urlsplit(clear[0]).query).get('kind'))
            clear_all = next(url for url in clear if not {'kind', 'topic'} & parse_qs(urlsplit(url).query).keys())
            cleared = parse_qs(urlsplit(clear_all).query)
            self.assertNotIn('topic', cleared)
            self.assertNotIn('kind', cleared)
            self.assertEqual([self.snapshot], cleared['snapshot'])
            retry = self.html(await web.get(clear_all))
            self.assertTrue(retry.card_ids)
            for sid in ('OM.G04:operating-questions', 'OM.G09:choose-the-method'):
                self.assertTrue(any(urlsplit(url).path == '/unit/' + sid for url in page.links))
            self.assertIn('Try English entry terms without filters:', response.text)
            self.assertIn('Boundary:', response.text)

    async def test_search_shows_method_fit_by_the_title_and_keeps_continuation_conditional(self):
        async with self.web() as web:
            response = await web.get('/search', params={'q': 'OM.P14', 'snapshot': self.snapshot})
            reader = self.html(response)
            self.assertEqual('OM.P14', reader.card_ids[0])
            card = response.text.split('data-unit="OM.P14">', 1)[1].split('</article>', 1)[0]
            metadata = self.units['OM.P14']['metadata']
            heading, body = card.split('</h2>', 1)
            self.assertIn(metadata['title'], heading)
            visible, disclosure = body.split('<details>', 1)
            self.assertIn('<dt>Use this when</dt>', visible)
            for condition in metadata['applicability'].splitlines():
                self.assertIn(escape(condition), visible)
            self.assertRegex(visible, r'<dt>What you can hand over</dt><dd>[^<]+</dd>')
            self.assertIn('<summary>When to continue to OM.P15</summary>', disclosure)
            relation, = [row for row in metadata['relations'] if row['relation_type'] == 'continues_with']
            for key in ('condition', 'result', 'reuse_or_stop'):
                self.assertIn(escape(relation[key]), disclosure)
            self.assertNotIn('OM.P17', disclosure.split('</details>', 1)[0])
            following = self.html(await web.get(reader.href_for('Read OM.P15')))
            self.assertEqual(self.source('OM.P15'), ''.join(following.canonical))

            model = await web.get('/search', params={'q': 'OM.M02', 'snapshot': self.snapshot})
            self.assertIn('OM.M02', self.html(model).card_ids)
            self.assertNotIn('<dl class="method-fit">', model.text.split('data-unit="OM.M02">', 1)[1].split('</article>', 1)[0])
            catalogue = await web.get('/publication/AOM.Library', params={'snapshot': self.snapshot})
            self.assertIn('OM.P15', self.html(catalogue).card_ids)
            self.assertNotIn('<dl class="method-fit">', catalogue.text)

    async def test_empty_handoff_search_reaches_the_receipt_and_time_decision(self):
        query = 'Who should pick up the work after we send it?'
        decision = 'OM.G04:diagnostic-assess-waiting'
        async with self.web() as web:
            result = await web.get('/search', params={'q': query, 'snapshot': self.snapshot})
            page = self.html(result)
            question = 'Has the receiving person or queue accepted responsibility for this version of the work?'
            target = page.href_for(question)
            self.assertEqual('/unit/' + decision, urlsplit(target).path)
            self.assertEqual([self.snapshot], parse_qs(urlsplit(target).query)['snapshot'])
            resolved = await web.get(target)
            self.assertEqual(200, resolved.status_code)
            for consequence in ('keep the existing arrangement', 'check receipt and ownership',
                                'ask the responsible person or queue for the action now due'):
                self.assertIn(consequence, resolved.text)

            approval = await web.get('/unit/OM.G04:approval-wait', params=self.params())
            self.assertIn('Should we follow up now or wait until the agreed review time? <a href="' +
                          escape(target, quote=True) + '">', approval.text)

            unrelated = await web.get('/search', params={'q': 'glacier-marker', 'snapshot': self.snapshot})
            self.assertNotIn('A working question to consider', unrelated.text)

    async def test_filtered_search_and_continuation_keep_the_query_and_snapshot(self):
        async with self.web() as web:
            filtered = await web.get('/search', params={'q': 'work request', 'kind': 'pattern',
                'topic': 'work-requests', 'snapshot': self.snapshot})
            selected = self.html(filtered)
            self.assertIn('OM.P02', selected.card_ids)
            self.assertNotIn('OM.M03', selected.card_ids)
            self.assertIn('value="pattern" selected', filtered.text)
            self.assertIn('value="work-requests" selected', filtered.text)
            page = self.html(await web.get('/search', params={'q': 'work', 'snapshot': self.snapshot}))
            next_links = [url for url in page.links if parse_qs(urlsplit(url).query).get('cursor')]
            self.assertEqual(1, len(next_links))
            query = parse_qs(urlsplit(next_links[0]).query)
            self.assertEqual(['work'], query['q'])
            self.assertEqual([self.snapshot], query['snapshot'])
            following = self.html(await web.get(next_links[0]))
            self.assertTrue(following.card_ids)
            self.assertFalse(set(page.card_ids) & set(following.card_ids))

    async def test_reading_routes_reject_a_stale_snapshot(self):
        async with self.web() as web:
            for path, args in (
                ('/publication/AOM.Library', {'snapshot': '0' * 64}),
                ('/unit/OM.G06', self.params(snapshot='0' * 64)),
                ('/search', {'q': 'work', 'snapshot': '0' * 64}),
            ):
                with self.subTest(path=path):
                    response = await web.get(path, params=args)
                    self.assertEqual(409, response.status_code)
                    self.assertNotIn('canonical-text', response.text)

    async def test_manual_directory_on_empty_and_rejected_search_links_to_readable_cards(self):
        async with self.web() as web:
            for query, code in [("glacier-marker", 200), ("context " * 35, 400)]:
                response = await web.get('/search', params={'q': query})
                self.assertEqual(code, response.status_code)
                self.assertIn('Browse the publication by working question', response.text)
                page = ReaderHTML()
                page.feed(response.text)
                target, = [url for url in page.links if urlsplit(url).path == '/unit/OM.G04:request-purpose']
                self.assertEqual([self.snapshot], parse_qs(urlsplit(target).query)['snapshot'])
                card = self.html(await web.get(target))
                self.assertTrue(any(urlsplit(url).path == '/unit/OM.P02' for url in card.links))

    async def test_stale_citations_offer_only_a_verified_current_view(self):
        first, last = re.findall(r'<a id="(OM.P02:[A-Za-z0-9._-]+)"></a>', self.source('OM.P02'))[:2]
        stale = '0' * 64
        async with self.web() as web:
            for start, end, target, target_end in (
                ('OM.P02', None, 'OM.P02', None),
                (first, None, first, None),
                (first, last, first, last),
                ('OM.P02:retired-section', None, 'OM.P02', None),
                (first, 'OM.P02:retired-section', 'OM.P02', None),
                ('OM.P999', None, None, None),
                ('OM.M01', None, 'OM.M01', None),
            ):
                with self.subTest(start=start, end=end):
                    params = self.params(snapshot=stale)
                    if end:
                        params['through'] = end
                    response = await web.get('/unit/' + start, params=params)
                    self.assertEqual(409, response.status_code)
                    self.assertNotIn('Location', response.headers)
                    view = ReaderHTML()
                    view.feed(response.text)
                    links = [url for url in view.links if urlsplit(url).path.startswith('/unit/')]
                    self.assertEqual([], view.canonical)
                    if target is None:
                        self.assertEqual([], links)
                        continue
                    self.assertIn(stale, response.text)
                    self.assertEqual(1, len(links))
                    parts = urlsplit(links[0])
                    self.assertEqual('/unit/' + target, parts.path)
                    query = {'snapshot': [self.snapshot], 'publication': ['AOM.Library']}
                    if target_end:
                        query['through'] = [target_end]
                    self.assertEqual(query, parse_qs(parts.query))
                    self.assertTrue(self.html(await web.get(links[0])).canonical)

    async def test_cards_relations_and_sources_cannot_inject_active_markup(self):
        original = self.app.state.library.call
        marker = '<svg onload="alert(1)">'
        def injected(request):
            result = deepcopy(original(request))
            if request['tool'] == 'read_section' and result['status'] == 'ok':
                card = result['data']['unit']
                card['title'] = marker
                card['intended_use'] = marker
                card['resolved_sources'] = [{'reference': marker, 'kind': 'external', 'url': 'javascript:alert(1)'}]
                for relation in card['relations']:
                    relation['note'] = marker
            elif request['tool'] == 'get_table_of_contents' and 'unit' in request['arguments'] and result['status'] == 'ok':
                for route in result['data'].get('diagnostic_routes', ()):
                    route['question_answered'] = marker
                    route['result_and_use'] = marker
            elif request['tool'] == 'backlinks' and result['status'] == 'ok':
                for link in result['data'].get('links', ()):
                    if 'note' in link:
                        link['note'] = marker
                    if 'excerpt' in link:
                        link['excerpt'] = marker
            return result
        with patch.object(self.app.state.library, 'call', side_effect=injected):
            async with self.web() as web:
                response = await web.get('/unit/OM.P02', params=self.params())
        self.html(response)
        self.assertNotIn('<svg', response.text)
        self.assertNotIn('href="javascript:', response.text)
        self.assertIn('&lt;svg', response.text)
        self.assertIn("default-src 'none'", response.headers['Content-Security-Policy'])

    async def test_web_and_mcp_share_software_subprofiles_backlinks_diagnostics_and_search_parity(self):
        library = self.app.state.library
        toc = library.call({'tool': 'get_table_of_contents',
                            'arguments': {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}})['data']
        software = next(p for p in toc['profiles'] if p['id'] == 'software-operations')
        subprofile_ids = [row['request']['arguments']['section'] for row in software['subprofiles']]
        self.assertEqual(['OM.G13', 'OM.G14', 'OM.G18'], subprofile_ids)

        async with self.web() as web:
            home = await web.get('/')
            self.assertNotIn('name="snapshot"', home.text)

            catalogue = self.html(await web.get('/publication/AOM.Library', params={'snapshot': self.snapshot}))
            portal = self.html(await web.get('/software-operations', params={'snapshot': self.snapshot}))
            connect = await web.get('/connect')
            self.assertIn('include_guide: true', connect.text)
            self.assertIn('compose-patterns-through-receiving-results.md', connect.text)
            self.assertIn('/unit/OM.G17?publication=AOM.Library&amp;snapshot=' + self.snapshot, connect.text)

            for uid in subprofile_ids:
                self.assertTrue(any(urlsplit(link).path == '/unit/' + uid for link in catalogue.links), uid)
                self.assertTrue(any(urlsplit(link).path == '/unit/' + uid for link in portal.links), uid)
                self.assertIn('/unit/' + uid + '?publication=AOM.Library&amp;snapshot=' + self.snapshot, connect.text)
                unit_page = await web.get('/unit/' + uid, params=self.params())
                self.assertEqual(200, unit_page.status_code)
                breadcrumb = unit_page.text.split('<nav class="breadcrumb"', 1)[1].split('</nav>', 1)[0]
                self.assertIn('Software Operations', breadcrumb)

            p20 = await web.get('/unit/OM.P22', params=self.params())
            self.assertEqual(200, p20.status_code)
            self.assertIn('Incoming connections', p20.text)
            self.assertIn('OM.G18', p20.text)

            p13 = await web.get('/unit/OM.P02', params=self.params())
            self.assertEqual(200, p13.status_code)
            self.assertIn('Diagnostic questions using this method', p13.text)
            self.assertIn('OM.G04:diagnostic-', p13.text)

            quorum_query = 'software delivery dora metrics glorpnonexistent'
            mcp_quorum = library.call({'tool': 'search',
                                       'arguments': {'query': quorum_query, 'expected_snapshot': self.snapshot}})['data']
            self.assertEqual('stemmed_quorum', mcp_quorum['match_mode'])
            self.assertGreater(mcp_quorum['total_matches'], 0)
            web_quorum = await web.get('/search', params={'q': quorum_query, 'publication': 'AOM.Library',
                                                          'snapshot': self.snapshot})
            self.assertEqual(200, web_quorum.status_code)
            self.assertIn('by stemmed word quorum', web_quorum.text)
            self.assertIn('name="publication" value="AOM.Library"', web_quorum.text)

            across = await web.get('/search', params={
                'q': 'Работу передали, но непонятно кто принял.',
                'topic': 'software-operations',
                'snapshot': self.snapshot,
            })
            self.assertEqual(200, across.status_code)
            self.assertIn('Searching in another language?', across.text)
            self.assertNotIn('lang="ru"', across.text)

            stale = '0' * 64
            stale_cat = await web.get('/publication/AOM.Library', params={'snapshot': stale, 'kind': 'guide'})
            self.assertEqual(409, stale_cat.status_code)
            cat_view = ReaderHTML()
            cat_view.feed(stale_cat.text)
            cat_retry = cat_view.href_for('Open the current catalogue')
            self.assertEqual([self.snapshot], parse_qs(urlsplit(cat_retry).query)['snapshot'])
            self.assertEqual(['guide'], parse_qs(urlsplit(cat_retry).query)['kind'])

            stale_search = await web.get('/search', params={'q': 'work', 'snapshot': stale, 'publication': 'AOM.Library'})
            self.assertEqual(409, stale_search.status_code)
            search_view = ReaderHTML()
            search_view.feed(stale_search.text)
            search_retry = search_view.href_for('Run this search in the current edition')
            self.assertEqual([self.snapshot], parse_qs(urlsplit(search_retry).query)['snapshot'])
            self.assertEqual(['AOM.Library'], parse_qs(urlsplit(search_retry).query)['publication'])


if __name__ == '__main__':
    unittest.main()
