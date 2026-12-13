---
id: OM.P15
kind: pattern
title: Reconcile Handoffs and Recover Orphaned Work
version: 0.5.1
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - handoffs-acceptance
intended_use: Find necessary continuations without established responsibility and restore a supported next step.
receiving_result: "A handoff account tells the teams who has the next action for this version, what evidence is missing if responsibility is unclear, and what repair an unclaimed action needs."
applicability:
  - A request, completed contribution or expected acceptance has no reliable account of its next responsible step.
  - The practitioner can inspect the applicable handoff rule and evidence from the sending and receiving sides.
source_refs:
  - id: TENDON-STANDING-ON-BITS-2022
    description: Pages 13 and 67–69 connect the reach, frequency and delay of feedback with management response when a team needs authority to act. The four-event escalation trace is an AOM application.
  - id: AOM-OPERATING-GUIDES
    description: The bibliography identifies the guide sections and other sources used in this AOM extension.
  - id: FPF-OPS-15-1-6888fbea
    url: https://github.com/ailev/FPF/blob/6888fbeafda36109c23755ae3bf8869c82d9cfc0/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5057-L5265
relations:
  - type: continues_with
    target: OM.P14
    note: Use P14 when performed or necessary work is missing from the operating account.
    condition: "Handoff recovery reveals consequential coordination or enabling work missing from the operating account."
    result: "The reconciled continuation and evidence identifying omitted work and its receiving purpose."
    reuse_or_stop: "Stop at the handoff disposition when no work-account gap remains; preserve existing effort accounting without double counting."
  - type: requires_result
    target: OM.P17
    note: Use only for an unresolved consequential receiving connection.
    condition: "The handoff disposition depends on an unresolved receiving connection or shared-provision relation."
    result: "A sufficient route and provision account for the consequential sending and receiving operations."
    reuse_or_stop: "Reuse an adequate existing connection; do not expand the whole operating model to settle an already supported handoff."
  - type: continues_with
    target: OM.P16
    note: "Recover the next step after a handoff has been accepted."
    condition: "The person or service responsible for the next action is established, but the method or grounds for continuing remain open."
    result: "Case and version, outstanding action, person or service responsible under the receiving rule, and any confirmed performer and usable window. Mark unknowns explicitly."
    reuse_or_stop: "Use a known authorized action directly. Check the authority for execution when only reconciliation is permitted."
---

# OM.P15 — Reconcile Handoffs and Recover Orphaned Work

<a id="OM.P15:use"></a>
## Use this when

A sender believes the next team has the work, but no responsible continuation can be established; a result is complete locally but nobody has taken responsibility for checking or using it; or a customer commitment has no visible path from one contribution to the next.

The receiving question is which necessary continuation is unclaimed, merely unrecorded, explicitly queued, rejected, cancelled or already under way. A blank assignee or missing acceptance event is a signal to investigate, not a finding of lost work.

The first useful result is a reconciled handoff account and an authorized recovery proposal, or a bounded conclusion that the work was not orphaned. The method can finish by correcting the representation; it need not create a new workflow or move every card.

<a id="OM.P15:mechanism"></a>
## Mechanism and live alternatives

When each side assumes the other owns the next step, a necessary action can remain unclaimed. Local completion and sending a message may make this gap less visible. Work then waits without the control that an owned queue would provide, even when a capable resource could perform the next action.

An alternative is that responsibility was accepted through an established service queue, a conversation or another record. Other alternatives are deliberate deferral with a person or service responsible for the next action and review trigger, incomplete prerequisites, unavailable capacity, a valid rejection, cancellation, or completion not yet reflected in the tracker. A resource queue and an ownership gap may coexist; restoring ownership does not supply capacity.

A required continuation is **orphaned** when the applicable ways of accepting responsibility have been checked and ruled out for this case. State which rule, version and period you checked. If the evidence leaves acceptance possible, report **responsibility unresolved** and name the check that would settle it.

<a id="OM.P15:distinguish-the-events"></a>
## Distinguish the events

