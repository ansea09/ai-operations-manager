---
id: OM.M12
kind: model
title: Reactive Adjustment Can Amplify Process Variation
version: 0.1.3
language: en
updated: 2026-11-30
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - service-portfolio
  - flow-capacity
intended_use: Distinguish disturbance introduced by reactive corrections from a real process change, and choose the evidence needed before changing a recurring operation.
applicability:
  - Each unfavorable observation triggers a change to priorities, assignments, quotas or settings without a suitable basis for distinguishing ordinary variation from change.
  - A recurring process needs a response to observed variation while product, service and protective requirements remain applicable.
source_refs:
  - id: NEAVE-2014-CH4
    description: Henry R. Neave, Organization as a System (Russian edition, Alpina Publisher, 2014, ISBN 978-5-9614-3317-3), chapter 4, pp. 144–146 and 149–152. The supplied edition discusses tampering, required immediate responses, and control limits versus requirements.
  - id: NIST-SEMATECH-6.3.2
    url: https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc32.htm
    description: NIST/SEMATECH e-Handbook of Statistical Methods, section 6.3.2, Variables Control Charts; consulted 2026-11-26 for the distinction between control and specification limits and the conditions for changing a baseline.
  - id: FPF-OPS18-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5814-L6055
  - id: AOM-OPS-GUIDES-2026-11-26
    description: Internal design input from a review of operations guides and source literature; public sources and contribution limits are identified in the bibliography. Examples below are constructed.
relations:
  - type: explains
    target: OM.P18
    note: Supplies a candidate mechanism to test before choosing a process response to ordinary variation.
  - type: shows_boundary
    target: OM.M13
    note: A target may provoke reactive adjustment without an incentive-induced reporting change; recover the actual mechanism.
validation_refs: []
---

# OM.M12 — Reactive Adjustment Can Amplify Process Variation

This authored causal model describes a mechanism that can occur under stated conditions. It does not establish that any named team is tampering. Its examples and analytical illustration are constructed.

<a id="OM.M12:question"></a>
## Question and boundary

A result falls below a target, so a manager moves people, changes the work order or adjusts a setting. The next result also disappoints, and another correction follows. The question is whether these corrections address a changed operating condition or introduce avoidable disturbance into an otherwise unchanged process.

Ordinary variation means variation consistent with the process and observation model currently supported by evidence. A special cause means a condition outside that established account. Neither label identifies a person to blame. An absence of a monitoring signal is also weaker than proof that nothing changed: the monitor may be insensitive to the change that matters.

This model concerns the rule for changing the recurring process. It does not suspend containment, replacement, service restoration or another response required by a known failure. A stable process can consistently fail the customer's requirement; stability alone does not justify continuing it unchanged.

<a id="OM.M12:mechanism"></a>
## Mechanism and observable quantities

The candidate feedback is:

> An ordinary unfavorable observation is treated as evidence of a new fault → a corrective setting, priority or assignment changes → that change adds disturbance or switching work → a later unfavorable observation triggers another correction.

The proposed amplification depends on what the intervention changes, its timing and the dynamics of the operation. A well-designed controller can reduce variation. A configuration correction can remove a real fault. This model must therefore be tested against the actual response rule, rather than applied to every act of feedback.

A deliberately simple analytical illustration shows why the mechanism is possible. Suppose an output is `y[t] = μ + x[t] + ε[t]`, where `μ` is the desired center, `x[t]` is an adjustable setting, and the disturbances `ε[t]` are independent with zero mean and variance `σ²`. Holding `x[t] = 0` gives output variance `σ²`. Now apply the rule `x[t+1] = x[t] − (y[t] − μ)`: offset the entire latest observed error. Substitution gives `x[t+1] = −ε[t]`, so the next output error is `ε[t+1] − ε[t]`, with variance `2σ²`. This result follows only from the supplied additive, independent, immediate-response model. It is not an estimated effect for software work, where dependencies, delays and nonlinear responses may change the result.

To investigate a real operation, obtain the following minimum inputs, or name the missing contribution that prevents the dependent conclusion:

| Input | Why it matters |
|---|---|
| Required result, affected population and interval | A target miss, a defect and a change in process behavior are different questions. |
| Time-ordered observations and their definitions | Changed eligibility, grouping or recording can create an apparent shift. |
| Process/configuration history and response rule | The account must show which observation led to which actual intervention, including its delay. |
| A qualified baseline and monitoring design, if available | The design must fit the data, dependence, sample sizes and change worth detecting. A short heterogeneous series may not support a useful control chart. |
| Work and service consequences of intervention | Switching, setup, checking, recovery and displaced work determine whether a correction has material burden. |
| Applicable authority and independent protections | A monitoring interpretation cannot overrule an already required protective response. |

<a id="OM.M12:discriminate-before-changing-the-process"></a>
## Discriminate before changing the process

