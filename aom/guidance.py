"""Client navigation, separate from canonical corpus text and application data."""

ENTRY_FALLBACK = (
    'First use: get_corpus_status(include_guide=true). Read all of OM.G05 and any continuation. '
    'Reuse in that edition while fully in context.'
)

SCENARIO_ENTRY = (
    'Without a specific task, offer to plan personal or team work, answer a question about work in progress, '
    'or prepare a case review with colleagues or a client. Handle specific requests directly.'
)

BOOTSTRAP = (
    ENTRY_FALLBACK + ' ' + SCENARIO_ENTRY + ' Choose the full profile by result: '
    'OM.G09 Software Operations for software delivery or IT service; OM.G10 Manufacturing Operations for production and line-side supply; '
    'OM.G11 Marketplace Fulfillment and Pickup Networks for shipping, pickup and returns; '
    'OM.G12 Maintenance & Field Service Operations for asset maintenance or restoration. '
    'For other domains or if the profile is unavailable use route="OM.G04". Its problem entries cover late orders, displaced promises and repeat contact. See data.situation_entries for observations or proposed changes. '
    'If this subset lacks the guide, say so and use the catalogue. Read applicable methods fully at one snapshot with read_materials. '
    'Use public terms; keep enterprise records in the client. For an inquiry or handoff note, return it populated with known case facts, '
    'open facts and how to check them. AOM supplies methods, not evidence or authority.'
)

PARTIAL_STARTUP = (
    'The startup guide is partial. Follow data.startup.next_request and assemble every portion '
    'before claiming a complete reading. OM.G05 supplies the workflow.'
)

UNAVAILABLE_STARTUP = (
    'Inspect the startup item error: the usage guide was not delivered. Report that limit and '
    'use the available catalogue; do not claim the guide was read.'
)

EMPTY_SEARCH = (
    'No matches in this successful search. This does not establish that a method or cause is absent. '
    'Preserve the original question and inspect data.recovery for pinned optional requests: retry without filters, a shorter English query or available general or domain question routes. '
    'Use one genuinely different formulation or inspect contents instead of looping over synonyms. '
    'For operating-question routes, look for OM.G04 in the catalogue and read it if available. Use catalogue topics and unit cards to find an adequate candidate. '
    'A search hit is a candidate, not a diagnosis. Keep the response snapshot for connected reads.'
)

PROFILE_FILTER = (
    'A domain profile topic is a profile locator, not a list of every method applicable to that domain. '
    'Inspect data.filter_context for the available guide route and an optional repeat without that topic; '
    'the repeat retains the query and other search choices.'
)

REJECTED_SEARCH = (
    'The query was rejected before literal search; no search was run. This is not a zero-match result. '
    'Search accepts at most 512 characters and 32 terms for execution, within a 4096-character input boundary. '
    'Inspect error.details for the limits and received counts, and error.recovery for pinned optional shorter '
    'English queries and available question routes. Keep the original question in the client; choose an alternative '
    'explicitly instead of repeating the same invalid query without filters. error.browse_questions, when present, lists decisions for manual choice. If error.filter_context is present, '
    'its profile notice still applies. No wording choice selects a method or establishes a cause.'
)


def response_guidance(result):
    """Bounded navigation; no caller text or source text is copied into a hint."""
    if result.get('status') == 'ok':
        if result.get('tool') == 'get_corpus_status':
            startup = result['data'].get('startup')
            if startup is None:
                return BOOTSTRAP
            if any(item['status'] != 'ok' for item in startup['items']):
                return UNAVAILABLE_STARTUP
            if startup['complete']:
                return None
            return PARTIAL_STARTUP
        if result.get('tool') == 'search':
            hints = []
            if result['data'].get('filter_context'):
                hints.append(PROFILE_FILTER)
            if result['data'].get('question_routes'):
                hints.append('Inspect data.question_routes for a decision that fits the original question. '
                             'Use its check to distinguish the choices and read the applicable complete method.')
            if result['data'].get('situation_entries'):
                hints.append('Choose an optional starting point from data.situation_entries and follow its pinned read_section request.')
            if result['data'].get('browse_questions'):
                hints.append('You can choose a decision from data.browse_questions, an unranked directory for the whole publication.')
            if not result['data']['results']:
                hints.append(EMPTY_SEARCH)
            return ' '.join(hints) or None
        return None
    code = result.get('error', {}).get('code')
    if (result.get('tool') == 'search' and code == 'invalid_argument'
            and result['error'].get('details', {}).get('reason') == 'query_limit_exceeded'):
        if result['error'].get('situation_entries'):
            return REJECTED_SEARCH + ' You may also choose a starting point from error.situation_entries and follow its pinned read_section request.'
        return REJECTED_SEARCH
    if code == 'snapshot_mismatch':
        return ('The edition changed. Call get_corpus_status, discard the old cursor, '
                'and restart affected discovery and readings with the returned snapshot. '
                'Do not combine unverified readings from different editions.')
    if code == 'unavailable':
        return ('The request failed or the selected material is unavailable; this is not an empty search. '
                'Report the access limit and continue only work with an available basis.')
    return None
