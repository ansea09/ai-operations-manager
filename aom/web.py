"""Shared presentation for the human library and the MCP server identity."""
from base64 import b64decode, b64encode
from datetime import datetime, timezone
from functools import lru_cache
from html import escape, unescape
import json
from pathlib import Path
import re
import struct
from typing import NamedTuple

from .scenarios import (
    PRIVACY_PROMPT_GUARD,
    canonical_scenario_id,
    known_scenario_keys,
    load_scenarios,
)


ASSETS = Path(__file__).with_name('assets')
UNIT_HUMAN_FACES_PATH = Path(__file__).resolve().parents[1] / 'corpus/en/contracts/unit-human-faces.json'
MARK = '/assets/mark.svg'
CATALOG = '/.well-known/ai-catalog.json'
SERVER_CARD_PATH = '/mcp/server-card'
WELL_KNOWN_SERVER_CARD_PATH = '/.well-known/mcp/server-card.json'
PUBLIC_ORIGIN = 'https://operationsmanagement.tools'
PUBLIC_MCP_URL = 'https://operationsmanagement.tools/mcp'
OG_CARD_PATH = '/assets/og-card.png'
SOURCE_REPO = 'https://github.com/ansea09/ai-operations-manager'
LICENSING = SOURCE_REPO + '/blob/main/LICENSING.md'
BRAND_NAME = 'Applied Operations Management Handbook'
BRAND_SHORT = 'AOM Handbook'
MARK_IMAGE = '<span class="brand-mark" aria-hidden="true"></span>'
HERO_MEDIA = (
    '<div class="theme-media"><picture>'
    '<source srcset="/assets/handbook-mcp-dark.webp" media="(prefers-color-scheme: dark)">'
    '<img src="/assets/handbook-mcp-light.webp" width="800" height="800" '
    'alt="Applied Operations Management Handbook connected via MCP" loading="eager" decoding="async">'
    '</picture></div>'
)
BOOK = (
    '<div class="book-art" aria-hidden="true"><div class="paper-grid"></div>'
    '<div class="book"><div class="cover"></div></div><div class="index-card">'
    '<div class="card-id">OM.G04</div><div class="card-title">Operating<br><em>questions</em></div>'
    '<div class="card-lines"></div></div></div>'
)
GENERIC_MY_CASE_PROMPT = (
    'Use the Applied Operations Management Handbook (AOM). Help me work through this operating question: '
    '[describe what happened, who is affected, and what decision you need to make]. '
    'Separate known facts from assumptions, identify what to check first, and suggest a clear next step. '
    + PRIVACY_PROMPT_GUARD
)
SERVER_ADDRESS_RE = re.compile(r'<input id="server-address" readonly value="([^"]+)">')
EXAMPLE_HREF_RE = re.compile(r'href="([^"]+)"')

PRACTITIONER_RUBRICS = (
    ('worked_examples', 'Start Here — Worked Examples'),
    ('action_patterns', 'Action Patterns'),
    ('calculation_models', 'Calculation & Cause Models'),
    ('industry_guides', 'Industry & Domain Guides'),
    ('tradeoffs', 'Trade-off Comparisons'),
)

GENRE_BADGE_LABELS = {
    'case': 'Worked Example',
    'pattern': 'Action Pattern',
    'model': 'Calculation Model',
    'guide': 'Domain Guide',
    'tradeoff': 'Trade-off',
    'agent_spec': 'AI Routing Spec',
}


@lru_cache(maxsize=1)
def load_unit_human_faces():
    """Load corpus/en/contracts/unit-human-faces.json in memory for human-facing web views."""
    if not UNIT_HUMAN_FACES_PATH.is_file():
        return {}
    data = json.loads(UNIT_HUMAN_FACES_PATH.read_text(encoding='utf-8'))
    units = data.get('units')
    return units if isinstance(units, dict) else {}


def genre_badge(kind, *, audience='practitioner'):
    badge_key = 'agent_spec' if audience == 'agent_spec' else kind
    label = GENRE_BADGE_LABELS.get(badge_key, kind.title())
    return f'<span class="genre-badge genre-badge--{escape(badge_key, quote=True)}">{escape(label)}</span>'


def at_a_glance_card(uid, face, *, available_scenarios=None):
    """Render the practitioner At a glance summary card on /unit/{id}."""
    if not face or face.get('audience') != 'practitioner':
        return ''
    minutes = face.get('reading_minutes')
    read_time = f'<span class="read-time">~{int(minutes)} min read</span>' if isinstance(minutes, int) and minutes > 0 else ''
    when_text = face.get('when_you_need_this', '')
    get_text = face.get('what_you_get', '')
    paired = face.get('paired_scenario_id')
    cta = ''
    if paired and (available_scenarios is None or paired in available_scenarios):
        cta = (
            '<p class="at-a-glance-actions">'
            f'<a class="button" href="{escape(connect_url(paired), quote=True)}">'
            'Apply this method with your AI →</a></p>'
        )
    return (
        '<aside class="at-a-glance" aria-label="At a glance">'
        '<div class="at-a-glance-head"><span class="at-a-glance-title">At a glance</span>'
        + read_time + '</div>'
        '<dl>'
        '<dt>When you need this</dt><dd>' + escape(when_text) + '</dd>'
        '<dt>What you get</dt><dd>' + escape(get_text) + '</dd>'
        '</dl>' + cta + '</aside>'
    )


