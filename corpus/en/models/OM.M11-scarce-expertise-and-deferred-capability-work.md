---
id: OM.M11
kind: model
title: Scarce Expertise and Deferred Capability Work
version: 0.3.4
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-11-30
editorial_status: published
distribution: public
topics:
  - practice-capability
  - service-portfolio
  - flow-capacity
intended_use: Explain when present delivery and work intended to expand future capability compete for the same scarce qualified provision, and compare feasible bounded alternatives.
applicability:
  - Current service depends on a small set of qualified people or a required pairing.
  - Refactoring, learning, tooling or practice support also requires those people and is repeatedly deferred.
source_refs:
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
  - id: CIO-TAMEFLOW-2014
    description: The CIO's Guide to Breakthrough Project Portfolio Performance, supplied 2014 edition; chapter 2, When IT Is the System Constraint, on development and subsequent operation drawing on the same scarce provision.
  - id: TENDON-TAMEFLOW-2022
    description: Steve Tendon, The Book of TameFlow, edition 17 January 2022; chapters 8 and 14, future workload and productive/protective/excess capacity. No fixed reserve or universal gain is adopted.
  - id: AOM-OPS-GUIDES-2026-11-26
    description: Authored extension from selectively reviewed operating guides and library sources; public sources and contribution limits are identified in the bibliography.
  - id: FPF-OPS11.1-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L3886-L4180
  - id: FPF-OPS20-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L6293-L6593
  - id: AOM-R1R4-2026-11-26
    description: Internal design input from the R1–R4 review series; public methodological sources are identified separately in the bibliography. The examples below are constructed.
relations:
  - type: explains
    target: OM.P19
    note: Explains the dependence between current delivery and future capability demand on the same scarce provision. Pass dated build, run and capability demand only when their coexistence creates a cross-case or cross-horizon conflict; retain protection, transition and remaining qualification conditions.
  - type: explains
    target: OM.P15
    note: Explains why a capability-change route and continuing delivery must retain their actual common resources.
  - type: shows_boundary
    target: OM.P17
    note: Training and a published procedure do not establish usable receiving capability or retained practice.
validation_refs: []
---

# OM.M11 — Scarce Expertise and Deferred Capability Work

This is an authored causal model. Its feedback mechanism is a candidate explanation for a specified operation and horizon. A plausible capability improvement is not established future capacity.

<a id="OM.M11:question"></a>
## Question and boundary

Use this model when the same specialists must deliver today's result and perform work intended to reduce tomorrow's dependence on them. The latter may include simplifying a tool, making a method usable by another qualified practitioner, coaching a colleague or maintaining a newly introduced practice.

The question is whether shared qualified provision explains the deferral and whether a feasible change can improve the future position while preserving required service. Name the receiving result, relevant work family, present resource windows and horizon of the proposed benefit. Keep a local expertise concentration distinct from an enterprise-wide constraint: reducing it may not increase the result governed by another limiting condition.

<a id="OM.M11:mechanism"></a>
## Mechanism and observable quantities

The proposed mechanism is:

> Current work requires scarce qualified provision → the same provision is needed to change the tool, method or receiving capability → current obligations consume its usable windows → improvement work is deferred or receives insufficient support → the original dependence remains and continues to constrain those windows.

This is a possible reinforcing loop, not an inevitable trap. Deferral can be justified by a higher-value obligation, uncertain benefit, necessary recovery work or an unsuitable improvement method. The mechanism concerns the actual shared contribution; a manager's independent work on intake need not compete with a specialist's implementation window.

| Subject | What to recover |
|---|---|
| Current provision | Actual people, access, qualifications, availability and any required joint participation |
| Current demand | Accepted work, maintenance, review, recovery and support that use that provision |
| Proposed change | Specific reusable result or receiving capability, method, needed work and the later use expected to benefit |
| Transition demand | Design, coaching, trial, supervision, review and ongoing support, counted where they use the same resources |
| Future claim | What another practitioner or tool must demonstrably do, under which support conditions, before a capacity change can be counted |

Two specialists required to work together supply a joint window for that operation. Their separate availability totals do not create two independent production positions. The same people may work separately on other operations when the actual method permits it. Reconcile these uses rather than assigning a permanent capacity multiplier to the pair.

