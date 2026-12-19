---
id: OM.P21
kind: pattern
title: Reconcile Portfolio Starts, Buffers and Operating Commitments
version: 0.1.16
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-19
editorial_status: published
distribution: public
topics:
  - service-portfolio
  - flow-capacity
  - commitments-forecasting
intended_use: Resolve a bounded conflict among starts, continuing service, shared provision, reserves and accepted results across cases or horizons.
receiving_result: "A comparison of feasible plans and their effects on existing commitments lets the decision maker choose what to start, hold or decline, or identify what still prevents a choice."
applicability:
  - Individually reasonable admission, service, improvement or financial decisions cannot coexist under the same resource and protection conditions.
  - New releases create future operating demand or a proposed reallocation moves burden to another commitment or recipient.
source_refs:
  - id: FPF-OPS19-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L6056-L6292
    description: OPS.19, Reconcile Simultaneous Operating Work Across Cases and Scales; complete body read through MCP FPF Tools in snapshot 20261125T054841Z-7b084255babf17c2.
  - id: FPF-MA8-9d38fbf
    url: https://github.com/ailev/FPF/blob/9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf/DPFs/Management%20DPF%20Suite/MANAGEMENT-ACCOUNTING-PRINCIPLES-FRAMEWORK.md?plain=1#L1343-L1518
    description: MA.8, customer and product economics over time, including cohort terms and later service.
  - id: TENDON-TAMEFLOW-2022
    description: Steve Tendon, The Book of TameFlow, edition 17 January 2022; chapters 8–9, 12–17, especially future workload pp. 127–133, protection pp. 226–230, and execution/governance pp. 248–270.
  - id: CIO-TAMEFLOW-2014
    description: The CIO's Guide to Breakthrough Project Portfolio Performance, 2014 edition, chapters 2–4, 6 and 8. These chapters inform the guide’s treatment of build and run demand and portfolio protection.
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
relations:
  - type: requires_result
    target: OM.P08
    note: Reuse checked common-resource sequences, reserve terms and bounds for the affected alternatives; obtain only the missing feasibility result and include each donor's displaced work.
    condition: "The cross-case choice depends on unresolved common-resource feasibility, reserve terms or displacement."
    result: "Checked sequences, reserve terms or necessary bounds for the affected alternatives and each donor obligation."
    reuse_or_stop: "Reuse adequate local accounts; obtain only the missing feasibility result and keep protected service explicit."
  - type: requires_result
    target: OM.P09
    note: Preserve the exact current promise and a qualified outlook where the choice changes delivery; a changed start or forecast does not revise the promise.
    condition: "The portfolio choice affects a delivery promise whose supported outlook or disposition is unresolved."
    result: "The exact current promise, qualified outlook and effective authority or unresolved commitment decision."
    reuse_or_stop: "Reuse a current sufficient promise account; changing the portfolio start does not revise the promise automatically."
  - type: requires_result
    target: OM.P12
    note: Obtain a whole-period operating and dated-money comparison when it can change the choice; a ratio ranking cannot replace that result.
    condition: "Whole-period economics, indivisible expense, demand or dated funding can change the cross-case choice."
    result: "A qualified common-period operating and dated-money comparison for the feasible alternatives."
    reuse_or_stop: "Reuse an adequate comparison; omit a new financial model when economics cannot change the bounded decision."
  - type: continues_with
    target: OM.P20
    note: Route a current exception or required protection through its own evidence and authority; a portfolio comparison must not delay an already authorized response.
    condition: "The cross-case account identifies a current exception or protection question needing its own response."
    result: "The affected service or result, interpretable signal, existing protection and actual authority conditions."
    reuse_or_stop: "Use an already required authorized response directly; portfolio comparison must not delay it or repeat an adequate disposition."
  - type: explains
    target: OM.C03
    note: Explains the cross-case reconciliation demonstrated by the constructed build/run case, including future-load conflict, transition cost, independent provision and the difference between a schedule and an executed commitment change.
---

# OM.P21 — Reconcile Portfolio Starts, Buffers and Operating Commitments

Use this method when a portfolio, service or resource owner must reconcile decisions that are individually reasonable but collectively incompatible. A team can have permission to launch, a support owner can have an obligation to sustain the result, and the next project can already hold the same specialist's future window. Resolving that conflict requires an operating choice across those scopes.

Return a short supported reconfiguration, bounded continuation, justified refusal or unresolved decision. This authored method does not supply authority to change an enterprise.

<a id="OM.P21:enter-only-for-the-unresolved-cross-case-question"></a>
## Enter only for the unresolved cross-case question

