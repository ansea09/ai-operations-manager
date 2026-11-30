---
id: OM.M05
kind: model
title: Records, Acceptance and Metric Distortion
version: 0.1.3
language: en
updated: 2026-11-30
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - flow-capacity
  - handoffs-acceptance
intended_use: Explain and test how changes in records, boundaries, selected completions or counting units can change an operating metric without the corresponding change in the receiving result.
applicability:
  - A closed record or completed local activity is being used as evidence of acceptance or service fulfillment.
  - A metric changes after a new workflow, splitting rule, reporting procedure or recovery of old work.
source_refs:
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
  - id: FPF-OPS15.1-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5066-L5274
    description: Operations Management Principles Framework, OPS.15.1; subjects, event meanings, partial observation, compatible aggregation and preserved recipient waiting.
  - id: Vacanti-ActionableAgile-2015
    description: Daniel S. Vacanti, Actionable Agile Metrics for Predictability, supplied EPUB with title-page version 23 March 2015; chapters 4-5, 9-11 and 17. Flow debt and completed cohorts inform the authored cases; reported Siemens outcomes are not transferred as effect estimates.
  - id: Vacanti-Seele-FlowMetrics-2022
    description: Daniel Vacanti and Will Seele, Flow Metrics for Scrum Teams, Leanpub edition dated 10 August 2022; chapters 1, 4, 7, 9 and 10, boundaries, aging work, chart interpretation and workflow records.
relations:
  - type: explains
    target: OM.P02
    note: Supplies candidate mechanisms to test through evidence qualification and event reconstruction.
  - type: shows_boundary
    target: OM.M13
    note: A changed observation can arise without any incentive effect; recover actual consequences before adding that explanation.
  - type: explains
    target: OM.P12
    note: Recorded dispatch can conceal a necessary continuation with no accepted responsibility.
  - type: explains
    target: OM.P18
    note: A changed metric may require repair of the account rather than intervention in the operation.
validation_refs: []
---

# OM.M05 — Records, Acceptance and Metric Distortion

A completion count rises, cycle time falls or a handoff turns green. Before interpreting this as improved service, establish what was counted and what the recipient actually obtained. This model describes several ways in which a metric and the receiving result can diverge. It does not presume that the records are false or that anyone intended to distort them.

The model is an authored explanation. Its constructed examples establish their stated arithmetic and possible mechanisms, not their prevalence in an organization or a proven effect of the proposed correction.

<a id="OM.M05:subject-variables-and-boundary"></a>
## Subject, variables and boundary

Choose one receiving result, population and observation interval. The same product can have a completed local check, an accepted internal handoff and an unfinished customer obligation. Each is a legitimate subject if it answers the stated question. Deployment is required only when it belongs to the applicable completion rule; local completion is not deficient merely because later use remains unobserved.

| Quantity or distinction | What to recover |
| --- | --- |
| Original case and product/version | Which demand or result persists through tracker changes and repeated work |
| Work episode and visit | Which operation occurred, including returns, without inventing another delivered case |
| Receiving acceptance | Applicable scope, criteria and evidence for the identified result |
| Event, record and extraction time | Whether apparent timing describes the work or the act of reporting it |
| Population and selection rule | Which entries, departures, cancellations and open cases the metric includes |
| Measurement construction | Boundary pair, clock, weighting, snapshot/window and interpretation version |
| Actual continuation | What the recipient next needed, whether responsibility was accepted and whether the work happened |

The relevant record can be a small table or an existing account. The model does not require a new tracker field for every distinction when sufficient evidence already exists elsewhere.

<a id="OM.M05:mechanisms-and-their-implications"></a>
## Mechanisms and their implications

**A recorded state substitutes for a different event.** A worker finishes a check and closes its record; a report treats that closure as acceptance of the whole release. Required integration or review remains unfinished. The count now overstates the required result. The closure can be accurate for the local activity while the stronger interpretation is wrong.

**The measurement boundary moves.** A team starts its cycle-time clock at a later admission step or resets it when a case returns. Reported internal duration falls while the same customer waits from the original request. A genuine reduction in interference can also make service faster; distinguish that mechanism from merely relocating the measured interval.