1. **Separate the immediate obligation from the explanation.** Recover the failed requirement and current response policy. Carry out an authorized protective response when its condition is established; continue the analysis only for the unresolved process or prevention decision. Waiting for a statistical signal can be the wrong action for an individually known failure.
2. **Check comparability and the reference.** Reconcile the result definition, population, configuration, sampling and time order. Keep a service target or specification distinct from limits describing process behavior. Changing the desired target alone does not change the historical variation estimate.
3. **Recover the intervention sequence.** Link each priority, assignment or setting change to the observation and rule that prompted it. Establish actual switching work or a supported dynamic effect; do not infer additional effort from a changed dashboard alone.
4. **Compare serious explanations.** Tampering becomes plausible when the relevant configuration and population were otherwise comparable, the interventions responded to ordinary fluctuations under a suitable monitor, and the predicted disturbance appears at a compatible delay. These are plausibility checks, not sufficient proof of a causal effect. Test real drift, a special cause, changed demand and a measurement defect where each could change the response.
5. **Choose the smallest useful check or supported correction.** Reuse an adequate existing monitor and incident record. If the response rule is disputed, a permitted bounded trial may hold that rule constant while retaining protections and observing the named outcome and switching burden. Obtain a qualified statistical contribution when the proposed claim needs one. Do not create control limits, a significance threshold or an effect estimate merely to complete a template.

| Competing explanation | Discriminating observation and response |
|---|---|
| A new fault or persistent drift changed the operation | Inspect configuration changes and time-ordered results; use a monitor suited to that drift or a direct diagnostic. Correct the supported condition within authority. |
| The process is stable but unsuitable for its requirement | Compare the actual output with the independent requirement. Evaluate a deliberate method or capacity change rather than chasing each point. |
| The observation population or measurement changed | Reconcile event definitions, omitted cases, sample size and migration records before interpreting a process change. |
| A qualified feedback rule handles a known disturbance | Check the controller's applicable model and observed response. Preserve useful adjustment; “never adjust” is not a conclusion of this model. |

<a id="OM.M12:constructed-case-and-changed-condition"></a>
## Constructed case and changed condition

A recurring validation service has an established monitoring design for comparable cases under the same configuration. In this example the design is supplied as qualified; this document does not derive it. One day's duration exceeds the desired service time while remaining consistent with the monitored behavior. A proposed response is to move the reviewer to another lane and reverse the allocation whenever the next daily result disappoints. Records supplied for the illustration show that each reversal requires setup and interrupts unfinished reviews.

The supported finding is that the proposed rule reacts to a target miss without evidence of a changed process, and that the reversals introduce identifiable work. Neither finding proves how much duration variance the rule would add. The useful return is to retain any required response to the late case, suspend the proposed automatic reversal within the decision holder's authority, and compare a deliberate improvement of the service with retaining its present arrangement. Because the established service behavior misses the required timeliness often enough to matter under the supplied agreement, “stable” cannot be the acceptance decision. The comparison must include setup saved, review work displaced, implementation and follow-up effort, and the service requirement that still needs to be met.

**Changed condition:** a new deployment makes a required validation dependency unavailable. The failure is directly observed, and the existing incident rule authorizes restoring the previous working configuration. Apply that response without waiting for a chart signal. Verify the actual dependency and affected service before restart; investigate recurrence separately when needed. The earlier account of ordinary variation does not explain away this new condition.

**Changed evidence:** the cases now arrive in dependent batches and include a new, harder case class. The old monitoring qualification no longer settles comparability. Recover the affected observation method; retain independently supported containment while the process-change claim is unresolved.

<a id="OM.M12:options-usable-return-and-stopping-rule"></a>
## Options, usable return and stopping rule

Compare continued observation under a suitable rule, investigation of a particular change, correction of a known fault, replacement of the reactive rule, and a deliberate change to an unsuitable process. Count qualification and data collection, false-signal investigations, missed-loss exposure, setup, transition, rollback, displaced service and continuing maintenance. Do not charge twice for observations already needed by an independent protection.

Return **result and requirement → comparable population and baseline → actual response rule → supported facts and candidate mechanism → serious rival and discriminating evidence → permitted action or precise missing input → owner/use and review condition**. [OM.P18](../patterns/OM.P18-interpret-operating-signals-and-choose-a-response.md) supplies the operating response procedure.

The ordinary short path is an adequate current observation interpreted under an applicable policy: apply the policy and record its scoped result. No new statistical study is required when it cannot change the needed decision. Stop when the receiving decision is supported or its material missing basis is explicit. Reopen the affected claim after a changed population, configuration, baseline, dependency, response rule or detection need; a newly observed protection breach reopens its immediate response regardless of the monitor.

<a id="OM.M12:grounds"></a>
## Grounds and checks

Neave's 2014 Russian edition, chapter 4, supplies the tampering distinction and preserves immediate required responses while questioning unsupported preventive adjustment. The adaptation here does not transfer the book's historical proportions of systemic versus individual causes to software services. NIST/SEMATECH section 6.3.2 supports keeping process limits separate from specifications and reconsidering a baseline for a justified process change; its illustrative sample sizes and chart rules are not adopted as universal thresholds.

OPS.18 supplies the separation between process monitoring, acceptance, restoration and prevention, together with authority, protected conditions and restart evidence. Its complete body was read through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`. Attribution: Anatoly Levenchuk, FPF Library; see the [source licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md). The analytical illustration, software case and selection procedure are authored applications, not claims that these sources establish the case's causal effect.

Evaluation cases M12-A/B/C test reactive correction of ordinary variation, a known failure requiring immediate protection, and changed grouping or case mix invalidating the old monitoring use. They must retain the distinction between stability and acceptability and avoid treating a changed target as a changed process baseline.

<a id="OM.M12:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