**Can we start another project with the people already committed?** Which promised work needs the same people in the same window? If both jobs fit and service and reserves stay covered, show the windows. Stop there if the question was only about capacity. If someone must choose which work starts, identify who can make that choice.

**When to continue**

Starting now could displace work or protection another recipient relies on. When that changes the decision, use the procedure below.

**What the recipient gets**

Options for the portfolio owner showing what can start now or later, what each option displaces and who can agree to the change.

**Who decides what can start?** Allocating or scheduling shared time does not by itself confer authority to choose among competing starts. Name the role authorized to choose which initiative starts. When that assignment is unknown, state how to establish it—check the current rule for choosing among competing initiatives or ask the person scheduling the shared specialists who is authorized to resolve the start conflict—while keeping the feasible options, leaving the contested start open and protecting current support commitments until decided. If a service promise would have to move, separately name who can revise that promise.

Use [OM.P08](OM.P08-protect-shared-capacity-and-control-release.md) when one current resource arrangement settles the question, P09 for one forecast/promise reconciliation, and P12 for a comparison their adequate results already support. Reuse a mature integrated account if it preserves the material conditions. Neither the word portfolio nor the number of projects requires a new master plan.

Open this method when a proposed local choice exports delay, burden, cost or risk to another case, continuing service, protected reserve or future horizon and that consequence changes the answer. Name the exposed choice: start another package, lend a specialist, launch a support-intensive feature, consume time margin, open an improvement trial or hold current work.

<a id="OM.P21:minimum-account"></a>
## Minimum account

If you lend a specialist to another team this week, which existing job loses that time? Who relies on its result, and who can agree to move it? If both jobs can fit, show the windows in which the specialist can do each one.

For the decision period, identify the results already promised, the work each still needs, and which qualified people, equipment or funds the options draw on. Check when each input will be ready and which contributions must come together before the recipient can accept the result. Record the commitments and protections each option would affect, who can change them, and any missing fact that could change the choice.

Build work, run/service work and capability work can overlap in time while remaining distinct work. A shared person or common goal does not make them successive phases of one process. For intended work, retain the planned conditions; for actual work, retain occurrence evidence. The board, schedule and financial account describe these subjects and can omit a material relation.

<a id="OM.P21:procedure"></a>
## Procedure

1. **State the local choice and conflicting result.** Identify the recipient, useful service or accepted outcome, period, local reason for the proposal and the consequence that could defeat it. Say whether the request is an assessment, comparison, recommendation or authorized decision. A scoped explanation can complete an assessment without implementing a change.
2. **Recover simultaneous current and future claims.** Include consequential accepted packages, continuing support, incident/recovery protection, preparation, returns, improvement and transition work. Follow known upstream packages to their later resource visits even when no item has arrived in the local queue. Keep optional demand separate from obligations and actual ready work separate from prospective load. Count a shared occurrence once; retain its contributions to several results.
3. **Extend the horizon only where it changes the choice.** For a new release, identify what run, monitoring, review, compatibility or recovery demand begins, ends or changes after adoption. Use dated assumptions and uptake conditions, including retirement or transfer of old work. For capability work, include learning, mentoring, receiving use and continuing support. A completed release or training plan does not establish the projected capacity gain. [OM.M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) and [OM.M11](../models/OM.M11-scarce-expertise-and-deferred-capability-work.md) explain the candidate mechanisms.
4. **Keep the protections distinct and executable.** Recover each buffer or reserve's protected result, units, location, source of provision, replenishment/consumption events, size basis, usable response window and actual authority. A ready-work buffer protects a resource against missing input; a commitment time reserve protects a receiving event; reserved capacity protects an ability to respond. Budget is spendable only under its actual terms and cannot supply unavailable competence or an earlier window. Do not spend the same reserve independently in several alternatives or branches.
5. **Construct materially different whole arrangements.** Compare the current arrangement with a changed start/order, bounded hold, qualified handoff, narrower agreed outcome, additional provision or a supported refusal where applicable. Preserve mandatory joins and recipient acceptance. For each arrangement identify the exact donor work or protection that loses a resource, and the receiving result expected to improve. A green donor dashboard does not establish spare qualified capacity.
6. **Check feasibility, then compare consequences.** Use P08's necessary bounds and checked sequences for the actual windows, interruptions, predecessors and joint work. A failed ordering rules out that ordering; a violated necessary bound can rule out the whole requested combination within its assumptions. Include preparation, donor recovery, coordination and transition. Compare service, cash, quality, recovery and evidence on their own subjects. Use [OM.P12](OM.P12-compare-service-and-fallback-options.md) when whole-period economics, indivisible expense, demand or dated funding changes the choice. Do not average unlike consequences into an unsupported score or let a contribution-per-hour ranking decide accepted obligations.
7. **Who decides which work starts?** Name the role authorized to choose among the feasible options; scheduling authority alone does not confer that choice. If that role is unknown, check the active rule for choosing among competing initiatives or ask the person scheduling the specialists who is authorized to resolve the start conflict, and until that answer arrives keep the feasible options visible, leave the contested start open and keep current support commitments protected. If a start would displace promised work, use the agreement to identify who can revise the promise and whose consent they need.
   - **Constructed example.** Two products need the same specialist on Tuesday. After allowing for support and mentoring, only one can start. Under the rule in this example, the portfolio owner chooses which product starts and the team lead books the specialist. Starting both would displace a promised support visit. The service agreement allows the service owner to move the visit only with the customer's consent. Until a revised date takes effect, keep the visit and ask the portfolio owner which product to start.
   - One person may hold several roles. Use existing delegations without adding approvals. A coordinator's recommendation cannot settle a choice reserved to another decision maker. Check who may borrow a reserve, change priority, release a product or accept a handoff when the option calls for it. Independently authorized protection can proceed while the remaining conflict is resolved. Preserve existing obligations until their permitted revision takes effect.
