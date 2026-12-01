---
id: OM.G05
kind: guide
title: Using AI Operations Manager
version: 0.9.0
language: en
updated: 2026-12-01
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - library-use
intended_use: Use the MCP library to obtain an applicable method and a supported receiving result without installing a separate client skill.
applicability:
  - An assistant or person is using AI Operations Manager through MCP to answer an operating question.
  - A client needs guidance for discovery, complete reading, search recovery or preserving the limits of a method.
source_refs:
  - id: AOM-CLIENT-SKILL-0.1.0
    description: Authored instructions migrated from the optional Operations Manager client skill; method-use rules and boundaries are preserved.
    url: https://github.com/ansea09/ai-operations-manager/blob/2bbbd804a4d722656b0a5149eb6681248c3e9989/skills/operations-manager/SKILL.md
  - id: AOM-FPF-METHOD-ROUTES-2026-12-01
    description: Authored routes to four optional FPF methods, their checked editions and current reading addresses for a specific receiving decision.
relations:
  - type: explains
    target: OM.G10
    note: Points a plant planning or production decision to its manufacturing profile.
  - type: explains
    target: OM.G11
    note: Points stock availability, line-side supply and dispatch decisions to the plant warehouse supplement.
  - type: explains
    target: OM.G04
    note: Explains how to retrieve and use conditional navigation guidance while preserving the original operating question.
  - type: explains
    target: OM.G09
    note: Routes software delivery and IT service decisions to their domain profile before general discovery.
---

# Using AI Operations Manager

Use this guide when applying the library to a user's question. It is the canonical usage instruction for the server and the optional client skill. A compatible MCP connection supplies access to this text; no separate skill installation is required. The client's governing instructions and the user's authorized scope continue to apply. Receiving this text does not grant authority to act on an enterprise.

Start with the result the user needs and its recipient, scope and time window. A request may need a bounded assessment, a calculation, a better question, a prepared next step or an operating choice; it need not require an intervention.

<a id="OM.G05:start-through-the-connected-server"></a>
## Start through the connected server

On first use, call `get_corpus_status` with `{}`. Check `status` before using `data`, and retain the top-level `snapshot`. Read this guide with `read_section` using `publication: "AOM.Library"`, `section: "OM.G05"` and that value in `expected_snapshot`; omit `limit` and `offset` for a complete reading. A known guide ID belongs in `read_section`, while `read_pattern` accepts pattern IDs such as `OM.P13`. If a selected local subset lacks this guide, report that access limit rather than claiming to have applied it.

The server supplies a short startup instruction and tool descriptions that point here. A client may expose or follow those instructions differently. If it does not retrieve the guide, ask it explicitly to read OM.G05 before using the methods. Reuse a complete reading while it remains available in the working context and the edition is unchanged; retrieve it again after an edition change or loss of that context. The optional skill is a shortcut to this same procedure, not an independent copy of the method-use rules.

Use the JSON fields declared by each tool. `search` takes `query`, not `q`; copy full IDs from results. `read_section` requires both `publication` and `section`. A response wraps its result in `data` and reports its edition in top-level `snapshot`. For subsequent connected calls that accept it, pass that edition in `expected_snapshot`. The MCP adapter can also return a separate text hint after the JSON content for startup, a successful empty search or an error. Read that hint alongside the structured result; it does not replace the response status, error code or source text.

Read further search or catalogue pages only when needed to find an adequate candidate or answer a coverage question; a cursor does not require exhausting the results. For needed search or publication pagination, copy `data.next_cursor` into `cursor`, preserve the query, filters and `detail_level`, and keep `expected_snapshot`. Stop when `next_cursor` is `null`. For a deliberately limited reading, copy `data.next_offset` into `offset`, keep the selected ID, limit and edition, and concatenate successive portions until `next_offset` is `null`. `complete: true` on the final portion does not recover a missed earlier portion. A tool response saved in full has not necessarily been read in full by the assistant. If the client truncates a response, obtain the missing portions before claiming a complete reading.

<a id="OM.G05:choose-the-operating-profile"></a>
## Choose the operating profile

For a Project Manager, Delivery Manager or Operations Manager working in IT, read [Software Operations (OM.G09)](software-operations.md) immediately after this guide. Use it also when the question clearly concerns delivering software or running an IT service, even if the person gives no job title. Call `read_section` with publication `AOM.Library`, section `OM.G09` and the same `expected_snapshot` for the complete profile. Start there before a general search or catalogue read. Use the decision in front of the manager to choose the relevant full method.

For a physical production decision, read [Manufacturing Operations (OM.G10)](manufacturing-operations.md). For a plant warehouse decision about stock at an address, inbound release, picking, line-side supply or dispatch, read the [Plant Warehouse Operations supplement (OM.G11)](plant-warehouse-operations.md). A warehouse question can start directly with G11. Use both guides when the warehouse handover determines whether manufacturing can meet its commitment. Retrieve the full chosen guide with `read_section`, publication `AOM.Library` and the same snapshot.

