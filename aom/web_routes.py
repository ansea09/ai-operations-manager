"""Website HTML routes, static assets, and HTTP operational endpoints."""
from html import escape
import json
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit

from . import __version__, release_policy
from .archives import archived_source
from .common import AOMError, sha256_bytes
from .constraints import valid_identifier
from .discovery import kind_label, profile_route, question_routes
from .guidance import BOOTSTRAP
from .mcp_adapter import TOOL_TITLES
from .reading import ReadingView, external_url, material_label, unit_url
from .scenarios import known_scenario_keys
from .web import (ASSETS, BOOK, BRAND_NAME, CATALOG, SERVER_CARD_PATH, WELL_KNOWN_SERVER_CARD_PATH, DEFAULT_META_DESCRIPTION, HERO_MEDIA,
                  ICON_64_PNG_BYTES, MARK_IMAGE, OG_CARD_PATH, PUBLIC_ORIGIN,
                  PRACTITIONER_RUBRICS, SCENARIOS, about_library, agent_spec_banner, ai_contrast_block,
                  at_a_glance_card, compact_privacy_strip, connect_url, edition_page, favicon_ico_bytes,
                  first_question, genre_badge, home_introduction, icons, layout,
                  load_unit_human_faces, privacy_note, scenario_showcase, search_box)