def agent_spec_banner(catalogue_url='/catalogue'):
    """Render the prominent barrier banner on internal AI specification units (OM.G04, G05, G08, G17)."""
    target = catalogue_url or '/catalogue'
    return (
        '<aside class="agent-spec-banner" role="note" aria-label="Internal AI routing specification">'
        '<p class="agent-spec-banner-title">INTERNAL AI ROUTING SPECIFICATION</p>'
        '<p>This document is an internal routing, protocol, or bibliography specification read automatically by '
        'MCP-connected AI assistants. If you are looking for practical methods, calculation models, or worked examples, '
        'start in the practitioner handbook or launch a guided scenario.</p>'
        '<p class="agent-spec-banner-actions">'
        f'<a class="button" href="{escape(target, quote=True)}">Browse Handbook for Managers &amp; Teams</a>'
        '<a class="button secondary" href="/connect?scenario=diagnose-case">Diagnose a case with your AI →</a>'
        '</p></aside>'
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

REPLY_EXAMPLE = (
    'Use the Applied Operations Management Handbook (AOM). Our report shows the average completion time for closed '
    'requests. A customer wants to know when their open request will be ready. '
    'What can I tell them now, and what should I check first?'
)

DEMO_PROMPTS = {
    'plan-work': (
        'Use the Applied Operations Management Handbook (AOM). Demo case (synthetic data): Plan one workday with two '
        'fixed review slots (10:00-11:00 and 15:00-16:00) and five tasks: (1) finalize a client release note due today, '
        '(2) triage 14 support escalations, (3) review a partner architecture proposal, (4) clean up next sprint '
        'backlog, and (5) prepare a quarterly summary due next week. Show what fits today, what to defer, '
        'the first action, and what could change the plan. Leave my calendar and trackers unchanged.'
    ),
    'answer-in-progress': REPLY_EXAMPLE,
    'prepare-case-review': (
        'Use the Applied Operations Management Handbook (AOM). Demo case (synthetic data): Prepare a 1-page review brief '
        'for a cross-team meeting. Work items sit for 4-6 days between engineering completion and QA sign-off. One lead '
        'blames unclear tickets; another blames shared staging contention. Set out the known facts, competing '
        'explanations, one check that distinguishes them, and the next step for each outcome.'
    ),
}


def client_guides(mcp_url=PUBLIC_MCP_URL):
    json_url = json.dumps(mcp_url)
    return (
        (
            'claude-web',
            'claude.ai',
            'Open Plugins -> Add -> Add custom connector. Name it Applied Operations Management Handbook, paste the '
            'server URL below, choose No sign-in, and select Add.',
            mcp_url,
            'Copy URL',
            'claude.ai server URL',
        ),
        (
            'claude-desktop',
            'Claude Desktop',
            'Open Settings -> Connectors -> Add custom connector. Name it Applied Operations Management Handbook, '
            'paste the remote connection URL below, choose No sign-in, and select Add '
            '(no local npm bridge required).',
            mcp_url,
            'Copy URL',
            'Claude Desktop server URL',
        ),
        (
            'chatgpt',
            'ChatGPT',
            'Enable Developer Mode in Settings -> Apps & Connectors, add a new MCP server with no authentication, '
            'and paste this endpoint:',
            mcp_url,
            'Copy URL',
            'ChatGPT server URL',
        ),
        (
            'antigravity',
            'Antigravity',
            'Add the remote MCP server to ~/.gemini/config/mcp_config.json (then check MCP Servers in Antigravity):',
            '{\n  "mcpServers": {\n    "operations-management": {\n      "url": ' + json_url + '\n    }\n  }\n}',
            'Copy config',
            'Antigravity config',
        ),
        (
            'cursor',
            'Cursor',
            'Add the remote MCP server to .cursor/mcp.json (project or user settings):',
            '{\n  "mcpServers": {\n    "operations-management": {\n      "url": ' + json_url + '\n    }\n  }\n}',
            'Copy config',
            'Cursor config',
        ),
        (
            'gemini',
            'Gemini CLI',
            'Register the remote HTTP MCP server from your terminal (or set "httpUrl" in ~/.gemini/settings.json):',
            'gemini mcp add --transport http operations-management ' + mcp_url,
            'Copy command',
            'Gemini CLI command',
        ),
        (
            'claude-code',
            'Claude Code CLI',
            'Register the remote HTTP server from your terminal (no login required):',
            'claude mcp add --transport http operations-management ' + mcp_url,
            'Copy command',
            'Claude Code command',
        ),
        (
            'codex',
            'Codex CLI',
            'Add the remote MCP server from your terminal:',
            'codex mcp add operations-management --url ' + mcp_url,
            'Copy command',
            'Codex CLI command',
        ),
        (
            'deepseek-harness',
            'DeepSeek Harness',
            'Add the remote MCP server plugin block to cordis.yml or cordis.patch.yml (no auth headers needed):',
            '- insert:\n'
            '    - id: mcp-operations-management\n'
            "      name: '@deepseek-ai/dsh-mcp-client'\n"
            '      config:\n'
            '        serverName: operations-management\n'
            '        transport: streamable-http\n'
            '        url: ' + mcp_url,
            'Copy config',
            'DeepSeek Harness config',
        ),
        (
            'deepseek',
            'DeepSeek',
            'Use DeepSeek with the handbook via DeepSeek Harness (see tab) or any MCP desktop/IDE client '
            'configured with your DeepSeek API key and the remote server URL below (in web chat without MCP, '
            'also paste the method’s canonical Markdown from its reading page):',
            mcp_url,
            'Copy URL',
            'DeepSeek server URL',
        ),
    )


CLIENT_GUIDES = client_guides(PUBLIC_MCP_URL)


def connect_url(key):
    return '/connect?scenario=' + key if key in known_scenario_keys() else '/connect'


def privacy_note(*, official=True):
    if official:
        body = (
            '<strong>operationsmanagement.tools</strong> and its author do not request, collect, store, or process '
            'personal data. There are no accounts, cookies, analytics trackers, data-collection forms, or request '
            'logs. Website search terms in URLs and read-only MCP tool '
            'arguments are matched in memory only against the public methods index without application logging or '
            'persistence — use general terms only, and keep personal data, employee or customer names, company '
            'identifiers, and confidential records in your local chat. '
            '<a href="/privacy">Read the privacy guarantee</a>.'
        )
    else:
        body = (
            'This Applied Operations Management Handbook (AOM) instance does not request, collect, store, or process '
            'personal data. The application has no accounts, cookies, analytics trackers, data-collection forms, or '
            'request logs. Website search terms in URLs and read-only MCP tool '
            'arguments are matched in memory only against the public methods index without application logging or '
            'persistence — use general terms only, and keep personal data, employee or customer names, company '
            'identifiers, and confidential records in your local chat. '
            '<a href="/privacy">Read the operator’s privacy notice</a> for hosting or reverse-proxy details.'
        )
    tech_details = (
        '<details class="privacy-tech"><summary>Technical verification for InfoSec &amp; security reviewers</summary>'
        '<p>HTTP and MCP request logging is disabled at the application process boundary '
        '(Uvicorn <code>access_log=False</code>). Built-in MCP slash-prompts accept only a closed mode selector '
        'and reject arbitrary user text without logging or echoing.</p></details>'
    )
    return (
        '<aside class="privacy-note" aria-label="No personal data processing">'
        '<p class="privacy-note-title">No personal data processing</p>'
        '<p>' + body + '</p>' + tech_details + '</aside>'
    )


def compact_privacy_strip(*, official=True):
    subject = (
        '<strong>operationsmanagement.tools</strong>' if official
        else 'This Applied Operations Management Handbook instance'
    )
    link_label = 'Read the privacy guarantee' if official else 'Read the operator’s privacy notice'
    return (
        '<aside class="privacy-strip" aria-label="No personal data processing">'
        '<p><strong>No personal data collected:</strong> ' + subject + ' has no accounts, cookies, analytics, or '
        'request logs. Keep case details in your local chat and send only '
        'general operating terms. <a href="/privacy">' + link_label + '</a>.</p></aside>'
    )


def ai_contrast_block(reading_urls=None, *, example_link='', include_demo_cta=False):
    c02_url = reading_urls.get('OM.C02') if reading_urls else None
    if not c02_url and example_link:
        if match := EXAMPLE_HREF_RE.search(example_link):
            c02_url = unescape(match.group(1))
    p12_url = reading_urls.get('OM.P12') if reading_urls else None
    refs = [
        f'<a href="{escape(c02_url, quote=True)}">Worked example (OM.C02)</a>'
        if c02_url else '<code>OM.C02</code> (open-request reply)',
        f'<a href="{escape(p12_url, quote=True)}">Handoff check (OM.P12)</a>'
        if p12_url else '<code>OM.P12</code> (handoff confirmation)',
    ]
    if include_demo_cta:
        refs.append('<a href="/connect?scenario=pm-2">Try the 60-second demo →</a>')
    ref_line = '<p class="contrast-links">Grounded in inspectable methods: ' + ' · '.join(refs) + '.</p>'
    return (
        '<section class="contrast-block" aria-labelledby="contrast-heading">'
        '<h2 id="contrast-heading">Ordinary AI vs AI + AOM Handbook</h2>'
        '<p>See the difference in eight seconds before connecting a client.</p>'
        '<div class="contrast-grid">'
        '<div class="contrast-card">'
        '<h3>Ordinary AI alone</h3>'
        '<ul>'
        '<li>Quotes closed-ticket averages as an ETA for an open customer request without checking queue position.</li>'
        '<li>Treats completed subtasks or green status updates as delivered work, missing stalled handoffs.</li>'
        '<li>Suggests generic process fixes (more standups or extra approvals) without checking what causes the wait.</li>'
        '</ul></div>'
        '<div class="contrast-card contrast-card--after">'
        '<h3>AI + AOM Handbook</h3>'
        '<ul>'
        '<li>Separates what you can honestly tell the customer now from what to check before promising a date (<code>OM.C02</code>).</li>'
        '<li>Distinguishes work completed internally from confirmed handoff receipt by the next team (<code>OM.P12</code>).</li>'
        '<li>Prepares a usable message or review brief while keeping your case facts inside your own chat.</li>'
        '</ul></div></div>' + ref_line + '</section>'
    )


def client_setup_tabs(mcp_url=PUBLIC_MCP_URL, *, show_copy=True):
    inputs = []
    labels = []
    panels = []
    for index, (slug, name, instructions, snippet, button_text, copy_label) in enumerate(client_guides(mcp_url)):
        checked = ' checked' if index == 0 else ''
        input_id = 'client-' + slug
        snippet_id = 'snippet-' + slug
        status_id = 'status-' + slug
        inputs.append(f'<input class="tab-input" type="radio" name="mcp-client" id="{input_id}"{checked}>')
        labels.append(f'<label class="tab-label" for="{input_id}">{escape(name)}</label>')
        copy_controls = (
            f'<div class="copy-actions">'
            f'<button class="button secondary" type="button" data-copy-target="{snippet_id}" '
            f'data-copy-status="{status_id}" data-copy-label="{escape(copy_label, quote=True)}" hidden>'
            f'{escape(button_text)}</button>'
            f'<span id="{status_id}" class="copy-status" role="status"></span></div>'
            '<noscript><p class="hint">Select the configuration above and copy it.</p></noscript>'
        ) if show_copy else '<p class="hint"><a href="/connect">Open interactive setup &amp; one-click copy →</a></p>'
        panels.append(
            f'<div class="tab-panel" data-client-panel="{slug}">'
            f'<p>{escape(instructions)}</p>'
            f'<pre id="{snippet_id}" tabindex="-1">{escape(snippet)}</pre>'
            + copy_controls + '</div>'
        )
    return (
        '<section class="client-setup" aria-labelledby="client-setup-heading">'
        '<h2 id="client-setup-heading">Quick setup by MCP client</h2>'
        '<p>Pick your client to view its 30-second setup. No account or API key is required.</p>'
        '<div class="client-tabs" role="radiogroup" aria-label="Choose MCP client">' + ''.join(inputs) +
        '<fieldset class="tab-group"><legend>Choose MCP client</legend>'
        '<div class="tab-strip">' + ''.join(labels) + '</div></fieldset>' +
        ''.join(panels) + '</div></section>'
    )


def scenario_showcase(scenarios_catalog, *, include_core=True, include_roles=True,
                      include_industries=True,
                      heading='Start with a working scenario',
                      intro='Choose a core task, IT role, or industry profile to open a ready prompt and MCP setup.',
                      radio_name='scenario-role',
                      heading_id='scenario-showcase-heading'):
    if not scenarios_catalog or not scenarios_catalog.get('scenarios'):
        return ''
    by_group = {}
    for item in scenarios_catalog['scenarios']:
        by_group.setdefault(item['group'], []).append(item)
    groups = []
    for group in scenarios_catalog.get('groups', ()):
        kind = group.get('kind')
        if kind == 'core' and not include_core:
            continue
        if kind == 'role' and not include_roles:
            continue
        if kind == 'industry' and not include_industries:
            continue
        if by_group.get(group['id']):
            groups.append(group)
    if not groups:
        return ''
    inputs = []
    labels = []
    panels = []
    safe_radio_name = escape(radio_name, quote=True)
    safe_heading_id = escape(heading_id, quote=True)
    for index, group in enumerate(groups):
        slug = group['slug']
        input_id = 'role-' + slug
        checked = ' checked' if index == 0 else ''
        group_items = by_group[group['id']]
        tab_title = 'Core Tasks' if group['id'] == 'core' else group['label']
        tab_label = f'{tab_title} ({len(group_items)})'
        inputs.append(f'<input class="tab-input" type="radio" name="{safe_radio_name}" id="{input_id}"{checked}>')
        labels.append(f'<label class="tab-label" for="{input_id}">{escape(tab_label)}</label>')
        cards = []
        for item in group_items:
            href = connect_url(item['id'])
            prompt_id = item.get('prompt_name', 'aom-' + item['id'])
            badge = item.get('deliverable_badge')
            meta_badge = (
                f'<span class="deliverable-badge">{escape(badge)}</span>'
                if badge else f'<code>/{escape(prompt_id)}</code>'
            )
            cards.append(
                '<article class="scenario-card">'
                f'<div class="scenario-card-meta">{meta_badge}</div>'
                f'<h3><a href="{escape(href, quote=True)}">{escape(item["title"])}</a></h3>'
                f'<p>{escape(item["summary"])}</p>'
                '<div class="scenario-card-actions">'
                f'<a class="button" href="{escape(href, quote=True)}">{escape(item["action_label"])}</a>'
                '</div></article>'
            )
        panels.append(
            f'<div class="role-panel" data-role-panel="{escape(slug, quote=True)}">'
            f'<div class="scenario-cards" data-count="{len(cards)}">' + ''.join(cards) + '</div></div>'
        )
    return (
        f'<section class="home-section scenario-showcase" aria-labelledby="{safe_heading_id}">'
        f'<h2 id="{safe_heading_id}">{escape(heading)}</h2>'
        f'<p>{escape(intro)}</p>'
        '<div class="role-tabs" role="radiogroup" aria-label="Choose scenario group">' + ''.join(inputs) +
        '<fieldset class="tab-group"><legend>Choose scenario group</legend>'
        '<div class="tab-strip">' + ''.join(labels) + '</div></fieldset>' +
        ''.join(panels) + '</div></section>'
    )


def first_question(key, choices, example_link, *, mcp_url=PUBLIC_MCP_URL, official=True, scenarios_catalog=None):
    picker, example = '', ''
    title = 'Try a working question'
    prompt = GENERIC_MY_CASE_PROMPT
    demo_prompt = REPLY_EXAMPLE
    prompt_badge = ''
    catalog = scenarios_catalog if scenarios_catalog is not None else load_scenarios()
    by_id = {item['id']: item for item in catalog.get('scenarios', ())}
    aliases = catalog.get('aliases', {})
    resolved_key = aliases.get(key, key) if key else None

    if resolved_key and resolved_key in by_id:
        item = by_id[resolved_key]
        title = item['title']
        rec_units = list(item.get('recommended_units', ()))
        entry_sec = item.get('entry_section', '')
        ordered_refs = ([entry_sec] if entry_sec and entry_sec not in rec_units else []) + rec_units
        route_units = ', '.join(ordered_refs)
        route_anchor = (
            f"\n\nAOM method route: scenario={item['id']} ({route_units})"
            if route_units else f"\n\nAOM method route: scenario={item['id']}"
        )
        prompt = item['visible_prompt_body'] + route_anchor
        demo_prompt = item['visible_demo_body'] + route_anchor
        prompt_id = item.get('prompt_name', 'aom-' + item['id'])
        prompt_badge = (
            f'<p class="meta">Slash command in Claude, Cursor, or Codex CLI: <code>/{escape(prompt_id)}</code></p>'
        )
    elif key and key in SCENARIOS:
        scenario = SCENARIOS[key]
        title = scenario.label
        prompt = 'Use the Applied Operations Management Handbook (AOM). ' + scenario.prompt + ' ' + PRIVACY_PROMPT_GUARD
        demo_prompt = DEMO_PROMPTS.get(key, REPLY_EXAMPLE)

    if choices:
        links = []
        for choice in choices:
            resolved_choice = aliases.get(choice, choice)
            active = ' aria-current="page"' if (choice == key or resolved_choice == resolved_key) else ''
            if resolved_choice in by_id:
                label = by_id[resolved_choice]['title']
            elif choice in SCENARIOS:
                label = SCENARIOS[choice].label
            else:
                label = choice
            links.append(f'<li><a href="{connect_url(choice)}#first-question"{active}>{escape(label)}</a></li>')
        picker = (
            '<details class="scenario-picker" id="choose-task">'
            f'<summary>Switch working scenario ({len(choices)} available)</summary>'
            '<nav aria-label="Choose a working scenario">'
            '<ul class="scenario-list">' + ''.join(links) + '</ul></nav></details>'
        )
    if resolved_key == 'answer-in-progress':
        example = ('<details><summary>Example of a customer question</summary><p>' +
                   escape(REPLY_EXAMPLE) + '</p>' + example_link + '</details>')
    elif not key:
        example = example_link
    prompt_tabs = (
        '<div class="prompt-tabs" role="radiogroup" aria-label="Choose prompt mode">'
        '<input class="tab-input" type="radio" name="prompt-mode" id="prompt-mode-my-case" checked>'
        '<input class="tab-input" type="radio" name="prompt-mode" id="prompt-mode-demo">'
        '<fieldset class="tab-group"><legend>Choose prompt mode</legend>'
        '<div class="tab-strip">'
        '<label class="tab-label" for="prompt-mode-my-case">My case template</label>'
        '<label class="tab-label" for="prompt-mode-demo">60-second demo</label>'
        '</div></fieldset>'
        '<div class="prompt-panel" data-prompt-panel="my-case">'
        '<p>Paste this template into your assistant and add your own details locally in that chat.</p>'
        '<pre id="question-text" tabindex="-1">' + escape(prompt) + '</pre>'
        '<div class="copy-actions">'
        '<button class="button" id="copy-question" type="button" data-copy-target="question-text" '
        'data-copy-status="question-copy-status" data-copy-label="Prompt" hidden>Copy prompt</button>'
        '<div id="question-copy-status" class="copy-status" role="status"></div></div>'
        '<noscript><p>Select the prompt above and copy it.</p></noscript>'
        '</div>'
        '<div class="prompt-panel" data-prompt-panel="demo">'
        '<p>Want to test AOM in 60 seconds without preparing your own case? Run this synthetic demo in your assistant.</p>'
        '<pre id="demo-question-text" tabindex="-1">' + escape(demo_prompt) + '</pre>'
        '<div class="copy-actions">'
        '<button class="button" id="copy-demo-question" type="button" data-copy-target="demo-question-text" '
        'data-copy-status="demo-copy-status" data-copy-label="Demo prompt" hidden>Copy demo prompt</button>'
        '<div id="demo-copy-status" class="copy-status" role="status"></div></div>'
        '<noscript><p>Select the demo prompt above and copy it.</p></noscript>'
        '</div></div>'
    )
    return (
        client_setup_tabs(mcp_url, show_copy=True) +
        '<section class="connect-step" aria-labelledby="first-question">'
        '<p class="kicker">Step 2 · Run your first prompt</p>'
        '<h2 id="first-question" tabindex="-1">' + escape(title) + '</h2>'
        + prompt_badge +
        '<p>Already connected? Copy the prompt into your assistant and add your details there. '
        'Copying does not send anything. If you need to connect first, use the '
        '<a href="#server-address">server address</a>. No skill installation is required.</p>'
        + prompt_tabs + example + picker + '</section>'
        + privacy_note(official=official)
    )


def home_introduction(catalogue_url, reading_urls, *, show_book, mcp_url=PUBLIC_MCP_URL, official=True,
                      scenarios_catalog=None):
    introduction = (
        '<div class="hero"><div class="hero-copy"><h1>' + BRAND_NAME + '</h1>'
        '<p class="lead"><strong>An open library of methods for operations managers and the people who plan, run, '
        'and improve day-to-day work.</strong> You can read the handbook on this website or connect your AI assistant '
        'to the same collection.</p>'
        '<p>Operations managers decide what work can start, how to use people’s time and shared equipment, '
        'and what the organization can promise its customers. Those decisions involve trade-offs. '
        'Taking an urgent order may delay an order you have already promised. Keeping some capacity free gives you '
        'room to respond when priorities change, but that flexibility comes at a cost.</p>'
        '<p>The handbook helps you understand how work moves through an operation, investigate why a problem occurs, '
        'and judge which trade-offs make sense in your situation.</p></div>'
        + (HERO_MEDIA if show_book else '') + '</div>'
    )
    if scenarios_catalog and scenarios_catalog.get('scenarios'):
        assistant_uses = scenario_showcase(
            scenarios_catalog,
            include_core=True,
            include_roles=True,
            include_industries=True,
            heading='What can you do with your AI assistant?',
            intro='Pick a core task, IT role, or industry profile to open its ready prompt and MCP setup.',
        )
    else:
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
        '<a href="/connect">Connect your AI assistant</a></p></div>'
        + privacy_note(official=official)
        + client_setup_tabs(mcp_url, show_copy=False)
        + '</section>'
    )
    contrast = ai_contrast_block(reading_urls, include_demo_cta=bool(reading_urls))
    obs_url = reading_urls.get('OM.P15')
    chg_url = reading_urls.get('OM.P13') or reading_urls.get('OM.P10')
    starts = [
        (obs_url, 'Unsure where to start? Reconstruct what actually moves through the operation, '
         'where work waits, and what changed for the recipient.', 'Investigate an observed problem'),
        (chg_url, 'If someone has already suggested a new rule, tool, or batch policy, test which problem '
         'the proposal solves before committing capacity.', 'Assess a proposed change'),
    ]
    if 'OM.C02' in reading_urls:
        starts.append((reading_urls['OM.C02'],
                       'If you would like to see a method in use first, follow a worked example. A service owner '
                       'has an average completion time for past requests. What can they tell someone whose request is still open?',
                       'Read the worked example'))
    choices = ''.join(
        f'<p>{description} <a href="{escape(target_url, quote=True)}">{label}</a></p>'
        for target_url, description, label in starts if target_url
    )
    situation = ('<section class="home-section home-situation"><h2>Start with your situation</h2>' +
                 choices + '</section>') if choices else ''
    return introduction + assistant_uses + uses + access + contrast + situation


