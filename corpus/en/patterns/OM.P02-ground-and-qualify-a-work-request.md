---
id: OM.P02
kind: pattern
title: Ground and Qualify a Work Request
version: 0.7.1
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - work-requests
intended_use: Establish which contribution the recipient needs for a decision, when it will be useful, and how far the available grounds and authority allow the performer to proceed.
receiving_result: "A qualified request tells the team which next step the evidence supports, whether it can only investigate for now, and what clarification would change that decision."
applicability:
  - The intended use is known or explicitly conditional, but the performer’s contribution, its grounds or the extent of the assignment remains open.
  - The practitioner needs to distinguish a sound inquiry from a premature implementation request.
source_refs:
  - id: FPF-OPERATING-DIAGNOSIS-9d38fbf
    description: Separating the operating difficulty, the desired result and the proposed means.
  - id: AOM-OPERATING-GUIDES
    description: The guide describes when to reconsider continuing work. The examples are constructed.
  - id: FPF-PUR-d325a051
    url: https://github.com/ailev/FPF/blob/d325a051ac7b2bb37cd870f90b4ed8b2d0426e58/FPF-Spec.md?plain=1#L110526-L110971
relations:
  - type: continues_with
    target: OM.P16
    note: Use P16 directly when the request is already grounded and the unresolved question is how to proceed.
    condition: "The request is sufficiently grounded and the method or prepared next step remains unresolved."
    result: "The question, recipient and decision they must make, established grounds and the specific uncertainty. For an optional check, identify who could answer and the last time the answer could change this decision."
    reuse_or_stop: "Use adequate current grounding directly without repeating P02; stop when no method-selection or preparation question remains."
  - type: explains
    target: OM.G01
    note: Ground product characteristics in a relevant receiving use.
  - type: continues_with
    target: OM.P01
    note: "Test the purpose of a changed assignment."
    condition: "A new fact makes two intended uses plausible and the choice changes the work."
    result: "The original request, the alternative readings and who or what could distinguish them."
    reuse_or_stop: "Keep the existing purpose if its source settles the question. Proceed with authorized work common to the open readings."
  - type: continues_with
    target: OM.P03
    note: "Settle what the recipient will be able to accept."
    condition: "The contribution is understood, but the scope, criteria or accepting party are disputed or have changed."
    result: "The bounded contribution, recipient and exact disagreement about delivery."
    reuse_or_stop: "Apply an agreement that already covers the case. Any new criterion takes effect for the versions the parties agree."
  - type: continues_with
    target: OM.P04
    note: "Check the fact that determines the requested contribution."
    condition: "Different readings of a record support different assignments."
    result: "The factual question, the affected object and the decision each answer would change."
    reuse_or_stop: "Reuse a single sufficient record and proceed within the authority it establishes."
  - type: continues_with
    target: OM.P09
    note: "Reconcile a revised assignment with an existing promise."
    condition: "A change to the contribution would affect an accepted scope or date."
    result: "The old and proposed questions, affected promise, prior results and current forecast assumptions."
    reuse_or_stop: "Keep existing terms until the authorized decision maker effects a change under the agreement."
---

# OM.P02 — Ground and Qualify a Work Request

<a id="OM.P02:use"></a>
## Use this when

Someone has asked for a change. Can the people who will do the work tell what problem it should solve, what obligation it meets or what opportunity it opens? If accounts differ, use one episode or the applicable requirement to establish what matters to the recipient. Give the recipient a short account of what happened, why it matters, what result they need and which question remains open. That may give the team enough to investigate while the cause and solution are still open.

A small repair can already be well grounded. If the team knows which operation failed, what should happen and how the recipient will check it, carry that information into the repair. Use the existing procedure, or [P16](OM.P16-select-a-method-and-prepare-the-next-step.md) if the team still needs to choose a method. A grounded request by itself establishes neither authorization nor readiness to start.

This is the assignment question in *From Intent to an Agreed Result*. Which decision needs your contribution, and by when? If the purpose itself has changed, take the original request and the competing uses to [OM.P01](OM.P01-recover-and-test-the-initial-intent.md). While it remains open, describe the assignment under each reading. You may check a signed revision if that step is authorized under both. Wait for the choice of purpose before doing work that depends on it.

<a id="OM.P02:mechanism"></a>
## Mechanism and alternatives

