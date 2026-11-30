---
id: OM.G07
kind: guide
title: Operations Concepts and Distinctions
version: 0.1.0
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-11-30
editorial_status: published
distribution: public
topics:
  - library-use
intended_use: Resolve operating terms by the distinction that changes a decision and reach the method or model that develops it.
applicability:
  - Similar labels conceal different subjects, quantities, events or obligations in an operating question.
  - A reader needs a concept entry and its canonical AOM continuation without guessing a pattern title.
source_refs:
  - id: AOM-CONTENT-ARCHITECTURE-2026-11-30
    description: Authored concept index drawn from the existing AOM methods, causal models and receiving-result guides; each entry points to the material that develops its use.
relations:
  - type: explains
    target: OM.G04
    note: Supplies distinctions for choosing among the operating questions and conditional routes.
  - type: explains
    target: OM.P15
    note: Separates the subjects, resources, quantities and transitions used in a consequential operating account.
validation_refs: []
---

# Operations Concepts and Distinctions

Use this index when a word hides a distinction that can change the decision. Recover what the word refers to in the present operation, then read the linked method for its procedure and conditions. The definitions organize AOM usage; they do not replace a service's actual agreement, measurement rule or authority. The [purpose and architecture guide](../overview/operations-management-purpose-and-architecture.md) connects the terms into the work of an operations manager.

<a id="OM.G07:operating-result-and-receiving-use"></a>
## Operating result and receiving use

An **operating result** is the specified product, service contribution or continuing condition needed at the selected boundary. **Receiving use** is what its recipient does with that contribution and the result this work needs to produce. A procedure delivered to an engineer and the engineer's later inspection are connected contributions with different acceptance questions.

Name the recipient, version, condition and relevant time before judging completion or usefulness. A result can support another operation without directly measuring a business effect. Continue with [G01](../overview/from-team-work-to-recipient-use.md) or [P16](../patterns/OM.P16-trace-a-work-product-into-actual-use.md).

<a id="OM.G07:work-request-work-item-and-performed-work"></a>
## Work request, work item and performed work

A **work request** asks for a result or continuation. A **work item** is a bounded unit used to coordinate work under a stated policy; it can represent a customer case, a review or an implementation task. **Performed work** is the actual episode that attempts or achieves a transformation. A ticket records and coordinates work; its title or status does not by itself establish what happened.

A request may require several items and a final join. Counting both the parent request and its child tasks as independent customer results changes the population. Use [P13](../patterns/OM.P13-ground-and-qualify-a-work-request.md) for grounding, [G02](classify-work-for-a-decision.md) for a decision-specific classification and [P15](../patterns/OM.P15-reconstruct-the-operating-arrangement.md) for consequential work connections.

<a id="OM.G07:work-product-and-acceptance-basis"></a>
## Work product and acceptance basis

A **work product** is an identifiable result supplied by work for a recipient's use: a tested change, calculation, decision account, prepared input or another usable contribution. Its **acceptance basis** states the conditions under which the specified recipient can accept that result. A description of an intended product, a produced version and an accepted version remain distinguishable.

Define the immediate product at a useful boundary. An inquiry can validly return a supported uncertainty or negative finding; it need not produce the implementation that the inquiry was meant to inform. Use [P14](../patterns/OM.P14-select-a-method-and-prepare-the-next-step.md) to prepare the product and [P12](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md) to reconcile its receiving transition.

<a id="OM.G07:method-model-and-example"></a>
## Method, model and example

A **method** is a reusable way to obtain a kind of result under stated conditions. Its description explains the procedure and the conditions of use. A **model** represents selected relationships for an explanatory or decision use. An **example** supplies a particular situation in which those relationships or actions can be inspected. The method's description, a plan to apply it and its actual performance have different subjects.

Use a model to explain what could produce the observation and a method to obtain the result still needed. Inspect a case's supplied conditions before transferring its conclusion. [G04](../overview/compose-patterns-through-receiving-results.md) connects the contributions; [M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) and [C01](../cases/OM.C01-release-recovery-with-shared-qa.md) show a model and a worked operating situation.

<a id="OM.G07:capacity-and-qualified-provision"></a>
## Capacity and qualified provision

**Capacity** describes what can be supplied by specified resources under stated conditions and time windows. **Qualified provision** identifies the actual people, equipment, services, access and capability available for the operation. An unoccupied calendar does not establish that its holder can perform the work, and two people required together supply a joint window rather than two interchangeable servers.

State the resource, unit, window, qualification and any protected reservation. Separate an attainable rate or available hours from a feasible sequence for a particular result. [M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) develops these distinctions; [P05](../patterns/OM.P05-protect-shared-capacity-and-control-release.md) checks the operating arrangement.

<a id="OM.G07:load-remaining-demand-and-future-workload"></a>
## Load, remaining demand and future workload