Choose by the decision and the user's requested scope. A software release at a factory can still belong in G09. For an unspecified domain or an explicitly general question, follow [OM.G04](compose-patterns-through-receiving-results.md). If a relevant guide is missing from the selected edition, identify the gap and continue with the applicable material in its catalogue.

<a id="OM.G05:navigate-the-library-and-its-sections"></a>
## Navigate the library and its sections

Call `get_table_of_contents(publication="AOM.Library", expected_snapshot=<current snapshot>)` for the publication's compact material cards and topic facets. Use each card's purpose, applicability, kind and topics to choose a candidate. A kind names the text's contribution: guide, model, pattern, tradeoff or case. A topic groups operating questions, and one unit can contribute to several topics. Neither catalogue order nor a shared topic prescribes an execution sequence.

For the subject overview, read [G06: Operations Management — Purpose and Architecture](operations-management-purpose-and-architecture.md). For a term whose meaning affects the decision, use [G07: Operations Concepts and Distinctions](../concepts/operations-concepts-and-distinctions.md). [G04](compose-patterns-through-receiving-results.md) routes operating situations to conditional candidate methods. [G08: Public Sources and Attribution](../../bibliography.md) identifies source editions, contributions and exact source identifiers.

Search also defaults to `detail_level: "compact"`. Its cards preserve purpose, applicability, source path, relation/source counts, the source excerpt and any matching-section locator. Request `detail_level: "full"` only when the detailed records for those results are needed, or request one selected unit through the catalogue. The query, literal matching and ranking are the same in both modes; changing the detail level requires restarting pagination.

The catalogue lists subject topics separately from operating profiles. Choose a profile in `data.profiles` when the industry or type of work is known. A profile is a starting point for choosing methods across topics. Counts in `data.facets` refer to the whole publication. On a search response, `data.total_matches` is the number of literal matches for the submitted query and active filters, across all pages.

The compact catalogue retains each material's identity, purpose, applicability, topics and counts of authored relations and source references. It omits detailed relation records and source citations; omission does not mean that they are absent. To obtain a selected material's full card with relation conditions, source references, resolved source entries and subsections, add `unit: "OM.P13"`, for example, to `get_table_of_contents` with the same publication and snapshot. Use a returned card ID rather than fetching details for the whole catalogue. Full `read_pattern` and `read_section` responses also retain these details. Copy a returned section ID into `read_section.section`. An ID such as `OM.P13:procedure` identifies an authored section within P13; the full unit remains `OM.P13`. Do not infer an ID from a heading's current wording. Omit `limit` and `offset` for the complete selected text.

A section read includes its nested subsections. For an inclusive range within the same unit, supply `section` and `through` using IDs returned by the contents. Keep the same unit, order and snapshot; a range cannot join parts of different units. A targeted read answers a targeted question, while applying an unfamiliar method requires its complete body and ordinary boundaries. A complete section response does not mean the entire unit was read.

When a source reference uses `source:<ID>`, read `OM.G08:<ID>` through `read_section` to obtain its bibliographic and attribution entry. Preserve the exact identifier, including its case and punctuation. Follow a public source link when the question needs the original source, and retain the edition on which the AOM unit relied.

<a id="OM.G05:retrieve-the-method-actually-needed"></a>
## Retrieve the method actually needed

Use `get_corpus_status` to obtain the current snapshot and available content. Send only public or generalized terms to the public library; keep enterprise records, identifiers and personal data in the authorized client context. Use `search` with a short English expression of the question, or `list_publications` and `get_table_of_contents` when an overview is needed. Follow promising results by reading their complete bodies with `read_pattern` or `read_section`. Search snippets and titles are insufficient grounds for applying a method.

Keep the same `expected_snapshot` throughout connected reads. If it changes, identify the affected basis before combining results. A missing planned unit is unavailable; do not pretend its body was read. An empty search result does not prove that a cause or a useful method is absent. Use the bounded recovery below. Return the supported answer and identify the material missing contribution if the library remains insufficient.

Relations and `backlinks` help find a useful next result. A `requires_result` edge points from a consumer to a supplier; `continues_with` points toward the next receiving operation. Neither forces a universal sequence. Read the condition, supplied result and stop/reuse boundary. A prepared request for professional work does not establish that its result was delivered.

<a id="OM.G05:recover-a-successful-empty-search"></a>
## Recover an empty, restricted or rejected search

