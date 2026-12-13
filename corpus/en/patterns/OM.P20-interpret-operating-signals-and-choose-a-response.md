---
id: OM.P20
kind: pattern
title: Interpret Operating Signals and Choose a Response
version: 0.3.1
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - service-portfolio
  - flow-capacity
intended_use: Turn an interpretable observation into a supported operating conclusion and, when needed, a permitted action with explicit restart and follow-up conditions.
receiving_result: "An assessment tells the decision maker what the signal establishes, which response the applicable rule permits, and what to check before restarting or reviewing the work."
applicability:
  - A defect, target miss, monitoring signal, service loss or incident needs interpretation and a possible operating response.
  - A team is running a calm periodic performance review without an incident, or needs to interpret diverging indicators after a policy or regime change.
  - A team may be treating process stability, output acceptance, restored service and prevention as one status.
source_refs:
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
  - id: FPF-OPS18-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5814-L6055
  - id: AOM-OPERATING-GUIDES
    description: See the bibliography for the sources used to interpret operating signals. The examples supply their own local policies.
  - id: FPF-OPS22-5ce4207
    description: OPS.22; period performance, trade-offs and responses (see OM.G08).
  - id: FPF-C18-5ce4207
    description: C.18; policy-pin regime boundaries (see OM.G08).
  - id: NEAVE-2014-CH11
    description: Neave (2014), ch. 11; loss inside tolerance and stable unacceptable processes.
relations:
  - type: tests_hypothesis
    target: OM.M12
    note: Distinguish reactive correction of ordinary variation from a real change that needs investigation or protection.
  - type: tests_hypothesis
    target: OM.M13
    note: Recover whether changed work selection or reporting consequences affect the apparent signal.
  - type: requires_result
    target: OM.P16
    note: Select a suitable method or prepare a request for a missing professional contribution when the present evidence cannot support the required decision.
    condition: "Method choice or preparation of a request for a necessary professional contribution remains unresolved."
    result: "A justified method recommendation or prepared request for a competent contribution, with inputs, intended product, receiving use and unresolved readiness explicit."
    reuse_or_stop: "Reuse an adequate current selection or request; preparation does not establish that the professional contribution was delivered. Keep that missing result open and continue independently authorized protection."
  - type: continues_with
    target: OM.P15
    note: Pass the identified unclaimed continuation to handoff recovery; preserve valid queue ownership and original waiting.
    condition: "A required continuation remains unclaimed under the actual receiving rule."
    result: "Identified case/version, obligation, queue rule and transfer evidence."
    reuse_or_stop: "Stop or reuse when adequate current responsibility is established."
  - type: continues_with
    target: OM.P08
    note: Pass the established shared-window conflict to the feasibility check; retain autonomous intervals and required human occupation.
    condition: "Ready operations compete for the same qualified window."
    result: "Operations, readiness, common resource, calendars and protected results."
    reuse_or_stop: "Reuse an adequate schedule while its conditions hold."
  - type: continues_with
    target: OM.P09
    note: Pass the qualified changed outlook and current promise to its reconciliation; notification alone does not revise the agreement.
    condition: "Current evidence changes the support for an accepted promise."
    result: "Named scope, clock, evidence/model and current promise."
    reuse_or_stop: "Stop at a supported bounded forecast if no commitment decision is requested."
  - type: continues_with
    target: OM.P04
    note: Pass the raw observation and exact interpretation gap to evidence qualification; retain independent protection and raw history.
    condition: "Observation meaning or coverage materially affects the conclusion."
    result: "Raw observation, source/time, proposed meaning and exact affected claim."
    reuse_or_stop: "Reuse sufficient evidence; missing start need not block accepted-output count."
  - type: continues_with
    target: OM.P13
    note: Route a stable unsatisfactory process or policy trial to bounded evaluation.
    condition: "Period review shows chronic requirement failure or needs a policy-change comparison."
    result: "Qualified period baseline, policy pin, trade-offs and protected conditions."
    reuse_or_stop: "Stop at the period disposition when current policy settles the response."
  - type: continues_with
    target: OM.P22
    note: Route proxy drift or broken indicator roles back to indicator redesign.
    condition: "Review exposes hidden recipient harm, unmeasured waiting or conflated roles."
    result: "Indicator blind spot, affected decision and unmeasured protected quality."
    reuse_or_stop: "Reuse an adequate indicator contract when only an operating response is needed."
  - type: continues_with
    target: OM.P06
    note: "Distinguish the constraint when the operating signal admits different responses."
    condition: "A material signal has been established and competing mechanisms call for different changes."
    result: "The observed boundary and period, competing explanations and the decision each would change."
    reuse_or_stop: "Ordinary variation may warrant observation alone. Apply any independently required protection immediately."