ICON_64_PNG_B64 = (
    'iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAIAAAAlC+aJAAAKlUlEQVR42rVaXYhdVxVe3z5n7mTm'
    'zvQmM0mcJmltYkISDbGJP0joQ33pS7E++Sa2oKCIIii04KuE0Ie+6IOQBw0++FYKKlQEf8CK+tCg'
    'mFqJNalNTTKk80ecySRz7/l82Pvs/33uxKaXEO49c87Ze6+91re+9a2NjdV3RYT6HwlAiVCkEYFQ'
    'BEpE3wARiogI2isdH5g3mKfg/YnePdFF+37/KXr3IBxCROpgZoBdDPSF9jvCqcN7SgqDpT/9sVk2'
    'QbSYjjVQpCZJAYUCgUBEGlLgZh8Nr59vCqMGV9huojdpuzndHzsu29+0IwAkBcY1FL1lkiSpv2f9'
    'hInlGFwnqYcihSJEOhvGkzMj5l5uDUHvMqltbS7V/it8Z8q6KXK+bu1KGieEccD4DQh/Q/Rc4rFi'
    'X28fo3vKraQubCHteyPn8d/u+wZEADBZthTCBvkby1dt5FCgvUiElNq9FHZtZn0Asm9BbhgkVix5'
    'dtbS28E3tk/Qm2cdBt12P0hM221FjLM0uiHBw0poyGk/qmPWJEuGZPd2Q97PByLK2220IQlAw5r/'
    'UShOAvB8CAU4MvHkvYVI1onE/0pw6c/MW0DgoghgphDEoftHs795a+XiG1eGo0Z7ndqxU03M5PyZ'
    '5bhI07rFAp46vGvf/FSH11FcLNcch0LRi37zx799+fnv37k7BIwvTu79ZD04VNgnFAI4uoVCCMxO'
    '/OCbp/bNT0W7DYObiFJlXYArl0Ij3Pzuixc27w4FQXIRncBElXeuEBYgBRJOLPVquGznA6WI+DBa'
    'zlj2hkZw7eaytOYKb3Cszx/FgrMFb8tZfNehywzxjPz0h/DldtQcAJVcqx00dA64tB8+6lsMngs7'
    'bkHGZgOSLdCXAAsuBpikZplPETl49gkN7gMzyc6UQ6FZYSMiBEUEPqK1xlZh5lUlFPIJUydlHAvq'
    '2B5NsFze/URhCD9IohiA6IDSZs5yifvJVtCUnNtYdBBTsvi7n1//2U8mZgdHvnF2cv5DHSaMdoBm'
    'SMmQuXjONEy3czGJs0RwUxiBW3dlc2Pr1o31a5fLW89MEBs8LNieOU/rWAHTHEuWi0t4xLxrx4wL'
    'EWUU2oZ/k2YgigibbYZEeTSYysV899Gtq/as8/UJXWGDshlEFwDs5HWwmT0sB+g/6irwiPOwKwnC'
    '0D54keT5DsWbHtIEiUKhVdpN+rN3BA7OZfwkC4xzBT2fOrKVNj1CcxUtbJlMGXLpG5vik1d6yVrY'
    '0EfSiMCyaBcV8yxmplpWQaz3EBTQOm/jlAcyRwu8sKVHixoa65ENBSKqqrpTY5iJKWjTHxPi24Xg'
    'bAwemOxdqqcJenbS5EDP1NAkbVBM7Ts498RT1fTsQ8dPd8d/HQUcSR8aWRanEmgnoWR4Z3R3RZqh'
    'FQ8gQK9f9Qa6eGppYKsZGcyw1FdDWjM48YnBidNjBgaErLOVzH2UhC3VZDPceu/ScO1fwlFspMGh'
    'au+nhA31LkGEjuYYckqbAADI3aXFzZvvVNOzswePeeQgtwPwigZVEH+CUigULyAiHBG4995fRmtX'
    'so82d9fuLb2haSQF9cwBVc+EJRkdkpICrLz++xuv/AiqOvSts4PDJzsoc80cNjFJlDDe3lSzjylU'
    'bEyMQlVqclezvjhau1rao2ZzudlcFkDYUERG93q7T4aeiUCfJSGiBGya4e3VLqZF1shJDJF82WrX'
    'ze2Nrd78iZFUQX6DGi3/vSNG1PRCveuINEMRJVBqxxxFQK+kyEQaSKIsOdhMWrt9KxOJ64vL5374'
    '8qu//vPtzS1ACRug3SomFC0ZSE1MV9MLWpV19aot46lDGK449tXZcZ/akm+2Vlchel555+YzX/ne'
    '0tqGANI0qJQoFe5aZ+lgShO6KskbB65Os1zA4jnGsit64i4Ejtn5/vGdsxeWVtcXdj909oXnPv3x'
    'Y5/52i9G6DkEhAJkuPTm1vI/pMBgubUx3FiUZiiAQFU75qAmBTmEiHInxmei2qs7MtrbP9/+z58u'
    'vilVdeGlbz/+0Q83rO6tXB4Nh7YBAqCeeaTq799avSzM6/6j9RujjRvGUyn13LHe/Ekh/KwWqQgw'
    'DMSv0vLAWHfSDXnr3zcFWJgfPP6xQ8JGpBmtvjUK51n1BtWuo9XMo6Pbb+eDeGpe9fe3SQz17AEC'
    'iGr/hLuQAiX17GBMDEQKgDWGzgnD4VBEJnsTxhzMCe+qEo56e09tVb1sIlOTg4m547FnoUNCl52n'
    'n9hx4GA93Z957GhXN8pSCZZU8thMCPOY01KAXm/P6Ym546PNFWm26HE2Vfd9N0GiP3pXCCEpk3sW'
    'JvcsGMkFLNf3OojbjmJGhWYEkkyzCX35vtpR9R/OC3BBy4loiyE43VyLJ4DC2qXXVy7+oe739z/9'
    'RdWb7GDCtSGFBYVecxR2FysJA0fUlrVlgK80sWWj0GQ26KdtXr+68tovVY3+oeNzJ890qxK0WnbG'
    'zuUMFdwDECCK6nPs/brFaOOv1bNEKYoyorcGrdGwW9apvafjCt8VyJn+mP8NUZ847uZCkC5EeWvU'
    'JRpsrQyKUHWkCTeK6m4KwXoJOmpTpu0cptVtWCA7lsikcIdZEiRQKLI7oHwXTnPZreXbApmZmkzr'
    'bse5qPNOJvWDROKHYA4P2j5zUmkU6Ry9Rk6Qsxs7+6W18z99VaDOnD7aUbOXOnxwpqVP/KzMLG0R'
    '3G60NoQICU9HHpOJkTQCl1Zuv3T+lTv3tn712l+Xl9cGs9Nff/Zps9u5WpeJDzASA9iWWhlPjaoP'
    'OtENbYFfRhHawx4+bqz9d+PHL/9W2IhSC3vnzp/76sN7d3pCUbwBrYLrnCUo2BrG0Gy61ZLpfJtU'
    'L5joyVR/YmbQf+RwJ4KHNbF+x6C/47kvfHairo5/ZN/nnzrTn+5tWx80GGJ9KFxQg1TNp2QYMGXh'
    'yWcWnvycfqgDRulTCbsPe+YGLz7/pVY3GMPJkz1R4rSTVJxuXODZ2GfafbYCTKf/0GvyoWAY1xYf'
    'UyGlmSBqsGYwdlzBgg7rsbWNKh5PsJUd0f6PuA+Z10q9nqCvMiNZDwI90JcHQWROKeUaP4pd/Qtv'
    'DYZ48NF9u53wSoSiJINJWzujDQzlZ2S2dvQeoUXYUkuDbLX8KJGR2zgGJyLnXnh2enIix5Nou1ue'
    '4uufSvAPQfkRksjeXVnfZBeb+LG++q49Raa2BzeLSysXL10djho9I9XbWU3MMujmOrEwc54uiybe'
    's6eO7FzYNVXCTVtmmmJhfeWaKVbhDihGzTMm3k4wp6Mjug7jz8z+NdPTZldHhs4urp2udEOvaTel'
    'SUgPRcZ7V0Sm9ZWmTd2ESG7NXYp9sRHVmt4sJTgz1/jNNS/vq4LY4+UvtwmpzuZIJcq76r+nwBr8'
    'LbM9k9xZidbZdL9SoWiKDMJxbDOvDIzjchaQcTDVLaZb3OP76kL+/81Lul6IkGwSaqA6GxeASJPo'
    'VexA2Qc6dT/vlgavrbKJdpWtTucxXVIfnmDS2XP+yw9g9nSB5U52moOv0PVPrSdeuRNvaFsBlt7B'
    'B2nJ9eYfqPW9xBYeFfJ7SDakVUQY8cHM6cHtDAOc0QWNX48j6foik8hCQY2SGoflo8QJ9wiTtQfy'
    'ND1T0w/J1hD/Aw00khGOCXNLAAAAAElFTkSuQmCC'
)
ICON_64_PNG_BYTES = b64decode(ICON_64_PNG_B64)


