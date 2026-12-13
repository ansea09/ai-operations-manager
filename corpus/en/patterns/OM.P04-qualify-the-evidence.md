---
id: OM.P04
kind: pattern
title: Qualify the Evidence
version: 0.3.2
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - flow-capacity
  - commitments-forecasting
intended_use: Establish what an operating record, account or calculation supports for the receiving question, and return a usable conclusion, bound or precise evidence gap.
receiving_result: "An evidence note shows the decision maker what the records establish for this question, what can only be bounded and which missing observation could change the answer."
applicability:
  - An operating decision depends on records whose meaning, coverage, timing or applicability is uncertain.
  - Two measurements disagree, or an apparently improved metric may reflect changed counting rather than changed service.
  - Several findings cover different parts of one decision, or a reviewer challenges a claim the recipient is about to use.
source_refs:
  - id: FPF-A10-0ddb71c
    url: https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L27829-L28242
    description: Anatoly Levenchuk, FPF A.10. Connect a particular claim to the source, work and result that support its intended use, then qualify the reach of that support.
  - id: FPF-E22-0ddb71c
    url: https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L123347-L123822
    description: Anatoly Levenchuk, FPF E.22. Frame the quality question for its recipient, object version, criterion and intended decision. Distinguish a finding from a proposed improvement and its closure test.
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
  - id: FPF-OPS15.1-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5066-L5274
    description: Operations Management Principles Framework, OPS.15.1; derive operating quantities from events, including shared occurrences and cut observation windows.
  - id: Vacanti-ActionableAgile-2015
    description: Daniel S. Vacanti, Actionable Agile Metrics for Predictability, supplied EPUB with title-page version 23 March 2015; chapters 2-5 and 16. The bibliography preserves the distinct EPUB metadata dates.
  - id: Vacanti-Seele-FlowMetrics-2022
    description: Daniel Vacanti and Will Seele, Flow Metrics for Scrum Teams, Leanpub edition dated 10 August 2022; chapters 1-2 and 10, measurement boundaries, timestamps and workflow change.
relations:
  - type: tests_hypothesis
    target: OM.M05
    note: Distinguish changed service from changed records, boundaries and selected populations.
  - type: continues_with
    target: OM.P06
    note: Continue with causal discrimination only when the receiving decision requires an explanation.
    condition: "The qualified observation leaves a causal or limiting-mechanism question that can change the response."
    result: "The supported operating observation, exact affected result, evidence limits and unresolved explanation."
    reuse_or_stop: "Stop after evidence qualification when no explanation is needed; reuse an adequate current causal result."
  - type: continues_with
    target: OM.P09
    note: A qualified historical account supplies inputs but does not itself establish a forecast or promise.
    condition: "The receiving question requires a forecast or promise decision beyond the qualified historical account."
    result: "Qualified scope, events, population, clock and historical coverage with their unresolved limits."
    reuse_or_stop: "Stop at the historical conclusion when sufficient; do not infer forecast adequacy or a promise from that account."
  - type: explains
    target: OM.G03
    note: Establish the quantities and populations before interpreting a flow chart.
  - type: continues_with
    target: OM.P20
    note: Give the established trigger to the participant authorized to protect the recipient.
    condition: A verified fact within the rule's scope activates an independent protective duty.
    result: The fact, affected version or group, applicable rule and protective action due now.
    reuse_or_stop: Act on adequate evidence at once. Continue inquiry only for a remaining decision or separate duty.
  - type: continues_with
    target: OM.P05
    note: Let the author support the inference that the recipient needs to rely on.
    condition: The premises are sufficiently established and the conclusion still depends on a reasoned step, or a counterexample challenges that step.
    result: The scoped premises, proposed conclusion and the exact step or counterexample that needs an answer.
    reuse_or_stop: A record that directly establishes the required fact can go straight to the recipient.
  - type: continues_with
    target: OM.P02
    note: "Return the established facts to the person qualifying the assignment."
    condition: "A checked fact changes the requested contribution or supports only inquiry."
    result: "The supported part, its limits and the choices that depend on the remaining gap."
    reuse_or_stop: "Reuse the unaffected grounds. Reopen only the part of the assignment that depends on this fact."
  - type: continues_with
    target: OM.P03
    note: "Give the parties the factual basis for achievable receiving conditions."
    condition: "A checked fact or a known gap changes which result the parties can agree to receive."
    result: "The fact, scope and unresolved condition affecting the proposed terms."
    reuse_or_stop: "Use the existing agreement if it already covers this case."
  - type: continues_with
    target: OM.P11
    note: "Return the checked fact to the accepting party."
    condition: "The candidate and criterion are known and an acceptance decision depended on a conflicting record or changed dependency."
    result: "The criterion, candidate version, supported finding and remaining gap for the affected scope."
    reuse_or_stop: "Reuse other applicable findings and let the authorized party record the disposition."