<a id="OM.M11:how-post-launch-work-can-reinforce-dependence"></a>
## How post-launch work can reinforce dependence

The original dependence loop can be reinforced by successful delivery. A new release may need monitoring, incident response, compatibility work and specialist review throughout its use. If those duties draw on the same specialists, later development and capability work have fewer usable windows even though no delivery has failed:

> A release enters use → a new continuing service obligation draws on the scarce provision → later build and improvement windows shrink → the work needed to transfer or reduce that support is itself deferred → subsequent releases can add further demand.

This is a conditional mechanism. A release may retire old support, require no material additional attention or be operated by independent qualified provision. Its support can also vary with uptake and incidents. Recover the actual duty, whether it is new or already included, its start/end or review condition, period and demand basis, responsible provision and receiving service. Keep observed load separate from a prospective scenario, and avoid adding both a parent support allowance and its included episodes.

For each consequential period compare continuing run work, accepted build work, protected availability and capability/transition work against the same usable calendars. The account must distinguish initial training and handover from later supervision, review and maintenance. A transfer that frees six hours after qualification may initially consume four more specialist-hours and may retain two hours of weekly review. It does not retroactively release the earlier window.

The [constructed portfolio case](../cases/OM.C03-portfolio-starts-and-operating-load.md) starts with forty usable specialist-hours: sixteen run, four protected and twenty available for build. A new six-hour recurring duty leaves fourteen for an eighteen-hour accepted package. That four-hour deficit holds under the stated period and obligations. A qualified handoff retaining two review hours can restore eighteen build hours later; its transition and acceptance still need separate support. Independent provision already capable of the new duty can preserve the original twenty immediately under the case's conditions. None of these quantities is a staffing or reserve norm.

<a id="OM.M11:competing-explanations-and-a-discriminating-check"></a>
## Competing explanations and a discriminating check

Distinguish a lack of qualified windows from a discretionary choice not to fund or schedule capability work, an ungrounded improvement, or an already performed improvement that is not being used. The next table applies to both the original dependence loop and the post-launch branch.

| Explanation | Evidence that would change the choice |
|---|---|
| Shared qualified windows prevent a feasible improvement start | Map actual current and proposed demands to the same people, required overlaps and calendars; identify a conflict or construct a feasible sequence |
| The improvement lacks a sufficiently grounded benefit or method | Recover the receiving use and what would demonstrate improvement; a label such as refactoring does not supply a benefit or an execution method |
| Capability exists, but access or assignments prevent its use | Check qualified alternatives and actual permissions before prescribing recruitment or training |
| Protected current work justifiably takes precedence | Recover the service or recovery obligation and available alternatives; preserve it while comparing a smaller trial, later slot or different provision |
| Improvement is already performed but adoption remains unsupported | Inspect later receiving work and support conditions; a merged tool change or completed course does not establish the proposed capacity |
| Post-launch service demand consumes the same future windows | Reconcile dated support duties before and after release, including retired service, uptake, actual performer and retained review; a launch count alone cannot establish added load |

Use enough detail to settle the resource question. A necessary load bound can exclude a proposed combination; a sum below capacity does not establish a feasible sequence. If benefit remains uncertain, return a bounded capability question rather than assigning hypothetical savings to a future plan.

<a id="OM.M11:constructed-case-and-changed-condition"></a>
## Constructed case and changed condition

Two qualified specialists must work together on a defined class of core-system changes. They have six overlapping hours in the selected window. Accepted current work requires five hours of their joint attention. A proposed simplification trial requires another two joint hours in that same window; its inputs are ready, but no qualified substitute is available.

The combined seven-hour demand exceeds the six-hour joint window. Counting twelve person-hours and comparing them with seven joint hours would mix units. The proposed combination is infeasible even before considering further dependencies. The arithmetic establishes this local bound, not a universal staffing need or a reason to drop the current obligation.

The owner can compare a smaller useful trial, an additional eligible common window, a later trial or an authorized change to current commitments. Each option needs a concrete receiving product. For example, a bounded trial could test whether a separated operation can be performed correctly by another qualified practitioner with stated support. A design document alone does not establish that capability, and the trial itself must fit a real window.