def favicon_ico_bytes(png32_bytes=None):
    """Build a standards-compliant multi-size (32x32 + 64x64) PNG-in-ICO binary."""
    frames = []
    if png32_bytes:
        frames.append((32, 32, png32_bytes))
    frames.append((64, 64, ICON_64_PNG_BYTES))
    header = struct.pack('<HHH', 0, 1, len(frames))
    offset = 6 + 16 * len(frames)
    entries = []
    payloads = []
    for width, height, data in frames:
        w_byte = 0 if width >= 256 else width
        h_byte = 0 if height >= 256 else height
        entries.append(struct.pack('<BBBBHHII', w_byte, h_byte, 0, 0, 1, 32, len(data), offset))
        payloads.append(data)
        offset += len(data)
    return header + b''.join(entries) + b''.join(payloads)


def icon(origin=None):
    src = origin + MARK if origin else 'data:image/svg+xml;base64,' + b64encode((ASSETS / 'mark.svg').read_bytes()).decode('ascii')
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


def search_box(query='', *, fields='', hidden='', placeholder='Situation, words, title or ID'):
    return (
        '<form class="method-search" action="/search" role="search" aria-label="Find a method">'
        '<div class="search-row"><label class="search-field"><span class="visually-hidden">Find a method</span>'
        '<input type="search" name="q" maxlength="4096" placeholder="' + escape(placeholder, quote=True) + '" value="'
        + escape(query, quote=True) + '"></label><button class="button">Search</button></div>'
        + fields + hidden + '</form>'
    )


