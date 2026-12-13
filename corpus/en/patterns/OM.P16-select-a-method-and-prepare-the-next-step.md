---
id: OM.P16
kind: pattern
title: Select a Method and Prepare the Next Step
version: 0.7.1
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - work-requests
  - practice-capability
intended_use: Select a justified way to obtain the next useful result and prepare a bounded continuation with a work product and receiving use.
receiving_result: "A next-step note gives the performer an approach and a usable starting point, and tells the recipient what to expect, what can be reused and what remains open."
applicability:
  - A sufficiently grounded request leaves the method or actionable next step unresolved.
  - Several approaches, an existing result or a conditional continuation may serve the current decision.
source_refs:
  - id: FPF-OPERATING-DIAGNOSIS-9d38fbf
    description: Assessing when further information could improve a decision or a requested explanation.
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
  - id: AOM-OPERATING-GUIDES
    description: The guide covers work disposition, delegation, usable windows and support. The examples are constructed.
  - id: FPF-PUR-d325a051
    url: https://github.com/ailev/FPF/blob/d325a051ac7b2bb37cd870f90b4ed8b2d0426e58/FPF-Spec.md?plain=1#L110526-L110971
relations:
  - type: requires_result
    target: OM.P02
    note: Return to P02 only for a material grounding gap; an already adequate request need not be qualified again.
    condition: "A material grounding gap prevents a justified method choice or continuation."
    result: "A sufficiently grounded purpose, supported situation and intended receiving result."
    reuse_or_stop: "Reuse adequate grounds; reopen only the premise changed by the present question or evidence."
  - type: continues_with
    target: OM.P18
    note: Use observation when it answers the current inquiry.
    condition: "The selected useful inquiry is to establish actual receiving use or adaptation of a product."
    result: "The bounded use question, identified product and recipient, available evidence and justified observation scope."
    reuse_or_stop: "Reuse adequate receiving-use evidence; do not invoke observation when the current inquiry is already answered."
  - type: continues_with
    target: OM.P17
    note: Use route and event reconstruction when that result is needed.
    condition: "The selected useful inquiry is to reconstruct a consequential route, event or shared-resource connection."
    result: "The bounded operating question, required receiving result, consequential unknown and available accounts."
    reuse_or_stop: "Reuse an adequate reconstruction; stop at the selected scope instead of extending to a complete enterprise model."
  - type: continues_with
    target: OM.P04
    note: "Reconcile a previously issued instruction before considering a repeat."
    condition: "On return from a pause, the outcome of the earlier instruction remains unknown."
    result: "The original instruction ID, subject or object, expected change, relevant version or recipient and execution source."
    reuse_or_stop: "Reuse matching confirmation. If executed, check what remains due. Repeat only after confirmed nonexecution, while the action is still owed and current authority covers it. Verify the result. If execution is unknown, seek reconciliation and defer a repeat."
---

# OM.P16 — Select a Method and Prepare the Next Step

<a id="OM.P16:use"></a>
## Use this when

The purpose is sufficiently clear, but “analyze,” “plan,” “implement” or a familiar method name does not tell the performer how to obtain the needed result. The question is which approach is justified now and how to prepare its first useful continuation, including a product someone can use.

The output is a method recommendation and a bounded preparation note, with readiness and authority left explicit. A method description explains how; a work plan allocates intended work; performed work requires occurrence evidence. Neither a recommended method nor its description establishes the other two.

Use [OM.P02](OM.P02-ground-and-qualify-a-work-request.md) only when a consequential grounding gap remains. Do not repeat qualification or research whose current result already answers this question.

<a id="OM.P16:mechanism"></a>
## Mechanism and alternatives

A method chosen by familiarity can produce an artifact that does not resolve the receiving decision. A suitable method can still fail when its required input or capability is absent. A useful product can wait unused when its receiving role, acceptance condition or transfer path was never prepared. These mechanisms differ from lack of execution capacity and from a legitimate later change of direction.

The serious alternatives can include another method, a narrower inquiry, reuse of a current result, direct continuation, stopping, deferral or delegation. An additional analysis is justified only when its likely receiving value warrants its full burden. This comparison cannot silently waive an existing obligation.

<a id="OM.P16:inputs"></a>
## Minimum inputs

- The qualified request, current question and sufficiently bounded intended result.
- Available method descriptions with actual procedures, applicability and limits; a title or search snippet alone is insufficient.
- Relevant existing results, their source conditions and currency.
- Required inputs, capabilities, tools/access, protected commitments and any known resource windows.
- The proposed work product, receiving person or role, intended use and applicable acceptance/transfer rule, or the precise remaining gap.