An unexplained means such as “introduce automated tests” can become an implementation commitment before anyone establishes which outcome it should change. Later disagreement over purpose, behavior or acceptance can produce discarded work, clarification and repeat checking. This is a possible mechanism, not proof that every return or delay was caused by poor task setting.

A legitimate new condition may instead have arisen after sufficient preparation. A useful investigation can deliberately have an unknown cause or solution. Maintenance can preserve an accepted operating condition without promising a separately measured business uplift. An opportunity or applicable obligation can justify work without a demonstrated current failure. Keep these grounds explicit rather than inventing a problem to fit a form.

<a id="OM.P02:inputs"></a>
## Minimum inputs

- The request as made, its source and the current decision: investigate, compare options, prepare implementation or another bounded continuation.
- The affected operation, people or service, relevant window and concrete examples or other available evidence.
- The reason the situation matters: an applicable requirement, unwanted consequence, opportunity, accepted dependency or operating condition to preserve.
- The intended recipient or receiving role, expected use, constraints and known consequential unknowns.

These are questions to inspect, not mandatory fields that must all be complete before inquiry. Recover only missing information that can change a worthwhile next step. Mark an assumed recipient as proposed; a role label does not prove agreement or acceptance.

<a id="OM.P02:procedure"></a>
## Procedure

If the request starts with a proposed fix, invite the user to describe one episode without naming the fix. Ask what happened to the people or work affected and what they expect if things continue. Before selecting a method, ask directly about any missing scale of improvement. “In a typical shift, how many more orders might leave on time, or which missed departure could you avoid?” Use the user's own result and timescale. Wait for their reply. A rough range, a concrete qualitative difference or “I don't know” is a usable answer. Use answers already given and show how they change what to do next. Keep urgent protection and agreed work moving.

**Return a started inquiry record when the user asks what to find out.** Give the person who will clarify the request a copyable case note in this answer. Fill in the stated aim, the proposed means and the scope of any commitment. On the same note mark the unknown episode, intended user or decision where these matter, then say what observation would fill the gap. Questions for an interview can follow the note.

For example, an accepted request proposes sending a notice before a delivery. A starting note could read: “Aim: let the receiving team prepare before the vehicle arrives. Proposed means: send a notice. Current commitment: the request was accepted for consideration. Open: which receiving decision needs advance notice, and how early? Review one arrival with the recipient to establish when that decision was made.” Use the request's actual wording to determine what was accepted.

1. **Recover the situation and decision.** Identify what is happening or proposed, to whom, within which boundary, and what decision this request is meant to support now. Preserve the original wording when its interpretation is contested. A general complaint can justify a bounded inquiry without establishing a company-wide diagnosis.
2. **Separate the claims.** Distinguish observations, participant reports, causal explanations, desired outcomes and proposed means. Link material claims to their source and time. “QA is slow,” “missing tests cause delay” and “automate checks” are different claims. Unknown and contradicted are different states; repeated assertions do not resolve either.
3. **Establish the reason to act.** Name the criterion, obligation, opportunity or enabling dependency and why it applies here. For a claimed problem, establish the supported mismatch or consequence; do not infer a real failure merely because a pattern's problem frame sounds similar. If the basis is missing, state what would establish it. Do not invent revenue, urgency or a business KPI for a small necessary repair.
4. **Define the change and its use.** State what should become different or remain protected, who needs that result, and how its adequacy would be recognized. Separate the eventual operating outcome from the immediate work product. For research, the product can be a comparison, evidence account or supported uncertainty boundary for a named decision; a positive finding is not a condition of valid completion.
5. **Quarantine a premature fix and compare rival frames when contested.** If the request prescribes a remedy without an established interface obligation, hold that remedy as one candidate option rather than the problem statement. When one clear formulation already fits and no plausible rival would change the next action, keep that single thin account; when the cause or boundary is contested, contrast two or three formulations that point to different checks or remedies and name one observation that tells them apart. Do not silently replace the request with the practitioner's favorite solution.
6. **Locate the consequential unknowns.** Ask which unknown blocks implementation, which can be resolved through the next inquiry, and which does not affect this decision. Identify the observation or answer that could change the continuation. Avoid expanding a local request into full enterprise analysis.
7. **Return the bounded finding.** Preserve sufficient existing content and repair only the material gap. State which kind of next step the formulation supports, any remaining condition, who can resolve it and when to reconsider. If the finding is used later, keep it with the existing request rather than requiring a second ticket.

