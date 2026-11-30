---
id: OM.P10
kind: pattern
title: Test a Practice Change and Decide What to Keep
version: 0.1.4
language: en
updated: 2026-11-30
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - practice-capability
intended_use: Use sufficient current evidence or a justified distinguishing check to decide whether to retain, revise, narrow or stop a practice change under protected operating conditions.
applicability:
  - A proposed change needs a bounded comparison with current practice and a decision about its intended use.
  - A favorable pilot is being treated as proof of cause, independent practice or readiness for wider deployment.
source_refs:
  - id: FPF-OPS16-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5277-L5566
  - id: AOM-OPS-GUIDES-2026-11-26
    description: Internal design input for distinguishing checks, evidence threats and deployment alternatives; examples are constructed.
relations:
  - type: requires_result
    target: OM.P02
    note: Reuse current qualified observations and their limitations; repair only evidence needed by the receiving decision.
    condition: "The practice-change comparison relies on observations whose meaning, coverage or applicability is unresolved."
    result: "Qualified observations and calculations with the limits relevant to the change decision."
    reuse_or_stop: "Reuse current qualified evidence; repair only a gap that can change the decision or a required assurance."
  - type: requires_result
    target: OM.P14
    note: Compare approaches when the next inquiry or method remains open.
    condition: "The useful next inquiry or method for the practice-change decision remains unresolved."
    result: "A justified next approach, required inputs, bounded product and receiving use."
    reuse_or_stop: "Reuse a suitable current method; stop selection when the next useful operation is adequately prepared."
  - type: continues_with
    target: OM.P17
    note: A claim about later use, independence or retention in a practitioner population needs its own evidence.
    condition: "The local change decision leaves a requested claim about receiving use, independence, population adoption or retention."
    result: "The selected practice version, local findings, inspected population and conditions of support."
    reuse_or_stop: "Stop at the local change decision when sufficient; preserve support conditions and do not infer wider adoption from a pilot."
validation_refs: []
---

# OM.P10 — Test a Practice Change and Decide What to Keep

This authored method supports a local operating decision. It is available as a public source text.

<a id="OM.P10:use"></a>
## Use this when

A change to preparation, routing, tooling or review is expected to improve service, yet the current grounds do not establish what should continue. The useful result is a decision for a named use, with the evidence and conditions that support it. That can be a sufficient assessment of existing work; a new pilot is not a compulsory stage.

Keep the established practice and its relied-on description distinct from a provisional candidate. A candidate can be described, compared, revised or set aside while its reusable scope remains unsettled. Naming it “version 2,” publishing an instruction or scheduling a trial establishes no performed work or accepted method. This procedure does not supply missing professional qualification or formal method-admission rules.

<a id="OM.P10:mechanism"></a>
## Mechanism and alternatives

A favorable result can follow the changed practice, a different workload, added coaching, more available QA time or selective reporting. An unchanged result can hide effects that the observation window or measurement could not detect. More records do not resolve the question if every record is compatible with the live explanations. A useful check distinguishes an uncertainty that can change the receiving decision at a justified cost.

Compare retaining current practice, changing one condition, accepting a bounded package of changes, narrowing use, using a local variant, stopping the proposal or obtaining a further observation. A package can be the proper operating choice without identifying each component's individual effect. A supported resource bound or a known failed required condition can settle a choice without a statistical experiment.

<a id="OM.P10:inputs"></a>
## Minimum inputs

- The named practice or candidate account, edition, operating use, decision holder and current alternative.
- The requested claim: actual occurrence, usability, fit, burden, causal effect, retention or another bounded result.
- Current evidence with its population, conditions, observation window, failures and missing observations.
- For new work: feasible participants and resources, permitted scope, support, continuing commitments, protection, fallback and stop conditions.

These are decision inputs, not mandatory new tracker fields. Reuse a sufficient current account. If a new trial was separately commissioned, account for the agreed work or an authorized change to that commission even when an assessment can already finish.

<a id="OM.P10:procedure"></a>
## Procedure