| Event or condition | What it can establish | What it does not establish by itself |
|---|---|---|
| Offered or sent | A request or result was directed to a recipient | Receipt, eligibility or accepted responsibility |
| Receipt acknowledged | The intended recipient or service received it | Commitment to perform the next action |
| Responsibility accepted | Under the applicable rule, a person or service is responsible for the specified next action | Individual assignment, capacity, permission to act, start, completion or final-result acceptance |
| Action started | The specified action began, within the evidence's limits | Completion or conformity of its result |
| Work completed | A particular contribution was completed | Acceptance by the next recipient or completion of the whole service |
| Result accepted | The stated result/version met the applicable acceptance basis | Every later obligation or customer outcome |

These distinctions do not prescribe six mandatory tracker statuses or a new manual acknowledgement for every step. An existing queue or atomic transaction can establish several events when its actual rule and evidence support that interpretation. One performer can retain responsibility across actions without handing work to themselves. Final-result acceptance may also create a further obligation, such as deployment or support; follow it only when it belongs to the required result.

<a id="OM.P15:escalation-return"></a>
## Trace a blocker from discovery to resumed work

When a team cannot remove a blocker within its authority, trace one case on one clock. Record when the team noticed the block, when the request reached the person empowered to resolve it, when the team received an answer it could act on, and when the blocked work actually resumed. If the team already has authority and a usable remedy, help it act directly.

Suppose a tester detects blocked access at 09:00. The access owner receives the request at 09:15 and acknowledges it. At 09:45 the tester receives a working credential and permission to use it. Testing resumes in the next stand slot at 11:00. Routing took **15 minutes**, getting an executable answer back took **30 minutes**, and the wait after the answer took **75 minutes**. Protecting an earlier stand slot would address the largest interval in this case. If a reply only promises credentials, the answer is still outstanding. If credentials work but no test has restarted by the cutoff, record the ongoing wait and its owner.

