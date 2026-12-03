"""Shared presentation for the human library and the MCP server identity."""
from base64 import b64encode
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import NamedTuple


ASSETS = Path(__file__).with_name('assets')
MARK = '/assets/mark.svg'
CATALOG = '/.well-known/ai-catalog.json'
SOURCE_REPO = 'https://github.com/ansea09/ai-operations-manager'
LICENSING = SOURCE_REPO + '/blob/main/LICENSING.md'
MARK_IMAGE = '<span class="brand-mark" aria-hidden="true"></span>'
BOOK = (
    '<div class="book-art" aria-hidden="true"><div class="paper-grid"></div>'
    '<div class="book"><div class="cover"></div></div><div class="index-card">'
    '<div class="card-id">OM.G04</div><div class="card-title">Operating<br><em>questions</em></div>'
    '<div class="card-lines"></div></div></div>'
)


class Scenario(NamedTuple):
    label: str
    description: str
    action: str
    prompt: str


# The keys are public OM.G05 section suffixes. Only these names travel in links.
SCENARIOS = {
    'plan-work': Scenario(
        'Plan your work or your team’s work',
        'Plan your day or week around your commitments. Your assistant can use a calendar, a personal task '
        'tracker, or both. Use a connected team tracker or an export to decide what fits into the next week, '
        'the next two weeks or the upcoming sprint, and what the team can defer.',
        'Start a plan with my assistant',
        'Help me plan my work for a day or a week, or my team’s work for one or two weeks or a sprint. '
        'Ask whose plan and which dates if I haven’t said. Offer to connect my calendar, my personal tracker '
        'or both for my own plan, or our team tracker for a team plan. A list or export also works.\n\n'
        'Show what fits, what to defer, the first action and what could change the plan. '
        'Leave my calendar and trackers unchanged.'),
    'answer-in-progress': Scenario(
        'Answer a question about work in progress',
        'When a customer asks when an open request will be ready, prepare a reply from what you know '
        'and identify what to check before promising a date.',
        'Prepare a reply with my assistant',
        'Help me answer a question about work in progress. Ask who needs the reply, what they asked '
        'and what we know about this item if I haven’t said.\n\nWrite a message I can send now. '
        'Keep any existing promise clear. Separately, tell me what to check if it could change the answer. '
        'Leave the message unsent.'),
    'prepare-case-review': Scenario(
        'Prepare a case review with colleagues or a client',
        'Bring a brief to the meeting that sets out the decision, the explanations people have offered '
        'and the evidence that could help them choose the next step.',
        'Prepare a case review with my assistant',
        'Help me prepare a case review with colleagues or a client. Ask what we observed '
        'and what we need to decide if I haven’t said.\n\nWrite a meeting brief with the known facts, '
        'possible explanations, a check that could distinguish them and a next step for each outcome. '
        'Leave the decision and any agreed follow-up for the participants to record.'),
}

REPLY_EXAMPLE = ('Use AI Operations Manager. Our report shows the average completion time for closed requests. '
                 'A customer wants to know when their open request will be ready. '
                 'What can I tell them now, and what should I check first?')


def connect_url(key):
    return '/connect?scenario=' + key + '#first-question' if key in SCENARIOS else '/connect'


def first_question(key, choices, example_link):
    menu, example = '', ''
    title, prompt = 'Try a working question', REPLY_EXAMPLE
    if key:
        scenario = SCENARIOS[key]
        title = scenario.label
        prompt = ('Use AI Operations Manager. ' + scenario.prompt +
                  ' Use only general terms in public library calls. Keep my task details in this chat.')
        links = []
        for choice in choices:
            active = ' aria-current="page"' if choice == key else ''
            links.append(f'<li><a href="{connect_url(choice)}"{active}>{escape(SCENARIOS[choice].label)}</a></li>')
        menu = ('<nav aria-labelledby="choose-task"><h2 id="choose-task">What would you like to do?</h2>'
                '<ul class="scenario-list">' + ''.join(links) + '</ul></nav>')
    if key == 'answer-in-progress':
        example = ('<details><summary>Example of a customer question</summary><p>' +
                   escape(REPLY_EXAMPLE) + '</p>' + example_link + '</details>')
    elif not key:
        example = example_link
    return (
        menu + '<section aria-labelledby="first-question"><h2 id="first-question" tabindex="-1">' + escape(title) + '</h2>'
        '<p>Already connected? Copy the prompt into your assistant and add your details there. '
        'Copying does not send anything. If you need to connect first, use the '
        '<a href="#server-address">server address</a>. No skill installation is required.</p>'
        '<pre id="question-text" tabindex="-1">' + escape(prompt) + '</pre>'
        '<button class="button" id="copy-question" type="button" hidden>Copy prompt</button>'
        '<noscript><p>Select the prompt above and copy it.</p></noscript>'
        '<div id="question-copy-status" class="copy-status" role="status"></div>' +
        example + ('<p><a href="#choose-task">Choose another task</a></p>' if len(choices) > 1 else '') + '</section>'
    )


