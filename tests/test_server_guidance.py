from aom.mcp_adapter import TOOL_TITLES
"""No-skill protocol checks; delivery is distinct from model behavior."""
from contextlib import asynccontextmanager
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
from aom.admission import record_disposition
from aom.build import build
from aom.store import activate
from scripts.check_engineering_contracts import validate
SDK = importlib.util.find_spec('mcp') is not None and importlib.util.find_spec('httpx2') is not None
if SDK:
    import httpx2
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from mcp.client.streamable_http import streamable_http_client
    from aom.hosting import PublicHosting
    from aom.server import create_app
ROOT = Path(__file__).resolve().parents[1]

@unittest.skipUnless(SDK, 'Install serving dependencies for actual no-skill transport checks.')
class ServerGuidanceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.source = self.root/'source'
        shutil.copytree(ROOT, self.source, ignore=shutil.ignore_patterns('.git','skills','__pycache__'))
        self.assertFalse((self.source/'skills').exists())
        self.store = self.root/'store'
        self.snapshot = build(self.source, Path('selections/public.json'), self.store)['snapshot']
        activate(self.store, self.snapshot, None)
        self.origin = 'https://library.example'
        self.app = create_app(self.store, public=PublicHosting(self.origin, burst=1000, rate_per_second=1000))
    @asynccontextmanager
    async def session(self, app=None, origin=None):
        app = app or self.app; origin = origin or self.origin
        async with app.router.lifespan_context(app):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=origin) as http:
                async with streamable_http_client(origin+'/mcp', http_client=http) as (read, write):
                    async with ClientSession(read,write) as client:
                        initialized = await client.initialize()
                        yield client, initialized
    def args(self):
        return dict(publication='AOM.Library', section='OM.G05', expected_snapshot=self.snapshot)
    def data(self, response):
        self.assertIsNone(response.structured_content)
        self.assertEqual(1, len(response.content))
        return json.loads(response.content[0].text)
    async def test_http_bootstrap_complete_read_without_skills(self):
        async with self.session() as (client,init):
            self.assertEqual('AOM Handbook', init.server_info.name)
            self.assertEqual('AOM Handbook', init.server_info.title)
            self.assertIn('OM.G05', init.instructions)
            self.assertIn('return it populated with known case facts', init.instructions)
            self.assertIn('Suggest one next step unprompted', init.instructions)
            status = await client.call_tool('get_corpus_status', {})
            status_body = self.data(status)
            self.assertEqual(self.snapshot, status_body['snapshot'])
            self.assertIn('Client retrieval guidance', status_body['client_guidance'])
            self.assertIn('editorial_guidance', status_body)
            response = await client.call_tool('read_section', self.args()); data = self.data(response)['data']
            self.assertIn('Write the known values in the product itself', data['text'])
            self.assertIn('the smallest check that can settle it', data['text'])
            self.assertIn('start the inquiry record in this answer', data['text'])
            self.assertEqual(1,len(response.content))
            self.assertTrue(data['complete']); self.assertIsNone(data['next_offset'])
            self.assertEqual((self.source/'corpus/en/overview/using-ai-operations-manager.md').read_bytes(),data['text'].encode())
            self.assertNotIn('validation', self.data(status)['data'])
    async def test_publication_labels_and_application_status(self):
        async with self.session() as (client, init):
            self.assertNotRegex(init.instructions.lower(), r"\b(?:draft|preview)\b")
            self.assertEqual('0.34.1', init.server_info.version)
            status = self.data(await client.call_tool('get_corpus_status', {}))['data']
            self.assertNotRegex(json.dumps(status).lower(), r"draft|preview")
            self.assertEqual({'available_units': 55, 'required_units': 55}, status['completeness'])
            self.assertNotIn('validation', status)
            pubs = self.data(await client.call_tool('list_publications', {}))['data']['publications']
            self.assertEqual([{'id': 'AOM.Library', 'title': 'Applied Operations Management Handbook for Knowledge Workers',
                              'version': '0.34.1', 'language': 'en'}], pubs)
            tools = await client.list_tools()
            for tool in tools.tools:
                self.assertEqual(TOOL_TITLES[tool.name], tool.title)
                self.assertNotRegex(tool.title.lower(), r"\b(?:draft|preview)\b")
                self.assertNotRegex(tool.description.lower(), r"\b(?:draft|preview)\b")
                if tool.name == 'search':
                    self.assertNotIn('russian', tool.description.lower())
                    self.assertIn('For an English situation, inspect data.situation_suggestions separately', tool.description)
            contents = self.data(await client.call_tool('get_table_of_contents', {
                'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}))['data']['sections']
            self.assertEqual(55, len(contents))
            g05_card = next(u for u in contents if u['id'] == 'OM.G05')
            self.assertEqual('Using AOM Handbook', g05_card['title'])
            for unit in contents:
                result = self.data(await client.call_tool('read_section', {
                    'publication': 'AOM.Library', 'section': unit['id'],
                    'expected_snapshot': self.snapshot}))['data']
                self.assertTrue(result['complete'])
                self.assertIn('editorial_status: published', result['text'])
                header, body = result['text'].split('---', 2)[1:]
                self.assertNotRegex(header.lower(), r"(?m)^(?:editorial_status|distribution):.*\b(?:draft|preview)\b")
                # A draft PRD can be a work product within a published method.
                self.assertNotRegex(body.lower(), r"(?im)^(?:#{1,6}\s+)?(?:publication status|editorial status|status)\s*:\s*(?:draft|preview)\b")

    async def test_search_and_read_result_patterns_and_causal_models_without_skills(self):
        queries = {
            'What counts as done?': 'OM.P03',
            'Can we accept this result and close the work?': 'OM.P11',
            'rework': 'OM.M01',
            'missing scope': 'OM.M04',
            'manual fallback': 'OM.M07',
            'automation review': 'OM.M08',
        }
        async with self.session() as (client, _):
            for query, uid in queries.items():
                with self.subTest(query=query):
                    page = self.data(await client.call_tool('search', {
                        'query': query, 'expected_snapshot': self.snapshot}))
                    hit = page['data']['results'][0]
                    self.assertEqual(uid, hit['id'])
                    args = {'expected_snapshot': page['snapshot']}
                    if hit['kind'] == 'pattern':
                        result = await client.call_tool('read_pattern', {**args, 'pattern_id': uid})
                    else:
                        result = await client.call_tool('read_section', {
                            **args, 'publication': hit['citation']['publication'], 'section': uid})
                    item = self.data(result)['data']
                    self.assertEqual(uid, item['id'])
                    self.assertTrue(item['complete'])
                    self.assertIn('**Constructed example.**', item['text'])

    async def test_proposed_change_asks_the_user_about_improvement_before_method_selection(self):
        async with self.session() as (client, initialized):
            self.assertIn('For a proposed change or fix, ask for consequences and scale of improvement first', initialized.instructions)
            self.assertIn('skip for descriptions, metrics or acceptance', initialized.instructions)
            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
            catalogue = self.data(await client.call_tool('get_table_of_contents', args))['data']
            choices = catalogue['situation_entries']['choices']
            request = next(row['request'] for row in choices if row['label'] == 'Check a proposed change')
            opened = self.data(await client.call_tool(request['tool'], request['arguments']))
            self.assertEqual(self.snapshot, opened['snapshot'])
            self.assertTrue(opened['data']['complete'])
            proposal = opened['data']['text']
            usage = self.data(await client.call_tool('read_section', {
                **args, 'section': 'OM.G05:choose-a-supported-continuation'}))['data']['text']
            for section, passage in (('proposal', proposal), ('usage', usage)):
                with self.subTest(section=section):
                    ask = passage.index('Ask the user directly')
                    wait = passage.index('Wait for their answer before selecting')
                    self.assertIn('how many more', passage[ask:wait].lower())
                    self.assertIn('?', passage[ask:wait])
                    self.assertLess(wait, passage.index('Show what the answer changes'))

    async def test_guide_and_bootstrap_require_target_reads_before_first_turn_reply(self):
        async with self.session() as (client, initialized):
            status = await client.call_tool('get_corpus_status', {})
            retrieval_hint = self.data(status)['client_guidance']
            self.assertLess(len(retrieval_hint), 1200)
            self.assertLessEqual(len(initialized.instructions.encode('utf-8')), 3300)
            for surface in (initialized.instructions, retrieval_hint):
                self.assertNotIn('Turn 1: build from chat facts', surface)
                self.assertIn('Applied Operations Management Handbook (AOM).', surface)
                self.assertIn('See TOC scenarios.', surface)
                self.assertIn('OM.G05 is a router only', surface)
                self.assertLess(surface.index('OM.G05 is a router only'),
                                surface.index('return it populated with known case facts'))
                self.assertIn('read_section(publication="AOM.Library", '
                              'section="OM.G04:start-proposed-change", expected_snapshot=...)', surface)
                self.assertIn('copy its route IDs', surface)
                for required_ref in ('OM.P16', 'OM.P06', 'OM.G04:start-proposed-change',
                                     'OM.G09:release-decision', 'OM.G07',
                                     'get_table_of_contents(unit="OM.G09")',
                                     'route="OM.G04"', 'See data.situation_entries.'):
                    with self.subTest(required_ref=required_ref):
                        self.assertIn(required_ref, surface)

            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
            full_guide = self.data(await client.call_tool('read_section', {**args, 'section': 'OM.G05'}))['data']['text']
            lead_in = full_guide.split('<a id="OM.G05:choose-a-scenario"></a>', 1)[0]
            self.assertIn('navigation router only', lead_in)
            self.assertIn('never answer an operating question from `OM.G05` alone', lead_in)
            self.assertIn('read_materials', lead_in)
            self.assertIn('read_pattern', lead_in)
            self.assertIn('read_section', lead_in)

            plan_work = self.data(await client.call_tool('read_section', {
                **args, 'section': 'OM.G05:plan-work'}))['data']['text']
            self.assertIn('first read the complete method `OM.P16`', plan_work)
            self.assertIn('without stopping to ask about connecting a calendar or task tracker', plan_work)

            profile_section = self.data(await client.call_tool('read_section', {
                **args, 'section': 'OM.G05:choose-the-operating-profile'}))['data']['text']
            self.assertIn('unit: "OM.G09"', profile_section)
            self.assertIn('OM.G09:release-decision', profile_section)
            self.assertIn('OM.G07:software-configuration-and-release-candidate', profile_section)
            self.assertIn('without asking a scale-of-improvement stop-question', profile_section)
            g09_toc = self.data(await client.call_tool('get_table_of_contents', {
                **args, 'unit': 'OM.G09'}))['data']
            self.assertIn('OM.G09:release-decision', {item['id'] for item in g09_toc['sections']})

            continuation = self.data(await client.call_tool('read_section', {
                **args, 'section': 'OM.G05:choose-a-supported-continuation'}))['data']['text']
            self.assertIn('must first read [Check a proposed change]', continuation)
            self.assertIn('OM.G04:start-proposed-change', continuation)
            self.assertIn('immediately read the complete method `OM.P06`', continuation)
            self.assertIn('do not block its reading with a scale-of-improvement question', continuation)

    async def test_profile_contents_connect_to_conditional_reading(self):
        async with self.session() as (client, _):
            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
            for guide, anchor, cue, text in (
                ('OM.G16', 'OM.G16:parties-and-authority', 'accept the actual case result',
                 'who can accept the actual result under the current rule'),
            ):
                with self.subTest(guide=guide):
                    response = self.data(await client.call_tool('get_table_of_contents', {**args, 'unit': guide}))
                    self.assertIn(cue, response['client_guidance'])
                    section = next(item for item in response['data']['sections'] if item['id'] == anchor)
                    self.assertEqual({'tool': 'read_section', 'arguments': {**args, 'section': anchor}},
                                     section['request'])
                    request = section['request']
                    read = self.data(await client.call_tool(request['tool'], request['arguments']))
                    self.assertTrue(read['data']['complete'])
                    self.assertIn(text, read['data']['text'])

    async def test_follow_the_unexplained_outcome_to_a_decision_about_checking(self):
        async with self.session() as (client, _):
            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}

            async def read(section):
                result = self.data(await client.call_tool('read_section', {**args, 'section': section}))
                self.assertEqual(self.snapshot, result['snapshot'])
                self.assertTrue(result['data']['complete'])
                return result['data']['text']

            entry = await read('OM.G04:start-observation')
            generation = 'OM.P06:unexplained-outcome'
            value = 'OM.P16:value-of-a-check'
            self.assertIn(generation, entry)
            self.assertIn(value, entry)
            compare = await read(generation)
            self.assertIn('which explanation survived for which lots', compare)
            self.assertIn(value, compare)
            check = await read(value)
            self.assertIn('including an inconclusive one', check)
            self.assertIn('After recovery, make a separate decision', check)
            self.assertIn('Keep mandatory checks in force', check)

    async def test_optional_fpf_routes_are_readable_from_a_standalone_client(self):
        async with self.session() as (client, _):
            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
            route = 'OM.G17:when-to-use-fpf-tools'
            sources = 'OM.G08:AOM-FPF-METHOD-ROUTES-2026-12-01'

            async def read(section):
                result = self.data(await client.call_tool('read_section', {**args, 'section': section}))
                self.assertEqual('ok', result['status'])
                self.assertTrue(result['data']['complete'])
                return result['data']['text']

            instructions = await read(route)
            bibliography = await read(sources)
            for method in ('C.22.2', 'PSDA.1', 'PSDA.2', 'C.28.CM', 'RMP.5', 'OPS.3', 'SIE.4', 'MA.2', 'OPS.16'):
                with self.subTest(method=method):
                    self.assertIn(method, instructions)
                    self.assertIn('https://fpf.tools/' + method, bibliography)
            self.assertIn('once during problem framing, without waiting for the user to ask', instructions)
            self.assertIn('continue with AOM', instructions)
            self.assertIn('If a connected FPF tool fails', instructions)
            framing = await read('OM.G04:frame-the-problem')
            self.assertIn('A first **problem statement**', framing)
            self.assertIn('in their own words before choosing a remedy', framing)
            self.assertIn('even if the person only described events', framing)
            usage = await read('OM.G05:choose-a-supported-continuation')
            for passage in (framing, usage):
                self.assertLess(passage.index('After the episode, ask about consequences.'),
                                passage.index('Before choosing a method, ask about the scale of possible improvement.'))
            for section, text in ((route, instructions), (sources, bibliography)):
                with self.subTest(section=section):
                    row = next(line for line in text.splitlines()
                               if line.startswith('|') and 'OPS.3' in line)
                    for term in ('OPS.Reference §4', 'identity rule', 'receiving use',
                                 'who uses the count for which decision', 'G02', 'convention'):
                        self.assertIn(term, row)
            for guide in ('OM.G04', 'OM.G09'):
                self.assertIn('#' + route + ')', await read(guide))
            self.assertEqual(8, len((await client.list_tools()).tools))

    async def test_tool_route_when_initialize_instructions_are_ignored(self):
        async with self.session() as (client,_):
            discovered = await client.list_tools(); self.assertEqual(8,len(discovered.tools))
            for tool in discovered.tools:
                self.assertIn('OM.G05',tool.description); self.assertIn('get_corpus_status',tool.description)
                self.assertTrue(tool.annotations.read_only_hint)
            self.assertEqual('ok',self.data(await client.call_tool('read_section',self.args()))['status'])

    async def test_clients_can_preserve_optional_related_method_requests(self):
        async with self.session() as (client, initialized):
            tools = (await client.list_tools()).tools
            toc = next(tool for tool in tools if tool.name == 'get_table_of_contents')
            self.assertIn('data.related_methods', toc.description)
            self.assertIn('Publication menus may include', toc.description)
            for name, guidance in (('initialize', initialized.instructions),
                                   ('get_table_of_contents', toc.description)):
                with self.subTest(surface=name):
                    for term in ('selecting fields', 'related_methods', 'link context or authored condition',
                                 'complete request', 'publication', 'expected_snapshot'):
                        self.assertIn(term, guidance)
                    self.assertRegex(guidance, r'Follow a related-method request only if it applies\b')
                    self.assertRegex(guidance, r'\bnext_request continues the selected reading\b')
                    self.assertNotRegex(guidance, r'(?i)\b(?:follow|read|execute)\s+(?:all|every)\s+related')

            public = self.data(await client.call_tool('get_table_of_contents', {
                'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}))
            self.assertEqual('ok', public['status'])
            self.assertTrue(public['data']['situation_entries'])
            self.assertEqual(23, len(public['data']['scenarios']))

        subset = self.root / 'subset'
        snapshot = build(ROOT / 'examples/i1/s1', Path('selection.json'), subset)['snapshot']
        activate(subset, snapshot, None)
        async with self.session(create_app(subset), 'http://localhost:8765') as (client, _):
            example = self.data(await client.call_tool('get_table_of_contents', {
                'publication': 'FIX.LIBRARY', 'expected_snapshot': snapshot}))
            self.assertEqual('ok', example['status'])
            self.assertTrue(example['data']['sections'])
            self.assertNotIn('situation_entries', example['data'])
            self.assertNotIn('scenarios', example['data'])

    async def test_three_first_use_choices_are_discoverable_without_skills(self):
        async with self.session() as (client, initialized):
            discovered = await client.list_tools()
            status_tool = next(tool for tool in discovered.tools if tool.name == 'get_corpus_status')
            status = await client.call_tool('get_corpus_status', {})
            status_body = self.data(status)
            self.assertNotIn('startup', status_body['data'])
            for surface in (initialized.instructions, status_tool.description, status_body['client_guidance']):
                choices = ['plan personal or team work', 'answer a question about work in progress',
                           'prepare a case review with colleagues or a client']
                positions = [surface.index(choice) for choice in choices]
                self.assertEqual(sorted(positions), positions)
                self.assertIn('Handle specific requests directly', surface)
                self.assertIn('include_guide=true', surface)

    async def test_software_operations_route_is_discoverable_without_a_skill(self):
        async with self.session() as (client, init):
            status = await client.call_tool('get_corpus_status', {})
            status_body = self.data(status)
            snapshot = status_body['snapshot']
            for instructions in (init.instructions, status_body['client_guidance']):
                self.assertIn('OM.G09', instructions)
                self.assertIn('Software Operations', instructions)
                self.assertIn('software delivery', instructions.lower())
                self.assertIn('other domains', instructions.lower())
                self.assertIn('OM.G04', instructions)

            args = {'publication': 'AOM.Library', 'expected_snapshot': snapshot}
            usage = self.data(await client.call_tool('read_section', {**args, 'section': 'OM.G05'}))['data']
            self.assertTrue(usage['complete'])
            usage_body = usage['text'].split('---', 2)[-1]
            self.assertIn('OM.G09', usage_body)
            self.assertIn('OM.G04', usage_body)

            profile = self.data(await client.call_tool('read_section', {**args, 'section': 'OM.G09'}))['data']
            self.assertTrue(profile['complete'])
            source = self.source / 'corpus/en/overview/software-operations.md'
            self.assertEqual(source.read_bytes(), profile['text'].encode())
            self.assertEqual('OM.G09', profile['unit']['id'])
            self.assertEqual('en', profile['language'])
            for role in ('Project Manager', 'Delivery Manager', 'Operations Manager'):
                self.assertIn(role, profile['text'])
            # A user needs to know who owns the next operation after a handoff.
            meta_request = profile['metadata_request']
            profile_meta = self.data(await client.call_tool(meta_request['tool'], meta_request['arguments']))['data']
            route = next(link for link in profile_meta['unit']['relations'] if link['target'] == 'OM.P15')
            self.assertIn(route['target'], profile['text'].split('---', 2)[-1])
            handoff = self.data(await client.call_tool('read_pattern', {
                'pattern_id': route['target'], 'expected_snapshot': snapshot}))['data']
            self.assertTrue(handoff['complete'])
            self.assertEqual('OM.P15', handoff['unit']['id'])

    async def test_software_subprofiles_are_optional_pinned_reads_under_the_domain(self):
        async with self.session() as (client, init):
            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
            response = self.data(await client.call_tool('get_table_of_contents', args))
            schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())
            self.assertEqual([], validate(response, schema['$defs']['response'], schema))
            profiles = {row['id']: row for row in response['data']['profiles']}
            self.assertEqual(len(profiles), 2)
            software = profiles.pop('software-operations')
            self.assertEqual(['What can we promise this customer?',
                              'Should we invest in a change for this customer group?',
                              'How should we use flow and DORA metrics?'],
                             [row['question'] for row in software['subprofiles']])
            kinds = response['data']['facets']['kinds']
            self.assertEqual('Worked examples', next(row['label'] for row in kinds if row['value'] == 'case'))
            self.assertEqual('OM.G09', software['request']['arguments']['section'])
            self.assertFalse(any('subprofiles' in row for row in profiles.values()))
            self.assertEqual(['OM.G13', 'OM.G14', 'OM.G18'], [row['request']['arguments']['section']
                                                              for row in software['subprofiles']])
            for choice in software['subprofiles']:
                request = choice['request']
                uid = request['arguments']['section']
                self.assertIn(uid, init.instructions)
                self.assertEqual({'tool': 'read_section', 'arguments': {**args, 'section': uid}}, request)
                read = self.data(await client.call_tool(request['tool'], request['arguments']))
                self.assertEqual(self.snapshot, read['snapshot'])
                self.assertTrue(read['data']['complete'])
                self.assertEqual(choice['label'], read['data']['unit']['title'])

    async def test_software_decisions_have_one_source_and_open_identical_pinned_readings(self):
        from tests.test_information_hosting import ReaderHTML
        from urllib.parse import urlsplit, parse_qs

        schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())
        args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
        async with self.session() as (client, _), httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=self.app), base_url=self.origin) as web:
            catalogue = self.data(await client.call_tool('get_table_of_contents', args))
            profile = next(p for p in catalogue['data']['profiles'] if p['id'] == 'software-operations')
            req = profile['overview']
            overview = self.data(await client.call_tool(req['tool'], req['arguments']))
            self.assertEqual([], validate(overview, schema['$defs']['response'], schema))
            entries = overview['data']['decision_entries']
            questions = {e['request']['arguments']['section']: e['label'] for e in entries}
            for subprofile, entry in zip(profile['subprofiles'],
                                         ['OM.G13:commitment', 'OM.G14:product-investment', 'OM.G18'], strict=True):
                self.assertEqual(subprofile['question'], questions[entry])
                self.assertEqual(subprofile['request']['arguments']['section'], entry.split(':')[0])
            self.assertLess(len(overview['data']['text']), 3000)
            self.assertEqual({
                'OM.G13:commitment', 'OM.G14:product-investment', 'OM.G14:product-operations',
                'OM.G13:requirement-change', 'OM.G18', 'OM.G09:choose-what-to-track', 'OM.G09:sprint-scope',
                'OM.G09:release-quality', 'OM.G14:assistant-action',
                'OM.G13:replan-delivery', 'OM.G13:programme-milestone',
                'OM.G09:architecture-transition', 'OM.G09:release-decision',
                'OM.G09:technical-debt', 'OM.G09:compare-teams',
                'OM.G09:portfolio-dependencies', 'OM.G09:identify-the-result',
                'OM.G09:incident-priority', 'OM.G09:buffers', 'OM.G09:team-decision-rights',
                'OM.P21', 'OM.P08', 'OM.P15'}, {e['request']['arguments']['section'] for e in entries})
            partial = self.data(await client.call_tool(req['tool'], {**req['arguments'], 'limit': 50}))
            self.assertNotIn('decision_entries', partial['data'])
            home = ReaderHTML()
            home.feed((await web.get('/')).text)
            url = next(link for link in home.links if urlsplit(link).path == '/software-operations')
            self.assertEqual([self.snapshot], parse_qs(urlsplit(url).query)['snapshot'])
            portal = ReaderHTML()
            page = await web.get(url)
            self.assertEqual(200, page.status_code)
            portal.feed(page.text)
            self.assertIn('Shared AOM methods', page.text)
            for choice in entries:
                target = choice['request']
                self.assertIn(choice['label'], overview['data']['text'])
                self.assertIn(choice['result'], overview['data']['text'])
                link = portal.href_for(choice['label'])
                self.assertEqual([self.snapshot], parse_qs(urlsplit(link).query)['snapshot'])
                self.assertEqual(self.snapshot, target['arguments']['expected_snapshot'])
                read = self.data(await client.call_tool(target['tool'], target['arguments']))['data']
                self.assertTrue(read['complete'])
                self.assertEqual(choice['kind'], read['kind'])
                rendered = ReaderHTML()
                rendered.feed((await web.get(link)).text)
                self.assertEqual(read['text'], ''.join(rendered.canonical))
            self.assertEqual(409, (await web.get('/software-operations?snapshot=' + '0' * 64)).status_code)
            self.assertEqual(400, (await web.get('/software-operations?task=example')).status_code)

    async def test_release_wait_entry_opens_the_team_decision_in_both_channels(self):
        from tests.test_information_hosting import ReaderHTML
        from urllib.parse import urlsplit, parse_qs

        entry = 'OM.G04:release-waits'
        section = 'OM.G09:team-decision-rights'
        args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
        async with self.session() as (client, _), httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=self.app), base_url=self.origin) as web:
            for query, expected in (('every release waits for the manager', entry),
                                    ('organizational architecture', section)):
                result = self.data(await client.call_tool('search', {
                    'expected_snapshot': self.snapshot, 'query': query}))['data']
                self.assertIn(expected, [hit.get('matching_section', {}).get('id')
                                         for hit in result['results']])
            start = self.data(await client.call_tool('read_section', {**args, 'section': entry}))['data']
            self.assertIn('software-operations.md#' + section, start['text'])
            page = ReaderHTML()
            page.feed((await web.get('/unit/' + entry, params={'snapshot': self.snapshot})).text)
            link, = {href for href in page.links if urlsplit(href).path == '/unit/' + section}
            self.assertEqual([self.snapshot], parse_qs(urlsplit(link).query)['snapshot'])
            target = self.data(await client.call_tool('read_section', {**args, 'section': section}))['data']
            self.assertTrue(target['complete'])
            for ref in ('CIO-TAMEFLOW-2014', 'FPF-OCE7-9d38fbf'):
                self.assertIn('source:' + ref, target['citation']['source_refs'])
            page = ReaderHTML()
            page.feed((await web.get(link)).text)
            self.assertEqual(target['text'], ''.join(page.canonical))
            for action in ('request restoration', 'obtain the manager', 'Hold this release'):
                self.assertIn(action, target['text'])

    async def test_subset_offers_only_the_software_subprofile_it_can_read(self):
        selection = json.loads((self.source / 'selections/public.json').read_text())
        product = next(unit for unit in selection['units'] if unit['metadata']['id'] == 'OM.G14')
        selection['units'].remove(product)
        selection['unavailable_entries'].append({
            'id': 'OM.G14', 'kind': 'guide', 'status': 'unavailable', 'reason': 'Omitted in this edition.'})
        path = Path('subset-selection.json')
        (self.source / path).write_text(json.dumps(selection))
        snapshot = build(self.source, path, self.store)['snapshot']
        activate(self.store, snapshot, self.snapshot)
        async with self.session() as (client, _):
            args = {'publication': 'AOM.Library', 'expected_snapshot': snapshot}
            catalogue = self.data(await client.call_tool('get_table_of_contents', args))['data']
            software = next(row for row in catalogue['profiles'] if row['id'] == 'software-operations')
            project, telemetry = software['subprofiles']
            self.assertEqual({**args, 'section': 'OM.G13'}, project['request']['arguments'])
            self.assertEqual({**args, 'section': 'OM.G18'}, telemetry['request']['arguments'])
            missing = self.data(await client.call_tool('read_section', {**args, 'section': 'OM.G14'}))
            self.assertEqual('unavailable', missing['error']['code'])
        async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app), base_url=self.origin) as web:
            page = await web.get('/')
            overview = '/software-operations?snapshot=' + snapshot
            self.assertIn(overview, page.text)
            self.assertNotIn('/unit/OM.G13?', page.text)
            self.assertNotIn('/unit/OM.G14?', page.text)
            section = await web.get(overview)
            self.assertIn('/unit/OM.G09?', section.text)
            self.assertIn('/unit/OM.G13?', section.text)
            self.assertIn('/unit/OM.G18?', section.text)
            self.assertIn('/unit/OM.G13:commitment?', section.text)
            self.assertNotIn('/unit/OM.G14', section.text)

    async def test_work_item_decisions_are_reachable_from_the_software_profile(self):
        async with self.session() as (client, _):
            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
            entry = 'OM.G09:choose-what-to-track'
            catalogue = self.data(await client.call_tool('get_table_of_contents', args))
            profile = next(p for p in catalogue['data']['profiles'] if p['id'] == 'software-operations')
            overview = self.data(await client.call_tool(profile['overview']['tool'], profile['overview']['arguments']))
            decision = next(item for item in overview['data']['decision_entries']
                            if item['request']['arguments']['section'] == entry)
            guide = self.data(await client.call_tool(decision['request']['tool'], decision['request']['arguments']))['data']
            self.assertTrue(guide['complete'])
            method_table = self.data(await client.call_tool('read_section', {
                **args, 'section': 'OM.G09:choose-the-method'}))['data']
            self.assertIn('#' + entry + ')', method_table['text'])
            self.assertIn('../patterns/OM.P04-qualify-the-evidence.md', guide['text'])
            evidence = self.data(await client.call_tool('read_pattern', {
                'pattern_id': 'OM.P04', 'expected_snapshot': self.snapshot}))['data']
            self.assertTrue(evidence['complete'])
            self.assertEqual('OM.P04', evidence['id'])
            targets = {
                'OM.G02:choose-work-item-boundaries',
                'OM.G02:decompose-work-for-the-next-decision',
                'OM.G02:forecast-and-count-after-decomposition',
                'OM.G02:version-group-release-item-and-release-type',
                'OM.G07:flow-unit-work-item-and-work-product',
                'OM.G07:software-configuration-and-release-candidate',
            }
            for target in sorted(targets):
                with self.subTest(section=target):
                    self.assertIn('#' + target + ')', guide['text'])
                    result = self.data(await client.call_tool('read_section', {**args, 'section': target}))['data']
                    self.assertTrue(result['complete'])
                    self.assertEqual(target.split(':')[0], result['parent_unit'])

    async def test_software_profile_serves_action_and_agreement_guidance(self):
        async with self.session() as (client, _):
            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
            contents = self.data(await client.call_tool('get_table_of_contents', {
                **args, 'unit': 'OM.G09'}))['data']
            by_id = {item['id']: item for item in contents['sections']}
            section = 'OM.G09:check-action-and-agreement'
            self.assertIn(section, by_id)
            selected = self.data(await client.call_tool('read_section', {**args, 'section': section}))['data']
            self.assertTrue(selected['complete'])
            citation = by_id[section]['citation']
            self.assertEqual(citation, selected['citation'])
            lines = (self.source / citation['source_path']).read_text().splitlines(keepends=True)
            self.assertEqual(''.join(lines[citation['line_start'] - 1:citation['line_end']]), selected['text'])
            self.assertEqual({**args, 'section': 'OM.G09'}, selected['reading_context']['full_unit'])

            # Protect the contrasting instructions delivered to a client, including
            # what changes when a first step is blocked or the customer has decided.
            text = selected['text']
            for phrase in ('reversible preparation in parallel', 'first step itself, that step waits',
                           'team decisions and customer updates', 'keep a proposed relationship conditional',
                           'Would you accept', 'already confirmed joint acceptance',
                           'work product and its completion criteria', 'the overlap unresolved',
                           'the acceptance record and the message to the recipient'):
                with self.subTest(phrase=phrase):
                    self.assertIn(phrase, text)

    async def test_software_profile_serves_scoped_handoff_and_real_dependency(self):
        async with self.session() as (client, _):
            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
            section = 'OM.G09:handoff-within-scope'
            contents = self.data(await client.call_tool('get_table_of_contents', {
                **args, 'unit': 'OM.G09'}))['data']
            entry = next(item for item in contents['sections'] if item['id'] == section)
            result = self.data(await client.call_tool('read_section', {**args, 'section': section}))['data']
            self.assertTrue(result['complete'])
            self.assertEqual(entry['citation'], result['citation'])
            self.assertEqual({**args, 'section': 'OM.G09'}, result['reading_context']['full_unit'])
            for distinction in ('what exactly can the recipient no longer do',
                                'Record it as their proposal',
                                'Check both texts by substituting a different feasible tool',
                                'When a tool really is mandatory',
                                'Leave adjacent questions out of the handoff criteria',
                                "both the message to the requester and the team's work product",
                                'the designer can take the example and prepare a proof',
                                'before the designer can select the final size',
                                'can still measure the available space'):
                with self.subTest(distinction=distinction):
                    self.assertIn(distinction, result['text'])

    async def test_software_counter_section_distinguishes_processed_and_accepted(self):
        async with self.session() as (client, _):
            args = {'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}
            section = 'OM.G09:check-counter-meaning'
            contents = self.data(await client.call_tool('get_table_of_contents', {
                **args, 'unit': 'OM.G09'}))['data']
            self.assertIn(section, {entry['id'] for entry in contents['sections']})
            result = self.data(await client.call_tool('read_section', {**args, 'section': section}))['data']
            self.assertTrue(result['complete'])
            text = result['text']
            self.assertIn('| Event | Accepted so far | Rejected so far | Remaining to process | Plan minus accepted |', text)
            table = [line.strip('|').split('|') for line in text.splitlines() if line.startswith('|')]
            checkpoints = table[2:]  # Skip the column names and Markdown alignment row.
            plan = 4
            outcomes = [('Before the first file', 0), ('Accept file A', 1),
                        ('Reject file B', 0), ('Accept file C', 1)]
            self.assertEqual(len(outcomes), len(checkpoints))
            accepted = 0
            for processed, ((event, increment), row) in enumerate(zip(outcomes, checkpoints)):
                accepted += increment
                with self.subTest(event=event):
                    self.assertEqual(event, row[0].strip())
                    self.assertEqual([accepted, processed - accepted, plan - processed, plan - accepted],
                                     [int(value) for value in row[1:]])
            for instruction in ('alongside the source events', 'both actual readings before the first event and after every event',
                                'the stored aggregate, the named field in the service response and the displayed value',
                                'even when the screen exactly matches the remaining count',
                                'the last correct and first incorrect values'):
                self.assertIn(instruction, text)

            # Both actions must reach the client on the branch where every test step matched.
            branch = next(paragraph for paragraph in text.split('\n\n')
                          if paragraph.startswith('**If the defect does not reproduce**'))
            for instruction in ('conditions and results of the control run',
                                'expected and observed values at each step',
                                'comparable evidence from the original affected batch',
                                'request its identifier', 'source events and counter readings',
                                'original discrepancy remains unexplained',
                                'person authorised under the team’s policy decides the issue status'):
                with self.subTest(instruction=instruction):
                    self.assertIn(instruction, branch)

            self.assertNotIn('Keep the defect open', branch)
            self.assertIn('agreed definition or acceptance example', text)

    async def test_general_route_survives_an_unavailable_software_profile(self):
        selection = json.loads((self.source / 'selections/public.json').read_text())
        profile = next(unit for unit in selection['units'] if unit['metadata']['id'] == 'OM.G09')
        selection['units'].remove(profile)
        selection['unavailable_entries'].append({
            'id': 'OM.G09', 'kind': 'guide', 'status': 'unavailable',
            'reason': 'This test selection omits the Software Operations profile.'})
        path = Path('subset-selection.json')
        (self.source / path).write_text(json.dumps(selection))
        snapshot = build(self.source, path, self.store)['snapshot']
        activate(self.store, snapshot, self.snapshot)
        async with self.session() as (client, init):
            self.assertIn('profile is unavailable', init.instructions)
            status = self.data(await client.call_tool('get_corpus_status', {}))
            args = {'publication': 'AOM.Library', 'expected_snapshot': status['snapshot']}
            self.assertEqual(snapshot, status['snapshot'])
            catalogue = self.data(await client.call_tool('get_table_of_contents', args))['data']
            self.assertNotIn('OM.G09', {unit['id'] for unit in catalogue['sections']})
            for section in ('OM.G09', 'OM.G09:check-action-and-agreement', 'OM.G09:handoff-within-scope',
                            'OM.G09:check-counter-meaning'):
                missing = self.data(await client.call_tool('read_section', {**args, 'section': section}))
                self.assertEqual('unavailable', missing['error']['code'])
            for uid in ('OM.G05', 'OM.G04'):
                guide = self.data(await client.call_tool('read_section', {**args, 'section': uid}))['data']
                self.assertTrue(guide['complete'])
        async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app), base_url=self.origin) as web:
            home = await web.get('/')
            self.assertEqual(200, home.status_code)
            self.assertNotIn('/unit/OM.G09', home.text)
            self.assertEqual(404, (await web.get('/software-operations')).status_code)

    async def test_saved_citation_survives_removal_from_the_active_catalogue(self):
        selection = json.loads((self.source / 'selections/public.json').read_bytes())
        profile = next(item for item in selection['units'] if item['metadata']['id'] == 'OM.G09')
        selection['units'].remove(profile)
        selection['unavailable_entries'].append({'id': 'OM.G09', 'kind': 'guide', 'status': 'unavailable',
                                                  'reason': 'This test edition omits the profile.'})
        path = Path('subset-selection.json')
        (self.source / path).write_text(json.dumps(selection))
        subset = build(self.source, path, self.store)['snapshot']
        activate(self.store, subset, self.snapshot)
        old = 'e6cd3de81b68a70c8bf3881f3d2a12bef5f4fb63cef4c0b54b7c11e6ddd3c562'
        permit = {'disposition': 'available', 'replacement': None}
        policy = {'editions': {subset: permit, old: permit}, 'revision': 1}
        (self.store / '.release-policy').touch()
        with patch('aom.release_policy._current', return_value=policy):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=self.app), base_url=self.origin) as web:
                result = await web.get('/unit/OM.G09', params={'publication': 'AOM.Library', 'snapshot': old})
                self.assertEqual(409, result.status_code)
                self.assertIn('Open the cited edition', result.text)
                self.assertIn('/corpus/en/overview/software-operations.md', result.text)
                self.assertNotIn('Open the current edition', result.text)

    async def test_empty_search_guidance_and_recovery(self):
        async with self.session() as (client,_):
            for query in ('zebrawidget948152','!!!'):
                response = await client.call_tool('search',dict(query=query,expected_snapshot=self.snapshot))
                result = self.data(response)
                self.assertEqual('ok',result['status']); self.assertEqual([],result['data']['results'])
                self.assertNotIn('guidance',result['data']); self.assertIn('shorter English query',result['client_guidance'])
                self.assertIn('general operational terms without personal data', result['client_guidance'])
                self.assertNotIn(query,result['client_guidance'])
            result = await client.call_tool('search',dict(query='work request',kind='pattern',expected_snapshot=self.snapshot))
            self.assertIn('OM.P02',[x['id'] for x in self.data(result)['data']['results']]); self.assertEqual(1,len(result.content))
            invalid = await client.call_tool('search',dict(query='work request',kind='invalid'))
            self.assertTrue(invalid.is_error); self.assertEqual(1,len(invalid.content))
    async def test_partial_guide_reassembles_canonical_text(self):
        async with self.session() as (client,_):
            complete = self.data(await client.call_tool('read_section',self.args()))['data']
            first = self.data(await client.call_tool('read_section',{**self.args(),'limit':173}))['data']
            self.assertFalse(first['complete'])
            last = self.data(await client.call_tool('read_section',{**self.args(),'offset':first['next_offset']}))['data']
            self.assertTrue(last['complete']); self.assertEqual(complete['text'],first['text']+last['text'])

    async def test_read_pattern_returns_a_replayable_read_for_each_other_kind(self):
        selection = json.loads((self.source / 'selections/public.json').read_text())
        paths = {u['metadata']['id']: self.source / u['path'] for u in selection['units']}
        async with self.session() as (client, _):
            for uid, kind, options in (
                    ('OM.C02', 'case', {}), ('OM.M01', 'model', {}), ('OM.M05', 'model', {}),
                    ('OM.G09', 'guide', {'detail_level': 'compact', 'offset': 17, 'limit': 40}),
                    ('OM.T01', 'tradeoff', {'detail_level': 'full'})):
                with self.subTest(uid=uid):
                    reply = await client.call_tool('read_pattern', {
                        'pattern_id': uid, 'expected_snapshot': self.snapshot, **options})
                    self.assertTrue(reply.is_error)
                    result = self.data(reply)
                    self.assertEqual('error', result['status'])
                    self.assertEqual(self.snapshot, result['snapshot'])
                    error = result['error']
                    self.assertEqual('invalid_argument', error['code'])
                    self.assertEqual({'reason': 'wrong_material_kind', 'expected_kind': 'pattern',
                                      'actual_kind': kind}, error['details'])
                    for word in (uid, kind, 'read_section'):
                        self.assertIn(word, error['message'])
                    request = error['next_request']
                    self.assertEqual({'tool': 'read_section', 'arguments': {
                        'publication': 'AOM.Library', 'section': uid, 'expected_snapshot': self.snapshot,
                        **options}}, request)
                    read = await client.call_tool(request['tool'], request['arguments'])
                    self.assertFalse(read.is_error)
                    result = self.data(read)
                    self.assertEqual(self.snapshot, result['snapshot'])
                    data = result['data']
                    self.assertEqual((uid, kind), (data['id'], data['kind']))
                    body = paths[uid].read_bytes().decode('utf-8')
                    start = options.get('offset', 0)
                    self.assertEqual(body[start:start + options.get('limit', len(body))], data['text'])
                    self.assertEqual('limit' not in options, data['complete'])

    async def test_read_pattern_only_offers_recovery_for_an_available_unit_at_this_snapshot(self):
        async with self.session() as (client, _):
            for uid, snapshot, code in (('OM.UNKNOWN', self.snapshot, 'not_found'),
                                        ('OM.C02', '0' * 64, 'snapshot_mismatch'),
                                        ('OM.P15', self.snapshot, None)):
                with self.subTest(uid=uid):
                    reply = await client.call_tool('read_pattern', {'pattern_id': uid, 'expected_snapshot': snapshot})
                    self.assertEqual(code is not None, reply.is_error)
                    result = self.data(reply)
                    if code is None:
                        self.assertEqual('pattern', result['data']['kind'])
                    else:
                        self.assertEqual(code, result['error']['code'])
                        self.assertNotIn('next_request', result['error'])
                        self.assertNotIn('details', result['error'])

    async def test_changed_guide_and_rollback(self):
        from aom.common import sha256_bytes
        guide = self.source/'corpus/en/overview/using-ai-operations-manager.md'; old = guide.read_bytes()
        guide.write_bytes(old+b'\nSynthetic changed-edition marker.\n')
        path = self.source/'selections/public.json'; selection = json.loads(path.read_text())
        next(u for u in selection['units'] if u['metadata']['id']=='OM.G05')['expected_body_sha256'] = sha256_bytes(guide.read_bytes())
        path.write_text(json.dumps(selection)); changed = build(self.source,Path('selections/public.json'),self.store)['snapshot']
        async with self.session() as (client,_):
            activate(self.store,changed,self.snapshot)
            stale = await client.call_tool('read_section',self.args())
            stale_body = self.data(stale)
            self.assertEqual('snapshot_mismatch',stale_body['error']['code']); self.assertIn('discard the old cursor',stale_body['client_guidance'])
            current = self.data(await client.call_tool('get_corpus_status',{}))['snapshot']
            fresh = self.data(await client.call_tool('read_section',{**self.args(),'expected_snapshot':current}))
            self.assertIn('Synthetic changed-edition marker.',fresh['data']['text'])
            activate(self.store,self.snapshot,changed,rollback=True)
            self.assertEqual(old,self.data(await client.call_tool('read_section',self.args()))['data']['text'].encode())
    async def test_withdrawal_and_public_admission(self):
        async with self.session() as (client,_):
            record_disposition(self.store,self.snapshot,'unavailable',reason='Synthetic test.',decision_ref='test:guide',expected_revision=0)
            response = await client.call_tool('read_section',self.args())
            revoked = self.data(response)
            self.assertEqual('unavailable',revoked['error']['code']); self.assertEqual({'reason': 'snapshot_revoked'}, revoked['error']['details']); self.assertIn('not an empty search',revoked['client_guidance'])
            schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())
            self.assertEqual([], validate(revoked, schema['$defs']['response'], schema))
            internal = build(ROOT/'examples/i1/s1',Path('selection.json'),self.store)['snapshot']
            activate(self.store,internal,self.snapshot)
            blocked = await client.call_tool('get_corpus_status',{})
            self.assertEqual('unavailable',self.data(blocked)['snapshot']); self.assertNotIn(internal,str(blocked)); self.assertNotIn('FIX.',str(blocked))
    async def test_subset_missing_guide_is_explicit(self):
        store = self.root/'subset'; snapshot = build(ROOT/'examples/i1/s1',Path('selection.json'),store)['snapshot']; activate(store,snapshot,None)
        async with self.session(create_app(store),'http://localhost:8765') as (client,init):
            self.assertIn('If this subset lacks the guide',init.instructions)
            response = await client.call_tool('read_section',{**self.args(),'expected_snapshot':snapshot})
            self.assertEqual('not_found',self.data(response)['error']['code'])
            self.assertEqual('ok',self.data(await client.call_tool('read_pattern',dict(pattern_id='FIX.P01',expected_snapshot=snapshot)))['status'])
            mismatch = self.data(await client.call_tool('read_pattern', {
                'pattern_id': 'FIX.M01', 'expected_snapshot': snapshot}))
            request = mismatch['error']['next_request']
            self.assertEqual('FIX.LIBRARY', request['arguments']['publication'])
            model = self.data(await client.call_tool(request['tool'], request['arguments']))['data']
            self.assertEqual(('FIX.M01', 'model'), (model['id'], model['kind']))
    async def test_g07_toc_scenarios_parity_aliases_and_revocation(self):
        from mcp import MCPError

        schema = json.loads((ROOT / 'schemas/application-contract.schema.json').read_text())
        async with self.session() as (client, _):
            toc_tool = next(t for t in (await client.list_tools()).tools if t.name == 'get_table_of_contents')
            self.assertIn('data.scenarios', toc_tool.description)
            toc = self.data(await client.call_tool('get_table_of_contents', {
                'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}))
            self.assertEqual([], validate(toc, schema['$defs']['response'], schema))
            toc_scenarios = toc['data']['scenarios']
            toc_ids = {item['id'] for item in toc_scenarios}
            self.assertEqual(23, len(toc_ids))

            unit_toc = self.data(await client.call_tool('get_table_of_contents', {
                'publication': 'AOM.Library', 'unit': 'OM.G09', 'expected_snapshot': self.snapshot}))
            self.assertNotIn('scenarios', unit_toc['data'])
            route_toc = self.data(await client.call_tool('get_table_of_contents', {
                'publication': 'AOM.Library', 'route': 'OM.G04', 'expected_snapshot': self.snapshot}))
            self.assertNotIn('scenarios', route_toc['data'])

            prompts = (await client.list_prompts()).prompts
            mcp_ids = {p.name.removeprefix('aom-') for p in prompts}
            web_ids = {item['id'] for item in self.app.state.library.list_scenarios(self.snapshot)['scenarios']}
            self.assertEqual(23, len(mcp_ids))
            self.assertEqual(web_ids, mcp_ids)
            self.assertEqual(mcp_ids, toc_ids)

            for alias, canonical in (('aom-plan-work', 'aom-plan-day'),
                                     ('aom-prepare-case-review', 'aom-prep-meeting')):
                with self.subTest(alias=alias):
                    aliased = await client.get_prompt(alias, {'mode': 'demo'})
                    direct = await client.get_prompt(canonical, {'mode': 'demo'})
                    self.assertEqual(direct.messages[0].content.text, aliased.messages[0].content.text)

            sample = toc_scenarios[0]
            entry_read = self.data(await client.call_tool(
                sample['entry_request']['tool'], sample['entry_request']['arguments']))
            self.assertEqual('ok', entry_read['status'])
            self.assertEqual(self.snapshot, entry_read['snapshot'])

            record_disposition(self.store, self.snapshot, 'unavailable',
                               reason='G-07 revocation test.', decision_ref='test:g07-revoke', expected_revision=0)
            revoked_toc = self.data(await client.call_tool('get_table_of_contents', {
                'publication': 'AOM.Library', 'expected_snapshot': self.snapshot}))
            self.assertEqual('unavailable', revoked_toc['error']['code'])
            self.assertEqual({'reason': 'snapshot_revoked'}, revoked_toc['error']['details'])
            self.assertEqual([], validate(revoked_toc, schema['$defs']['response'], schema))
            with self.assertRaises(MCPError):
                await client.list_prompts()

    async def test_unexpected_tool_exception_returns_single_json_error_envelope(self):
        async with self.session() as (client, _):
            with patch.object(self.app.state.library, 'call', side_effect=RuntimeError('secret internal traceback detail')):
                response = await client.call_tool('get_corpus_status', {})
            self.assertTrue(response.is_error)
            self.assertEqual(1, len(response.content))
            raw_text = response.content[0].text
            self.assertNotIn('secret internal traceback detail', raw_text)
            payload = json.loads(raw_text)
            self.assertEqual('error', payload['status'])
            self.assertEqual('unavailable', payload['error']['code'])
            self.assertEqual('get_corpus_status', payload['tool'])
            self.assertEqual('unavailable', payload['snapshot'])

            unknown = await client.call_tool('nonexistent_operation', {})
            self.assertTrue(unknown.is_error)
            self.assertEqual(1, len(unknown.content))
            unknown_payload = json.loads(unknown.content[0].text)
            self.assertEqual('error', unknown_payload['status'])
            self.assertEqual('unavailable', unknown_payload['error']['code'])
            self.assertNotIn('nonexistent_operation', unknown.content[0].text)

    async def test_stdio_without_skill_directory(self):
        params = StdioServerParameters(command=sys.executable,args=['-B','-m','aom','stdio','--store',str(self.store)],cwd=str(self.source))
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as client:
                self.assertIn('OM.G05',(await client.initialize()).instructions)
                self.assertTrue(self.data(await client.call_tool('read_section',self.args()))['data']['complete'])