1. **Fix the question and status.** Name the receiving decision, eligible work family, period, result and practice/candidate version. Distinguish “what happened?”, “what would changing this condition do?” and a claim about what would have happened without it. A diagnosis of delay does not itself prove an intervention's effect. Preserve uncertainty about a candidate's identity or scope.
2. **Read current evidence first.** Inspect the relevant occurrences and results, including held, failed and unfinished cases. Recover any prior plan that exists without inventing one retrospectively. If that evidence or a sufficient bound already supports the requested local decision under current conditions, decide and stop. Keep stronger causal, transfer or retention claims open when they are unnecessary or unsupported.
3. **State the distinctions before collecting new data.** For each material live explanation, state what it predicts under the proposed comparison, what would challenge it, what would narrow its scope and what would be compatible with all rivals. Select a check only if its attainable observation could affect the decision or its grounds. Do not require invented rival hypotheses when the answer is already sufficiently established.
4. **Prepare the observation and decision rules.** Identify the intervention unit, the observation unit, eligibility, comparison, principal result and its definition, calendar, observation resolution and sensitivity needed by this question. State the practically meaningful difference, when one is needed, without inventing a universal threshold. Name permitted deviations, protection stops, the evidence/effort stopping rule and the decisions the possible results can support. A case with ten log rows is not ten independent cases. A day-resolution timestamp cannot by itself resolve an hour-scale effect. Obtain specialist design or analysis when the strength of the required causal claim needs it.
5. **Check interference and selection.** Recover how cases or teams enter each condition and whether allocation, changing work mix, carry-over or shared resources could explain the difference. One team's new rule can release or consume QA capacity for another team's comparison group. Preserve that connection; revise the comparison unit, use a suitable design or limit the claim. Do not call the groups independent merely because their tracker labels differ. Keep the eligible denominator, missing outcomes and unfinished cases visible; do not replace unknown completion with the current date or drop the cases that have not finished.
6. **Provide and authorize the work.** Count preparation, participation, coaching, recording, analysis, review, recovery and coexistence with current service against the same actual resources. Establish access, competence, authority and support for the required interval. Compare a bounded pilot, staged transfer or a small common change according to reversibility, coupling, coexistence burden, detection and recovery. A conditional plan can identify a missing window; dependent execution must await that condition. Existing authorization and qualified evidence can suffice for a small reversible change without an organizational pilot.
7. **Record what actually occurs.** Keep planned work, actual changes, observations and the operating decision separate. Use occurrence evidence independent of the trial plan or its completion label. Retain relevant departures, support supplied, workload, exposure, stops, losses and continuing service. An installed field is evidence of configuration; evidence for the required action depends on what the control actually does. Preserve the original result definition. An interesting new outcome found after inspection can become a new hypothesis, not the preselected result. Do not stop at the first favorable observation unless the justified prospective rule permits that inference; an authorized safety stop remains available immediately.
8. **Interpret and decide within the supported scope.** Compare observations with the predictions and unchanged alternative, including burden and side effects. Distinguish an observed difference, a supported causal effect, a failed condition and an unresolved result. “No effect detected” does not establish “no effect” when exposure or sensitivity is insufficient. Return retain, revise, narrow/branch, stop or a justified further check for an established practice. For a provisional candidate, return the supported account revision, comparison or stop without claiming method adoption.
9. **Separate local choice from deployment.** Check whether the intended receiving population has the pilot's competence, support, resource windows, authority and service conditions. A selected capable volunteer team with a coach does not establish unaided use by an unselected team. Preserve unaffected evidence and reopen only changed conditions. An operating recommendation does not grant rollout permission; a later adoption or retention claim uses [OM.P17](OM.P17-establish-and-verify-practice-adoption.md).

<a id="OM.P10:result"></a>
## Return and stopping

Before a justified new check, a compact existing note can hold **question/status → alternatives and distinguishing predictions → units/comparison/result → feasible work and protections → interpretation and stopping rules → receiving decision**. Afterwards, return **actual occurrences and departures → observations, missing and unfinished cases → supported decision and exact scope → limits, authority and recheck trigger**. These are useful distinctions, not two compulsory documents.

