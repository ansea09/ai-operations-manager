"""MCP tool adapter and stdio runner without web or Markdown-rendering dependencies."""
import json
from pathlib import Path

from . import __version__
from .archives import archived_source
from .branding import MCP_DISPLAY_NAME, icons
from .common import AOMError, response_json
from .editorial import EDITORIAL_GUIDANCE, EDITORIAL_GUIDANCE_BRIEF
from .guidance import BOOTSTRAP, ENTRY_FALLBACK, RELATED_METHOD_PROJECTION, SCENARIO_ENTRY, response_guidance
from .library import Library
from .scenarios import VALID_PROMPT_MODES

MAX_INITIALIZE_INSTRUCTIONS_BYTES = 4096

TOOL_TITLES = {
    'get_corpus_status': 'Get Handbook Edition & Status',
    'list_publications': 'List Available Publications',
    'get_table_of_contents': 'Browse Table of Contents & Routes',
    'search': 'Search Operations Methods & Situations',
    'read_pattern': 'Read Action Pattern',
    'read_section': 'Read Handbook Section or Unit',
    'read_materials': 'Batch Read Complete Materials',
    'backlinks': 'Find Method Relations & Backlinks',
}

DESCRIPTIONS = {
    'get_corpus_status': ('Set include_guide=true to receive OM.G05 at that snapshot; finish any startup.next_request. '
                          'Omit the argument for status only. ' + SCENARIO_ENTRY +
                          ' Identify the edition, source revisions and coverage.'),
    'list_publications': 'List publications available for discovery in this edition.',
    'get_table_of_contents': 'Discover compact cards, publication-wide subject and type counts and separate domain profiles. For Software Operations, overview opens a short menu with pinned decision_entries. Subprofiles show a decision question, guide title and pinned read of the full guide. Type case means a worked example. G05 helps prepare a case review. G16 covers administrative cases. Publication contents may offer data.situation_entries for a reader to choose an observation or proposed change and open its pinned section, and data.scenarios for admitted scenarios with pinned requests. Supply unit for full metadata and pinned read_section requests for its sections. route="OM.G04" returns diagnostic questions; a returned route ID gives conditions and optional reading requests. routes batches 1–8 unique anchored route IDs with individual outcomes, bounded to 128 KiB; split an oversized request. unit, route and routes are mutually exclusive. Keep expected_snapshot. Omitted details are not absent sources or relations; route conditions are not case findings.',
    'search': 'Use query (not q) for an ID, heading or English search (stemmed AND with quorum fallback); optional publication filters one publication. Open matching_section.request for an exact hit; compare other_matching_sections for repeated headings. data.total_matches counts materials. For an English or Russian situation, inspect data.situation_suggestions separately: when status is clarify, ask its question if unanswered; check each candidate’s kind and when, and open its pinned request. Also inspect data.question_routes, method_fit.when and method_fit.work_product, and read the complete material before use. situation_entries and browse_questions offer optional pinned reads. Limits: 512 chars, 32 terms (4096 intake). Send only general operational terms without personal data or internal records. See error.recovery on rejection, data.recovery after no matches, and data.filter_context for profile filters. Type case means worked example. Use detail_level="full" for metadata.',
    'read_pattern': 'Read a pattern by pattern_id at expected_snapshot (pattern IDs only, e.g. OM.P12; for guide/model/case/tradeoff IDs or ID:section subsections, call read_section directly or follow error.next_request). detail_level defaults to compact (canonical text, compact metadata, metadata_request); pass detail_level="full" for detailed metadata. Omit limit and offset for the full body; otherwise assemble portions using next_offset. Use read_materials for several selected complete units.',
    'read_section': 'Read publication and section at expected_snapshot; optional through selects an inclusive range within one unit. detail_level defaults to compact (canonical text, compact metadata, metadata_request); pass detail_level="full" for detailed metadata. Omit limit and offset for all selected text; otherwise assemble portions using next_offset. A complete section is not a complete unit. Use read_materials for selected complete units.',
    'read_materials': 'Read 1–16 unique full unit IDs in one publication at expected_snapshot. detail_level defaults to compact; full adds detailed metadata without changing canonical text. max_bytes bounds application JSON (4096–131072; default 32768). Inspect each item status, assemble text portions, and follow the exact next_request until complete. Keep snapshot, units, level and budget unchanged with cursor. Read only needed units; complete delivery is not proof of reading or application.',
    'backlinks': 'Find incoming mentions and authored relations, plus outgoing authored connections. Retain their condition, receiving result and reuse or stop boundary.',
}

DESCRIPTIONS['get_table_of_contents'] += (
    ' A unit response can include data.related_methods. ' + RELATED_METHOD_PROJECTION
)