def header_search(unit_count=None):
    resolved = unit_count if unit_count is not None else len(load_unit_human_faces())
    placeholder = f'Search {resolved} materials…' if resolved else 'Search materials…'
    form = (
        '<form class="header-search-form" action="/search" method="get" role="search" aria-label="Search handbook">'
        '<label class="header-search-field"><span class="visually-hidden">Search methods</span>'
        '<input type="search" name="q" maxlength="512" placeholder="' + escape(placeholder, quote=True) + '">'
        '</label><button class="header-search-btn" type="submit">Go</button></form>'
    )
    return (
        '<div class="header-search-desktop">' + form + '</div>'
        '<details class="mobile-search"><summary aria-label="Search methods">Search</summary>'
        '<div class="mobile-search-panel">' + form + '</div></details>'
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
        '<p>' + BRAND_NAME + ' — public methods for people and AI assistants.</p></div>'
        '<div class="publisher-links"><nav aria-label="Library information">'
        '<a href="/about">About, provenance &amp; feedback</a><a href="/privacy">Privacy policy</a>'
        '<a href="/editions">Source editions &amp; update status</a></nav>'
        f'<p>GitHub repository<br><a href="{SOURCE_REPO}">github.com/ansea09/ai-operations-manager</a></p>'
        f'<p><a href="{LICENSING}">Source licences</a> · Original library texts use CC BY 4.0. Project code uses MIT. '
        'Third-party material retains its own terms.</p></div></div>'
        '<div class="publisher-edition"><p>' + edition_summary(edition_data) + '</p>' + edition + '</div>'
    )