8. **Return the disposition with an executable continuation.** State what may start, what remains held, what is preserved, the supported reason, affected recipients, remaining input or decision, and a useful review trigger. Where the task includes authorized execution, verify the actual event and receiving result before reporting it. A proposed reallocation is not implemented capacity; a revised forecast is not a revised agreement.

<a id="OM.P21:read-future-workload-without-mistaking-it-for-readiness"></a>
## Read future workload without mistaking it for readiness

A compact account can use these positions:

| Position | Decision-relevant content |
|---|---|
| Case or continuing service | Stable identity, result, recipient and commitment status |
| Future claim | Required operation or recurring duty, readiness/dependency, duration basis and prospective period |
| Provision | Actual qualified resource, occupied or reserved windows and independent protection |
| Receiving relation | Mandatory join, acceptance, support or other condition needed for the result |
| Alternative | Changed start, sequence, allocation or scope; displaced work and transition |
| Disposition | Supported choice or exact gap, decision maker, remaining obligation and review condition |

Only maintain detail that can affect the decision. Normalize within each resource and calendar before comparing demands. A count of projects or the longest average elapsed column does not establish how much qualified provision is required. Conditional future scenarios should remain distinct; do not silently sum mutually exclusive options as though all are committed, or ignore simultaneous obligations because they have different sponsors.

An analytical comparison horizon need not be a common deadline. Use a real integration point when multiple contributions are jointly required. Do not invent a shared commitment for independent recipients to make timelines line up. Conversely, if one mandatory contribution is late, a healthy aggregate or high count of completed children does not satisfy that joint result.

