---
id: OM.G05
kind: guide
title: Using AI Operations Manager
version: 0.21.6
language: en
updated: 2026-12-08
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
  - type: explains
    target: OM.G17
    note: Detailed MCP retrieval, search recovery and FPF routing.
---

# Using AI Operations Manager

Use this guide when applying the library to a user's question. It is the canonical usage instruction for the server and the optional client skill. A compatible MCP connection supplies access to this text; no separate skill installation is required. The client's governing instructions and the user's authorized scope continue to apply. Receiving this text does not grant authority to act on an enterprise.

Start with the result the user needs and its recipient, scope and time window. A request may need a bounded assessment, a calculation, a better question, a prepared next step or an operating choice; it need not require an intervention.

This guide (`OM.G05`) is a navigation router only—never answer an operating question from `OM.G05` alone. Before writing a first-turn work product or an inquiry record, always retrieve and read the applicable profile or navigation section (`OM.G09`, `OM.G07`, `OM.G04`, or another domain profile) or the complete applicable method at the current `expected_snapshot` using `read_materials`, `read_pattern` or `read_section`. After completing that required reading, deliver a usable work product or populated inquiry record in your first reply from the facts in chat, marking consequential assumptions and missing inputs explicitly without blocking on external tool connections.

<a id="OM.G05:choose-a-scenario"></a>
## Choose how to use the library

When someone asks what they can do with the Applied Operations Management Handbook (AOM) or wants help getting started, offer these five core entry points in their language, with planning and diagnosis first—or inspect `data.scenarios` in `get_table_of_contents(publication="AOM.Library", expected_snapshot=...)` for the complete catalogue of 35 core, role-based and industry scenarios (also available as `/aom-<id>` MCP prompts):