---

# OM.P20 — Interpret Operating Signals and Choose a Response

This authored method helps an operating owner connect evidence to a decision. It does not supply a universal statistical monitor, acceptance plan, incident policy or authority to act. Its examples are constructed.

<a id="OM.P20:use"></a>
## Use this when

A dashboard turns red, a result fails a requirement, a process appears to change or an incident has been contained. Before deciding what follows, identify the question. A chart can support investigation of a process; it does not accept a particular output. A passed acceptance check does not establish long-term reliability. Restoring service can be justified before the cause is known, while preventing recurrence can require further evidence.

Use the existing qualified method and current policy when they already settle the question. The first useful product may be a short statement of the affected result, evidence, permitted response and conditions for continuation. Do not require an enterprise model or a new control chart for a known failure with an already required response.

<a id="OM.P20:inputs"></a>
## Minimum inputs and authority

Recover the result or service at risk, its requirement, population or configuration and relevant interval. Obtain the observation with its definitions, coverage, source and time. Recover the applicable response rule and the actual authority for containment, acceptance, restoration and restart; these decisions may belong to different roles. Identify protected service, human and other independent conditions, and the capability and access the response requires.

For recurring variation, obtain the suitable baseline, observation model and monitoring rule. For a particular output, obtain its acceptance criteria and required evidence. For recovery, obtain the restart condition. If the input is missing, return the specific dependent conclusion that remains unsupported and the professional contribution or decision needed. A missing statistical qualification does not cancel an independently supported obligation to protect affected output.

<a id="OM.P20:procedure"></a>
## Procedure

1. **Name the result and check for an immediate required response.** Identify what the recipient cannot obtain or what requirement may be violated. Apply an already authorized protective response when its observed condition holds. Preserve the affected scope and evidence, then continue only the diagnosis or recovery work still needed. An urgent label does not confer competence, access or authority on a new performer.
2. **Recover the meaning and population of the observation.** State the unit, eligible cases or events, numerator and denominator where relevant, time boundary and configuration. Check omissions, duplicated records, unfinished cases, changed eligibility, dependence and observation delay when they can change the decision. Inspect a material subgroup or recent interval if the aggregate could hide an affected service. A changed count can result from changed records, changed selection or changed work; use [OM.M13](../models/OM.M13-targets-distort-work-and-reporting.md) when consequential target or allocation rules are a serious explanation.
3. **Select the evidence for the actual question.** Use the table below. A specification or service objective states what is required; a control limit describes expected variation under a qualified model. Keep their sources separate. An old baseline is reusable only for the population, process and observation conditions it still covers.
4. **Interpret the signal within those limits.** Calculate only from the declared population and preserve consequential missingness. A monitoring signal can support its policy's investigation or containment; it does not identify a cause. A point within the limits can fail a product requirement, and an absent signal may miss a consequential drift. When ordinary variation is the supported account, consider [OM.M12](../models/OM.M12-tampering-amplifies-process-variation.md) before introducing repeated corrective disturbance. Stable but unacceptable behavior calls for a justified improvement decision, not reassurance from the chart.
5. **Choose an available response and its whole burden.** Compare continuing adequate observation, narrow containment or correction, restoring a known working configuration, a deliberate method change and further inquiry where these are credible alternatives. Use the governing policy and actual decision maker. Reconcile resource windows, required skills, access, displaced service, recovery and human conditions. A protection that is independently required cannot be traded away because a service budget or aggregate score remains favorable.
6. **Obtain only the unresolved causal result that the next action needs.** For prevention, reconstruct relevant events and configurations, distinguish observations from inferred links, and develop the material competing explanations. Identify evidence that could discriminate them. If all credible explanations support the same qualified correction under the present conditions, a final cause label need not delay that correction. Keep the uncertainty visible. When the permissibility or required protection of a proposed correction depends on one explanation, obtain the missing discrimination or provide adequate protection across the remaining relevant possibilities. A bounded authorized trial may instead be suitable when its protection, fallback and learning conditions hold; use [OM.P13](OM.P13-test-a-practice-change-and-decide-what-to-keep.md). An adequately supported scoped choice does not always need a final causal label, and a trial does not establish effectiveness before its result is observed.
7. **Verify the receiving result and restart separately.** Establish the current restart condition at the affected scope using the required tests, working configuration, live service observations, acceptance or professional result. Obtain the authorization the rule actually requires. A new reporting window, empty incident queue or single favorable monitoring point does not by itself establish restoration. Completion of a preventive change, permission to restart and evidence about later recurrence are separate results.
8. **Return the decision and direct the remaining observation.** Name the supported conclusion, evidence, scope and any action or missing input. Select follow-up that can detect the relevant failure or change in time for a useful response, with its owner, review condition and continuing service load. A large isolated departure, persistent small drift and rapid incident can require different observation methods. Stop additional collection when it no longer serves a decision, required claim, protection or recovery.