---

# OM.P04 — Qualify the Evidence

Use this method at any stage when a recipient needs to know what the available evidence establishes for a decision. Give them the supported part, its limits and any gap that matters to what they can do. If one applicable record settles the question, identify it and return the answer. Several records are useful when different conditions need support.

This is an authored method. Its examples illustrate reasoning and calculation. The method does not authorize changing source records, accepting a product or making a service commitment.

<a id="OM.P04:establish-the-claim-before-collecting-more-records"></a>
## Establish the claim before collecting more records

Name the receiving question, subject, relevant version or population and time scope. “A check was performed,” “this candidate passed,” “the recipient accepted the result,” “the process improved” and “the next release will finish on Friday” need different evidence. A historical interview may establish what a participant reported at that time without establishing the present condition. A valid local completion can be sufficient for its own criterion even when later deployment or use remains open.

Recover the current observations and their origin, the applicable meaning of the labels and fields, the reporting or extraction interval, and any material gaps. Identify who can explain the work event or provide a missing professional judgment. Access to a tracker does not supply that judgment automatically. Use authorized sources and collect only the detail that can affect the requested result.

For a quality review, find out what judgment the recipient will use. Checking an agreed minimum, looking for an improvement and checking whether a proposed fix worked call for different evidence. Name the version, the relevant criterion or basis for comparison, and the consequence for the recipient. If a reviewer's checklist misses a requirement in the commission, report what the checklist establishes and identify the open requirement. Describe a proposed correction and the check that would establish its effect separately from the observed finding.

<a id="OM.P04:procedure"></a>
## Procedure

1. **Separate the statement from its proposed support.** Record the claim in terms the recipient needs. Distinguish direct observation, participant account, interpretation, assumed scenario, calculation, forecast and accepted decision. These can support one another, but one cannot silently become another. If the question is already settled by adequate current evidence, return that result.
2. **Recover source, time and configuration.** Identify the source record or observation, its subject and version, when the work event occurred, when it was recorded, and when the source was extracted. Establish which timing matters. A late update can explain an apparently late completion; an old audit cannot establish that its recommendation remains unimplemented today. Preserve uncertainty when an event time is only bounded.
3. **Check what the observation procedure could see.** Recover eligible and excluded cases, query filters, observation windows, failed exports, duplicate records and off-system work where material. Check whether the inspected records come from an outcome-selected slice—such as escalated incidents, reopened tickets or showcased wins—or from an intake channel capped by closed slots or abandonment before recording. An empty result establishes absence only if the observation would have reliably captured the event in that scope. An inaccessible source, truncated response or missing interval is an unresolved coverage condition, not a zero. Include still-open cases when the question concerns outstanding work or total waiting.
4. **Relate the record to the operating fact.** Check what “Done,” a handoff, a test run or an acceptance label means under the applicable rule and version. Distinguish work performed, successful outcome, receiving acceptance and subsequent use. A test record for another build or another scope cannot establish the requested acceptance; a matching existing record can, without a new mandatory field. One shared event may contribute to several results without becoming several occurrences.
5. **Reconstruct only the calculation needed.** Use the variant below for flow quantities. For another quantity, retain its subject, population, units, clock and aggregation rule. Reconcile incompatible definitions before comparing values. Keep a derived observation separate from an explanatory model or a forecast. Do not manufacture a complete history when a partial interval already supports the required bound.
6. **Resolve the discrepancy to the necessary depth.** If two sources disagree, locate the consequential difference: event meaning, subject identity, time, eligibility, duplication, observation delay or a genuine conflicting account. Use a discriminating record when it can change the conclusion. Correct the derived account within authority, retain the earlier basis and reassess dependent claims. If the conflict cannot be resolved, give the supported alternatives or bounds rather than selecting the more convenient source.
7. **Return the claim with its usable limit.** State what is established, for which subject and interval, from what evidence and construction. Name what remains unsupported and whether it matters to the decision. If another observation is needed, identify the particular missing result and its receiving use; do not end with “collect more data.” Reuse independently sufficient findings while reopening only the conclusions affected by new evidence.