**Load** is the demand placed on specified provision over a selected interval. **Remaining demand** concerns the work still required for the result, including consequential setup, review and returns. **Future workload** includes known later visits from work already accepted elsewhere in the route, even when it has not reached a resource's ready queue.

Preserve readiness and commitment status. Do not count one operation in both a parent estimate and its child task, or treat optional candidates as accepted obligations. [M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) explains prospective workload; [P11](../patterns/OM.P11-discover-and-account-for-invisible-work.md) recovers omitted demand and [P19](../patterns/OM.P19-reconcile-portfolio-starts-buffers-and-operating-commitments.md) compares cross-case consequences.

<a id="OM.G07:work-in-progress-and-queue"></a>
## Work in progress and queue

**Work in progress (WIP)** is the population admitted across a specified start boundary that has not crossed its specified exit boundary. A **queue** contains work waiting for a particular operation or condition. Work can be inside the chosen WIP boundary while waiting, and demand outside that boundary can still carry a commitment and elapsed customer wait.

Define the boundary, unit and treatment of returns, cancellation, splits and joins. A lower internal WIP count can move waiting upstream without changing the recipient's original wait. A long queue is an observation to explain; it does not by itself identify the operating constraint. Use [P02](../patterns/OM.P02-qualify-the-evidence.md), [P03](../patterns/OM.P03-discriminate-the-operating-constraint.md) and [P05](../patterns/OM.P05-protect-shared-capacity-and-control-release.md).

<a id="OM.G07:occupation-waiting-duration-and-age"></a>
## Occupation, waiting, duration and age

**Occupation** is the attention or equipment use an operation requires. **Waiting** is elapsed time before a needed input, resource, permission or receiving condition becomes available. **Duration** measures an interval between declared events under a declared clock. **Age** measures elapsed time from the selected start to the observation cutoff for an unfinished case.

Elapsed days do not establish person-hours. Completed-case durations omit still-open cases, while an item's age is not a promised remaining duration. Retain the original receiving clock when changing internal representations. [P02](../patterns/OM.P02-qualify-the-evidence.md) constructs the quantities, [M05](../models/OM.M05-records-acceptance-and-metric-distortion.md) explains distortions and [P18](../patterns/OM.P18-interpret-operating-signals-and-choose-a-response.md) considers the response.

<a id="OM.G07:throughput-and-accepted-output"></a>
## Throughput and accepted output

In a flow account, **throughput** is an exit rate for a declared population and interval. **Accepted output** counts results meeting the selected receiving completion condition. If cancellation also removes an item from the open population, total departures and accepted output differ. In an economic comparison, a monetary contribution uses its own definition and costs; it cannot be substituted for a work-item count.

Retain units, populations and event meanings when combining quantities. [P02](../patterns/OM.P02-qualify-the-evidence.md) and [C02](../cases/OM.C02-reconstructing-a-flow-from-events.md) develop flow accounting; [P09](../patterns/OM.P09-compare-service-and-fallback-options.md) develops a common-period operating comparison.

<a id="OM.G07:operating-constraint-and-bottleneck-candidate"></a>
## Operating constraint and bottleneck candidate

An **operating constraint** is a condition limiting the selected result under the stated arrangement and horizon. A visible queue, a long elapsed stage or a high utilization reading can make a resource a **bottleneck candidate**. Establishing its role in limiting the result requires checking the consequential route, actual demand and alternative explanations. A missing input or acceptance window can limit the result even when resource totals fit.

State which result is constrained and what observation or calculation supports the claim. [P03](../patterns/OM.P03-discriminate-the-operating-constraint.md) compares explanations and chooses a discriminating check; [M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) explains shared resource conflicts.

<a id="OM.G07:buffer-reserve-and-protected-availability"></a>
## Buffer, reserve and protected availability

A **buffer** protects a named operating requirement through a stated quantity, observation and response rule. **Protected availability** reserves qualified provision for a service or response condition. A quiet interval does not show that its protection is unnecessary. Input protection, deadline protection and incident response can use different clocks and actions.

Name what is protected, when a signal requires action, who may act and whether other work may borrow the provision with a feasible recall. Do not transfer a buffer color or universal percentage between different purposes. Use [P05](../patterns/OM.P05-protect-shared-capacity-and-control-release.md), [P18](../patterns/OM.P18-interpret-operating-signals-and-choose-a-response.md) and [T01](../tradeoffs/deliver-now-or-invest-in-future-capability.md).

<a id="OM.G07:forecast-target-and-commitment"></a>
## Forecast, target and commitment

A **forecast** is a supported statement about a future result under its data, model and assumptions. A **target** states a desired characteristic or outcome. A **commitment** establishes an obligation under the applicable agreement and authority. A revised forecast can require a commitment decision; it does not itself change the agreement.

