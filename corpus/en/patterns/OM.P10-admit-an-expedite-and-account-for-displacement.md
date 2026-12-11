---
id: OM.P10
kind: pattern
title: Admit an Expedite and Account for Displacement
version: 0.3.0
language: en
updated: 2026-12-11
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - commitments-forecasting
  - service-portfolio
intended_use: Resolve an urgent work claim under the applicable rule while accounting for actual capability, displaced work, recovery and affected commitments.
receiving_result: "An urgency decision tells the responder what can proceed or must wait. The person responsible for any displaced promise can see what needs recovery or renegotiation."
applicability:
  - Further delay can change a named consequence and a faster response competes with current work.
  - Repeated urgent claims or conflicting priority rules make the effective resource choice unclear.
source_refs:
  - id: AOM-OPERATING-GUIDES
    description: AOM draws on the operating guides listed in the bibliography. The examples are constructed.
  - id: FPF-OPS7-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L1968-L2170
    description: Operations Management Principles Framework, 27 October 2026 edition; OPS.7, especially sections 4.1–4.7 and 5.1.
  - id: FPF-OPS13-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L4413-L4639
    description: Same edition; OPS.13 sections 4.4–4.5, supported response and review timing.
relations:
  - type: uses_model
    target: OM.M06
    note: Tracing the prior slot and feasible recovery shows whether the urgent request displaced an existing commitment.
  - type: requires_result
    target: OM.P08
    note: Check the common resource and affected operations when expedited work changes the sequence.
    condition: "The expedited response changes shared windows and feasibility or displacement is materially unresolved."
    result: "A checked response and recovery sequence, or a precise bound or gap, covering competing operations and protected work."
    reuse_or_stop: "Reuse sufficient current feasibility; independently authorized executable protection does not wait for ordinary backlog analysis."
  - type: continues_with
    target: OM.P09
    note: Reconcile the forecast and effective service terms for displaced work.
    condition: "The urgent disposition changes the feasible outlook for an existing service commitment."
    result: "The admitted response, displaced work, recovery sequence and affected existing promise."
    reuse_or_stop: "Stop without a new promise decision when existing terms remain supported; notification alone does not revise an agreement."
  - type: requires_result
    target: OM.P14
    note: Recover unrepresented work and its origin where that changes the admission decision.
    condition: "The urgency or displacement decision depends on consequential work omitted from the current account."
    result: "A bounded reconciliation of omitted work, its origin, existing accounting and affected resource demand."
    reuse_or_stop: "Reuse an adequate work account; omission alone does not establish urgency or require a full time-accounting exercise."
  - type: continues_with
    target: OM.P16
    note: "Use the protected return window to resume displaced work."
    condition: "A displaced obligation has an available return window but its next action or prior state is uncertain."
    result: "The interrupted case and version, the return window and its remaining obligation."
    reuse_or_stop: "Perform a known authorized next step directly. Count resumption when that step actually takes place."
---

# OM.P10 — Admit an Expedite and Account for Displacement

<a id="OM.P10:use"></a>
## Use this when

Tracing the prior slot and feasible recovery shows whether the urgent request displaced an existing commitment. [Read the causal model](../models/OM.M06-expedites-displacement-and-commitment-churn.md).

An incident lead, queue owner or service owner must decide whether an urgent request should take precedence, what can actually start and what existing work will lose its window. Return an immediate authorized response or a bounded admission recommendation, with displacement, recovery and commitment consequences.

Urgency means that further delay can change a specified consequence for this decision. It is not established by message frequency, seniority, age or an “urgent” label alone. Unplanned work can be an omitted necessary activity, new external demand or new knowledge within admitted work; those origins affect the later remedy but do not by themselves authorize immediate execution.

<a id="OM.P10:inputs"></a>
## Minimum inputs and actual capability

- The exact case/result, current evidence, consequence of delay, last useful response time and applicable urgency or protective-response rule. Recover the rule and decision authority already in force.
- The smallest effective response: inputs, access, permissions, required competence, duration basis, equipment and uninterrupted or interruptible window. If capability is absent, urgency alone does not create it.
- Current work sharing those resources, its checkpoint/restart conditions, WIP position, commitments and protected service. Include support, coordination, recovery and acceptance load, not only the urgent task's execution time.
- The actual holders of admission, priority, WIP, technical/release and commitment authority relevant to this action; one participant may hold several, but do not assume they coincide.
- A receiving role and route for the decision and notifications, including what constitutes receipt or agreement when the governing terms require them.

