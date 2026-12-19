"""Book and MCP identity shared by the protocol adapter and website."""
from base64 import b64decode, b64encode
from pathlib import Path

BOOK_TITLE = 'Applied Operations Management Handbook for Knowledge Workers'
HEADER_WORDMARK = 'Applied Operations Management Handbook'
MCP_DISPLAY_NAME = 'AOM Handbook'
MCP_SLUG = 'aom-handbook'
MCP_REGISTRY_NAME = 'tools.operationsmanagement/' + MCP_SLUG
MARK = '/assets/mark.svg'


ICON_64_PNG_B64 = (
    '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'
)
ICON_64_PNG_BYTES = b64decode(ICON_64_PNG_B64)


def icon(origin=None):
    src = origin + MARK if origin else 'data:image/svg+xml;base64,' + b64encode((Path(__file__).with_name('assets') / 'mark.svg').read_bytes()).decode('ascii')
    return {'src': src, 'mimeType': 'image/svg+xml', 'sizes': ['any']}


def icons(origin=None):
    """Return MCP & AI-Catalog icons: inline 64x64 PNG first (Claude/stdio), HTTPS PNG second, SVG third."""
    items = [
        {'src': 'data:image/png;base64,' + ICON_64_PNG_B64, 'mimeType': 'image/png', 'sizes': ['64x64']},
    ]
    if origin:
        items.append({'src': origin + '/favicon.png', 'mimeType': 'image/png', 'sizes': ['64x64']})
    items.append(icon(origin))
    return items
