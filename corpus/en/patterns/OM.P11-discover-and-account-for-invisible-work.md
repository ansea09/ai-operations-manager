---
id: OM.P11
kind: pattern
title: Discover and Account for Invisible Work
version: 0.3.4
language: en
updated: 2026-11-30
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - handoffs-acceptance
  - flow-capacity
  - work-requests
intended_use: Recover consequential work missing from an operating account before interpreting capacity, progress or improvement.
applicability:
  - A plan, tracker or outcome report omits work that may affect the receiving decision.
  - The practitioner can inspect relevant work evidence and clarify its meaning with participants.
source_refs:
  - id: AOM-OPS-GUIDES-2026-11-26
    description: Authored extension from selectively reviewed operating guides and library sources; public sources and contribution limits are identified in the bibliography.
  - id: AOM-R1R4-2026-11-26
    description: Internal authored extension from discussion material; examples are constructed.
  - id: FPF-OPS-15-1-6888fbea
    url: https://github.com/ailev/FPF/blob/6888fbeafda36109c23755ae3bf8869c82d9cfc0/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5057-L5265
  - id: AOM-user-design-input-2026-11-20
    description: Request to make developer-tool improvements and other invisible work discoverable in the operating account.
relations:
  - type: continues_with
    target: OM.P12
    note: Use P12 when the material question is unclaimed continuation across a handoff.
    condition: "The work reconciliation identifies a necessary continuation without established responsibility."
    result: "The identified work or request, its supported necessity, transfer evidence and specific unclaimed continuation."
    reuse_or_stop: "Reuse established queue ownership; stop when the actual receiving rule already assigns the continuation."
  - type: requires_result
    target: OM.P16
    note: Use only when the observed receiving work needs reconstruction.
    condition: "The invisible-work account depends on unresolved actual use or adaptation of a supplied product."
    result: "A bounded observed receiving episode, adaptations and supported extra work with evidence limits."
    reuse_or_stop: "Reuse adequate use evidence; commission observation only when the missing contribution changes the operating account."
  - type: requires_result
    target: OM.P17
    note: Use only when the practice-support contribution needs qualification.
    condition: "Accounting for practice-support work requires a qualification of the receiving capability or support claim."
    result: "A bounded practice-use and support account for the relevant population, cases, time and conditions."
    reuse_or_stop: "Reuse an adequate support account; do not require a new adoption programme for an already supported work contribution."
validation_refs: []
---

# OM.P11 — Discover and Account for Invisible Work

This is an authored method for AI Operations Manager. Its procedures and constructed examples have received editorial review. It is available as a public source text.

<a id="OM.P11:use"></a>
## Use this when

People have less usable time than the plan assumes, a necessary tool or environment changes without appearing in the work account, or useful completed work disappears from a report of product deliveries. The question is which consequential work is missing, what evidence establishes it, and how its inclusion changes a particular operating decision.

Invisible means absent from the representation used for that decision. The same work may be visible in a repository and invisible in a capacity plan. Necessary future work can also be missing, but it must remain distinct from work already performed.

The first useful result is a bounded reconciliation: previously represented work, newly established work, necessary but unstarted work, unresolved candidates, and the consequences for the receiving plan or assessment. Complete enterprise-wide time accounting is not a prerequisite.

<a id="OM.P11:mechanism"></a>
## Mechanism and alternatives

Unrepresented work can consume the same resource windows assigned to visible deliveries. A plan that ignores it can overstate available capacity. A report counting only product tickets can also omit a useful enabling result, such as a repaired test runner or an improved developer tool.

Tool improvement may support a present delivery, maintain continuing service or change future capability. Its immediate resource cost and any future benefit are different claims. Neither ticket absence nor a low product-card count establishes waste or low individual productivity.

Serious alternatives include work already included in an estimate, duplicate records of one occurrence, an automated change requiring little human attention, activity outside the selected boundary, and a proposed improvement that was never performed. Distinguish these when they could change the capacity or value conclusion.

<a id="OM.P11:inputs"></a>
## Minimum inputs

- The receiving decision, operating boundary and observation window.
- The current plan or report, including what its estimates and completion rules already cover.
- A small set of relevant work traces: changes, build or support records, delivered artifacts, requests and participant accounts.
- The resource calendars or acceptance conditions needed for the particular conclusion.

