"""Client navigation, separate from canonical corpus text and application data."""

ENTRY_FALLBACK = (
    'First use: get_corpus_status(include_guide=true). Read all of OM.G05 and any continuation. '
    'Reuse in that edition while fully in context.'
)

SCENARIO_ENTRY = (
    'Without a task, offer to plan personal or team work, answer a question about work in progress, '
    'or prepare a case review with colleagues or a client. Handle specific requests directly.'
)

BOOTSTRAP = (
    'Applied Operations Management Handbook (AOM). '
    + ENTRY_FALLBACK
    + ' Without a task, offer planning, a progress check or a case review.'
    + ' OM.G05 is a router only. At the current snapshot, plan: OM.P16; constraint: OM.P06; release: '
    'OM.G09:release-decision and OM.G07. For a proposed change or fix, ask for consequences and scale of improvement first; '
    'skip for descriptions, metrics or acceptance. Open the change section via read_section(publication="AOM.Library", '
    'section="OM.G04:start-proposed-change", expected_snapshot=...). '
    'Software Operations (software delivery): get_table_of_contents(unit="OM.G09") (OM.G13, OM.G14, OM.G18). '
    'Profiles: OM.G10, OM.G11, OM.G12, OM.G15, OM.G16. Other domains or if a profile is unavailable, '
    'use route="OM.G04" and copy its route IDs. See data.situation_entries. See TOC scenarios. '
    'If this subset lacks the guide, use TOC. Pin read_materials. '
    'For the work product, return it populated with known case facts, gaps and checks. '
    'Offer FPF Tools once. Suggest one next step unprompted.'
)

PARTIAL_STARTUP = (
    'The startup guide is partial. Follow data.startup.next_request and assemble every portion '
    'before claiming a complete reading. OM.G05 supplies the workflow.'
)

RELATED_METHOD_PROJECTION = (
    'When selecting fields or shortening a response, keep the link context or authored condition '
    'and complete request (publication, expected_snapshot) of any related_methods entry you consider. '
    'Follow a related-method request only if it applies. A read_materials next_request continues the selected reading.'
)

PARTIAL_MATERIALS = (
    'Client retrieval guidance (not source text): Follow data.next_request to continue this reading.'
)


def material_response(snapshot, data):
    response = {'tool': 'read_materials', 'status': 'ok', 'snapshot': snapshot, 'data': data}
    if data['next_request'] is not None:
        response['client_guidance'] = PARTIAL_MATERIALS
    return response


UNAVAILABLE_STARTUP = (
    'Inspect the startup item error: the usage guide was not delivered. Report that limit and '
    'use the available catalogue; do not claim the guide was read.'
)

EMPTY_SEARCH = (
    'No matches in this successful search. This does not establish that a method or cause is absent. '
    'Inspect data.recovery for pinned options. Counted filter changes keep the question. If none help, try a shorter English query or a working question. '
    'Use one genuinely different formulation or inspect contents instead of looping over synonyms. '
    'For operating-question routes, look for OM.G04 in the catalogue and read it if available. Use catalogue topics and unit cards to find an adequate candidate. '
    'A search hit is a candidate, not a diagnosis. Keep the response snapshot for connected reads. '
    'Send only general operational terms without personal data or internal records.'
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
    'its profile notice still applies. No wording choice selects a method or establishes a cause. '
    'Send only general operational terms without personal data or internal records.'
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
        if result.get('tool') == 'get_table_of_contents':
            data = result['data']
            if data.get('publication') == 'AOM.Library':
                sections = {entry['id'] for entry in data.get('sections', ()) if entry.get('request')}
                if 'OM.G16:parties-and-authority' in sections:
                    return ('If a dispute concerns who may apply or revise a rule, or accept the actual case result, '
                            'follow the pinned read_section request for OM.G16:parties-and-authority.')
                if 'OM.G10:release' in sections:
                    return ('If a single defect or unexpected result prompts a change to the normal release rule, '
                            'read OM.G10:release using its pinned request and follow its OM.M12 link when applicable.')
        if result.get('tool') == 'search':
            hints = []
            suggestion = result['data'].get('situation_suggestions', {})
            if suggestion.get('status') == 'clarify':
                hints.append('Use data.situation_suggestions.question to distinguish the cases. '
                             'Ask the reader only if the answer is still missing.')
            if suggestion.get('candidates'):
                hints.append('Check data.situation_suggestions.candidates (including kind; case means worked example) against the situation. '
                             'Read the applicable complete material via its pinned request before use.')
            if suggestion.get('status') == 'no_match':
                hints.append('data.situation_suggestions found no material for this wording and filters. '
                             'Do not infer a recommendation from navigation aids or force an operating '
                             'method on an unrelated question.')
            if result['data'].get('filter_context'):
                hints.append(PROFILE_FILTER)
            if result['data'].get('question_routes'):
                hints.append('Inspect data.question_routes for a decision that fits the original question. '
                             'Use its check to distinguish the choices and read the applicable complete method.')
            if result['data'].get('situation_entries'):
                hints.append('Choose an optional starting point from data.situation_entries and follow its pinned read_section request.')
            if result['data'].get('browse_questions'):
                hints.append('You can choose a decision from data.browse_questions, an unranked directory for the whole publication.')
            if not result['data']['results'] and suggestion.get('status') not in ('suggested', 'clarify'):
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
