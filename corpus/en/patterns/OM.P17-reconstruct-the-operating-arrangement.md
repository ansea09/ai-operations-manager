---
id: OM.P17
kind: pattern
title: Reconstruct the Operating Arrangement
version: 0.3.11
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - flow-capacity
  - handoffs-acceptance
  - service-portfolio
intended_use: Recover the transformations, receiving conditions and shared provision needed to explain a bounded operating result or compare a change.
receiving_result: "An account of how the work reaches its recipient shows the decision maker which handoffs, resources and acceptance conditions support the result and which connections remain uncertain."
applicability:
  - A team can describe its tasks but cannot connect them to a recipient's usable result or continuing service.
  - Accounts, diagrams, tracker records or actual episodes disagree about a consequential route, resource or completion condition.
source_refs:
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
  - id: AOM-OPERATING-GUIDES
    description: The bibliography identifies the guide sections and other sources used in this AOM extension.
  - id: FPF-OPS11.1-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L3886-L4180
  - id: FPF-A3.2.DE-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/FPF-Spec.md?plain=1#L12266-L12452
relations:
  - type: requires_result
    target: OM.P02
    note: Reuse a sufficiently grounded question; invoke P02 only when a material purpose or receiving-use gap remains.
    condition: "A material purpose or receiving-use gap prevents choosing the scope of the operating reconstruction."
    result: "A sufficiently grounded operating question and intended receiving result."
    reuse_or_stop: "Reuse sufficient current grounding; do not repeat qualification merely because a new diagram is proposed."
  - type: offers_alternative
    target: OM.P18
    note: Trace actual receiving use when that connection is unresolved rather than expanding the whole enterprise model.
    condition: "The same bounded question concerns one supplied product entering actual receiving work, and a focused episode can settle it without a wider route reconstruction."
    result: "A supported account of the product, receiving operation, material adaptations and result needed by that one question."
    reuse_or_stop: "Choose the sufficient account for this question, including an existing one; P18 is not a substitute for an unresolved multi-operation resource arrangement."
  - type: tests_hypothesis
    target: OM.M10
    note: Recovered configuration changes and return paths provide evidence for testing the proposed revalidation-loop explanation.
---

# OM.P17 — Reconstruct the Operating Arrangement

<a id="OM.P17:use"></a>
## Use this when

A department diagram shows who belongs together, a tracker shows statuses, and participants describe what they do. These descriptions can each be useful while leaving the operating question unanswered: what must happen for the recipient to obtain the result, and which shared conditions can prevent it?

Start with one named decision, result and interval. The first useful product is a compact account of the necessary work and its consequential connections, with supported facts, assumptions and gaps distinguishable. A table or short explanation can suffice. Reuse an adequate current model; do not require a new diagram or a full enterprise decomposition.

<a id="OM.P17:mechanism"></a>
## Mechanism and alternatives

A local account can hide a shared specialist, an external prerequisite, a return for correction or the final recipient's acceptance. Combining such accounts can then overstate capacity or treat local completion as delivery. The discrepancy may instead be only a difference in presentation: two views can answer different questions without either being false. Resolve the discrepancy that changes the current decision.

Keep the stream of customer cases distinct from work that creates or changes their tools. Releasing a reusable component can enable many later cases; it is not a new performance of that development work for each customer case. A product class, its released version, deployed instances and the recipient's use have different boundaries. Follow the connection needed now and leave an immaterial distant business effect unresolved.

<a id="OM.P17:inputs"></a>
## Minimum inputs

- The recipient, required result or continuing service, relevant interval and operating question.
- Available accounts of the route, work products, cases, events and resource provision, with their source and date.
- Evidence for at least the consequential connection under review, or a feasible way to obtain it from records and participants.
- Applicable receiving criteria, commitments and authority where they affect the answer.

These are evidence needs, not mandatory tracker fields. If a missing contribution prevents a stronger answer, identify that contribution and return the supported smaller result.

<a id="OM.P17:procedure"></a>
## Procedure

