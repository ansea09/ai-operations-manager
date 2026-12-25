---
id: OM.G17
kind: guide
title: MCP Retrieval, Recovery and FPF Reference
version: 0.2.2
language: en
updated: 2026-12-25
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - library-use
intended_use: Supply connected MCP startup, catalogue and section navigation, bounded batch reading, search recovery and FPF Tools routing instructions when an assistant needs retrieval mechanics or external FPF consultation.
applicability:
  - An assistant or client needs detailed rules for MCP startup continuations, catalogue navigation, section ranges or bounded read_materials bundles.
  - A literal search returns zero hits, triggers a profile filter notice or reaches execution limits and needs bounded recovery.
  - Problem framing, unit counting, cross-system mapping, capacity-cost decisions or practice redesign requires consulting FPF Tools.
source_refs:
  - id: FPF-OPERATING-DIAGNOSIS-9d38fbf
  - id: AOM-CLIENT-SKILL-0.1.0
    description: Authored instructions migrated from the optional Operations Manager client skill; method-use rules and boundaries are preserved.
    url: https://github.com/ansea09/ai-operations-manager/blob/2bbbd804a4d722656b0a5149eb6681248c3e9989/skills/operations-manager/SKILL.md
  - id: AOM-FPF-METHOD-ROUTES-2026-12-01
    description: Authored routes to optional FPF methods, their checked editions and current reading addresses for a specific receiving decision.
  - id: FPF-SOFTWARE-DELIVERY-TELEMETRY-36dfaa5
    description: Systems-engineering and clarity-lattice escalation routes for multi-system production and release lines (SYSE.1, A.7, SYSE.32, SYSE.41).
relations:
  - type: explains
    target: OM.G05
    note: Supplies detailed MCP startup, navigation, bounded batch reading, search recovery and FPF Tools routing referenced from the usage guide.
  - type: explains
    target: OM.G04
    note: Explains how to use G04 diagnostic routes, situation entries, working-question routes and empty-search recovery on the connected server.
  - type: explains
    target: OM.G08
    note: Explains how to resolve source:<ID> references and pinned FPF route editions in OM.G08.
---

# MCP Retrieval, Recovery and FPF Reference

Use this companion reference to [Using AOM Handbook (OM.G05)](using-ai-operations-manager.md) when you need detailed MCP startup rules, catalogue and section navigation, bounded `read_materials` bundles, search recovery or FPF Tools routing.

<a id="OM.G17:start-through-the-connected-server"></a>
## Start through the connected server

On first use, call `get_corpus_status` with `{"include_guide": true}`. Check `status` before using `data`, and retain the top-level `snapshot`. `data.startup` contains a bounded `read_materials` result for this guide alone at that same snapshot. Check each item's `status`, read its text and follow the exact `data.startup.next_request` when it is present. A continuation is a `read_materials` request; it does not require another status call. Assemble every portion of OM.G05 before claiming a complete reading. The entire application JSON for status with its guide is limited to 65,536 UTF-8 bytes, so the guide may require continuation. A successful status response can still contain an unavailable or missing guide item: report that access limit and use the available catalogue without claiming to have read the guide.

For a status check when the complete guide is already available in context, call `get_corpus_status` with `{}`. That request retains the existing status payload and does not return the guide. A client using the earlier sequence can still call status and then `read_section` with `publication: "AOM.Library"`, `section: "OM.G05"`, `detail_level: "compact"` and the returned `expected_snapshot`; omit `limit` and `offset` for all selected text. Compact detail reduces metadata, while preserving the canonical text. A known guide ID belongs in `read_section` or `read_materials`; `read_pattern` accepts pattern IDs such as `OM.P02`.

The server supplies a concise startup instruction and short tool reminders that point here, including for clients that ignore initialization instructions. A client may expose or follow those instructions differently. If it does not retrieve the guide, ask it explicitly to read OM.G05 before using the methods. Reuse a complete reading while it remains available in the working context and the edition is unchanged; retrieve it again after an edition change or loss of that context. A remembered title, a saved file that has not been read, or a statement that another agent read it does not establish available reading context. The optional skill is a shortcut to this same procedure, not an independent copy of the method-use rules.

Use the JSON fields declared by each tool. `search` takes `query`, not `q`; copy full IDs from results. `read_section` requires both `publication` and `section`. A response wraps its result in `data` and reports its edition in top-level `snapshot`. For subsequent connected calls that accept it, pass that edition in `expected_snapshot`. The MCP adapter can also return a separate text hint after the JSON content for startup, a successful empty search or an error. Read that hint alongside the structured result; it does not replace the response status, error code or source text.

