---
id: OM.G07
kind: guide
title: Operations Concepts and Distinctions
version: 0.3.0
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-13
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
  - id: FPF-OPS-WORK-UNITS-9d38fbf
    description: OPS.3 and OPS.Reference section 4 distinguish work units, products, records and events. The software configuration and flow examples are authored applications.
  - id: AOM-WORK-ITEM-BOUNDARIES-2026-12-01
    description: Authored decision criteria for choosing work-item boundaries and preserving the receiving result when several items contribute to it.
  - id: TENDON-TAMEFLOW-2022
    description: Chapters 9, 11 and 13–14 distinguish DBR input protection, CCPM/MOVE deadline protection and protective capacity on nonconstraints.
  - id: Operations-Science-Applied-2026
    description: Chapters 3, 9 and 12–13 distinguish inventory, time and capacity protection and the service and cost conditions for choosing their combination.
  - id: FPF-OPS8-9d38fbf
    description: OPS.8 separates queues, buffers and reserves by protected purpose, eligible content, replenishment and timely response.
relations:
  - type: explains
    target: OM.G04
    note: Supplies distinctions for choosing among the operating questions and conditional routes.
  - type: explains
    target: OM.P17
    note: Separates the subjects, resources, quantities and transitions used in a consequential operating account.
  - type: explains
    target: OM.P22
    note: Separates indicator roles, lead-time clock boundaries, policy pins and homonymous measurement labels before setting targets.
---

# Operations Concepts and Distinctions

Use this index when a word hides a distinction that can change the decision. Recover what the word refers to in the present operation, then read the linked method for its procedure and conditions. The definitions organize AOM usage; they do not replace a service's actual agreement, measurement rule or authority. The [purpose and architecture guide](../overview/operations-management-purpose-and-architecture.md) connects the terms into the work of an operations manager.

<a id="OM.G07:operating-roles-and-work"></a>
## Who does the work, who is responsible and who can decide?

Start with the result someone needs and the decision due now. A **task** is a bounded piece of work with an intended result. A **project** coordinates tasks to achieve a specified result within a defined scope. A task can also belong to a continuing service. An **operation** is a step such as comparing records or applying a correction. Identify its inputs, method, usable window and expected result.

A **role** describes a function in this work. An **assignment** establishes who holds that role for which task, project or operation and for how long. Use the applicable agreement or standing rule to check the assignment. Establish capability, availability and authority to act separately.

| Question | Name to use in this handbook | What establishes the answer? |
| --- | --- | --- |
| Who asked for the result? | **Requester** | The request and the scope in which that party acted. The **initiator** is the originator of the request or purpose. A requester may be acting for someone else. |
| Who does this operation? | **Performer** | State the operation. A plan identifies a proposed performer, an assignment identifies the assigned performer, and evidence of execution identifies the actual performer. The three may differ. |
| Who is responsible for the whole task? | **Task owner** | The assignment covers the task through its agreed end, including any required follow-up. A tracker assignee may cover just one step. |
| Who is responsible for the project result? | **Project owner** | The applicable project mandate defines the result and the extent of responsibility. Check separately who can change scope, funding or a joint commitment. |
| Who must continue this case now? | **Person or service responsible for the next action** | The applicable transfer rule and evidence for this case and version. A service can accept work into its queue before an individual performer or time slot is known. |
| Who owes the result to another party? | **Party responsible for the agreed result** | The agreement and any effective transfer of obligations. A provider may engage a partner to perform the work while retaining its obligation. |
| Who needs to use the result? | **Recipient** | Identify the particular result, use and time. A customer, payer, requester or beneficiary may have another role in the same case. |
| Who can make this choice? | **Decision maker** | Identify the decision and the rule conferring authority at the relevant time. For acceptance, name the person authorized to accept that version or the standing rule that settles it. A reviewer supplies a judgment within the review scope. |

One participant can hold several roles. Name only those that affect the decision. State the scope and duration of an assignment when either matters. A change of performer can leave the task, its owner and the original waiting time intact. A change of owner requires evidence that responsibility transferred. Keep an unknown assignment open.

**Example.** A service accepts an address correction. The task owner is responsible for both registers. One performer has read access and compares them at 09:00. Another may need to make an authorized correction before the recipient uses the address at noon. A match in both registers could already satisfy that condition if the agreement requires only the correct state. A promise to carry out and verify a specific change needs evidence of that action.