A commit establishes a recorded repository change. It does not by itself establish human effort, the complete work episode, a benefit or an authorization. Use short participant walkthroughs or other evidence when those distinctions matter. Restrict collection to the work question; a general employee-activity inventory is unnecessary.

<a id="OM.P11:procedure"></a>
## Procedure

1. **Fix the account to repair.** Name the decision, period and inclusion rule. Ask whether the concern is actual resource use, remaining demand, a missing enabling result or the basis of a progress claim. Retain the original recipient and outcome boundary.
2. **Reconstruct a few consequential episodes.** Start from an actual change, support request, blocked delivery or necessary next result. Follow what participants had to do: repair a tool, prepare data, recover an environment, clarify a contract, coordinate a dependency, review, repeat a check or maintain a shared component. Searching only existing open tracker cards cannot reveal all work absent from the tracker.
3. **Establish the work and its status.** Recover purpose, performer or responsible service, occurrence window, result, evidence and the resource contribution the decision needs. Separate an established occurrence from a reported occurrence, an unverified candidate and necessary unstarted work. Keep unknown duration unknown or bounded; do not infer it from the time between commits.
4. **Reconcile with existing representations.** Check whether the episode is already inside a feature estimate, support allocation, shared service or another record. Count the same resource occurrence once while retaining its contributions to several results. Keep distinct genuine demands even if their labels match. Separate observed past use from remaining demand; do not add elapsed effort again to an estimate that already includes it.
5. **Classify the purpose without presuming its worth.** Identify current delivery, enabling/maintenance work, improvement of tools or methods, correction, coordination, or another supported purpose. Ask which result or continuing condition needs it and who can judge that result. Useful enabling work is not automatically avoidable overhead; an improvement proposal is not automatically valuable.
6. **Repair the decision at the smallest sufficient granularity.** Choose an existing work item, a bounded enabling item, a shared support allocation or an explicit observation gap. For recurring work, decide whether its ongoing load needs a resource allowance; its size requires a basis. Obtain the responsible decision about funding, priority, continuation, reassignment or stopping when needed. Recording work does not itself authorize new starts.
7. **Check the consequence and stop.** Reconcile the account without duplicates. State how the new information changes the plan, capacity assessment or interpretation, and what remains unchanged or unresolved. Stop once the receiving decision has a sufficient account; do not require a ticket for every small action.

<a id="OM.P11:result"></a>
## Return and dispositions

For each material item return its identity or provisional description, purpose, status, evidence, window, resource contribution or uncertainty, existing accounting link, disposition and affected decision. The output can be a short table:

| Disposition | Meaning and next use |
|---|---|
| Performed, not represented | Include the established contribution in the relevant actual-work account; separately estimate any remaining work |
| Performed, already accounted for | Make its contribution traceable without adding demand twice |
| Necessary, not started | Add an explicit prospective requirement or resolve whether it is required; do not report occurrence or benefit |
| Possible, unverified | Name the observation that would change the decision, or preserve a bounded conclusion |
| Outside the selected boundary | Explain the exclusion; inspect another account only if its decision needs the contribution |

If a discovered result or request has no supported continuation, pass that specific question to [OM.P12](OM.P12-reconcile-handoffs-and-recover-orphaned-work.md). Use [OM.P05](OM.P05-protect-shared-capacity-and-control-release.md) for joint capacity, [OM.P06](OM.P06-reconcile-scope-forecast-and-promise.md) for a revised promise and [OM.P10](OM.P10-test-a-practice-change-and-decide-what-to-keep.md) for testing an improvement. These are authored methods; their presence does not establish a performed check.

<a id="OM.P11:constructed-example-repairing-a-developer-tool"></a>
## Constructed example: repairing a developer tool

A developer repairs a local test-data generator needed for a feature's acceptance checks. The repository change, a successful relevant check and the developer's account establish the repair and its purpose. The product board contains only the feature. Before claiming missing load, the practitioner checks the feature estimate and support allocation.

If neither covers the necessary repair, the account adds that enabling work and its supported remaining demand to the same resource calendar. The repaired generator is recorded as a result supporting verification. Faster future delivery remains a hypothesis until observed under suitable conditions.

**Changed condition:** the feature's existing six-hour estimate explicitly includes two hours for this preparation. Adding a separate two-hour demand would produce eight hours by double counting. The correct action is to expose the included contribution, or split the estimate while preserving the total. These are supplied estimates, not measured work durations.