<a id="OM.P20:match-the-evidence-to-the-response"></a>
## Match the evidence to the response

| Question | Evidence needed | What the result can support |
|---|---|---|
| Has recurring behavior changed? | Comparable time-ordered observations; suitable baseline, model, sampling/grouping and monitoring rule; detection need and consequences of false or missed signals | Continued observation, scoped investigation or containment under the policy; not a specific cause or output acceptance |
| Is the service meeting its objective? | Good and eligible events at the recipient's service boundary, coverage, relevant groups and window, permitted loss and current response policy | A scoped service conclusion and the policy's response; independent protections still apply |
| May this item, lot or result be accepted? | Its actual acceptance terms and evidence; for sampling, a qualified plan with lot boundary, defect definitions and relevant risks | That disposition under its terms; not conformity of every item or proof that the process is stable |
| May the impaired service restart? | Current evidence of required repair, configuration, acceptance and service behavior under the restart rule | Authorized restart at the established scope; not necessarily an identified cause or proven prevention |
| What prevention is justified? | Incident reconstruction, material explanations and sufficient support for a feasible protective measure | A scoped correction or method-change proposal and its verification; a later recurrence claim needs its own exposure and observations |

For a monitoring design, establish the changes worth detecting, useful detection time, false-signal and missed-loss consequences, data collection burden and executable response rule. Changing sample size, seasonality, clustering, dependence or rare events can make a familiar chart unsuitable. Reuse a qualified design or obtain the needed specialist contribution; do not paste ordinary chart limits onto a different data model. This procedure does not prescribe a universal sample count, threshold, significance level or guaranteed detection probability.

When [OM.P04](OM.P04-qualify-the-evidence.md) establishes the condition for a standing protective response, give the authorized responder the verified fact, its scope and the applicable rule. For example, a confirmed export failure can trigger an immediate pilot stop. In a transaction case, a verified payee mismatch can require the operator to hold that transfer. Continue inquiry only for a question that can still change a decision in time or a separate duty to investigate. Otherwise, finish the check when the required protection has been taken.

If a material signal still admits explanations with different remedies, give [OM.P06](OM.P06-discriminate-the-operating-constraint.md) the observed boundary, affected period and competing mechanisms. For release delay, distinguish review wait from a fixed release window. For a case queue, distinguish a specialist's availability from repeated returns for missing documents. Keep observing ordinary variation when it calls for no change.

<a id="OM.P20:result"></a>
## Usable product and ordinary short path

The existing incident record, operating account or brief decision note can hold the result:

> **Result and scope:** what is at risk, for which population/configuration and interval. **Requirement and evidence:** the governing condition, observed result, coverage and material uncertainty. **Interpretation:** what the observation establishes and what remains unresolved. **Response:** the action or retained arrangement, actual decision authority, affected work and protections. **Continuation:** restart evidence and authorization where needed, residual work, who is responsible for the next action and when to review it.

For a known condition covered by an applicable policy, verify that condition, apply the permitted action and check its required result. This is the ordinary short path. Do not investigate every conceivable cause when the available evidence already settles the action and no stronger claim is needed. If the request is only an assessment, a supported scoped conclusion can complete it without recommending an intervention.

<a id="OM.P20:constructed-example-service-loss-and-restart"></a>
## Constructed example: service loss and restart

The following numbers and policy are hypothetical inputs, not proposed defaults. A service objective allows at most 1% unsuccessful eligible requests in the stated reporting window. Eligibility and success are measured at the recipient's boundary. The complete account contains 20,000 eligible requests and 300 unsuccessful requests. The supplied local policy pauses discretionary feature releases when the allowance is exceeded, permits specified urgent restoration under the incident authority, and requires verification of the failing user path plus the policy's live observation condition before the service owner can authorize resumption.

The allowance is `20,000 × 0.01 = 200` unsuccessful requests. Observed loss is `300 / 20,000 = 1.5%`, and allowance consumed is `300 / 200 = 150%`. The service exceeds its allowance by 100 requests. Apply the supplied pause and restoration policy; a forecast of good results next week does not change this observed result. Check the affected path and recent interval if they change the immediate scope. Retain independent protection for known unacceptable outputs regardless of the aggregate allowance.