Unknown availability does not necessarily invalidate an approach, but it prevents claiming unconditional readiness. Do not invent a method body, resource slot, recipient agreement or deadline to make the plan look complete.

<a id="OM.P16:procedure"></a>
## Procedure

1. **Name the immediate result question.** Decide whether the current need is to establish facts, discriminate explanations, compare options, design behavior, implement a known change or verify a result. These are possible needs, not mandatory lifecycle stages. Distinguish the next work product from the eventual operating benefit.
2. **Inspect a small set of serious approaches.** Read enough of each actual procedure to know its solution conditions, inputs, result and ordinary limits. Include the current approach or direct continuation when it is viable. If a reusable result exists, inspect its subject/version, question/use, source assumptions and currentness before proposing new work. Do not substitute a same-titled artifact for the needed content.
3. **Check fit before recommending.** For each serious candidate consider the problem frame, relevant pressures/trade-offs, solution conditions, ordinary boundary and result/receiving use. Keep these in one compact rationale. A known failure of a required condition makes that candidate inapplicable under those conditions; unresolved information leaves fit unresolved if no condition is known to fail. If changing a failed condition is worthwhile, describe that separate continuation and its cost.
4. **Compare value and burden.** Among applicable candidates compare the result the recipient can use, delay, preparation, execution, review, access and maintenance burden, risk and protected work. Do not force unlike results into one score or choose a method because it is available in the library. Recommend no new method use when an adequate current result or direct continuation is better. Preserve required verification and other obligations.
5. **Prepare the result the recipient needs next.** What could you give the recipient that would let them make their next decision? Identify the input, where to get it, and the work that will turn it into that result. Say who can do the work or what capability is needed. For a handoff, identify the product and version, how the performer will check completion, how it will reach the recipient, what the recipient will use it for, and who can confirm that it meets the acceptance condition. Mark unconfirmed arrangements as proposed. To put the step on a schedule, also establish the effort, resource window, dependencies and authority it needs. If any of these remains open, give the recipient a conditional preparation note.
6. **Order only real dependencies.** Name the exact required output/input, method condition or applicable scheduling rule that justifies an order. Display order and shared-resource competition alone do not establish precedence. A known needed input can establish a dependency while its absence makes the next operation not ready. Keep unrelated steps unordered; plan only far enough to reach the next useful decision.
7. **Set the stop and review boundary.** State when the product is sufficient, when to stop or change approach, and what evidence could change the next decision. A bounded inquiry may end with a supported unresolved answer; it must still show what was checked and why the answer has that limit. If budget or a protected condition is reached first, return the limitation rather than fabricate completion.
8. **Return and route.** Provide the recommendation and preparation note with the evidence for each readiness claim. OM.P07 checks operational readiness/admission; OM.P08 checks shared capacity. This library use changes no assignments or corporate records. If actual necessary continuation is unclaimed, use [OM.P15](OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) to reconcile the handoff; planning it does not establish accepted responsibility or accepted results.

<a id="OM.P16:result"></a>
## Return and dispositions

Return the part of the next work product you can prepare now. For a check, fill in the starting condition already reported, what to compare, and the decision each outcome supports. Mark the outstanding observation and its source. A recipient should be able to start the check from this answer.

Return **current question → selected approach and inspected grounds → serious alternative and full burden → next operation with inputs/capability → product and completion evidence → recipient/use/acceptance route → dependencies, unresolved readiness and authority → stop/recheck condition**. An existing adequate note can carry this information; a new form is optional.

| Disposition | Meaning and next use |
|---|---|
| Recommend and prepare | The approach is justified and a concrete next step is prepared; state which operational conditions are established and which need admission |
| Reuse or continue without a new method use | An adequate current result or direct continuation serves the concern; preserve its limits and any remaining obligations |
| Conditional continuation | Specify the actual missing result, capability, access or receiving arrangement; identify a bounded way to resolve it without claiming readiness |
| Reframe, choose another approach or defer | A candidate fails a condition, the request needs repair, or no new use warrants its burden; preserve existing commitments and the condition for reconsideration |
| Stop or delegate current work | The selected disposition has its actual authority, preserved results and hand-back or accepted receiving responsibility; a recommendation alone changes none of them |

The output should let a performer explain what to do next and let a recipient explain what will be usable. An unresolved recipient is a visible limit, not a reason to invent one. Naming the task owner does not reserve time for a performer. A future acceptance criterion is not an acceptance event.

<a id="OM.P16:constructed-example-selecting-the-next-check"></a>
## Constructed example: selecting the next check

