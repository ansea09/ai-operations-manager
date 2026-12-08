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
PUBLIC_MCP_URL = 'https://operationsmanagement.tools/mcp'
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
            'Use DeepSeek with the handbook via DeepSeek Harness (see tab), any MCP desktop/IDE client configured '
            'with your DeepSeek API key and the remote connection URL below, or paste the Step 2 prompt directly '
            'into chat.deepseek.com:',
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
        ) if show_copy else ''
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
        '<div class="client-tabs">' + ''.join(inputs) +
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
        '<div class="role-tabs">' + ''.join(inputs) +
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
        route_units = ', '.join(item.get('recommended_units', ()))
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
        '<div class="prompt-tabs">'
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
    return introduction + assistant_uses + uses + access + contrast + situation


ICON_64_PNG_B64 = (
    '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'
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
    placeholder = f'Search {resolved} methods (EN / RU)…' if resolved else 'Search methods (EN / RU)…'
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
    'An open, zero-data handbook of 57 operational methods and calculation models. '
    'Connect it to Claude, ChatGPT, or Cursor in 60 seconds so your AI catches unaccepted handoffs, '
    'gamed KPIs, and scope traps—or read directly in your browser.'
)


def layout(title, content, snapshot, *, public, section='', catalogue='/catalogue', search=None, version='',
           official=False, edition_data=None, contact_label='', scenario=None, unit_count=None,
           description=DEFAULT_META_DESCRIPTION):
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
    og_title = BRAND_NAME if title == BRAND_NAME else f'{title} — {BRAND_NAME}'
    meta_desc = description or DEFAULT_META_DESCRIPTION
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<meta name="description" content="{escape(meta_desc, quote=True)}">'
        f'<meta property="og:title" content="{escape(og_title, quote=True)}">'
        f'<meta property="og:description" content="{escape(meta_desc, quote=True)}">'
        '<meta property="og:type" content="website">'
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