**Records multiply without additional occurrences.** One batch cycle is copied into each part's record, or one work item is split into several tracker rows. Summed rows or durations increase even if machine occupation or accepted customer results do not. Conversely, one shared action can legitimately enable several separately accepted results. Recover the quantity before deciding that repetition is an error.

**Completed-case selection hides open waiting.** Short cases finish and enter a completed-duration sample, while old unresolved cases remain outside it. The completed mean or percentile can look favorable even as the open population ages. This can arise from normal differences in case duration, an initial observation window, a dispatch policy or a consequential target; the aggregate does not choose among them.

**Recovery changes the completion cohort.** When an old case finally completes, its long residence enters the sample. Completed cycle time rises even though that case no longer waits. The increase is real for the new completion cohort, but interpreting it as a worsening of the current service mechanism requires more evidence.

**Dispatch is mistaken for accepted responsibility.** A sender marks a handoff complete, while no receiver or standing service rule has accepted the necessary next action. The downstream result waits outside an effectively managed queue. This can cause actual delay, not merely a misleading report. A late acknowledgement, a valid standing queue obligation, deliberate deferral, an unready input or unavailable capacity can produce similar records; [OM.P12](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md) distinguishes them.

The first five mechanisms primarily concern observation and interpretation. They can influence real work if a decision based on the metric changes admission, priorities, staffing or acceptance. That further causal link must be reconstructed; it does not follow from an incorrect chart alone.

<a id="OM.M05:test-the-explanation-before-changing-the-operation"></a>
## Test the explanation before changing the operation

1. **Name the disputed implication.** Identify the reported value and the stronger conclusion being drawn from it: accepted output, faster customer service, released capacity or process improvement. Keep a valid narrower statement intact.
2. **Follow original subjects to the receiving event.** Reconcile case IDs, product versions, actual events and acceptance terms across closed, open, returned and cancelled records. Use [OM.P02](../patterns/OM.P02-qualify-the-evidence.md) to recover occurrence versus recording time, observation coverage and partial intervals.
3. **Recalculate the comparable account.** Hold the recipient boundary and population rule constant where comparison requires it. Show changed units or cohorts explicitly. Count shared work once for its resource question while retaining its distinct contributions to results. Pair completed-duration observations with open ages when unfinished work affects the decision.
4. **Compare the explanations that change the action.** A repaired boundary or duplicated export can settle a reporting discrepancy. A claim of real process deterioration, deliberate selection or unaccepted responsibility needs additional discriminating evidence. Obtain only that missing contribution; a comprehensive causal study is unnecessary when the corrected account already settles the receiving question.
5. **Choose the supported response.** Correct or relabel the report within authority, recover matching acceptance evidence, arrange the necessary continuation, or investigate a genuine operating change. Preserve the original obligation and independent protective requirements. If a proposed metric-based priority change is unsupported, make that limitation explicit without canceling a known required response.

| Serious rival | Observation that can distinguish it |
| --- | --- |
| The result was accepted, but entry was delayed | Matching acceptance evidence has the required scope/version and an earlier occurrence time |
| One shared operation legitimately produced several accepted results | Each distinct result meets its criterion; resource occupation remains the one shared occurrence |
| A real method or capacity change improved service | Comparable receiving boundaries and populations show improvement, with a supported change in work or provision |
| The completion mix changed without worsening service | Original open cases, their ages and their eventual acceptance explain the shifted completed cohort |
| A target changed selection or recording behavior | The actual target consequence and a time-ordered adaptation support that additional path; use OM.M13 |
| Responsibility was already accepted by a standing queue rule | The rule applies to this input and receiver, even though a manual acknowledgement is absent |

<a id="OM.M05:constructed-case-an-apparent-slowdown-during-recovery"></a>
## Constructed case: an apparent slowdown during recovery

The service measures continuous elapsed time from admission to accepted completion. The completed cases in a report have durations `[1, 2, 3]` days, so their mean is two days. Another case is still open; its original admission and continuing obligation are known. Later it is accepted with total duration 100 days. These are supplied observations for the example, with no assumed change in staffing or method.