A grounded request asks what drives repeat checking before a service release. The cause is unresolved; versioned return records and participant access are available. Candidate approaches are a bounded reconstruction of return reasons and immediate automation of a selected check. The first has inspected steps for relating each return to the input version and reason; automation assumes a stable, selected check and a justified benefit that are not yet established.

Recommend the bounded reconstruction for the present question. Prepare one reviewable product: an account of the selected returns, supported explanation candidates and the observation that would distinguish remaining rivals. The service owner will use it to choose between preparation changes, a narrow automation trial and the current practice. The note identifies the input records, required analyst capability, review/acceptance route and stopping boundary. Any unsupplied resource slot remains unresolved for operational admission. No enterprise-wide causal conclusion or automation rollout follows from the recommendation.

A concrete preparation note for this constructed case can be brief:

| Element | Prepared continuation |
|---|---|
| Input and action | For the selected release, relate each recorded return to the input version, reported reason and relevant check; mark missing evidence and compare the live explanations |
| Capability and product | A practitioner able to interpret those records produces a bounded evidence table and an options note, separating observations, hypotheses and unresolved questions |
| Recipient and next use | The service owner uses the note to choose a preparation change, a narrow trial, continued practice or a specific further check |
| Acceptance and transfer | Submit the versioned note through the agreed review route if one exists; otherwise confirm that route. The note is adequate when its material claims are traceable, rivals and limits are explicit, and it supports the named choice or explains exactly what still prevents it |
| Readiness and stop | Confirm the practitioner's window and receiving arrangement through admission. Stop at the supported bounded finding or the agreed effort/protection limit; do not manufacture a preferred cause |

**Changed condition:** an existing account already answers the same question for the same scope/version under still-valid sources and assumptions. Reuse it and prepare the receiving decision; do not repeat the study because the project entered another named phase. If one material assumption changed, reopen that part rather than copying the old answer or restarting everything.

**Availability boundary:** an otherwise suitable inspection requires a qualified reviewer with no available slot. The method choice can remain justified, but execution is conditional. Resolve allocation, a suitable alternative or timing; assigning the reviewer in prose does not make the work ready.

<a id="OM.P16:choose-an-inquiry-by-the-result-it-can-supply"></a>
## Choose an inquiry by the result it can supply

The approaches below are concrete candidates for an unresolved question, not compulsory stages. Read the selected procedure and retain its conditions before preparing work.

| Current uncertainty | Candidate operation and product | Limit that changes the choice |
|---|---|---|
| What happens when the recipient uses the product? | Follow an identified use with the recipient under OM.P18; return an account of inputs, actions, adaptations and result | One observed context does not establish prevalence or cause across all users |
| What does a participant mean or need? | Ask about a specific episode and intended receiving action; return the attributed account and consequential gaps | An interview supplies a report, not independent occurrence or causal confirmation |
| What actually waited or returned? | Relate versioned events to the required route and resources under OM.P17; return a bounded reconstruction | Missing event coverage cannot establish absent work or convert elapsed time into effort |
| Did a changed candidate invalidate a check? | Compare the changed configuration with the check's dependencies and reuse rule; return affected and unaffected claims using OM.M10 | Similar names or a new commit alone establish neither equivalence nor total invalidation |
| Can the proposed operation be carried out under the intended conditions? | Use adequate current evidence or prepare a justified authorized check under OM.P13 with required inputs, protected service and a meaningful receiving result | A new check needs provision and permission; a successful occurrence does not establish retained adoption |

For example, if a feedback form is proposed before the team knows which adaptations recipients make, a feasible walkthrough can produce the needed account first. Include participant time, review and follow-up. If sufficient current use evidence already exists, reuse it instead. [Classify Work for a Decision](../concepts/classify-work-for-a-decision.md) similarly limits classifications to distinctions that change this choice.

<a id="OM.P16:value-of-a-check"></a>
## Is a further check worth doing?

Name the person who can use the finding and the last time it can help. Say what they could do or conclude under each plausible result, including an inconclusive one. Can someone get the evidence in time? Count their effort, the delay and the work displaced. Compare a smaller check, acting on what is already known, and stopping. A requested explanation or a required verification can be useful even when today's action is settled.

In a constructed example, a dispatcher can still secure a vehicle for today's orders. Comparing records would take 15 minutes and the booking window closes in five. If both possible findings warrant booking now, recommend securing the vehicle within the dispatcher's authority. Explain what the booking protects and what is still uncertain.

