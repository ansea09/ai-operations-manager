---
id: OM.P05
kind: pattern
title: Support the Claim
version: 0.1.1
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - work-requests
  - handoffs-acceptance
  - service-portfolio
intended_use: Compose and test the reasoning that a recipient needs in order to rely on a conclusion.
applicability:
  - Established facts need an inferential step before they can answer the recipient's question.
  - A recipient needs to know how an assumption, a contrary case or a changed premise affects a conclusion already in use.
source_refs:
  - id: FPF-B5WN-4-6-0ddb71c
    url: https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L49097-L49106
    description: B.5.WN section 4.6 supplies the composition of an argument for a recipient, the test against contrary material and the return of changed premises to dependent reasoning.
receiving_result: The recipient can follow the argument from its premises to its conclusion, identify the assumptions and limits, and see what a contrary case would change in the decision.
relations:
  - type: continues_with
    target: OM.P02
    note: Return to the request when the argument establishes that the same wording supports different assignments.
    condition: The requester still needs to choose the performer's contribution.
    result: The claim, its grounds and the distinct consequence of each possible assignment.
    reuse_or_stop: If the assignment is clear, deliver the argument directly to the person who needs it.
  - type: continues_with
    target: OM.P04
    note: A reviewer can open the short objection procedure directly from a completed claim.
    condition: A reviewer disputes a particular part of an existing claim and the answer could change a recipient's decision.
    result: The claim version, disputed premise or step, the objection and its consequence for the decision.
    reuse_or_stop: Use an applicable earlier finding. The decision maker who commissioned the opinion can receive it directly.
  - type: continues_with
    target: OM.P12
    note: Compare service options using what the argument establishes about admissibility or feasibility.
    condition: The conclusion removes a service option or makes its feasibility or admissibility conditional, and a choice remains.
    result: The argument, its assumptions, its scope and the affected options.
    reuse_or_stop: Deliver the conclusion directly to the decision maker if no comparison remains.
  - type: continues_with
    target: OM.P11
    note: Present the reasoning with the version on which an acceptance decision is due.
    condition: The proof itself is an agreed deliverable or the applicable acceptance criterion requires it.
    result: The offered version, the argument, its assumptions and the boundary of its conclusion.
    reuse_or_stop: The person authorized to accept the proof applies the agreed criterion. An ordinary working conclusion can go straight to its recipient.
---

# OM.P05 — Support the Claim

<a id="OM.P05:use"></a>
## What would the recipient have to take on trust?

A source may establish exactly what was recorded. An author who concludes that a service can cover another group, or that a cheaper check will give the same answer, owes the recipient the step from those facts to that conclusion. Use this method whenever that step matters. Begin with premises that are already established. If one applicable record directly answers the question, deliver that answer with its scope. Use [Qualify the Evidence](OM.P04-qualify-the-evidence.md) when what the record establishes is itself disputed.

<a id="OM.P05:procedure"></a>
## Build the argument around the decision

1. Recover the question before selecting notes or examples. Who will use the conclusion, for which decision, about which operation, version, people or time? Phrase the claim so the recipient knows what action it supports and where it applies.
2. Set out the premises. Identify which are established and where the recipient can check them. State assumptions whose failure could change the answer. When the claim concerns a whole service, include the contributions and common conditions on which the conclusion depends.
3. Explain why the premises lead to the claim. Give the steps in the order a reader can check them. Look for a case in which the premises hold and the conclusion fails. If two possible histories fit all the records but lead to different answers, identify the observation or argument that distinguishes them. An example can illustrate the steps. Extending the result to other cases requires grounds that cover those cases.
4. Return the strongest conclusion the grounds support. If a premise is missing, give the conditional or narrower answer and identify what would settle the open part. If a counterexample defeats a step, correct or withdraw the conclusion that used it. Tell the people relying on that conclusion what changed. Conclusions that relied on different premises may still stand.

<a id="OM.P05:example"></a>
## Can each department send only its three oldest cases?

**Constructed example.** A service manager needs the three oldest open cases across all departments. The departments use the same snapshot and order by arrival time, then by unique case number to break ties. Every open case belongs to exactly one department.

The analyst proposes taking the first three cases from each department, or all its cases if it has fewer. Merge those lists under the same order and keep the first three. Every case omitted from a local list has at least three cases before it in its own department. All three also precede it in the service-wide order. Therefore no omitted case can take a place in the service-wide first three.

Consider a cheaper offer of two per department. In one snapshot, the first four cases in service-wide order are 001, 002, 003 and 004. The first three belong to one department and 004 to another. The cheaper lists would produce 001, 002 and 004. This single counterexample defeats a guarantee for two per department. The argument for three still holds under its stated premises. If departments exported at different times, the reasoning would establish no common-snapshot ranking until the snapshots were reconciled.

<a id="OM.P05:handoff"></a>
## Who needs the conclusion?

For a working decision, deliver the conclusion, premises, assumptions and their implications to the decision maker. If the argument changes which service options remain feasible or admissible, take those consequences into [Compare Service and Fallback Options](OM.P12-compare-service-and-fallback-options.md). If the proof itself was promised or an acceptance criterion requires it, present its particular version to the person authorized to accept it in [Verify Acceptance and Closure](OM.P11-verify-acceptance-and-closure.md).

An argument can also reveal a choice in the assignment. Suppose an operator followed a routing rule that sends a request to Sales and only Service can execute it. The rule was followed and the request still needed forwarding. The requester can now decide whether to commission a compliance check, an examination of the routing rule, or both. Pass that distinction to [Ground and Qualify a Work Request](OM.P02-ground-and-qualify-a-work-request.md) if the contribution is still open.

A reviewer can start with a claim written by someone else. For a material objection, identify the version, the disputed premise or inferential step, and what would change for the recipient. Open the [short objection procedure](OM.P04-qualify-the-evidence.md#OM.P04:objection-short) with that information. For example, a rollout record establishes that export is enabled for pilot accounts. An account outside the pilot where export is disabled refutes a claim of coverage for all accounts. The author can retain the pilot finding, withdraw the wider claim and return the disposition to the decision maker who requested it.

<a id="OM.P05:attribution"></a>
## Source

This AOM method adapts the composition and checking of an argument for a recipient from FPF B.5.WN §4.6 by Anatoly Levenchuk. The queue proof and the operating handoffs are constructed applications. The section was read at snapshot `20261211T112923Z-5ea3f67b9a23991b`. [B.5.WN §4.6](https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L49097-L49106) · [FPF licensing notice](https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/LICENSING.md)
