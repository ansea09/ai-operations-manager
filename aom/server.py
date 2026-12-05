"""Website and MCP adapters with explicit local or public ingress profiles.

Public configuration serves only public-profile snapshots and preserves bounded
request handling. Deployment and measured operating acceptance remain separate.
"""
from contextlib import asynccontextmanager
from html import escape
import json
from pathlib import Path
from urllib.parse import quote, urlencode

from . import __version__, release_policy
from .web import (ASSETS, BOOK, CATALOG, MARK_IMAGE, SCENARIOS, about_library, connect_url, edition_page,
                  first_question, home_introduction, icon, layout, search_box)
from .archives import archived_source
from .common import AOMError, sha256_bytes
from .constraints import valid_identifier
from .discovery import kind_label, profile_route, question_routes
from .editorial import EDITORIAL_GUIDANCE
from .library import Library
from .guidance import BOOTSTRAP, ENTRY_FALLBACK, SCENARIO_ENTRY, response_guidance
from .reading import ReadingView, external_url, material_label, unit_url

DESCRIPTIONS = {
    'get_corpus_status': ('Set include_guide=true to receive OM.G05 at that snapshot; finish any startup.next_request. '
                          'Omit the argument for status only. ' + SCENARIO_ENTRY +
                          ' Identify the edition, source revisions and coverage.'),
    'list_publications': 'List publications available for discovery in this edition.',
    'get_table_of_contents': 'Discover compact cards, publication-wide subject and type counts and separate domain profiles. For Software Operations, overview opens a short menu with pinned decision_entries. Subprofiles show a decision question, guide title and pinned read of the full guide. Type case means a worked example. G05 helps prepare a case review. G16 covers administrative cases. Publication contents may offer data.situation_entries for a reader to choose an observation or proposed change and open its pinned section. Supply unit for full metadata. route="OM.G04" returns diagnostic questions; a returned route ID gives conditions and optional reading requests. routes batches 1–8 unique anchored route IDs with individual outcomes, bounded to 128 KiB; split an oversized request. unit, route and routes are mutually exclusive. Keep expected_snapshot. Omitted details are not absent sources or relations; route conditions are not case findings.',
    'search': 'Use query (not q) for an ID, heading or English search (stemmed AND with quorum fallback). Open matching_section.request for an exact hit; compare other_matching_sections for repeated headings. data.total_matches counts materials. For an English or Russian situation, inspect data.situation_suggestions separately: when status is clarify, ask its question if unanswered; check each candidate’s kind and when, and open its pinned request. Also inspect data.question_routes, method_fit.when and method_fit.work_product, and read the complete material before use. situation_entries and browse_questions offer optional pinned reads. Limits: 512 chars, 32 terms (4096 intake). See error.recovery on rejection, data.recovery after no matches, and data.filter_context for profile filters. Type case means worked example. Use detail_level="full" for metadata.',
    'read_pattern': 'Read a pattern by pattern_id at expected_snapshot. For a known case, model, guide or tradeoff, follow the read_section call in error.next_request. Use detail_level="compact" for canonical text with compact metadata and a metadata_request; default full preserves detailed metadata. Omit limit and offset for the full body; otherwise assemble portions using next_offset. Use read_materials for several selected complete units.',
    'read_section': 'Read publication and section at expected_snapshot; optional through selects an inclusive range within one unit. Use detail_level="compact" for canonical text with compact metadata; default full preserves detailed metadata. Omit limit and offset for all selected text; otherwise assemble portions using next_offset. A complete section is not a complete unit. Use read_materials for selected complete units.',
    'read_materials': 'Read 1–16 unique full unit IDs in one publication at expected_snapshot. detail_level defaults to compact; full adds detailed metadata without changing canonical text. max_bytes bounds application JSON (4096–131072; default 32768). Inspect each item status, assemble text portions, and follow the exact next_request until complete. Keep snapshot, units, level and budget unchanged with cursor. Read only needed units; complete delivery is not proof of reading or application.',
    'backlinks': 'Find incoming mentions and authored relations, plus outgoing authored connections. Retain their condition, receiving result and reuse or stop boundary.',
}


def _prefers_event_stream(accept_fields):
    """Only an explicit request for SSE selects the stream. HTML wins a tie."""
    weights = {'text/html': 0.0, 'text/event-stream': 0.0}
    for field in accept_fields:
        for item in field.lower().split(','):
            media, *params = (part.strip() for part in item.split(';'))
            if media not in weights:
                continue
            weight = 1.0
            for param in params:
                key, _, value = param.partition('=')
                if key.strip() == 'q':
                    try:
                        weight = float(value)
                    except ValueError:
                        weight = 0.0
                    break
            if 0 < weight <= 1:
                weights[media] = max(weights[media], weight)
    return weights['text/event-stream'] > weights['text/html']


def _bound_sdk_diagnostics():
    """SDK warning/error formatting may include caller-controlled tool names."""
    import logging
    import mcp
    sdk_root = str(Path(mcp.__file__).resolve().parent) + "/"
    class BoundedDiagnostic(logging.Filter):
        def filter(self, record):
            if self.root_only and not record.pathname.startswith(sdk_root):
                return True
            record.msg = "MCP transport diagnostic"
            record.args = ()
            record.exc_info = None
            record.exc_text = None
            record.stack_info = None
            return True
    for name in [""] + list(logging.Logger.manager.loggerDict):
        if not name or name.startswith(("mcp.server.", "mcp.shared.")):
            logger = logging.getLogger(name)
            if not any(getattr(item, "aom_bounded", False) for item in logger.filters):
                item = BoundedDiagnostic(); item.aom_bounded = True; item.root_only = not name
                logger.addFilter(item)


def _inline_schema(value, document):
    """Make published tool schemas self-contained within their MCP envelope."""
    if isinstance(value, list):
        return [_inline_schema(item, document) for item in value]
    if not isinstance(value, dict):
        return value
    siblings = {key: _inline_schema(item, document) for key, item in value.items() if key != '$ref'}
    if '$ref' not in value:
        return siblings
    reference = value['$ref']
    if not reference.startswith('#/$defs/'):
        raise ValueError('Only local contract definitions can be published.')
    target = document
    for component in reference[2:].split('/'):
        target = target[component.replace('~1', '/').replace('~0', '~')]
    resolved = _inline_schema(target, document)
    return {'allOf': [resolved, siblings]} if siblings else resolved