**Another boundary:** an automated dependency update created the repository change. Recover the human review and maintenance contribution if needed; do not infer a developer workday from the commit.

<a id="OM.P11:receiving-use-and-practice-support"></a>
## Receiving use and practice support

Include work that makes another person's use possible when it matters to the selected account: observing use, adapting a test procedure to a supported rig, coaching a contributor through a first change, and maintaining an agreed practice. Establish occurrence and resource contribution in the same way as other work; an invitation to a walkthrough does not prove it happened.

In a constructed case, the plan budgets only writing a procedure. A recorded joint trial shows that its author and receiving engineer also worked together on setup and execution. Reconcile those demands against both people's existing allocations. If the trial was already included in the estimate, expose the contribution without adding it again. A future improvement to procedure quality remains conditional.

Use [OM.P16](OM.P16-trace-a-work-product-into-actual-use.md) when actual use or adaptation is the unresolved question, and [OM.P17](OM.P17-establish-and-verify-practice-adoption.md) when support for receiving practice matters. Their possible value does not authorize a new observation programme. A jointly required pair consumes both participants' common window; it is not two independent units of service provision. [OM.M11](../models/OM.M11-scarce-expertise-and-deferred-capability-work.md) describes the possible longer-term dependence when this same provision is needed to improve capability.

<a id="OM.P11:recover-the-origin-of-unplanned-demand"></a>
## Recover the origin of unplanned demand

When the origin changes the response, establish what was known at the planning decision and what became known later. A necessary review omitted from the selected account, a new external request and a new technical requirement discovered during admitted work can all consume the same ten hours while calling for different decisions. The first may need an accounting or preparation repair; the second needs an admission and displacement decision; the third may change the remaining work, method and promise. These distinctions can overlap: a late-recorded external request can also be absent from a plan.

Record only the consequential origin, time known, current necessity, performed/remaining status, existing accounting link and affected commitment. Do not label every discovery a planning failure or infer urgency from the word unplanned. An estimate that already covers the review needs no extra ten-hour demand. A new requirement does not automatically authorize a start or make deferral impossible. Use [OM.G02](../concepts/classify-work-for-a-decision.md) for distinctions that change the decision and [OM.P07](OM.P07-admit-an-expedite-and-account-for-displacement.md) when a time-critical exception actually applies.

An allowance for recurring unknown work needs the relevant observed population, uncertainty and operating purpose. A fixed percentage from a book is not that basis. If stopping or moving discovered work is proposed, preserve its receiving, protection and recovery uses, the disposition of any accepted obligation, transition work and the window actually released. [OM.P14](OM.P14-select-a-method-and-prepare-the-next-step.md) prepares that choice; recording a proposed removal does not release capacity.

<a id="OM.P11:trade-offs-stopping-and-recheck"></a>
## Trade-offs, stopping and recheck

More observation costs attention. Prefer a bounded walkthrough tied to an actual decision over continuous detailed tracking with no receiving use. Making work visible can require changing priorities or reducing the promised product scope; it does not create extra capacity. Stopping an enabling activity may remove a necessary operating condition, so identify that dependency before recommending removal.

Reopen when the work mix, estimate boundary, resource arrangement or tool-support obligation changes, or when evidence changes the claimed purpose or occurrence. A bounded reconciliation does not establish the percentage of invisible work across the enterprise or an individual's productivity.

<a id="OM.P11:grounds"></a>
## Checks and grounds

The evaluation specification includes P11-A through P11-D: necessary tooling, work already included, necessary but unstarted work, and an activity trace insufficient to establish effort. Check that each case changes the conclusion as its conditions change.

The event/record, shared-occurrence and observation-boundary distinctions reuse OPS.15.1 by Anatoly Levenchuk, FPF Library, read through MCP FPF Tools at snapshot `20261119T202929Z-3964e08513d7fa2d`, source commit `6888fbeafda36109c23755ae3bf8869c82d9cfc0`. The discovery and reconciliation procedure is an AI Operations Manager design proposal developed from the user's requirement. It is not a quotation of OPS or an observed enterprise intervention. Source licensing is recorded in the [pinned FPF licensing notice](https://github.com/ailev/FPF/blob/6888fbeafda36109c23755ae3bf8869c82d9cfc0/LICENSING.md).

Version 0.2.0 adds the bounded R1–R4 application above and links to the new methods. The earlier source edition remains its historical basis; this extension does not requalify that source.

<a id="OM.P11:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