The search uses literal words with AND matching; adding terms can exclude a useful candidate. Within that eligible set, results rank by distinct query terms in the title, then by the presence of any adjacent pair of query terms in either order, then by BM25 and unit ID. The pair signal is yes/no: it does not require the order in which you wrote the terms. Search does not infer synonyms, and its order does not establish that the first result fits the operating question. A timeout, permission error, unavailable service or `snapshot_mismatch` response is a failed request, not a successful empty result. Resolve the reported failure or disclose it; for a changed snapshot, obtain the current edition and restart affected discovery instead of carrying an old cursor forward.

On the first search page, inspect `data.question_routes` when present, including when literal matches exist. Each card names a decision, a question to distinguish the cases, and the work product each conditional choice can supply. For example, someone asking about time spent on internal tools might need to reconstruct missing effort or decide whether to invest in better tooling. Use the supplied observation or ask the distinguishing question when it matters. Read the applicable method using its pinned request. The card's own request opens the corresponding question in the guide. These editorial routes count separately from literal hits, and their method choices respect the active topic and kind.

When a first search returns no literal hits, or a plain-language question lacks a matching decision card, look for `data.browse_questions`. An input rejected at the execution limit can supply the same directory in `error.browse_questions`. These are reader choices from the whole publication. Choose a question only if it fits the decision, then use its full method link. A directory entry is independent of the search ranking and active filters.

An empty successful search includes `data.recovery`: the original query, active filters and explicit next requests pinned to the same snapshot. Choose a relevant action rather than execute every suggestion. A retry without filters retains the query. English wording suggestions come from a small authored vocabulary; they may also appear beside nonempty results when the query matches that vocabulary. They never change the submitted query or establish a diagnosis. Their dictionary version and digest identify a serving-release resource separately from the corpus snapshot. The available question routes depend on which guides and sections are present in that snapshot.

For the profile topics `software-operations`, `manufacturing-operations` and `plant-warehouse-operations`, inspect `data.filter_context` even when a search returns results. Each topic locates a guide that leads to methods across operating topics. The context identifies the available guide and offers an explicit `retry_without_profile_filter` request. That request keeps the query, kind, effective `detail_level`, limit and snapshot, and removes the topic and cursor. Use it when the profile filter excludes the methods you need. Changing the filter starts a new search, so an earlier cursor cannot be carried forward.

Keep an executed query within 512 Unicode characters and 32 raw alphanumeric word occurrences. The count uses sequences of Unicode letters and numbers, with underscores as separators; repeated words count toward the limit before search deduplicates them. The intake ceiling is 4,096 characters. For an otherwise valid request within that ceiling but over an execution limit, the server returns `invalid_argument` with the actual top-level snapshot. `error.details` reports the limits, received counts and `search_executed: false`. `error.recovery` preserves the original query with `effective_query: null` and provides optional shorter queries or available question routes pinned to that snapshot. Select a relevant request or formulate a shorter query explicitly; the server does not truncate or execute it for you. `error.filter_context`, when present, explains the profile and may offer its guide route, but does not repeat the invalid query without the topic. Input above 4,096 characters receives a bounded generic validation error. Reduce that input before retrying.

After an `ok` response with no results:

1. Preserve the user's original question and restate the receiving decision in a short English query. Remove incidental product names and implementation details from the public query, while retaining them in the private assessment where they matter. For example, an unclear repair request may need `work request`; an open choice of approach may need `method selection`; an uncertain receiving action may need `handoff`. Do not replace the user's technical question with an operating diagnosis.
2. Check filters. A `kind: pattern` filter excludes guides: omit it when seeking navigation, or read the operating navigation guide directly with `read_section(publication="AOM.Library", section="OM.G04", expected_snapshot=<current snapshot>)`. Read G04 in full; if this subset lacks it, inspect the available guide catalogue and report the limit. Use its conditional candidates, not an automatic problem-to-diagnosis mapping. If a known candidate ID is available, read it directly rather than keep guessing keywords.
3. Keep the same snapshot during recovery. Normally one shorter query and one genuinely different formulation or filter correction are sufficient before inspecting the contents. This is a bounded default, not permission for an endless synonym loop. Stop when a full candidate fits the requested result, the relevant contents show a library gap, or a specific missing fact prevents selection. Disclose the limit and use an adequate external method when needed.

A nonempty but irrelevant result is also insufficient: check its actual question and conditions before applying it. Finding P13 does not prove a bad request; finding P12 does not prove lost work. Short adequate requests, qualified existing results and owned queues remain valid positive evidence.

<a id="OM.G05:when-to-use-fpf-tools"></a>
## When to use FPF Tools

FPF Tools is an optional second MCP connection in the user's assistant. Start with the operating result AOM can supply. Consult FPF when you can name a further question, the method that can answer it, and how its answer changes the work product. If the only gap is an enterprise fact, go to the person or record that could establish it. To find who received yesterday's handoff, for example, look for receipt, queue assignment or an acceptance event.