<a id="OM.P02:result"></a>
## Return and dispositions

Write the qualified request using the facts supplied. Carry the reported situation, proposed means and any confirmed agreement into the note. Identify the one missing observation or decision that most affects the recipient’s next use and where it can be obtained.

Use a compact note, not a mandatory new form: **situation and basis → reason to act → intended result and recipient/use → proposed means and assumptions → consequential unknown → supported next step and boundary**. Cite existing material instead of copying it. Preserve the applicable acceptance condition or mark it unresolved.

| Disposition | Meaning and next use |
|---|---|
| Sufficient for the named next step | The formulation supports that bounded continuation; proceed to method selection or reuse the existing method basis |
| Sufficient for inquiry only | There is a worthwhile question and receiving decision, but no basis yet for the stronger implementation or causal claim |
| Material clarification required | Name the precise missing or conflicting basis and an attainable clarification that could change the choice |
| Reframe or reconsider | A consequential premise is contradicted, the proposed means has no established purpose, or no worthwhile continuation is supported; route any change to an existing obligation to the decision maker authorized to change it |

These findings do not admit work, allocate resources, cancel a commitment or claim the intended result has been obtained. When result or acceptance framing remains open, use the receiving-use account in [OM.G01](../overview/from-team-work-to-recipient-use.md) and the work-product distinctions in [OM.G07](../concepts/operations-concepts-and-distinctions.md); OM.P04 qualifies evidence; OM.P07 handles operational readiness and admission. Use [OM.P15](OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) when an existing necessary continuation may already be unclaimed, rather than assuming that naming a future recipient repairs it.

If the contribution is clear but the parties differ about what counts as delivery, take the disputed term to [OM.P03](OM.P03-frame-the-agreed-result.md). A disputed fact about the assignment goes to [OM.P04](OM.P04-qualify-the-evidence.md). Give [OM.P16](OM.P16-select-a-method-and-prepare-the-next-step.md) the question, the recipient and their decision, established grounds and the particular unknown. For an optional check, name who can answer and when the answer can still change the decision. A late answer leaves the recipient to act on available grounds or agree a deferral. A mandatory check keeps its own rule. If it is already clear what to do, check admission in [OM.P07](OM.P07-prepare-and-admit-work-proportionately.md) when needed. Use [OM.P17](OM.P17-reconstruct-the-operating-arrangement.md) when the gap concerns where the work or waiting actually occurs.

<a id="OM.P02:plural-framing-and-boundary"></a>
## Unbundle mixed complaints, quarantine premature fixes and compare rival frames

**Split bundled complaints before diagnosing.** Keep one request note focused on one shared operating difficulty. If a sponsor complaint or epic bundles loosely connected troubles across different recipients and mechanisms—for example, customer invoice errors alongside internal build flakiness under “stabilize checkout”—split them into separate notes before sizing improvement or choosing a method. Group items together only when they share the affected result and constraining arrangement.

**Quarantine a leaked solution and use plural framing selectively.** When a request opens with a remedy (“add a mandatory pre-review gate,” “expand the intake checklist,” “assign another coordinator”), record the proposed remedy as a candidate option under quarantine while recovering one dated episode and the recipient's actual loss. If one thin formulation already settles the next step and no credible rival would change the decision, stop there rather than filling extra rows to complete a template. When the mechanism is contested, a solution leaked into the request, or shared capacity and team rules are affected, state `2–3` concise rival formulations that shift at least one decision-changing dimension—affected recipient, boundary, failure mechanism or admissible remedy family—and identify **one observable fact** from a recent episode that distinguishes them:

- **Upstream readiness gap:** work starts without a knowable acceptance condition, causing avoidable rework ([OM.M01](../models/OM.M01-incomplete-preparation-and-rework-load.md)) → inspect whether recent returned items lacked a criterion already available at start.
- **Mid-flight requirement or configuration drift:** specifications or shared environments changed after start, so an extra intake gate at start would have passed and prevented nothing ([OM.M10](../models/OM.M10-configuration-churn-and-revalidation-loops.md)) → compare change timestamps against work start times.
- **Clustered review windows without rework:** items wait unchanged for a scarce review slot rather than failing checks ([OM.P06](OM.P06-discriminate-the-operating-constraint.md)) → compare item readiness times with usable reviewer windows.

