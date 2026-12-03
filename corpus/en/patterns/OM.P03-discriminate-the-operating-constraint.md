---
id: OM.P03
kind: pattern
title: Discriminate the Operating Constraint
version: 0.3.0
language: en
updated: 2026-12-03
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - flow-capacity
intended_use: Establish what limits a specified operating result and prepare a justified response or the smallest decision-changing check.
receiving_result: "A diagnosis gives the decision maker a supported explanation or capacity bound, the response it warrants, or the observation still needed to distinguish competing causes."
applicability:
  - A required result is delayed, unavailable or restricted and the explanation changes the operating response.
  - A sufficient resource or dependency bound may settle the question without a new experiment.
source_refs:
  - id: FPF-OPERATING-DIAGNOSIS-9d38fbf
    description: Generating and distinguishing explanations when the current accounts leave evidence unexplained.
  - id: AOM-OPERATING-GUIDES
    description: AOM draws on the operating guides listed in the bibliography. The examples are constructed.
  - id: FPF-OPS9-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L2787-L3006
    description: Operations Management Principles Framework, 27 October 2026 edition; OPS.9, especially sections 4.2–4.6 and 5.2–5.4; source commit 423f9d3fef92bafec7b092b910e8ce056a0f607d.
  - id: FPF-C28-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/FPF-Spec.md?plain=1#L71242-L72027
    description: FPF C.28, causal question and support distinctions, sections 0.3–0.4, 4.1–4.4 and 4.9; source commit 423f9d3fef92bafec7b092b910e8ce056a0f607d.
relations:
  - type: uses_model
    target: OM.M02
    note: Comparing ready work with qualified windows and receipt separates a capacity shortfall from input or posting delays.
  - type: requires_result
    target: OM.P15
    note: Recover only the missing route, readiness, resource or event basis.
    condition: "Discriminating the operating constraint depends on a materially missing route, readiness, resource or event connection."
    result: "A bounded account of the consequential operations, inputs, shared resources and receiving events."
    reuse_or_stop: "Reuse an adequate route account; do not reconstruct the enterprise for a settled local explanation."
  - type: requires_result
    target: OM.P05
    note: Construct the resource arrangement when a proposed response depends on it.
    condition: "A proposed response relies on shared-resource feasibility that is not already established."
    result: "A checked sequence, violated necessary bound or precise resource-feasibility gap for that response."
    reuse_or_stop: "Reuse a sufficient current schedule or bound; stop at a qualified diagnosis if no response arrangement is requested."
  - type: continues_with
    target: OM.P10
    note: Use a bounded trial when the unresolved effect warrants an authorized test.
    condition: "A material unresolved intervention effect warrants an authorized distinguishing trial."
    result: "The candidate explanation and response, live rival, uncertain effect and conditions that must remain protected."
    reuse_or_stop: "Reuse sufficient effect evidence; stop without a new trial when it cannot improve the decision or lacks required authority."
---

# OM.P03 — Discriminate the Operating Constraint

<a id="OM.P03:use"></a>
## Use this when

Comparing ready work with qualified windows and receipt separates a capacity shortfall from input or posting delays. [Read the causal model](../models/OM.M02-readiness-variability-and-queueing.md).

An operating result is missing, late or smaller than required, and someone must decide what to change. The recipient may be a service owner deciding which arrangement to fund, a queue owner deciding what to prepare, or a practitioner choosing the next inspection. Return an explanation whose scope matches that decision and, when requested, a supported response with its resource and authority conditions.

“Testing is the bottleneck” is too broad if it refers only to a queue label. The delay could involve ready work exceeding usable testing time, an unavailable input, returns, a release batch or a downstream acceptance window. These mechanisms can require different actions. Conversely, a direct bound can already establish the deficit: additional hypotheses are useful only when they could change the answer.

<a id="OM.P03:inputs"></a>
## Minimum inputs and capability

- The recipient, exact required result and version, relevant interval, observed shortfall and decision to be made. Use the recipient's waiting origin as well as any internal start boundary.
- The smallest adequate route account: required inputs, operations, completion/acceptance events, material returns and dependencies. Reuse a current account from [OM.P15](OM.P15-reconstruct-the-operating-arrangement.md) when it fits.
- Evidence of readiness and usable windows for the resources whose availability could explain the shortfall. Obtain missing times from applicable records or a bounded participant check; a reported duration and an observed interval remain different evidence.
- The actual capability to interpret those records and inspect the proposed mechanism, including relevant technical expertise, access and a usable time window. An analyst assigned in prose is not available capacity.
- Current commitments, protected conditions, available levers and the holders of diagnostic, scheduling, spending and commitment authority that matter to the proposed response.

