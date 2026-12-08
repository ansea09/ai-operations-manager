"""Safe human reading derived from the unchanged, snapshot-bound source.

Only catalogue paths and verified section identifiers create internal links.
Markdown is presentation, never an independent edition or executable content.
"""
from __future__ import annotations

from html import escape
import posixpath
from urllib.parse import quote, unquote, urlencode, urlsplit

from markdown_it import MarkdownIt
from markdown_it.token import Token

from .diagnostic import FIELDS as ROUTE_FIELDS
from .navigation import parse_sections, prose_start


def unit_url(uid, publication, snapshot=None, through=None):
    """A pinned citation includes the publication; a current AOM link needs only the ID."""
    args = {}
    if snapshot is not None or publication != 'AOM.Library':
        args['publication'] = publication
    if snapshot is not None:
        args['snapshot'] = snapshot
    if through is not None:
        args['through'] = through
    path = '/unit/' + quote(uid, safe=':._-')
    return path + '?' + urlencode(args) if args else path


def external_url(value):
    if not isinstance(value, str) or any(char.isspace() or ord(char) < 32 for char in value):
        return None
    try:
        parsed = urlsplit(value)
        return value if (parsed.scheme in {'https', 'http'} and parsed.hostname
                         and not parsed.username and not parsed.password) else None
    except ValueError:
        return None


def material_label(card):
    return card['title'] + ' (' + card['id'] + ')'


def _parser():
    # No linkify, raw HTML, embedded media, or other active source extension.
    return MarkdownIt('commonmark', {'html': False}).enable('table')


def _prose(text, uid):
    """Hide metadata/address syntax in presentation only, including selections."""
    sections = parse_sections(text, uid)
    intervals = sorted({(row['start'], row['heading_start']) for row in sections})
    result, offset = [], prose_start(text)
    for start, end in intervals:
        if end <= offset:
            continue
        result.append(text[offset:max(start, offset)])
        offset = end
    result.append(text[offset:])
    return ''.join(result)


def _present_route_tables(tokens):
    """Lead with the same question and choices the MCP returns for this edition."""
    presented = []
    start = 0
    for token in tokens:
        if token.type == 'table_open':
            start = len(presented)
        presented.append(token)
        if token.type != 'table_close':
            continue
        cells = [cell.content for cell in presented[start:] if cell.type == 'inline']
        if cells[:2] != ['Field', 'Content'] or len(cells) != 2 * (1 + len(ROUTE_FIELDS)):
            continue
        fields = dict(zip(cells[2::2], cells[3::2]))
        if fields.keys() != ROUTE_FIELDS:
            continue
        before = Token('html_block', '', 0)
        before.content = ('<p><strong>' + escape(fields['discriminating_question']) + '</strong></p>\n'
                          '<p>' + escape(fields['branch_consequences']) + '</p>\n'
                          '<details><summary>Applicability, exceptions and method references</summary>\n')
        after = Token('html_block', '', 0)
        after.content = '</details>\n'
        presented.insert(start, before)
        presented.append(after)
    return presented