After recovery, make a separate decision about investigating. If tomorrow's pickup time can still be changed, compare the agreed time, actual arrival and time the goods were ready for one affected pickup. A vehicle arriving before the agreed time could warrant confirming the slot with the carrier. Goods ready after the agreed time could warrant changing the warehouse sequence. If the records cannot tell these apart, keep the cause open. Spend the 15 minutes only if the relevant people can use the finding in time and the expected benefit justifies the work. Otherwise stop or specify when to reopen. Keep mandatory checks in force.

**Constructed case.** The case owner must decide by 16:00. An optional answer from the registry specialist at 15:00 could change which action is feasible. At 17:00 it cannot change today's decision. In the latter case use the available grounds within authority or agree a deferral with the recipient. An obligatory identity check remains binding under its own rule.

<a id="OM.P16:resume-short"></a>
## How to resume after a pause

Identify what is still owed. After displacement use the return window from [OM.P10](OM.P10-admit-an-expedite-and-account-for-displacement.md). After transfer use the receiving rule in [OM.P15](OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) to identify the person or service responsible for the next action. A service queue may have accepted it before an individual was assigned. Check the performer, usable window and permission for the operation separately. If the same performer retains responsibility, no new handoff is needed. Recover the last version and applicable findings. Reopen the part that depends on a changed component. Perform a known, permitted next step directly. If permission for that operation is unresolved, check [OM.P07](OM.P07-prepare-and-admit-work-proportionately.md).

When the outcome of an earlier instruction is uncertain, take its original ID, object and expected change to the execution source using [OM.P04](OM.P04-qualify-the-evidence.md). Match the build and group for a feature switch, or the person, register and new value for an address change. Acknowledgement of receipt or an empty, incomplete log leaves the outcome open.

- **Executed.** Verify the remaining obligation and use [OM.P11](OM.P11-verify-acceptance-and-closure.md) if closure is due.
- **Confirmed unexecuted.** If still owed and authorized, the performer can repeat the operation and verify its result.
- **Unknown.** Preserve the confirmed portion, identify who can reconcile the instruction and when or where they can obtain an answer. If responsibility is unclear, ask the appropriate service to settle it. Defer a repeat.

Return to [OM.P02](OM.P02-ground-and-qualify-a-work-request.md) if the assignment itself has changed. Choose a method here only while the choice is open. A completed next step establishes that work resumed.

<a id="OM.P16:prepare-stopping-deferral-or-delegation-as-real-continuations"></a>
## Prepare stopping, deferral or delegation as real continuations

First confirm why the current work is still needed, including assurance and recovery uses; [OM.P02](OM.P02-ground-and-qualify-a-work-request.md) supplies that inquiry when its grounds are open. Compare leaving it in place, stopping, deferring, delegating or changing the method. For accepted or started work, identify the actual right to change the commitment, affected recipients, remaining support, preservation of useful results and the work required to make a safe hand-back. An unchanged obligation stays in force until its authorized revision takes effect.

Show what usable window is actually released after transition, preparation, new reading/review and residual support. Replacing a meeting with an asynchronous note does not release its entire duration if preparing and reading that note consumes the same participants. A canceled option and stopped admitted work have different histories; preserve performed work, costs and useful negative findings in the latter. A justified stopping decision can be the complete result of this method.

When delegation is selected, state what is being transferred:

| Delegated scope | What the receiving basis must establish |
|---|---|
| Execute a known operation | The applicable procedure, inputs, competence to carry it out, required checks and conditions for seeking help |
| Choose a method within stated boundaries | The incoming performer's actual right and ability to compare methods, the required result and constraints, and access to needed specialist support |
| Obtain a result through inquiry and adaptation | The receiving decision, scope for revising the approach, evidence and protection conditions, available provision and when commitments need reconsideration |

A title, assignment or nominal ownership proves none of those capabilities or permissions. Use available performance evidence and agreed support; do not infer skill from job title or require repeated training when the relevant ability is already established. A beginner may need a worked case, guided practice and feedback. A capable team entrusted with the problem may choose its solution within the actual limits. A professional rule can require a particular procedure in either case.

The handoff should make the first reviewable result, receiving agreement under the applicable rule, unresolved decisions, and grounds for retaining, reducing or increasing oversight explicit. Count both the incoming performer's work and the coach/reviewer's work in the same resource arrangement. Evidence of competent execution of a supplied method does not establish competence to choose or construct that method. [OM.P19](OM.P19-establish-and-verify-practice-adoption.md) can qualify the intended support or independence claim; [Local Autonomy or Shared Oversight](../tradeoffs/local-autonomy-or-shared-oversight.md) compares the oversight alternatives.

<a id="OM.P16:fit-the-next-result-to-a-usable-window"></a>
## Fit the next result to a usable window