Missing evidence should name a particular unresolved question. It does not establish that a person did no work or that the resource was idle. If a direct check requires inaccessible records or unavailable expertise, return that limit while preserving any independently supported bound.

<a id="OM.P03:procedure"></a>
## Procedure

1. **State the question before naming the constraint.** Write the result, population/configuration, interval and comparison. Distinguish “what explains the observed delay?” from “what change could deliver this result by the required time?” and “what would have happened without the change?” A historical explanation does not by itself answer the intervention or counterfactual question.
2. **Locate the lost result in actual events.** Establish what was ready, when the relevant resource could act, what advanced, what returned and what the recipient accepted. Separate active occupation, autonomous processing, external waiting, waiting for a batch and waiting for a required companion input. This prevents hiring for a queue whose next operation could not start with another person either.
3. **Apply a sufficient bound first where available.** Compare known necessary demand with usable resource windows or the latest required input/acceptance time. A violated necessary condition can rule out a proposed result under the stated conditions. Passing it only means that this bound does not rule the result out; construct a feasible sequence when order and joint availability matter. Keep this local conclusion within its result and interval.
4. **Retain serious rivals where the question remains open.** For each live explanation state the mechanism, evidence that fits it, a plausible competing account and what observation would distinguish them. Compare at least fit with the observed sequence and compatibility with actual resource/readiness conditions; a familiar label or a large queue alone is insufficient. Do not invent rivals merely to fill a table when direct evidence settles the decision.
5. **Choose the smallest useful discrimination.** Specify the required observation or calculation, its input, performer capability, product, receiving decision and total burden. Include access, preparation, participant time and review. Prefer existing adequate evidence, a short reconstruction or a necessary bound when it supplies the answer. Choose a trial only when its attainable result could change the response and its execution can be authorized without violating protected work. If all available observations would look the same under the rivals, collecting more of those observations does not resolve them.
6. **Explain the proposed response separately.** For each serious response trace: changed condition → intermediate operating event → required result, then identify displaced work, extra setup, returns or shifted waiting. State which links are observed, supplied by a valid deterministic model or still hypotheses. A cause outside the team's control may justify mitigation, a different service offer or an authorized later promise. Those responses can be useful without eliminating the original cause.
7. **Compare feasible responses with continuing the current arrangement.** Inspect the accessible lever, required inputs and capability, usable windows, full cost and affected commitments. Use [OM.P05](OM.P05-protect-shared-capacity-and-control-release.md) for a shared-resource conflict and [OM.P06](OM.P06-reconcile-scope-forecast-and-promise.md) for a promise affected by the result. A plausible effect is not an allocated resource or permission to act.
8. **Return the bounded result and stopping condition.** State what is supported, unresolved or ruled out, the scope of any recommended intervention, who can decide it and what changed condition would reopen the conclusion. An explanation can complete the assignment without executing an intervention or demonstrating its effect.

<a id="OM.P03:unexplained-outcome"></a>
## When the usual causes leave an outcome unexplained

Begin with the observation that does not fit. Could the recipient still lose the result on a day when the suspected cause was absent? Trace what happened across the boundary where the record says the work was done. A record may count a different event. A necessary input may have changed. Two conditions that are harmless separately may matter together. Explain how the suggested mechanism could produce this particular outcome. Revise the problem statement if the evidence changes what failed or for whom.

What does the new account add to the ones already tried? Which facts fit, and which count against it? What could we observe here that would look different under the alternatives? A new name for the same mechanism adds little. Different mechanisms may also predict the same observation. Change what you observe or leave the distinction open. Once the evidence settles the question, stop generating alternatives.

In a constructed example, printed cartons arrive before packing starts. The packing team rejects two lots because the printed revision is obsolete. Late delivery cannot explain those rejections. Compare the approved artwork, the print on a carton and the revision required at packing for each rejected lot.

- If the artwork was current but the print differed, trace which file the printer used.
- If the print matches the artwork and the requirement changed after approval, find when the change could have reached printing or packing.
- If all three agree, neither account explains the rejection. Ask the packing team to show what prevented use. Keep lots without comparable evidence open.