Adding that case gives `[1, 2, 3, 100]`, whose mean is 26.5 days. One previously waiting recipient has obtained the result, while the completed-duration mean has worsened. The numbers establish both statements. They do not prove an improvement in the entire service, absence of other aging work, or a newly slower process.

Return a corrected interpretation: “The completion cohort now includes one old case. Preserve its 100-day residence, report the remaining open population and its age, and check the alleged slowdown against comparable cases before changing the dispatch rule.” If the next decision concerns another old case, identify its actual blocker and feasible response through [OM.P18](../patterns/OM.P18-interpret-operating-signals-and-choose-a-response.md); the old mean does not determine its remaining duration.

**Changed condition — a real deterioration is also present.** Suppose comparable new arrivals now wait for an unavailable acceptance service. Recovery of the old case still explains part of the reported mean, but it does not explain away the new failure. Preserve the sufficient evidence for the service response and investigate the changed availability. Two mechanisms can coexist.

**Changed consequence — rewarding only closed records.** If an allocation rule rewards counts of closures and records show difficult cases repeatedly deferred, incentive-induced selection becomes a live explanation. [OM.M13](OM.M13-targets-distort-work-and-reporting.md) requires the actual governing consequence and independent receiving-result evidence; neither the high mean nor the mere existence of a target establishes intent.

<a id="OM.M05:other-useful-boundary-cases"></a>
## Other useful boundary cases

**A split record.** One customer case is replaced by three task records. Closing all three can produce three local task completions and one accepted customer result. It cannot create three customer acceptances under an unchanged unit. If the split instead produces three independently accepted results for distinct recipients, a three-result count may be correct; describe the changed population and do not compare it silently with the earlier one-case metric.

**A repeated check.** An earlier test run passed for candidate R1. Candidate R2 changes the affected behavior. The R1 record remains evidence about R1 and any scope that legitimately carries over; it does not accept the changed R2 scope. Conversely, a change outside the relevant scope need not invalidate every earlier check. Recover the applicable acceptance and change rule rather than demanding blanket repetition.

**A cancelled case.** Removing a case from active work can reduce WIP, but cancellation is not accepted output. Whether the customer obligation also ends depends on its actual disposition. Preserve original waiting and the cancellation event where they are needed to interpret the service or the earlier report.

<a id="OM.M05:options-cost-stopping-and-reopening"></a>
## Options, cost, stopping and reopening

Return **reported claim → original subject and receiving criterion → event/selection construction → supported discrepancy or preserved valid result → serious rival → smallest useful check or correction → receiving decision and reopening condition**. The correction can be a short note, a repaired calculation or a recovered acceptance record. A new measurement system is unnecessary when a local repair answers the question.

Reconciliation, instrumentation and additional checking consume capacity. Compare that burden with the consequence of the disputed claim, while preserving required acceptance and service protections. A report correction does not release real capacity, settle an outstanding promise or prove that the operating change occurred.

Stop when the current decision has sufficient evidence or the precise dependent claim remains unresolved. Reopen after changes to the unit, split/merge rule, completion boundary, product version, selection window, observation procedure, acceptance rule or actual continuation. Keep valid unaffected evidence rather than restarting the entire account.

<a id="OM.M05:grounds"></a>
## Grounds and checks

OPS.15.1 by Anatoly Levenchuk was read in full through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`; see the pinned source and [licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md). Its measurement constructions support the event and population distinctions. The causal paths, inquiry and examples here are authored applications.

Vacanti's discussion of flow debt and clearing old work informs the completion-cohort example; Vacanti/Seele connects aging work with completed metrics and warns against treating a favorable chart as sufficient explanation. The sources do not establish a universal relation between completed cycle time, staffing needs and customer value. The reported Siemens case has a narrower completion boundary and concurrent changes; no percentage from it is an expected effect here.

Development checks distinguish actual acceptance from a late record, one shared occurrence from several results, split records from changed output, recovery of old work from real deterioration, and a missing acknowledgement from missing responsibility. The constructed cases are open teaching material, not independent evaluation or field evidence.

<a id="OM.M05:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