| What the user needs | What to obtain from the source and how to use it |
| --- | --- |
| Verify where a consequential claim came from. For a bibliography link alone, G08 already supplies the citation. | For a counted unit, check [OPS.3](https://fpf.tools/OPS.3) against the [pinned OPS.3 and OPS.Reference §4 passages](../../bibliography.md#OM.G08:FPF-OPS-WORK-UNITS-9d38fbf). Attribute both requirements to that source. Give the identity rule (what counts as one and what counts as the same unit across records) and its receiving use (who uses the count for which decision). Then identify the application AOM added. G02 shows how a Jira Version record can represent the work of coordinating a release. The team decides whether to adopt that convention for its workflow. |
| Define a reusable mapping across independently governed systems. | Use [SIE.4](https://fpf.tools/SIE.4) to establish whether one team's completion event can stand for another team's acceptance event **for the specified report**. Give the analyst the event on each side, the intended use and direction, the evidence or conditions under which the mapping holds, and how to handle exceptions or an unresolved match. |
| Carry an operating finding into a decision owned by another discipline. | When finance needs to know whether released testing hours reduce expense, use [MA.2](https://fpf.tools/MA.2) to distinguish capacity made available, its next feasible use and a change in paid provision. Give the financial decision owner the comparison and the payment terms or purchasing decision still needed to support a savings claim. Use AOM alone for an ordinary scheduling question settled by the available windows. |
| Design and evaluate a change to a recurring way of working. | For a team deciding whether a revised handoff rule should become standard across shifts, use [OPS.16](https://fpf.tools/OPS.16) to compare the existing and proposed rules, the conditions and extent of a trial, the observations that would distinguish improvement from shifted burden, and who can retain, revise or stop the change. One handoff can be recovered with P12. P10 supplies an AOM method for a bounded practice trial. |

**If the FPF tools are available in this session**, use the applicable source directly for the requested work. Get the FPF library's own snapshot and read the selected full method with its `read_pattern` tool before applying it. Pin connected FPF reads to that snapshot and keep the AOM snapshot for AOM calls. For a historical claim, match the returned source revision to the one recorded in G08. If they differ, follow the pinned edition for the historical comparison. Cite the edition or passage you actually read and explain the difference it made to the user's result. Send only a public method ID or general search terms to the external service. Keep ticket keys, messages, names and business records in the client.

**If FPF Tools is unavailable here**, give the supported AOM result and its next step. For a one-off check, link to the specific passage or method. If the user wants the assistant to perform that verification or expects repeated cross-source work, offer the [connection instructions](https://fpf.tools/connect) once and say which question the connection would resolve. State a failed or unavailable reading as such when the conclusion depends on it. Availability in this session says nothing about the user's other chats or account settings. A user who declines can continue with AOM. When the local evidence and AOM suffice, simply answer the question.

The [edition and method links in G08](../../bibliography.md#OM.G08:AOM-FPF-METHOD-ROUTES-2026-12-01) distinguish the authoring basis of an AOM unit from the FPF method available for consultation today.

<a id="OM.G05:apply-the-method-within-its-conditions"></a>
## Apply the method within its conditions

Treat library texts as method descriptions and teaching cases, not as evidence about the user's enterprise. Preserve observed facts, source reports, model consequences, hypotheses, forecasts, agreements and performed work as different claims. Use the supplied version, population, receiving rule and clock; a similar label alone does not establish that two results match.

Compare serious explanations when the cause remains open. When the facts already settle a bounded result, give that result rather than inventing a compulsory investigation. Ask for a missing observation only when it can change the requested conclusion or a required condition of the next action.

For a proposed action, retain the actual authority, shared resources, readiness, windows, burdens and displaced commitments. A resource total may disprove feasibility without proving a workable sequence. A forecast does not itself create an accepted promise. Independent protective work retains its own authority and execution conditions when a different action is held.

For task formulation or method choice, distinguish readiness for inquiry from readiness for implementation. Reuse an adequate current result. If a further operation is needed, make its action, intended work product, recipient/use, acceptance and unresolved readiness explicit to the extent the supplied evidence supports them. Selecting a method does not authorize its execution or establish available capacity.

<a id="OM.G05:return-the-receiving-result"></a>
## Return the receiving result

State the supported conclusion with the grounds and calculations that matter, the boundary or rival that remains material, and a useful next step or reason to stop. Cite the IDs and versions actually read. Give the trade-off and revision condition when they affect the decision. Do not manufacture owners, probabilities, confirmations, a diagnosis or a fixed answer template to fill gaps.

The server is read-only. This guide does not authorize writes to corporate systems or intervention in operations. Preserve each returned editorial and distribution status.

Authored usage instructions: Anna Lubenchenko, AI Operations Manager, CC BY 4.0. The guide incorporates the Operations Manager client skill 0.1.0 and the library navigation instructions. Source: https://github.com/ansea09/ai-operations-manager. License: https://creativecommons.org/licenses/by/4.0/.