Read further search or catalogue pages only when needed to find an adequate candidate or answer a coverage question; a cursor does not require exhausting the results. For needed search or publication pagination, copy `data.next_cursor` into `cursor`, preserve the query, filters and `detail_level`, and keep `expected_snapshot`. Stop when `next_cursor` is `null`. For a deliberately limited `read_pattern` or `read_section` reading, copy `data.next_offset` into `offset`, keep the selected ID, limit, detail level and edition, and concatenate successive portions until `next_offset` is `null`. `complete: true` on the final portion does not recover a missed earlier portion. For bounded bundles use the returned `next_request`, as described below. A tool response saved in full has not necessarily been read in full by the assistant. If the client truncates a response, obtain the missing portions before claiming a complete reading.

<a id="OM.G17:navigate-the-library-and-its-sections"></a>
## Navigate the library and its sections

Call `get_table_of_contents(publication="AOM.Library", expected_snapshot=<current snapshot>)` for the publication's compact material cards and topic facets. Use each card's purpose, applicability, kind and topics to choose a candidate. A kind names the text's contribution: guide, model, pattern, tradeoff or case. A topic groups operating questions, and one unit can contribute to several topics. Neither catalogue order nor a shared topic prescribes an execution sequence.

For the subject overview, read [G06: Operations Management — Purpose and Architecture](operations-management-purpose-and-architecture.md). For a term whose meaning affects the decision, use [G07: Operations Concepts and Distinctions](../concepts/operations-concepts-and-distinctions.md). [G04](compose-patterns-through-receiving-results.md) routes operating situations to conditional candidate methods. [G08: Public Sources and Attribution](../../bibliography.md) identifies source editions, contributions and exact source identifiers.

Search also defaults to `detail_level: "compact"`. Its cards preserve purpose, applicability, source path, relation/source counts, the source excerpt and any matching-section locator. Request `detail_level: "full"` only when the detailed records for those results are needed, or request one selected unit through the catalogue. The query, literal matching and ranking are the same in both modes; changing the detail level requires restarting pagination.

When a search hit includes `method_fit`, compare `when` with the facts you have and `work_product` with what the next person needs. If a continuation is shown, check its condition before following it. For example, after a handoff has been accounted for, use P14 only if the reconciliation uncovered work missing from the operating account. If the handoff question is settled and the relevant work is accounted for, stop there.

The catalogue lists subject topics separately from operating profiles. Choose a profile in `data.profiles` when the industry or type of work is known. A profile is a starting point for choosing methods across topics. Counts in `data.facets` refer to the whole publication. On a search response, `data.total_matches` counts matched materials for the active `match_mode`, query and filters across all pages.

The compact catalogue retains each material's identity, purpose, applicability, topics and counts of authored relations and source references. It omits detailed relation records and source citations; omission does not mean that they are absent. To obtain a selected material's full card with relation conditions, source references, resolved source entries and subsections, add `unit: "OM.P02"`, for example, to `get_table_of_contents` with the same publication and snapshot. Use a returned card ID rather than fetching details for the whole catalogue. For ordinary `read_pattern` and `read_section` calls, use `detail_level: "compact"` (their default) to receive the same canonical text with compact metadata and an exact `metadata_request` for the full selected-unit card. Pass `detail_level: "full"` only when detailed metadata is needed (web `/unit/*` routes request `full` explicitly). Copy a returned section ID into `read_section.section`. An ID such as `OM.P02:procedure` identifies an authored section within P02; the full unit remains `OM.P02`. Do not infer an ID from a heading's current wording. Omit `limit` and `offset` for the complete selected text.

A section read includes its nested subsections. For an inclusive range within the same unit, supply `section` and `through` using IDs returned by the contents. Keep the same unit, order and snapshot; a range cannot join parts of different units. A targeted read answers a targeted question, while applying an unfamiliar method requires its complete body and ordinary boundaries. A complete section response does not mean the entire unit was read.

When a source reference uses `source:<ID>`, read `OM.G08:<ID>` through `read_section` to obtain its bibliographic and attribution entry. Preserve the exact identifier, including its case and punctuation. Follow a public source link when the question needs the original source, and retain the edition on which the AOM unit relied.

<a id="OM.G17:read-selected-materials-efficiently"></a>
## Read selected materials efficiently