def build_web_routes(library, *, public=None, official=False, managed_origins=(),
                     feedback, health_threads=None, ready_snapshot=None):
    import anyio
    from starlette.requests import Request
    from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
    from starlette.routing import Route
    from .feedback_routes import MATERIAL_LABELS

    catalog_path = CATALOG

    async def invoke(tool, args):
        return await anyio.to_thread.run_sync(library.call, {'tool': tool, 'arguments': args})

    async def load_scenarios_catalog(expected_snapshot=None):
        try:
            return await anyio.to_thread.run_sync(library.list_scenarios, expected_snapshot)
        except AOMError:
            return None

    def canonical_base(request=None):
        if official:
            return PUBLIC_ORIGIN
        if public is not None:
            return public.origin
        if request is not None:
            return site_origin(request)
        return ''

    async def page(title, content, snapshot='unavailable', status=200, *, search_form=None,
                   section='', catalogue='/catalogue', version='', corpus_status=None, scenario=None, unit_count=None,
                   description='', canonical_path='', robots='', og_type='website', json_ld=None, request=None):
        edition_data = None
        visible_snapshot = None if official and snapshot == 'unavailable' else snapshot
        if official and snapshot != 'unavailable':
            if corpus_status is None:
                try:
                    corpus_status = await invoke('get_corpus_status', {})
                except Exception:
                    # Optional edition metadata must not take down the privacy notice or a completed read.
                    corpus_status = {}
            if corpus_status.get('status') == 'ok' and snapshot in (None, corpus_status['snapshot']):
                edition_data = corpus_status['data']
                visible_snapshot = corpus_status['snapshot']
        resolved_version = version or (edition_data.get('server_version', '') if edition_data else '') or __version__
        c_base = canonical_base(request)
        effective_robots = robots or ('noindex' if status >= 400 else '')
        canonical_url = (c_base + canonical_path) if (c_base and canonical_path and status < 400) else ''
        og_img = (c_base + OG_CARD_PATH) if (official and c_base) else ((c_base + '/assets/icon-512-light.png') if c_base else '')
        body = layout(title, content, visible_snapshot, public=public is not None, section=section,
                      catalogue=catalogue, search=search_form, version=resolved_version, official=official,
                      edition_data=edition_data, contact_label=feedback.contact_label if feedback.enabled else '',
                      scenario=scenario, unit_count=unit_count, description=description or DEFAULT_META_DESCRIPTION,
                      canonical_url=canonical_url, robots=effective_robots, og_type=og_type,
                      og_image=og_img, json_ld=json_ld)
        policy = ("default-src 'none'; style-src 'self' https://fonts.googleapis.com; img-src 'self' data:; "
                  "font-src https://fonts.gstatic.com; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        if section == 'connect':
            policy += "; script-src 'self'"
        headers = {'Cache-Control': 'no-store', 'Content-Security-Policy': policy,
                   'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer'}
        if snapshot is not None:
            headers['X-AOM-Snapshot'] = snapshot
        return HTMLResponse(body, status_code=status, headers=headers)

    asset_types = {
        'library.css': 'text/css; charset=utf-8',
        'connect.js': 'application/javascript; charset=utf-8',
        'mark.svg': 'image/svg+xml',
        'mark-light.svg': 'image/svg+xml',
        'mark-dark.svg': 'image/svg+xml',
        'favicon-light-32.png': 'image/png',
        'favicon-dark-32.png': 'image/png',
        'apple-touch-icon.png': 'image/png',
        'icon-512-light.png': 'image/png',
        'icon-512-dark.png': 'image/png',
        'handbook-mcp-light.webp': 'image/webp',
        'handbook-mcp-dark.webp': 'image/webp',
        'og-card.png': 'image/png',
    }
    def _pack_mem_asset(raw_bytes, media_type):
        return (raw_bytes, media_type, '"' + sha256_bytes(raw_bytes)[:32] + '"')

    in_memory_assets = {}
    for asset_name, media_type in asset_types.items():
        asset_path = ASSETS / asset_name
        if asset_path.is_file():
            in_memory_assets[asset_name] = _pack_mem_asset(asset_path.read_bytes(), media_type)

    png32_raw = in_memory_assets['favicon-light-32.png'][0] if 'favicon-light-32.png' in in_memory_assets else None
    apple_raw = in_memory_assets['apple-touch-icon.png'][0] if 'apple-touch-icon.png' in in_memory_assets else ICON_64_PNG_BYTES
    root_assets = {
        '/favicon.ico': _pack_mem_asset(favicon_ico_bytes(png32_raw), 'image/x-icon'),
        '/favicon.png': _pack_mem_asset(ICON_64_PNG_BYTES, 'image/png'),
        '/apple-touch-icon.png': _pack_mem_asset(apple_raw, 'image/png'),
    }

    def _serve_mem_asset(request, entry):
        if entry is None:
            return Response(status_code=404)
        raw_bytes, media_type, etag = entry
        headers = {
            'Cache-Control': 'public, no-cache',
            'ETag': etag,
            'X-Content-Type-Options': 'nosniff',
            'Referrer-Policy': 'no-referrer',
            'Content-Security-Policy': "default-src 'none'",
        }
        if media_type.startswith('image/'):
            headers['Cross-Origin-Resource-Policy'] = 'cross-origin'
        inm = request.headers.get('if-none-match', '')
        if inm == '*' or any(tag.strip().removeprefix('W/') == etag for tag in inm.split(',')):
            return Response(status_code=304, headers=headers)
        if request.method == 'HEAD':
            headers['Content-Length'] = str(len(raw_bytes))
            return Response(b'', media_type=media_type, headers=headers)
        return Response(raw_bytes, media_type=media_type, headers=headers)

    async def asset(request):
        return _serve_mem_asset(request, in_memory_assets.get(request.path_params['name']))

    async def root_asset(request):
        return _serve_mem_asset(request, root_assets.get(request.url.path))

    async def robots_txt(request):
        c_base = canonical_base(request)
        lines = ['User-agent: *', 'Allow: /', 'Disallow: /search']
        if c_base:
            lines.append(f'Sitemap: {c_base}/sitemap.xml')
        raw = ('\n'.join(lines) + '\n').encode('utf-8')
        return _serve_mem_asset(request, _pack_mem_asset(raw, 'text/plain; charset=utf-8'))

    async def sitemap_xml(request):
        c_base = canonical_base(request)
        status_res = await invoke('get_corpus_status', {})
        lastmod = ''
        snapshot = None
        if status_res.get('status') == 'ok':
            snapshot = status_res.get('snapshot')
            built_at = status_res.get('data', {}).get('built_at', '')
            if isinstance(built_at, str) and len(built_at) >= 10:
                lastmod = built_at[:10]
        paths = ['/', '/introduction', '/catalogue', '/connect', '/privacy']
        if feedback.enabled:
            paths.append('/feedback')
        if official:
            paths.extend(['/about', '/editions'])
        if snapshot:
            toc = await invoke('get_table_of_contents', {'publication': 'AOM.Library', 'expected_snapshot': snapshot})
            if toc.get('status') == 'ok':
                if any(p.get('id') == 'software-operations' for p in toc['data'].get('profiles', ())):
                    paths.insert(4, '/software-operations')
                sitemap_faces = load_unit_human_faces()
                for row in sorted(toc['data'].get('sections', ()), key=lambda r: r['id']):
                    if sitemap_faces.get(row['id'], {}).get('audience') == 'agent_spec':
                        continue
                    paths.append('/unit/' + quote(row['id'], safe=':._-'))
            scenarios_cat = await load_scenarios_catalog(snapshot)
            if scenarios_cat:
                for sc in scenarios_cat.get('scenarios', ()):
                    paths.append('/connect?' + urlencode({'scenario': sc['id']}))
        lastmod_xml = f'<lastmod>{escape(lastmod)}</lastmod>' if lastmod else ''
        entries_xml = ''.join(
            f'<url><loc>{escape(c_base + p)}</loc>{lastmod_xml}</url>'
            for p in paths
        )
        xml_bytes = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + entries_xml + '</urlset>\n'
        ).encode('utf-8')
        return _serve_mem_asset(request, _pack_mem_asset(xml_bytes, 'application/xml; charset=utf-8'))

    async def error(result):
        code = result['error']['code']
        status = 409 if code == 'snapshot_mismatch' else 404 if code == 'not_found' else 400 if code == 'invalid_argument' else 503
        return await page('Library response', '<p>' + escape(result['error']['message']) + '</p>', result['snapshot'], status,
                          corpus_status=result if result['tool'] == 'get_corpus_status' else None)

    def contents_url(publication, snapshot, **filters):
        return '/publication/' + quote(publication, safe='._-') + '?' + urlencode({'snapshot': snapshot, **filters})

    def anchor(url, label):
        return '<a href="' + escape(url, quote=True) + '">' + escape(label) + '</a>'

    def topic_name(value):
        if value == 'case-transaction':
            return 'Case and Transaction Operations profile'
        name = value.replace('-', ' ')
        return name.title() + ' profile' if profile_route(value) else name.capitalize()

    def profile_url(profile, snapshot):
        if profile['id'] == 'software-operations' and profile.get('overview'):
            return '/software-operations?' + urlencode({'snapshot': snapshot})
        args = profile['request']['arguments']
        return unit_url(args['section'], args['publication'], snapshot)

    def full_profile_link(profile, snapshot):
        if not profile.get('overview'):
            return ''
        args = profile['request']['arguments']
        return '<p>' + anchor(unit_url(args['section'], args['publication'], snapshot),
                              'Read the complete ' + profile['title'] + ' guide') + '</p>'

    def empty_intersection(cards, pub, snapshot, kind, topic):
        by_kind = sum(card['kind'] == kind for card in cards)
        by_topic = sum(topic in card['topics'] for card in cards)
        name = topic_name(topic).lower()
        options = []
        if by_kind:
            label = ('See the ' + kind_label(kind, plural=False).lower() if by_kind == 1
                     else f'See all {by_kind} ' + kind_label(kind).lower())
            options.append(anchor(contents_url(pub, snapshot, kind=kind), label))
        if by_topic:
            label = ('See the material' if by_topic == 1 else f'See all {by_topic} materials') + ' about ' + name
            options.append(anchor(contents_url(pub, snapshot, topic=topic), label))
        return ('<aside class="recovery"><h2>No ' + escape(kind_label(kind).lower()) + ' about ' +
                escape(name) + ' in this edition</h2><p>The filter counts cover the whole publication. '
                'Keep one filter to see these materials.</p><ul>' +
                ''.join('<li>' + option + '</li>' for option in options) + '</ul></aside>')

    async def case_choices(data, snapshot):
        pub = data['publication']
        if pub != 'AOM.Library':
            return ''
        cards = {row['id']: row for row in data['sections']}
        choices = []
        if any(row['kind'] == 'case' for row in cards.values()):
            choices.append(anchor(contents_url(pub, snapshot, kind='case'), 'Read a worked example'))
        sections = await section_index(set(cards) & {'OM.G05'}, pub, snapshot)
        target = 'OM.G05:prepare-case-review'
        if target in sections.get('OM.G05', {}):
            choices.append(anchor(unit_url(target, pub, snapshot), 'Prepare a review of your own situation'))
        if 'OM.G16' in cards:
            choices.append(anchor(unit_url('OM.G16', pub, snapshot),
                                  'Handle an application, claim or other administrative case'))
        if len(choices) < 2:
            return ''
        return ('<details><summary>What does “case” mean here?</summary><ul>' +
                ''.join('<li>' + choice + '</li>' for choice in choices) + '</ul></details>')

    def profile_entry(profiles, snapshot, *, linked=()):
        links = []
        for profile in profiles:
            args = profile['request']['arguments']
            if args['section'] not in linked:
                label = profile['title'] + ' profile'
                if profile['id'] == 'software-operations':
                    label = 'I work in IT: ' + label
                entry = anchor(profile_url(profile, snapshot), label) + full_profile_link(profile, snapshot)
                links.append('<li>' + entry + search_suggestions(profile.get('subprofiles', ()), snapshot) + '</li>')
        return '<nav aria-label="Operating profiles"><ul>' + ''.join(links) + '</ul></nav>' if links else ''

    def filter_form(facets, snapshot, *, query='', kind='', topic='', publication='', detail_level='compact',
                    limit=20, include_snapshot=True):
        def options(rows, selected, label, name):
            current = ('<option value="' + escape(selected, quote=True) + '" selected>' +
                       escape(name(selected)) + '</option>') if selected and all(
                           row['value'] != selected for row in rows) else ''
            return '<option value="">' + label + '</option>' + current + ''.join(
                '<option value="' + escape(row['value'], quote=True) + '"' +
                (' selected' if row['value'] == selected else '') + '>' +
                escape(name(row['value'])) + ' (' + str(row['count']) + ')</option>' for row in rows)
        fields = ('<div class="facets"><label>Material type <select name="kind">' +
                  options(facets.get('kinds', []), kind, 'All types', kind_label) + '</select></label>'
                  '<label>Operating topic <select name="topic">' +
                  options(facets.get('topics', []), topic, 'All topics', topic_name) + '</select></label></div>'
                  '<details class="search-help"><summary>Search limits and filter counts</summary>'
                  '<p>Search runs with at most 512 characters and 32 terms. Filter counts cover the full publication.</p></details>')
        hidden = ''
        if include_snapshot:
            hidden += '<input type="hidden" name="snapshot" value="' + escape(snapshot, quote=True) + '">'
        if publication:
            hidden += '<input type="hidden" name="publication" value="' + escape(publication, quote=True) + '">'
        if detail_level != 'compact':
            hidden += '<input type="hidden" name="detail_level" value="' + escape(detail_level, quote=True) + '">'
        if limit != 20:
            hidden += '<input type="hidden" name="limit" value="' + escape(str(limit), quote=True) + '">'
        return search_box(query, fields=fields, hidden=hidden)

    def topic_links(card, snapshot):
        return ' · '.join(anchor(contents_url(card['publication'], snapshot, topic=topic), topic_name(topic))
                          for topic in card.get('topics', [])
                          if card['publication'] != 'AOM.Library' or not profile_route(topic))

    def method_fit_html(fit, publication, snapshot):
        content = ('<dl class="method-fit"><dt>Use this when</dt><dd>' +
                   escape(fit['when']).replace('\n', '<br>') + '</dd>'
                   '<dt>What you can hand over</dt><dd>' + escape(fit['work_product']) + '</dd></dl>')
        continuation = fit.get('continuation')
        if continuation:
            target = continuation['target']
            content += ('<details><summary>When to continue to ' + escape(target) + '</summary>'
                        '<dl class="method-fit"><dt>Continue when</dt><dd>' + escape(continuation['condition']) +
                        '</dd><dt>What to pass to the next method</dt><dd>' + escape(continuation['result']) +
                        '</dd><dt>When to reuse the result or stop</dt><dd>' + escape(continuation['reuse_or_stop']) +
                        '</dd></dl>' + anchor(unit_url(target, publication, snapshot), 'Read ' + target) + '</details>')
        return content

    def card_html(card, snapshot, *, level=2, snippet=None, method_fit=None, exact_sections=(), face=None, matching_section_url=None):
        uid = card['id']
        parent = unit_url(uid, card['publication'], snapshot)
        heading = anchor(parent, card['title'])
        if exact_sections:
            heading = '<br>'.join(anchor(unit_url(s['id'], card['publication'], snapshot),
                                         s['title'] + (' (' + s['id'] + ')' if len(exact_sections) > 1 else ''))
                                  for s in exact_sections)
        if face is not None:
            audience = face.get('audience', 'practitioner')
            minutes = face.get('reading_minutes')
            read_time = (f'<span class="read-time">~{int(minutes)} min read</span>'
                         if isinstance(minutes, int) and minutes > 0 else '')
            meta_head = ('<div class="handbook-card-meta">' + genre_badge(card['kind'], audience=audience) +
                         '<span class="id">' + escape(uid) + '</span>' + read_time + '</div>')
        else:
            meta_head = '<div class="id">' + escape(uid) + ' · ' + escape(kind_label(card['kind'], plural=False)) + '</div>'
        content = ('<article class="material-card" data-unit="' + escape(uid, quote=True) +
                   '">' + meta_head + '<h' + str(level) + '>' + heading + '</h' + str(level) + '>')
        if exact_sections:
            content += '<p>' + anchor(parent, 'Read the complete material · ' + card['title']) + '</p>'
        if method_fit:
            content += method_fit_html(method_fit, card['publication'], snapshot)
        description = snippet if snippet is not None else card.get('intended_use')
        if description:
            content += '<p>' + escape(description) + '</p>'
        if matching_section_url:
            content += '<p class="matching-section-link">' + anchor(matching_section_url, 'Read the matching section') + '</p>'
        topics = topic_links(card, snapshot)
        if not method_fit and card.get('applicability'):
            content += ('<details><summary>When this material is useful</summary><p>' +
                        escape(card['applicability']).replace('\n', '<br>') + '</p>' +
                        ('<p class="meta">' + topics + '</p>' if topics else '') + '</details>')
        elif topics:
            content += '<p class="meta">' + topics + '</p>'
        return content + '</article>'

    def relationships(card, snapshot, cards):
        rows = card.get('relations', [])
        if not rows:
            return ''
        names = {'requires_result': 'Needs a result from', 'continues_with': 'Can continue with',
                 'offers_alternative': 'Offers an alternative to', 'explains': 'Explains',
                 'illustrates': 'Illustrates', 'shows_boundary': 'Shows a boundary of',
                 'tests_hypothesis': 'Tests a hypothesis from', 'uses_model': 'Uses the model'}
        content = '<h2>Connected contributions</h2><p>Follow a connection when its condition matters to the result you need.</p><dl>'
        for row in rows:
            target = cards.get(row['target'])
            label = material_label(target) if target else row['target']
            content += ('<dt>' + escape(names.get(row['relation_type'], row['relation_type'])) + ' ' +
                        anchor(unit_url(row['target'], card['publication'], snapshot), label) + '</dt><dd>' +
                        escape(row['note']))
            for key, label in [('condition', 'When'), ('result', 'Needed result'), ('reuse_or_stop', 'Reuse or stop')]:
                if row.get(key):
                    content += '<p><strong>' + label + ':</strong> ' + escape(row[key]) + '</p>'
            content += '</dd>'
        return content + '</dl>'

    def diagnostic_routes_html(rows, publication, snapshot):
        if not rows:
            return ''
        items = []
        for row in rows:
            items.append('<dt>' + anchor(unit_url(row['id'], publication, snapshot), row['question_answered']) +
                         ' <code>' + escape(row['id']) + '</code></dt><dd>' + escape(row['result_and_use']) + '</dd>')
        return ('<h2>Diagnostic questions using this method</h2>'
                '<p>Check the discriminating question before selecting this method.</p><dl>' +
                ''.join(items) + '</dl>')

    def incoming_backlinks_html(links, snapshot, cards):
        authored = [row for row in links if row.get('kind') == 'authored']
        authored_sources = {row['source'] for row in authored}
        mentions = [row for row in links if row.get('kind') == 'literal_mention' and row['source'] not in authored_sources]
        if not authored and not mentions:
            return ''
        names = {'requires_result': 'Requires this result in', 'continues_with': 'Reached as a continuation from',
                 'offers_alternative': 'Offered as an alternative in', 'explains': 'Explained in',
                 'illustrates': 'Illustrated in', 'shows_boundary': 'Boundary shown in',
                 'tests_hypothesis': 'Hypothesis tested in', 'uses_model': 'Used as a model in'}
        content = ''
        if authored:
            content += '<h2>Incoming connections</h2><p>Materials in this edition that build on, explain or illustrate this material.</p><dl>'
            for row in authored:
                src_id = row['source']
                pub = row['citation']['publication']
                source_card = cards.get(src_id)
                label = material_label(source_card) if source_card else src_id
                content += ('<dt>' + escape(names.get(row['relation_type'], row['relation_type'])) + ' ' +
                            anchor(unit_url(src_id, pub, snapshot), label) + '</dt><dd>' + escape(row['note']))
                for key, field_label in [('condition', 'When'), ('result', 'Needed result'), ('reuse_or_stop', 'Reuse or stop')]:
                    if row.get(key):
                        content += '<p><strong>' + field_label + ':</strong> ' + escape(row[key]) + '</p>'
                content += '</dd>'
            content += '</dl>'
        if mentions:
            noun = 'material' if len(mentions) == 1 else 'materials'
            summary = (f'Also referenced in {len(mentions)} {noun}'
                       if authored else f'Referenced in {len(mentions)} {noun}')
            items = []
            for row in mentions:
                src_id = row['source']
                pub = row['citation']['publication']
                source_card = cards.get(src_id)
                label = material_label(source_card) if source_card else src_id
                items.append('<li>' + anchor(unit_url(src_id, pub, snapshot), label) +
                             '<p>' + escape(row['excerpt']) + '</p></li>')
            content += '<details><summary>' + summary + '</summary><ul>' + ''.join(items) + '</ul></details>'
        return content

    def sources(card, snapshot, sections):
        rows = card.get('resolved_sources', [])
        content = '<h2>Sources and attribution</h2><ul>'
        for row in rows:
            label = row['reference']
            url = external_url(row.get('url'))
            if row.get('kind') == 'catalogue' and row.get('section') and row.get('publication'):
                url = unit_url(row['section'], row['publication'], snapshot)
                found = sections.get('OM.G08', {}).get(row['section'])
                if found:
                    label = found['title']
            content += ('<li>' + (anchor(url, label) if url else escape(label)) +
                        (' <code>' + escape(row['reference']) + '</code>' if label != row['reference'] else '') + '</li>')
        content += '</ul>'
        catalogue = card.get('source_catalogue')
        if catalogue:
            content += '<p>' + anchor(unit_url(catalogue['section'], catalogue['publication'], snapshot),
                                     'Read the public bibliography and source contributions') + '</p>'
        return content if rows or catalogue else ''

    def section_navigation(rows, publication, snapshot, *, current_section=''):
        if not rows:
            return ''
        items = []
        for row in rows:
            href = escape(unit_url(row['id'], publication, snapshot), quote=True)
            current = ' aria-current="page"' if row['id'] == current_section else ''
            items.append(f'<li><a href="{href}"{current}>{escape(row["title"])}</a> '
                         f'<code>{escape(row["id"])}</code></li>')
        return '<details class="unit-toc" open><summary>Sections in this material</summary><ul>' + ''.join(items) + '</ul></details>'

    async def section_index(ids, publication, snapshot, known=None):
        result = dict(known or {})
        for uid in sorted(set(ids) - set(result)):
            detail = await invoke('get_table_of_contents', {'publication': publication, 'unit': uid,
                                                           'expected_snapshot': snapshot})
            if detail['status'] == 'ok':
                result[uid] = {row['id']: row for row in detail['data']['sections']}
        return result

    def question_links(cards, sections, publication, snapshot, *, linked=(), allow_agent_specs=False):
        if publication != 'AOM.Library':
            return ''
        faces = load_unit_human_faces()
        links = []
        for route in question_routes():
            sid = route['section']
            uid, _, subsection = sid.partition(':')
            if not allow_agent_specs and faces.get(uid, {}).get('audience') == 'agent_spec':
                continue
            if sid not in linked and uid in cards and (not subsection or sid in sections.get(uid, {})):
                links.append(anchor(unit_url(sid, publication, snapshot), route['label'] + ' (' + sid + ')'))
        return ('<nav class="question-routes" aria-label="Operating questions"><p>' +
                ' · '.join(links) + '</p></nav>') if links else ''

    def situation_choices(data):
        suggestions = data.get('situation_suggestions')
        if (not suggestions or suggestions.get('language') != 'en'
                or suggestions.get('status') not in ('suggested', 'clarify')):
            return ''
        faces = load_unit_human_faces()
        parts = ['<section class="question-routes" aria-labelledby="situation-choices" lang="en">'
                 '<h2 id="situation-choices">Materials by situation</h2>']
        if message := suggestions.get('message'):
            parts.append('<p>' + escape(message) + '</p>')
        if question := suggestions.get('question'):
            parts.append('<p><strong>' + escape(question) + '</strong></p>')
            if not suggestions['candidates']:
                parts.append('<p>Add your answer to the situation in the search box.</p>')
        if suggestions['candidates']:
            if suggestions.get('matched_across_library'):
                parts.append('<p>The profile filter locates its overview guide; these candidates were matched across the whole library.</p>')
            parts.append('<p>Check each material type and condition below before choosing.</p><ul lang="en">')
            for item in suggestions['candidates']:
                target = item['request']['arguments']
                url = unit_url(target['section'], target['publication'], target['expected_snapshot'])
                badge = genre_badge(item['kind'], audience=faces.get(item['unit'], {}).get('audience', 'practitioner')) + ' '
                link = anchor(url, item['title'] + ' (' + item['unit'] + ')')
                parts.append('<li class="material-card">' + badge + link + '<p>' + escape(item['when']) + '</p></li>')
            parts.append('</ul>')
        return ''.join(parts) + '</section>'

    def search_work_questions(data, snapshot):
        routes = data.get('question_routes', [])
        if not routes:
            return ''
        cards = []
        for route in routes:
            args = route['request']['arguments']
            question = anchor(unit_url(args['section'], args['publication'], snapshot), route['question'])
            decision_link = ''
            if guide := route.get('decision_guide'):
                target = guide['request']['arguments']
                decision_link = '<p>' + anchor(unit_url(target['section'], target['publication'], snapshot),
                                              guide['label']) + '</p>'
            choices = []
            for choice in route['choices']:
                target = choice['request']['arguments']
                method = anchor(unit_url(target['section'], target['publication'], snapshot),
                                choice['title'] + ' (' + choice['unit'] + ')')
                choices.append('<li>' + escape(choice['when']) + ' ' + method + ' — ' +
                               escape(choice['work_product']) + '</li>')
            methods = '<ul>' + ''.join(choices) + '</ul>' if choices else ''
            cards.append('<article><h3>' + question + '</h3><p>' + escape(route['check']) +
                         '</p>' + decision_link + methods + '</article>')
        heading = 'Working questions'
        if data['total_matches'] == 0:
            heading = 'A working question to consider' if len(cards) == 1 else 'Working questions to consider'
        return '<section aria-label="Working questions"><h2>' + heading + '</h2>' + ''.join(cards) + '</section>'

    def situation_navigation(data, snapshot):
        entries = data.get('situation_entries')
        if not entries:
            return ''
        return ('<nav class="situation" aria-label="Start with your situation"><h2>Start with your situation</h2>' +
                search_suggestions(entries['choices'], snapshot) + '</nav>')

    def search_question_directory(data, snapshot):
        menu = data.get('browse_questions')
        if not menu:
            return ''
        return ('<details><summary>Browse the publication by working question</summary>'
                '<p>Choose a question if it describes your decision. These are directory entries '
                'for the whole publication.</p>' + search_suggestions(menu['choices'], snapshot) + '</details>')

    def search_suggestions(suggestions, snapshot):
        links = []
        for row in suggestions:
            args = row['request']['arguments']
            if row['request']['tool'] == 'search':
                url = '/search?' + urlencode({'q': args['query'], 'snapshot': snapshot,
                                              **{k: args[k] for k in ('publication', 'kind', 'topic', 'detail_level', 'limit') if k in args}})
            elif row['request']['tool'] == 'read_section':
                url = unit_url(args['section'], args['publication'], snapshot)
            else:
                continue
            if 'question' in row:
                links.append('<li><a class="decision-link" href="' + escape(url, quote=True) + '">' +
                             escape(row['question']) + ' <small>' + escape(row['label']) + '</small></a></li>')
            else:
                links.append('<li>' + anchor(url, row['label']) + '</li>')
        return '<ul>' + ''.join(links) + '</ul>' if links else ''

    def search_filter_context(data, snapshot):
        context = data.get('filter_context')
        if not context:
            return ''
        return ('<aside class="recovery profile-context"><h2>About this profile filter</h2><p>' +
                escape(context['notice']) + '</p>' +
                search_suggestions([row for row in context['suggestions'] if 'total_matches' not in row], snapshot) + '</aside>')

    def search_recovery(data, snapshot):
        recovery = data.get('recovery')
        if not recovery:
            return ''
        content = '<aside class="recovery"><h2>Choose a next search step</h2><p>' + escape(recovery['notice']) + '</p>'
        content += search_suggestions([row for row in recovery['suggestions'] if 'total_matches' not in row], snapshot)
        for entry in recovery['entry_terms']:
            content += '<p>' + escape(entry['definition']) + ' <strong>Boundary:</strong> ' + escape(entry['boundary']) + '</p>'
        return content + '</aside>'

    def site_origin(request):
        if public:
            return public.origin_for_authority(request.headers['host'])
        return str(request.base_url).rstrip('/')

    discovery_cors_headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS',
        'Access-Control-Allow-Headers': 'Accept, Content-Type, If-None-Match',
        'Access-Control-Expose-Headers': 'ETag',
        'Cache-Control': 'public, max-age=3600',
    }

    def _if_none_match_matches(header_val: str | None, etag: str) -> bool:
        if not header_val:
            return False
        for token in header_val.split(','):
            cleaned = token.strip()
            if cleaned == '*':
                return True
            if cleaned.startswith('W/'):
                cleaned = cleaned[2:].strip()
            if cleaned == etag:
                return True
        return False

    def discovery_json_response(request: Request, payload: dict, media_type: str) -> Response:
        if request.method == 'OPTIONS':
            return Response(status_code=204, headers={**discovery_cors_headers, 'Allow': 'GET, HEAD, OPTIONS'})
        raw = (json.dumps(payload, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        etag = '"' + sha256_bytes(raw)[:32] + '"'
        headers = {**discovery_cors_headers, 'ETag': etag}
        if _if_none_match_matches(request.headers.get('if-none-match'), etag):
            return Response(status_code=304, headers=headers)
        return Response(b'' if request.method == 'HEAD' else raw, status_code=200, media_type=media_type, headers=headers)

    def build_server_card(origin: str) -> dict:
        card = {
            '$schema': 'https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json',
            'name': 'tools.operationsmanagement/ai-operations-manager',
            'title': 'Applied Operations Management Handbook',
            'version': __version__,
            'description': 'Read-only handbook of 53 operations methods, flow models, and worked cases for managers & AI.',
            'websiteUrl': origin + '/',
            'icons': icons(origin),
            'remotes': [{'type': 'streamable-http', 'url': origin + '/mcp'}],
        }
        if official:
            card['repository'] = {
                'url': 'https://github.com/ansea09/ai-operations-manager',
                'source': 'github',
            }
        return card

    async def ai_catalog(request: Request):
        origin = site_origin(request)
        host_id = urlsplit(origin).hostname or 'operationsmanagement.tools'
        payload = {
            'specVersion': '1.0',
            'entries': [{
                'identifier': f'urn:air:{host_id}:mcp:ai-operations-manager',
                'type': 'application/mcp-server-card+json',
                'data': build_server_card(origin),
            }],
        }
        return discovery_json_response(request, payload, 'application/ai-catalog+json')

    async def mcp_server_card(request: Request):
        origin = site_origin(request)
        return discovery_json_response(request, build_server_card(origin), 'application/mcp-server-card+json')

    _TOOL_SUMMARIES = (
        ('get_corpus_status', 'Verify active edition snapshot, completeness counts, and startup guidance (`include_guide=true` loads `OM.G05`).'),
        ('list_publications', 'List publications available in the active handbook edition (`AOM.Library`).'),
        ('get_table_of_contents', 'Inspect compact unit cards, domain profiles, diagnostic routes (`route="OM.G04"`), and 35 scenario prompts.'),
        ('search', 'Search methods, models, and cases by English keywords, unit IDs, or operational situation descriptions.'),
        ('read_pattern', 'Read a complete operational action pattern (`OM.P01`–`OM.P20`) pinned to `expected_snapshot`.'),
        ('read_section', 'Read any full unit (`OM.C*`, `OM.G*`, `OM.M*`, `OM.P*`, `OM.T*`) or anchored subsection range.'),
        ('read_materials', 'Batch-read 1–16 complete handbook units within a bounded byte budget (`max_bytes`).'),
        ('backlinks', 'Trace incoming and outgoing authored method dependencies, prerequisites, and boundary relations.'),
    )

    async def agent_guide(request: Request):
        origin = site_origin(request)
        lines = [
            '# Applied Operations Management Handbook (AOM)',
            '',
            '> An open, zero-data, read-only English handbook and remote Model Context Protocol (MCP) server of 53 practical operations methods, calculation models, and worked cases (plus 4 AI routing specifications; 57 materials total) and 35 guided operational scenarios for managers, delivery leads, and AI agents.',
            '',
            '## Connect & Machine Discovery',
            '',
            f'- [MCP endpoint]({origin}/mcp): Connect via Streamable HTTP (`streamable-http`) with no authentication, API key, or account.',
            f'- [MCP Server Card]({origin}{SERVER_CARD_PATH}): SEP-2127 pre-connection server card (`tools.operationsmanagement/ai-operations-manager`).',
            f'- [AI Catalog]({origin}{CATALOG}): Domain-level AI catalog (`application/ai-catalog+json`).',
            f'- [Setup guide]({origin}/connect): Copy-paste configuration for 10 MCP clients (claude.ai, Claude Desktop, ChatGPT, Antigravity, Cursor, Gemini CLI, Claude Code CLI, Codex CLI, DeepSeek Harness, DeepSeek).',
            f'- [Complete LLM & Agent Index]({origin}/llms-full.txt): Full catalog of all 53 practitioner chapters, 35 scenario prompts, and 8 MCP tools.',
            f'- [Handbook Catalogue]({origin}/catalogue): Browse all 53 practitioner methods, models, guides, trade-offs, and worked cases.',
            f'- [Software Operations Profile]({origin}/software-operations): Dedicated entry point for IT PMs, Delivery Leads, Tech Leads, Product Ops, and PMO.',
            f'- [Privacy Guarantee]({origin}/privacy): Zero personal data processing, zero cookies, zero request-body logging (`CC-BY-4.0` / `MIT`).',
        ]
        if feedback.enabled:
            lines.append(f'- [{feedback.contact_label}]({origin}/feedback): See available contact options.')
        lines.extend([
            '',
            'Call `get_corpus_status` with no arguments to verify the connection.',
            '',
            BOOTSTRAP,
            '',
            '## MCP Tools (8 Read-Only Primitives)',
            '',
        ])
        for tool_name, summary in _TOOL_SUMMARIES:
            lines.append(f'- `{tool_name}` — **{TOOL_TITLES[tool_name]}**: {summary}')
        lines.extend([
            '',
            '## Operational Domains & Problems Covered',
            '',
            '- **Flow, Bottlenecks & Sprint Capacity**: Event-ledger flow reconstruction (`OM.P02`, `OM.C02`), constraint & bottleneck diagnosis (`OM.P03`), work-entry readiness / full-kit preparation (`OM.P04`), shared-resource scheduling & DBR buffers (`OM.P05`), expedite displacement rules (`OM.P07`), and deterministic vs probabilistic commitments (`OM.P06`).',
            '- **Handoffs, KPIs & Software Delivery (DORA)**: Orphaned work & unaccepted handoff recovery (`OM.P12`), decision-bound KPI contracts preventing Goodhart gaming (`OM.P20`), five-metric DORA & AI-assisted pipeline reconciliation (`OM.G18`, `OM.C04`), software project & product portfolios (`OM.G09`, `OM.G13`, `OM.G14`, `OM.P19`).',
            '- **Six Physical & Service Operating Profiles**: Software & IT Operations (`OM.G09`), Manufacturing & Shop-Floor Release (`OM.G10`), Marketplace Fulfillment, Pickup & Reverse Logistics (`OM.G11`), Maintenance & Field Service MRO (`OM.G12`), Scheduled & Walk-In Service (`OM.G15`), and Administrative Case & Transaction Operations (`OM.G16`).',
            '',
        ])
        return PlainTextResponse('\n'.join(lines), headers={'Cache-Control': 'public, max-age=3600'})

    async def agent_guide_full(request: Request):
        origin = site_origin(request)
        snapshot = None
        toc_sections = []
        scenarios_list = []
        try:
            status_res = await invoke('get_corpus_status', {})
            if status_res.get('status') == 'ok':
                snapshot = status_res['snapshot']
                toc_res = await invoke('get_table_of_contents', {'publication': 'AOM.Library', 'expected_snapshot': snapshot})
                if toc_res.get('status') == 'ok':
                    toc_sections = toc_res['data'].get('sections', [])
                scen_cat = await load_scenarios_catalog(snapshot)
                if scen_cat:
                    scenarios_list = scen_cat.get('scenarios', [])
        except Exception:
            snapshot = None

        faces = load_unit_human_faces()
        lines = [
            '# Applied Operations Management Handbook (AOM) — Full Agent & LLM Reference',
            '',
            f'> Server `tools.operationsmanagement/ai-operations-manager` v{__version__}'
            + (f' · Active snapshot `{snapshot}`' if snapshot else '')
            + '. Read-only Streamable HTTP MCP server (`CC-BY-4.0` corpus, `MIT` code) with zero authentication and zero personal data collection.',
            '',
            '## Discovery & Connection Endpoints',
            '',
            f'- MCP Streamable HTTP endpoint: `{origin}/mcp`',
            f'- MCP Server Card (SEP-2127): `{origin}{SERVER_CARD_PATH}` and `{origin}{WELL_KNOWN_SERVER_CARD_PATH}`',
            f'- AI Catalog (v1.0): `{origin}{CATALOG}`',
            f'- Concise LLM index: `{origin}/llms.txt`',
            f'- XML Sitemap: `{origin}/sitemap.xml`',
            f'- Interactive Client Setup (10 MCP clients): `{origin}/connect`',
            f'- Privacy Guarantee: `{origin}/privacy`',
        ]
        if feedback.enabled:
            lines.append(f'- {feedback.contact_label}: `{origin}/feedback`')

        lines.extend(['', '## 1. MCP Tools (8 Read-Only Primitives)', ''])
        for tool_name, summary in _TOOL_SUMMARIES:
            lines.append(f'- `{tool_name}` (**{TOOL_TITLES[tool_name]}**, `readOnlyHint=true`, `idempotentHint=true`): {summary}')

        if scenarios_list:
            lines.extend(['', f'## 2. Guided Operational Scenarios ({len(scenarios_list)} MCP Prompts)', ''])
            for scen in scenarios_list:
                sid = scen['id']
                hf = scen.get('human_face', {})
                rec = ', '.join(scen.get('recommended_units', ()))
                lines.append(
                    f"- [{hf.get('title', sid)}]({origin}/connect?scenario={sid}) "
                    f"(`scenario={sid}`, MCP prompt `{scen.get('mcp_prompt_name', 'aom-' + sid)}`, units: `{rec}`): "
                    f"{hf.get('summary', '')} Deliverable: {hf.get('deliverable_badge', '')}."
                )

        if toc_sections:
            practitioner = [r for r in toc_sections if faces.get(r['id'], {}).get('audience') != 'agent_spec']
            agent_specs = [r for r in toc_sections if faces.get(r['id'], {}).get('audience') == 'agent_spec']
            kind_groups = (
                ('case', 'Worked Cases'),
                ('pattern', 'Action Patterns'),
                ('model', 'Calculation & Cause Models'),
                ('guide', 'Industry & Domain Guides'),
                ('tradeoff', 'Trade-off Comparisons'),
            )
            lines.extend(['', f'## 3. Practitioner Handbook Chapters ({len(practitioner)} Materials)', ''])
            for kind_key, group_title in kind_groups:
                items = [r for r in practitioner if r.get('kind') == kind_key]
                if not items:
                    continue
                lines.extend([f'### {group_title} ({len(items)})', ''])
                for row in items:
                    uid = row['id']
                    face = faces.get(uid, {})
                    when_txt = face.get('when_you_need_this') or row.get('intended_use', '')
                    what_txt = face.get('what_you_get', '')
                    detail = f' When you need this: {when_txt}' if when_txt else ''
                    if what_txt:
                        detail += f' What you get: {what_txt}'
                    lines.append(f"- [{row['title']} ({uid})]({origin}/unit/{uid}):{detail}")
                lines.append('')

            if agent_specs:
                lines.extend([f'## 4. Internal AI Routing Specifications ({len(agent_specs)} Units)', ''])
                for row in agent_specs:
                    uid = row['id']
                    lines.append(f"- `{uid}` — {row['title']}: {row.get('intended_use', '')}")
                lines.append('')

        return PlainTextResponse('\n'.join(lines), headers={'Cache-Control': 'public, max-age=3600'})

    def preferred_publication(publications):
        return next((row for row in publications if row['id'] == 'AOM.Library'), publications[0])

    async def catalogue_entry(request):
        if request.url.path == '/catalogue' and not request.query_params:
            for _ in range(2):
                result = await invoke('list_publications', {})
                if result['status'] != 'ok':
                    return await error(result)
                pub = preferred_publication(result['data']['publications'])
                response = await _render_contents(request, pub['id'], result['snapshot'])
                if response.status_code != 409:
                    return response
            return await page('Edition changed', '<p>The edition changed during this request. Reopen the catalogue.</p>', status=503)
        snapshot = request.query_params.get('snapshot')
        result = await invoke('list_publications', {'expected_snapshot': snapshot} if snapshot else {})
        if result['status'] != 'ok':
            return await error(result)
        pub = preferred_publication(result['data']['publications'])
        filters = {key: request.query_params[key] for key in ('kind', 'topic') if request.query_params.get(key)}
        return RedirectResponse(contents_url(pub['id'], result['snapshot'], **filters), status_code=303,
                                headers={'Cache-Control': 'no-store'})

    async def software_operations(request: Request):
        query = request.query_params
        if set(query) - {'snapshot'} or len(query.getlist('snapshot')) > 1:
            return await page('Library response', '<p>Invalid profile address.</p>', status=400)
        status = await invoke('list_publications', {'expected_snapshot': query['snapshot']} if query else {})
        if status['status'] != 'ok':
            if status['error']['code'] == 'snapshot_mismatch':
                return await page('Edition changed', '<h1>Edition changed</h1><p>The handbook has been updated since this pinned link was shared.</p><p>' +
                                  '<a class="button" href="/software-operations">Open current Software Operations</a></p>',
                                  status['snapshot'], 409)
            return await error(status)
        publication, snapshot = 'AOM.Library', status['snapshot']
        toc = await invoke('get_table_of_contents', {'publication': publication, 'expected_snapshot': snapshot})
        if toc['status'] != 'ok':
            return await error(toc)
        profile = next((row for row in toc['data']['profiles'] if row['id'] == 'software-operations'), None)
        if not profile:
            return await page('Software Operations', '<p>This edition has no Software Operations profile.</p>' +
                              anchor('/catalogue', 'Browse the catalogue'), snapshot, 404)
        reading = profile.get('overview', profile['request'])
        result = await invoke(reading['tool'], reading['arguments'])
        if result['status'] != 'ok':
            return await error(result)
        data = result['data']
        source = unit_url(data['section'], publication, snapshot)
        if not data.get('decision_entries'):
            return RedirectResponse(source, status_code=303, headers={'Cache-Control': 'no-store'})
        catalogue = contents_url(publication, snapshot)
        scenarios_catalog = await load_scenarios_catalog(snapshot)
        content = ('<nav class="breadcrumb" aria-label="Reading location">' + anchor('/', 'Library') + ' / Software Operations</nav>'
                   '<h1>Software Operations</h1><h2>What do you need to decide?</h2>'
                   '<p>Choose a question about software delivery, a product or an IT service. '
                   'If a customer commitment and a wider product investment are both at stake, '
                   'prepare a separate recommendation for each owner. Count shared work once.</p>')
        content += scenario_showcase(
            scenarios_catalog,
            include_core=False,
            include_roles=True,
            include_industries=False,
            heading='Role-based scenarios for IT teams',
            intro='Choose your role to open a ready prompt and MCP setup for your assistant.',
        )
        content += privacy_note(official=official)
        for kind, heading in [('guide', 'Software guides'), ('pattern', 'Shared AOM methods')]:
            entries = [entry for entry in data['decision_entries'] if entry['kind'] == kind]
            if entries:
                content += '<section class="home-section"><h2>' + heading + '</h2><div class="profiles">'
                for entry in entries:
                    target = entry['request']['arguments']['section']
                    content += ('<article><h3>' + anchor(unit_url(target, publication, snapshot), entry['label']) +
                                '</h3><p>' + escape(entry['result']) + '</p></article>')
                content += '</div></section>'
        content += ('<section class="home-section"><p>Stop when the recipient can act. Read any method you apply in full.</p>'
                    '<p>' + anchor(source, 'Open the decision overview in this edition') + '</p></section>'
                    '<section class="home-section"><h2>Complete guides</h2>' + full_profile_link(profile, snapshot) +
                    search_suggestions(profile.get('subprofiles', ()), snapshot) +
                    '<p>' + anchor(catalogue, 'Browse all AOM materials') + '</p></section>')
        return await page('Software Operations', content, snapshot, section='catalogue', catalogue=catalogue, unit_count=len(toc['data']['sections']), canonical_path='/software-operations', request=request)

    def handbook_card_html(card, face, snapshot, *, level=3):
        uid = card['id']
        parent = unit_url(uid, card['publication'], snapshot)
        audience = face.get('audience', 'practitioner') if face else 'practitioner'
        badge = genre_badge(card['kind'], audience=audience)
        minutes = face.get('reading_minutes') if face else None
        read_time = (f'<span class="read-time">~{int(minutes)} min read</span>'
                     if isinstance(minutes, int) and minutes > 0 else '')
        content = (
            '<article class="material-card handbook-card" data-unit="' + escape(uid, quote=True) + '">'
            '<div class="handbook-card-meta">' + badge + '<span class="id">' + escape(uid) + '</span>' + read_time + '</div>'
            '<h' + str(level) + '>' + anchor(parent, card['title']) + '</h' + str(level) + '>'
        )
        if face:
            content += (
                '<p class="card-when"><strong>When you need this:</strong> ' + escape(face['when_you_need_this']) + '</p>'
                '<p class="card-get"><strong>What you get:</strong> ' + escape(face['what_you_get']) + '</p>'
            )
        elif card.get('intended_use'):
            content += '<p>' + escape(card['intended_use']) + '</p>'
        return content + '</article>'

    async def home(request: Request):
        result = await invoke('list_publications', {})
        if result['status'] != 'ok': return await error(result)
        snapshot = result['snapshot']
        publications = result['data']['publications']
        selected = preferred_publication(publications)
        publication = selected['id']
        catalogue = await invoke('get_table_of_contents', {'publication': publication, 'expected_snapshot': snapshot})
        if catalogue['status'] != 'ok': return await error(catalogue)
        cards = {row['id']: row for row in catalogue['data']['sections']}
        url = contents_url(publication, snapshot)
        scenarios_catalog = await load_scenarios_catalog(snapshot)
        unit_count = len(cards)
        home_faces = load_unit_human_faces() if publication == 'AOM.Library' else {}
        agent_spec_count = sum(1 for uid in cards if home_faces.get(uid, {}).get('audience') == 'agent_spec')
        practitioner_count = unit_count - agent_spec_count
        if agent_spec_count and practitioner_count > 0:
            spec_noun = 'AI routing spec' if agent_spec_count == 1 else 'AI routing specs'
            hero_count_html = (
                f'<strong>{practitioner_count} practical methods, calculation models, and worked cases</strong> '
                f'(plus {agent_spec_count} {spec_noun})'
            )
            intro_desc = (
                f'Overview of the Applied Operations Management Handbook: {practitioner_count} practical methods, '
                f'calculation models, and worked cases ({unit_count} total materials) readable in your browser or via MCP.'
            )
            home_desc = (
                f'An open, zero-data handbook of {practitioner_count} practical operations methods, calculation models, '
                f'and worked cases (plus {agent_spec_count} {spec_noun}; {unit_count} materials total). '
                'Read in your browser or connect your AI assistant via MCP.'
            )
        else:
            hero_count_html = f'<strong>{unit_count} practical methods, calculation models, and worked cases</strong>'
            intro_desc = (
                f'Overview of the Applied Operations Management Handbook: read {unit_count} handbook materials '
                'in your browser or connect your AI assistant via MCP.'
            )
            home_desc = DEFAULT_META_DESCRIPTION
        if request.url.path == '/introduction':
            sections = await section_index(set(cards) & {'OM.G04', 'OM.G05'}, publication, snapshot)
            reading_urls = {sid: unit_url(sid, publication, snapshot)
                            for guide_sections in sections.values() for sid in guide_sections}
            for uid in ('OM.C02', 'OM.P12', 'OM.P13', 'OM.P15', 'OM.P10'):
                if uid in cards:
                    reading_urls[uid] = unit_url(uid, publication, snapshot)
            content = home_introduction(
                url,
                reading_urls,
                show_book='OM.G04' in cards,
                mcp_url=site_origin(request) + '/mcp',
                official=official,
                scenarios_catalog=scenarios_catalog,
            )
            return await page('What is the Applied Operations Management Handbook?', content, snapshot,
                              section='introduction', catalogue=url, version=selected.get('version', ''),
                              search_form='', unit_count=unit_count, canonical_path='/introduction',
                              description=intro_desc,
                              request=request)
        contrast_urls = {uid: unit_url(uid, publication, snapshot) for uid in ('OM.C02', 'OM.P12') if uid in cards}
        # Screen 1: Hero
        content = (
            '<div class="hero"><div class="hero-copy">'
            '<div class="kicker">Open Methods Library &amp; MCP Server</div>'
            '<h1>Applied Operations Management <em>Handbook</em></h1>'
            f'<p class="lead">{hero_count_html} '
            'for managers who plan, run, and improve day-to-day work — readable on this site or connected directly to your AI assistant.</p>'
            '<div class="actions hero-actions">'
            '<a class="button" href="/connect">Connect your AI →</a>'
            f'<a class="button secondary" href="{escape(url, quote=True)}">Browse the Handbook ({unit_count}) →</a>'
            '</div>'
            '<p class="hero-trust">CC BY 4.0 / MIT · Use with your AI in any language · '
            'No personal data collected · <a href="/introduction">New here? How to use the handbook on this site or with AI →</a></p>'
            '</div>'
            + (HERO_MEDIA if 'OM.G04' in cards else '') + '</div>'
        )
        # Screen 2: 8-second proof (Ordinary AI vs AI + AOM Handbook)
        content += ai_contrast_block(contrast_urls, include_demo_cta=bool(contrast_urls))
        # Screen 3: Start with a working scenario (Core + IT roles, plus non-IT industry showcase)
        content += scenario_showcase(
            scenarios_catalog,
            include_core=True,
            include_roles=True,
            include_industries=False,
            heading='Start with a working scenario',
            intro='Choose a core task, IT role, or pick an industry profile below to open a ready prompt and MCP setup.',
            radio_name='scenario-role',
            heading_id='scenario-showcase-heading',
        )
        content += scenario_showcase(
            scenarios_catalog,
            include_core=False,
            include_roles=False,
            include_industries=True,
            heading='Industry & domain scenarios',
            intro='Choose an operating profile beyond software teams to open a ready prompt and MCP setup.',
            radio_name='scenario-industry',
            heading_id='industry-showcase-heading',
        )
        # Screen 4: Six operating profiles (3x2) + quick entries OM.G06 / OM.G07 + 2-line privacy block
        profile_ids = {profile['request']['arguments']['section'] for profile in catalogue['data']['profiles']}
        if profile_ids:
            content += ('<section class="home-section"><h2>Six operating profiles — beyond software teams</h2>'
                        '<p>Software Operations plus five physical, fulfillment, field-service, appointment, and back-office domains.</p>'
                        '<div class="profiles">')
        for profile in catalogue['data']['profiles']:
            uid = profile['request']['arguments']['section']
            heading = profile['title']
            description = {'software-operations': 'I work in IT. For Project Managers, Delivery Managers, Operations Managers in IT and product operations teams.',
                           'manufacturing-operations': 'Production and line-side supply.',
                           'marketplace-fulfillment': 'Seller handover through customer collection.',
                           'maintenance-field-service': 'Physical-asset maintenance, feasible visits and verified restoration.',
                           'scheduled-walk-in-service': 'Appointments, walk-ins and joint customer-provider availability.',
                           'case-transaction': 'Administrative cases: evidence, authorized decisions, execution and usable results.'
                           }.get(profile['id'], cards[uid]['intended_use'])
            content += ('<article id="' + escape(profile['id'], quote=True) + '"><span class="id">' + escape(uid) +
                        '</span><h3><a aria-label="' + escape(heading + ' profile', quote=True) + '" href="' +
                        escape(profile_url(profile, snapshot), quote=True) + '">' + escape(heading) + '</a></h3><p>' +
                        escape(description) + '</p>' + full_profile_link(profile, snapshot) + '</article>')
        if profile_ids:
            content += '</div></section>'
        quick_entries = [
            ('OM.G06', 'Understand the operating manager’s work', 'See how work, commitments, and resources fit together.'),
            ('OM.G07', 'Find a concept or distinction', 'Clarify a term when its meaning changes a decision.'),
        ]
        quick_cards = ''.join(
            '<article><span class="id">' + escape(uid) + '</span><h3>' +
            anchor(unit_url(uid, publication, snapshot), label) + '</h3><p>' +
            escape(description) + '</p></article>'
            for uid, label, description in quick_entries if uid in cards
        )
        if quick_cards:
            content += (
                '<section class="home-section"><div class="section-heading"><h2>Quick handbook entries</h2>'
                + anchor(url, f'Browse all {unit_count} materials') + '</div>'
                '<div class="entries entries--two">' + quick_cards + '</div></section>'
            )
        content += compact_privacy_strip(official=official)
        content += '<p class="hint"><a href="/llms.txt">Connection details for agents</a> · <a href="/llms-full.txt">Full agent index</a></p>'
        home_base = canonical_base(request)
        home_ld = {
            '@context': 'https://schema.org',
            '@type': 'WebSite',
            'name': BRAND_NAME,
            'alternateName': 'AOM Handbook',
            'inLanguage': 'en',
            'isAccessibleForFree': True,
            'license': 'https://creativecommons.org/licenses/by/4.0/',
            'description': home_desc,
        }
        if home_base:
            home_ld['url'] = home_base + '/'
            home_ld['potentialAction'] = {
                '@type': 'SearchAction',
                'target': home_base + '/search?q={search_term_string}',
                'query-input': 'required name=search_term_string',
            }
        if official:
            home_ld['author'] = {'@type': 'Person', 'name': 'Anna Lubenchenko'}
        return await page(BRAND_NAME, content, snapshot, section='home', catalogue=url,
                          version=selected.get('version', ''), search_form='', unit_count=unit_count,
                          description=home_desc, canonical_path='/', json_ld=home_ld, request=request)

    async def contents(request: Request):
        return await _render_contents(request, request.path_params['publication'], request.query_params.get('snapshot', ''))

    async def _render_contents(request: Request, pub: str, requested_snapshot: str):
        result = await invoke('get_table_of_contents', {'publication': pub, 'expected_snapshot': requested_snapshot})
        if result['status'] != 'ok':
            if result['error']['code'] == 'snapshot_mismatch':
                current_snapshot = result['snapshot']
                current = await invoke('get_table_of_contents', {'publication': pub, 'expected_snapshot': current_snapshot})
                if current['status'] == 'ok':
                    current_facets = current['data'].get('facets', {})
                    valid_kinds = {row['value'] for row in current_facets.get('kinds', ())}
                    valid_topics = ({row['value'] for row in current_facets.get('topics', ())}
                                    | {p['id'] for p in current['data'].get('profiles', ())})
                    retry_filters = {}
                    if request.query_params.get('kind') in valid_kinds:
                        retry_filters['kind'] = request.query_params['kind']
                    if request.query_params.get('topic') in valid_topics:
                        retry_filters['topic'] = request.query_params['topic']
                    content = ('<h1>Edition changed</h1><p>The handbook has been updated since this pinned catalogue link was shared '
                               '(snapshot <code>' + escape(requested_snapshot) + '</code>).</p><p><a class="button" href="' +
                               escape(contents_url(pub, current_snapshot, **retry_filters), quote=True) + '">Open the current catalogue</a></p>')
                    return await page('Edition changed', content, current_snapshot, status=409)
            return await error(result)
        snapshot = result['snapshot']
        data = result['data']
        kind, topic = request.query_params.get('kind', ''), request.query_params.get('topic', '')
        facets = data.get('facets', {})
        subjects = {row['value'] for row in facets['topics']}
        profiles = {profile['id'] for profile in data['profiles']}
        requested_topic = topic
        route = profile_route(topic) if pub == 'AOM.Library' else None
        if topic not in subjects | profiles and route and route['topic'] in profiles:
            topic = route['topic']
        kinds = {row['value'] for row in facets['kinds']}
        if (kind and kind not in kinds) or (topic and topic not in subjects | profiles):
            return await page('Library response', '<p>Unknown catalogue filter.</p>', snapshot, 400)
        rows = [row for row in data['sections'] if (not kind or row['kind'] == kind) and (not topic or topic in row.get('topics', []))]
        unit_count = len(data['sections'])
        human_faces = load_unit_human_faces() if pub == 'AOM.Library' else {}
        content = (
            '<div class="kicker">' + escape(BRAND_NAME if pub == 'AOM.Library' else pub) + '</div>'
            '<h1>Handbook Catalogue</h1>' +
            filter_form(facets, snapshot, kind=kind, topic=topic)
        )
        if not rows and kind and topic:
            content += empty_intersection(data['sections'], pub, snapshot, kind, topic)
        if kind == 'case' or topic == 'case-transaction':
            content += await case_choices(data, snapshot)
        dual_contour_catalogue = bool(pub == 'AOM.Library' and not kind and not topic and human_faces)
        if not dual_contour_catalogue:
            content += situation_navigation(data, snapshot)
        content += profile_entry(data['profiles'], snapshot)
        if topic != requested_topic:
            content += '<p>The former ' + escape(topic_name(requested_topic)) + ' is covered by Manufacturing Operations.</p>'
        if topic in profiles:
            content += '<p>This profile filter selects its guide. ' + anchor(
                contents_url(pub, snapshot, **({'kind': kind} if kind else {})), 'Browse without the profile filter') + '</p>'
        content += '<details><summary>Browse by topic or material type</summary><p>' + anchor(contents_url(pub, snapshot), 'All materials') + '</p><ul class="topics">'
        for row in facets.get('topics', []):
            content += '<li>' + anchor(contents_url(pub, snapshot, topic=row['value'], **({'kind': kind} if kind else {})), topic_name(row['value']) + ' (' + str(row['count']) + ')') + '</li>'
        content += '</ul><p>Material types: ' + ' · '.join(
            anchor(contents_url(pub, snapshot, kind=row['value'], **({'topic': topic} if topic else {})),
                   kind_label(row['value'])) for row in facets.get('kinds', [])) + '</p></details>'
        if pub == 'AOM.Library' and not kind and not topic and human_faces:
            practitioner_rows = [
                row for row in rows
                if human_faces.get(row['id'], {}).get('audience', 'practitioner') == 'practitioner'
            ]
            agent_rows = [
                row for row in rows
                if human_faces.get(row['id'], {}).get('audience') == 'agent_spec'
            ]
            by_rubric = {}
            for row in practitioner_rows:
                rubric = human_faces.get(row['id'], {}).get('human_rubric', 'industry_guides')
                by_rubric.setdefault(rubric, []).append(row)
            practitioner_sections = []
            seen_rubrics = set()
            for rubric_key, rubric_label in PRACTITIONER_RUBRICS:
                group_rows = by_rubric.get(rubric_key, [])
                if not group_rows:
                    continue
                seen_rubrics.add(rubric_key)
                ordered_group = sorted(group_rows, key=lambda r: (r['id'], r['title'].casefold()))
                cards_html = ''.join(handbook_card_html(r, human_faces.get(r['id']), snapshot, level=3) for r in ordered_group)
                practitioner_sections.append(
                    f'<section class="rubric-section" id="rubric-{escape(rubric_key, quote=True)}">'
                    f'<h2>{escape(rubric_label)} <span class="rubric-count">({len(ordered_group)})</span></h2>'
                    '<div class="handbook-grid">' + cards_html + '</div></section>'
                )
            extra_rows = [r for k, grp in by_rubric.items() if k not in seen_rubrics for r in grp]
            if extra_rows:
                ordered_extra = sorted(extra_rows, key=lambda r: (r['id'], r['title'].casefold()))
                cards_html = ''.join(handbook_card_html(r, human_faces.get(r['id']), snapshot, level=3) for r in ordered_extra)
                practitioner_sections.append(
                    f'<section class="rubric-section"><h2>Other Materials <span class="rubric-count">({len(ordered_extra)})</span></h2>'
                    '<div class="handbook-grid">' + cards_html + '</div></section>'
                )
            ordered_agents = sorted(agent_rows, key=lambda r: (r['id'], r['title'].casefold()))
            agent_cards_html = ''.join(handbook_card_html(r, human_faces.get(r['id']), snapshot, level=3) for r in ordered_agents)
            agent_panel = (
                '<p class="agent-contour-note">These specifications are intended for MCP-connected AI assistants '
                'and editors to handle diagnostic routing, session startup rules, search recovery, and bibliographic resolution.</p>'
                + situation_navigation(data, snapshot)
                + '<div class="handbook-grid">' + agent_cards_html + '</div>'
            )
            content += (
                f'<p class="catalogue-summary">{len(rows)} materials in this edition: '
                f'{len(practitioner_rows)} for managers &amp; teams and {len(agent_rows)} for AI agents &amp; integrators.</p>'
                '<div class="catalogue-tabs" role="radiogroup" aria-label="Choose handbook view">'
                '<input class="tab-input" type="radio" name="catalogue-contour" id="cat-tab-practitioner" checked>'
                '<input class="tab-input" type="radio" name="catalogue-contour" id="cat-tab-agent">'
                '<fieldset class="tab-group"><legend>Choose handbook view</legend>'
                '<div class="tab-strip">'
                f'<label class="tab-label" for="cat-tab-practitioner">For Managers &amp; Teams ({len(practitioner_rows)})</label>'
                f'<label class="tab-label" for="cat-tab-agent">For AI Agents &amp; Integrators ({len(agent_rows)})</label>'
                '</div></fieldset>'
                '<div class="catalogue-panel" data-catalogue-panel="practitioner">' + ''.join(practitioner_sections) + '</div>'
                '<div class="catalogue-panel" data-catalogue-panel="agent">' + agent_panel + '</div>'
                '</div>'
            )
        else:
            if rows or not (kind and topic):
                content += ('<div class="section-heading"><h2>' + str(len(rows)) +
                        (' material' if len(rows) == 1 else ' materials') + (' · ' + escape(topic_name(topic)) if topic else '') +
                        '</h2>' + ('<span class="id">A–Z by title</span>' if len(rows) > 1 else '') + '</div>')
            ordered_rows = sorted(rows, key=lambda row: (row['title'].casefold(), row['id']))
            ordered = [
                (handbook_card_html(row, human_faces[row['id']], snapshot, level=3)
                 if row['id'] in human_faces else card_html(row, snapshot, level=3))
                for row in ordered_rows
            ]
            content += '<div class="handbook-grid">' + ''.join(ordered[:12]) + '</div>'
            if len(ordered) > 12:
                rem = len(ordered) - 12
                content += (f'<details class="more"><summary>Show remaining {rem} materials ({len(ordered)} total)</summary>'
                            '<div class="handbook-grid">' + ''.join(ordered[12:]) + '</div></details>')
        is_default_cat = bool(pub == 'AOM.Library' and not kind and not topic)
        cat_desc = (DEFAULT_META_DESCRIPTION if is_default_cat
                    else f'Filtered handbook catalogue ({len(rows)} materials) in the Applied Operations Management Handbook.')
        return await page('Handbook Catalogue', content, snapshot, section='catalogue',
                          catalogue=contents_url(pub, snapshot), search_form='', unit_count=unit_count,
                          description=cat_desc, canonical_path=('/catalogue' if is_default_cat else ''),
                          robots=('' if is_default_cat else 'noindex, follow'), request=request)

    async def current_unit_link(args, snapshot):
        section = args['section']
        uid = section.split(':', 1)[0]
        publication = args['publication']
        # A link to another edition is discovery. An exact read may still be
        # permitted after catalogue withdrawal, but cannot authorize that link.
        toc = await invoke('get_table_of_contents', {
            'publication': publication, 'unit': uid, 'expected_snapshot': snapshot})
        if toc['status'] != 'ok':
            return ''
        through = args.get('through')
        note = ''
        if section != uid or through is not None:
            # Validate the original slice with the same rules as a real read,
            # including range order and aliases, against this precise edition.
            selected = await invoke('read_section', {**args, 'expected_snapshot': snapshot, 'limit': 1})
            if selected['status'] != 'ok':
                if selected['error']['code'] not in ('invalid_argument', 'not_found'):
                    return ''
                section, through = uid, None
                note = '<p>The original selection has no matching view in this edition. Open the complete material below.</p>'
        label = 'Open the current edition of ' + section + (' through ' + through if through else '')
        return note + '<p><a class="button" href="' + escape(unit_url(section, publication, snapshot, through=through), quote=True) + '">' + escape(label) + '</a></p>'

    async def stale_unit(args, mismatch):
        snapshot = mismatch['snapshot']
        historical = ''
        if public is not None:
            source = await anyio.to_thread.run_sync(archived_source, library.store, 'read_section', args)
            if source:
                historical = ('<p>' + anchor(source['url'], 'Open the cited edition') +
                              '</p><p>SHA-256 of the complete source file: <code>' +
                              escape(source['content_sha256']) + '</code></p>')
        current = await current_unit_link(args, snapshot)
        if not (historical or current):
            return await error(mismatch)
        content = ('<h1>Edition changed</h1><p>The handbook has been updated since this pinned citation was created '
                   '(snapshot <code>' + escape(args['expected_snapshot']) + '</code>).</p>' + historical + current)
        return await page('Edition changed', content, snapshot, status=409)

    def material_references(request, card, args, snapshot, shareable):
        section, publication, through = args['section'], card['publication'], args.get('through')
        origin = public.origin if public else site_origin(request)
        content = '<div class="material-references">'
        if shareable:
            current = origin + unit_url(section, publication, through=through)
            content += ('<details id="share-material"><summary>Share current material</summary>'
                        '<p>Floating link for chat and notes — always opens the latest published edition:</p>' +
                        anchor(current, current) + '</details>')
        pinned = origin + unit_url(section, publication, snapshot, through=through)
        selection = section + (' through ' + through if through else '')
        citation = f"{card['title']} ({selection}), version {card['unit_version']}. {publication}."
        return (content + '<details id="cite-edition"><summary>Cite this edition</summary>'
                '<p>Permanent citation pinned to this exact snapshot for policies, audits, and papers:</p><p>' +
                escape(citation) + ' ' + anchor(pinned, pinned) +
                ' · Snapshot <code>' + escape(snapshot[:12]) + '</code></p></details></div>')

    async def resolve_unit_read(args):
        # A current link is discovery. Only its explicit, pinned counterpart
        # may still be readable after an edition is withdrawn from discovery.
        listing = {'limit': 100}
        if 'expected_snapshot' in args:
            listing['expected_snapshot'] = args['expected_snapshot']
        while True:
            result = await invoke('list_publications', listing)
            if result['status'] != 'ok':
                return result
            snapshot = result['snapshot']
            if 'publication' in args:
                return await invoke('read_section', {**args, 'expected_snapshot': snapshot, 'detail_level': 'full'})
            for publication in result['data']['publications']:
                read = await invoke('read_section', {**args, 'publication': publication['id'],
                                                     'expected_snapshot': snapshot, 'detail_level': 'full'})
                if read['status'] == 'ok' or read['error']['code'] != 'not_found':
                    return read
            cursor = result['data']['next_cursor']
            if cursor is None:
                return {'tool': 'read_section', 'snapshot': snapshot, 'status': 'error',
                        'error': {'code': 'not_found', 'message': 'Material or section not found in this edition.'}}
            listing.update(expected_snapshot=snapshot, cursor=cursor)

    async def unit(request: Request):
        query = request.query_params
        args = {'section': request.path_params['unit']}
        for key, name in [('publication', 'publication'), ('snapshot', 'expected_snapshot'), ('through', 'through')]:
            values = query.getlist(key)
            if values:
                if len(values) != 1 or not values[0]:
                    return await page('Invalid material link', '<p>Supply a single nonempty value for each address parameter.</p>',
                                      status=400)
                args[name] = values[0]
        if 'snapshot' in query and 'publication' in query:
            result = await invoke('read_section', {**args, 'detail_level': 'full'})
            if result['status'] == 'error' and result['error']['code'] == 'snapshot_mismatch':
                return await stale_unit(args, result)
            return await render_unit(request, args, result, discovery=False)

        # Retry a floating link if its edition changes between lookup and rendering.
        for _ in range(2):
            result = await resolve_unit_read(args)
            response = await render_unit(request, args, result, discovery=True)
            if response.status_code != 409 or 'snapshot' in query:
                return response
        return await page('Edition changed', '<p>The edition changed during this request. Reopen the current material link.</p>',
                          status=503)

    async def render_unit(request, args, result, *, discovery):
        if result['status'] != 'ok': return await error(result)
        data, snapshot = result['data'], result['snapshot']
        card = data['unit']
        args = dict(args, publication=card['publication'], expected_snapshot=snapshot)
        toc = await invoke('get_table_of_contents', {'publication': args['publication'], 'unit': card['id'], 'expected_snapshot': snapshot})
        catalogue = (await invoke('get_table_of_contents', {'publication': args['publication'], 'expected_snapshot': snapshot})
                     if toc['status'] == 'ok' else toc)
        navigation_available = catalogue['status'] == 'ok'
        if not navigation_available:
            if discovery or catalogue['error']['code'] != 'unavailable': return await error(catalogue)
            # Discovery may be withdrawn while known material remains readable.
            # Recheck the read so full withdrawal or an edition change cannot be
            # hidden by treating an unavailable catalogue as optional navigation.
            result = await invoke('read_section', {**args, 'detail_level': 'full'})
            if result['status'] != 'ok': return await error(result)
            data, snapshot = result['data'], result['snapshot']
            card = data['unit']
        selected = args['section'] != card['id'] or 'through' in args
        whole_url = unit_url(card['id'], args['publication'], snapshot)
        catalogue_url = contents_url(args['publication'], snapshot) if navigation_available else ''
        breadcrumb = anchor('/', 'Library')
        if catalogue_url:
            breadcrumb += ' / ' + anchor(catalogue_url, 'Browse the catalogue')
            for profile in catalogue['data']['profiles']:
                if profile['id'] == 'software-operations' and profile.get('overview'):
                    software_ids = {'OM.G09', *(sub['request']['arguments']['section'].split(':', 1)[0]
                                                for sub in profile.get('subprofiles', ()))}
                    if card['id'] in software_ids:
                        breadcrumb += ' / ' + anchor(profile_url(profile, snapshot), 'Software Operations')
        content = ('<nav class="breadcrumb" aria-label="Reading location">' + breadcrumb + ' / ' +
                   escape(card['id']) + '</nav><div class="reader"><aside class="local-nav" aria-label="Material navigation">')
        if selected:
            content += '<span class="id">' + escape(card['title']) + '</span>' + anchor(whole_url, 'Read the complete material')
        cards, sections = {}, {}
        routes, diag_html, incoming_html = '', '', ''
        if navigation_available:
            backlinks_res = await invoke('backlinks', {'id': card['id'], 'expected_snapshot': snapshot})
            if backlinks_res['status'] != 'ok' and backlinks_res['error']['code'] == 'snapshot_mismatch':
                return await error(backlinks_res)
            cards = {row['id']: row for row in catalogue['data']['sections']}
            sections[card['id']] = {row['id']: row for row in toc['data']['sections']}
            view = ReadingView(card, catalogue['data']['sections'], snapshot, sections)
            requested = view.linked_section_units(data['text']) | (set(cards) & {'OM.G04', 'OM.G08', 'OM.G09'})
            sections = await section_index(requested, args['publication'], snapshot, sections)
            view.sections = sections
            unit_faces = load_unit_human_faces() if args['publication'] == 'AOM.Library' else {}
            is_unit_agent_spec = bool(unit_faces.get(card['id'], {}).get('audience') == 'agent_spec')
            routes = question_links(cards, sections, args['publication'], snapshot, allow_agent_specs=is_unit_agent_spec)
            if card['id'] != 'OM.G04':
                diag_html = diagnostic_routes_html(toc['data'].get('diagnostic_routes', ()), args['publication'], snapshot)
            if backlinks_res['status'] == 'ok':
                incoming_html = incoming_backlinks_html(backlinks_res['data'].get('links', ()), snapshot, cards)
            content += section_navigation(toc['data']['sections'], args['publication'], snapshot,
                                          current_section=args['section'] if selected else '')
        else:
            view = ReadingView(card, [], snapshot)
        title = sections.get(card['id'], {}).get(args['section'], {}).get('title', card['title'])
        face = load_unit_human_faces().get(card['id']) if args['publication'] == 'AOM.Library' else None
        is_agent_spec = bool(face and face.get('audience') == 'agent_spec')
        content += '</aside><article class="reader-main">'
        if is_agent_spec:
            content += agent_spec_banner(catalogue_url)
        content += ('<div class="kicker">' + escape(kind_label(card['kind'], plural=False)) +
                    (' · Selected section' if selected else '') + '</div><h1>' + escape(title) +
                    '</h1><p class="meta">')
        if selected:
            content += '<strong>Selected section:</strong> '
        content += '<code>' + escape(args['section']) + '</code>'
        if 'through' in args:
            content += ' through <code>' + escape(args['through']) + '</code>'
        content += '</p>'
        content += material_references(request, card, args, snapshot, navigation_available)
        if face and not is_agent_spec and not selected:
            scenarios_for_cta = await load_scenarios_catalog(snapshot) if navigation_available else None
            admitted_cta_ids = (
                {item['id'] for item in scenarios_for_cta['scenarios']}
                if scenarios_for_cta else set()
            )
            content += at_a_glance_card(card['id'], face, available_scenarios=admitted_cta_ids or None)
        if selected:
            content += '<p class="hint">' + escape(data['reading_context']['notice']) + '</p>'
        scenario = None
        if (navigation_available and args['publication'] == 'AOM.Library' and card['id'] == 'OM.G05'
                and 'through' not in args):
            key = args['section'].partition(':')[2]
            if key in SCENARIOS:
                scenarios_catalog = await load_scenarios_catalog(snapshot)
                admitted_ids = {item['id'] for item in scenarios_catalog['scenarios']} if scenarios_catalog else set()
                aliases = scenarios_catalog.get('aliases', {}) if scenarios_catalog else {}
                if aliases.get(key, key) in admitted_ids:
                    scenario = key
                    content += ('<p class="actions"><a class="button" href="' + connect_url(key) + '">' +
                                escape(SCENARIOS[key].action) + '</a></p>')
        rendered, links = view.render(data['text'], page_heading=title)
        content += rendered
        if selected:
            content += '<p class="actions"><a class="button" href="' + escape(whole_url, quote=True) + '">Read the complete material</a></p>'
        if card.get('applicability'):
            content += ('<details><summary>When this material is useful</summary><p>' +
                        escape(card['applicability']).replace('\n', '<br>') + '</p></details>')
        content += '<details><summary>About this material</summary><p>' + escape(card.get('intended_use', '')) + '</p>'
        if navigation_available:
            content += '<p class="meta">' + topic_links(card, snapshot) + '</p>'
        content += '<code>' + escape(card['id']) + ' v' + escape(card['unit_version']) + '</code></details>'
        if feedback.enabled:
            if public is not None and navigation_available:
                contact_url = '/feedback?' + urlencode({'material': card['id']})
                content += '<p>' + anchor(contact_url, 'Ask about this ' + MATERIAL_LABELS[card['kind']]) + '</p>'
            else:
                content += '<p>' + anchor('/feedback', feedback.contact_label) + '</p>'
        content += links
        content += '<details><summary>View source — exact canonical Markdown</summary><pre id="canonical-text">' + escape(data['text']) + '</pre></details>'
        content += routes + diag_html + relationships(card, snapshot, cards) + incoming_html + sources(card, snapshot, sections)
        content += '<p class="meta">Content SHA-256: <code>' + escape(data['content_sha256']) + '</code></p></article></div>'
        if face and face.get('when_you_need_this') and face.get('what_you_get'):
            unit_desc = f"{face['when_you_need_this']} {face['what_you_get']}"
        else:
            unit_desc = card.get('intended_use') or DEFAULT_META_DESCRIPTION
        unit_canon = ('/unit/' + quote(card['id'] if (not selected or 'through' in args) else args['section'], safe=':._-')
                      if (args['publication'] == 'AOM.Library' and not is_agent_spec) else '')
        unit_robots = 'noindex, follow' if ('through' in args or is_agent_spec) else ''
        unit_ld = None
        if not selected and not is_agent_spec and args['publication'] == 'AOM.Library':
            u_base = canonical_base(request)
            unit_ld = {
                '@context': 'https://schema.org',
                '@type': 'TechArticle',
                'headline': title,
                'identifier': card['id'],
                'version': card['unit_version'],
                'description': unit_desc,
                'inLanguage': 'en',
                'isAccessibleForFree': True,
                'license': 'https://creativecommons.org/licenses/by/4.0/',
                'isPartOf': {'@type': 'CreativeWorkSeries', 'name': BRAND_NAME},
            }
            if u_base and unit_canon:
                unit_ld['url'] = u_base + unit_canon
            if official:
                unit_ld['author'] = {'@type': 'Person', 'name': 'Anna Lubenchenko'}
            if face and isinstance(face.get('reading_minutes'), int) and face['reading_minutes'] > 0:
                unit_ld['timeRequired'] = f"PT{int(face['reading_minutes'])}M"
        return await page(title, content, snapshot, section='catalogue', catalogue=catalogue_url, scenario=scenario,
                    search_form=filter_form(catalogue['data'].get('facets', {}), snapshot) if navigation_available else '',
                    unit_count=len(cards) if cards else None, description=unit_desc, canonical_path=unit_canon,
                    robots=unit_robots, og_type='article', json_ld=unit_ld, request=request)

    async def search(request: Request):
        if not request.query_params.get('q') and 'cursor' not in request.query_params:
            return await catalogue_entry(request)
        args = {'query': request.query_params.get('q', ''), 'limit': 20,
                'detail_level': request.query_params.get('detail_level', 'compact')}
        if 'limit' in request.query_params:
            try:
                args['limit'] = int(request.query_params['limit'])
            except ValueError:
                args['limit'] = None
        if 'cursor' in request.query_params: args['cursor'] = request.query_params['cursor']
        for name in ('publication', 'kind', 'topic'):
            if request.query_params.get(name):
                args[name] = request.query_params[name]
        if request.query_params.get('snapshot'):
            args['expected_snapshot'] = request.query_params['snapshot']
        result = await invoke('search', args)
        rejected = (result['status'] == 'error' and
                    result['error'].get('details', {}).get('reason') == 'query_limit_exceeded' and
                    'recovery' in result['error'])
        if result['status'] != 'ok' and not rejected:
            if result['error']['code'] == 'snapshot_mismatch' and args.get('query'):
                current_snapshot = result['snapshot']
                pubs = await invoke('list_publications', {'expected_snapshot': current_snapshot})
                if pubs['status'] == 'ok':
                    retry_params = {'q': args['query'], 'snapshot': current_snapshot}
                    for name in ('publication', 'kind', 'topic'):
                        if name in args:
                            retry_params[name] = args[name]
                    if args.get('detail_level') in ('compact', 'full'):
                        retry_params['detail_level'] = args['detail_level']
                    if isinstance(args.get('limit'), int) and 1 <= args['limit'] <= 1000:
                        retry_params['limit'] = args['limit']
                    content = ('<h1>Edition changed</h1><p>The handbook has been updated since this search link was shared '
                               '(snapshot <code>' + escape(args.get('expected_snapshot', '')) + '</code>).</p><p><a class="button" href="' +
                               escape('/search?' + urlencode(retry_params), quote=True) + '">Run this search in the current edition</a></p>')
                    return await page('Edition changed', content, current_snapshot, status=409, search_form='')
            return await error(result)
        snapshot = result['snapshot']
        def _search_chrome():
            pubs = library.call({'tool': 'list_publications', 'arguments': {'expected_snapshot': snapshot}})
            if pubs['status'] != 'ok':
                return pubs, None, None, None
            pub_ids = {row['id'] for row in pubs['data']['publications']}
            pub_id = (args['publication'] if args.get('publication') in pub_ids
                      else next((row['id'] for row in pubs['data']['publications'] if row['id'] == 'AOM.Library'),
                                pubs['data']['publications'][0]['id']))
            toc = library.call({'tool': 'get_table_of_contents', 'arguments': {'publication': pub_id, 'expected_snapshot': snapshot}})
            if toc['status'] != 'ok':
                return pubs, pub_id, toc, None
            status_res = None
            if official:
                try:
                    status_res = library.call({'tool': 'get_corpus_status', 'arguments': {}})
                except Exception:
                    status_res = {}
            return pubs, pub_id, toc, status_res
        publications, publication, catalogue, search_corpus_status = await anyio.to_thread.run_sync(_search_chrome)
        if publications['status'] != 'ok': return await error(publications)
        if catalogue['status'] != 'ok': return await error(catalogue)
        data = result['error'] if rejected else result['data']
        suggestion = data.get('situation_suggestions', {})
        selected = (suggestion.get('language') == 'en'
                    and suggestion.get('status') in ('suggested', 'clarify'))
        if rejected:
            limits, received = data['details']['limits'], data['details']['received']
            content = ('<h1>Search was not run</h1><p>' + escape(data['message']) + '</p><p>' +
                       'Search allows at most ' + escape(str(limits['max_characters'])) + ' characters and ' +
                       escape(str(limits['max_terms'])) + ' terms. This query contains ' +
                       escape(str(received['characters'])) + ' characters and ' + escape(str(received['terms'])) +
                       ' terms. Choose a shorter query or one of the available routes below.</p>')
        else:
            count = data['total_matches']
            match_mode = data.get('match_mode', 'strict_and')
            has_filters = bool(args.get('kind') or args.get('topic'))
            if count and match_mode == 'stemmed_quorum':
                noun = 'material' if count == 1 else 'materials'
                f_note = ' and filters' if has_filters else ''
                summary = f'{count} matching {noun} by stemmed word quorum{f_note} (no material matched all the search words).'
            elif count:
                noun = 'material' if count == 1 else 'materials'
                f_note = ' and filters' if has_filters else ''
                summary = f'{count} matching {noun} for these search words{f_note}.'
            else:
                f_note = ' and filters' if has_filters else ''
                summary = f'No material matched all the search words{f_note}.'
            content = '<h1>Search results</h1>' + situation_choices(data) + '<p>' + summary + '</p>'
            has_non_ascii_alpha = any(ord(ch) > 127 and ch.isalpha() for ch in args.get('query', ''))
            if count == 0 and has_non_ascii_alpha:
                content += (
                    '<aside class="recovery"><h2>Searching in another language?</h2>'
                    '<p>This website and its search index are published in English. Try short English operating terms '
                    'below, or <a href="/connect">connect your AI assistant via MCP</a> to work through your case '
                    'in your own working language.</p></aside>'
                )
        questions = search_work_questions(data, snapshot)
        if selected and questions:
            questions = '<details><summary>Working questions and other choices</summary>' + questions + '</details>'
        empty = not rejected and data['total_matches'] == 0
        if empty:
            retries = [row for key in ('filter_context', 'recovery')
                       for row in data.get(key, {}).get('suggestions', []) if 'total_matches' in row]
            if retries:
                content += ('<aside class="recovery"><h2>Change filters</h2>'
                            '<p>These counts use the same search words in this edition.</p>' +
                            search_suggestions(retries, snapshot) + '</aside>')
            elif not selected and data.get('recovery', {}).get('active_filters'):
                content += '<p>Removing filters alone gives no matches. Try a shorter English question.</p>'
            content += questions
        content += filter_form(catalogue['data'].get('facets', {}), snapshot, query=args['query'],
                               kind=args.get('kind', ''), topic=args.get('topic', ''),
                               publication=args.get('publication', ''),
                               detail_level=args['detail_level'], limit=args['limit'])
        content += search_filter_context(data, snapshot)
        if not empty:
            content += questions
        if not rejected and (args.get('kind') == 'case' or args.get('topic') == 'case-transaction'
                             or args['query'].strip().lower() in ('case', 'case review')):
            content += await case_choices(catalogue['data'], snapshot)
        navigation = situation_navigation(data, snapshot) + search_question_directory(data, snapshot)
        exact_first = bool(data.get('results')) and 'request' in data['results'][0].get('matching_section', {})
        if not exact_first:
            navigation += search_recovery(data, snapshot)
        if navigation and selected:
            navigation = '<details><summary>Other ways to search the library</summary>' + navigation + '</details>'
        content += navigation
        search_faces = load_unit_human_faces() if publication == 'AOM.Library' else {}
        for row in data.get('results', []):
            matching = row.get('matching_section')
            exact = ([matching, *row.get('other_matching_sections', [])]
                     if matching and 'request' in matching else [])
            matching_url = (unit_url(matching.get('section', matching.get('id', '')), row['citation']['publication'], snapshot)
                            if (matching and not exact) else None)
            content += card_html(row['unit'], snapshot, snippet=row['snippet'],
                                 method_fit=row.get('method_fit'), exact_sections=exact,
                                 face=search_faces.get(row['unit']['id']),
                                 matching_section_url=matching_url)
        if exact_first:
            content += search_recovery(data, snapshot)
        if not rejected and not selected and not data['results']:
            content += (f'<p>No materials matched these literal words{" and filters" if (args.get("kind") or args.get("topic")) else ""}. This does not establish '
                        'that a useful method is absent. Choose a shorter English query '
                        'or follow an available operating question. Read the selected method before applying it.</p>')
        content += '<p>' + anchor(contents_url(publication, snapshot), 'Browse available topics and materials') + '</p>'
        if not data.get('filter_context'):
            linked = {row.get('section') for row in data.get('recovery', {}).get('suggestions', [])}
            content += profile_entry(catalogue['data']['profiles'], snapshot, linked=linked)
        cursor = data.get('next_cursor')
        if cursor:
            parameters = {'q': args['query'], 'cursor': cursor, 'snapshot': snapshot,
                          'detail_level': args['detail_level'], 'limit': args['limit']}
            parameters.update({name: args[name] for name in ('publication', 'kind', 'topic') if name in args})
            content += '<p class="search-pagination">' + anchor('/search?' + urlencode(parameters), 'Next page') + '</p>'
        return await page('Search', content, snapshot, status=400 if rejected else 200, search_form='',
                    catalogue=contents_url(publication, snapshot), section='catalogue',
                    corpus_status=search_corpus_status,
                    description='Search results in the Applied Operations Management Handbook.',
                    robots='noindex, follow', request=request)

    async def connect(request):
        selected = request.query_params.getlist('scenario')
        if selected and (len(selected) != 1 or selected[0] not in known_scenario_keys()):
            return await page('Choose a task', '<h1>Choose a task</h1><p>This link does not select a single '
                              'available task. <a href="/connect">Open the connection guide</a>.</p>', status=400)
        result = await invoke('get_corpus_status', {})
        if result['status'] != 'ok': return await error(result)
        origin = site_origin(request)
        health_origins = managed_origins if origin in managed_origins else (origin,)
        health_urls = ' and '.join(host + '/healthz' for host in health_origins)
        codex_prompt = (
            f'Connect to Applied Operations Management Handbook (AOM) at {origin}/mcp using Streamable HTTP without credentials. '
            'Use the existing connector if there is one. If the client needs a site address to '
            f'discover the MCP endpoint, use {origin}/.\n\n'
            'Call get_corpus_status with no arguments. Show the status, snapshot and unit counts from the tool response. '
            'For your first working question, call get_corpus_status with include_guide: true to read OM.G05.\n\n'
            'If discovery, connection or the tool call times out, use this same environment to send '
            f'an HTTP GET to {health_urls}. For each URL, report the HTTP status or exact network error '
            'and the time with time zone. If the environment blocks a request, report the restriction.'
        )
        claude_prompt = (
            f'Use the Applied Operations Management Handbook connector for {origin}/mcp. If it is unavailable in this chat, '
            'show me how to add or enable it using this server address and No sign-in.\n\n'
            'Once connected, call get_corpus_status with no arguments. Show the status, snapshot, '
            'and available and required unit counts from the tool response. '
            'For your first working question, call get_corpus_status with include_guide: true to read OM.G05.\n\n'
            'If I report a timeout during setup or the tool call times out, include the exact error. '
            f'If you can open URLs in this chat, check {health_urls}. '
            'For each URL, report the HTTP status, response or error you can see, and the time with time zone if available. '
            'Identify any URL you could not check.'
        )
        claude_guide = f"""
            <h2 id="claude">Connect from claude.ai</h2>
            <p><strong>On Claude Free, you have one custom connector slot.</strong> When it is in use,
            Claude disables <strong>Add custom connector</strong>. If you decide to replace a connector,
            save its URL and make sure you can sign in again. Removing it interrupts access to any
            synced project files. To switch back after testing, remove Applied Operations Management Handbook and
            add the original connector again.</p>
            <ol>
              <li>Sign in to Claude and open <a href="https://claude.ai/plugins">Plugins</a>.
              Choose <strong>Add</strong>, then <strong>Add custom connector</strong>.</li>
              <li>Enter <strong>Applied Operations Management Handbook</strong> as the name. Paste
              <code>{escape(origin)}/mcp</code> into <strong>MCP server URL</strong>.
              Select <strong>Continue</strong>.</li>
              <li>Under <strong>Authentication</strong>, select <strong>No sign-in</strong>.
              Claude may already have selected it and marked it <strong>Detected</strong>.
              Leave <strong>Request headers</strong> empty and select <strong>Add</strong>.
              The connector should show <strong>Connected</strong> and list
              <code>get_corpus_status</code> under <strong>Read-only tools</strong>.</li>
              <li>Open a new Claude chat and paste this prompt.
              <pre id="claude-verify-prompt" tabindex="-1">{escape(claude_prompt)}</pre>
              <div class="copy-actions"><button class="button secondary" type="button" data-copy-target="claude-verify-prompt" data-copy-status="claude-verify-status" data-copy-label="Claude verification prompt" hidden>Copy verification prompt</button><span id="claude-verify-status" class="copy-status" role="status"></span></div>
              If Claude asks for permission, choose <strong>Allow once</strong>.</li>
              <li>Expand the tool activity in the chat and select <strong>Get corpus status</strong>.
              Under <strong>Response</strong>, a successful call returns <code>"status": "ok"</code>,
              a <code>snapshot</code> identifier and the <code>available_units</code> and
              <code>required_units</code> counts under <code>data.completeness</code>.</li>
            </ol>
            <p>If setup stops at <strong>Continue</strong> or <strong>Add</strong>, record the failed step,
            the exact message and the time with time zone. Include the <code>ofid_</code> reference if Claude
            shows one. You can paste these details into the chat with the prompt above.</p>
            <p>The health URLs show whether the website is reachable from the tool that opens them.
            The response to <code>get_corpus_status</code> confirms Claude reached the server through its MCP connector.</p>
            <p><a href="https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp">Claude’s guide to custom connectors</a></p>
        """ if public else ''
        snapshot = result['snapshot']
        catalogue = await invoke('get_table_of_contents', {'publication': 'AOM.Library', 'expected_snapshot': snapshot})
        available = {card['id'] for card in catalogue['data']['sections']} if catalogue['status'] == 'ok' else set()
        guide_link = (anchor(unit_url('OM.G05', 'AOM.Library', snapshot), 'Read the usage guide')
                      if 'OM.G05' in available else '')
        example_link = (anchor(unit_url('OM.C02', 'AOM.Library', snapshot), 'See the worked example')
                        if 'OM.C02' in available else '')
        g17_note = (' For MCP search recovery, stemmed quorum matching and FPF Tools routing, read ' +
                    anchor(unit_url('OM.G17', 'AOM.Library', snapshot), 'MCP Retrieval, Search Recovery & FPF Reference') +
                    ' (<code>OM.G17</code>).' if 'OM.G17' in available else '')
        software_profile = (next((p for p in catalogue['data'].get('profiles', ()) if p['id'] == 'software-operations'), None)
                            if catalogue['status'] == 'ok' else None)
        subprofile_links = []
        for sub in (software_profile or {}).get('subprofiles', ()):
            sub_args = sub['request']['arguments']
            sub_id = sub_args['section']
            subprofile_links.append(anchor(unit_url(sub_id, sub_args['publication'], snapshot), sub['label']) +
                                    ' (<code>' + escape(sub_id) + '</code>)')
        subprofile_note = (' Available Software Operations subprofiles in this edition: ' +
                           ', '.join(subprofile_links) + '.' if subprofile_links else '')
        scenarios_catalog = await load_scenarios_catalog(snapshot)
        choices = [item['id'] for item in scenarios_catalog['scenarios']] if scenarios_catalog else []
        aliases = scenarios_catalog.get('aliases', {}) if scenarios_catalog else {}
        resolved_selected = aliases.get(selected[0], selected[0]) if selected else None
        if selected and resolved_selected not in choices:
            return await page('Task unavailable', '<h1>This task is unavailable in the current edition</h1>'
                              '<p><a href="/connect">Open the connection guide</a>.</p>', snapshot, status=404)
        scenario = resolved_selected if selected else next(iter(choices), None)
        selected_sc = (
            next((item for item in scenarios_catalog.get('scenarios', ()) if item['id'] == resolved_selected), None)
            if (selected and resolved_selected and scenarios_catalog) else None
        )
        conn_title = f"{selected_sc['title']} — Connect to {BRAND_NAME}" if selected_sc else ('Connect to ' + BRAND_NAME)
        conn_desc = (
            f"{selected_sc['summary']} Deliverable: {selected_sc['deliverable_badge']}."
            if selected_sc else DEFAULT_META_DESCRIPTION
        )
        conn_canon = f"/connect?scenario={resolved_selected}" if selected_sc else '/connect'
        return await page(conn_title,
            '<section class="connect"><nav class="breadcrumb" aria-label="Connection location"><a href="/">Overview</a> / Connect your AI</nav>'
            '<div class="kicker">Step 1 · Model Context Protocol</div><h1>Connect your MCP client</h1>'
            '<p class="lead">Use the Applied Operations Management Handbook directly inside your AI assistant. '
            'Add the server address below (no account, sign-in, or API key required).</p>'
            '<div class="server-card">' + MARK_IMAGE + '<div><h2>' + BRAND_NAME + '</h2><small>Free · Read-only · No sign-in or API key</small></div></div>'
            '<label for="server-address">Server address</label><div class="copy-row"><input id="server-address" readonly value="' +
            escape(origin + '/mcp', quote=True) + '"><button class="button secondary" id="copy-address" type="button" hidden>Copy address</button></div>'
            '<div id="copy-status" class="copy-status" role="status"></div>'
            '<noscript><p class="hint">Select the server address above and copy it.</p></noscript>'
            '<p>Authentication: none. The eight read-only tools serve this public English handbook. '
            'Keep client records, personal data, and secrets inside your own chat.</p>'
            '<nav class="aux-links" aria-label="Client instructions">' + guide_link +
            '<a href="#first-question">Try a working question</a>'
            '<a href="#connection-reference">Connection reference &amp; diagnostics</a></nav>' +
            first_question(scenario, choices, example_link, mcp_url=origin + '/mcp', official=official,
                           scenarios_catalog=scenarios_catalog) +
            '<details id="connection-reference" class="connection-reference">'
            '<summary>Connection reference, verification prompts &amp; FPF Tools</summary>'
            '<div class="connection-reference-body">'
            '<h2 id="codex">Connect from Codex</h2>'
            '<p>Paste this prompt into the Codex chat where you want to use the handbook.</p>'
            '<pre id="codex-verify-prompt" tabindex="-1">' + escape(codex_prompt) + '</pre>'
            '<div class="copy-actions"><button class="button secondary" type="button" data-copy-target="codex-verify-prompt" data-copy-status="codex-verify-status" data-copy-label="Codex verification prompt" hidden>Copy verification prompt</button><span id="codex-verify-status" class="copy-status" role="status"></span></div>' + claude_guide +
            '<h2>After connecting</h2><p><a href="#first-question">Return to your prompt</a>.</p>'
            '<p>Test the connection by asking your client to call <code>get_corpus_status</code> '
            'and <code>list_publications</code>, then read a complete method. '
            'Use each method with the evidence and applicability conditions stated in its text.</p>'
            '<p>For first use call <code>get_corpus_status</code> with <code>include_guide: true</code>. '
            'Read <code>OM.G05</code> in <code>data.startup</code> and follow any <code>next_request</code> '
            'until the guide is complete. It uses the same snapshot as status. If a local subset lacks it, report that limit. '
            'Reuse a complete guide reading while its edition and context remain available; a status-only call with no arguments remains supported. '
            'The server supplies instructions; whether the client loads and follows them must be checked in that client.</p>'
            '<p>For software delivery, IT service or decisions about a software product and how its teams work, open the relevant Software Operations section or the short decision overview '
            '(<code>OM.G09:software-subprofiles</code>) after the usage guide. Use compact detail at the same snapshot. '
            'For project commitments or acceptance, open Project Organizations (<code>OM.G13</code>). For product '
            'investment or Product Operations, open Product Organizations (<code>OM.G14</code>). '
            'For software flow, DORA delivery metrics or pipeline signals, open Software Delivery &amp; Service Telemetry (<code>OM.G18</code>). '
            'Use multiple subprofiles when separate decisions are due; a shared software service question can stay in the main profile.' +
            subprofile_note + ' '
            'For production or line-side supply, read Manufacturing Operations (<code>OM.G10</code>). '
            'For a marketplace or logistics provider handling seller shipments, distribution centers, pickup points '
            'and returns, read Marketplace Fulfillment and Pickup Networks (<code>OM.G11</code>). '
            'For maintaining or restoring a physical asset, read Maintenance &amp; Field Service Operations (<code>OM.G12</code>). '
            'It covers diagnosis, service visits, parts and access, and evidence of restored function. '
            'For appointments, walk-ins and joint customer-provider availability, read Scheduled and Walk-in Service Operations '
            '(<code>OM.G15</code>). It distinguishes a booking, arrival, readiness and completed service. '
            'For administrative requests, access, expense claims and account corrections, read Case and Transaction Operations '
            '(<code>OM.G16</code>). It follows evidence, authority, execution and the recipient\'s usable result. '
            'Choose the profile by the result and decision rather than the organization\'s industry. '
            'If a local edition lacks the applicable profile, use the available general route.</p>'
            '<p>Optional English client skill: <a href="https://github.com/ansea09/ai-operations-manager/blob/main/skills/operations-manager/SKILL.md">Operations Manager</a>. '
            'The optional skill points to the same server guide. Server updates do not replace installed skill files; refresh the client connection if tool descriptions are cached. '
            'For operating-question routes, read the <a href="https://github.com/ansea09/ai-operations-manager/blob/main/corpus/en/overview/compose-patterns-through-receiving-results.md">published G04 guide</a>; a local subset may not include it.' + g17_note + '</p>'
            '<h2 id="fpf-tools">Using FPF Tools alongside AOM</h2>'
            '<p>The Applied Operations Management Handbook works on its own. To help you put an operating problem into words, compare '
            'a method with its source or apply a method from another discipline, you can '
            '<a href="https://fpf.tools/connect">connect FPF Tools</a> to the same assistant. '
            'If both are already available in this chat, your assistant can use them together. '
            'For a single source check, you can also open the cited method directly.</p>'
            '<p>The server uses no model API key. Your client model and this hosting service have separate costs.</p>'
            '</div></details></section>',
            snapshot, section='connect', corpus_status=result, scenario=scenario if selected else None, description=conn_desc, canonical_path=conn_canon, request=request)

    # The operator notice is a trusted HTML fragment in the reviewed source package.
    # Load it once, independently of the active corpus or its serving disposition.
    if official:
        privacy_text = (Path(__file__).resolve().parents[1] / 'docs/privacy.md').read_text(encoding='utf-8')
    else:
        privacy_text = (
            '<h1>Privacy Guarantee — No Personal Data Processing</h1>'
            '<h2>No personal data processing</h2>'
            '<p>This Applied Operations Management Handbook (AOM) application instance does not request, collect, store, or process '
            'personal data when you read this website or connect through <code>/mcp</code>. The application has '
            'no user accounts, cookies, analytics trackers, server-side data-collection forms, or HTTP/MCP request '
            'access logs (<code>access_log=False</code>). Website search terms in URLs and read-only MCP tool '
            'arguments are matched in memory only against the public methods index without application logging or '
            'persistence, and the service makes no model calls.</p>'
            '<p><strong>Zero-Text MCP Prompts:</strong> MCP prompt endpoints (<code>prompts/list</code> and '
            '<code>prompts/get</code>) do not request or accept user situation text. Calling <code>prompts/get</code> '
            'accepts only the closed mode selector (<code>mode = "my_case" | "demo"</code>) and immediately rejects '
            'any other argument keys or values without logging, storing, or echoing them. You add your case details '
            'locally inside your own chat.</p>'
            '<h2>Traffic handling across four infrastructure nodes</h2>'
            '<div class="privacy-table-wrap"><table class="privacy-table">'
            '<thead><tr><th scope="col">Node</th><th scope="col">What it receives</th><th scope="col">Storage &amp; privacy boundary</th></tr></thead>'
            '<tbody>'
            '<tr><th scope="row">1. AOM Application Server</th>'
            '<td>Public page requests, website search terms in URLs, and read-only MCP tool arguments (<code>/mcp</code>).</td>'
            '<td>0 accounts, cookies, analytics trackers, or request access logs (<code>access_log=False</code>). Matched in memory only with no persistence and no LLM calls.</td></tr>'
            '<tr><th scope="row">2. Hosting &amp; TLS Edge (Render / Cloudflare or local operator)</th>'
            '<td>Standard TLS and HTTP network delivery metadata handled by the hosting or reverse-proxy operator of this instance.</td>'
            '<td>Ask the operator of this instance about hosting, reverse-proxy, and log retention policies.</td></tr>'
            '<tr><th scope="row">3. Google Fonts CDN</th>'
            '<td>Browser stylesheet requests for <em>Source Serif 4</em>, <em>Atkinson Hyperlegible Next</em>, and <em>IBM Plex Mono</em> from <code>fonts.googleapis.com</code> and <code>fonts.gstatic.com</code> when viewing HTML pages.</td>'
            '<td>No cookies are set by AOM. MCP requests to <code>/mcp</code> do not load fonts or contact Google Fonts.</td></tr>'
            '<tr><th scope="row">4. Your AI Client &amp; LLM Provider</th>'
            '<td>Your local chat, case details, and pasted templates inside your MCP client.</td>'
            '<td>Stays inside your chosen AI client and LLM provider under your own account settings and provider policy.</td></tr>'
            '</tbody></table></div>'
            '<h2>What you send and external providers</h2>'
            '<p>Browser searches put the query in the URL, and MCP clients send tool arguments to this instance. '
            'Use general terms only and keep personal data, names, company identifiers, and confidential records '
            'in your own environment and local chat.</p>'
            '<p>When you open website HTML pages in a browser, the stylesheet loads the web fonts '
            '<em>Source Serif 4</em>, <em>Atkinson Hyperlegible Next</em>, and <em>IBM Plex Mono</em> from '
            'Google Fonts (<code>fonts.googleapis.com</code> and <code>fonts.gstatic.com</code>) without cookies '
            'from AOM. MCP client requests to <code>/mcp</code> do not load fonts or contact Google Fonts.</p>'
            '<p>Your MCP client, LLM provider, and the hosting or reverse-proxy operator of this instance have '
            'their own data practices. Ask the operator of this instance about hosting, log retention, and contact '
            'channels.</p>')

    async def privacy(request):
        wrapped_privacy = '<article class="info-page privacy-page">' + privacy_text + '</article>'
        return await page('Privacy Guarantee — No Personal Data Processing', wrapped_privacy, snapshot=None, canonical_path='/privacy', description='Zero-data privacy guarantee for Applied Operations Management Handbook: no accounts, cookies, analytics trackers, or request logs across web and MCP.', request=request)

    async def contact(request):
        material = None
        ids = request.query_params.getlist('material')
        if feedback.enabled and public is not None and len(ids) == 1 and valid_identifier(ids[0]):
            result = await invoke('search', {'query': ids[0], 'limit': 1})
            if result['status'] == 'ok':
                rows = result['data']['results']
                if rows and rows[0]['id'] == ids[0]:
                    material = rows[0]['unit']
        return await page('Contact and feedback', feedback.page(anchor, material), snapshot=None,
                          search_form='', section='feedback', canonical_path='/feedback',
                          robots=('noindex, follow' if ids else ''),
                          description='Ask the author of the Applied Operations Management Handbook about applying a method or share an anonymized outcome.',
                          request=request)

    async def about(request):
        return await page('About, provenance & feedback', about_library(feedback.contact_label if feedback.enabled else '', official=official), snapshot=None, search_form='', canonical_path='/about', description='Authorship, bibliographic sources, and CC BY 4.0 / MIT licensing for the Applied Operations Management Handbook.', request=request)

    async def editions(request):
        result = await invoke('get_corpus_status', {})
        if result['status'] != 'ok':
            return await error(result)
        return await page('Source editions & update status', edition_page(result), result['snapshot'],
                    corpus_status=result, search_form='', canonical_path='/editions',
                    description='Active snapshot ID, build timestamp, and source revision status served across the website and MCP endpoint.',
                    request=request)

    async def health(request):
        ready = await anyio.to_thread.run_sync(library.ready, ready_snapshot, limiter=health_threads)
        return JSONResponse({'ready': ready}, status_code=200 if ready else 503,
                            headers={'Cache-Control': 'no-store'})

    async def status(request):
        result = await invoke('get_corpus_status', {})
        return JSONResponse(result, status_code=200 if result['status'] == 'ok' else 503, headers={'Cache-Control': 'no-store'})

    class PublicationPolicyReceipt:
        async def __call__(self, scope, receive, send):
            headers = {'Cache-Control': 'no-store'}
            if not release_policy.managed(library.store):
                response = Response(status_code=404, headers=headers)
            elif scope['method'] != 'GET':
                response = Response(status_code=405, headers={**headers, 'Allow': 'GET'})
            # The stream yields an empty chunk at EOF. Reject a body on its first bytes.
            elif scope.get('query_string') or await anext(Request(scope, receive).stream()):
                response = Response(status_code=400, headers=headers)
            else:
                try:
                    receipt = await anyio.to_thread.run_sync(release_policy.policy_receipt)
                except AOMError:
                    response = Response(status_code=503, headers=headers)
                else:
                    response = JSONResponse(receipt, headers=headers)
            await response(scope, receive, send)

    information_routes = [Route('/about', about), Route('/editions', editions)] if official else []
    return [
        Route('/', home), Route('/introduction', home), Route('/catalogue', catalogue_entry), Route('/assets/{name}', asset),
        Route('/favicon.ico', root_asset), Route('/favicon.png', root_asset),
        Route('/apple-touch-icon.png', root_asset), Route('/robots.txt', robots_txt), Route('/sitemap.xml', sitemap_xml),
        Route('/llms.txt', agent_guide), Route('/llms-full.txt', agent_guide_full), Route(catalog_path, ai_catalog, methods=['GET', 'HEAD', 'OPTIONS']), Route(SERVER_CARD_PATH, mcp_server_card, methods=['GET', 'HEAD', 'OPTIONS']), Route(WELL_KNOWN_SERVER_CARD_PATH, mcp_server_card, methods=['GET', 'HEAD', 'OPTIONS']),
        Route('/publication/{publication}', contents), Route('/unit/{unit}', unit),
        Route('/software-operations', software_operations),
        Route('/search', search), Route('/status', status), Route('/healthz', health),
        Route('/ops/publication-policy', PublicationPolicyReceipt()),
        Route('/connect', connect), Route('/privacy', privacy), Route('/feedback', contact), *information_routes,
    ]