A **rule** specifies what applies under stated conditions. An **event** is something that happened, such as a shift accepting a handoff. A **state** can hold over an interval, such as waiting for a write window. A **record** captures what a person or system reported about a rule, event or state. Its value as evidence depends on what the source can establish for this question. Check the applicable version, period and scope. For a measurement, also name the population, unit, clock and decision it informs. Use [P02](../patterns/OM.P02-ground-and-qualify-a-work-request.md) to settle the assignment, [P03](../patterns/OM.P03-frame-the-agreed-result.md) to agree the result and [P15](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) to check a transfer.

<a id="OM.G07:operating-result-and-receiving-use"></a>
## Operating result and receiving use

An **operating result** is the specified product, service contribution or continuing condition needed at the selected boundary. **Receiving use** is what its recipient does with that contribution and the result this work needs to produce. A procedure delivered to an engineer and the engineer's later inspection are connected contributions with different acceptance questions.

Name the recipient, version, condition and relevant time before judging completion or usefulness. A result can support another operation without directly measuring a business effect. Continue with [G01](../overview/from-team-work-to-recipient-use.md) or [P18](../patterns/OM.P18-trace-a-work-product-into-actual-use.md).

<a id="OM.G07:work-request-work-item-and-performed-work"></a>
## Work request, work item and performed work

A **work request** asks for a result or continuation. A **work item** exists when participants or their system identify a particular scope of intended or actual work for separate tracking. It may cover a case, a review or a technical change. Its origin, boundaries and continuation rule help people recognize the same item when the plan, assignee or record changes. Creating a tracker record can establish an item under the team's convention. A mirrored record can represent the same item. **Performed work** is what someone actually did, such as building a package or checking it on a device. Its occurrence and result require evidence of that episode.

