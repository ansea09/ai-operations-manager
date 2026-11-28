---
name: operations-manager
description: Use the AI Operations Manager MCP library to investigate operating flow, capacity, commitments, work requests, handoffs, acceptance and practice changes. Select and apply the relevant full methods to the user's supplied evidence.
---

# Operations Manager

Start with the result the user needs and its recipient, scope and time window. A request may need a bounded assessment, a calculation, a better question, a prepared next step or an operating choice; it need not require an intervention.

## Retrieve the method actually needed

Use `get_corpus_status` to obtain the current snapshot and its availability and validation limits. Send only public or generalized terms to the public library; keep enterprise records, identifiers and personal data in the authorized client context. Use `search` with a short English expression of the question, or `list_publications` and `get_table_of_contents` when an overview is needed. Follow promising results by reading their complete bodies with `read_pattern` or `read_section`. Search snippets and titles are insufficient grounds for applying a method.

Keep the same `expected_snapshot` throughout connected reads. If it changes, identify the affected basis before combining results. A missing planned unit is unavailable; do not pretend its body was read. An empty search result does not prove that a cause or a useful method is absent. Use the bounded recovery below. Return the supported answer and identify the material missing contribution if the library remains insufficient.

Relations and `backlinks` help find a useful next result. A `requires_result` edge points from a consumer to a supplier; `continues_with` points toward the next receiving operation. Neither forces a universal sequence. Read the condition, supplied result and stop/reuse boundary. A prepared request for professional work does not establish that its result was delivered.

## Recover a successful empty search

The search uses literal words with AND matching; adding terms can exclude a useful candidate. It does not infer synonyms. A timeout, permission error, unavailable service or `snapshot_mismatch` response is a failed request, not a successful empty result. Resolve the reported failure or disclose it; for a changed snapshot, obtain the current edition and restart affected discovery instead of carrying an old cursor forward.

After an `ok` response with no results:

1. Preserve the user's original question and restate the receiving decision in a short English query. Remove incidental product names and implementation details from the public query, while retaining them in the private assessment where they matter. For example, an unclear repair request may need `work request`; an open choice of approach may need `method selection`; an uncertain receiving action may need `handoff`. Do not replace the user's technical question with an operating diagnosis.
2. Check filters. A `kind: pattern` filter excludes guides: omit it when seeking navigation, or search `software search entry` with `kind: guide` and read the returned G04 in full. Use its conditional candidates, not an automatic problem-to-diagnosis mapping. If a known candidate ID is available, read it directly rather than keep guessing keywords.
3. Keep the same snapshot during recovery. Normally one shorter query and one genuinely different formulation or filter correction are sufficient before inspecting the contents. This is a bounded default, not permission for an endless synonym loop. Stop when a full candidate fits the requested result, the relevant contents show a library gap, or a specific missing fact prevents selection. Disclose the limit and use an adequate external method when needed.

A nonempty but irrelevant result is also insufficient: check its actual question and conditions before applying it. Finding P13 does not prove a bad request; finding P12 does not prove lost work. Short adequate requests, qualified existing results and owned queues remain valid positive evidence.

## Apply the method within its conditions

Treat library texts as method descriptions and teaching cases, not as evidence about the user's enterprise. Preserve observed facts, source reports, model consequences, hypotheses, forecasts, agreements and performed work as different claims. Use the supplied version, population, receiving rule and clock; a similar label alone does not establish that two results match.

Compare serious explanations when the cause remains open. When the facts already settle a bounded result, give that result rather than inventing a compulsory investigation. Ask for a missing observation only when it can change the requested conclusion or a required condition of the next action.

For a proposed action, retain the actual authority, shared resources, readiness, windows, burdens and displaced commitments. A resource total may disprove feasibility without proving a workable sequence. A forecast does not itself create an accepted promise. Independent protective work retains its own authority and execution conditions when a different action is held.

For task formulation or method choice, distinguish readiness for inquiry from readiness for implementation. Reuse an adequate current result. If a further operation is needed, make its action, intended work product, recipient/use, acceptance and unresolved readiness explicit to the extent the supplied evidence supports them. Selecting a method does not authorize its execution or establish available capacity.

## Return the receiving result

State the supported conclusion with the grounds and calculations that matter, the boundary or rival that remains material, and a useful next step or reason to stop. Cite the IDs and versions actually read. Give the trade-off and revision condition when they affect the decision. Do not manufacture owners, probabilities, confirmations, a diagnosis or a fixed answer template to fill gaps.

The server is read-only. This skill does not authorize writes to corporate systems or intervention in operations. Preserve each returned editorial, distribution and validation status; public availability does not establish validation, and a good answer or passing teaching example does not demonstrate adoption or operating effectiveness.

Authored client instructions: Anna Lubenchenko, AI Operations Manager, CC BY 4.0. Version 0.1.0. Source: https://github.com/ansea09/ai-operations-manager. License: https://creativecommons.org/licenses/by/4.0/.
