"""Presentation cannot change source bytes or manufacture executable navigation."""
from html.parser import HTMLParser
import unittest
from urllib.parse import parse_qs, urlsplit

from aom.reading import ReadingView


class Elements(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags, self.links, self.text = [], [], []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        attrs = dict(attrs)
        if tag == 'a':
            self.links.append(attrs['href'])
        assert not any(key.startswith('on') for key in attrs)

    def handle_data(self, data):
        self.text.append(data)


class ReadingTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = 'a' * 64
        self.cards = [
            {'id': 'OM.G04', 'title': 'Compose methods', 'publication': 'AOM.Library',
             'source_path': 'corpus/en/overview/compose.md'},
            {'id': 'OM.P13', 'title': 'Ground and Qualify a Work Request', 'publication': 'AOM.Library',
             'source_path': 'corpus/en/patterns/request.md'},
        ]
        card = dict(self.cards[0], citation={'source_path': self.cards[0]['source_path']})
        self.view = ReadingView(card, self.cards, self.snapshot, {'OM.P13': {
            'OM.P13:procedure': {'id': 'OM.P13:procedure', 'title': 'Procedure'}}})

    def test_render_headings_lists_tables_and_hide_only_address_metadata(self):
        text = ('---\nid: OM.G04\n---\n# Guide\n\n<a id="OM.G04:questions"></a>\n'
                '## Questions\n\n- First\n- Second\n\n| Question | Method |\n|---|---|\n'
                '| What work? | [P13](../patterns/request.md) |\n')
        rendered, index = self.view.render(text)
        tree = Elements(rendered)
        for tag in ('h1', 'h2', 'ul', 'li', 'table', 'th', 'td'):
            self.assertIn(tag, tree.tags)
        self.assertNotIn('id: OM.G04', rendered)
        self.assertNotIn('&lt;a id=', rendered)
        self.assertIn('Ground and Qualify a Work Request (OM.P13)', rendered)
        self.assertIn('Links from this text', index)
        self.assertIn('<a id="OM.G04:questions"></a>', text)

    def test_safe_source_links_use_verified_paths_sections_and_snapshot(self):
        text = ('[known](../patterns/request.md#OM.P13:procedure) '
                '[unknown](../patterns/request.md#OM.P13:invented) '
                '[plain slug](../patterns/request.md#procedure) '
                '[escape](../../../../private.md) [query](../patterns/request.md?snapshot=bad) '
                '[absolute](/mcp) [network](//evil.example/path)')
        rendered, _ = self.view.render(text)
        links = Elements(rendered).links
        self.assertEqual(1, len(links))
        self.assertEqual('/unit/OM.P13:procedure', urlsplit(links[0]).path)
        for url in links:
            self.assertEqual('', urlsplit(url).netloc)
            self.assertEqual([self.snapshot], parse_qs(urlsplit(url).query)['snapshot'])
        self.assertEqual({'OM.P13'}, self.view.linked_section_units(text))

    def test_source_html_unsafe_urls_and_images_are_inert(self):
        text = ('<script>alert(1)</script>\n\n<svg onload="alert(2)"></svg>\n\n'
                '[bad](javascript:alert%281%29) [data](data:text/html;base64,PHNjcmlwdD4=) '
                '[file](file:///etc/passwd) [credential](https://user:pass@example.com/a) '
                '![tracking](https://tracker.example/x.png) '
                '[![nested](https://tracker.example/y.png)](https://example.com) '
                '<iframe src="https://example.com"></iframe> '
                '[safe](https://example.com/source)')
        rendered, index = self.view.render(text)
        tree = Elements(rendered + index)
        for tag in ('script', 'svg', 'img', 'iframe'):
            self.assertNotIn(tag, tree.tags)
        self.assertTrue(all(url.startswith('https://example.com') for url in tree.links))
        self.assertIn('&lt;script&gt;', rendered)
        self.assertIn('[Image: tracking]', rendered)
        self.assertIn('[Image: nested]', rendered)

    def test_code_examples_cannot_manufacture_section_addresses(self):
        text = '```html\n<a id="OM.G04:fake"></a>\n## Fake\n```\n'
        rendered, _ = self.view.render(text)
        self.assertIn('&lt;a id=', rendered)
        self.assertIn('## Fake', rendered)
        self.assertNotIn('<h2>', rendered)


if __name__ == '__main__':
    unittest.main()