Suppose the evidence supports returning to a qualified earlier configuration. Compare this available restoration with continued impairment and another feasible repair, including rollback, verification, on-call work, displaced service and restart observation. Restore under the actual authority and verify the failing path. If the supplied live observation condition is not yet met, discretionary releases remain paused under this policy. When all restart conditions are established and the service owner authorizes resumption, record that decision separately from the unresolved cause and any prevention work. A calendar reset alone establishes none of those conditions.

**Changed condition:** the collector is found to have omitted 5,000 eligible unsuccessful requests from the same interval. The corrected account has 25,000 eligible requests and 5,300 unsuccessful requests, giving `5,300 / 25,000 = 21.2%` observed loss, an allowance of 250 and consumption of 2,120%. Withdraw the earlier rate as incomplete, correct the record and reassess affected scope and commitments. The pause remains supported. If the newly found requests also reveal another failing path, restart evidence for the first path cannot establish restoration of the newly affected service.

**Different evidence branch:** if the current problem is one known unacceptable output and its standing rule requires a hold, hold that output immediately. Do not wait for the reporting window or develop a process chart to authorize a response already required by that evidence.

<a id="OM.P20:alternatives-stopping-and-recheck"></a>
## Alternatives, stopping and recheck

Monitoring and investigation consume work and can delay service or generate false alarms. A rapid direct correction can protect the current result while leaving a wider explanation unresolved. A reusable method change may protect future cases but requires implementation, qualification, support and maintenance. Compare these full burdens, missed-loss exposure and actual continuing service. Reuse observations already obtained for an independent acceptance or protection duty; additional monitoring need not duplicate that work.

Stop when the requested conclusion is supported and any required response has a verified result, or when the precise missing result and its receiving use are explicit. An account of a proposed response is not evidence that the action occurred. Keep required unfinished work visible rather than describing a partial recovery as completed.

Reopen only affected claims after changed definitions, population, baseline, dependence, configuration, failure modes, authority, commitments or protection rules. New evidence of a known failure can require immediate response even when a previous monitor remains unchanged. Preserve independently sufficient findings and protections while reconsidering dependent conclusions.

<a id="OM.P20:variant-review-aging-work-and-choose-the-next-intervention"></a>
## Variant: Review Aging Work and Choose the Next Intervention

Use this variant when an unfinished result may lose its useful delivery or response window. A favorable chart of completed durations can coexist with old unfinished cases. Review the original receiving result and waiting origin, not just time in the current column. Obtain the current cutoff, boundary and clock through [OM.P04](OM.P04-qualify-the-evidence.md); a recording correction must remain distinguishable from a change in work.

1. Recover the relevant open cases, required result/version, original waiting origin, current stage, last substantive event and known blocker. Keep cases beyond the historical SLE visible. Identify who accepted the necessary continuation under the actual queue or handoff rule; a missing tracker acknowledgement alone does not establish an orphan.
2. Apply any already required protection. Compare the remaining useful response window with a qualified historical reference, current forecast or separately labelled target. An age band identifies a case for review; it establishes neither its cause nor permission to expedite. A human report of a known prerequisite failure can require attention while the aggregate remains green. Missing telemetry is not a green observation.
3. Find the operation that could change the outcome. Compare supplying the missing input, preparing downstream work, qualified help, repair at the point of discovery, return to the supplying operation, a smaller independently usable result, authorized resequencing, or supported deferral. Count coordination, interruption, restart, rechecking and other work displaced by help. Swarming consumes real capacity; leaving the card in Doing does not make a waiting interval active effort.
4. Prepare the available continuation. Use [OM.P15](OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) for an unclaimed necessary handoff; [OM.P08](OM.P08-protect-shared-capacity-and-control-release.md) for competing resource windows; [OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md) for an affected promise. An identified cross-case conflict can need [OM.P21](OM.P21-reconcile-portfolio-starts-buffers-and-operating-commitments.md). Reuse an adequate current result instead of calling every method.
5. Return the action or supported no-action decision, its owner and receiving use, the required window and displaced work, promise disposition and next observation before the last useful intervention time. Verify the continuation and receiving result separately. An escalation message is not accepted responsibility or recovered service.

The usable product is **case/result → original wait and current age → blocker or consequential uncertainty → feasible action → performer, recipient and usable window, with any gaps → displaced work and protected conditions → promise disposition → next useful check**. The same information can live in an existing operating record; a daily meeting or new form is not required.