for _reader in ('read_pattern', 'read_section', 'read_materials'):
    DESCRIPTIONS[_reader] += (
        ' Use related_methods only when the authored condition or linked context applies. '
        'The unit table of contents offers these requests when the read budget leaves insufficient room.')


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
        definitions.append(types.Tool(name=name, title=TOOL_TITLES[name], description=description + '\n\n' + ENTRY_FALLBACK,
            input_schema=branch['properties']['arguments'],
            annotations=types.ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False)))

    async def list_tools(_ctx, _params):
        return types.ListToolsResult(tools=definitions)

    async def list_prompts(_ctx, _params):
        import anyio
        try:
            listing = await anyio.to_thread.run_sync(library.list_prompts)
        except AOMError:
            raise MCPError(types.INTERNAL_ERROR, 'The public library is unavailable.') from None
        except Exception:
            raise MCPError(types.INTERNAL_ERROR, 'The public library is unavailable.') from None
        prompts = [
            types.Prompt(
                name=item['name'],
                title=item['title'],
                description=item['description'],
                arguments=[types.PromptArgument(**arg) for arg in item['arguments']],
            )
            for item in listing['prompts']
        ]
        return types.ListPromptsResult(prompts=prompts)

    async def get_prompt(_ctx, params):
        import anyio
        arguments = params.arguments
        if arguments is not None:
            if type(arguments) is not dict or set(arguments) - {'mode'}:
                raise MCPError(types.INVALID_PARAMS, 'Invalid request parameters')
            if 'mode' in arguments:
                mode_value = arguments['mode']
                if type(mode_value) is not str or mode_value not in VALID_PROMPT_MODES:
                    raise MCPError(types.INVALID_PARAMS, 'Invalid request parameters')
        try:
            rendered = await anyio.to_thread.run_sync(library.get_prompt, params.name, arguments)
        except AOMError as exc:
            if exc.code in {'invalid_argument', 'not_found'}:
                raise MCPError(types.INVALID_PARAMS, 'Invalid request parameters') from None
            raise MCPError(types.INTERNAL_ERROR, 'The public library is unavailable.') from None
        except Exception:
            raise MCPError(types.INTERNAL_ERROR, 'The public library is unavailable.') from None
        return types.GetPromptResult(
            description=rendered['description'],
            messages=[
                types.PromptMessage(
                    role='user',
                    content=types.TextContent(type='text', text=rendered['text']),
                )
            ],
        )

    async def call_tool(_ctx, params):
        # Library validation returns bounded diagnostics rather than reflecting
        # arbitrary caller input in SDK-generated validation errors.
        import anyio
        name, arguments = params.name, params.arguments or {}
        try:
            result = await anyio.to_thread.run_sync(library.call, {'tool': name, 'arguments': arguments})
        except Exception:
            error_envelope = {
                'status': 'error',
                'error': {
                    'code': 'unavailable',
                    'message': 'The library operation is unavailable.',
                },
            }
            if name in DESCRIPTIONS:
                error_envelope['tool'] = name
                error_envelope['snapshot'] = 'unavailable'
            return types.CallToolResult(
                content=[types.TextContent(type='text', text=json.dumps(error_envelope, ensure_ascii=False))],
                is_error=True,
            )
        envelope = dict(result)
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
            envelope['client_guidance'] = 'Client retrieval guidance (not source text): ' + hint
        if name == 'get_corpus_status' and result['status'] == 'ok':
            envelope['editorial_guidance'] = EDITORIAL_GUIDANCE
        content = [types.TextContent(type='text', text=response_json(envelope))]
        return types.CallToolResult(content=content, is_error=result['status'] != 'ok')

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

    server = Server(MCP_DISPLAY_NAME, version=__version__, title=MCP_DISPLAY_NAME,
                    website_url=library.public_origin,
                    icons=[types.Icon(**item) for item in icons(library.public_origin)],
                    instructions='Use for operational decisions, including what to tell a recipient, whether work is complete, and what to verify before acting. ' + mode + ' No installed skill is required. ' + BOOTSTRAP
                    + ' ' + RELATED_METHOD_PROJECTION
                    + (' ' + contact_guidance if contact_guidance else '')
                    + '\n\n' + EDITORIAL_GUIDANCE_BRIEF,
                    on_list_tools=list_tools, on_call_tool=call_tool,
                    on_list_prompts=list_prompts, on_get_prompt=get_prompt)
    server.middleware.append(bounded_errors)
    return server


async def run_stdio(store):
    from mcp.server.stdio import stdio_server
    server = make_mcp(Library(Path(store)))
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())