def home_introduction(catalogue_url, reading_urls, *, show_book):
    introduction = (
        '<div class="hero"><div class="hero-copy"><h1>AI Operations Manager</h1>'
        '<p class="lead"><strong>An open library of methods for operations managers and the people who plan, run, '
        'and improve day-to-day work.</strong> You can read the library on this website or connect your AI assistant '
        'to the same collection.</p>'
        '<p>Operations managers decide what work can start, how to use people’s time and shared equipment, '
        'and what the organization can promise its customers. Those decisions involve trade-offs. '
        'Taking an urgent order may delay an order you have already promised. Keeping some capacity free gives you '
        'room to respond when priorities change, but that flexibility comes at a cost.</p>'
        '<p>The library helps you understand how work moves through an operation, investigate why a problem occurs, '
        'and judge which trade-offs make sense in your situation.</p></div>'
        + (BOOK if show_book else '') + '</div>'
    )
    scenario_items = ''.join(
        f'<li><strong><a href="{escape(url, quote=True)}">{escape(item.label)}</a></strong> {escape(item.description)}</li>'
        for key, item in SCENARIOS.items() if (url := reading_urls.get('OM.G05:' + key))
    )
    assistant_uses = (
        '<section class="home-section" id="assistant-scenarios"><h2>What can you do with your AI assistant?</h2>'
        '<ul class="home-uses">' + scenario_items + '</ul></section>'
    ) if scenario_items else ''
    uses = (
        '<section class="home-section"><h2>What can you use the library for?</h2><ul class="home-uses">'
        '<li><strong>Learn how operations work.</strong> Explore how demand, capacity, queues, and handoffs '
        'affect the time it takes to deliver what someone needs.</li>'
        '<li><strong>Investigate a problem.</strong> Start with something you have observed, such as work waiting '
        'between teams. Identify the possible causes and what you could check to tell them apart.</li>'
        '<li><strong>Assess a proposed change.</strong> Work out which problem the change is meant to solve, '
        'who would be affected, and how you would tell whether it helped.</li>'
        '<li><strong>Prepare the next step.</strong> Choose a method, clarify what you need to produce, and '
        'agree with the person receiving the work on what they need in order to use it.</li></ul></section>'
    )
    access = (
        '<section class="home-section"><h2>Two ways to use the library</h2><div class="home-ways">'
        '<p><strong>Read it on this website.</strong> Start with a question from your work or browse a subject '
        'you want to understand. Each method explains when it applies, what information you need, and how '
        'to use the result. <a href="' + escape(catalogue_url, quote=True) + '">Browse the methods</a></p>'
        '<p><strong>Use it with your AI assistant.</strong> Connect a compatible assistant through the Model '
        'Context Protocol (MCP), then ask your question in your own words. Your assistant can find and read '
        'a method, apply it to the facts you provide, and help you prepare something you can use — for example, '
        'a note setting out what you know and what still needs checking before a decision. '
        '<a href="/connect">Connect your AI assistant</a></p></div></section>'
    )
    starts = (
        ('OM.G04:start-observation', 'Unsure where to start? Describe one problem in your own words. '
         'What happened, and what changed for the person involved?', 'Investigate an observed problem'),
        ('OM.G04:start-proposed-change', 'If someone has already suggested a change, start with the proposal '
         'and the result they expect it to produce.', 'Assess a proposed change'),
        ('OM.C02', 'If you would like to see a method in use first, follow a worked example. A service owner '
         'has an average completion time for past requests. What can they tell someone whose request is still open?',
         'Read the worked example'),
    )
    choices = ''.join(
        f'<p>{description} <a href="{escape(reading_urls[uid], quote=True)}">{label}</a></p>'
        for uid, description, label in starts if uid in reading_urls
    )
    situation = ('<section class="home-section home-situation"><h2>Start with your situation</h2>' +
                 choices + '</section>') if choices else ''
    return introduction + assistant_uses + uses + access + situation


def icon(origin=None):
    src = origin + MARK if origin else 'data:image/svg+xml;base64,' + b64encode((ASSETS / 'mark.svg').read_bytes()).decode('ascii')
    return {'src': src, 'mimeType': 'image/svg+xml', 'sizes': ['any']}


def search_box(query='', *, fields='', hidden=''):
    return (
        '<form class="method-search" action="/search" role="search" aria-label="Find a method">'
        '<div class="search-row"><label class="search-field"><span class="visually-hidden">Find a method</span>'
        '<input type="search" name="q" maxlength="4096" placeholder="Situation, words, title or ID" value="'
        + escape(query, quote=True) + '"></label><button class="button">Search</button></div>'
        + fields + hidden + '</form>'
    )


def edition_summary(data):
    if not data:
        return 'Edition details are temporarily unavailable.'
    count = data['completeness']['available_units']
    parts = []
    try:
        built = datetime.fromisoformat(data['built_at'])
        if built.tzinfo is not None:
            utc = built.astimezone(timezone.utc)
            parts.append(f'Snapshot created <time datetime="{utc.isoformat()}">{utc:%Y-%m-%d %H:%M:%S} UTC</time>')
    except (ValueError, TypeError):
        pass
    parts.append(f'{count} material' + ('' if count == 1 else 's'))
    return ' · '.join(parts)