For recurring blocks, compare similar episodes over a stated window. Check who can notice the block, who can decide, how often they can respond and which interval accounts for the delay before changing the escalation route. [Standing on Bits, pp. 13, 67–69](../../bibliography.md#OM.G08:bits-escalation)

<a id="OM.P15:inputs"></a>
## Minimum inputs

- The required result or outstanding commitment, affected case and original waiting origin.
- The expected next action, relevant product/artifact version and the rule governing transfer or acceptance.
- The sender's evidence and the receiving party's account or reliable service evidence.
- Information needed to distinguish ownership, readiness, capacity and record quality.

Do not derive the complete population only from active tickets. Reconcile relevant commitments, completed contributions awaiting use, review requests, support messages and owned queues at the selected boundary. Use the smallest scope that can answer the question; an uncovered part stays an evidence limit.

<a id="OM.P15:procedure"></a>
## Procedure

1. **Define the expected continuation.** Identify what result still requires an action, why it is required, and which conditions or cancellation decision would remove that requirement. Retain case identity, the relevant version and the customer's original waiting origin.
2. **Recover the applicable transfer rule.** Determine whether responsibility follows explicit acceptance, delivery into an owned queue, an existing service arrangement or another supported rule. Separate being named in a message from holding that responsibility. Do not invent a requirement for explicit individual acknowledgement where the actual rule does not need one.
3. **Reconcile both sides.** Recover what was sent, to whom, when, in which version, whether it was received and which next action was accepted. Distinguish event time from recording time. Search the agreed receiving queue or result record and ask participants only about the unresolved material point.
4. **Account for each necessary branch.** When one contribution serves several recipients, preserve the required continuation for each. Repeated notifications do not create new work occurrences. One recipient's acceptance does not close another required branch. A rejection or return does not silently cancel the original customer commitment.
5. **Classify the gap.** Distinguish an established unclaimed continuation, accepted waiting, ongoing work, an unrecorded but supported acceptance, completed work awaiting result acceptance, valid cancellation, and unresolved evidence. For accepted waiting, identify whether readiness, scheduling or capacity explains the next delay. Naming a task owner alone does not prove that the next action is feasible.
6. **Recover under the existing authority.** Propose the smallest repair: reconcile the record; resend the precise missing artifact; have the appropriate service accept or explicitly decline the next action; return incomplete inputs; or route an unresolved responsibility decision to its actual authority. Preserve prior work and history. Recheck artifact currency, other obligations and resource feasibility before recommending a restart. The diagnostic agent does not assign people or start work by naming them.
7. **Verify the repair at its own boundary.** Confirm the applicable acceptance of responsibility and the supported next step, or preserve the explicit refusal/unresolved decision. If work later occurs, verify its result separately. Do not report sending a reminder as recovered flow, and do not reset waiting age when a new record is created.

<a id="OM.P15:result"></a>
## Return

Return the affected case and version, expected continuation, transfer rule, evidence from both sides, supported disposition, current responsibility or gap, readiness/capacity questions, proposed repair, affected commitments, and the condition for review. A compact result may say:

> The request reached the service queue on Monday. The service's existing rule establishes accepted responsibility, and its owner confirms deliberate deferral until the required environment is available. This is owned blocked work; it is not an established orphaned handoff. The next question concerns the environment and the commitment affected by the delay.

For a confirmed unclaimed continuation, name the evidence and scope that establish the gap. If authority or the receiving arrangement is disputed, retain that dispute. An explicit decline is a useful event but does not by itself settle who must now discharge an outstanding obligation.

Use [OM.P14](OM.P14-discover-and-account-for-invisible-work.md) when recovery reveals missing coordination or enabling work. Use [OM.P08](OM.P08-protect-shared-capacity-and-control-release.md) for capacity and [OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md) for a changed promise. Use [OM.P07](OM.P07-prepare-and-admit-work-proportionately.md) for proportionate preparation and admission when that question remains open. Once responsibility is clear, stop if that settles the handoff. Open [OM.P11](OM.P11-verify-acceptance-and-closure.md) if the recipient still needs a decision on acceptance or closure.

**Constructed handover.** The receiving shift accepts the remaining address correction under the case rule. Name that shift and the portion still owed. If it has lost the next step, pass the case, the outstanding action and any confirmed performer and window to [OM.P16](OM.P16-select-a-method-and-prepare-the-next-step.md#OM.P16:resume-short). A read-only operator can reconcile the two registers. An actual write needs the applicable authorization for that operator, subject and operation. If the shift has no available performer yet, keep the accepted responsibility and identify the missing assignment or window.

<a id="OM.P15:software-search-entry-points"></a>
## Software search entry points

A **QA result handoff**, a review awaiting assignment, or a task returned after testing can raise the question of who owns the required continuation. For a **QA handoff**, compare the tested version, result, receiving rule and any later return before classifying the gap. A closed test record does not by itself accept a release; a later return does not by itself invalidate the earlier check. Use P16 when the open question is which result can be reused or what additional check is warranted, and P15 when responsibility for that continuation needs reconciliation.

An owned service queue can establish responsibility without a personal acknowledgement. Missing comments or an empty assignee leave evidence unresolved; they do not prove orphaned work. Use the [handoff procedure](#OM.P15:procedure) to check which situation applies. The [software search guide in G04](../overview/compose-patterns-through-receiving-results.md#OM.G04:software-search-entry-points) also provides alternative queries and scope limits.

<a id="OM.P15:constructed-example-a-review-request-with-no-accepted-owner"></a>
## Constructed example: a review request with no one responsible for the next action

A developer completes a component and posts a review link. The sender considers their handoff finished. The named team confirms receipt but says it was a consultation request, not work accepted into its review queue. The applicable process requires an accepted reviewer or delivery into the owned review queue; neither is established. The versioned review is necessary for the promised delivery.

The practitioner identifies the unclaimed review within this checked boundary and proposes routing the precise artifact through the actual acceptance path. Acceptance and a feasible review slot are then checked separately. Posting another message does not by itself repair the handoff, and the customer's waiting origin remains unchanged.

**Changed condition:** the receiving service had already accepted the review in its own queue, with evidence for the same version. The tracking view is incomplete; no ownership loss is established. Reconcile the records and inspect the owned queue if the delay still matters.

**Further boundary:** the component is later replaced by a new version. An old review result does not accept the new version automatically. A new record must retain the relationship to the original case and its waiting history, without replaying already completed work unnecessarily.

<a id="OM.P15:shared-cases-and-local-receiving-work"></a>
## Shared cases and local receiving work

A common cross-team case can preserve the recipient's purpose while different teams maintain their own work items. Recover each consequential transfer within that case: which product/version is needed next, who owns the receiving action under the actual rule and what establishes that disposition. One shared card does not remove these relations; several child cards do not establish them.

In a constructed case, preparation and execution teams now discuss one common request. A required configuration is available, but the execution service has neither accepted the next operation under its intake rule nor supplied another disposition. The common card improves visibility without closing that specific gap. If the same service already accepted the operation through its owned queue, retain that positive evidence and examine readiness or waiting only if needed. Neither repair resets the original request's age.

Use [OM.P17](OM.P17-reconstruct-the-operating-arrangement.md) only if the receiving connections or shared provision cannot be recovered adequately. For a completed handoff whose product is being adapted in use, [OM.P18](OM.P18-trace-a-work-product-into-actual-use.md) addresses a different question; do not relabel every adaptation as lost work.

<a id="OM.P15:preserve-what-a-message-actually-changes"></a>
## Preserve what a message actually changes

Before repairing a handoff from a conversation, distinguish a question, an idea, a request, a risk notice, an accepted promise and a performed decision under the applicable arrangement. “We may miss Friday” can establish a reported risk; it does not establish an authorized cancellation or a new due date. “Could we automate this?” does not by itself create an accepted implementation obligation. An existing service rule may give a message a stronger effect; recover that rule and its actual conditions instead of requiring a new ceremony.

If work is stopped, delegated or narrowed, identify which responsibility remains, who can change the affected obligation, what product or partial result is transferred and what the receiving party actually accepts. A recommendation to delegate is not acceptance of responsibility. Preserve the original case and waiting boundary until the governing rule supplies a different disposition. Reconcile a misleading record directly when adequate evidence settles the handoff.

<a id="OM.P15:trade-offs-stopping-and-recheck"></a>
## Trade-offs, stopping and recheck

More acknowledgements may improve visibility but add coordination cost and new waiting. Prefer adequate existing acceptance evidence. Do not turn every internal action into a separate handoff ceremony. A visible deferred queue can be a valid arrangement when its responsibility, reason and review condition are established; accepted responsibility does not imply immediate execution.

Stop when the necessary continuation has an adequate supported disposition and the receiving decision is settled. Reopen after a responsibility change, expiry of the relevant arrangement, a changed artifact or promise, an unfulfilled review trigger, or new evidence that alters the classification. Completing this diagnosis or a record repair is not proof that delivery or the customer result occurred.

<a id="OM.P15:grounds"></a>
## Checks and grounds

Representative boundary cases for this method distinguish a confirmed unclaimed review, supported acceptance recorded outside the tracker, an owned deferral, rejection or cancellation, and a versioned result with unresolved acceptance. Across these cases, preserve branch identity, avoid duplicate replay and retain the original waiting origin.

The distinction between an event, its record, its participation in several cases and the scope of a completion claim reuses OPS.15.1 by Anatoly Levenchuk, FPF Library, read through MCP FPF Tools at snapshot `20261119T202929Z-3964e08513d7fa2d`, source commit `6888fbeafda36109c23755ae3bf8869c82d9cfc0`. Anna Lubenchenko wrote the handoff procedure and event vocabulary for AI Operations Manager. Use the receiving team’s own policy to determine who can accept the handoff. Examples are constructed. Source licensing is recorded in the [pinned FPF licensing notice](https://github.com/ailev/FPF/blob/6888fbeafda36109c23755ae3bf8869c82d9cfc0/LICENSING.md).

Version 0.2.0 added the application above and links to related methods.

<a id="OM.P15:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