Once the necessary full units are known, call `read_materials` with `publication`, `units` and `expected_snapshot`. `units` contains 1–16 unique full IDs in the requested order; it accepts guides, models and other unit kinds as well as patterns. It does not accept subsection IDs or a request for the entire library. Choose only units needed for the current decision. Grouping already selected units can avoid separate client round trips; it does not make unrelated readings useful or settle which method applies.

`detail_level` defaults to `compact` and can be `full`; both preserve canonical source text. `max_bytes` defaults to 32,768 and accepts 4,096–131,072 bytes. This ceiling applies to the entire serialized application JSON response in UTF-8, including its metadata and continuation request. MCP returns the application JSON only in the primary text content block (tools declare no `outputSchema`, so `structuredContent` is omitted) and may include additional text blocks (such as retrieval hints) plus transport framing, so its transport response can exceed `max_bytes`. The limit does not predict the client's model tokens or cost.

Inspect every `data.items` entry. An `ok` entry carries reading `data`; a failed item carries `error` and remains a gap even if another item succeeds. If `data.next_request` is present, execute that exact `read_materials` request. It preserves the selection, order, detail level, byte budget and snapshot and supplies the continuation `cursor`; do not change these fields while continuing. A bundle can stop partway through a unit or between units. Later responses therefore need to be assembled by unit ID, rather than treated as independent complete readings.

For each successful unit, keep its text portions in `offset` order without gaps or overlaps. Check `next_offset`, `total_characters` and `selection_sha256` against the assembled text; for a whole-unit read its canonical `content_sha256` identifies the same full text. Retain the same snapshot throughout. Bundle `complete: true` and `next_request: null` mean that the selected request is exhausted, including any item errors; they do not erase an error or recover a missing earlier portion. Use a method only after its complete text is available and has been read. If an edition changes, restart affected reads at the new snapshot instead of combining portions from different editions.

The application chooses no model and performs no inference for these operations. Shorter instructions, compact metadata, route comparison and selected material bundles reduce avoidable delivery work; actual savings in calls, bytes, time or client-model cost depend on the chosen readings and client behavior. Preserve source authorship, citation versions, licensing and attribution when retaining or reusing material. Compact delivery is not permission to remove those notices or to describe omitted source records as absent.

<a id="OM.G17:recover-a-successful-empty-search"></a>
## Recover an empty, restricted or rejected search

On an empty literal search, `data.situation_entries`, when present, contains two optional starting points for free-form accounts. Choose the one that helps with the original question and follow its exact reading request. These publication-wide links also appear in the material catalogue. They carry no ranking or diagnosis. If the person supplied enough context, continue directly without asking them to select a label.

Search first matches all query terms with English Porter stemming (`match_mode: "strict_and"`); when three or more meaningful English terms return no substantive hit, it relaxes to a stemmed quorum (`match_mode: "stemmed_quorum"`). Within the eligible set, results rank by distinct query terms in the title, then by any adjacent pair of query terms in either order (`strict_and`), then by BM25 and unit ID. The pair signal is yes/no: it does not require the submitted word order. Search does not infer synonyms, and its order does not establish that the first result fits the operating question. A timeout, permission error, unavailable service or `snapshot_mismatch` response is a failed request, not a successful empty result. Resolve the reported failure or disclose it; for a changed snapshot, obtain the current edition and restart affected discovery instead of carrying an old cursor forward.

On the first search page, inspect `data.question_routes` when present, including when literal matches exist. Each card names a decision, a question to distinguish the cases, and the work product each conditional choice can supply. For example, someone asking about time spent on internal tools might need to reconstruct missing effort or decide whether to invest in better tooling. Use the supplied observation or ask the distinguishing question when it matters. Read the applicable method using its pinned request. The card's own request opens the corresponding question in the guide. These editorial routes count separately from literal hits, and their method choices respect the active topic and kind.

When a first search returns no literal hits, or a plain-language question lacks a matching decision card, look for `data.browse_questions`. An input rejected at the execution limit can supply the same directory in `error.browse_questions`. These are reader choices from the whole publication. Choose a question only if it fits the decision, then use its full method link. A directory entry is independent of the search ranking and active filters.

An empty successful search includes `data.recovery`: the original query, active filters and explicit next requests pinned to the same snapshot. Choose a relevant action rather than execute every suggestion. A retry without filters retains the query. English wording suggestions come from a small authored vocabulary; they may also appear beside nonempty results when the query matches that vocabulary. They never change the submitted query or establish a diagnosis. Their dictionary version and digest identify a serving-release resource separately from the corpus snapshot. The available question routes depend on which guides and sections are present in that snapshot.