def publisher_footer(edition, edition_data):
    return (
        '<div class="publisher"><div class="publisher-byline"><p class="kicker">Author and maintainer</p>'
        '<p class="publisher-name"><a rel="author" aria-label="Anna Lubenchenko on LinkedIn" '
        'href="https://www.linkedin.com/in/anna-lubenchenko-8b79b9151/">Anna Lubenchenko</a></p>'
        '<a class="publisher-domain" href="/">operationsmanagement.tools</a>'
        '<p>Public methods library for people and AI agents.</p></div>'
        '<div class="publisher-links"><nav aria-label="Library information">'
        '<a href="/about">About, provenance &amp; feedback</a><a href="/privacy">Privacy policy</a>'
        '<a href="/editions">Source editions &amp; update status</a></nav>'
        f'<p>GitHub repository<br><a href="{SOURCE_REPO}">github.com/ansea09/ai-operations-manager</a></p>'
        f'<p><a href="{LICENSING}">Source licences</a> · Original library texts use CC BY 4.0. Project code uses MIT. '
        'Third-party material retains its own terms.</p></div></div>'
        '<div class="publisher-edition"><p>' + edition_summary(edition_data) + '</p>' + edition + '</div>'
    )


def about_library(contact_label=''):
    contact = ('<p><a href="/feedback">' + escape(contact_label) + '</a> about applying a method.</p>'
               if contact_label else '')
    return (
        '<article class="info-page"><h1>About, provenance &amp; feedback</h1>'
        '<h2 id="author">Anna Lubenchenko</h2><p>Anna Lubenchenko writes and maintains AI Operations Manager. '
        'This English-language library gives people and their AI assistants access to the same operations methods.</p>'
        '<h2>Sources and attribution</h2><p>Each material has an ID, an edition and a complete source text. '
        'Its reading page includes its sources and a copy of the exact Markdown. '
        f'The <a href="{SOURCE_REPO}/blob/main/corpus/bibliography.md">bibliography</a> identifies works used in the library. '
        f'The <a href="{LICENSING}">source licences</a> explain how to credit and reuse the material.</p>'
        '<h2 id="feedback">Feedback</h2><p>For a public question or correction, '
        f'<a href="{SOURCE_REPO}/issues">open a GitHub issue</a>. Include the page URL or material ID, '
        'the edition if known, and the change you are suggesting. Keep private details out of public issues.</p>'
        + contact + '</article>'
    )


def edition_page(status):
    data = status['data']
    revisions = ''.join('<li>' + escape(row['source']) + ' · <code>' + escape(row['revision']) +
                        '</code><br>Upstream freshness is ' + escape(row['freshness']) + '.</li>'
                        for row in data['source_revisions'])
    return (
        '<article class="info-page"><h1>Source editions &amp; update status</h1>'
        '<p>The website and the MCP server serve the same snapshot.</p>'
        '<h2>Served edition</h2><p>' + edition_summary(data) + '</p><dl>'
        '<dt>Snapshot ID</dt><dd><code>' + escape(status['snapshot']) + '</code></dd>'
        '<dt>Server version</dt><dd>' + escape(data['server_version']) + '</dd></dl>'
        '<h2>Source revisions</h2><ul>' + revisions + '</ul>'
        '<p><a href="/status">Machine-readable status</a></p></article>'
    )


def layout(title, content, snapshot, *, public, section='', catalogue='/catalogue', search=None, version='',
           official=False, edition_data=None, contact_label='', scenario=None):
    def nav_link(url, label, key):
        active = ' aria-current="page"' if key == section else ''
        return f'<a href="{escape(url, quote=True)}"{active}>{label}</a>'

    navigation = nav_link('/', 'Library', 'home')
    if catalogue:
        navigation += nav_link(catalogue, 'Catalogue', 'catalogue')
    navigation += nav_link(connect_url(scenario), 'Connect MCP', 'connect')
    if contact_label:
        navigation += nav_link('/feedback', escape(contact_label), 'feedback')
    discovery = 'Public methods library' if public else 'Local methods library'
    search_tools = search_box() if search is None else search
    if search_tools:
        search_tools = '<details class="footer-search"><summary>Find a method</summary>' + search_tools + '</details>'
    edition = ''
    if snapshot:
        label = ('Library edition ' + version) if version else ('Edition ' + snapshot[:12])
        edition = ('<details class="edition"><summary>' + escape(label) + '</summary>'
                   '<code>' + escape(snapshot) + '</code></details>')
    footer = (publisher_footer(edition, edition_data) if official else
              '<div class="foot-row"><span>' + discovery + '</span>' + edition + '<a href="/privacy">Privacy</a></div>')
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
        + search_tools + footer + '</div></footer></body></html>'
    )
