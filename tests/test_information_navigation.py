"""Exact authored sections, metadata navigation and old-snapshot compatibility."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from aom.build import build
from aom.common import AOMError, sha256_bytes
from aom.library import Library
from aom.navigation import parse_sections, select_text
from aom.profiles import selection_identity
from aom.snapshot import PUBLIC_LICENSE_PATHS, PUBLIC_SCOPE, PUBLIC_SELECTION_VERSION
from aom.store import activate
from scripts.prepare_internal_selection import parse_metadata, mapped_metadata
from scripts.prepare_public_selection import prepare_selection

ROOT = Path(__file__).resolve().parents[1]
BODY = '''---
ignored: |
  <a id="WRONG:yaml"></a>
  ## Not a section
---
# Fixture

<a id="FIX.P01:first"></a>
<a id="FIX.P01:alias"></a>
## First
Queue needle 🚀 with a condition.

~~~markdown
<a id="WRONG:code"></a>
## Not a boundary
~~~

<a id="FIX.P01:child"></a>
### Child
Keep the exception.

## Unaddressed boundary
This does not belong to First.

<a id="FIX.P01:last"></a>
## Last
Receiving result.
'''


class SectionParserTests(unittest.TestCase):
    def test_addresses_preserve_context_and_exclude_fences_frontmatter(self):
        sections = parse_sections(BODY, 'FIX.P01')
        self.assertEqual(['FIX.P01:first', 'FIX.P01:alias', 'FIX.P01:child', 'FIX.P01:last'], [s['id'] for s in sections])
        first, span = select_text(BODY, 'FIX.P01', 'FIX.P01:first')
        self.assertIn('Keep the exception.', first)
        self.assertNotIn('This does not belong', first)
        self.assertEqual(first, select_text(BODY, 'FIX.P01', 'FIX.P01:alias')[0])
        self.assertEqual(BODY[span['start_character']:span['end_character']], first)
        self.assertEqual(BODY.splitlines()[span['line_start'] - 1], '<a id="FIX.P01:first"></a>')
        self.assertEqual(BODY, select_text(BODY, 'FIX.P01', 'FIX.P01')[0])

    def test_inclusive_range_and_invalid_ranges(self):
        text, _ = select_text(BODY, 'FIX.P01', 'FIX.P01:first', 'FIX.P01:last')
        self.assertTrue(text.endswith('Receiving result.\n'))
        for first, end, code in [('FIX.P01:last','FIX.P01:first','invalid_argument'),
                                 ('FIX.P01:first','FIX.M01:last','invalid_argument'),
                                 ('FIX.P01:first','FIX.P01:absent','not_found'),
                                 ('FIX.P01','FIX.P01:last','invalid_argument')]:
            with self.subTest(first=first, end=end), self.assertRaises(AOMError) as caught:
                select_text(BODY, 'FIX.P01', first, end)
            self.assertEqual(code, caught.exception.code)

    def test_invalid_duplicate_foreign_and_orphan_anchors(self):
        for text in ['<a id="FIX.P01:x"></a>\n## A\n<a id="FIX.P01:x"></a>\n## B\n',
                     '<a id="FIX.P02:x"></a>\n## A\n', '<a id="FIX.P01:x/y"></a>\n## A\n',
                     '<a id="FIX.P01:x"></a>\nA paragraph\n## A\n',
                     '<a id="FIX.P01:x"></a>\n', '<a id="FIX.P01:x"></a>\n# A\n']:
            with self.subTest(text=text), self.assertRaises(AOMError):
                parse_sections(text, 'FIX.P01')

    def test_legacy_no_generated_addresses(self):
        self.assertEqual([], parse_sections('# Legacy\n\n## A heading\nText.\n', 'FIX.P01'))


class NavigationRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name); self.source = self.directory/'source'
        shutil.copytree(ROOT/'examples/i1/s1', self.source)
        self.store = self.directory/'store'
        self.old = build(self.source, Path('selection.json'), self.store)['snapshot']
        activate(self.store, self.old, None)
        (self.source/'corpus/en/FIX.P01.md').write_text(BODY)
        self.snapshot = build(self.source, Path('selection.json'), self.store)['snapshot']
        activate(self.store, self.snapshot, self.old)
        self.library = Library(self.store, public_origin='https://library.example')

    def call(self, tool, **arguments):
        return self.library.call({'tool': tool, 'arguments': arguments})

    def read(self, section='FIX.P01', **extra):
        return self.call('read_section', publication='FIX.LIBRARY', section=section,
                         expected_snapshot=self.snapshot, **extra)

    def test_cards_facets_and_authored_subsections(self):
        toc = self.call('get_table_of_contents', publication='FIX.LIBRARY', expected_snapshot=self.snapshot)['data']
        self.assertEqual(5, len(toc['sections']))
        self.assertIn({'value':'queue','count':4}, toc['facets']['topics'])
        card = next(c for c in toc['sections'] if c['id'] == 'FIX.P01')
        self.assertEqual('Synthetic technical verification only.', card['applicability'])
        self.assertEqual('compact', toc['detail_level'])
        self.assertEqual(1, card['relation_count'])
        self.assertTrue(card['source_path'].endswith('FIX.P01.md'))
        for field in ('relations', 'resolved_sources', 'source_refs', 'source_catalogue', 'citation'):
            self.assertNotIn(field, card)
        parts = self.call('get_table_of_contents', publication='FIX.LIBRARY', unit='FIX.P01', expected_snapshot=self.snapshot)['data']
        self.assertEqual('full', parts['detail_level'])
        self.assertEqual('uses_model', parts['unit']['relations'][0]['relation_type'])
        self.assertEqual(card['relation_count'], len(parts['unit']['relations']))
        self.assertEqual(card['source_count'], len(parts['unit']['source_refs']))
        self.assertEqual(self.snapshot, parts['unit']['citation']['snapshot'])
        self.assertTrue(parts['unit']['citation']['url'].startswith('https://library.example/unit/FIX.P01?'))
        self.assertEqual(4, len(parts['sections']))
        self.assertEqual('FIX.P01', parts['unit']['id'])
        self.assertEqual('FIX.P01:first', parts['sections'][0]['key'])
        self.assertIn('line_end', parts['sections'][0]['citation'])

    def test_exact_paginated_subsection_range_and_hashes(self):
        first = self.read('FIX.P01:first', through='FIX.P01:last', limit=41)['data']
        last = self.read('FIX.P01:first', through='FIX.P01:last', offset=first['next_offset'])['data']
        expected, span = select_text(BODY, 'FIX.P01', 'FIX.P01:first', 'FIX.P01:last')
        self.assertEqual(expected, first['text'] + last['text'])
        self.assertEqual(sha256_bytes(expected.encode()), first['selection_sha256'])
        self.assertEqual(sha256_bytes(BODY.encode()), first['content_sha256'])
        self.assertEqual(span, first['source_range'])
        self.assertEqual('FIX.P01:first', first['citation']['section'])
        self.assertEqual('FIX.P01:last', first['citation']['through'])
        self.assertEqual('FIX.P01', first['reading_context']['full_unit']['section'])
        self.assertTrue(last['complete']); self.assertIsNone(last['next_offset'])
        self.assertEqual(BODY, self.read()['data']['text'])

    def test_wrong_address_snapshot_range_and_kind_fail_cleanly(self):
        for result, code in [
            (self.read('FIX.P01:absent'),'not_found'),
            (self.read('FIX.P01:first', through='FIX.M01:last'),'invalid_argument'),
            (self.read('FIX.P01:../first'),'invalid_argument'),
            (self.call('read_section', publication='FIX.LIBRARY', section='FIX.P01:first', expected_snapshot=self.old),'snapshot_mismatch'),
            (self.call('read_pattern', pattern_id='FIX.P01:first', expected_snapshot=self.snapshot),'invalid_argument')]:
            self.assertEqual('error', result['status'], result)
            self.assertEqual(code, result['error']['code'])

    def test_search_and_backlinks_keep_explicit_relations(self):
        data = self.call('search', query='needle')['data']
        self.assertEqual('FIX.P01', data['results'][0]['unit']['id'])
        self.assertEqual('FIX.P01:first', data['results'][0]['matching_section']['id'])
        self.assertEqual('compact', data['detail_level'])
        self.assertNotIn('relations', data['results'][0]['unit'])
        detail = self.call('get_table_of_contents', publication='FIX.LIBRARY',
                           unit='FIX.P01', expected_snapshot=self.snapshot)['data']['unit']
        full = self.call('search', query='needle', detail_level='full')['data']
        self.assertEqual('full', full['detail_level'])
        self.assertEqual(detail, full['results'][0]['unit'])
        for field in ('id', 'kind', 'title', 'snippet', 'citation', 'matching_section'):
            self.assertEqual(data['results'][0][field], full['results'][0][field])
        for field in ('intended_use', 'applicability', 'topics', 'unit_version'):
            self.assertEqual(detail[field], data['results'][0]['unit'][field])
        self.assertEqual(len(detail['relations']), data['results'][0]['unit']['relation_count'])
        self.assertEqual(len(detail['source_refs']), data['results'][0]['unit']['source_count'])
        links = self.call('backlinks', id='FIX.P01', expected_snapshot=self.snapshot)['data']
        self.assertEqual('FIX.M01', links['outgoing'][0]['target'])

    def test_rollback_keeps_unanchored_legacy_body_readable(self):
        activate(self.store, self.old, self.snapshot, rollback=True)
        toc = self.call('get_table_of_contents', publication='FIX.LIBRARY', unit='FIX.P01', expected_snapshot=self.old)
        self.assertEqual('ok', toc['status']); self.assertEqual([], toc['data']['sections'])
        whole = self.call('read_pattern', pattern_id='FIX.P01', expected_snapshot=self.old)
        self.assertEqual('ok', whole['status'])
        expected = (ROOT/'examples/i1/s1/corpus/en/FIX.P01.md').read_bytes()
        self.assertEqual(expected, whole['data']['text'].encode())


def authored_text(uid, *, source='book-one', topics='[flow-capacity]', body='## Body\nText.\n'):
    return f'''---
id: {uid}
kind: guide
title: Synthetic authored unit
version: "1.0"
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
intended_use: Exercise navigation.
applicability: [A bounded technical fixture.]
source_refs:
  - id: {source}
validation_refs: []
relations: []
topics: {topics}
---
# Synthetic authored unit

{body}'''


class PublicSourceNavigationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)/'source'; self.root.mkdir()
        for name in PUBLIC_LICENSE_PATHS:
            path = self.root/name; path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT/name, path)
        (self.root/'corpus/en').mkdir()
        (self.root/'corpus/en/OM.G01.md').write_text(authored_text('OM.G01', body='<a id="OM.G01:use"></a>\n## Use\nA method contribution.\n'))
        (self.root/'corpus/bibliography.md').write_text(authored_text('OM.G08', source='bibliography', topics='[library-use]', body='<a id="OM.G08:book-one"></a>\n<a id="OM.G08:book-alias"></a>\n## Book One\nAuthor and work.\n'))
        plan = {'schema_version':1, 'purpose':'Technical fixture.', 'unit_paths':['corpus/en/OM.G01.md','corpus/bibliography.md'], 'unavailable_entries':[]}
        (self.root/'plan.json').write_text(json.dumps(plan))

    def test_authored_topics_fallback_and_invalid_values(self):
        meta = parse_metadata(authored_text('OM.G01').encode(), public=True)
        self.assertEqual(['flow-capacity'], mapped_metadata(meta)['topics'])
        raw = authored_text('OM.G01').replace('topics: [flow-capacity]\n','').encode()
        self.assertEqual(['operations'], mapped_metadata(parse_metadata(raw, public=True))['topics'])
        for value in ('[]','[flow, flow]','[""]','[false]'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_metadata(authored_text('OM.G01', topics=value).encode(), public=True)

    def test_exact_bibliography_admission_and_source_alias_resolution(self):
        selection = prepare_selection(self.root, 'navigation-test', all_units=True, plan='plan.json')
        (self.root/'selection.json').write_text(json.dumps(selection))
        store = self.root.parent/'store'
        manifest = build(self.root, Path('selection.json'), store)
        activate(store, manifest['snapshot'], None)
        library = Library(store, required_scope=PUBLIC_SCOPE, public_origin='https://library.example')
        compact_read = library.call({'tool':'read_section','arguments':{'publication':'AOM.Library','section':'OM.G01','expected_snapshot':manifest['snapshot']}})
        self.assertEqual('ok', compact_read['status'], compact_read)
        self.assertIn('metadata_request', compact_read['data'])
        read = library.call({'tool':'read_section','arguments':{'publication':'AOM.Library','section':'OM.G01','expected_snapshot':manifest['snapshot'],'detail_level':'full'}})
        self.assertEqual('ok', read['status'], read)
        card = read['data']['unit']
        self.assertEqual('OM.G08', card['source_catalogue']['section'])
        self.assertEqual('catalogue', card['resolved_sources'][0]['kind'])
        self.assertEqual('OM.G08:book-one', card['resolved_sources'][0]['section'])
        bad = deepcopy(selection); bad['units'][0]['path'] = 'corpus/other.md'
        (self.root/'corpus/other.md').write_text(authored_text('OM.G01'))
        with self.assertRaises(AOMError): selection_identity(bad, self.root)
        bad = deepcopy(selection)
        bibliography = next(u for u in bad['units'] if u['path'] == 'corpus/bibliography.md')
        bibliography['metadata']['id'] = 'OM.G09'
        with self.assertRaises(AOMError): selection_identity(bad, self.root)


if __name__ == '__main__':
    unittest.main()