Record which explanation survived for which lots and what would overturn it. [Weigh the next check](OM.P14-select-a-method-and-prepare-the-next-step.md#OM.P14:value-of-a-check) before asking people to collect more evidence.

<a id="OM.P03:discriminating-record-and-return"></a>
## Discriminating record and return

Use an existing note when it can carry **required result and shortfall → explanation and remaining rivals → distinguishing evidence or sufficient bound → response mechanism → feasible conditions, cost and authority → recipient's next decision → stop/reopen condition**.

| Disposition | Supported result |
|---|---|
| Bounded deficit established | A necessary condition fails for the named result/window; identify the deficit and what alternatives remain possible |
| Explanation supported for this case | The inspected events distinguish the relevant mechanism sufficiently for the current decision; retain the evidence and its scope |
| Response supported under conditions | The changed arrangement supplies a usable route under explicit assumptions; do not add an unsupported probability or general effect claim |
| Rival explanations remain live | Give the decision-changing observation, its attainable cost or the reason it cannot currently be obtained |
| No intervention warranted now | Existing evidence and consequences support continuing or a sufficient unresolved answer; preserve mandatory protective duties |

<a id="OM.P03:constructed-example-a-queue-with-two-explanations"></a>
## Constructed example: a queue with two explanations

Three release packages waited for testing. The team proposes another tester. Two explanations remain live: ready demand exceeded qualified testing windows, or the packages lacked the versioned input needed to use windows already available. Inspecting the queue's total elapsed time will not distinguish them. The useful product is a short table pairing each package's readiness time with the tester's available windows and actual starts; the service owner uses it to choose capacity or input preparation.

If the supplied records show that all packages became ready only after the morning windows ended, they support the readiness explanation for those missed windows. The proposed response still needs its own mechanism: earlier input preparation must produce the right version before the window, with a capable performer and without taking that same tester away from testing. Merely renaming the internal start so that waiting is excluded changes a measurement, while the recipient's elapsed wait remains.

If the records instead show ready packages throughout fully occupied usable windows, the capacity explanation becomes stronger. Inspect returns and the required workload before choosing staffing: repeated checking can consume the same windows, and its prevention may be a serious available alternative. Neither finding establishes a permanent enterprise-wide constraint.

<a id="OM.P03:constructed-short-path-sufficient-bound-and-feasible-sequence"></a>
## Constructed short path: sufficient bound and feasible sequence

Five ready checks each require two uninterrupted hours on one rig with qualified cover. There are eight usable rig-hours before the required evidence handoff. The necessary demand is `5 × 2 = 10` hours, so at least two hours are missing. No experiment is required to establish that deficit under these conditions.

An authorized extension would supply rig and qualified cover through hour 10. All inputs and permissions are already available; there are no repeats in this stated scenario. Checks can occupy `[0,2), [2,4), [4,6), [6,8), [8,10)`, followed by the available acceptance operation during `[10,11)`, before the agreed hour-11 deadline. This is a constructive feasible sequence for the scenario. The extension owner must account for the work displaced from hours 8–10. A completed test attempt that fails does not satisfy the accepted-evidence result, and possible repeats need a separate scenario or supported forecast.

**Changed condition:** acceptance is available only through hour 9. The extra rig-hours no longer support the whole result by hour 11. Reopen the acceptance arrangement or scope/promise; do not preserve the conclusion by adding hours to the rig again.

**Counterexample:** a customer supplies a mandatory input late. A later agreed delivery date may be the best available service response even though it does not speed up processing. It is a legitimate change only under the governing commitment authority; quietly moving an internal due date establishes neither agreement nor improved waiting.

<a id="OM.P03:cost-authority-stopping-and-reopening"></a>
## Cost, authority, stopping and reopening

Investigation competes with service work. Stop when the receiving decision has sufficient support, when a direct bound settles the admissible claim, or when the remaining uncertainty cannot be resolved usefully within the available effort and response window. Return the uncertainty rather than converting an exhausted budget into a causal finding.

Diagnosis grants no staffing, release, priority or spending authority. An already authorized protective response can proceed on its own trigger while causal inquiry continues. Reopen affected conclusions when readiness evidence, workload, return behavior, resource windows, acceptance requirements or the decision question changes. Do not restart an unrelated part of the account whose basis still holds.

<a id="OM.P03:grounds"></a>
## Grounds and checks

OPS.9 and C.28, by Anatoly Levenchuk, were read in full through MCP FPF Tools in the source research at snapshot `20261125T054841Z-7b084255babf17c2`, source commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`. This method draws on OPS.9 and C.28 for constraint discrimination, sufficient bounds and the separation of explanation from intervention. The procedure and examples are authored domain adaptations; they do not implement a general causal estimator. FPF original material is attributed under its [licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md).

Development cases must challenge a changed bottleneck/readiness condition, the sufficient-bound short path, an intervention that shifts the measurement boundary, and an authorized service revision.

<a id="OM.P03:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