For software packages, use the [team workload and progress example](../overview/software-operations.md#OM.G09:help-or-replan) to decide whether to help now or revise the portfolio. If a shared component or test window determines the sequence, check [what gates development and delivery](../overview/software-operations.md#OM.G09:portfolio-dependencies) and [when the agreed project plan sets package order](../overview/software-operations.md#OM.G09:critical-chain-software).

<a id="OM.P21:reallocate-only-the-provision-the-receiver-can-use"></a>
## Reallocate only the provision the recipient can use

Check the donor's current and prospective work, skill, access, setup and hand-back before lending a person or window. Determine whether the receiving work requires joint help or permits independent execution. Include any retained supervision, specialist review and recovery of interrupted donor work. A transfer from a low-risk project can create a later acceptance conflict that its current color does not show.

For a reserve, establish whether the applicable policy permits borrowing and whether recall can preserve the protected response. If not, compare another arrangement. For time margin, check the actual dependency chain and available response: adding nominal days cannot recreate a missed earlier review or funding window. For money, inspect whether an authorized payment can obtain the needed qualified provision in time. These are different operating changes.

When a current constraint appears to move, distinguish a changed workload/capacity regime from one transient disruption or a stale monitoring basis. Use P20/P06 only for the unanswered interpretation. Preserve independently sufficient protection while investigating; do not repeatedly move starts and people solely to follow the latest red point.

<a id="OM.P21:customer-cohorts"></a>
## Can we support the next customer group when its work overlaps earlier commitments?

Group customers only where their starting date, terms or service needs materially change the choice. Put each group's onboarding, support and eventual exit work on the same dated calendar as service already sold. Identify which duties continue if new sales stop. Check the actual qualified windows, protected capacity and any work the start would displace. Separate observed service demand from assumptions about future uptake, renewals or support.

When choosing the mix of paid work, contribution per hour on one scarce resource can help if there is attainable demand, the same resource limits both arrangements and the others can absorb the new load. A second scarce skill, a purchased capacity block or displaced sales can reverse that ranking. Compare the whole feasible plans over the same dates: sales less the costs that actually vary with those sales, changes in operating expense, and any additional investment. Preserve previously accepted orders when sequencing the selected work. The number of tickets closed does not establish sales. [Throughput Economics, scope of the ratio](../../bibliography.md#OM.G08:throughput-economics-2019)

For each feasible schedule, show the payer's available funds when a required payment falls due. Include the terms and dates for receipts, the obligations those funds must already cover, and who can authorize a purchase or provide financing. If intake fits but a second month's support collides with an existing promise, return the schedule conflict to the service owner. If the calendar fits but an advance would arrive too late, return the dated shortfall to the funding decision maker. Reopen the affected option when provision, authority or terms change. See the [worked capacity and funding comparison](../cases/OM.C03-portfolio-starts-and-operating-load.md#OM.C03:customer-cohorts-and-cash) and [MA.8 on customer economics over time](https://fpf.tools/MA.8).

<a id="OM.P21:result"></a>
## Return and stopping boundary

The decision maker should be able to use one short account:

> **Choice and conflict:** the proposed local action and the wider result it threatens. **Basis:** the simultaneous work, future load, current terms and protected conditions used. **Alternatives:** the checked arrangements and where each moves burden. **Return:** the supported reconfiguration, bounded continuation, refusal or unresolved decision. Say who decides which work starts, who can allocate the time and, if a promise would change, who can authorize the revision. Include the next useful action. Where authority is unclear, leave the affected decision open and specify which rule to check or whom to ask. **Review:** the changed condition that could reopen this result.

A known incompatibility across every permitted arrangement supports infeasibility or a justified refusal; show the excluding bound or argument. Missing information supports an unresolved return, not proof of impossibility. For an existing obligation, a hold or refusal still needs any applicable notice, remedy or authorized revision. A new request can be declined under the actual standing terms without inventing an unaccepted obligation.

Stop when the receiving decision has adequate support or its precise missing result is visible. Observation, coordination and account maintenance have costs; count them where they consume the contested resource. Reopen affected decisions after a changed service obligation, ready date, mix, calendar, return, acceptance, reserve rule, uptake assumption, support capability or source of authority. Retain unchanged adequate results.

<a id="OM.P21:constructed-application-and-contrasting-returns"></a>
## Constructed application and contrasting returns

In [OM.C03](../cases/OM.C03-portfolio-starts-and-operating-load.md), one expert has forty usable hours: sixteen for continuing run work, four protected, and twenty available for build. A release adds six recurring expert-hours, leaving fourteen for an eighteen-hour accepted build package. The deficit is established under that window. The empty local build queue at the planning cutoff conceals the future conflict.

A support handoff eventually leaves only two expert-hours of continuing review, restoring eighteen build hours, but its four-hour training transition does not repair the current deadline. The case therefore returns that branch as a future conditional arrangement with a separate current commitment decision. When independently qualified provision can already absorb the new six-hour support duty without expert supervision, the baseline expert sequence becomes feasible again. These different returns follow changed conditions, not a universal preference for starting, hiring or deferring.

**Short path:** an existing portfolio arrangement already accounts for the same support demand, qualified windows, acceptance and protection. Reuse it and apply the current admission rule. Rebuilding a network diagram adds no decision value.

<a id="OM.P21:grounds"></a>
## Grounds and checks

OPS.19 by Anatoly Levenchuk supplies the cross-case operating decision, preservation of distinct work and measures, materially different arrangements, protection, authority and truthful unresolved outcomes. Its complete body was read through MCP in the pinned snapshot above; see the [licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md). The named portfolio procedure and case are authored applications rather than a claim to implement every OPS dependency.

The books contribute future workload, build/run coupling, separate buffer purposes and timely executive decisions. Their numerical promises, universal constraint rules, forced common deadlines and blanket bans on changing commitments are not adopted. The [public bibliography](../../bibliography.md#OM.G08:seven-book-sources) identifies the editions, contributions and transfer limits. A dashboard alone does not create trust; actual responses, authority and conditions for reporting concerns matter independently.

Development cases must vary future load at identical current queues, donor loss, protected versus excess availability, transition versus steady-state capacity, real versus artificial joins, and qualified independent provision. Include sufficient positive continuations, supported refusals and exact unresolved returns.

<a id="OM.P21:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