def make_mcp(library, *, public=False, contact_guidance=''):
    from mcp import MCPError
    from mcp.server.lowlevel import Server
    import mcp.types as types
    from pydantic import ValidationError
    _bound_sdk_diagnostics()
    mode = 'Public methods library.' if public else 'Local methods library.'
    schema = json.loads((Path(__file__).resolve().parents[1] / 'schemas/application-contract.schema.json').read_text())
    definitions = []
    for source_branch in schema['$defs']['request']['oneOf']:
        branch = _inline_schema(source_branch, schema)
        name = branch['properties']['tool']['const']
        description = DESCRIPTIONS[name]
        if name in ('read_section', 'read_pattern', 'read_materials'):
            description += (' When citing a passage, copy citation.url exactly. If absent, give the section ID'
                            ' and edition in plain text. Do not construct a web link from source_path.')
        definitions.append(types.Tool(name=name, description=description + '\n\n' + ENTRY_FALLBACK,
            input_schema=branch['properties']['arguments'],
            annotations=types.ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False)))

    async def list_tools(_ctx, _params):
        return types.ListToolsResult(tools=definitions)

    async def call_tool(_ctx, params):
        # Library validation returns bounded diagnostics rather than reflecting
        # arbitrary caller input in SDK-generated validation errors.
        import anyio
        name, arguments = params.name, params.arguments or {}
        try:
            result = await anyio.to_thread.run_sync(library.call, {'tool': name, 'arguments': arguments})
        except Exception:
            return types.CallToolResult(content=[types.TextContent(type='text', text='Unsupported library operation.')], is_error=True)
        content = [types.TextContent(type='text', text=json.dumps(result, ensure_ascii=False))]
        hint = response_guidance(result)
        if public and result.get('error', {}).get('code') == 'snapshot_mismatch' and name in {'read_section', 'read_pattern'}:
            archived = await anyio.to_thread.run_sync(archived_source, library.store, name, arguments)
            if archived:
                source_hint = ("To verify the citation, open the original source in the cited edition.\n"
                               f"{archived['url']}\nSHA-256 of the complete source file is {archived['content_sha256']}.")
                hint = '\n\n'.join(filter(None, (source_hint, hint)))
        if contact_guidance and name == 'get_corpus_status' and result['status'] == 'ok':
            hint = ' '.join(filter(None, (hint, contact_guidance)))
        if hint:
            content.append(types.TextContent(type='text', text='Client retrieval guidance (not source text): ' + hint))
        if name == 'get_corpus_status' and result['status'] == 'ok':
            content.append(types.TextContent(type='text', text=EDITORIAL_GUIDANCE,
                annotations=types.Annotations(audience=['assistant'])))
        return types.CallToolResult(content=content, structured_content=result, is_error=result['status'] != 'ok')

    async def bounded_errors(ctx, call_next):
        # SDK 2 includes the unknown method name in error.data. Keep protocol
        # codes usable for negotiation without echoing client text on stdio.
        try:
            return await call_next(ctx)
        except MCPError as exc:
            if exc.code == types.METHOD_NOT_FOUND:
                raise MCPError(types.METHOD_NOT_FOUND, 'Method not found') from None
            raise
        except ValidationError:
            raise MCPError(types.INVALID_PARAMS, 'Invalid request parameters') from None

    server = Server('AI Operations Manager', version=__version__, website_url=library.public_origin,
                    icons=[types.Icon(**icon(library.public_origin))],
                    instructions='Use for operational decisions, including what to tell a recipient, whether work is complete, and what to verify before acting. ' + mode + ' No installed skill is required. ' + BOOTSTRAP
                    + (' ' + contact_guidance if contact_guidance else '')
                    + '\n\n' + EDITORIAL_GUIDANCE,
                    on_list_tools=list_tools, on_call_tool=call_tool)
    server.middleware.append(bounded_errors)
    return server