For the profile topics `software-operations` and `case-transaction`, inspect `data.filter_context` even when a search returns results. Each topic locates a guide that leads to methods across operating topics. The context identifies the available guide and offers an explicit `retry_without_profile_filter` request. That request keeps the query, kind, effective `detail_level`, limit and snapshot, and removes the topic and cursor. Use it when the profile filter excludes the methods you need. Changing the filter starts a new search, so an earlier cursor cannot be carried forward. Use `software-operations` for software delivery, product and IT service decisions, and `case-transaction` for administrative decisions and executed account-state changes.

Keep an executed query within 512 Unicode characters and 32 raw alphanumeric word occurrences. The count uses sequences of Unicode letters and numbers, with underscores as separators; repeated words count toward the limit before search deduplicates them. The intake ceiling is 4,096 characters. For an otherwise valid request within that ceiling but over an execution limit, the server returns `invalid_argument` with the actual top-level snapshot. `error.details` reports the limits, received counts and `search_executed: false`. `error.recovery` preserves the original query with `effective_query: null` and provides optional shorter queries or available question routes pinned to that snapshot. Select a relevant request or formulate a shorter query explicitly; the server does not truncate or execute it for you. `error.filter_context`, when present, explains the profile and may offer its guide route, but does not repeat the invalid query without the topic. Input above 4,096 characters receives a bounded generic validation error. Reduce that input before retrying.

After an `ok` response with no results:

1. Preserve the user's original question and restate the receiving decision in a short English query. Remove incidental product names and implementation details from the public query, while retaining them in the private assessment where they matter. For example, an unclear repair request may need `work request`; an open choice of approach may need `method selection`; an uncertain receiving action may need `handoff`. Do not replace the user's technical question with an operating diagnosis.
2. Check filters. A `kind: pattern` filter excludes guides: omit it when seeking navigation, or read the operating navigation guide directly with `read_section(publication="AOM.Library", section="OM.G04", expected_snapshot=<current snapshot>)`. Read G04 in full; if this subset lacks it, inspect the available guide catalogue and report the limit. Use its conditional candidates, not an automatic problem-to-diagnosis mapping. If a known candidate ID is available, read it directly rather than keep guessing keywords.
3. Keep the same snapshot during recovery. Normally one shorter query and one genuinely different formulation or filter correction are sufficient before inspecting the contents. This is a bounded default, not permission for an endless synonym loop. Stop when a full candidate fits the requested result, the relevant contents show a library gap, or a specific missing fact prevents selection. Disclose the limit and use an adequate external method when needed.

A nonempty but irrelevant result is also insufficient: check its actual question and conditions before applying it. Finding P02 does not prove a bad request; finding P15 does not prove lost work. Short adequate requests, qualified existing results and owned queues remain valid positive evidence.

<a id="OM.G17:when-to-use-fpf-tools"></a>
## When to use FPF Tools

FPF Tools is an optional second MCP connection in the user's assistant. Start with the operating result AOM can supply. Consult FPF when you can name a further question, the method that can answer it, and how its answer changes the work product. If the only gap is an enterprise fact, go to the person or record that could establish it. To find who received yesterday's handoff, for example, look for receipt, queue assignment or an acceptance event.