When continuity affects feasibility, compare the operation with actual available windows, not only summed hours. Use relevant prior executions or a supported estimate for obtaining inputs, setup, the operation, checking and preserving its result. Distinguish active attention, autonomous processing and external waiting; establish when a person must remain available and what can be interrupted without losing necessary work.

If the next useful result does not fit, compare a larger suitable window, qualified help, another method or a smaller independently usable product. Preserve the receiving purpose and required checks. An arbitrary half of an unfinished calculation is not automatically usable; a verified discrepancy list for one specified version may be. For interruptible work, retain enough state for a sound continuation. No universal focus duration or percentage allowance follows.

For example, two separate 30-minute windows do not supply a required continuous hour. Conversely, an hour of autonomous processing can permit other work if its brief operator interventions and applicable protection are covered. An already authorized incident response remains available. A provisional window estimate stays conditional until actual allocation and support are established.

<a id="OM.P16:variant-slice-work-for-earlier-usable-feedback"></a>
## Variant: Slice Work for Earlier Usable Feedback

When a whole result is too large for a useful feedback or resource window, compare a smaller accepted scenario, criterion, recipient use or testable assumption. Recover the original mandatory result first. For each candidate slice state **original outcome → earlier product → immediate recipient/use → acceptance evidence → still-required remainder → shared work and dependencies → usable window → next decision**. Include setup, verification, handoff and retained integration work. A smaller record alone does not create an earlier useful result.

An internal product can be sufficient: a verified discrepancy list may help QA choose the next check, and a negative prototype finding may settle a design decision. Neither needs invented independent revenue. Conversely, removing a mandatory security condition simply to finish a card does not produce the originally accepted result. Where two parts really are independently accepted, do not force them into one batch without a receiving need.

For a Scrum-oriented use, preserve the stated Sprint Goal and its indispensable dependencies. A forecast for any twelve eligible items does not show that the particular items needed for that goal will finish. Use the selected work and retained integration/acceptance conditions in [OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md). Review the actually obtained feedback separately from output count. Right-sizing does not require equal task sizes or removal of necessary technical planning.

Pass the selected slice to [OM.P07](OM.P07-prepare-and-admit-work-proportionately.md) for proportionate preparation and admission; method fit does not allocate resources. The receiving transition must preserve the product/version, actual input condition and unresolved remainder. [OM.G04](../overview/compose-patterns-through-receiving-results.md) explains these conditional continuations, including stopping and reuse.

This authored variant draws on Flow Metrics for Scrum Teams chapters 5–8, Kanban Pocket Guide chapter 3 and TameFlow chapter 12; the [public bibliography](../../bibliography.md#OM.G08:seven-book-sources) records the editions and qualifications that preserve the distinction between an outcome bundle and a fixed immutable scope.

<a id="OM.P16:trade-offs-stopping-and-recheck"></a>
## Trade-offs, stopping and recheck

Method selection itself costs work. A routine, reversible repair with a known adequate procedure can use a short rationale and its existing acceptance route. Consequential, contested or later-reused decisions need enough retained basis to replay the choice, not a dossier for every candidate merely for symmetry.

Stop at a usable recommendation/preparation note, a justified reuse decision, or the precise condition blocking a useful continuation. Recheck only affected parts when the question, source assumptions, method conditions, result version, capability/access, receiving use or resource arrangement changes. A better-looking plan is not evidence of performed work or improved operating outcomes.

<a id="OM.P16:grounds"></a>
## Checks and grounds

Representative boundary cases for this method distinguish substantive method fit from surface wording, valid reuse of current evidence from repeated work, precedence order from readiness to start, and a planned step from accepted work.

E.11.PUR by Anatoly Levenchuk, FPF Library, supplies the inspected fit aspects, applicability/recommendation distinction, comparison with no new use, result reuse and justified coordination. It was read in full through MCP FPF Tools at snapshot `20261119T222731Z-7829b2bb5a02c59d`, commit `d325a051ac7b2bb37cd870f90b4ed8b2d0426e58`; see the pinned source above and [licensing notice](https://github.com/ailev/FPF/blob/d325a051ac7b2bb37cd870f90b4ed8b2d0426e58/LICENSING.md). PUR coordinates pattern uses; it does not itself create a work plan. The preparation procedure here is an authored domain extension, not a claim to implement A.15 or the full FPF protocol. The examples are constructed.

Version 0.2.0 added the application above and links to related methods.

Version 0.3.0 adds executable work dispositions, the distinction between delegating execution and method choice, evidence-based support and oversight, and usable-window preparation.

<a id="OM.P16:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