Stop when current evidence settles the bounded decision, an applicable protection or authority condition fails, the agreed effort boundary is reached, or additional observations no longer offer a worthwhile distinction. Stopping for lack of evidence returns an unresolved claim. It does not turn the preferred explanation into a fact. Preserve useful work products, actual costs, negative findings and any required fallback or hand-back.

<a id="OM.P10:constructed-example-a-readiness-change-and-shared-qa"></a>
## Constructed example: a readiness change and shared QA

A service team proposes checking inputs earlier because release cases repeatedly return for clarification. The operating choice is whether to retain the current route, introduce an earlier preparation check or revise another part of the arrangement. The proposed check is still a candidate. The team has not established that missing inputs explain all delay.

Before new observation, compare the consequential explanations:

| Explanation | Distinguishing prediction | Observation that does not settle it |
|---|---|---|
| Required inputs are absent when review becomes possible | Versioned cases show the missing input before the relevant clarification return; an adequate preparation change should reduce those returns under comparable conditions | A lower total ticket count or a faster completed-case average alone |
| Inputs are adequate but the shared qualified QA window is unavailable | Ready cases wait through unavailable QA windows; complete inputs alone do not supply that resource | The same faster average after QA staffing also increases |
| Both conditions matter | Some returns follow missing input and some ready waiting follows QA unavailability; a package may be useful | A single overall improvement cannot attribute a separate effect to each component |

For a selected bounded check, the note identifies each eligible release case and input version, the actual preparation decision, the relevant QA window, clarification returns and recipient acceptance. Suppose the selected question concerns missing inputs at the first QA review: the prospective principal observation is whether each eligible case lacks an applicable required input at that event, with unique eligible cases as its denominator. Clarification returns, QA availability, total recipient waiting and preparation burden are retained as separate supporting observations. This narrower result does not by itself establish faster service.

Preparation is applied at the declared case or team level; repeated events remain observations belonging to those cases. If end-to-end waiting is claimed, retain the original request-to-acceptance boundary; moving admission later cannot make earlier waiting disappear.

Suppose the comparison teams share the same QA reviewer. The new check may reduce one team's returns and free time for both teams, or consume QA time during coaching. The proposed A/B labels do not create independent exposure. If this influence cannot be separated adequately, the account can still establish specific preparation actions, returns and whole-service observations, while a causal comparison remains limited. A different design is justified only if the stronger answer is needed.

Include a case that remains open at the observation cutoff and a case stopped under the protection rule. Show their status and elapsed exposure; do not remove them to improve the completed-case average. If coaching occurred throughout the inspected successful cases, the supported claim concerns use with that support. A plan to remove coaching or deploy to a team without equivalent provision needs its own receiving basis.

**Sufficient evidence short path:** current versioned evidence shows that a required permission is missing, and the established operating rule forbids the dependent start. Hold that start under the existing rule and return the supported condition. No experiment that violates the rule or compulsory search for two more explanations is needed.

**Different rollout scale:** a small compatible recording change covered by existing authority can be applied commonly when its conditions are already established. A broader change with uncertain judgment and support needs may warrant a supported pilot. Neither “always pilot” nor “start everywhere” follows from this method.

<a id="OM.P10:grounds"></a>
## Checks and grounds

Evaluation should distinguish current sufficient evidence from compulsory experimentation, independent cases from repeated rows, shared-resource interference from independent groups, missing outcomes from successful completion, prospective decisions from post-hoc selection, and assisted use from supported transfer. The constructed case demonstrates the intended reasoning, not an experimental finding.

OPS.16 by Anatoly Levenchuk, FPF Library, was read in full through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`. It supplies current-evidence reuse, candidate-status preservation, prospective trial work, separate occurrence/result evidence, protection and bounded operating decisions. See the pinned source above and [licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md). The distinguishing-check and deployment branches are authored applications from internal design input. They do not claim to implement the full causal-inference, method-admission or organizational-change methods.

<a id="OM.P10:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