| What the user needs | What to obtain from the source and how to use it |
| --- | --- |
| Put an operating problem into words before choosing a remedy. | Use [C.22.2 ProblemCard](https://fpf.tools/C.22.2) to help the user identify whose work is affected, under what conditions, what they needed and what was observed. Offer a case-specific first formulation and ask them to reword the part that would change the inquiry. |
| Contrast rival problem formulations or record deferred boundary exclusions when a fix is contested. | When a request smuggles in a preferred remedy, bundles unrelated complaints or leaves an external dependency outside the immediate step, use [PSDA.1](https://fpf.tools/PSDA.1) to compare materially different problem frames and [PSDA.2](https://fpf.tools/PSDA.2) to record deferred exclusions (`outside for now` versus `irrelevant`) and reopen triggers alongside [C.22.2](https://fpf.tools/C.22.2). P02 supplies the AOM thin-stop framing and option quarantine. |
| Construct and challenge a causal model when queue persistence, feedback loops or sample selection distort diagnosis. | When a backlog stays high after an outage ends, incident-only or AI-showcase samples introduce collider bias, or rival mechanisms fit the same aggregate chart, use [C.28.CM](https://fpf.tools/C.28.CM) to separate onset, persistence, amplification and selection paths, and [RMP.5](https://fpf.tools/RMP.5) to separate historical description, causal contribution and next-period transfer. P06 and P04 supply the local AOM checks. |
| Verify where a consequential claim came from. For a bibliography link alone, G08 already supplies the citation. | For a counted unit, check [OPS.3](https://fpf.tools/OPS.3) against the [pinned OPS.3 and OPS.Reference §4 passages](../../bibliography.md#OM.G08:FPF-OPS-WORK-UNITS-9d38fbf). Attribute both requirements to that source. Give the identity rule (what counts as one and what counts as the same unit across records) and its receiving use (who uses the count for which decision). Then identify the application AOM added. G02 shows how a Jira Version record can represent the work of coordinating a release. The team decides whether to adopt that convention for its workflow. |
| Define a reusable mapping across independently governed systems. | Use [SIE.4](https://fpf.tools/SIE.4) to establish whether one team's completion event can stand for another team's acceptance event **for the specified report**. Give the analyst the event on each side, the intended use and direction, the evidence or conditions under which the mapping holds, and how to handle exceptions or an unresolved match. |
| Carry an operating finding into a decision owned by another discipline. | When finance needs to know whether released testing hours reduce expense, use [MA.2](https://fpf.tools/MA.2) to distinguish capacity made available, its next feasible use and a change in paid provision. Give the financial decision maker the comparison and the payment terms or purchasing decision still needed to support a savings claim. Use AOM alone for an ordinary scheduling question settled by the available windows. |
| Design and evaluate a change to a recurring way of working. | For a team deciding whether a revised handoff rule should become standard across shifts, use [OPS.16](https://fpf.tools/OPS.16) to compare the existing and proposed rules, the conditions and extent of a trial, the observations that would distinguish improvement from shifted burden, and who can retain, revise or stop the change. One handoff can be recovered with P15. P13 supplies an AOM method for a bounded practice trial. |
| Engineer a multi-system production or release line beyond single-flow diagnosis. | When a software or service question crosses several coupled systems—such as a running product, its release pipeline and an external publication monitor—use [SYSE.1](https://fpf.tools/SYSE.1) to keep the product system-of-interest (SoI), the creator/release system and any continuous fail-closed runtime policy gate distinct; [A.7](https://fpf.tools/A.7) to separate the physical acting system and dated work occurrence from a script or method description; [SYSE.32](https://fpf.tools/SYSE.32) (with [SYSE.41](https://fpf.tools/SYSE.41)) to distinguish promoting a verified immutable artifact from rebuilding source on another target runtime; and [C.18](https://fpf.tools/C.18) to separate exploratory trial branches (`Explore`) from delivery `WIP` (`Exploit`) while preserving per-niche client usability without averaging into one score. |

**If the FPF tools are available in this session**, use the applicable source directly for the requested work. Get the FPF library's own snapshot and read the selected full method with its `read_pattern` tool before applying it. Pin connected FPF reads to that snapshot and keep the AOM snapshot for AOM calls. For a historical claim, match the returned source revision to the one recorded in G08. If they differ, follow the pinned edition for the historical comparison. Cite the edition or passage you actually read and explain the difference it made to the user's result. Send only a public method ID or general search terms to the external service. Keep ticket keys, messages, names and business records in the client.

**If this assistant has no FPF Tools connection available**, offer the [connection instructions](https://fpf.tools/connect) once during problem framing, without waiting for the user to ask. Explain the concrete benefit in their language. For the late order, the ProblemCard can help them say whether they needed an earlier warning or an earlier delivery. Deliver the current AOM formulation and a useful next step in the same reply. Continue with AOM if they decline and leave the offer there. If a connected FPF tool fails to return the method, report the failed lookup when relevant and continue with AOM. A failed read does not establish that a connection is missing.

For the other source questions above, a link to the specific passage can serve a one-off check. Offer the connection once if the user wants the assistant to verify the source or expects repeated cross-source work. For ordinary operating work that AOM and the local evidence settle, simply answer.

The [edition and method links in G08](../../bibliography.md#OM.G08:AOM-FPF-METHOD-ROUTES-2026-12-01) distinguish the authoring basis of an AOM unit from the FPF method available for consultation today.

Authored usage instructions: Anna Lubenchenko, Applied Operations Management Handbook, CC BY 4.0. Source: https://github.com/ansea09/ai-operations-manager. License: https://creativecommons.org/licenses/by/4.0/.