1. **Diagnose a stalled work case** (`/aom-diagnose-case`) — separate observed facts, recipient impact and one discriminating check ([start from an observation](compose-patterns-through-receiving-results.md#OM.G04:start-observation)).
2. [Plan my work or my team’s work](#OM.G05:plan-work) (`/aom-plan-day`) — protect capacity around fixed commitments, usable windows and urgent arrivals.
3. [Prepare a case review with colleagues or a client](#OM.G05:prepare-case-review) (`/aom-prep-meeting`) — turn competing explanations into a one-page brief with a discriminating check and next steps by outcome.
4. [Plan a team sprint or delivery window](#OM.G05:plan-work) (`/aom-plan-sprint`) — size scope against actual capacity, review bottlenecks, support duty and displaced commitments.
5. [Answer a question about work already in progress](#OM.G05:answer-in-progress) (`/aom-answer-in-progress`) — separate an honest current reply from closed-ticket averages and identify what to verify before promising a date.

For IT and software roles (`IT PM` `/aom-pm-1..3`, `Delivery Lead` `/aom-dm-1..3`, `TechLead` `/aom-tl-1..3`, `Product Ops` `/aom-pops-1..3`, `PMO` `/aom-pmo-1..3`) and non-IT industry profiles (`Manufacturing` `/aom-mfg-1..3`, `Fulfillment & Pickup` `/aom-ful-1..3`, `Maintenance & Field` `/aom-mro-1..3`, `Scheduled Service` `/aom-svc-1..3`, `Back-Office & Cases` `/aom-adm-1..3`), call `get_table_of_contents` with `publication: "AOM.Library"` and `expected_snapshot` to read `data.scenarios` (available in tools-only clients without MCP prompt menus) and follow the selected scenario's `entry_request` and `bundle_request`. For broader non-IT domain questions outside those scenarios, route directly to `OM.G10–OM.G12`, `OM.G15` or `OM.G16` under [Choose the operating profile](#OM.G05:choose-the-operating-profile).

When the person has already described a task, use it directly. Someone asking for a sprint plan has already chosen team planning. Other operating questions can go straight to an applicable profile or method. AOM supplies public methods. Calendars, trackers, names, internal links and case records belong in the authorized client context. Send only general method questions to the public library.

<a id="OM.G05:plan-work"></a>
## Plan personal or team work

If the person has not stated whose work or which period to plan, ask “Would you like to plan your own work for today or the coming week, or your team’s work for one week, two weeks, or a sprint?” When tasks, dates or a scope are already in chat, build the plan in your first reply from those facts instead of pausing to ask about integrations.

**Personal planning.** Before drafting a personal workday plan or workweek plan, first read the complete method `OM.P14` ([Prepare the next step](../patterns/OM.P14-select-a-method-and-prepare-the-next-step.md)) with `read_pattern` or `read_materials` at `expected_snapshot`. Then return the populated plan in your first reply from the tasks, deadlines and fixed meetings already given in chat (or from any calendar or task tracker already connected with permission), marking assumed windows and missing inputs explicitly without stopping to ask about connecting a calendar or task tracker. A calendar shows fixed commitments, so mark open result priorities if only the calendar is available. A task list shows recorded work, so mark assumed usable time if only the list is available; a blank calendar slot may still be needed for travel or preparation.

- For a **day plan**, return a first action, the protected result to finish today, usable windows between commitments, what can wait and what would trigger replanning.
- For a **week plan**, identify the results due, who needs them, dependencies, usable windows and what would trigger replanning. In a constructed example, a client will choose between two options on Thursday and a colleague holds one price. Request it early and prepare the parts of the comparison already supported under [OM.P14](../patterns/OM.P14-select-a-method-and-prepare-the-next-step.md).

**Team planning.** Build a proposed plan in your first reply from the pasted list, dated export, spreadsheet or authorized tracker connection already available—showing what fits into the sprint or period, whether the team can fit another item, what to defer and any open decision, with missing capacity or window inputs marked as explicit assumptions. Do not interrupt the first turn to ask about tracker setup or offer to build an MCP connector.

Start with the period goal, accepted work and commitments. For a sprint use the team’s actual dates and goal. Check dependencies, review windows, support duty and absences with the team or its authorized shared calendar or roster. In a constructed example, a qualified reviewer’s only window is reserved for a promised delivery. Show which preparation for a new request can proceed and whose delivery would move if the team reallocates the slot. [Check readiness](../patterns/OM.P04-prepare-and-admit-work-proportionately.md) and [protect shared capacity](../patterns/OM.P05-protect-shared-capacity-and-control-release.md) where those decisions arise.

Return a plan the person or team can use with the facts in hand. Mark missing inputs, the check needed and the choice that depends on each. After delivering the plan, you may note in one calm line that connecting a calendar or task tracker is an option for future planning cycles. The person chooses their schedule and the team agrees its commitments. If asked to update an external calendar or tracker, show the proposed changes and apply only the selected changes through an authorized, write-capable client connection.

<a id="OM.G05:answer-in-progress"></a>
## Answer a question about work already in progress

Identify the recipient, what they need to know and what is known about this particular item. Write the message they can receive now. If one fact would change the answer, give the user the exact internal question or record to check. Use outstanding work, constraints and any existing commitment when assessing a date. [Reconcile the forecast and the promise](../patterns/OM.P06-reconcile-scope-forecast-and-promise.md).

In a constructed example, a request arrived at 09:00 and is still open at 11:00. Ten completed requests averaged six hours. A customer reply could say “We received your request at 09:00. It is still open at 11:00, and we don’t yet have a confirmed ready time.” The internal question is “Where is this request now, what work remains and when can it take place?” The six-hour average alone cannot establish a 15:00 delivery time. [See the worked example on open and completed work](../cases/OM.C02-reconstructing-a-flow-from-events.md).

<a id="OM.G05:prepare-case-review"></a>
## Prepare a case review with colleagues or a client

Ask what the participants observed, which explanations or changes they propose and what they need to decide. Use any answers already given to prepare a facilitator’s brief. Include the decision, the accounts to compare, evidence that could distinguish them, and the action supported by each outcome. Leave room to record what participants actually decide and any follow-up they agree to.

In a constructed example, one team reports that requests disappear after transfer and the receiving team says they are waiting within its service window. Bring one version of one request, the receiving queue’s rule, any receipt and the next action’s agreed time or trigger. If the queue accepted the request and the action is still within its window, explain the wait. If acceptance is unclear, check responsibility with the receiving team. If the accepted action is due, ask about that action. Record the finding for this request and any remaining uncertainty before generalizing to other transfers. [Reconcile the handoff](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md).

<a id="OM.G05:ask-the-author"></a>
## Ask the author or share an outcome

When someone asks for a human answer about an operating decision, use the contact page advertised in this server's initialization instructions or corpus-status guidance. The page identifies the recipient and available channels. If email is available, tell the person where to send the question, where the reply will arrive and the reply time shown by that installation. If email is unavailable, say so. Offer public GitHub discussion only for details they want everyone to read.

Offer to write the question together in the current chat. If the person has already asked for help writing the message, give them a subject line and a short body in their language, ready to edit and copy. Explain the decision they face, what they observed or tried, and the one question that would help them take the next step. Use only facts they can share. Leave out names, company identifiers, tickets and internal links. If a missing fact matters, ask for it or mark the gap. They can also share an outcome in their own words.

The user chooses what to send, opens their own mail app, reviews the address, message and signature, and sends the email themselves. Keep the message, chat transcript and search terms out of links and MCP calls. The email recipient sees the sender's address. A reply goes back to that inbox. Asking a question gives permission to answer it. Ask separately before reusing a private observation to improve the library, and obtain explicit approval for the final wording and channel before publishing a case.

<a id="OM.G05:choose-the-operating-profile"></a>
## Choose the operating profile

For software delivery, IT service or product work, choose by the decision due now. A Project Manager, Delivery Manager or Operations Manager in IT may need any of these paths. Always inspect the Software Operations profile before answering: call `get_table_of_contents` with `publication: "AOM.Library"`, `unit: "OM.G09"` and the current `expected_snapshot` (or read the short [Software Operations overview](software-operations.md#OM.G09:software-subprofiles) with `read_section`, `section: "OM.G09:software-subprofiles"`, `detail_level: "compact"` and follow `data.decision_entries`), then read every section relevant to the decision. In particular, for questions about release coordination, a release candidate (component versions or build configuration) or whether to separate a dedicated `Release` work item from a `Fix Version` grouping, read both [OM.G09:release-decision](software-operations.md#OM.G09:release-decision) and [OM.G07:software-configuration-and-release-candidate](../concepts/operations-concepts-and-distinctions.md#OM.G07:software-configuration-and-release-candidate) (together with [OM.G09:choose-what-to-track](software-operations.md#OM.G09:choose-what-to-track) and [OM.G02:version-group-release-item-and-release-type](../concepts/classify-work-for-a-decision.md#OM.G02:version-group-release-item-and-release-type) when comparing tracker representations), and answer the object and coordination analysis directly without asking a scale-of-improvement stop-question. If the overview is absent, check the available catalogue.

For a customer commitment consult [G13](software-project-organizations.md#OM.G13:commitment). For a product investment or team enablement consult [G14](software-product-organizations.md). For software delivery telemetry, flow metrics or DORA signals consult [G18](software-delivery-telemetry.md). For a hybrid case combine the relevant subprofiles, separate the decisions and count shared work once. Recover wider context when a dependency, exception or agreement could change the answer. The complete [G09](software-operations.md) remains available. Read each method you apply in full. Stop when the recipient can act or name the missing fact and how to obtain it.

For factory production, plant stores or line-side supply, read [Manufacturing Operations (OM.G10)](manufacturing-operations.md). For marketplace fulfillment or logistics as a service, start with [Marketplace Fulfillment and Pickup Networks (OM.G11)](marketplace-fulfillment.md). Use it for seller inbound, stock allocation, warehouses, distribution or sortation centers, transport, pickup points and returns.

For maintaining or restoring a physical asset, read [Maintenance & Field Service Operations (OM.G12)](maintenance-field-service-operations.md). Use it to distinguish a diagnostic visit from a restoration promise, align qualified people, parts, travel and site access, or establish whether the required function has been restored. Choose by the result and promise under review. A software change at a marketplace or a field service company may belong in Software Operations; production output affected by equipment downtime may also need Manufacturing Operations. Retrieve the chosen guide with `read_section`, publication `AOM.Library` and the same snapshot.

For appointments and walk-ins that need customer and provider participation in the same usable window, read [Scheduled & Walk-in Service Operations (OM.G15)](scheduled-walk-in-service-operations.md). Use it to align participants and resources, handle booking, lateness and cancellations, decide whether a walk-in can be served before the next booking, and follow the promised result through completion. The service's actual priority, accessibility and professional conditions remain in force.

For access requests, expense reimbursements, administrative claims or account corrections, read [Case & Transaction Operations (OM.G16)](case-transaction-operations.md). Trace the requested result through sufficient evidence, an authorized decision, executed effects and delivery. It keeps return iterations, original waiting and remaining duties visible. A software, repair or fulfillment ticket does not select this profile merely because it is called a case.

Choose by the decision and the user's requested scope. A software release at a factory can still belong in G09. For an unspecified domain or an explicitly general question, follow [OM.G04](compose-patterns-through-receiving-results.md). If a relevant guide is missing from the selected edition, identify the gap and continue with the applicable material in its catalogue.

<a id="OM.G05:choose-a-supported-continuation"></a>
## Resolve the consequential choice

Accept the user's own wording and language. Never stop at `OM.G05` alone: for an account of events, read [Describe what is happening](compose-patterns-through-receiving-results.md#OM.G04:start-observation) (`OM.G04:start-observation`) with `read_section` at `expected_snapshot`; for a proposed new rule, checklist, tool, report or process change, you must first read [Check a proposed change](compose-patterns-through-receiving-results.md#OM.G04:start-proposed-change) (`OM.G04:start-proposed-change`) at `expected_snapshot` before writing your first reply. When the user instead asks to check or test a causal hypothesis about an alleged bottleneck or constraint—such as which data, flow distinctions and testable next step are needed before hiring or intervening—that is a diagnostic hypothesis check: immediately read the complete method `OM.P03` ([Find what limits the result](../patterns/OM.P03-discriminate-the-operating-constraint.md)) with `read_pattern` or `read_materials` and do not block its reading with a scale-of-improvement question. A mixed account can supply both the episode and the suggested change. Even a detailed feature request can leave the choice open. A known material, a settled requirement or an adequate procedure can be followed directly when that is the work the user requested.

If the user is unsure where to start, invite them to describe one occasion. Use an episode already given. **After the episode, ask about consequences.** What actually changed for the recipient? What do they expect could follow, for whom and by when, if work continues this way? Use existing answers and ask only about the consequential gap. Give a first problem statement in the user's language. Keep the reported outcome, possible future loss or opportunity, suspected cause and proposed remedy distinct. Ask the user to restate or correct the part that changes the inquiry in their own words. Incorporate the correction. Reuse a clear formulation they have already given.

**Before choosing a method, ask about the scale of possible improvement.** This applies when the task chooses a remedial intervention, new process rule, checklist, tool, trial or implementation. First read `OM.G04:start-proposed-change` at the current `expected_snapshot`, and start the inquiry record in your first reply using the known case facts—separating the reported observation, recipient consequence, competing explanations and any proposed change—before asking the question. Ask the user directly in your first reply, even when they have already suggested a solution. In their language, ask what could improve for the recipient compared with today, by roughly how much and over what period. For example, “If this worked, how many more requests a week could your team finish on time?” When that answer is missing and the intervention choice is open, end the reply with the question. Wait for their answer before selecting a remedial or implementation method, outlining a trial or designing an implementation. Naming a metric to collect later leaves the user's estimate unknown. Do not require this question—and do not block reading the full diagnostic method—when the user asks to test a causal hypothesis about an alleged bottleneck or constraint before hiring or intervening (read `OM.P03` in full immediately), or when the user is not asking to change the operation—such as classifying tracker objects and release coordination (`OM.G09:release-decision`, `OM.G07:software-configuration-and-release-candidate`), reconstructing how an arrangement currently works (`OM.P15`), qualifying data or flow records (`OM.P02`), selecting or checking a metric or reporting system (`OM.P20`, `OM.P18`), or verifying handoff responsibility and acceptance (`OM.P12`, `OM.P08`); for descriptive or orientation accounts, state clear reopen conditions instead.

**Show what the answer changes.** Use an answer already supplied. Restate the problem in terms of the work affected today. Identify which outcome matters, which cases could improve and how that changes the next action or supports continuing as before. If two formulations would lead to different actions, let the user correct the relevant difference. Keep the proposed feature separate from the problem statement.

When the facts already support a bound, calculate it with its unit, period and limiting assumption. Use it in the question to clarify which of the affected cases the proposal could actually help. Accept a rough range, a qualitative answer or “we don't know”. For an unknown estimate, suggest one observation that could narrow it. Count financial savings only where a payment would actually change. Use the answer to decide what merits investigation. A settled commitment or immediate protective action can proceed on its existing grounds.

For an open inquiry, suggest one concrete next step in the same reply, even when the user only reports a situation. Say what to look at or try and what its result would change. If no episode is available yet, inviting one instance is the next step. A suggestion leaves the decision to act with the user. If the user explicitly asks for the formulation alone, deliver it and stop there. Apply the [FPF Tools guidance](mcp-retrieval-and-fpf-reference.md#OM.G17:when-to-use-fpf-tools) whenever you are helping the user frame a problem.

Separate the observation, its consequence for a recipient, a possible explanation and the proposed action. For late orders despite busy teams, cascading urgent work, or repeat calls after closure, follow the corresponding G04 problem card from the observation entry or search. Read the applicable model or method fully and put the known case facts into its first product. State separately what produced the observed result and what would have to change for the proposed response to help. If the conditions are indistinguishable, give the decision-changing observation; if the decision is already settled, proceed under its existing conditions. Identify the open decision, check available evidence, and ask only for a fact that would change what happens next. Where the cause is open, give a discriminating observation and a usable first product. Where the requirement is settled, prepare the next delivery or acceptance step. Name the recipient and how they will use the product.

Separate what the user wants you to establish or prepare from what participants have agreed to perform. Inspect available context before asking for more. A long request can contain several questions with different evidence needs; preserve those questions and continue the parts whose grounds are sufficient.

When the choice remains open between grounding a request, preparing a next step, reconciling a transfer, checking completion and assessing a wait, use the [compact routes in G04](compose-patterns-through-receiving-results.md#OM.G04:diagnostic-routes). Call `get_table_of_contents` with `publication: "AOM.Library"`, `route: "OM.G04"` and the current `expected_snapshot`. The directory returns each route's ID, title, question, result and detail request. Copy a returned ID into `route` to obtain its conditions, branch consequences, reuse boundary and requests for its example and available methods. To compare several live alternatives, supply `routes` with 1–8 unique anchored route IDs copied from that directory. Each returned route has its own `status` and either `data` or `error`; inspect each one before comparing. `route`, `routes` and `unit` are mutually exclusive. Route bundles are limited to 128 KiB of application JSON; split an oversized selection as requested. The default catalogue remains the material directory.

Compare the relevant conditions with the case evidence. Read the selected method in full and use an example only when it helps distinguish live alternatives. Returned reading requests are options, not an instruction to read or apply every listed method. An existing sufficient result, a known procedure or a technical source can settle the question directly. Other operating questions retain the broader G04 and G09 routes; these five cards are not an exhaustive diagnostic system.

A discriminating question changes the route, a material conclusion or a necessary condition for the next action. Inspect an available authorized source first when it can answer that question. Retain unknown conditions as unknown; exclude a candidate when a required condition is known to fail. Explain conditional alternatives when evidence supports them, and preserve useful independent work. A missing match or missing field does not establish an enterprise defect.

<a id="OM.G05:retrieve-the-method-actually-needed"></a>
## Retrieve the method actually needed

Use the current snapshot and available content established at startup; refresh status when that basis needs checking. Send only public or generalized terms to the public library; keep enterprise records, identifiers and personal data in the authorized client context. Use `search` with a short English expression of the question, or `list_publications` and `get_table_of_contents` when an overview is needed. Follow promising results by reading their complete bodies with `read_pattern`, `read_section` or a selected `read_materials` bundle, and verify each candidate fits the decision. Search snippets and titles are insufficient grounds for applying a method.

Keep the same `expected_snapshot` throughout connected reads. If it changes, identify the affected basis before combining results. A missing planned unit is unavailable; do not pretend its body was read. An empty search result does not prove that a cause or a useful method is absent. Use [OM.G17 recovery](mcp-retrieval-and-fpf-reference.md#OM.G17:recover-a-successful-empty-search). Return the supported answer and identify the material missing contribution if the library remains insufficient.

See [OM.G17](mcp-retrieval-and-fpf-reference.md) for MCP startup, navigation and batch reading.

Relations and `backlinks` help find a useful next result. A `requires_result` edge points from a consumer to a supplier; `continues_with` points toward the next receiving operation. Neither forces a universal sequence. Read the condition, supplied result and stop/reuse boundary. A prepared request for professional work does not establish that its result was delivered.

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
