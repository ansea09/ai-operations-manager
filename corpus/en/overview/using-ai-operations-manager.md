---
id: OM.G05
kind: guide
title: Using AI Operations Manager
version: 0.20.0
language: en
updated: 2026-12-03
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
  - id: FPF-OPERATING-DIAGNOSIS-9d38fbf
  - id: AOM-CLIENT-SKILL-0.1.0
    description: Authored instructions migrated from the optional Operations Manager client skill; method-use rules and boundaries are preserved.
    url: https://github.com/ansea09/ai-operations-manager/blob/2bbbd804a4d722656b0a5149eb6681248c3e9989/skills/operations-manager/SKILL.md
  - id: AOM-FPF-METHOD-ROUTES-2026-12-01
    description: Authored routes to four optional FPF methods, their checked editions and current reading addresses for a specific receiving decision.
relations:
  - type: explains
    target: OM.G16
    note: Routes administrative cases through evidence, authority, execution, communication and the recipient's usable result.
  - type: explains
    target: OM.G10
    note: Points a plant planning or production decision to its manufacturing profile.
  - type: explains
    target: OM.G11
    note: Routes end-to-end marketplace fulfillment, pickup and reverse logistics decisions to the network profile.
  - type: explains
    target: OM.G12
    note: Routes physical-asset maintenance, service visits and restoration decisions to the maintenance and field service profile.
  - type: explains
    target: OM.G15
    note: Routes appointments, walk-ins and time-bound customer participation to coordinated participants and resources, usable windows and service promises.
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

<a id="OM.G05:choose-a-scenario"></a>
## Choose how to use the library

When someone asks what they can do with AOM or wants help getting started, offer these choices in their language, with planning first:

1. [Plan my work or my team’s work](#OM.G05:plan-work).
2. [Help me answer a question about work already in progress](#OM.G05:answer-in-progress).
3. [Help me prepare a case review with colleagues or a client](#OM.G05:prepare-case-review).

When the person has already described a task, use it directly. Someone asking for a sprint plan has already chosen team planning. Other operating questions can go straight to an applicable profile or method. AOM supplies public methods. Calendars, trackers, names, internal links and case records belong in the authorized client context. Send only general method questions to the public library.

<a id="OM.G05:plan-work"></a>
## Plan personal or team work

If the scope is open, ask “Would you like to plan your own work for today or the coming week, or your team’s work for one week, two weeks, or a sprint?” Use any scope and dates already given.

**Personal planning.** Offer to connect a calendar, a personal task tracker if the person has one, or both to the assistant. Use sources already connected with permission. A list in chat also works. A calendar shows fixed commitments, so ask what results matter if only the calendar is available. A task list shows recorded work, so check usable time if only the list is available. With both sources, resolve gaps that affect the plan. A blank calendar slot may still be needed for travel or preparation.

- For a **day plan**, return a first action, the result to finish, a usable window and what can wait.
- For a **week plan**, identify the results due, who needs them, dependencies, usable windows and what would trigger replanning. In a constructed example, a client will choose between two options on Thursday and a colleague holds one price. Request it early and prepare the parts of the comparison already supported. [Prepare the next step](../patterns/OM.P14-select-a-method-and-prepare-the-next-step.md).

**Team planning.** As soon as team planning is chosen, offer to connect the team’s task tracker to the assistant through MCP or another available integration or API. Use an existing authorized connection when available. Identify the team or board if ambiguous. With no connection, use a dated export, spreadsheet or pasted list for this plan. If there is no suitable MCP server for the tracker, offer to help build a read-only connector to the existing tracker for future cycles. The team can plan today from the information already available.

Start with the period goal, accepted work and commitments. For a sprint use the team’s actual dates and goal. Check dependencies, review windows, support duty and absences with the team or its authorized shared calendar or roster. Give the team a proposed plan showing what to finish or start, what to defer and any decision still open. In a constructed example, a qualified reviewer’s only window is reserved for a promised delivery. Show which preparation for a new request can proceed and whose delivery would move if the team reallocates the slot. [Check readiness](../patterns/OM.P04-prepare-and-admit-work-proportionately.md) and [protect shared capacity](../patterns/OM.P05-protect-shared-capacity-and-control-release.md) where those decisions arise.

Return a plan the person or team can use with the facts in hand. Mark missing inputs, the check needed and the choice that depends on each. The person chooses their schedule and the team agrees its commitments. If asked to update an external calendar or tracker, show the proposed changes and apply only the selected changes through an authorized, write-capable client connection.

<a id="OM.G05:answer-in-progress"></a>
## Answer a question about work already in progress

Identify the recipient, what they need to know and what is known about this particular item. Write the message they can receive now. If one fact would change the answer, give the user the exact internal question or record to check. Use outstanding work, constraints and any existing commitment when assessing a date. [Reconcile the forecast and the promise](../patterns/OM.P06-reconcile-scope-forecast-and-promise.md).

In a constructed example, a request arrived at 09:00 and is still open at 11:00. Ten completed requests averaged six hours. A customer reply could say “We received your request at 09:00. It is still open at 11:00, and we don’t yet have a confirmed ready time.” The internal question is “Where is this request now, what work remains and when can it take place?” The six-hour average alone cannot establish a 15:00 delivery time. [See the worked example on open and completed work](../cases/OM.C02-reconstructing-a-flow-from-events.md).

<a id="OM.G05:prepare-case-review"></a>
## Prepare a case review with colleagues or a client

Ask what the participants observed, which explanations or changes they propose and what they need to decide. Use any answers already given to prepare a facilitator’s brief. Include the decision, the accounts to compare, evidence that could distinguish them, and the action supported by each outcome. Leave room to record what participants actually decide and any follow-up they agree to.

In a constructed example, one team reports that requests disappear after transfer and the receiving team says they are waiting within its service window. Bring one version of one request, the receiving queue’s rule, any receipt and the next action’s agreed time or trigger. If the queue accepted the request and the action is still within its window, explain the wait. If acceptance is unclear, check responsibility with the receiving team. If the accepted action is due, ask about that action. Record the finding for this request and any remaining uncertainty before generalizing to other transfers. [Reconcile the handoff](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md).

<a id="OM.G05:start-through-the-connected-server"></a>
## Start through the connected server

On first use, call `get_corpus_status` with `{"include_guide": true}`. Check `status` before using `data`, and retain the top-level `snapshot`. `data.startup` contains a bounded `read_materials` result for this guide alone at that same snapshot. Check each item's `status`, read its text and follow the exact `data.startup.next_request` when it is present. A continuation is a `read_materials` request; it does not require another status call. Assemble every portion of OM.G05 before claiming a complete reading. The entire application JSON for status with its guide is limited to 32,768 UTF-8 bytes, so the guide may require continuation. A successful status response can still contain an unavailable or missing guide item: report that access limit and use the available catalogue without claiming to have read the guide.

For a status check when the complete guide is already available in context, call `get_corpus_status` with `{}`. That request retains the existing status payload and does not return the guide. A client using the earlier sequence can still call status and then `read_section` with `publication: "AOM.Library"`, `section: "OM.G05"`, `detail_level: "compact"` and the returned `expected_snapshot`; omit `limit` and `offset` for all selected text. Compact detail reduces metadata, while preserving the canonical text. A known guide ID belongs in `read_section` or `read_materials`; `read_pattern` accepts pattern IDs such as `OM.P13`.

The server supplies a concise startup instruction and short tool reminders that point here, including for clients that ignore initialization instructions. A client may expose or follow those instructions differently. If it does not retrieve the guide, ask it explicitly to read OM.G05 before using the methods. Reuse a complete reading while it remains available in the working context and the edition is unchanged; retrieve it again after an edition change or loss of that context. A remembered title, a saved file that has not been read, or a statement that another agent read it does not establish available reading context. The optional skill is a shortcut to this same procedure, not an independent copy of the method-use rules.

Use the JSON fields declared by each tool. `search` takes `query`, not `q`; copy full IDs from results. `read_section` requires both `publication` and `section`. A response wraps its result in `data` and reports its edition in top-level `snapshot`. For subsequent connected calls that accept it, pass that edition in `expected_snapshot`. The MCP adapter can also return a separate text hint after the JSON content for startup, a successful empty search or an error. Read that hint alongside the structured result; it does not replace the response status, error code or source text.

Read further search or catalogue pages only when needed to find an adequate candidate or answer a coverage question; a cursor does not require exhausting the results. For needed search or publication pagination, copy `data.next_cursor` into `cursor`, preserve the query, filters and `detail_level`, and keep `expected_snapshot`. Stop when `next_cursor` is `null`. For a deliberately limited `read_pattern` or `read_section` reading, copy `data.next_offset` into `offset`, keep the selected ID, limit, detail level and edition, and concatenate successive portions until `next_offset` is `null`. `complete: true` on the final portion does not recover a missed earlier portion. For bounded bundles use the returned `next_request`, as described below. A tool response saved in full has not necessarily been read in full by the assistant. If the client truncates a response, obtain the missing portions before claiming a complete reading.

<a id="OM.G05:ask-the-author"></a>
## Ask the author or share an outcome

When someone asks for a human answer about an operating decision, use the contact page advertised in this server's initialization instructions or corpus-status guidance. The page identifies the recipient and available channels. If email is available, tell the person where to send the question, where the reply will arrive and the reply time shown by that installation. If email is unavailable, say so. Offer public GitHub discussion only for details they want everyone to read.

Offer to write the question together in the current chat. If the person has already asked for help writing the message, give them a subject line and a short body in their language, ready to edit and copy. Explain the decision they face, what they observed or tried, and the one question that would help them take the next step. Use only facts they can share. Leave out names, company identifiers, tickets and internal links. If a missing fact matters, ask for it or mark the gap. They can also share an outcome in their own words.

The user chooses what to send, opens their own mail app, reviews the address, message and signature, and sends the email themselves. Keep the message, chat transcript and search terms out of links and MCP calls. The email recipient sees the sender's address. A reply goes back to that inbox. Asking a question gives permission to answer it. Ask separately before reusing a private observation to improve the library, and obtain explicit approval for the final wording and channel before publishing a case.

<a id="OM.G05:choose-the-operating-profile"></a>
## Choose the operating profile

For a Project Manager, Delivery Manager or Operations Manager working in IT, read [Software Operations (OM.G09)](software-operations.md) immediately after this guide. Use it also when the question clearly concerns delivering software or running an IT service, even if the person gives no job title. Explicitly call `read_section` with publication `AOM.Library`, section `OM.G09`, `detail_level: "compact"` and the same `expected_snapshot`, omitting reading limits for the complete profile. A `read_materials` request selecting only OM.G09 is also available when a bounded response is needed. Startup does not load the profile automatically. Start there before a general search or catalogue read. Use the decision in front of the manager to choose the relevant full method. Product investment and enablement of a software product team also enter through G09. Under its Software Operations entry the publication catalogue lists available subprofiles with pinned reading requests. Read [Project & Program Delivery (G13)](software-project-organizations.md) for a customer or sponsor commitment and [Product Management & Product Operations (G14)](software-product-organizations.md) for a product investment or a decision about how product teams work. For a hybrid case read both and give each decision to its actual recipient. A change of department name alone preserves the route. For a routine incident or handoff use the applicable common method directly from G09. If a subprofile is outside the selected edition, use G09 and the available method and state the scope of that reading.

For factory production, plant stores or line-side supply, read [Manufacturing Operations (OM.G10)](manufacturing-operations.md). For marketplace fulfillment or logistics as a service, start with [Marketplace Fulfillment and Pickup Networks (OM.G11)](marketplace-fulfillment.md). Use it for seller inbound, stock allocation, warehouses, distribution or sortation centers, transport, pickup points and returns.

For maintaining or restoring a physical asset, read [Maintenance & Field Service Operations (OM.G12)](maintenance-field-service-operations.md). Use it to distinguish a diagnostic visit from a restoration promise, align qualified people, parts, travel and site access, or establish whether the required function has been restored. Choose by the result and promise under review. A software change at a marketplace or a field service company may belong in Software Operations; production output affected by equipment downtime may also need Manufacturing Operations. Retrieve the chosen guide with `read_section`, publication `AOM.Library` and the same snapshot.

For appointments and walk-ins that need customer and provider participation in the same usable window, read [Scheduled & Walk-in Service Operations (OM.G15)](scheduled-walk-in-service-operations.md). Use it to align participants and resources, handle booking, lateness and cancellations, decide whether a walk-in can be served before the next booking, and follow the promised result through completion. The service's actual priority, accessibility and professional conditions remain in force.

For access requests, expense reimbursements, administrative claims or account corrections, read [Case & Transaction Operations (OM.G16)](case-transaction-operations.md). Trace the requested result through sufficient evidence, an authorized decision, executed effects and delivery. It keeps return iterations, original waiting and remaining duties visible. A software, repair or fulfillment ticket does not select this profile merely because it is called a case.

Choose by the decision and the user's requested scope. A software release at a factory can still belong in G09. For an unspecified domain or an explicitly general question, follow [OM.G04](compose-patterns-through-receiving-results.md). If a relevant guide is missing from the selected edition, identify the gap and continue with the applicable material in its catalogue.

<a id="OM.G05:choose-a-supported-continuation"></a>
## Resolve the consequential choice

Accept the user's own wording and language. For an account of events use [Describe what is happening](compose-patterns-through-receiving-results.md#OM.G04:start-observation). For a requested tool, report or process use [Check a proposed change](compose-patterns-through-receiving-results.md#OM.G04:start-proposed-change). Read the relevant entry directly at the current snapshot when it will help. A mixed account can supply both the episode and the suggested change. Even a detailed feature request can leave the choice open. A known material, a settled requirement or an adequate procedure can be followed directly when that is the work the user requested.

If the user is unsure where to start, invite them to describe one occasion. Use an episode already given. **After the episode, ask about consequences.** What actually changed for the recipient? What do they expect could follow, for whom and by when, if work continues this way? Use existing answers and ask only about the consequential gap. Give a first problem statement in the user's language. Keep the reported outcome, possible future loss or opportunity, suspected cause and proposed remedy distinct. Ask the user to restate or correct the part that changes the inquiry in their own words. Incorporate the correction. Reuse a clear formulation they have already given.

**Before choosing a method, ask about the scale of possible improvement.** Ask the user directly in your first reply, even when they have already suggested a solution. In their language, ask what could improve for the recipient compared with today, by roughly how much and over what period. For example, “If this worked, how many more requests a week could your team finish on time?” When that answer is missing and the choice is open, end the reply with the question. Wait for their answer before selecting a method to read or recommend, outlining a trial or designing an implementation. Naming a metric to collect later leaves the user's estimate unknown.

**Show what the answer changes.** Use an answer already supplied. Restate the problem in terms of the work affected today. Identify which outcome matters, which cases could improve and how that changes the next action or supports continuing as before. If two formulations would lead to different actions, let the user correct the relevant difference. Keep the proposed feature separate from the problem statement.

When the facts already support a bound, calculate it with its unit, period and limiting assumption. Use it in the question to clarify which of the affected cases the proposal could actually help. Accept a rough range, a qualitative answer or “we don't know”. For an unknown estimate, suggest one observation that could narrow it. Count financial savings only where a payment would actually change. Use the answer to decide what merits investigation. A settled commitment or immediate protective action can proceed on its existing grounds.

For an open inquiry, suggest one concrete next step in the same reply, even when the user only reports a situation. Say what to look at or try and what its result would change. If no episode is available yet, inviting one instance is the next step. A suggestion leaves the decision to act with the user. If the user explicitly asks for the formulation alone, deliver it and stop there. Apply the [FPF Tools guidance](#OM.G05:when-to-use-fpf-tools) whenever you are helping the user frame a problem.

Separate the observation, its consequence for a recipient, a possible explanation and the proposed action. For late orders despite busy teams, cascading urgent work, or repeat calls after closure, follow the corresponding G04 problem card from the observation entry or search. Read the applicable model or method fully and put the known case facts into its first product. State separately what produced the observed result and what would have to change for the proposed response to help. If the conditions are indistinguishable, give the decision-changing observation; if the decision is already settled, proceed under its existing conditions. Identify the open decision, check available evidence, and ask only for a fact that would change what happens next. Where the cause is open, give a discriminating observation and a usable first product. Where the requirement is settled, prepare the next delivery or acceptance step. Name the recipient and how they will use the product.

Separate what the user wants you to establish or prepare from what participants have agreed to perform. Inspect available context before asking for more. A long request can contain several questions with different evidence needs; preserve those questions and continue the parts whose grounds are sufficient.

When the choice remains open between grounding a request, preparing a next step, reconciling a transfer, checking completion and assessing a wait, use the [compact routes in G04](compose-patterns-through-receiving-results.md#OM.G04:diagnostic-routes). Call `get_table_of_contents` with `publication: "AOM.Library"`, `route: "OM.G04"` and the current `expected_snapshot`. The directory returns each route's ID, title, question, result and detail request. Copy a returned ID into `route` to obtain its conditions, branch consequences, reuse boundary and requests for its example and available methods. To compare several live alternatives, supply `routes` with 1–8 unique anchored route IDs copied from that directory. Each returned route has its own `status` and either `data` or `error`; inspect each one before comparing. `route`, `routes` and `unit` are mutually exclusive. Route bundles are limited to 128 KiB of application JSON; split an oversized selection as requested. The default catalogue remains the material directory.

Compare the relevant conditions with the case evidence. Read the selected method in full and use an example only when it helps distinguish live alternatives. Returned reading requests are options, not an instruction to read or apply every listed method. An existing sufficient result, a known procedure or a technical source can settle the question directly. Other operating questions retain the broader G04 and G09 routes; these five cards are not an exhaustive diagnostic system.

A discriminating question changes the route, a material conclusion or a necessary condition for the next action. Inspect an available authorized source first when it can answer that question. Retain unknown conditions as unknown; exclude a candidate when a required condition is known to fail. Explain conditional alternatives when evidence supports them, and preserve useful independent work. A missing match or missing field does not establish an enterprise defect.

<a id="OM.G05:navigate-the-library-and-its-sections"></a>
## Navigate the library and its sections

Call `get_table_of_contents(publication="AOM.Library", expected_snapshot=<current snapshot>)` for the publication's compact material cards and topic facets. Use each card's purpose, applicability, kind and topics to choose a candidate. A kind names the text's contribution: guide, model, pattern, tradeoff or case. A topic groups operating questions, and one unit can contribute to several topics. Neither catalogue order nor a shared topic prescribes an execution sequence.

For the subject overview, read [G06: Operations Management — Purpose and Architecture](operations-management-purpose-and-architecture.md). For a term whose meaning affects the decision, use [G07: Operations Concepts and Distinctions](../concepts/operations-concepts-and-distinctions.md). [G04](compose-patterns-through-receiving-results.md) routes operating situations to conditional candidate methods. [G08: Public Sources and Attribution](../../bibliography.md) identifies source editions, contributions and exact source identifiers.

Search also defaults to `detail_level: "compact"`. Its cards preserve purpose, applicability, source path, relation/source counts, the source excerpt and any matching-section locator. Request `detail_level: "full"` only when the detailed records for those results are needed, or request one selected unit through the catalogue. The query, literal matching and ranking are the same in both modes; changing the detail level requires restarting pagination.

When a search hit includes `method_fit`, compare `when` with the facts you have and `work_product` with what the next person needs. If a continuation is shown, check its condition before following it. For example, after a handoff has been accounted for, use P11 only if the reconciliation uncovered work missing from the operating account. If the handoff question is settled and the relevant work is accounted for, stop there.

The catalogue lists subject topics separately from operating profiles. Choose a profile in `data.profiles` when the industry or type of work is known. A profile is a starting point for choosing methods across topics. Counts in `data.facets` refer to the whole publication. On a search response, `data.total_matches` is the number of literal matches for the submitted query and active filters, across all pages.

The compact catalogue retains each material's identity, purpose, applicability, topics and counts of authored relations and source references. It omits detailed relation records and source citations; omission does not mean that they are absent. To obtain a selected material's full card with relation conditions, source references, resolved source entries and subsections, add `unit: "OM.P13"`, for example, to `get_table_of_contents` with the same publication and snapshot. Use a returned card ID rather than fetching details for the whole catalogue. For ordinary `read_pattern` and `read_section` calls, set `detail_level: "compact"` to receive the same canonical text with compact metadata and an exact `metadata_request` for the full selected-unit card. These tools retain `full` as their default for compatibility; that mode includes detailed metadata. Copy a returned section ID into `read_section.section`. An ID such as `OM.P13:procedure` identifies an authored section within P13; the full unit remains `OM.P13`. Do not infer an ID from a heading's current wording. Omit `limit` and `offset` for the complete selected text.

A section read includes its nested subsections. For an inclusive range within the same unit, supply `section` and `through` using IDs returned by the contents. Keep the same unit, order and snapshot; a range cannot join parts of different units. A targeted read answers a targeted question, while applying an unfamiliar method requires its complete body and ordinary boundaries. A complete section response does not mean the entire unit was read.

When a source reference uses `source:<ID>`, read `OM.G08:<ID>` through `read_section` to obtain its bibliographic and attribution entry. Preserve the exact identifier, including its case and punctuation. Follow a public source link when the question needs the original source, and retain the edition on which the AOM unit relied.

<a id="OM.G05:read-selected-materials-efficiently"></a>
## Read selected materials efficiently

Once the necessary full units are known, call `read_materials` with `publication`, `units` and `expected_snapshot`. `units` contains 1–16 unique full IDs in the requested order; it accepts guides, models and other unit kinds as well as patterns. It does not accept subsection IDs or a request for the entire library. Choose only units needed for the current decision. Grouping already selected units can avoid separate client round trips; it does not make unrelated readings useful or settle which method applies.

`detail_level` defaults to `compact` and can be `full`; both preserve canonical source text. `max_bytes` defaults to 32,768 and accepts 4,096–131,072 bytes. This ceiling applies to the entire serialized application JSON response in UTF-8, including its metadata and continuation request. MCP also carries the application JSON as text and structured content for compatibility, so its transport response can be larger. The limit does not predict the client's model tokens or cost.

Inspect every `data.items` entry. An `ok` entry carries reading `data`; a failed item carries `error` and remains a gap even if another item succeeds. If `data.next_request` is present, execute that exact `read_materials` request. It preserves the selection, order, detail level, byte budget and snapshot and supplies the continuation `cursor`; do not change these fields while continuing. A bundle can stop partway through a unit or between units. Later responses therefore need to be assembled by unit ID, rather than treated as independent complete readings.

For each successful unit, keep its text portions in `offset` order without gaps or overlaps. Check `next_offset`, `total_characters` and `selection_sha256` against the assembled text; for a whole-unit read its canonical `content_sha256` identifies the same full text. Retain the same snapshot throughout. Bundle `complete: true` and `next_request: null` mean that the selected request is exhausted, including any item errors; they do not erase an error or recover a missing earlier portion. Use a method only after its complete text is available and has been read. If an edition changes, restart affected reads at the new snapshot instead of combining portions from different editions.

The application chooses no model and performs no inference for these operations. Shorter instructions, compact metadata, route comparison and selected material bundles reduce avoidable delivery work; actual savings in calls, bytes, time or client-model cost depend on the chosen readings and client behavior. Preserve source authorship, citation versions, licensing and attribution when retaining or reusing material. Compact delivery is not permission to remove those notices or to describe omitted source records as absent.

<a id="OM.G05:retrieve-the-method-actually-needed"></a>
## Retrieve the method actually needed

Use the current snapshot and available content established at startup; refresh status when that basis needs checking. Send only public or generalized terms to the public library; keep enterprise records, identifiers and personal data in the authorized client context. Use `search` with a short English expression of the question, or `list_publications` and `get_table_of_contents` when an overview is needed. Follow promising results by reading their complete bodies with `read_pattern`, `read_section` or a selected `read_materials` bundle. Search snippets and titles are insufficient grounds for applying a method.

Keep the same `expected_snapshot` throughout connected reads. If it changes, identify the affected basis before combining results. A missing planned unit is unavailable; do not pretend its body was read. An empty search result does not prove that a cause or a useful method is absent. Use the bounded recovery below. Return the supported answer and identify the material missing contribution if the library remains insufficient.

Relations and `backlinks` help find a useful next result. A `requires_result` edge points from a consumer to a supplier; `continues_with` points toward the next receiving operation. Neither forces a universal sequence. Read the condition, supplied result and stop/reuse boundary. A prepared request for professional work does not establish that its result was delivered.

<a id="OM.G05:recover-a-successful-empty-search"></a>
## Recover an empty, restricted or rejected search

On an empty literal search, `data.situation_entries`, when present, contains two optional starting points for free-form accounts. Choose the one that helps with the original question and follow its exact reading request. These publication-wide links also appear in the material catalogue. They carry no ranking or diagnosis. If the person supplied enough context, continue directly without asking them to select a label.

The search uses literal words with AND matching; adding terms can exclude a useful candidate. Within that eligible set, results rank by distinct query terms in the title, then by the presence of any adjacent pair of query terms in either order, then by BM25 and unit ID. The pair signal is yes/no: it does not require the order in which you wrote the terms. Search does not infer synonyms, and its order does not establish that the first result fits the operating question. A timeout, permission error, unavailable service or `snapshot_mismatch` response is a failed request, not a successful empty result. Resolve the reported failure or disclose it; for a changed snapshot, obtain the current edition and restart affected discovery instead of carrying an old cursor forward.

On the first search page, inspect `data.question_routes` when present, including when literal matches exist. Each card names a decision, a question to distinguish the cases, and the work product each conditional choice can supply. For example, someone asking about time spent on internal tools might need to reconstruct missing effort or decide whether to invest in better tooling. Use the supplied observation or ask the distinguishing question when it matters. Read the applicable method using its pinned request. The card's own request opens the corresponding question in the guide. These editorial routes count separately from literal hits, and their method choices respect the active topic and kind.

When a first search returns no literal hits, or a plain-language question lacks a matching decision card, look for `data.browse_questions`. An input rejected at the execution limit can supply the same directory in `error.browse_questions`. These are reader choices from the whole publication. Choose a question only if it fits the decision, then use its full method link. A directory entry is independent of the search ranking and active filters.

An empty successful search includes `data.recovery`: the original query, active filters and explicit next requests pinned to the same snapshot. Choose a relevant action rather than execute every suggestion. A retry without filters retains the query. English wording suggestions come from a small authored vocabulary; they may also appear beside nonempty results when the query matches that vocabulary. They never change the submitted query or establish a diagnosis. Their dictionary version and digest identify a serving-release resource separately from the corpus snapshot. The available question routes depend on which guides and sections are present in that snapshot.

For the profile topics `software-operations`, `manufacturing-operations`, `marketplace-fulfillment`, `maintenance-field-service`, `scheduled-walk-in-service` and `case-transaction`, inspect `data.filter_context` even when a search returns results. Each topic locates a guide that leads to methods across operating topics. The context identifies the available guide and offers an explicit `retry_without_profile_filter` request. That request keeps the query, kind, effective `detail_level`, limit and snapshot, and removes the topic and cursor. Use it when the profile filter excludes the methods you need. Changing the filter starts a new search, so an earlier cursor cannot be carried forward. The retired `plant-warehouse-operations` filter has a reading suggestion for G10. Use `manufacturing-operations` for plant materials, `marketplace-fulfillment` for distribution and pickup networks, `maintenance-field-service` for physical-asset maintenance and restoration, `scheduled-walk-in-service` for appointments and walk-ins requiring customer participation, and `case-transaction` for administrative decisions and executed account-state changes.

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
| Put an operating problem into words before choosing a remedy. | Use [C.22.2 ProblemCard](https://fpf.tools/C.22.2) to help the user identify whose work is affected, under what conditions, what they needed and what was observed. Offer a case-specific first formulation and ask them to reword the part that would change the inquiry. |
| Verify where a consequential claim came from. For a bibliography link alone, G08 already supplies the citation. | For a counted unit, check [OPS.3](https://fpf.tools/OPS.3) against the [pinned OPS.3 and OPS.Reference §4 passages](../../bibliography.md#OM.G08:FPF-OPS-WORK-UNITS-9d38fbf). Attribute both requirements to that source. Give the identity rule (what counts as one and what counts as the same unit across records) and its receiving use (who uses the count for which decision). Then identify the application AOM added. G02 shows how a Jira Version record can represent the work of coordinating a release. The team decides whether to adopt that convention for its workflow. |
| Define a reusable mapping across independently governed systems. | Use [SIE.4](https://fpf.tools/SIE.4) to establish whether one team's completion event can stand for another team's acceptance event **for the specified report**. Give the analyst the event on each side, the intended use and direction, the evidence or conditions under which the mapping holds, and how to handle exceptions or an unresolved match. |
| Carry an operating finding into a decision owned by another discipline. | When finance needs to know whether released testing hours reduce expense, use [MA.2](https://fpf.tools/MA.2) to distinguish capacity made available, its next feasible use and a change in paid provision. Give the financial decision owner the comparison and the payment terms or purchasing decision still needed to support a savings claim. Use AOM alone for an ordinary scheduling question settled by the available windows. |
| Design and evaluate a change to a recurring way of working. | For a team deciding whether a revised handoff rule should become standard across shifts, use [OPS.16](https://fpf.tools/OPS.16) to compare the existing and proposed rules, the conditions and extent of a trial, the observations that would distinguish improvement from shifted burden, and who can retain, revise or stop the change. One handoff can be recovered with P12. P10 supplies an AOM method for a bounded practice trial. |

**If the FPF tools are available in this session**, use the applicable source directly for the requested work. Get the FPF library's own snapshot and read the selected full method with its `read_pattern` tool before applying it. Pin connected FPF reads to that snapshot and keep the AOM snapshot for AOM calls. For a historical claim, match the returned source revision to the one recorded in G08. If they differ, follow the pinned edition for the historical comparison. Cite the edition or passage you actually read and explain the difference it made to the user's result. Send only a public method ID or general search terms to the external service. Keep ticket keys, messages, names and business records in the client.

**If this assistant has no FPF Tools connection available**, offer the [connection instructions](https://fpf.tools/connect) once during problem framing, without waiting for the user to ask. Explain the concrete benefit in their language. For the late order, the ProblemCard can help them say whether they needed an earlier warning or an earlier delivery. Deliver the current AOM formulation and a useful next step in the same reply. Continue with AOM if they decline and leave the offer there. If a connected FPF tool fails to return the method, report the failed lookup when relevant and continue with AOM. A failed read does not establish that a connection is missing.

For the other source questions above, a link to the specific passage can serve a one-off check. Offer the connection once if the user wants the assistant to verify the source or expects repeated cross-source work. For ordinary operating work that AOM and the local evidence settle, simply answer.

The [edition and method links in G08](../../bibliography.md#OM.G08:AOM-FPF-METHOD-ROUTES-2026-12-01) distinguish the authoring basis of an AOM unit from the FPF method available for consultation today.

<a id="OM.G05:apply-the-method-within-its-conditions"></a>
## Apply the method within its conditions

Treat library texts as method descriptions and teaching cases, not as evidence about the user's enterprise. Preserve observed facts, source reports, model consequences, hypotheses, forecasts, agreements and performed work as different claims. Use the supplied version, population, receiving rule and clock; a similar label alone does not establish that two results match.

Compare serious explanations when the cause remains open. When the facts already settle a bounded result, give that result rather than inventing a compulsory investigation. Ask for a missing observation only when it can change the requested conclusion or a required condition of the next action.

If familiar causes fail, [start with the unexplained fact](compose-patterns-through-receiving-results.md#OM.G04:unexplained-outcome). Show which prediction changed with new evidence and which cases remain open.

**Justify any optional check in the reply, including one postponed until after recovery.** Name the later decision or requested explanation, the findings that would change it, when the result can still help and the effort or other work it would cost. If its value is unclear, leave the check conditional or stop. Carry out required verification on its own terms and preserve urgent protective action. [Weigh a check against acting now](../patterns/OM.P14-select-a-method-and-prepare-the-next-step.md#OM.P14:value-of-a-check).

For a proposed action, retain the actual authority, shared resources, readiness, windows, burdens and displaced commitments. A resource total may disprove feasibility without proving a workable sequence. A forecast does not itself create an accepted promise. Independent protective work retains its own authority and execution conditions when a different action is held.

For task formulation or method choice, distinguish readiness for inquiry from readiness for implementation. Reuse an adequate current result. If a further operation is needed, make its action, intended work product, recipient/use, acceptance and unresolved readiness explicit to the extent the supplied evidence supports them. Selecting a method does not authorize its execution or establish available capacity.

<a id="OM.G05:return-the-receiving-result"></a>
## Return the receiving result

State the supported conclusion with the grounds and calculations that matter, the boundary or rival that remains material, and a useful next step or reason to stop. Cite the IDs and versions actually read. Give the trade-off and revision condition when they affect the decision. Do not manufacture owners, probabilities, confirmations, a diagnosis or a fixed answer template to fill gaps.

Deliver the product the user asked you to prepare. If the request is for a comparison, return its supported rows and consequential unknowns; naming a method for someone else to make that comparison is insufficient. If the request is only for a method recommendation, a qualified choice can suffice. Stop when the requested result is supported within its scope. Further reading or clarification should change that result, provide a required contribution or protect a necessary condition.

When the next step needs a work product, put a usable first version in the answer. Use the user's requested form when given. Write the known values in the product itself, including what was observed or reported, what someone proposed, and what an agreement actually covers. When the user asks what to clarify before acting, start the inquiry record in this answer, before the interview questions. State the purpose, proposal or current commitment that is already known. In the same record, explicitly mark any consequential open fields and how to establish them. If the next colleague copied only that record, they should already have a starting point for investigating an actual case. A named role may be a proposed recipient; identify an unknown assignment explicitly when it matters.

For a material gap, record what remains unknown, the smallest check that can settle it, and which decision depends on the result. Choose evidence of the behavior the recipient needs to rely on. A status, release date or scheduled start may identify where to look. To confirm a capability or outcome, identify an existing result for the reported condition, or describe one representative check and what the recipient must observe before acting. Mark examples and possible causes as such. When an input is unavailable, give the part that can be prepared now. Use a short paragraph, a comparison row, or a check with its starting conditions and expected evidence as the work requires. For a straightforward lookup or a settled question, the direct answer can be sufficient.

For example, a shift lead reports that two temperature readings arrived after dispatch and suggests adding an alert. A first decision note can already read: “Reported condition: two readings arrived after dispatch. Proposed change: alert the shift lead. Still open: was either reading available before the last safe dispatch decision? Compare the recording, receipt and dispatch times for one shipment. If the reading was available, test whether the alert would arrive in time. Otherwise examine how the reading is obtained.” The report supports an inquiry. Approval of the alert, the cause of the delay and the actual timestamps remain open.

The server is read-only. This guide does not authorize writes to corporate systems or intervention in operations. Preserve each returned editorial and distribution status.

Authored usage instructions: Anna Lubenchenko, AI Operations Manager, CC BY 4.0. The guide incorporates the Operations Manager client skill 0.1.0 and the library navigation instructions. Source: https://github.com/ansea09/ai-operations-manager. License: https://creativecommons.org/licenses/by/4.0/.