**Constructed choice:** an old case awaits a confirmed external permission tomorrow and has no useful action today. A younger case has ready evidence and a qualified verifier's final window this afternoon. If no independent protection requires otherwise, secure the younger case's available verification and retain the old case's owned follow-up. Mechanical oldest-first would lose an actionable window. If the older case instead has a required protective response, follow that actual rule and account for displacement.

For a suitable duration model, remaining time is conditional on still being unfinished: `P(T > a+r | T > a) = P(T > a+r) / P(T > a)`, for `r >= 0`, with a positive denominator and consistent equality convention. An empirical conditional fraction is not a calibrated probability for this case. Beyond the observed tail, absent denominator support is unknown; it does not mean that completion is impossible. Do not subtract age from an old percentile and retain its coverage.

<a id="OM.P20:distinguish-reserve-signals-and-information-failures"></a>
## Distinguish reserve signals and information failures

A full ready-work buffer can protect tomorrow's resource from starvation while an old mandatory prerequisite makes a delivery promise infeasible. A large time reserve can coexist with an empty ready buffer. Recover the protected result, unit, eligible work, consumption/replenishment events, baseline version and person or service responsible for the response before selecting a response. [OM.P08](OM.P08-protect-shared-capacity-and-control-release.md) describes the operating account. The same color can accompany an improving or worsening trajectory; check the observation time and freshness before choosing urgency. Repeated red signals can indicate real load, an unsuitable reserve, changed scope or poor observation; color does not select the cause. Preserve the original baseline when recalibrating and compare the cost of false and late signals.

Trace a consequential warning through observation, communication, receipt where required, decision, action and receiving result. The actual response to bad news can affect whether future warnings arrive promptly; [OM.M13](../models/OM.M13-targets-distort-work-and-reporting.md) supplies a hypothesis to test. A dashboard, published openness policy or completed meeting does not establish trust, available help or prevention.

This variant draws on TameFlow chapter 17, AAM chapters 9/12, WWIBD chapter 3, Kanban chapters 1–3 and Flow Metrics for Scrum Teams chapters 4/7. The [public bibliography](../../bibliography.md#seven-book-sources) identifies the editions, source contributions and numerical distinctions used here.

<a id="OM.P20:variant-review-period-performance-and-regime-changes"></a>
## Variant: Review Period Performance and Regime Changes

Use this variant for a calm periodic review without an incident, or when metrics diverge after a policy/gate change—not as an incident response or `actual / target` variance.

1. **Comparability (`OM.P04` + `PolicyPin`).** Check windows, cohorts, unfinished tail, work mix, `split/merge` unit changes and mid-period `PolicyPin` boundaries; split series at any pin rather than averaging regimes. On sharp cycle-time drops, check hidden overtime, skipped checks or deferred work.
2. **Collider bias & inside-tolerance loss.** Never infer causes from an outcome-filtered slice (failures or closed items only). Even at `100%` binary SLA/gate compliance, check whether subgroups suffer avoidable loss inside tolerance (Neave, ch. 11).
3. **Diverging trade-offs.** When a policy improves one quality while slowing another (e.g., a batch gate cuts defects while adding batch wait), weigh the paired move against recipient value and shared load (`OM.M08`).
4. **Proportionate response.** Observe ordinary variation (`OM.M12`); fix records (`OM.P04`); adjust admission (`OM.P08`); route a **stable, chronically unsatisfactory process** or trial to redesign (`OM.P13`); revise promises (`OM.P09`); or rebuild distorting indicators ([OM.P22](OM.P22-choose-operating-indicators-targets-and-comparisons.md)).

**Lowers when:** periods cross an unpinned rule/unit change, open work is dropped, or causes rest on failures alone. **Reopen if:** a new `PolicyPin` applies, hidden overtime/subgroup harm surfaces inside a green SLA, or load shifts to a shared stage.

<a id="OM.P20:grounds"></a>
## Grounds and checks

This procedure is an authored application of OPS.18 by Anatoly Levenchuk, FPF Library. Its complete body was read through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`; the pinned source appears above. See the [source licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md). The local input/output format, service arithmetic and examples are constructed for this corpus. The pattern does not claim to implement every OPS dependency or supply the domain's statistical, acceptance or restoration qualification.

Evaluation cases P20-A/B/C/D cover the supplied service-policy calculation and restart evidence; a stable process with unacceptable output; changed grouping or coverage invalidating a monitor; and a correction supported by two unresolved causes. They must keep independent protections active, use the actual policy, distinguish restoration from prevention, and permit the ordinary short path.

<a id="OM.P20:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