Use current sufficient records and the existing rule. Ask only for a gap that could change the response; ordinary backlog analysis must not delay a protective action already authorized and executable under its own conditions.

<a id="OM.P10:procedure"></a>
## Procedure

1. **Identify the trigger and remaining useful window.** Establish the case state, evidence and what delay can change. Work backward through detection, decision/routing, access, execution and verification/communication. An old request can remain less urgent than a new one whose recovery opportunity expires. If the window has already closed, state that fact and identify any remaining remedy.
2. **Apply existing protective authority directly.** When the rule's trigger, scope and execution conditions hold, the authorized response may proceed without fresh ordinary backlog permission. Record the rule and actual disposition. If the assignment is advisory, return that disposition to the authorized performer; the method itself does not grant the agent execution access. Preserve the evidence and remaining duties while further diagnosis continues.
3. **Separate the decisions that the trigger does not settle.** Establish whether the response is admitted, ready to start and permitted, and whether a priority or promise change needs another authority. An emergency rule may explicitly authorize an exception; use only its actual scope. Urgency does not silently repeal WIP, readiness, release or protected-condition rules. Return an unavailable authority or input to its holder while continuing independently permitted protection.
4. **Find the smallest feasible effective response.** Compare the current queue position, immediate containment, a suitable available alternative performer, safe interruption and later completion as applicable. Use qualified technical/specialist results for the response's effectiveness. Confirm the available skill and common resource windows. A substitute without the necessary capability is not an option, and a response that finishes after the useful window is not made timely by raising its priority.
5. **Account for displaced work and recovery.** Identify the exact work, resource and slot lost, the safe checkpoint, remaining work, restart/revalidation and next feasible continuation. Pausing a case need not return its WIP permit; apply the chosen boundary. Include coordination and affected shared-resource neighbours. Do not assume a one-hour urgent job causes exactly one hour of delay or that later free time restores a missed earlier acceptance window.
6. **Make the priority disposition under the actual rule.** Admit, retain ordinary order, defer, decline the request or seek a specified decision. Explain the consequence and comparison. Preserve protected classes and other governing constraints; do not invent one universal score for unlike consequences. If the rule already delegates the choice to a practitioner, use that authority instead of adding an unnecessary manager approval.
7. **Reconcile affected commitments separately.** Show the existing terms, changed feasible outlook and supported alternatives to the holder who can revise them. A proposed date remains a proposal until the governing agreement or rule makes it effective. Record required notification and receipt; a sent message or changed field is not accepted renegotiation. Keep the previous obligation and its current risk visible in the meantime.
8. **Observe the response and restore an explicit continuation.** Record the actual start/result, remaining incident work, safe resumed state and acceptance when those events occur. If the response restores service but leaves repair or verification outstanding, retain that work and its demand. Review early enough for another useful action. Close only the decision or work whose completion evidence exists.
9. **Investigate repetition only when it changes control.** For repeated conflicts, compare a few actual choices with declared priority, standing service obligations, resource assignments and evaluation rules. The resulting product may be a proposal for cover, protected windows, changed assignments or revised service terms. A lawful protective exception does not establish sabotage, and a changed priority label without a changed resource arrangement supplies no capacity.

<a id="OM.P10:result"></a>
## Return and sufficient short path

Return **case and consequence → effective rule/authority → response with available inputs and capability → admitted/held disposition → displaced work and recovery sequence → commitment/notification consequence → next observation or unresolved decision**. The immediate receiver is the person able to enact the response; the promise holder receives any separate service decision. An existing incident or queue record is sufficient if it carries these facts.

When a current rule, a suitable available slot and ready inputs settle the case without displacement, apply that short path and record the result. Do not create a comparison dossier merely because the request uses the word urgent. If a missing input prevents the intended action, return the specific blocker and independently feasible protection, rather than treating “urgent” as readiness.

**Constructed investigation.** An analyst's incident investigation is interrupted for an urgent response. Reserving Tuesday 10:00 gives the analyst a return window. It establishes no resumed investigation. If the next action was lost, use the checkpoint and [OM.P16](OM.P16-select-a-method-and-prepare-the-next-step.md#OM.P16:resume-short) to recover the last applicable finding and the remaining question. Record the actual restart when the analyst performs the next authorized check.