A request may require several items and a final join. Counting both the parent request and its child tasks as independent customer results changes the population. Use [P02](../patterns/OM.P02-ground-and-qualify-a-work-request.md) to ground the request, [G02](classify-work-for-a-decision.md#OM.G02:choose-work-item-boundaries) to choose work-item boundaries and [P17](../patterns/OM.P17-reconstruct-the-operating-arrangement.md) to connect related work.

<a id="OM.G07:work-product-and-acceptance-basis"></a>
## Work product and acceptance basis

A **work product** is something the work produces or changes for a recipient's use. A test report, an executable package and a set of sample data each qualify. Each has its own identity and check for suitability. Its **acceptance basis** states the criteria and authority for accepting that version. The person who can accept it may differ from the recipient who will use it. A description of an intended product, a produced version and an accepted version remain distinguishable.

Define the immediate product at a useful boundary. An inquiry can validly return a supported uncertainty or negative finding; it need not produce the implementation that the inquiry was meant to inform. Use [P16](../patterns/OM.P16-select-a-method-and-prepare-the-next-step.md) to prepare the product and [P15](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) to reconcile its receiving transition.

<a id="OM.G07:flow-unit-work-item-and-work-product"></a>
## Flow unit, work item and work product

A **flow unit** is the object chosen for tracing and counting in a particular model of flow. Specify how to recognize one such object, the boundary it crosses and the events that mark its entry and exit. A team following the coordination of work can trace a work item as responsibility changes. A test lab following software handed over for verification can trace an identified package from receipt to disposition. Other questions can call for tracing a case, a device or a batch.

One work item can cover several builds and checks. Several work items can contribute to one package. Link an event to the item, package version or check it actually concerns. A return to the lab can add another visit while the release work item continues. Use the [measurement method](../patterns/OM.P04-qualify-the-evidence.md) to specify what counts at the boundary, and the [release example](classify-work-for-a-decision.md#OM.G02:version-group-release-item-and-release-type) to interpret version groups.

<a id="OM.G07:software-configuration-and-release-candidate"></a>
## Software configuration and release candidate

A **software configuration** specifies the versions of the components, their relevant settings and how they fit together. A manifest describes this composition. A build produces a package in a configuration. A team can approve the manifest before the package exists. Build, verification and availability each require evidence for the actual package. To recognize the actual package, identify the build artifact and any material dependencies or settings that a source tag alone leaves open. A **release candidate** is a particular configuration or package being considered for release. Say whether the candidate is still a proposed composition or an existing package available to check.

In a constructed example, a team tracks one work item for releasing version 8 of a trail-map app to field crews. Package A fails the offline-restart test. For package B, the tester repeats that check and checks the changed map index on the supported device. Both checks pass, and the agreed crews receive access to B. Within the item's continuation rule, that gives one release work item, two candidate packages, three check episodes and one delivered version. A question about the crews' actual use would require evidence from the field.

When a candidate changes, attach the existing evidence to the package and conditions it covered. Determine which conclusions the change could affect, repeat the checks needed for the current decision and carry forward evidence that still applies. [Configuration changes and revalidation](../models/OM.M10-configuration-churn-and-revalidation-loops.md) and [tracing a product into use](../patterns/OM.P18-trace-a-work-product-into-actual-use.md).

<a id="OM.G07:method-model-and-example"></a>
## Method, model and example

A **method** is a reusable way to obtain a kind of result under stated conditions. Its description explains the procedure and the conditions of use. A **model** represents selected relationships for an explanatory or decision use. An **example** supplies a particular situation in which those relationships or actions can be inspected. The method's description, a plan to apply it and its actual performance have different subjects.

Use a model to explain what could produce the observation and a method to obtain the result still needed. Inspect a case's supplied conditions before transferring its conclusion. [G04](../overview/compose-patterns-through-receiving-results.md) connects the contributions; [M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) and [C01](../cases/OM.C01-release-recovery-with-shared-qa.md) show a model and a worked operating situation.

<a id="OM.G07:capacity-and-qualified-provision"></a>
## Capacity and qualified provision

**Capacity** describes what can be supplied by specified resources under stated conditions and time windows. **Qualified provision** identifies the actual people, equipment, services, access and capability available for the operation. An unoccupied calendar does not establish that its holder can perform the work, and two people required together supply a joint window rather than two interchangeable servers.

State the resource, unit, window, qualification and any protected reservation. Separate an attainable rate or available hours from a feasible sequence for a particular result. [M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) develops these distinctions; [P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md) checks the operating arrangement.

<a id="OM.G07:load-remaining-demand-and-future-workload"></a>
## Load, remaining demand and future workload

**Load** is the demand placed on specified provision over a selected interval. **Remaining demand** concerns the work still required for the result, including consequential setup, review and returns. **Future workload** includes known later visits from work already accepted elsewhere in the route, even when it has not reached a resource's ready queue.

Preserve readiness and commitment status. Do not count one operation in both a parent estimate and its child task, or treat optional candidates as accepted obligations. [M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) explains prospective workload; [P14](../patterns/OM.P14-discover-and-account-for-invisible-work.md) recovers omitted demand and [P21](../patterns/OM.P21-reconcile-portfolio-starts-buffers-and-operating-commitments.md) compares cross-case consequences.

<a id="OM.G07:work-in-progress-and-queue"></a>
## Work in progress and queue

**Work in progress (WIP)** is the population admitted across a specified start boundary that has not crossed its specified exit boundary. A **queue** contains work waiting for a particular operation or condition. Work can be inside the chosen WIP boundary while waiting, and demand outside that boundary can still carry a commitment and elapsed customer wait.

Define the boundary, unit and treatment of returns, cancellation, splits and joins. A lower internal WIP count can move waiting upstream without changing the recipient's original wait. A long queue is an observation to explain; it does not by itself identify the operating constraint. Use [P04](../patterns/OM.P04-qualify-the-evidence.md), [P06](../patterns/OM.P06-discriminate-the-operating-constraint.md) and [P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md).

<a id="OM.G07:occupation-waiting-duration-and-age"></a>
## Occupation, waiting, duration and age

**Occupation** is the attention or equipment use an operation requires. **Waiting** is elapsed time before a needed input, resource, permission or receiving condition becomes available. **Duration** measures an interval between declared events under a declared clock. **Age** measures elapsed time from the selected start to the observation cutoff for an unfinished case.

Elapsed days do not establish person-hours. Completed-case durations omit still-open cases, while an item's age is not a promised remaining duration. Retain the original receiving clock when changing internal representations. [P04](../patterns/OM.P04-qualify-the-evidence.md) constructs the quantities, [M05](../models/OM.M05-records-acceptance-and-metric-distortion.md) explains distortions and [P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md) considers the response.

<a id="OM.G07:throughput-and-accepted-output"></a>
## Throughput and accepted output

In a flow account, **throughput** is an exit rate for a declared population and interval. The **departure rate** counts all exits per unit of time. **Accepted output** counts results meeting the selected receiving completion condition. **Accepted throughput** divides that count by the duration of the observation window. If cancellation also removes an item from the open population, total departures and accepted output differ. In an economic comparison, a monetary contribution uses its own definition and costs; it cannot be substituted for a work-item count.

Retain units, populations and event meanings when combining quantities. [P04](../patterns/OM.P04-qualify-the-evidence.md) and [C02](../cases/OM.C02-reconstructing-a-flow-from-events.md) develop flow accounting; [P12](../patterns/OM.P12-compare-service-and-fallback-options.md) develops a common-period operating comparison.

<a id="OM.G07:operating-constraint-and-bottleneck-candidate"></a>
## Operating constraint and bottleneck candidate

An **operating constraint** is a condition limiting the selected result under the stated arrangement and horizon. A visible queue, a long elapsed stage or a high utilization reading can make a resource a **bottleneck candidate**. Establishing its role in limiting the result requires checking the consequential route, actual demand and alternative explanations. A missing input or acceptance window can limit the result even when resource totals fit.

State which result is constrained and what observation or calculation supports the claim. [P06](../patterns/OM.P06-discriminate-the-operating-constraint.md) compares explanations and chooses a discriminating check; [M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) explains shared resource conflicts.

<a id="OM.G07:buffer-reserve-and-protected-availability"></a>
## Buffer, reserve and protected availability

A **buffer** is provision that absorbs specified variation to protect an operating requirement. It may exist informally: an early preparation habit, spare qualified availability or stock held against uncertain replenishment can already provide protection. Making its purpose, observation and response explicit allows participants to manage that protection. An accumulated queue alone does not establish a useful buffer.

Distinguish **what provides the protection** from **where and why it is used**. Inventory, time and capacity are different means. DBR and CCPM/MOVE identify particular control arrangements, not an exhaustive list of all buffers.

| Provision or arrangement | What it protects and how to recognize it | What it does not establish |
|---|---|---|
| Time margin; CCPM project or TameFlow MOVE buffer when that arrangement is used | Room between planned completion of the relevant work and the required receiving event. CCPM/MOVE execution control relates consumption of the shared margin to progress and a feasible response. | The calendar interval supplies no qualified labour or equipment. An arbitrary gap before a date is not by itself a managed CCPM/MOVE buffer. |
| Drum-Buffer-Rope (DBR) buffer at the constraint | Enough eligible input to protect the constraint's useful operating window while input is replenished. Observe ready work, its demand on the constraint and replenishment coverage. | Incomplete requests, obsolete inputs and excess backlog do not establish this protection. Coverage expressed in hours still describes input protection, not deadline margin. Reusing valid check results for an unchanged candidate (OM.M10) shortens repeat verification but supplies no queued input if arrivals stop, and isolating work environments reduces interference or switching loss without creating an input buffer. |
| Capacity reserve or protected availability | Qualified people, equipment or other provision available for the specified response in a usable window. In TameFlow, **protective capacity** specifically means additional capacity on nonconstraints to recover disturbances and sustain the constraint. | A named substitute, unqualified idle time or a contractor without an available window is not usable reserve. Capacity beyond productive and protective needs is **excess capacity** in TameFlow's distinction. |
| Material or finished-goods stock held for protection | Eligible stock protects availability during variable demand or replenishment. A safety-stock policy identifies its protection relative to the replenishment model. | All on-hand inventory is not safety stock. Reserved, quarantined or inaccessible goods are not free supply for a new claim. This stock is not necessarily a DBR buffer. |

Why does Steve Tendon call the DBR buffer a **time buffer**? On his board, work ready for the constraining operation sits in its *Waiting for* column. That work buys time: the constraint can keep working while the next eligible input travels from release to the constraint. To size the buffer, ask how long replenishment takes and how much usable work the constraint needs over that interval. A target expressed in cards represents a desired minimum supply. If jobs vary in size, check the processing time they actually cover.

The TameFlow **MOVE buffer** protects a different event: delivery of the target scope by the agreed date. Its consumption is read against progress toward delivery. Both buffers can operate in the same flow. A fully supplied constraint can still miss a handoff; a MOVE warning can arise while the constraint has ample input. [Follow a DBR pull from the board to replenishment](../patterns/OM.P08-protect-shared-capacity-and-control-release.md#OM.P08:choose-buffer-protection).

The label **resource buffer** is ambiguous across methods and local practice. Establish whether it means held capacity, prepared input or a resource-readiness signal. A request for the performer to attend leaves their actual availability open. Use **capacity reserve** when the intended meaning is usable reserved capacity.

Name what is protected, when a signal requires action, who may act and whether other work may borrow the provision with a feasible recall. A quiet interval does not show that protection is unnecessary. The same time margin, stock or resource window cannot independently cover simultaneous competing claims. Use [P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md#OM.P08:choose-buffer-protection) to choose the combination, [P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md) to interpret a signal and [T01](../tradeoffs/deliver-now-or-invest-in-future-capability.md) for a protection-versus-investment choice. Do not transfer a buffer color, fixed percentage or model formula between different purposes without its conditions.

<a id="OM.G07:forecast-target-and-commitment"></a>
## Forecast, target and commitment

A **forecast** is a supported statement about a future result under its data, model and assumptions. A **target** states a desired characteristic or outcome. A **commitment** establishes an obligation under the applicable agreement and authority. A revised forecast can require a commitment decision; it does not itself change the agreement.

Keep count, date, calendar and confidence questions explicit. Identify the decision maker authorized to promise, revise or decline. [P09](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md) connects scope, forecast and promise; [P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md) distinguishes five uses of a measure in operating decisions (orientation signal, forecast, target, commitment and release/safety gate) and records policy-pin boundaries; [M13](../models/OM.M13-targets-distort-work-and-reporting.md) examines other uses such as resource allocation and rewards. Record each use separately when the same value informs several decisions.

<a id="OM.G07:lead-time-and-elapsed-clock-boundaries"></a>
## Lead time and elapsed clock boundaries

The label **lead time** hides three different operating clocks that cannot substitute for one another:

- **Customer or service lead time** measures elapsed time from a customer's request or order to delivery of the recipient-usable result, including intake, waiting, processing, handoffs and release.
- **Change lead time** (in software delivery, often called DORA Lead Time for Changes) runs from the first commit for a change to that change running in production. For a branch, this handbook uses its first non-merge commit for the change. A post-merge clock omits earlier work. Measure any further interval to verified recipient availability separately.
- **Quoted lead time** is the interval stated to a customer. Check the terms to see whether it is a commitment. **Planning lead time** is a scheduling parameter. Either can differ from the observed duration.

By contrast, **cycle time** measures residence between declared internal start and finish boundaries. Always state the start event, end event, counted unit and clock resolution (`minutes/hours` versus `inclusive calendar days`) before comparing lead times across stages or teams. Continue with [P04](../patterns/OM.P04-qualify-the-evidence.md), [P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md) or [G09](../overview/software-operations.md).

<a id="OM.G07:dora-homonyms-and-measurement-vs-compliance"></a>
## DORA delivery metrics and EU DORA compliance

The abbreviation **DORA** refers to two unrelated frameworks that require different operating methods:

- **DORA delivery metrics** (*DevOps Research and Assessment*) are five software-delivery performance indicators—deployment frequency, change lead time, failed deployment recovery time, change fail rate and deployment rework rate—used as contextual flow and stability signals, not individual KPIs or universal maturity targets.
- **EU DORA** (*Digital Operational Resilience Act*, Regulation (EU) 2022/2554) is a financial-sector regulatory regime governing ICT operational resilience, traceable change evidence and controlled emergency-change bypasses (where an urgent bypass defers evidence assembly within a closing window rather than skipping accountability).

Establish which DORA the question concerns before selecting a method. Use [P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md) and [P04](../patterns/OM.P04-qualify-the-evidence.md) for indicator design and measurement qualification; use [P11](../patterns/OM.P11-verify-acceptance-and-closure.md) and [G09:release-decision](../overview/software-operations.md#OM.G09:release-decision) for regulated release evidence and emergency-change controls.

<a id="OM.G07:readiness-admission-and-release"></a>
## Readiness, admission and release

**Readiness** states whether the inputs and conditions needed for a particular next operation are available. **Admission** is a decision under the rule governing whether work may enter an operating arrangement. A **release permission** allows work to enter across a specified boundary; a **release event** is that entry when it occurs. Readiness for a bounded inquiry can require less than readiness for implementation, while a release permission does not create qualified capacity.

Name the operation being admitted, its resources and its receiving result. A new discovery during sound inquiry can change the next step without making the original request defective. Use [P07](../patterns/OM.P07-prepare-and-admit-work-proportionately.md), [P02](../patterns/OM.P02-ground-and-qualify-a-work-request.md) and [P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md).

<a id="OM.G07:handoff-responsibility-and-result-acceptance"></a>
## Handoff, responsibility and result acceptance

A **handoff** changes which participant or service is expected to continue specified work under an actual transfer rule. **Accepted responsibility** identifies the person or service responsible for that continuation under the rule. Check the performer, capacity and permission for the operation separately. **Result acceptance** establishes that a stated result and version satisfy the receiving basis. Sending, receiving, starting, completing and accepting can be distinct events, even when one established transaction proves several together.

An owned service queue can supply responsibility without a personal acknowledgement. A test result accepted for one version does not establish final acceptance of every later release. [P15](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) reconciles the events; [P18](../patterns/OM.P18-trace-a-work-product-into-actual-use.md) follows the product into use.

<a id="OM.G07:invisible-work-and-orphaned-work"></a>
## Invisible work and orphaned work

**Invisible work** is necessary or performed work absent from the selected operating representation. It may already be included in an estimate or performed under an adequate arrangement. **Orphaned work** is a required continuation that remains unclaimed after the applicable ways of accepting responsibility have been checked and ruled out for the case. If the evidence cannot settle whether a person or service accepted it, report **responsibility unresolved** and identify the missing check.

Expose a contribution without double counting its load. An empty assignee or missing message leaves responsibility unresolved until the actual queue or transfer rule is checked. [P14](../patterns/OM.P14-discover-and-account-for-invisible-work.md) repairs the account of work; [P15](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) reconciles the continuation. Their questions can coexist but need not have the same answer.

<a id="OM.G07:practice-adoption-and-usable-capability"></a>
## Practice adoption and usable capability

**Practice adoption** concerns whether a method is used under the conditions that make its result available in actual work. **Usable capability** concerns what a person or arrangement can perform with the needed access, inputs and support. Publishing instructions, completing training and performing a familiar example contribute different evidence.

Follow a consequential use and identify the preparation, supervision, review or support it still requires. A changed delegated scope can change those requirements. [P19](../patterns/OM.P19-establish-and-verify-practice-adoption.md), [M09](../models/OM.M09-method-to-use-drift.md) and [T02](../tradeoffs/local-autonomy-or-shared-oversight.md) develop the distinctions.

<a id="OM.G07:observation-explanation-and-operating-effect"></a>
## Observation, explanation and operating effect

An **observation** records a specified event or condition within its evidence limits. An **explanation** connects the observation to a proposed or supported mechanism. An **operating effect** is a change in the result or condition of the operation. A changed record, a feasible proposal and a performed intervention do not establish the same effect.

Preserve the time, population, version and alternative explanation that can change the conclusion. [P04](../patterns/OM.P04-qualify-the-evidence.md) qualifies the evidence, [P06](../patterns/OM.P06-discriminate-the-operating-constraint.md) discriminates the mechanism and [P13](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md) prepares a bounded practice-change comparison.

<a id="OM.G07:trade-off-and-decision-horizon"></a>
## Trade-off and decision horizon

A **trade-off** relates changes in characteristics or consequences across feasible alternatives. The **decision horizon** identifies the period over which their demands, obligations and results must be compared. Present delivery, future capability, continuing service and protected response can compete for the same provision; their consequences may occur in different periods.

Keep mandatory protections and accepted obligations explicit while comparing alternatives. Released salaried hours, usable additional capacity and avoided cash payments are different consequences. [T01](../tradeoffs/deliver-now-or-invest-in-future-capability.md), [P12](../patterns/OM.P12-compare-service-and-fallback-options.md) and [P21](../patterns/OM.P21-reconcile-portfolio-starts-buffers-and-operating-commitments.md) connect the relevant accounts.

<a id="OM.G07:attribution"></a>
## Attribution and source scope

Authored AOM concept index: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Definitions and contrasts summarize the linked AOM material for navigation and preserve its conditions. Read the linked full method or model before applying it. Version 0.2.0 adds flow units and software release candidates and clarifies how a work item continues across changes to its records or products. Source editions and contributions are identified in [OM.G08](../../bibliography.md).