class ReadingView:
    def __init__(self, card, catalogue, snapshot, sections=None):
        self.card = card
        self.snapshot = snapshot
        self.sections = sections or {}
        self.paths = {row.get('source_path', row.get('citation', {}).get('source_path')): row
                      for row in catalogue}
        self.paths.pop(None, None)
        self.source_path = card.get('citation', {}).get('source_path')

    def target(self, destination):
        """Resolve only a source-relative path that is in this edition's catalogue."""
        if not self.source_path or not isinstance(destination, str):
            return None
        if any(ord(char) < 32 for char in destination) or '\\' in destination:
            return None
        try:
            parsed = urlsplit(destination)
        except ValueError:
            return None
        if parsed.scheme or parsed.netloc or parsed.path.startswith('/') or parsed.query:
            return None
        path = (posixpath.normpath(posixpath.join(posixpath.dirname(self.source_path),
                                                unquote(parsed.path)))
                if parsed.path else self.source_path)
        row = self.paths.get(path)
        return (row, unquote(parsed.fragment)) if row else None

    def resolve(self, destination):
        external = external_url(destination)
        if external:
            return external, None
        target = self.target(destination)
        if target is None:
            return None, None
        row, fragment = target
        section = self.sections.get(row['id'], {}).get(fragment)
        if fragment and section is None:
            # A missing address cannot silently become another selected text.
            return None, None
        uid = section['id'] if section else row['id']
        label = ((section['title'] + ' (' + uid + ')') if section else material_label(row))
        return unit_url(uid, row['publication'], self.snapshot), label

    def linked_section_units(self, text):
        """Only referenced fragments need an additional section lookup."""
        found = set()
        for token in _parser().parse(_prose(text, self.card['id'])):
            for child in token.children or []:
                if child.type == 'link_open':
                    target = self.target(child.attrGet('href'))
                    if target and target[1]:
                        found.add(target[0]['id'])
        return found

    def render(self, text, *, page_heading=None):
        parser = _parser()
        tokens = parser.parse(_prose(text, self.card['id']))
        if (page_heading is not None and len(tokens) >= 3 and tokens[0].type == 'heading_open'
                and tokens[0].tag == 'h1' and tokens[2].type == 'heading_close'
                and (tokens[1].content == page_heading or any(
                    tokens[1].content == f"{self.card['id']}{sep}{page_heading}"
                    for sep in (' — ', ' – ', ' - ', ': ')
                ))):
            tokens = tokens[3:]
        # Preserve explicit section anchor IDs on rendered headings without altering canonical Markdown.
        section_queue = {}
        for sec in parse_sections(text, self.card['id']):
            section_queue.setdefault((sec['level'], sec['title']), []).append(sec['id'])
        for idx, tok in enumerate(tokens[:-1]):
            if tok.type == 'heading_open' and tok.tag in ('h2', 'h3', 'h4', 'h5', 'h6'):
                lvl = int(tok.tag[1])
                htitle = tokens[idx + 1].content.strip() if tokens[idx + 1].type == 'inline' else ''
                bucket = section_queue.get((lvl, htitle))
                if bucket:
                    tok.attrSet('id', bucket.pop(0))
        links, seen = [], set()
        for token in tokens:
            if not token.children:
                continue
            children, index = [], 0
            while index < len(token.children):
                child = token.children[index]
                if child.type == 'image':
                    replacement = Token('text', '', 0)
                    replacement.content = '[Image: ' + child.content + ']'
                    children.append(replacement)
                elif child.type == 'link_open':
                    url, label = self.resolve(child.attrGet('href'))
                    end = index + 1
                    while end < len(token.children) and token.children[end].type != 'link_close':
                        end += 1
                    inner = token.children[index + 1:end]
                    if label:
                        replacement = Token('text', '', 0)
                        replacement.content = label
                        inner = [replacement]
                    # Strip all authored link attributes; the destination is rebuilt.
                    if url:
                        child.attrs = {'href': url}
                        children.append(child)
                        if url not in seen:
                            seen.add(url)
                            links.append((url, label or ''.join(part.content for part in inner)))
                    # Embedded images in links are inert text as well.
                    for item in inner:
                        if item.type == 'image':
                            item.type, item.tag, item.nesting = 'text', '', 0
                            item.content = '[Image: ' + item.content + ']'
                            item.children = None
                        children.append(item)
                    if url and end < len(token.children):
                        children.append(token.children[end])
                    index = end
                else:
                    children.append(child)
                index += 1
            token.children = children
        if self.card['id'] == 'OM.G04':
            tokens = _present_route_tables(tokens)
        body = parser.renderer.render(tokens, parser.options, {})
        link_index = ('<details><summary>Links from this text</summary><ul>' + ''.join(
            '<li><a href="' + escape(url, quote=True) + '">' + escape(label) + '</a></li>'
            for url, label in links) + '</ul></details>') if links else ''
        return '<div class="reading-body">' + body + '</div>', link_index