1. **Fix the outside result.** State what the recipient must be able to do, what work product or continuing condition supports that use, and what establishes availability. Separate that condition from an internal card's closure. For a service purchased as readiness, a quiet interval may satisfy the service without any completed incident.
2. **Follow one consequential case or service episode.** From available records and participant accounts, recover what changes, the inputs required for each change, its output and the next use. Follow branches, joins, returns and external contributions where they matter. Check explicitly for parallel admission or clearance branches that must join before delivery (such as legal, licensing, security or recipient-window readiness), and for the maintenance and update loop of the line's own tooling (validators, test stands, release scripts) whose failure or drift can halt primary output without being part of the customer product ([OM.P14](OM.P14-discover-and-account-for-invisible-work.md)). If the route is not known, mark the proposed connection as a hypothesis and identify the observation that could establish it. A box labelled “resolve” does not supply a professional method.
3. **Separate operations from their provision.** For each consequential operation, identify the required competence, access, tool or facility and its occupied intervals. Distinguish active attention, reserved availability and unattended processing. Recover whether different station names refer to the same person or resource. One team can provide several operations, and one route can cross teams. A pair that must work together supplies a joint window; two names do not create two independent execution positions. Check what competing work—post-release signals, incident reviews or neighbouring streams—shares the same owner's or stand's calendar so capacity is not treated as dedicated to one pipeline.
4. **Recover coordination and receiving conditions.** Establish who may request, promise, accept responsibility, declare completion and accept the result under the applicable arrangement. Identify the evidence for those acts separately from their resource demand. A shared parent case can coordinate several teams without removing their local handoffs. Preserve its identity and original waiting boundary; counting completed children does not establish the parent's accepted result.
5. **Reconcile the accounts against episodes.** Compare the spoken account, process description, tracker and actual evidence for the same subject/version and interval. Classify each material discrepancy as supported omission, inconsistent meaning, delayed recording, changed practice or unresolved evidence. Do not choose the prettiest diagram or presume the tracker is the operation. Use [OM.P14](OM.P14-discover-and-account-for-invisible-work.md) for consequential work missing from the account and [OM.P15](OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) for unclaimed continuation.
6. **Retain only detail that changes the answer.** Ask whether two arrangements with the same proposed summary could give different answers. If so, retain the distinguishing dependency or restrict the claim. Keep an external block compact when its qualified receiving condition suffices. If a proposed change alters its load, configuration or commitment, reopen that premise. No answer about the entire enterprise is required to resolve a bounded local question.
7. **Test the explanation and return.** Follow the recovered inputs forward to the required result, preserving common resources and joins. For a change proposal, identify exactly which relation changes and count transition work and displacement. A necessary load bound can reject an arrangement; a favorable total does not prove a feasible schedule. Return the account and its consequence, or the precise missing professional input, resource condition or decision. Use [OM.P16](OM.P16-select-a-method-and-prepare-the-next-step.md) to prepare a useful continuation when needed.

<a id="OM.P17:result"></a>
## Return and short path

Return the question and scope, receiving result, consequential operations and products, shared provision, receiving/authority conditions, source-grounded discrepancies and the supported decision implication. Preserve assumptions and the trigger for revision. The account may support a diagnosis, comparison, reuse decision or bounded unknown; it does not itself authorize a process change.

For a familiar request whose existing route, provision and acceptance remain adequate, cite that account and inspect only the changed connection. Stop when the decision no longer depends on an unresolved material distinction. Modeling effort must have a receiving use.

<a id="OM.P17:constructed-example-two-stations-use-one-specialist"></a>
## Constructed example: two stations use one specialist

A team must prepare two evidence packages and have both accepted. Preparation needs two hours of a specialist per package; review needs one additional hour of that same specialist under a rule that permits the two roles to be combined. Separate tracker columns are named Preparation and Review. The specialist has four eligible hours in the chosen interval; no other contributor can provide these operations.

The columns do not supply separate capacity. The two packages require six specialist-hours, so both cannot complete within the four-hour window under this arrangement. The model records the packages, their preparation-to-review dependencies, the common resource and the acceptance event. It does not infer that the specialist works slowly or that adding any employee would solve the problem.

**Changed condition:** a different qualified and authorized reviewer supplies the review work. The original six-hour demand on one specialist no longer applies. Reconcile the reviewer's actual windows and each package's readiness before claiming a feasible completion. A new name in a plan is insufficient.

**Different question:** if the user only asks whether both packages have already been accepted, reliable acceptance records for the required versions can settle that question without reconstructing the schedule.

<a id="OM.P17:turn-the-account-into-a-checkable-operating-answer"></a>
## Turn the account into a checkable operating answer