**Changed condition:** the proposed improvement can instead be carried out by an independent qualified team with an available window. Its required inputs are ready, and the original specialists' only contribution is already included in current work. The original shared-resource conflict no longer explains deferral. Check the separate team's route and receiving acceptance; do not retain the earlier infeasibility conclusion merely because the improvement has the same title.

**Protected-work condition:** a recovery obligation occupies the remaining shared window. Its expected consequence can justify postponing the trial. Record the reason and the event that will reopen the decision; the model does not prescribe borrowing recovery capacity or overtime.

<a id="OM.M11:options-burden-and-future-evidence"></a>
## Options, burden and future evidence

Compare changes to method, provision and scope that address the established difficulty. Options can include a smaller independent operation, qualified substitution, protected learning time, simplification, better support, a later attempt or retaining the current arrangement. Count the full transition and continuing support burden. Do not assume that automation, a new hire or a rewritten procedure supplies the missing capability immediately.

For a future-capacity claim, specify the work another practitioner must complete, its quality and acceptance conditions, the support included and the eligible resource windows. Observe that performance under those conditions. Independence from a coach and retention after support ends are stronger claims requiring their own observations. Useful supported performance can still count for a plan that actually includes the support and its resource cost.

A successful trial can justify the branch it tested. Estimating a continuing gain also requires the relevant work mix, demand, support cost and other dependencies. If current demand would not use the released provision, reducing dependence can have a reliability or resilience purpose without demonstrating increased throughput. State the actual intended benefit.

<a id="OM.M11:useful-return-stopping-and-recheck"></a>
## Useful return, stopping and recheck

Return **current result and protected obligations → actual shared provision → current and transition demand → supported feasibility finding → proposed capability and missing evidence → serious alternatives → bounded next product, resource condition and review trigger**. Use [OM.P15](../patterns/OM.P15-reconstruct-the-operating-arrangement.md) for the common resource account, [OM.P11](../patterns/OM.P11-discover-and-account-for-invisible-work.md) for omitted support work and [OM.P17](../patterns/OM.P17-establish-and-verify-practice-adoption.md) for receiving practice. [OM.P05](../patterns/OM.P05-protect-shared-capacity-and-control-release.md) and [OM.P10](../patterns/OM.P10-test-a-practice-change-and-decide-what-to-keep.md) now provide procedures for capacity regulation and a practice-change decision. Their presence does not make a trial ready or its outcome known.

Stop at a supported choice or a precise missing contribution. Do not require an enterprise-wide staffing model for a sufficient local bound. Reopen affected conclusions when qualification, joint-work requirements, resource windows, protected demand, receiving support or evidence for the proposed benefit changes.

<a id="OM.M11:reconsider-what-can-actually-be-delegated"></a>
## Reconsider what can actually be delegated

A different contributor can change the shared-demand account only for the work and decisions they can actually perform under the receiving conditions. Executing an established procedure and choosing a suitable method are different assignments. Include any required coaching, review, access and retained specialist judgment in the same calendar. A succession plan or a name in a tool supplies none of those contributions by itself. A qualified contributor with adequate current evidence can be used without repeating a training programme.

<a id="OM.M11:grounds"></a>
## Grounds and checks

OPS.11.1 supplies shared-resource reconciliation, qualified alternatives, transition work and construction of feasible arrangements. OPS.20 supplies the separation of publication, training, receiving performance and retention under stated support. These methods were read through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, source commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`. The feedback hypothesis and numerical example here are authored applications, not a full implementation of those methods. Attribution: Anatoly Levenchuk, FPF Library; see the [source licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md).

Evaluation cases M11-A/B/C distinguish conflict on required joint provision, warranted deferral for protected work and changed independent provision. They must preserve the difference between promised and demonstrated future capability.

Version 0.3.0 (26 November 2026) adds the conditional accumulation of post-launch run work and the distinction between transition and continuing handoff costs. The [public bibliography](../../bibliography.md#seven-book-sources) identifies the CIO and TameFlow editions, contributions and limits. Additional development branches must test a net-zero replacement duty, missing handoff qualification and an already qualified independent alternative. The extension establishes no enterprise support-load estimate.

<a id="OM.M11:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
