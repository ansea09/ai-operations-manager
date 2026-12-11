"""HTTP and MCP expose rejected-query recovery without claiming an empty search."""
from contextlib import asynccontextmanager
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

from aom.build import build
from aom.navigation import parse_sections
from aom.store import activate
from scripts.check_engineering_contracts import validate

ROOT = Path(__file__).resolve().parents[1]
SDK = importlib.util.find_spec('mcp') is not None and importlib.util.find_spec('httpx2') is not None
if SDK:
    import httpx2
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client
    from aom.hosting import PublicHosting
    from aom.server import create_app


class SearchHTML(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.inputs = {}
        self.selected = set()
        self.links = []
        self.cards = []
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        if tag == 'input':
            self.inputs[attrs.get('name')] = attrs
        if tag == 'option' and 'selected' in attrs:
            self.selected.add(attrs['value'])
        if tag == 'a' and 'href' in attrs:
            self.links.append(attrs['href'])
        if tag == 'article' and 'data-unit' in attrs:
            self.cards.append(attrs['data-unit'])


@unittest.skipUnless(SDK, 'Install serving dependencies for HTTP and MCP recovery checks.')
class SearchRecoveryHTTPTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.store = Path(cls.temp.name) / 'store'
        cls.snapshot = build(ROOT, Path('selections/public.json'), cls.store)['snapshot']
        activate(cls.store, cls.snapshot, None)

    def setUp(self):
        self.origin = 'https://recovery.example'
        self.app = create_app(self.store, public=PublicHosting(self.origin, burst=1000, rate_per_second=1000))

    def web(self):
        return httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app), base_url=self.origin)

    @asynccontextmanager
    async def session(self):
        async with self.app.router.lifespan_context(self.app):
            async with self.web() as web:
                async with streamable_http_client(self.origin + '/mcp', http_client=web) as (read, write):
                    async with ClientSession(read, write) as client:
                        await client.initialize()
                        yield client

    def assert_pinned_links(self, page):
        for url in page.links:
            target = urlsplit(url)
            self.assertFalse(target.netloc, url)
            self.assertFalse(target.scheme, url)
            if target.path.startswith(('/search', '/unit/', '/publication/')):
                self.assertEqual([self.snapshot], parse_qs(target.query).get('snapshot'), url)

    def payload(self, response):
        self.assertIsNone(response.structured_content)
        self.assertEqual(1, len(response.content))
        return json.loads(response.content[0].text)

    async def test_situation_choices_open_one_canonical_pattern_in_html_and_mcp(self):
        from tests.test_information_hosting import ReaderHTML
        schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_bytes())
        async with self.session() as client, self.web() as web:
            for query, expected in (
                    ('Работу передали, но непонятно кто принял.', ['OM.P15']),
                    ('Which date can we promise for delivery?', ['OM.P09']),
                    ('Заявка зависла', []), ('Какая завтра погода?', [])):
                with self.subTest(query=query):
                    response = await client.call_tool('search', {'query': query, 'kind': 'pattern'})
                    body = self.payload(response)
                    self.assertEqual([], validate(body, schema['$defs']['response'], schema))
                    v = body['data']['situation_suggestions']
                    if expected:
                        self.assertEqual(expected[0], v['candidates'][0]['unit'])
                        self.assertEqual('pattern', v['candidates'][0]['kind'])
                    else:
                        self.assertEqual([], v['candidates'])
                    self.assertIn('data.situation_suggestions', body['client_guidance'])
                    page = await web.get('/search', params={'q': query, 'kind': 'pattern'})
                    self.assertEqual(200, page.status_code)
                    self.assertNotIn('lang="ru"', page.text)
                    if v['language'] == 'ru':
                        self.assertIn('No material matched all the search words and filters.', page.text)
                        self.assertIn('Searching in another language?', page.text)
                        self.assertNotIn('id="situation-choices"', page.text)
                    else:
                        if not body['data']['total_matches']:
                            self.assertLess(page.text.index('id="situation-choices"'),
                                            page.text.index('No material matched all the search words'))
                        block = page.text.split('id="situation-choices">', 1)[1].split('</section>', 1)[0]
                        html = SearchHTML(block)
                        self.assertEqual(len(v['candidates']), len(html.links))
                        self.assert_pinned_links(html)
                        if not expected:
                            self.assertIn(v.get('question') or v['message'], block)
                        for card, link in zip(v['candidates'], html.links):
                            self.assertIn(card['unit'], block)
                            req = card['request']
                            original = self.payload(await client.call_tool(req['tool'], req['arguments']))
                            self.assertTrue(original['data']['complete'])
                            doc = ReaderHTML()
                            doc.feed((await web.get(link)).text)
                            self.assertEqual(original['data']['text'], ''.join(doc.canonical))
                            self.assertIn(card['when'].splitlines()[0], original['data']['text'])

    async def test_exact_headings_and_ids_open_the_same_passage_on_the_site_and_mcp(self):
        from tests.test_information_hosting import ReaderHTML
        schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())
        units = json.loads((ROOT / 'selections/public.json').read_text())['units']
        profiles = [row for row in units if 'OM.G09' <= row['metadata']['id'] <= 'OM.G16']
        self.assertEqual(8, len(profiles))
        async with self.session() as client, self.web() as web:
            for row in profiles:
                uid = row['metadata']['id']
                body = (ROOT / row['path']).read_text()
                sections = parse_sections(body, uid)
                probes = [next(s for s in sections if s['level'] == 2)]
                probes.extend(s for s in sections if s['id'] == 'OM.G09:portfolio-dependencies')
                for section in probes:
                    for query in (section['id'], section['title']):
                        with self.subTest(query=query):
                            reply = self.payload(await client.call_tool('search', {
                                'query': query, 'limit': 1, 'expected_snapshot': self.snapshot}))
                            self.assertEqual([], validate(reply, schema['$defs']['response'], schema))
                            first = reply['data']['results'][0]
                            match = first['matching_section']
                            self.assertEqual(section['id'], match['id'])
                            req = match['request']
                            read = self.payload(await client.call_tool(req['tool'], req['arguments']))
                            self.assertEqual(self.snapshot, read['snapshot'])
                            self.assertEqual(body[section['start']:section['end']], read['data']['text'])
                            html = ReaderHTML()
                            html.feed((await web.get('/search', params={'q': query, 'limit': 1})).text)
                            self.assertEqual([uid], html.card_ids)
                            parent = html.href_for('Read the complete material · ' + first['title'])
                            self.assertEqual('/unit/' + uid, urlsplit(parent).path)
                            url = html.href_for(section['title'])
                            self.assertEqual('/unit/' + section['id'], urlsplit(url).path)
                            self.assertEqual([self.snapshot], parse_qs(urlsplit(url).query)['snapshot'])
                            reader = ReaderHTML()
                            reader.feed((await web.get(url)).text)
                            self.assertEqual(read['data']['text'], ''.join(reader.canonical))
                            cited = ReaderHTML()
                            cited.feed((await web.get(match['citation']['url'])).text)
                            self.assertEqual(read['data']['text'], ''.join(cited.canonical))

    async def test_proposed_report_change_links_to_use_check_in_the_same_edition(self):
        from tests.test_information_hosting import ReaderHTML
        start = 'OM.G04:start-proposed-change'
        target = 'OM.P18:project-report'
        args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
        async with self.session() as client, self.web() as web:
            source = self.payload(await client.call_tool('read_section', {**args, 'section': start}))
            self.assertIn('#' + target + ')', source['data']['text'])
            page = ReaderHTML()
            page.feed((await web.get('/unit/' + start, params={
                'publication': 'AOM.Library', 'snapshot': self.snapshot})).text)
            url, = {link for link in page.links if urlsplit(link).path == '/unit/' + target}
            self.assertEqual({'publication': ['AOM.Library'], 'snapshot': [self.snapshot]},
                             parse_qs(urlsplit(url).query))
            report = ReaderHTML()
            report.feed((await web.get(url)).text)
            read = self.payload(await client.call_tool('read_section', {**args, 'section': target}))
            self.assertEqual(self.snapshot, read['snapshot'])
            self.assertEqual(read['data']['text'], ''.join(report.canonical))

    async def test_decision_hints_open_identical_passages_in_mcp_and_html(self):
        from tests.test_information_hosting import ReaderHTML
        schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())
        async with self.session() as client, self.web() as web:
            for query, expected in [
                ('Did the release reach the users?', ['OM.G09:identify-the-result']),
                ('Should we delay a roadmap feature to fix repeated customer complaints?',
                 ['OM.G14:product-investment', 'OM.G04:problem-repeat-contact']),
                ('Should we keep this reporting ritual or retire it?', ['OM.P18:project-report']),
                ('Should we stop a recurring report?', ['OM.P18:project-report']),
                ('Can we simplify the regular report?', ['OM.P18:project-report']),
                ('Should we interrupt planned work for an incident?', ['OM.G09:incident-priority']),
                ('Should we interrupt planned work to respond to an operating signal?',
                 ['OM.G09:incident-priority']),
            ]:
                with self.subTest(query=query):
                    result = self.payload(await client.call_tool('search', {'query': query}))
                    self.assertEqual([], validate(result, schema['$defs']['response'], schema))
                    routes = result['data']['question_routes']
                    self.assertEqual(expected, [r['section'] for r in routes])
                    page = ReaderHTML()
                    page.feed((await web.get('/search', params={'q': query})).text)
                    for route in routes:
                        req = route['request']
                        read = self.payload(await client.call_tool(req['tool'], req['arguments']))
                        self.assertEqual(self.snapshot, read['snapshot'])
                        body = read['data']['text']
                        self.assertIn(route['check'], body)
                        for choice in route['choices']:
                            self.assertIn(choice['work_product'], body)
                        url = page.href_for(route['question'])
                        self.assertEqual('/unit/' + route['section'], urlsplit(url).path)
                        self.assertEqual([self.snapshot], parse_qs(urlsplit(url).query)['snapshot'])
                        reader = ReaderHTML()
                        reader.feed((await web.get(url)).text)
                        self.assertEqual(body, ''.join(reader.canonical))

    async def test_case_review_task_and_counts_for_the_same_query_in_mcp_and_html(self):
        schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())
        async with self.session() as client, self.web() as web:
            result = self.payload(await client.call_tool('search', {'query': 'case review'}))
            self.assertEqual([], validate(result, schema['$defs']['response'], schema))
            self.assertGreater(result['data']['total_matches'], 0)
            route = result['data']['question_routes'][0]
            self.assertEqual('OM.G05:prepare-case-review', route['section'])
            request = route['request']
            read = self.payload(await client.call_tool(request['tool'], request['arguments']))
            self.assertIn(route['check'], read['data']['text'])
            for query in ('QA', 'OM.C02', 'OM.G09:buffers', 'Which protection does this release or service need?',
                          'noresultsxyz'):
                with self.subTest(query=query):
                    opts = {'kind': 'case', 'topic': 'library-use', 'limit': 1, 'detail_level': 'full'}
                    result = self.payload(await client.call_tool('search', {'query': query, **opts}))
                    self.assertEqual([], validate(result, schema['$defs']['response'], schema))
                    self.assertEqual(0, result['data']['total_matches'])
                    retries = [r for r in result['data']['recovery']['suggestions'] if 'total_matches' in r]
                    self.assertEqual(query != 'noresultsxyz', bool(retries))
                    response = await web.get('/search', params={'q': query, **opts})
                    page = SearchHTML(response.text)
                    self.assert_pinned_links(page)
                    links = [parse_qs(urlsplit(link).query) for link in page.links
                             if parse_qs(urlsplit(link).query).get('q') == [query]]
                    self.assertEqual(len(retries), len(links))
                    if query == 'QA':
                        self.assertEqual({'retry_without_topic', 'retry_without_kind', 'retry_without_filters'},
                                         {r['kind'] for r in retries})
                    for retry in retries:
                        request = retry['request']
                        args = request['arguments']
                        self.assertEqual((query, 1, 'full', self.snapshot),
                                         (args['query'], args['limit'], args['detail_level'], args['expected_snapshot']))
                        self.assertIn({'q': [query], 'snapshot': [self.snapshot],
                                       **{k: [str(args[k])] for k in opts if k in args}}, links)
                        found = self.payload(await client.call_tool(request['tool'], args))['data']
                        self.assertGreater(found['total_matches'], 0)
                        self.assertEqual(retry['total_matches'], found['total_matches'])
                        self.assertIn(retry['label'], response.text)

    async def test_character_and_term_rejections_keep_form_and_offer_shorter_requests(self):
        queries = ['z' * 513, ' '.join(['work'] * 33)]
        async with self.web() as web:
            for query in queries:
                with self.subTest(length=len(query)):
                    response = await web.get('/search', params={
                        'q': query, 'kind': 'pattern', 'topic': 'software-operations',
                        'detail_level': 'full', 'limit': 3, 'snapshot': self.snapshot})
                    self.assertEqual(400, response.status_code, response.text)
                    self.assertEqual(self.snapshot, response.headers['X-AOM-Snapshot'])
                    self.assertIn('Search was not run', response.text)
                    self.assertIn('No search was run', response.text)
                    self.assertNotIn('No materials matched', response.text)
                    self.assertNotIn('No matches', response.text)
                    page = SearchHTML(response.text)
                    self.assertEqual(query, page.inputs['q']['value'])
                    self.assertEqual('4096', page.inputs['q']['maxlength'])
                    self.assertEqual({'pattern', 'software-operations'}, page.selected)
                    self.assertEqual('full', page.inputs['detail_level']['value'])
                    self.assertEqual('3', page.inputs['limit']['value'])
                    self.assertEqual([], page.cards)
                    self.assert_pinned_links(page)
                    requests = [parse_qs(urlsplit(url).query) for url in page.links
                                if urlsplit(url).path == '/search']
                    self.assertTrue(requests)
                    for params in requests:
                        self.assertNotEqual([query], params['q'])
                        self.assertNotIn('topic', params)
                        self.assertNotIn('kind', params)
                        self.assertEqual(['full'], params['detail_level'])
                        self.assertEqual(['3'], params['limit'])
                    choice = next(url for url in page.links if urlsplit(url).path == '/search')
                    self.assertEqual(200, (await web.get(choice)).status_code)

    async def test_rejected_query_is_escaped_and_oversized_input_stays_bounded(self):
        query = ('\"><script>alert(1)</script> & missing task description ' * 12).strip()
        async with self.web() as web:
            rejected = await web.get('/search', params={'q': query, 'snapshot': self.snapshot})
            self.assertEqual(400, rejected.status_code)
            page = SearchHTML(rejected.text)
            self.assertEqual(query, page.inputs['q']['value'])
            self.assertNotIn('script', page.tags)
            self.assertNotIn('onclick=', rejected.text)
            self.assertIn('&lt;script&gt;', rejected.text)
            self.assert_pinned_links(page)
            oversized = await web.get('/search', params={'q': 'z' * 4097, 'snapshot': self.snapshot})
            self.assertEqual(400, oversized.status_code)
            self.assertNotIn('Choose a next search step', oversized.text)
            self.assertNotIn('z' * 100, oversized.text)

    async def test_rejection_preserves_a_valid_filter_missing_from_snapshot_facets(self):
        async with self.web() as web:
            response = await web.get('/search', params={
                'q': 'z' * 513, 'topic': 'unlisted-topic', 'snapshot': self.snapshot})
            self.assertEqual(400, response.status_code)
            self.assertEqual({'unlisted-topic'}, SearchHTML(response.text).selected)

    async def test_nonempty_profile_notice_precedes_results_and_preserves_other_choices(self):
        async with self.web() as web:
            response = await web.get('/search', params={
                'q': 'work request', 'topic': 'software-operations', 'kind': 'guide',
                'detail_level': 'full', 'limit': 1, 'snapshot': self.snapshot})
            self.assertEqual(200, response.status_code, response.text)
            page = SearchHTML(response.text)
            self.assertTrue(page.cards)
            self.assertLess(response.text.index('profile-context'), response.text.index('<article'))
            self.assertIn('does not include every method', response.text)
            retries = [url for url in page.links if urlsplit(url).path == '/search']
            self.assertEqual(1, len(retries))
            params = parse_qs(urlsplit(retries[0]).query)
            self.assertEqual(['work request'], params['q'])
            self.assertEqual(['guide'], params['kind'])
            self.assertEqual(['full'], params['detail_level'])
            self.assertEqual(['1'], params['limit'])
            self.assertNotIn('topic', params)
            self.assertNotIn('cursor', params)
            self.assert_pinned_links(page)
            retried = await web.get(retries[0])
            self.assertEqual(200, retried.status_code)
            self.assertNotIn('profile-context', retried.text)

    async def test_nonempty_wording_hints_precede_literal_candidates(self):
        async with self.web() as web:
            response = await web.get('/search', params={
                'q': 'parent task completion evidence', 'snapshot': self.snapshot})
            self.assertEqual(200, response.status_code)
            page = SearchHTML(response.text)
            self.assertTrue(page.cards)
            self.assertNotIn('OM.P16', page.cards)
            self.assertLess(response.text.index('Choose a next search step'), response.text.index('<article'))
            self.assertIn('completion evidence', response.text)
            self.assertIn('acceptance condition', response.text)

    async def test_domain_profiles_are_reachable_from_startup_and_profile_filters(self):
        profiles = {"manufacturing-operations": "OM.G10", "marketplace-fulfillment": "OM.G11",
                    "maintenance-field-service": "OM.G12", "scheduled-walk-in-service": "OM.G15", "case-transaction": "OM.G16"}
        async with self.session() as client:
            status = await client.call_tool('get_corpus_status', {})
            tools = await client.list_tools()
            self.assertTrue(all('OM.G05' in tool.description for tool in tools.tools))
            usage = await client.call_tool('read_section', {
                'publication': 'AOM.Library', 'section': 'OM.G05', 'expected_snapshot': self.snapshot})
            usage_body = self.payload(usage)
            self.assertTrue(usage_body['data']['complete'])
            status_body = self.payload(status)
            for topic, uid in profiles.items():
                with self.subTest(topic=topic):
                    self.assertIn(uid, status_body['client_guidance'])
                    self.assertIn(uid, usage_body['data']['text'])
                    result = await client.call_tool('search', {
                        'query': uid, 'topic': topic, 'expected_snapshot': self.snapshot})
                    data = self.payload(result)['data']
                    self.assertEqual([uid], [item['id'] for item in data['results']])
                    retry, guide = data['filter_context']['suggestions']
                    self.assertEqual(uid, guide['section'])
                    self.assertNotIn('topic', retry['request']['arguments'])
                    request = guide['request']
                    self.assertEqual(self.snapshot, request['arguments']['expected_snapshot'])
                    read = self.payload(await client.call_tool(request['tool'], request['arguments']))
                    filename = {'OM.G12': 'maintenance-field-service-operations.md',
                                'OM.G15': 'scheduled-walk-in-service-operations.md',
                                'OM.G16': 'case-transaction-operations.md'}.get(uid, topic + '.md')
                    source = ROOT / 'corpus/en/overview' / filename
                    self.assertEqual(source.read_text(), read['data']['text'])
        async with self.web() as web:
            response = await web.get('/')
            home = SearchHTML(response.text)
            for topic, uid in profiles.items():
                self.assertTrue(any(urlsplit(link).path == '/unit/' + uid for link in home.links))
                self.assertFalse(any(parse_qs(urlsplit(link).query).get('topic') == [topic] for link in home.links))
            self.assertIn('Physical-asset maintenance, feasible visits and verified restoration.', response.text)
            self.assertIn('Appointments, walk-ins and joint customer-provider availability.', response.text)
            connect = await web.get('/connect')
            self.assertIn('OM.G12', connect.text)
            self.assertIn('OM.G15', connect.text)
            self.assertIn('OM.G16', connect.text)
            self.assertIn('Choose the profile by the result and decision', connect.text)

    async def test_maintenance_empty_search_keeps_its_query_and_exposes_the_full_profile(self):
        async with self.web() as web:
            query = 'Why did our technician visit leave the asset unavailable?'
            response = await web.get('/search', params={
                'q': query, 'topic': 'maintenance-field-service', 'kind': 'pattern',
                'snapshot': self.snapshot})
            self.assertEqual(200, response.status_code)
            page = SearchHTML(response.text)
            self.assertEqual([], page.cards)
            self.assertEqual(query, page.inputs['q']['value'])
            self.assertIn('does not include every method', response.text)
            guide = next(link for link in page.links if urlsplit(link).path == '/unit/OM.G12')
            self.assertEqual([self.snapshot], parse_qs(urlsplit(guide).query)['snapshot'])
            reading = await web.get(guide)
            self.assertEqual(200, reading.status_code)
            self.assertIn('Maintenance and Field Service Operations', reading.text)

    async def test_scheduled_service_search_keeps_russian_wording_and_offers_a_guide_when_filters_cannot_help(self):
        async with self.web() as web:
            query = 'Можно ли принять клиента без записи перед следующим приёмом?'
            response = await web.get('/search', params={
                'q': query, 'topic': 'scheduled-walk-in-service', 'kind': 'pattern',
                'snapshot': self.snapshot})
            self.assertEqual(200, response.status_code)
            page = SearchHTML(response.text)
            self.assertEqual([], page.cards)
            self.assertEqual(query, page.inputs['q']['value'])
            self.assertIn('does not include every method', response.text)
            guide = next(link for link in page.links if urlsplit(link).path == '/unit/OM.G15')
            self.assertEqual([self.snapshot], parse_qs(urlsplit(guide).query)['snapshot'])
            reading = await web.get(guide)
            self.assertEqual(200, reading.status_code)
            self.assertIn('Scheduled and Walk-in Service Operations', reading.text)
            self.assertIn('Removing filters alone gives no matches', response.text)
            self.assertFalse(any(parse_qs(urlsplit(link).query).get('q') == [query] for link in page.links))
            self.assert_pinned_links(page)

    async def test_former_plant_catalogue_link_shows_the_manufacturing_guide(self):
        async with self.web() as web:
            response = await web.get('/publication/AOM.Library', params={
                'topic': 'plant-warehouse-operations', 'snapshot': self.snapshot})
            self.assertEqual(200, response.status_code, response.text)
            self.assertIn("covered by Manufacturing Operations", response.text)
            self.assertEqual(["OM.G10"], SearchHTML(response.text).cards)

    async def test_mcp_situation_choices_are_pinned_and_keep_case_wording_out_of_guidance(self):
        async with self.session() as client:
            descriptions = {tool.name: tool.description for tool in (await client.list_tools()).tools}
            self.assertEqual(8, len(descriptions))
            for tool in ('get_table_of_contents', 'search'):
                self.assertIn('situation_entries', descriptions[tool])
            catalog = await client.call_tool('get_table_of_contents', {
                'publication': 'AOM.Library', 'expected_snapshot': self.snapshot})
            menu = self.payload(catalog)['data']['situation_entries']
            for query, key in [('glacier-marker', 'data'), ('context ' * 35, 'error')]:
                response = await client.call_tool('search', {'query': query, 'expected_snapshot': self.snapshot})
                body = self.payload(response)
                self.assertEqual(menu, body[key]['situation_entries'])
                self.assertIn(key + '.situation_entries', body['client_guidance'])
                self.assertNotIn(query, body['client_guidance'])
            for choice in menu['choices']:
                request = choice['request']
                read = await client.call_tool(request['tool'], request['arguments'])
                self.assertFalse(read.is_error)
                read_body = self.payload(read)
                self.assertEqual(self.snapshot, read_body['snapshot'])
                self.assertTrue(read_body['data']['complete'])

    async def test_mcp_search_shows_pattern_fit_and_conditional_continuations(self):
        schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())
        selection = json.loads((ROOT / 'selections/public.json').read_text())
        materials = {u['metadata']['id']: u['metadata'] for u in selection['units']}
        async with self.session() as client:
            async def search(query, **arguments):
                response = await client.call_tool('search', {
                    'query': query, 'expected_snapshot': self.snapshot, **arguments})
                self.assertFalse(response.is_error)
                value = self.payload(response)
                self.assertEqual([], validate(value, schema['$defs']['response'], schema))
                return value['data']

            for source in (m for m in materials.values() if m['kind'] == 'pattern'):
                uid = source['id']
                with self.subTest(unit=uid):
                    row, = (await search(uid))['results']
                    expected = {'when': source['applicability'], 'work_product': source['receiving_result']}
                    onward = [r for r in source['relations'] if r['relation_type'] == 'continues_with']
                    if (len(onward) == 1 and onward[0]['target'] in materials and
                            materials[onward[0]['target']]['publication'] == source['publication']):
                        expected['continuation'] = {key: onward[0][key] for key in
                                                    ('target', 'condition', 'result', 'reuse_or_stop')}
                    self.assertEqual(expected, row['method_fit'])

            handoffs = (await search('QA result handoff', limit=3))['results']
            compact = next(row for row in handoffs if row['id'] == 'OM.P15')
            self.assertNotIn('continuation', compact['method_fit'])
            single, = (await search('OM.P14'))['results']
            self.assertEqual('OM.P15', single['method_fit']['continuation']['target'])
            full, = (await search('OM.P15', detail_level='full'))['results']
            self.assertEqual(compact['method_fit'], full['method_fit'])
            guide, = (await search('OM.G04'))['results']
            self.assertNotIn('method_fit', guide)

            first_two = (await search('work', kind='pattern', limit=2))['results']
            first = await search('work', kind='pattern', limit=1)
            second = await search('work', kind='pattern', limit=1, cursor=first['next_cursor'])
            self.assertEqual(first_two, first['results'] + second['results'])

    async def test_mcp_exposes_bounds_and_typed_recovery_guidance(self):
        async with self.session() as client:
            tools = await client.list_tools()
            search = next(tool for tool in tools.tools if tool.name == 'search')
            for text in ('512', '32', '4096', 'error.recovery', 'data.filter_context', 'personal data'):
                self.assertIn(text, search.description)
            query_schema = search.input_schema['properties']['query']
            self.assertEqual([], validate('z' * 4096, query_schema, {}))
            self.assertTrue(validate('z' * 4097, query_schema, {}))
            query = 'z' * 513
            response = await client.call_tool('search', {
                'query': query, 'topic': 'software-operations', 'expected_snapshot': self.snapshot})
            self.assertTrue(response.is_error)
            result = self.payload(response)
            self.assertEqual(self.snapshot, result['snapshot'])
            self.assertEqual('query_limit_exceeded', result['error']['details']['reason'])
            self.assertFalse(result['error']['details']['search_executed'])
            self.assertIsNone(result['error']['recovery']['effective_query'])
            self.assertEqual(1, len(response.content))
            hint = result['client_guidance']
            self.assertIn('no search was run', hint)
            self.assertIn('error.recovery', hint)
            self.assertIn('general operational terms without personal data', hint)
            self.assertNotIn('No matches', hint)
            self.assertNotIn(query, hint)
            normal = await client.call_tool('search', {
                'query': 'work request', 'topic': 'software-operations', 'expected_snapshot': self.snapshot})
            self.assertFalse(normal.is_error)
            normal_body = self.payload(normal)
            self.assertTrue(normal_body['data']['results'])
            self.assertIn('data.filter_context', normal_body['client_guidance'])
            self.assertNotIn('No matches', normal_body['client_guidance'])


if __name__ == '__main__':
    unittest.main()