<a id="OM.P04:combine-findings"></a>
## Combine partial findings for one decision

For each condition that could change the decision, identify the record and the particular result it establishes. Use the underlying entry or observation when a copied status hides which work was performed. Match subject, version, group, time and criterion before using two findings together. Check which conditions must hold together, where an alternative suffices and whether any eligible cases were outside the source. Return the conclusion for the covered portion and identify the exact missing condition for the remainder. If a further inference is needed, its author can take those premises to [OM.P05](OM.P05-support-the-claim.md).

**Constructed software example.** A pilot requires the owner's permission for a named group and a successful test covering every export mode enabled for that group. The permission applies and the configuration shows which modes the group uses. Tests passed on build A. On build B the parser for one enabled mode changed. A check of the dependencies shows the other modes still use the tested paths. Those findings stand. The owner still needs an applicable test for the changed mode before opening this pilot. A passing run for that mode on B supplies the missing part. With the other conditions satisfied, the owner can open the agreed pilot. A pilot-group test alone leaves use by other accounts open.

**Constructed case example.** An address correction was ordered in two registers. The first has confirmed execution. For the second, match the original instruction ID, person and intended new address against the execution source. An execution record showing the correction was applied establishes that outcome. Check the remaining obligation and closure conditions. Definitive non-execution allows a still-required repeat under current authority, followed by a result check. An acknowledgment of receipt, a timeout or an empty log with a reporting delay leaves execution open. Give the discrepancy to a named reconciler and defer a repeat.

Give an established finding back to the person who needs it. When it changes the performer’s assignment or supports only inquiry, take the bounded fact and remaining gap to [OM.P02](OM.P02-ground-and-qualify-a-work-request.md). When it changes the deliverable the parties can agree to, take it to [OM.P03](OM.P03-frame-the-agreed-result.md). If an accepting party asked about a disputed record for a known criterion, return the finding for that version to [OM.P11](OM.P11-verify-acceptance-and-closure.md). One applicable record can settle the decision directly.

<a id="OM.P04:objection-short"></a>
## Resolve a material objection

A reviewer can start here with an existing claim, including one received from [OM.P05](OM.P05-support-the-claim.md). Identify its version, the disputed passage, the basis for the objection and what would change for the recipient if the objection held.

| What is disputed? | Who can settle it and what they need |
| --- | --- |
| A fact | Find the observation that would distinguish the two accounts. Reuse a matching record if it already answers the question. |
| An inference | Give the author the accepted premises and a counterexample or missing step. A flag enabled for pilot accounts supports a claim about those accounts. One disabled account outside the pilot refutes a claim about every account while leaving the pilot finding intact. |
| The applicable rule | Send its wording, disputed boundary and case to the person authorized to interpret the rule. For example, confirming a representative's document leaves open which changes its mandate covers. |
| A choice the rule leaves open | Send the admissible options and their consequences to the decision maker. |