def create_app(store, *, public=None, ready_snapshot=None):
    from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
    from mcp.server.transport_security import TransportSecuritySettings
    from starlette.applications import Starlette
    from starlette.datastructures import Headers, MutableHeaders
    from starlette.requests import Request
    from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
    from starlette.routing import Route
    from starlette.middleware.trustedhost import TrustedHostMiddleware
    import anyio
    from .snapshot import PUBLIC_SCOPE
    from .feedback_routes import FeedbackRoutes, MATERIAL_LABELS
    from .hosting import PublicHosting, PublicBoundary
    if public is not None and not isinstance(public, PublicHosting):
        raise AOMError('invalid_argument', 'Unsupported public hosting configuration.')
    library = Library(Path(store), required_scope=PUBLIC_SCOPE if public is not None else None,
                      worker_limit=public.max_concurrent if public is not None else None,
                      pattern_limit=public.max_pattern_searches if public is not None else None,
                      public_origin=public.origin if public is not None else None)
    health_threads = anyio.CapacityLimiter(1) if public is not None else None
    managed_origins = ('https://operationsmanagement.tools', 'https://ai-operations-manager-e6nn.onrender.com')
    official = public is not None and public.origin in managed_origins
    feedback = FeedbackRoutes.from_environment(official=official)
    mcp = make_mcp(library, public=public is not None, contact_guidance=feedback.guidance(library.public_origin))
    manager = StreamableHTTPSessionManager(mcp, stateless=True, json_response=True,
        security_settings=TransportSecuritySettings(allowed_hosts=list(public.authorities) if public else ['127.0.0.1:*', 'localhost:*', '[::1]:*'],
            allowed_origins=list(public.origins) if public else ['http://127.0.0.1:*', 'http://localhost:*', 'http://[::1]:*']))

    _bound_sdk_diagnostics()

    # This stateless endpoint never issues a session ID to terminate with DELETE.
    mcp_methods = ('GET', 'HEAD', 'POST', 'OPTIONS')
    catalog_path = CATALOG

    class Transport:
        async def __call__(self, scope, receive, send):
            if scope['method'] == 'HEAD':
                # Describe the GET stream without opening it or claiming a fixed length.
                response = Response(media_type='text/event-stream', headers={'Cache-Control': 'no-store'})
                del response.headers['Content-Length']
                await response(scope, receive, send)
                return
            if scope['method'] == 'OPTIONS':
                response = Response(status_code=204, headers={'Allow': ', '.join(mcp_methods)})
                await response(scope, receive, send)
                return
            await manager.handle_request(scope, receive, send)

    @asynccontextmanager
    async def lifespan(app):
        async with manager.run():
            yield

    async def page(title, content, snapshot='unavailable', status=200, *, search_form=None,
                   section='', catalogue='/catalogue', version='', corpus_status=None, scenario=None):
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
        body = layout(title, content, visible_snapshot, public=public is not None, section=section,
                      catalogue=catalogue, search=search_form, version=version, official=official, edition_data=edition_data,
                      contact_label=feedback.contact_label if feedback.enabled else '', scenario=scenario)
        policy = ("default-src 'none'; style-src 'self'; img-src 'self'; "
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
        'mark.svg': 'image/svg+xml',
        'connect.js': 'application/javascript; charset=utf-8',
    }
    in_memory_assets = {}
    for asset_name, media_type in asset_types.items():
        raw_bytes = (ASSETS / asset_name).read_bytes()
        etag = '"' + sha256_bytes(raw_bytes)[:32] + '"'
        in_memory_assets[asset_name] = (raw_bytes, media_type, etag)

    async def asset(request):
        entry = in_memory_assets.get(request.path_params['name'])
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
        inm = request.headers.get('if-none-match', '')
        if inm == '*' or any(tag.strip().removeprefix('W/') == etag for tag in inm.split(',')):
            return Response(status_code=304, headers=headers)
        if request.method == 'HEAD':
            headers['Content-Length'] = str(len(raw_bytes))
            return Response(b'', media_type=media_type, headers=headers)
        return Response(raw_bytes, media_type=media_type, headers=headers)

    async def invoke(tool, args):
        return await anyio.to_thread.run_sync(library.call, {'tool': tool, 'arguments': args})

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

    def filter_form(facets, snapshot, *, query='', kind='', topic='', detail_level='compact', limit=20):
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
        hidden = ('<input type="hidden" name="snapshot" value="' + escape(snapshot, quote=True) +
                  '"><input type="hidden" name="detail_level" value="' + escape(detail_level, quote=True) +
                  '"><input type="hidden" name="limit" value="' + escape(str(limit), quote=True) + '">')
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

    def card_html(card, snapshot, *, level=2, snippet=None, method_fit=None, exact_sections=()):
        uid = card['id']
        parent = unit_url(uid, card['publication'], snapshot)
        heading = anchor(parent, card['title'])
        if exact_sections:
            heading = '<br>'.join(anchor(unit_url(s['id'], card['publication'], snapshot),
                                         s['title'] + (' (' + s['id'] + ')' if len(exact_sections) > 1 else ''))
                                  for s in exact_sections)
        content = ('<article class="material-card" data-unit="' + escape(uid, quote=True) +
                   '"><div class="id">' + escape(uid) + ' · ' + escape(kind_label(card['kind'], plural=False)) +
                   '</div><h' + str(level) + '>' + heading + '</h' + str(level) + '>')
        if exact_sections:
            content += '<p>' + anchor(parent, 'Read the complete material · ' + card['title']) + '</p>'
        if method_fit:
            content += method_fit_html(method_fit, card['publication'], snapshot)
        description = snippet if snippet is not None else card.get('intended_use')
        if description:
            content += '<p>' + escape(description) + '</p>'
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

    def section_navigation(rows, publication, snapshot):
        if not rows:
            return ''
        return '<details><summary>Sections in this material</summary><ul>' + ''.join(
            '<li>' + anchor(unit_url(row['id'], publication, snapshot), row['title']) +
            ' <code>' + escape(row['id']) + '</code></li>' for row in rows) + '</ul></details>'

    async def section_index(ids, publication, snapshot, known=None):
        result = dict(known or {})
        for uid in sorted(set(ids) - set(result)):
            detail = await invoke('get_table_of_contents', {'publication': publication, 'unit': uid,
                                                           'expected_snapshot': snapshot})
            if detail['status'] == 'ok':
                result[uid] = {row['id']: row for row in detail['data']['sections']}
        return result

    def question_links(cards, sections, publication, snapshot, *, linked=()):
        if publication != 'AOM.Library':
            return ''
        links = []
        for route in question_routes():
            sid = route['section']
            uid, _, subsection = sid.partition(':')
            if sid not in linked and uid in cards and (not subsection or sid in sections.get(uid, {})):
                links.append(anchor(unit_url(sid, publication, snapshot), route['label'] + ' (' + sid + ')'))
        return ('<nav class="question-routes" aria-label="Operating questions"><p>' +
                ' · '.join(links) + '</p></nav>') if links else ''

    def situation_choices(data):
        suggestions = data.get('situation_suggestions')
        if not suggestions:
            return ''
        ru = suggestions['language'] == 'ru'
        heading = 'Материалы по ситуации' if ru else 'Materials by situation'
        parts = ['<section class="question-routes" aria-labelledby="situation-choices" lang="' +
                 ('ru' if ru else 'en') + '"><h2 id="situation-choices">' + heading + '</h2>']
        if message := suggestions.get('message'):
            parts.append('<p>' + escape(message) + '</p>')
        if question := suggestions.get('question'):
            parts.append('<p><strong>' + escape(question) + '</strong></p>')
            if not suggestions['candidates']:
                prompt = ('Добавьте ответ к описанию ситуации в поле поиска.'
                          if ru else 'Add your answer to the situation in the search box.')
                parts.append('<p>' + prompt + '</p>')
        if suggestions['candidates']:
            intro = ('Сверьте тип материала и условия применения с вашей ситуацией. Названия и условия приведены на языке оригинала.'
                     if ru else 'Check each material type and condition below before choosing.')
            parts.append('<p>' + intro + '</p><ul lang="en">')
            for item in suggestions['candidates']:
                target = item['request']['arguments']
                url = unit_url(target['section'], target['publication'], target['expected_snapshot'])
                badge = '<span class="kind-label">' + escape(kind_label(item['kind'])) + '</span> '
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
                                              **{k: args[k] for k in ('kind', 'topic', 'detail_level', 'limit') if k in args}})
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

    async def agent_guide(request):
        origin = site_origin(request)
        return PlainTextResponse(
            '# AI Operations Manager\n\n'
            '> A read-only English library of operations management methods.\n\n'
            '## Connect\n\n'
            f'- [MCP endpoint]({origin}/mcp): Connect with Streamable HTTP and no authentication.\n'
            f'- [Setup guide]({origin}/connect): Instructions for configuring an MCP client.\n'
            + (f'- [{feedback.contact_label}]({origin}/feedback): See available contact options.\n' if feedback.enabled else '')
            + '\nCall `get_corpus_status` with no arguments to verify the connection.\n\n' + BOOTSTRAP + '\n')

    async def ai_catalog(request):
        origin = site_origin(request)
        card = {
            '$schema': 'https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json',
            'name': 'tools.operationsmanagement/ai-operations-manager',
            'title': 'AI Operations Manager', 'version': __version__,
            'description': 'Read-only English library of operations management methods.',
            'icons': [icon(origin)],
            'remotes': [{'type': 'streamable-http', 'url': origin + '/mcp'}],
        }
        return JSONResponse({'specVersion': '0.9', 'entries': [{
            'identifier': origin + '/mcp', 'type': 'application/mcp-server-card+json', 'data': card,
        }]}, media_type='application/ai-catalog+json')

    def preferred_publication(publications):
        return next((row for row in publications if row['id'] == 'AOM.Library'), publications[0])

    async def catalogue_entry(request):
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
                return await page('Edition changed', '<p>This edition is no longer current. ' +
                                  anchor('/software-operations', 'Open current Software Operations') + '</p>',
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
        content = ('<nav aria-label="Reading location">' + anchor('/', 'Library') + ' / Software Operations</nav>'
                   '<h1>Software Operations</h1><h2>What do you need to decide?</h2>'
                   '<p>Choose a question about software delivery, a product or an IT service. '
                   'If a customer commitment and a wider product investment are both at stake, '
                   'prepare a separate recommendation for each owner. Count shared work once.</p>')
        for kind, heading in [('guide', 'Software guides'), ('pattern', 'Shared AOM methods')]:
            entries = [entry for entry in data['decision_entries'] if entry['kind'] == kind]
            if entries:
                content += '<section><h2>' + heading + '</h2><div class="profiles">'
                for entry in entries:
                    target = entry['request']['arguments']['section']
                    content += ('<article><h3>' + anchor(unit_url(target, publication, snapshot), entry['label']) +
                                '</h3><p>' + escape(entry['result']) + '</p></article>')
                content += '</div></section>'
        content += ('<p>Stop when the recipient can act. Read any method you apply in full.</p>' +
                    anchor(source, 'Open the decision overview in this edition') +
                    '<h2>Complete guides</h2>' + full_profile_link(profile, snapshot) +
                    search_suggestions(profile.get('subprofiles', ()), snapshot) +
                    '<p>' + anchor(catalogue, 'Browse all AOM materials') + '</p>')
        return await page('Software Operations', content, snapshot, catalogue=catalogue)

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
        if request.url.path == '/introduction':
            sections = await section_index(set(cards) & {'OM.G04', 'OM.G05'}, publication, snapshot)
            reading_urls = {sid: unit_url(sid, publication, snapshot)
                            for guide_sections in sections.values() for sid in guide_sections}
            if 'OM.C02' in cards:
                reading_urls['OM.C02'] = unit_url('OM.C02', publication, snapshot)
            content = home_introduction(url, reading_urls, show_book='OM.G04' in cards)
            return await page('What is AI Operations Manager?', content, snapshot, section='introduction',
                              catalogue=url, version=selected.get('version', ''), search_form='')
        routes = await section_index(set(cards) & {'OM.G04', 'OM.G09'}, publication, snapshot)
        entries = [('OM.G06', 'Understand the operating manager’s work', 'See how work, commitments and resources fit together.'),
                   ('OM.G04', 'Start with an operating question', 'Choose a method by the result you need next.'),
                   ('OM.G07', 'Find a concept or distinction', 'Clarify a term when its meaning changes a decision.')]
        facets = catalogue['data'].get('facets', {})
        content = ('<div class="hero"><div class="hero-copy"><div class="kicker">' + escape(publication) + '</div>'
                   '<h1>Operations methods <em>library</em></h1>'
                   '<p class="lead">Unsure where to start? Describe the problem in your own words. '
                   'Pick one occasion. What happened, and what did it change for the person who needed the result? '
                   'You can also start with a change someone has proposed.</p>'
                   + situation_navigation(catalogue['data'], snapshot) + '</div>'
                   + (BOOK if 'OM.G04' in cards else '') + '</div>' + filter_form(facets, snapshot) +
                   '<a class="intro-card" href="/introduction"><strong>What is AI Operations Manager?</strong>'
                   '<span>Learn what the library is for and how to use it on this website or with your AI assistant.</span></a>'
                   '<section class="home-section"><div class="section-heading"><h2>Start with your work</h2>' +
                   anchor(url, f'All {len(cards)} materials') + '</div><div class="entries">')
        for uid, label, description in entries:
            if uid in cards:
                content += ('<article><span class="id">' + escape(uid) + '</span><h3>' +
                            anchor(unit_url(uid, publication, snapshot), label) + '</h3><p>' +
                            escape(description) + '</p></article>')
        resources = [('OM.G05', 'Use the library with an assistant'), ('OM.G08', 'Read the sources and attribution')]
        extras = [anchor(unit_url(uid, publication, snapshot), label) for uid, label in resources if uid in cards]
        content += '</div><div class="aux-links">' + ''.join(extras) + '</div></section>'
        profile_ids = {profile['request']['arguments']['section'] for profile in catalogue['data']['profiles']}
        if profile_ids:
            content += '<section class="home-section"><h2>Operating profiles</h2><div class="profiles">'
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
        content += ('<aside class="agent-strip"><h2>Use the library with your assistant</h2>'
                    '<a href="/connect">Connect MCP</a></aside>' +
                    question_links(cards, routes, publication, snapshot, linked=profile_ids) +
                    '<details><summary>Explore by operating topic</summary><ul class="topics">')
        for row in facets.get('topics', []):
            content += '<li>' + anchor(contents_url(publication, snapshot, topic=row['value']),
                                      topic_name(row['value']) + ' (' + str(row['count']) + ')') + '</li>'
        content += '</ul></details><details><summary>Publications</summary><ul>' + ''.join(
            '<li>' + anchor(contents_url(row['id'], snapshot), row['title']) + '</li>' for row in publications) + '</ul>'
        content += '</details><p class="hint"><a href="/llms.txt">Connection details for agents</a></p>'
        return await page('AI Operations Manager', content, snapshot, section='home', catalogue=url,
                    version=selected.get('version', ''), search_form='')

    async def contents(request: Request):
        pub = request.path_params['publication']
        result = await invoke('get_table_of_contents', {'publication': pub, 'expected_snapshot': request.query_params.get('snapshot', '')})
        if result['status'] != 'ok': return await error(result)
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
        content = ('<div class="kicker">' + escape(pub) + '</div><h1>Catalogue</h1>' +
                   filter_form(facets, snapshot, kind=kind, topic=topic))
        if not rows and kind and topic:
            content += empty_intersection(data['sections'], pub, snapshot, kind, topic)
        if kind == 'case' or topic == 'case-transaction':
            content += await case_choices(data, snapshot)
        content += situation_navigation(data, snapshot) + profile_entry(data['profiles'], snapshot)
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
        if rows or not (kind and topic):
            content += ('<div class="section-heading"><h2>' + str(len(rows)) +
                    (' material' if len(rows) == 1 else ' materials') + (' · ' + escape(topic_name(topic)) if topic else '') +
                    '</h2>' + ('<span class="id">A–Z by title</span>' if len(rows) > 1 else '') + '</div>')
        ordered = [card_html(row, snapshot, level=3) for row in sorted(rows, key=lambda row: (row['title'].casefold(), row['id']))]
        content += ''.join(ordered[:8])
        if len(ordered) > 8:
            content += '<details class="more"><summary>Show more materials</summary>' + ''.join(ordered[8:]) + '</details>'
        return await page('Catalogue', content, snapshot, section='catalogue', catalogue=contents_url(pub, snapshot), search_form='')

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
        return note + '<p>' + anchor(unit_url(section, publication, snapshot, through=through), label) + '</p>'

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
        content = ('<h1>Edition changed</h1><p>This citation refers to snapshot <code>'
                   + escape(args['expected_snapshot']) + '</code>.</p>' + historical + current)
        return await page('Edition changed', content, snapshot, status=409)

    def material_references(request, card, args, snapshot, shareable):
        section, publication, through = args['section'], card['publication'], args.get('through')
        origin = public.origin if public else site_origin(request)
        content = '<div class="material-references">'
        if shareable:
            current = origin + unit_url(section, publication, through=through)
            content += ('<details id="share-material"><summary>Share current material</summary>'
                        '<p>Copy this link to share the current version.</p>' +
                        anchor(current, current) + '</details>')
        pinned = origin + unit_url(section, publication, snapshot, through=through)
        selection = section + (' through ' + through if through else '')
        citation = f"{card['title']} ({selection}), version {card['unit_version']}. {publication}."
        return (content + '<details id="cite-edition"><summary>Cite this edition</summary><p>' +
                escape(citation) + ' ' + anchor(pinned, pinned) + '</p></details></div>')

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
                return await invoke('read_section', {**args, 'expected_snapshot': snapshot})
            for publication in result['data']['publications']:
                read = await invoke('read_section', {**args, 'publication': publication['id'],
                                                     'expected_snapshot': snapshot})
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
            result = await invoke('read_section', args)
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
            result = await invoke('read_section', args)
            if result['status'] != 'ok': return await error(result)
            data, snapshot = result['data'], result['snapshot']
            card = data['unit']
        selected = args['section'] != card['id'] or 'through' in args
        whole_url = unit_url(card['id'], args['publication'], snapshot)
        catalogue_url = contents_url(args['publication'], snapshot) if navigation_available else ''
        breadcrumb = anchor('/', 'Library')
        if catalogue_url:
            breadcrumb += ' / ' + anchor(catalogue_url, 'Browse the catalogue')
            if card['id'] in ('OM.G09', 'OM.G13', 'OM.G14'):
                for profile in catalogue['data']['profiles']:
                    if profile['id'] == 'software-operations' and profile.get('overview'):
                        breadcrumb += ' / ' + anchor(profile_url(profile, snapshot), 'Software Operations')
        content = ('<nav class="breadcrumb" aria-label="Reading location">' + breadcrumb + ' / ' +
                   escape(card['id']) + '</nav><div class="reader"><aside class="local-nav" aria-label="Material navigation">')
        if selected:
            content += '<span class="id">' + escape(card['title']) + '</span>' + anchor(whole_url, 'Read the complete material')
        cards, sections = {}, {}
        routes = ''
        if navigation_available:
            cards = {row['id']: row for row in catalogue['data']['sections']}
            sections[card['id']] = {row['id']: row for row in toc['data']['sections']}
            view = ReadingView(card, catalogue['data']['sections'], snapshot, sections)
            requested = view.linked_section_units(data['text']) | (set(cards) & {'OM.G04', 'OM.G08', 'OM.G09'})
            sections = await section_index(requested, args['publication'], snapshot, sections)
            view.sections = sections
            routes = question_links(cards, sections, args['publication'], snapshot)
            content += section_navigation(toc['data']['sections'], args['publication'], snapshot)
        else:
            view = ReadingView(card, [], snapshot)
        title = sections.get(card['id'], {}).get(args['section'], {}).get('title', card['title'])
        content += ('</aside><article class="reader-main"><div class="kicker">' + escape(kind_label(card['kind'], plural=False)) +
                    (' · Selected section' if selected else '') + '</div><h1>' + escape(title) +
                    '</h1><p class="meta">')
        if selected:
            content += '<strong>Selected section:</strong> '
        content += '<code>' + escape(args['section']) + '</code>'
        if 'through' in args:
            content += ' through <code>' + escape(args['through']) + '</code>'
        content += ' · Edition <code>' + escape(snapshot[:12]) + '</code></p>'
        content += material_references(request, card, args, snapshot, navigation_available)
        if selected:
            content += '<p class="hint">' + escape(data['reading_context']['notice']) + '</p>'
        scenario = None
        if (navigation_available and args['publication'] == 'AOM.Library' and card['id'] == 'OM.G05'
                and 'through' not in args):
            key = args['section'].partition(':')[2]
            if key in SCENARIOS:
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
        content += routes + relationships(card, snapshot, cards) + sources(card, snapshot, sections)
        content += '<p class="meta">Content SHA-256: <code>' + escape(data['content_sha256']) + '</code></p></article></div>'
        return await page(title, content, snapshot, catalogue=catalogue_url, scenario=scenario,
                    search_form=filter_form(catalogue['data'].get('facets', {}), snapshot) if navigation_available else '')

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
        for name in ('kind', 'topic'):
            if request.query_params.get(name):
                args[name] = request.query_params[name]
        if request.query_params.get('snapshot'):
            args['expected_snapshot'] = request.query_params['snapshot']
        result = await invoke('search', args)
        rejected = (result['status'] == 'error' and
                    result['error'].get('details', {}).get('reason') == 'query_limit_exceeded' and
                    'recovery' in result['error'])
        if result['status'] != 'ok' and not rejected: return await error(result)
        snapshot = result['snapshot']
        def _search_chrome():
            pubs = library.call({'tool': 'list_publications', 'arguments': {'expected_snapshot': snapshot}})
            if pubs['status'] != 'ok':
                return pubs, None, None, None
            pub_id = next((row['id'] for row in pubs['data']['publications'] if row['id'] == 'AOM.Library'),
                          pubs['data']['publications'][0]['id'])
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
        ru = suggestion.get('language') == 'ru'
        selected = suggestion.get('status') in ('suggested', 'clarify')
        if rejected:
            limits, received = data['details']['limits'], data['details']['received']
            content = ('<h1>Search was not run</h1><p>' + escape(data['message']) + '</p><p>' +
                       'Search allows at most ' + escape(str(limits['max_characters'])) + ' characters and ' +
                       escape(str(limits['max_terms'])) + ' terms. This query contains ' +
                       escape(str(received['characters'])) + ' characters and ' + escape(str(received['terms'])) +
                       ' terms. Choose a shorter query or one of the available routes below.</p>')
        else:
            count = data['total_matches']
            heading = '<h1 lang="ru">Результаты поиска</h1>' if ru else '<h1>Search results</h1>'
            if ru:
                summary = (f'По всем словам запроса с учётом фильтров найдено материалов — {count}.'
                           if count else 'Совпадений по всем словам запроса с учётом фильтров нет.')
            elif count:
                noun = 'material' if count == 1 else 'materials'
                summary = f'{count} matching {noun} for these words and filters.'
            else:
                summary = 'No material matched all the search words and filters.'
            content = heading + situation_choices(data)
            content += ('<p lang="ru">' if ru else '<p>') + summary + '</p>'
        questions = search_work_questions(data, snapshot)
        if suggestion and questions:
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
            label = ('<summary lang="ru">Другие способы поиска в библиотеке</summary>'
                     if ru else '<summary>Other ways to search the library</summary>')
            navigation = '<details>' + label + navigation + '</details>'
        content += navigation
        for row in data.get('results', []):
            matching = row.get('matching_section')
            exact = ([matching, *row.get('other_matching_sections', [])]
                     if matching and 'request' in matching else [])
            content += card_html(row['unit'], snapshot, snippet=row['snippet'],
                                 method_fit=row.get('method_fit'), exact_sections=exact)
            if matching and not exact:
                content += '<p>' + anchor(unit_url(matching.get('section', matching.get('id', '')), row['citation']['publication'], snapshot), 'Read the matching section') + '</p>'
        if exact_first:
            content += search_recovery(data, snapshot)
        if not rejected and not selected and not data['results']:
            content += ('<p>No materials matched these literal words and filters. This does not establish '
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
            parameters.update({name: args[name] for name in ('kind', 'topic') if name in args})
            content += anchor('/search?' + urlencode(parameters), 'Next page')
        return await page('Search', content, snapshot, status=400 if rejected else 200, search_form='',
                    catalogue=contents_url(publication, snapshot), section='catalogue',
                    corpus_status=search_corpus_status)

    async def connect(request):
        selected = request.query_params.getlist('scenario')
        if selected and (len(selected) != 1 or selected[0] not in SCENARIOS):
            return await page('Choose a task', '<h1>Choose a task</h1><p>This link does not select a single '
                              'available task. <a href="/connect">Open the connection guide</a>.</p>', status=400)
        result = await invoke('get_corpus_status', {})
        if result['status'] != 'ok': return await error(result)
        origin = site_origin(request)
        health_origins = managed_origins if origin in managed_origins else (origin,)
        health_urls = ' and '.join(host + '/healthz' for host in health_origins)
        codex_prompt = (
            f'Connect to AI Operations Manager at {origin}/mcp using Streamable HTTP without credentials. '
            'Use the existing connector if there is one. If the client needs a site address to '
            f'discover the MCP endpoint, use {origin}/.\n\n'
            'Call get_corpus_status with no arguments. Show the status, snapshot and unit counts from the tool response.\n\n'
            'If discovery, connection or the tool call times out, use this same environment to send '
            f'an HTTP GET to {health_urls}. For each URL, report the HTTP status or exact network error '
            'and the time with time zone. If the environment blocks a request, report the restriction.'
        )
        claude_prompt = (
            f'Use the AI Operations Manager connector for {origin}/mcp. If it is unavailable in this chat, '
            'show me how to add or enable it using this server address and No sign-in.\n\n'
            'Once connected, call get_corpus_status with no arguments. Show the status, snapshot, '
            'and available and required unit counts from the tool response.\n\n'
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
            synced project files. To switch back after testing, remove AI Operations Manager and
            add the original connector again.</p>
            <ol>
              <li>Sign in to Claude and open <a href="https://claude.ai/plugins">Plugins</a>.
              Choose <strong>Add</strong>, then <strong>Add custom connector</strong>.</li>
              <li>Enter <strong>AI Operations Manager</strong> as the name. Paste
              <code>{escape(origin)}/mcp</code> into <strong>MCP server URL</strong>.
              Select <strong>Continue</strong>.</li>
              <li>Under <strong>Authentication</strong>, select <strong>No sign-in</strong>.
              Claude may already have selected it and marked it <strong>Detected</strong>.
              Leave <strong>Request headers</strong> empty and select <strong>Add</strong>.
              The connector should show <strong>Connected</strong> and list
              <code>get_corpus_status</code> under <strong>Read-only tools</strong>.</li>
              <li>Open a new Claude chat and paste this prompt.
              <pre>{escape(claude_prompt)}</pre>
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
        guide = await section_index(available & {'OM.G05'}, 'AOM.Library', snapshot)
        choices = [key for key in SCENARIOS if 'OM.G05:' + key in guide.get('OM.G05', {})]
        if selected and selected[0] not in choices:
            return await page('Task unavailable', '<h1>This task is unavailable in the current edition</h1>'
                              '<p><a href="/connect">Open the connection guide</a>.</p>', snapshot, status=404)
        scenario = selected[0] if selected else next(iter(choices), None)
        return await page('Connect to AI Operations Manager',
            '<section class="connect"><nav class="breadcrumb" aria-label="Connection location"><a href="/">Library</a> / Connect MCP</nav>'
            '<div class="kicker">Model Context Protocol</div><h1>Connect your MCP client</h1>'
            '<p class="lead">Use these same methods in your assistant. Add the server address to your client and choose Streamable HTTP.</p>'
            '<div class="server-card">' + MARK_IMAGE + '<div><h2>AI Operations Manager</h2><small>Read-only</small></div></div>'
            '<label for="server-address">Server address</label><div class="copy-row"><input id="server-address" readonly value="' +
            escape(origin + '/mcp', quote=True) + '"><button class="button secondary" id="copy-address" type="button" hidden>Copy address</button></div>'
            '<div id="copy-status" class="copy-status" role="status"></div>'
            '<p>Authentication: none. The eight tools only read this English methods library. '
            'Your client sends tool arguments, including search terms, to this service. '
            'Do not send client records, personal data or secrets.</p>'
            '<nav class="aux-links" aria-label="Client instructions">' + guide_link +
            '<a href="#codex">Connect from Codex</a>' + ('<a href="#claude">Connect from claude.ai</a>' if public else '') +
            '<a href="#first-question">Try a working question</a></nav>' +
            first_question(scenario, choices, example_link) +
            '<h2 id="codex">Connect from Codex</h2>'
            '<p>Paste this prompt into the Codex chat where you want to use the library.</p>'
            '<pre>' + escape(codex_prompt) + '</pre>' + claude_guide +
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
            'For project commitments or acceptance, open the available Project Organizations subprofile. For product '
            'investment or Product Operations, open Product Organizations. Use both when separate decisions are due; '
            'a shared software service question can stay in the main profile. '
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
            'For operating-question routes, read the <a href="https://github.com/ansea09/ai-operations-manager/blob/main/corpus/en/overview/compose-patterns-through-receiving-results.md">published G04 guide</a>; a local subset may not include it.</p>'
            '<h2 id="fpf-tools">Using FPF Tools alongside AOM</h2>'
            '<p>AI Operations Manager works on its own. To help you put an operating problem into words, compare '
            'a method with its source or apply a method from another discipline, you can '
            '<a href="https://fpf.tools/connect">connect FPF Tools</a> to the same assistant. '
            'If both are already available in this chat, your assistant can use them together. '
            'For a single source check, you can also open the cited method directly.</p>'
            '<p>The server uses no model API key. Your client model and this hosting service have separate costs.</p></section>',
            snapshot, section='connect', corpus_status=result, scenario=scenario if selected else None)

    # The operator notice is a trusted HTML fragment in the reviewed source package.
    # Load it once, independently of the active corpus or its serving disposition.
    if official:
        privacy_text = (Path(__file__).resolve().parents[1] / 'docs/privacy.md').read_text(encoding='utf-8')
    else:
        privacy_text = (
            '<h1>Request privacy</h1><p>Browser searches put the query in the URL. MCP clients send tool arguments '
            'to this instance. Use general terms and keep private records and secrets in your own environment.</p>'
            '<p>The application processes requests in memory, disables access logs and keeps aggregate rate counters. '
            'Your client and hosting provider have their own data practices. Ask the operator of this instance '
            'about hosting, log retention and confidential contact.</p>')

    async def privacy(request):
        return await page('Request privacy', privacy_text, snapshot=None)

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
                          search_form='', section='feedback')

    async def about(request):
        return await page('About, provenance & feedback', about_library(feedback.contact_label if feedback.enabled else ''), snapshot=None, search_form='')

    async def editions(request):
        result = await invoke('get_corpus_status', {})
        if result['status'] != 'ok':
            return await error(result)
        return await page('Source editions & update status', edition_page(result), result['snapshot'],
                    corpus_status=result, search_form='')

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
    app = Starlette(routes=[Route('/', home), Route('/introduction', home), Route('/catalogue', catalogue_entry), Route('/assets/{name}', asset),
        Route('/llms.txt', agent_guide), Route(catalog_path, ai_catalog),
        Route('/publication/{publication}', contents), Route('/unit/{unit}', unit),
        Route('/software-operations', software_operations),
        Route('/search', search), Route('/status', status), Route('/healthz', health),
        Route('/ops/publication-policy', PublicationPolicyReceipt()),
        Route('/connect', connect), Route('/privacy', privacy), Route('/feedback', contact), *information_routes,
        Route('/mcp', Transport(), methods=mcp_methods)], lifespan=lifespan)
    app.state.library = library

    class LocalBoundary:
        def __init__(self, inner):
            self.inner = inner
            self.pattern_searches = 0
        async def __call__(self, scope, receive, send):
            if scope['type'] == 'http':
                path, method = scope['path'], scope['method']
                if path == '/' and method in ('GET', 'HEAD'):
                    downstream_send = send
                    async def send_variant(message):
                        if message['type'] == 'http.response.start':
                            response_headers = MutableHeaders(scope=message)
                            response_headers.add_vary_header('Accept')
                            response_headers.append('Link', f'<{catalog_path}>; rel="ai-catalog"')
                        await downstream_send(message)
                    send = send_variant
                    if _prefers_event_stream(Headers(scope=scope).getlist('accept')):
                        # The SDK reads the first Accept field. Pass the negotiated format.
                        fields = [(k, v) for k, v in scope['headers'] if k.lower() != b'accept']
                        scope = dict(scope, headers=fields + [(b'accept', b'text/event-stream')])
                        path = '/mcp'
                elif path == '/' or path == '/mcp/':
                    path = '/mcp'
                # Internal dispatch keeps the original method and body, including
                # the same JSON-RPC validation and limits as a direct /mcp request.
                if path != scope['path']:
                    scope = dict(scope, path='/mcp', raw_path=b'/mcp')
                from urllib.parse import urlsplit
                headers = dict(scope.get('headers', []))
                origin = headers.get(b'origin')
                if origin and public is None:
                    try:
                        parsed = urlsplit(origin.decode('ascii'))
                        valid = parsed.scheme == 'http' and parsed.hostname in {'localhost', '127.0.0.1', '::1'}
                    except (UnicodeError, ValueError): valid = False
                    if not valid:
                        await PlainTextResponse('Origin is not allowed.', status_code=403)(scope, receive, send); return
                # Limit request bytes before handing a body to the SDK. Never log them.
                parts = []; size = 0
                while True:
                    message = await receive()
                    if message['type'] != 'http.request':
                        return
                    size += len(message.get('body', b''))
                    if size > 65536:
                        await PlainTextResponse('Request exceeds the local limit.', status_code=413)(scope, receive, send); return
                    parts.append(message.get('body', b''))
                    if not message.get('more_body', False): break
                body = b''.join(parts)
                search_args = None
                if path == '/search' and method in ('GET', 'HEAD') and public is not None:
                    params = Request(scope).query_params
                    search_args = {'query': params.get('q'), 'cursor': params.get('cursor')}
                if path == '/mcp' and method == 'POST':
                    # Validate the SDK envelope before its parser can log raw
                    # Pydantic failures or reflect private arguments in errors.
                    import mcp.types as types
                    correlation = None
                    try:
                        value = json.loads(body)
                        if isinstance(value, dict):
                            candidate = value.get('id')
                            if type(candidate) is int or (type(candidate) is str and len(candidate) <= 128):
                                correlation = candidate
                        envelope = types.jsonrpc_message_adapter.validate_python(value, by_name=False)
                        if isinstance(envelope, types.JSONRPCRequest):
                            call = types.client_request_adapter.validate_python(value, by_name=False)
                            if isinstance(call, types.CallToolRequest) and call.params.name == 'search':
                                search_args = call.params.arguments
                        elif isinstance(envelope, types.JSONRPCNotification):
                            types.client_notification_adapter.validate_python(value, by_name=False)
                        else:
                            raise ValueError('Unsolicited response')
                    except (ValueError, TypeError, UnicodeError):
                        await JSONResponse({'jsonrpc': '2.0', 'id': correlation, 'error': {
                            'code': -32600, 'message': 'Invalid or unsupported MCP request.'}}, status_code=400)(scope, receive, send)
                        return
                first = True
                async def replay():
                    nonlocal first
                    if first:
                        first = False
                        return {'type': 'http.request', 'body': b''.join(parts), 'more_body': False}
                    return await receive()
                # The shared ingress bounds body reception. Claim a search place only
                # after route normalization and envelope validation, before any worker.
                pattern = public is not None and search_args is not None and library.is_situation_search(search_args)
                if pattern:
                    if self.pattern_searches >= public.max_pattern_searches:
                        await PlainTextResponse(
                            'Pattern search is busy. Retry in one second or look up an exact ID or title.',
                            status_code=503, headers={'Retry-After': '1', 'Cache-Control': 'no-store'}
                        )(scope, receive, send)
                        return
                    self.pattern_searches += 1
                try:
                    await self.inner(scope, replay, send)
                finally:
                    if pattern:
                        self.pattern_searches -= 1
            else:
                await self.inner(scope, receive, send)
    hosts = list(public.hostnames) if public else ['localhost', '127.0.0.1', '[::1]']
    wrapped = LocalBoundary(TrustedHostMiddleware(app, allowed_hosts=hosts))
    if public is not None:
        wrapped = PublicBoundary(wrapped, public)
    wrapped.state = app.state
    wrapped.router = app.router
    return wrapped


def run_http(store, port=8080, *, public_origin=None, additional_origins=(), bind='127.0.0.1', ready_snapshot=None):
    import uvicorn
    if type(port) is not int or not 1 <= port <= 65535:
        raise AOMError('invalid_argument', 'Port is outside the local listening range.')
    from .hosting import PublicHosting
    if bind not in {'127.0.0.1', '0.0.0.0'} or (bind != '127.0.0.1' and public_origin is None):
        raise AOMError('invalid_argument', 'A non-loopback bind requires the explicit public profile.')
    if public_origin is None and additional_origins:
        raise AOMError('invalid_argument', 'Additional origins require the explicit public profile.')
    public = PublicHosting(public_origin, additional_origins=additional_origins) if public_origin is not None else None
    uvicorn.run(create_app(store, public=public, ready_snapshot=ready_snapshot), host=bind, port=port, access_log=False,
                log_level='warning', proxy_headers=False, server_header=False, workers=1,
                limit_concurrency=48 if public else None, timeout_keep_alive=5,
                h11_max_incomplete_event_size=16384)


async def run_stdio(store):
    from mcp.server.stdio import stdio_server
    server = make_mcp(Library(Path(store)))
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())