<a id="OM.P10:constructed-example-response-now-promise-decision-separately"></a>
## Constructed example: response now, promise decision separately

At 10:00 an incident meets an existing rule authorizing a qualified specialist to perform a protected response that must finish by 11:00. The specialist is available through 14:00 and has current access. The supplied response method takes 45 minutes including its required verification. Current work A is safely interruptible but needs 15 minutes to checkpoint and 15 minutes to resume; two hours of productive work remain. Its original plan was 10:00–12:00 followed by recipient acceptance at 12:00–12:15.

The authorized WIP rule allows two in-boundary episodes; A is the only one currently inside and remains counted while paused. The incident can use the available second permit. The standing incident authority covers the priority response, but not unilateral revision of A's customer promise. All times below are supplied scenario inputs, not general switching constants.

| Operation | Required window and effect |
|---|---|
| Preserve A's continuation state | 10:00–10:15; A remains in WIP |
| Execute and verify urgent response | 10:15–11:00; meets the rule's useful window under the supplied duration |
| Resume A | 11:00–11:15; restore the saved state and required context |
| Finish A's remaining productive work | 11:15–13:15 |
| Accept A | 13:15–13:30, if the supplied alternative acceptance slot is confirmed |

The urgent execution is 45 minutes, while checkpoint and restart add 30 minutes. A's accepted-result outlook moves from 12:15 to 13:30, a 75-minute difference, conditional on that acceptance slot. The service owner must account for any other work claiming the slot and notify the affected recipient under the service rule. A proposed 13:30 promise does not replace 12:15 until the authorized revision takes effect. The protected response need not wait for this ordinary promise negotiation.

A third ready request arriving during the incident has no available permit. It waits or uses a separately authorized exception; pausing A did not remove A from the controlled population. When the incident reaches the rule's release event, update WIP from that actual event, not from the estimated 11:00 finish.

**Changed condition — no safe interruption:** A's remaining operation is noninterruptible until 12:00. The table no longer supplies an effective response by 11:00. Inspect an actually qualified alternative, an independently permitted containment action or the relevant emergency exception/authority immediately. Do not pretend that a higher priority makes the specialist free or silently waive the operation's protection.

**Changed condition — existing delegated authority:** the same response is covered by a practitioner’s standing authority, a free slot and current inputs, with no competing work. Proceed under that rule; asking an additional manager to approve it would add delay without resolving a missing decision.

<a id="OM.P10:counterexample-apparent-urgency-and-conflicting-priorities"></a>
## Counterexample: apparent urgency and conflicting priorities

A request is called urgent because it was omitted from a planning document. Its supplied evidence shows no consequence of waiting until tomorrow, and no governing rule requires an immediate response. Another ready item already holds a valid near-term service commitment. Keep the ordinary admission comparison; omission is a reason to repair the work account, not sufficient grounds to displace the commitment.

If repeated actual choices contradict the declared project priority, inspect the competing service duties and assignments before inferring motivation. The result can confirm that authorized incident coverage explains the choices. If the rules truly demand the same person's simultaneous exclusive use, return that conflict and concrete feasible alternatives to the relevant authority; do not promise both.

<a id="OM.P10:costs-stopping-and-reopening"></a>
## Costs, stopping and reopening

Expedites consume response, switching, restoration and coordination effort and can invalidate neighbouring arrangements. Estimate those effects only as far as they can change the decision; do not impose an arbitrary percentage for “unplanned work.” Permanent reserve and cover require their own evidence and service choice.

Stop when the immediate decision is supported and the response/remaining continuation has a usable owner or explicit unresolved authority. If the assigned work includes execution, inspect its actual result before claiming completion. A restored service is not evidence that the underlying cause was removed, and a completed urgent action does not erase displaced obligations.

Reopen on a changed consequence, lost input/access, resource conflict, failed remedy, remaining work, new acceptance window or changed governing terms. Route an adverse observation immediately when waiting for the scheduled review would lose the remaining response opportunity.

<a id="OM.P10:grounds"></a>
## Grounds and checks

OPS.7 and OPS.13, by Anatoly Levenchuk, were read in full through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, source commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`. This method adapts their consequence, authority, response-timing and commitment distinctions. The displacement calculation is constructed, and no actual incident or customer agreement is asserted. FPF attribution follows its [licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md).

Development cases must vary existing protective authority, actual capability, WIP/interruption conditions and the authority to revise displaced promises.

<a id="OM.P10:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