For a dispute about selecting administrative cases under a rule, identify who may revise the rule and who may accept the list produced under it. Use [the transaction profile’s authority check](../overview/case-transaction-operations.md#OM.G16:parties-and-authority) when either assignment needs to be established.

The author can correct, narrow, withdraw or retain the affected conclusion with reasons. Return the reviewer's finding on this version, the part that still applies and who will resolve any open question. If the decision maker commissioned the review, give them the finding directly. When acceptance requires expert review, pass the finding and its limits to the person authorized to accept the result in [OM.P11](OM.P11-verify-acceptance-and-closure.md).

<a id="OM.P04:claim-reach-and-selection-traps"></a>
## Match claim reach and screen for selection traps

Records that establish what happened in one observed interval do not automatically establish what caused the difference or what will hold under a changed regime. Match the evidence requirement to the claim the recipient needs:

| Claim reach | What the records must establish | Unsupported leap to refuse |
| --- | --- | --- |
| Historical description | Defined subject, consistent clock and verified or bounded coverage across eligible cases in that window | Treating an uninspected remainder as zero occurrences or reading an incident slice as the population rate |
| Causal contribution of a change | Comparable eligible work, separated recording rules and rival explanations screened through [OM.P06](OM.P06-discriminate-the-operating-constraint.md) | Crediting a new tool or rule when task mix, specification strictness or logging changed in the same window |
| Transfer or next-period outlook | Unchanged operating regime (`PolicyPin`) and checked capacity or dependency limits through [OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md) | Projecting past throughput across a new gate, changed batch rule or unmodeled capacity ceiling |

**Screen for outcome-selected samples and censored intake:**

- **Incident and showcase selection (`collider bias`).** When analysis inspects only escalated incidents, reopened tickets or failed imports, inclusion in the sample depends jointly on how logging or escalation rules flag a case and on how severe the delay or rework became (`recording rule → selected sample ← severity`). Conditioning on that selected slice distorts associations and hides cases where the same defect caused no delay or where severe delay occurred without the flagged field. The same distortion arises when a tool or practice is judged from showcased wins selected jointly by tool use and rapid success (`tool use → showcase ← outcome`), or when practitioners self-select the tool onto easier tasks. Recover the eligible unselected cases or restrict the conclusion to the inspected slice.
- **Censored intake under capped admission.** When a booking calendar closes, an intake queue throttles submissions or callers abandon before a record opens, logged arrivals measure `min(demand, admitted capacity)` rather than total demand. Check turned-away requests, pre-admission waits or full-out intervals before concluding that incoming demand was stable.
- **Deterministic finite-population bounds.** When a team inspects a targeted subset of a finite batch, bound the population total directly before assuming random sampling. If `20` suspicious items in a `40`-item batch are checked and `4` fail, the uninspected `20` items contain between `0` and `20` failures, fixing the batch failure count between `4` and `24` (`10%` to `60%`). That bound already refutes a claim that at least `65%` of the batch failed while leaving a `15%` threshold open until more of the remaining `20` items are inspected.

<a id="OM.P04:variant-reconstruct-flow-metrics-from-events"></a>
## Variant: Reconstruct Flow Metrics from Events

Use this variant when waiting, unfinished work or accepted output affects the decision. Start with one consequential case; a small table can be enough. It is not a requirement to build an event platform or calculate every available metric.

<a id="OM.P04:choose-the-population-and-preserve-its-meaning"></a>
### Choose the population and preserve its meaning

Define the counted subject and the events that put it into and take it out of the selected population. A customer case, work item, service visit and tracker record can have different identities. A returned case may require another visit while its original customer obligation remains open. A cancelled case leaves one population without producing an accepted result. When cases split or merge, retain the relationship and state the changed counting unit before using a balance equation.

Choose the boundary for the recipient's question. Internal admission-to-completion and request-to-acceptance can both be useful. Moving admission later does not remove the recipient's earlier wait. A local completion rule need not require deployment unless that is part of the applicable result.

Retain the observations needed to reconstruct consequential claims, with corrections and the interpretation version. If a tool clears a downstream date after a return, preserve or recover the underlying occurrence where the question depends on it. Derive a revised visit or workflow projection; do not silently overwrite the evidence for an earlier claim. This preservation approach is an authored application, not an instruction in the books to erase history, and it remains subject to the applicable access and retention policy.

<a id="OM.P04:construct-intervals-and-counts-under-one-clock"></a>
### Construct intervals and counts under one clock

For the continuous elapsed-time convention used here, a case entering at `a` and leaving at `d` is present when `a <= t < d`. A departure at the as-of time has therefore left the snapshot population. Define the corresponding event interval when counting departures; endpoint choices can matter for discrete event counts even though they do not change an integral's area.

```text
completed residence = d - a
open age at t       = t - a
window overlap      = max(0, min(d, v) - max(a, u))
mean population     = sum(window overlaps) / (v - u), where v > u
```

For a case known still present at `v`, use `v` as the overlap endpoint without recording completion there. A case already present at `u` contributes from `u`, even if its earlier arrival is unknown. Propagate a known range for an endpoint rather than inserting an unsupported date. An unresolved endpoint can leave full residence unknown while its exposure inside the window is established.

Calendar dates may instead use an explicitly chosen inclusive-day convention, such as `end_date - start_date + 1`. That convention is not interchangeable with elapsed timestamps. For working time, intersect the interval with the relevant working-calendar intervals. Keep the recipient's elapsed overnight or weekend wait visible when that is the service question. Reconcile time zones and precision before subtracting timestamps.

For a fixed case unit without splitting or merging, check the population balance:

```text
ending population = starting population + entries - all exits
```

Separate accepted output from cancellations and other exits. Count a successful acceptance once under its declared case/version rule. Keep a return or a corrected acceptance visible rather than counting every status toggle as another delivered result. Missing start times can prevent residence or age calculation while reliable, complete acceptance events still support an output count.

Resource use requires another construction. For one resource's occupied fraction, combine overlapping occupation intervals by taking their union; repeated descriptions of one machine cycle do not multiply its use. Summing distinct resources gives resource-hours. Summing each part's residence gives part-hours. These quantities cannot substitute for one another.

<a id="OM.P04:aggregate-and-select-the-useful-view"></a>
### Aggregate and select the useful view

Construct an accepted throughput series over the declared calendar. Assign zero only when coverage establishes no eligible accepted output. Mark an unobserved period unknown. A cancellation can contribute to the departure rate while accepted throughput remains zero. A completed-residence distribution uses its declared completion cohort. An aging list contains the still-open population at the specified as-of time. Return both when a completed-only account could conceal waiting relevant to the decision.

A cumulative entry/exit view can reconstruct WIP under the balance above. A multi-stage cumulative flow diagram needs a consistent route, transition meaning and treatment of returns. Repeated crossings are visits, not automatically new cases. If a changing workflow cannot support the chosen cumulative construction, report the relevant event or population series under its actual meaning rather than repairing the picture by deleting events. [OM.G03](../concepts/read-flow-charts-and-test-the-explanation.md) develops interpretation only when the chart helps the question.

For a common fixed population over an empty-to-empty interval, its population-time area equals the sum of all departed episodes' residence times. With departures present, mean population equals departure rate multiplied by their mean residence. The rate is accepted-output throughput only if every departure is a qualifying acceptance. On an arbitrary cut window, completed residence times generally omit initially present or unfinished exposure; do not force the completed-only shortcut to equal the window average. Zero departures give no completed mean, rather than a mean of zero. [OM.C02](../cases/OM.C02-reconstructing-a-flow-from-events.md) works this calculation and its changed conditions.

When several work items or pull requests are grouped into one batched release, keep batch-holding wait visible: record the clock from both the earliest and the latest included item separately from the duration of deploying the batch itself. Do not add stage medians (P50) across consecutive segments (`P50(A) + P50(B)` need not equal `P50(A + B)`), especially when the counted unit changes from individual items to releases. If a mandatory gate, review or smoke check was added or changed mid-period, split the historical series at that rule change instead of combining two operating regimes into one summary.

<a id="OM.P04:result"></a>
## Return and ordinary short path

The existing decision note or operating account can contain:

> **Question and subject → source and time/configuration → event or observation meaning → coverage and material unknowns → construction, value or bound → supported conclusion → remaining decision or observation.**

For a routine acceptance question with matching current evidence, verify the applicable criterion and scope, state that limited result and stop. For a known gap that does not change the receiving decision, preserve the gap without delaying the supported result. A weak basis for a forecast does not invalidate an independently observed completion.

<a id="OM.P04:constructed-examples-and-counterexamples"></a>
## Constructed examples and counterexamples

**A record is late.** A tracker says a check finished at 18:00. The matching instrument record establishes successful completion for the required candidate at 15:00, while 18:00 is the entry time. Use 15:00 for the established work event and retain the recording delay. This does not establish customer acceptance if a later review is required. If the instrument record concerns another candidate, it no longer resolves this claim.

**A missing time does not erase an output.** A complete acceptance extract establishes three qualifying results during Monday, but their start times were not collected. Monday's accepted output is three results, an accepted throughput of three per day for that day. Their cycle times remain unresolved. Requiring starts before reporting the known count would discard useful evidence without improving it.

**An interval settles one question.** Work began at hour 2, was still underway at hour 6 and is known completed by hour 9. Its duration is greater than four and at most seven hours under these observations. A seven-hour duration limit is met; a five-hour limit remains unresolved. An exact endpoint matters only if the receiving decision needs it. Do not choose the midpoint and call it observed.

<a id="OM.P04:burden-stopping-and-reopening"></a>
## Burden, stopping and reopening

Reconciling sources, interviewing participants and instrumenting missing events consume work. Compare that burden with the decision consequence and any required assurance. For an optional check, name who could answer and when the answer would still change the decision. A later answer can justify an agreed delay if one is available. Otherwise the recipient acts within the current evidence and authority. A mandatory check keeps its own conditions.

When a fact already triggers a protective duty, send the fact, its scope and the governing rule to the authorized participant in [OM.P20](OM.P20-interpret-operating-signals-and-choose-a-response.md). **Constructed example.** The pilot rule requires a pause on a confirmed export failure. The release owner pauses the affected pilot immediately. If the rule separately requires investigation, continue it after protection. If no decision or obligation remains open, the inquiry is complete.

Reopen affected conclusions when the unit, population, completion rule, configuration, observation procedure, source coverage, clock or relevant period changes. A repaired export does not prove that the operating process changed. A newly established failure does not wait for a full data cleanup before an already required protective response.

<a id="OM.P04:grounds"></a>
## Grounds and checks

Anatoly Levenchuk's FPF A.10 supplies the link from a particular source claim to the specific use it can support. E.22 supplies the distinction between the quality question, the finding on the examined version and a proposed improvement. The pilot, two-register example and objection routes apply those distinctions in AOM. [FPF A.10](https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L27829-L28242) · [FPF E.22](https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L123347-L123822) · [Source licensing](https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/LICENSING.md)

OPS.15.1 by Anatoly Levenchuk was read in full through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`. It supplies the event, interval, population and observation-window constructions; see the pinned source and its [licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md). The broader source-qualification procedure and local work product are authored applications for this corpus.

Vacanti's chapters 2-5 and 16 and Vacanti/Seele's chapters 1-2 and 10 supply flow definitions, timestamp practices and the need to preserve measurement boundaries. The [public bibliography](../../bibliography.md#seven-book-sources) identifies the source editions and their differences. Their advice to reset downstream dates is qualified here through derived episodes and preserved evidence; it is not adopted as permission to erase raw history. The examples are constructed. Version 0.2.0 adds claim-reach separation and deterministic finite-population bounds adapted from [RMP.5](https://github.com/ailev/FPF/blob/4d41bbdc142b072a3c0d57bd3ada09f3f6e63333/DPFs/RESEARCH-METHOD-PRACTICE-PRINCIPLES-FRAMEWORK.md?plain=1#L1818-L2068) (sections 4.1–4.4) and incident/showcase selection-collider screening adapted from [FPF C.28.CM](https://github.com/ailev/FPF/blob/4d41bbdc142b072a3c0d57bd3ada09f3f6e63333/FPF-Spec.md?plain=1#L72053-L72284) (sections 4.4, 5.1 and 5.3), by Anatoly Levenchuk, read in full through MCP FPF Tools at snapshot `20261207T222132Z-c6d2a9dfbe943b07`, commit `4d41bbdc142b072a3c0d57bd3ada09f3f6e63333` ([licensing notice](https://github.com/ailev/FPF/blob/4d41bbdc142b072a3c0d57bd3ada09f3f6e63333/LICENSING.md)). Development checks cover recording delay, another candidate, unknown coverage, incident/showcase selection bias, censored intake, finite-population bounds, missing starts, open intervals, returns, cancellation and changed counting units.

<a id="OM.P04:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