def about_library(contact_label='', *, official=True):
    contact = ('<p><a href="/feedback">' + escape(contact_label) + '</a> about applying a method.</p>'
               if contact_label else '')
    return (
        '<article class="info-page"><h1>About, provenance &amp; feedback</h1>'
        '<h2 id="author">Anna Lubenchenko</h2><p>Anna Lubenchenko writes and maintains the ' + BRAND_NAME + ' (AOM). '
        'This English-language handbook gives people and their AI assistants access to the same operations methods.</p>'
        + privacy_note(official=official) +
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
    def _freshness_text(value):
        if value == 'unknown':
            return 'Bundled directly in this release snapshot.'
        return 'Upstream freshness is ' + escape(value) + '.'
    revisions = ''.join('<li>' + escape(row['source']) + ' · <code>' + escape(row['revision']) +
                        '</code><br>' + _freshness_text(row['freshness']) + '</li>'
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


def _sync_instance_presentation(content, *, section, official):
    if not official:
        official_note = privacy_note(official=True)
        if official_note in content:
            content = content.replace(official_note, privacy_note(official=False))
    if section == 'connect':
        match = SERVER_ADDRESS_RE.search(content)
        if match:
            actual_mcp_url = unescape(match.group(1))
            if actual_mcp_url != PUBLIC_MCP_URL:
                default_tabs = client_setup_tabs(PUBLIC_MCP_URL, show_copy=True)
                if default_tabs in content:
                    content = content.replace(default_tabs, client_setup_tabs(actual_mcp_url, show_copy=True), 1)
    return content


DEFAULT_META_DESCRIPTION = (
    'An open, zero-data handbook of practical operations methods, calculation models, and worked cases. '
    'Connect it to Claude, ChatGPT, or Cursor in 60 seconds so your AI catches unaccepted handoffs, '
    'gamed KPIs, and scope traps—or read directly in your browser.'
)


def layout(title, content, snapshot, *, public, section='', catalogue='/catalogue', search=None, version='',
           official=False, edition_data=None, contact_label='', scenario=None, unit_count=None,
           description=DEFAULT_META_DESCRIPTION, canonical_url='', robots='', og_type='website',
           og_image='', json_ld=None):
    def nav_link(url, label, key, *, css_class=''):
        active = ' aria-current="page"' if key == section else ''
        cls = f' class="{css_class}"' if css_class else ''
        return f'<a{cls} href="{escape(url, quote=True)}"{active}>{label}</a>'

    content = _sync_instance_presentation(content, section=section, official=official)
    resolved_count = unit_count
    if resolved_count is None and edition_data and isinstance(edition_data.get('completeness'), dict):
        resolved_count = edition_data['completeness'].get('available_units')
    if resolved_count is None:
        resolved_count = len(load_unit_human_faces())
    handbook_label = f'Handbook ({resolved_count})' if resolved_count else 'Handbook'
    navigation = nav_link('/', 'Overview', 'home')
    if catalogue:
        navigation += nav_link(catalogue, handbook_label, 'catalogue')
    if contact_label:
        navigation += nav_link('/feedback', escape(contact_label), 'feedback')
    navigation += nav_link(connect_url(scenario), 'Connect your AI →', 'connect', css_class='nav-cta')
    discovery = 'Public methods handbook' if public else 'Local methods handbook'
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
    og_title = title if BRAND_NAME in title else f'{title} — {BRAND_NAME}'
    meta_desc = description or DEFAULT_META_DESCRIPTION
    robots_tag = f'<meta name="robots" content="{escape(robots, quote=True)}">' if robots else ''
    canonical_tags = (
        f'<link rel="canonical" href="{escape(canonical_url, quote=True)}">'
        f'<meta property="og:url" content="{escape(canonical_url, quote=True)}">'
    ) if canonical_url else ''
    resolved_og_image = og_image or ((PUBLIC_ORIGIN + OG_CARD_PATH) if official else '')
    if resolved_og_image:
        is_wide_card = resolved_og_image.endswith('og-card.png')
        img_dims = (
            '<meta property="og:image:type" content="image/png">'
            '<meta property="og:image:width" content="1200">'
            '<meta property="og:image:height" content="630">'
            f'<meta property="og:image:alt" content="{escape(BRAND_NAME, quote=True)} — practical operations methods, calculation models, worked cases, and MCP server">'
        ) if is_wide_card else ''
        tw_card = 'summary_large_image' if is_wide_card else 'summary'
        social_img_tags = (
            f'<meta property="og:image" content="{escape(resolved_og_image, quote=True)}">'
            + img_dims +
            f'<meta name="twitter:card" content="{tw_card}">'
            f'<meta name="twitter:title" content="{escape(og_title, quote=True)}">'
            f'<meta name="twitter:description" content="{escape(meta_desc, quote=True)}">'
            f'<meta name="twitter:image" content="{escape(resolved_og_image, quote=True)}">'
        )
    else:
        social_img_tags = (
            '<meta name="twitter:card" content="summary">'
            f'<meta name="twitter:title" content="{escape(og_title, quote=True)}">'
            f'<meta name="twitter:description" content="{escape(meta_desc, quote=True)}">'
        )
    ld_tag = ''
    if json_ld:
        safe_ld = (
            json.dumps(json_ld, ensure_ascii=False)
            .replace('<', '\\u003c')
            .replace('>', '\\u003e')
            .replace('&', '\\u0026')
        )
        ld_tag = f'<script type="application/ld+json">{safe_ld}</script>'
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<meta name="description" content="{escape(meta_desc, quote=True)}">'
        + robots_tag + canonical_tags +
        f'<meta property="og:site_name" content="{escape(BRAND_NAME, quote=True)}">'
        '<meta property="og:locale" content="en_US">'
        f'<meta property="og:title" content="{escape(og_title, quote=True)}">'
        f'<meta property="og:description" content="{escape(meta_desc, quote=True)}">'
        f'<meta property="og:type" content="{escape(og_type, quote=True)}">'
        + social_img_tags + ld_tag +
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        f'<link rel="ai-catalog" href="{CATALOG}" type="application/ai-catalog+json">'
        '<link rel="icon" href="/favicon.ico" sizes="32x32 64x64">'
        f'<link rel="icon" type="image/svg+xml" href="{MARK}">'
        '<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-light-32.png" media="(prefers-color-scheme: light)">'
        '<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-dark-32.png" media="(prefers-color-scheme: dark)">'
        '<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">'
        '<meta name="theme-color" content="#f7f4eb" media="(prefers-color-scheme: light)">'
        '<meta name="theme-color" content="#0f1724" media="(prefers-color-scheme: dark)">'
        '<link rel="stylesheet" href="/assets/library.css"><title>' + escape(title) + '</title>' + script + '</head>'
        '<body><a class="skip" href="#main">Skip to content</a><header class="site-head"><div class="wrap head-row">'
        f'<a class="wordmark" href="/" aria-label="{BRAND_NAME}">'
        + MARK_IMAGE +
        f'<span class="brand-full" aria-hidden="true">{BRAND_NAME}</span>'
        f'<span class="brand-short" aria-hidden="true">{BRAND_SHORT}</span></a>'
        + ('' if section == 'feedback' else header_search(resolved_count)) +
        '<nav class="top-nav" aria-label="Main navigation">' + navigation + '</nav></div></header>'
        '<main class="wrap" id="main">' + content + '</main><footer class="site-foot"><div class="wrap">'
        + search_tools + footer + '</div></footer></body></html>'
    )