**Record material boundary exclusions (`outside for now ≠ irrelevant`).** State explicitly what the current step leaves outside scope as `deferred` rather than `rejected`, and mark uninspected conditions as `open` rather than `verified absent`, together with the condition that reopens the boundary. Deferring external supplier terms while testing an internal handoff rule keeps the local inquiry tractable without pretending supplier delays cannot force a later reopen.

<a id="OM.P02:software-search-entry-points"></a>
## Software search entry points

A **CI build failure** or broken developer tool can raise a work-request question: which operation failed, what evidence supports the repair, and what required behavior must remain? A concrete symptom and acceptance condition can suffice for a bounded repair. This pattern does not diagnose the build failure or supply tool-specific commands.

A **UI label change** can be a sufficient small request when the location, intended wording and meaning of the displayed value are clear. Check the consequential ambiguity; do not require a new business case for every copy edit. If the request is already adequate, use the known procedure or P16 for the unresolved method question.

An **integration contract** or **contract acceptance** disagreement calls for P02 when the expected behavior, governing version or receiving criterion is missing or contested. Recover the current contract and existing decisions before demanding a new specification. This route does not choose an API endpoint, retry policy or technical implementation from a search match.

These are conditional entry points. The [software search guide in G04](../overview/compose-patterns-through-receiving-results.md#OM.G04:software-search-entry-points) separates the observed situation from the operating question and the technical work that may still be needed.

<a id="OM.P02:constructed-example-introduce-automated-tests"></a>
## Constructed example: “introduce automated tests”

A request prescribes automated tests and lists a task owner, an estimate and a checklist. It supplies no account of the repeated checks, their consequences or who will use the resulting capability. Those fields do not establish the problem. Check which task the [task owner](../concepts/operations-concepts-and-distinctions.md#OM.G07:operating-roles-and-work) is responsible for and who will perform the proposed checks. Return the specific gap: which checking burden or quality risk is being addressed, what supports that account, and what decision the evidence should inform. Do not invent a measured bottleneck or reject automation in principle.

**Changed condition:** representative records and the service owner's account establish repeated manual checks, but their causes and the suitable intervention remain unresolved. The owner needs a choice between a small automation trial, better input preparation and retaining the current method. The request can be sufficient for comparison. A usable first product is an evidence-backed options note with burden, assumptions and limits; it need not already contain a proven implementation solution.

**Short path:** a known broken test-data generator prevents an agreed check, and the expected behavior and recipient are clear. The existing evidence can suffice for a bounded repair. Do not require an independent business case or a full research study merely because the work enables another result.

<a id="OM.P02:ground-characteristics-in-a-receiving-scenario"></a>
## Ground characteristics in a receiving scenario

When a request names an abstract product such as a platform or method, recover a concrete receiving scenario before listing its required characteristics. Identify who uses the product, the action they need to perform, the relevant condition and what makes the result usable. A developer platform can be operated by deployment engineers; a role must come from the actual use, not the product name.

In a constructed case, “improve the internal platform” has no selected use. The requester clarifies that an authorized operator must recover a deployment on a supported environment. Recover the required recovery outcome and applicable constraints before prescribing features or measures. A bounded investigation can establish which contribution is missing; it need not promise the engineering solution in advance.

If a current scenario already supplies those grounds, reuse it. Preserve related context outside the ticket description, including the parent request or an accepted specification. A short technical contribution can have a sufficient nearby receiving use even when the wider business consequence is not measured. [From Team Work to Recipient Use](../overview/from-team-work-to-recipient-use.md) supplies this orientation; [OM.P17](OM.P17-reconstruct-the-operating-arrangement.md) is available when the consequential connection itself remains open.

<a id="OM.P02:reconsider-work-that-already-continues"></a>
## Reconsider work that already continues

Qualification can ask whether to keep doing work, not only whether to start a new request. Recover the result it currently supplies, its recipient, and any assurance, readiness or recovery condition it protects. A recurring report with no remaining decision use differs from an incident reserve that was not called upon this month. Absence of a direct customer deliverable or recent use does not establish that supporting work is unnecessary.

When the grounds have changed, compare continuing, stopping, deferring, delegating and changing the method. Separate an unselected option from an accepted commitment and from work already performed. An option can be set aside without pretending it was admitted and aborted; changing accepted work requires the actual authority and any agreement governing that commitment. Existing local authority can suffice. Do not impose a new approval layer or infer cancellation permission from a request's age.

Return the concrete disposition with its grounds, affected recipients and promises, preserved results and useful findings, required transition or hand-back, remaining obligations and condition for reconsideration. Until the required change takes effect, the existing obligation remains. Retain what actually occurred and its costs; a useful negative research finding can justify stopping implementation without making the inquiry wasted work.

In a constructed example, the recipient confirms that a weekly report no longer informs a decision and no applicable control depends on it. If the report owner can stop it under current authority, the supported result is cessation with any necessary record preservation and notification route. If the same report supplies required evidence, that use must first be replaced or the obligation properly changed. Delegating it to another person does not remove its total burden. Use [OM.P16](OM.P16-select-a-method-and-prepare-the-next-step.md) to prepare the selected continuation or hand-back; compare consequential service and resource alternatives through [OM.P12](OM.P12-compare-service-and-fallback-options.md).

When a request changes, put the earlier question beside the proposed question and say why it changed. Identify findings that still apply and promises or recipients affected by the difference. The authorized decision maker can revise, transfer, defer or stop the earlier work within the terms that still bind it. Take a change to agreed criteria to [OM.P03](OM.P03-frame-the-agreed-result.md) and a change to a promise already made to [OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md). Record what continues to be owed until the change takes effect.

<a id="OM.P02:trade-offs-stopping-and-recheck"></a>
## Trade-offs, stopping and recheck

Clarification spends attention and delays work; premature commitment can spend much more on an irrelevant result. Scale the inquiry to the uncertainty, consequence and reversibility of the next decision. Stop when its formulation is sufficient. Keep an applicable emergency response available under its own rule; do not impose this review as a universal prerequisite for protection.

Reopen the affected part when the operating condition, recipient/use, obligation, evidence, proposed means or required outcome changes. A new material requirement after admission must be distinguished from a gap that was already present at admission. A grounded request can still be lower priority or infeasible in the present resource window.

<a id="OM.P02:grounds"></a>
## Checks and grounds

Representative boundary cases for this method distinguish substantive problem framing from template formatting, inquiry readiness from implementation readiness, and changed grounds that alter whether continuing work remains justified.

This AOM procedure uses the E.11.PUR distinctions between problem-frame fit and an actual problem, an expected and achieved result, current reusable grounds and repeated work, and recommendation and authorization. This does not claim to implement C.22.PFR or the complete FPF pattern-use protocol. E.11.PUR by Anatoly Levenchuk, FPF Library, was read in full through MCP FPF Tools at snapshot `20261119T222731Z-7829b2bb5a02c59d`, commit `d325a051ac7b2bb37cd870f90b4ed8b2d0426e58`; see the pinned source above and [licensing notice](https://github.com/ailev/FPF/blob/d325a051ac7b2bb37cd870f90b4ed8b2d0426e58/LICENSING.md). The examples are constructed.

Version 0.2.0 added the application above and links to related methods.

Version 0.3.0 adds the reconsideration of continuing work, preserved results and actual commitment-change authority.

Version 0.6.0 adds splitting bundled complaints and thin-stop discipline adapted from [FPF C.22.2](https://github.com/ailev/FPF/blob/4d41bbdc142b072a3c0d57bd3ada09f3f6e63333/FPF-Spec.md?plain=1#L66886-L67591) (sections 2.1–2.6), option-leakage quarantine and conditional plural formulations adapted from [PSDA.1](https://github.com/ailev/FPF/blob/4d41bbdc142b072a3c0d57bd3ada09f3f6e63333/DPFs/DECISION-DESIGN-PRINCIPLES-FRAMEWORK.md?plain=1#L462-L652) (sections 1, 4.3, 5.3, 6 and 7), and material boundary exclusions adapted from [PSDA.2](https://github.com/ailev/FPF/blob/4d41bbdc142b072a3c0d57bd3ada09f3f6e63333/DPFs/DECISION-DESIGN-PRINCIPLES-FRAMEWORK.md?plain=1#L653-L868) (sections 4.3–4.4), by Anatoly Levenchuk, read in full through MCP FPF Tools at snapshot `20261207T222132Z-c6d2a9dfbe943b07`, commit `4d41bbdc142b072a3c0d57bd3ada09f3f6e63333` ([licensing notice](https://github.com/ailev/FPF/blob/4d41bbdc142b072a3c0d57bd3ada09f3f6e63333/LICENSING.md)).

<a id="OM.P02:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