Keep count, date, calendar and confidence questions explicit. Preserve the actual holder's authority to promise, revise or decline. [P06](../patterns/OM.P06-reconcile-scope-forecast-and-promise.md) connects scope, forecast and promise; [M13](../models/OM.M13-targets-distort-work-and-reporting.md) examines how targets and responses can affect work and reporting.

<a id="OM.G07:readiness-admission-and-release"></a>
## Readiness, admission and release

**Readiness** states whether the inputs and conditions needed for a particular next operation are available. **Admission** is a decision under the rule governing whether work may enter an operating arrangement. A **release permission** allows work to enter across a specified boundary; a **release event** is that entry when it occurs. Readiness for a bounded inquiry can require less than readiness for implementation, while a release permission does not create qualified capacity.

Name the operation being admitted, its resources and its receiving result. A new discovery during sound inquiry can change the next step without making the original request defective. Use [P04](../patterns/OM.P04-prepare-and-admit-work-proportionately.md), [P13](../patterns/OM.P13-ground-and-qualify-a-work-request.md) and [P05](../patterns/OM.P05-protect-shared-capacity-and-control-release.md).

<a id="OM.G07:handoff-responsibility-and-result-acceptance"></a>
## Handoff, responsibility and result acceptance

A **handoff** changes which participant or service is expected to continue specified work under an actual transfer rule. **Accepted responsibility** establishes ownership of that continuation. **Result acceptance** establishes that a stated result and version satisfy the receiving basis. Sending, receiving, starting, completing and accepting can be distinct events, even when one established transaction proves several together.

An owned service queue can supply responsibility without a personal acknowledgement. A test result accepted for one version does not establish final acceptance of every later release. [P12](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md) reconciles the events; [P16](../patterns/OM.P16-trace-a-work-product-into-actual-use.md) follows the product into use.

<a id="OM.G07:invisible-work-and-orphaned-work"></a>
## Invisible work and orphaned work

**Invisible work** is necessary or performed work absent from the selected operating representation. It may already be included in an estimate or performed under an adequate arrangement. **Orphaned work** is a required continuation for which the applicable rule and checked evidence do not establish responsibility, within the finding's scope.

Expose a contribution without double counting its load. An empty assignee or missing message leaves responsibility unresolved until the actual queue or transfer rule is checked. [P11](../patterns/OM.P11-discover-and-account-for-invisible-work.md) repairs the account of work; [P12](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md) reconciles the continuation. Their questions can coexist but need not have the same answer.

<a id="OM.G07:practice-adoption-and-usable-capability"></a>
## Practice adoption and usable capability

**Practice adoption** concerns whether a method is used under the conditions that make its result available in actual work. **Usable capability** concerns what a person or arrangement can perform with the needed access, inputs and support. Publishing instructions, completing training and performing a familiar example contribute different evidence.

Follow a consequential use and identify the preparation, supervision, review or support it still requires. A changed delegated scope can change those requirements. [P17](../patterns/OM.P17-establish-and-verify-practice-adoption.md), [M09](../models/OM.M09-method-to-use-drift.md) and [T02](../tradeoffs/local-autonomy-or-shared-oversight.md) develop the distinctions.

<a id="OM.G07:observation-explanation-and-operating-effect"></a>
## Observation, explanation and operating effect

An **observation** records a specified event or condition within its evidence limits. An **explanation** connects the observation to a proposed or supported mechanism. An **operating effect** is a change in the result or condition of the operation. A changed record, a feasible proposal and a performed intervention do not establish the same effect.

Preserve the time, population, version and alternative explanation that can change the conclusion. [P02](../patterns/OM.P02-qualify-the-evidence.md) qualifies the evidence, [P03](../patterns/OM.P03-discriminate-the-operating-constraint.md) discriminates the mechanism and [P10](../patterns/OM.P10-test-a-practice-change-and-decide-what-to-keep.md) prepares a bounded practice-change comparison.

<a id="OM.G07:trade-off-and-decision-horizon"></a>
## Trade-off and decision horizon

A **trade-off** relates changes in characteristics or consequences across feasible alternatives. The **decision horizon** identifies the period over which their demands, obligations and results must be compared. Present delivery, future capability, continuing service and protected response can compete for the same provision; their consequences may occur in different periods.

Keep mandatory protections and accepted obligations explicit while comparing alternatives. Released salaried hours, usable additional capacity and avoided cash payments are different consequences. [T01](../tradeoffs/deliver-now-or-invest-in-future-capability.md), [P09](../patterns/OM.P09-compare-service-and-fallback-options.md) and [P19](../patterns/OM.P19-reconcile-portfolio-starts-buffers-and-operating-commitments.md) connect the relevant accounts.

<a id="OM.G07:attribution"></a>
## Attribution and source scope

Authored AOM concept index: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Definitions and contrasts summarize the linked AOM material for navigation and preserve its conditions. Read the linked full method or model before applying it. Original source editions and bounded contributions are identified in [OM.G08](../../bibliography.md).
