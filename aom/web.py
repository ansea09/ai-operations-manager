"""Shared presentation for the human library and the MCP server identity."""
from base64 import b64encode
from html import escape
from pathlib import Path


ASSETS = Path(__file__).with_name('assets')
MARK = '/assets/mark.svg'
CATALOG = '/.well-known/ai-catalog.json'
MARK_IMAGE = '<span class="brand-mark" aria-hidden="true"></span>'
BOOK = (
    '<div class="book-art" aria-hidden="true"><div class="paper-grid"></div>'
    '<div class="book"><div class="cover"></div></div><div class="index-card">'
    '<div class="card-id">OM.G04</div><div class="card-title">Operating<br><em>questions</em></div>'
    '<div class="card-lines"></div></div></div>'
)


def icon(origin=None):
    src = origin + MARK if origin else 'data:image/svg+xml;base64,' + b64encode((ASSETS / 'mark.svg').read_bytes()).decode('ascii')
    return {'src': src, 'mimeType': 'image/svg+xml', 'sizes': ['any']}


def search_box(query='', *, fields='', hidden=''):
    return (
        '<form class="method-search" action="/search" role="search" aria-label="Find a method">'
        '<div class="search-row"><label class="search-field"><span class="visually-hidden">Find a method</span>'
        '<input type="search" name="q" maxlength="4096" placeholder="Search by word, title or ID" value="'
        + escape(query, quote=True) + '"></label><button class="button">Search</button></div>'
        + fields + hidden + '</form>'
    )


def layout(title, content, snapshot, *, public, section='', catalogue='/catalogue', search=None, version=''):
    def nav_link(url, label, key):
        active = ' aria-current="page"' if key == section else ''
        return f'<a href="{escape(url, quote=True)}"{active}>{label}</a>'

    navigation = nav_link('/', 'Library', 'home')
    if catalogue:
        navigation += nav_link(catalogue, 'Catalogue', 'catalogue')
    navigation += nav_link('/connect', 'Connect MCP', 'connect')
    discovery = 'Public methods library' if public else 'Local methods library'
    search_tools = search_box() if search is None else search
    if search_tools:
        search_tools = '<details class="footer-search"><summary>Find a method</summary>' + search_tools + '</details>'
    edition = ''
    if snapshot:
        label = ('Library edition ' + version) if version else ('Edition ' + snapshot[:12])
        edition = ('<details class="edition"><summary>' + escape(label) + '</summary>'
                   '<code>' + escape(snapshot) + '</code></details>')
    script = '<script src="/assets/connect.js" defer></script>' if section == 'connect' else ''
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<link rel="ai-catalog" href="{CATALOG}" type="application/ai-catalog+json">'
        f'<link rel="icon" type="image/svg+xml" href="{MARK}">'
        '<link rel="stylesheet" href="/assets/library.css"><title>' + escape(title) + '</title>' + script + '</head>'
        '<body><a class="skip" href="#main">Skip to content</a><header class="site-head"><div class="wrap head-row">'
        '<a class="wordmark" href="/">' + MARK_IMAGE + 'AI Operations Manager</a>'
        '<nav class="top-nav" aria-label="Main navigation">' + navigation + '</nav></div></header>'
        '<main class="wrap" id="main">' + content + '</main><footer class="site-foot"><div class="wrap">'
        + search_tools + '<div class="foot-row"><span>' + discovery + '</span>' + edition +
        '<a href="/privacy">Privacy</a></div></div></footer></body></html>'
    )