Keep the state of the work product distinct from the state of the work performed on it. A test attempt can end without the required product condition being achieved. A description can be accepted for its agreed purpose while later use and the target system's effect remain unobserved. Recover the relevant events and evidence rather than assigning one universal meaning to Done. The intended journey, an actual case route and the diagram representing either are different subjects.

For a scheduling question, pass a finite set of consequential operations to [OM.P08](OM.P08-protect-shared-capacity-and-control-release.md): required inputs and predecessors, duration assumptions, each resource's occupied intervals, calendars, joint participation, setup and permitted interruption. Preserve unattended intervals and required operator returns. Construct and check a feasible sequence, or identify a violated necessary bound. Failure of one proposed order does not prove that no order fits. A favorable load total does not prove that one does.

For a forecast question, pass the receiving result, necessary scope, actual counting events and changed conditions to [OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md). A deterministic feasible schedule does not establish a delivery probability. If a signal changes a premise, revisit affected dependencies and other work sharing the same provision; do not reopen unrelated evidence merely because the drawing was redone.

In a constructed case a specialist has three available hours split into a two-hour and a one-hour window. A required uninterrupted three-hour operation does not fit even though its total demand equals the available time. If an established method allows a valid checkpoint with no extra setup and all receiving conditions remain met, the split windows may become usable; record that actual method and check the resulting sequence. A different specialist with an unused calendar does not help without the required competence, access and authority.

The [release-recovery case](../cases/OM.C01-release-recovery-with-shared-qa.md) follows raw events through this account to a bounded decision. It is a constructed teaching case.

<a id="OM.P17:a-sufficient-definition-of-workflow"></a>
## A sufficient Definition of Workflow

For a question about measuring or controlling a flow, return a compact **Definition of Workflow**: the counted unit and identity; start and end events; necessary states and transition/exit rules; WIP admission and permit-return policy; blocker/return/cancellation dispositions; calendar and observation convention; service expectation with its evidential status. Distinguish a target, observed percentile, conditional forecast and accepted agreement. Preserve the separate recipient boundary if it extends beyond the team's local Done.

Use the few boundaries that change this decision. A board is a representation of these choices; its columns do not establish actual work, available competence or an implemented policy. Keep a dated version and a mapping when workflow states change so earlier events remain interpretable. A blocked card moved outside a displayed column retains its original waiting history and any participation in the actual WIP rule. The event reconstruction belongs to [OM.P04](OM.P04-qualify-the-evidence.md).

For shared provision, include prospective visits already implied by admitted or committed work, even if they have not reached the local queue. Keep optional demand separate from admitted work and remaining resource load separate from case residence time. [OM.M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) tests the explanation; [OM.P21](OM.P21-reconcile-portfolio-starts-buffers-and-operating-commitments.md) is appropriate only when the account reveals a consequential cross-case conflict.

Kanban Pocket Guide chapters 4/6/8 and TameFlow chapter 8 supply the authoring input; see the [public bibliography](../../bibliography.md#OM.G08:seven-book-sources). No universal state count, cadence, SLE or WIP limit follows from these books.

<a id="OM.P17:trade-offs-and-recheck"></a>
## Trade-offs and recheck

More detail can expose a relevant coupling but adds observation and maintenance work. A shared service can reduce duplication while adding setup, coordination or waiting. Splitting one tracker card can make work visible while leaving the physical route unchanged. Compare the consequence needed for the decision rather than optimizing the model's size or card count.

Reopen the affected account after a changed receiving condition, route, resource identity, qualification, calendar, configuration or authority. Reuse unaffected parts. A reconstructed arrangement is a model with evidence limits; a calculated consequence is conditional on that model, and a changed model is not evidence that the operation changed.

<a id="OM.P17:grounds"></a>
## Checks and grounds

OPS.11.1 by Anatoly Levenchuk, FPF Library, supplies receiving-result construction, route/resource distinctions, shared-participant reconciliation, sufficient detail and conditional comparison. A.3.2.DE supplies the description-use discipline: expose operations, inputs, reasons and stops needed by the recipient. Their complete bodies were read through MCP FPF Tools in snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`; pinned sources appear above. See the [source licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md).

The reconstruction procedure and example are an authored application, not a claim to implement all OPS.11.1 dependencies. Evaluation scenarios must test reconstruction from raw accounts, shared resources, legitimate compact reuse and a materially changed receiving condition.

<a id="OM.P17:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
