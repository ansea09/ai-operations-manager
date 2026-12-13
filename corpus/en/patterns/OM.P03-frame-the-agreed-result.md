---
id: OM.P03
kind: pattern
title: Frame the Agreed Result
version: 0.2.1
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
intended_use: Agree what the recipient must receive, which criteria apply to the offered version and who can judge it under the agreement.
applicability:
  - The purpose and contribution are understood, but two parties could deliver or accept different results under the same request.
  - A version has been offered and the reviewer needs to recover its agreed criteria or the basis of the accepting party's authority.
source_refs:
  - id: AOM-PUBLIC-CORPUS
    description: AOM distinguishes the intended use, the requested contribution, the agreed result and the later acceptance decision. The examples are constructed.
  - id: FPF-A2.3-0ddb71c
    url: https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L5828-L6383
    description: Anatoly Levenchuk, FPF A.2.3. Specify the promised work, a required state at the agreed time, or both. Define the unit and criteria before assessing delivery.
receiving_result: The performer and the recipient can identify the agreed work or result, the criteria for its version, who can accept it and which proposed or open condition could still change the work.
relations:
  - type: uses_model
    target: OM.M04
    note: Check what falls outside the current plan but inside the promised result.
  - type: continues_with
    target: OM.P01
    note: Recover the intended use when two possible goals require different deliverables.
    condition: The same words could serve two different decisions and the initiating request leaves the goal unsettled.
    result: The original request, the two possible goals and what each would change for the recipient.
    reuse_or_stop: Reuse a dated confirmation that settles the relevant goal. Work contingent on a choice of goal waits for that choice.
  - type: continues_with
    target: OM.P11
    note: Judge an offered version against the conditions agreed for it.
    condition: A particular version is ready for an acceptance decision.
    result: The identified version and scope, agreed criteria, rule for full or partial acceptance and authority at the time the rule specifies.
    reuse_or_stop: Reuse an applicable recorded decision. If all the performer needs now is the agreement, the handoff ends here.
  - type: continues_with
    target: OM.P04
    note: "Establish whether the available records satisfy the agreed condition."
    condition: "A factual uncertainty about the candidate or its coverage affects the terms the parties can use."
    result: "The recipient, criterion, object, version and relevant population or period."
    reuse_or_stop: "Reuse one applicable record if it answers the whole question."
---

# OM.P03 — Frame the Agreed Result

Before committing the work, agree on what the recipient must receive and how they can tell it meets the request. Mark what the parties have agreed, what someone has proposed and what remains open. A proposed check becomes a condition of acceptance when the applicable agreement makes it one.

<a id="OM.P03:receiving-rule"></a>
## What counts as done?

Name the recipient, the decision or obligation they face, and the last useful time for the result. Establish whether the agreement calls for specified work, a state that must hold at an agreed time, or both. A technician may be asked to inspect a register, ensure that an address is correct by noon, or make and verify a particular correction. A current record of a correct address could settle the second obligation. The third also requires evidence of the specified work.

Use the existing request, rule or contract when it settles the question. Cite its applicable version and clause. If two readings imply different **goals**, return to the initiating request in [OM.P01](OM.P01-recover-and-test-the-initial-intent.md). Go to [OM.P02](OM.P02-ground-and-qualify-a-work-request.md) if the performer's contribution still needs to be settled. When the goal and contribution are known, the parties can start here.

<a id="OM.P03:procedure"></a>
## How to describe the result before work starts

1. Identify the work product or required state, its recipient and its unit of delivery. Say which version, batch, people, sites, time window and exceptions the agreement covers. A technical contribution may end at an agreed interface. Include a wider business effect only when the party responsible for the result undertakes that obligation. A performer who delivers the interface may have no control over its later use.
2. Specify the event due by the agreed time. Preparation, submission, access, transfer of responsibility and acceptance can occur at different times. For each mandatory criterion, identify an observation that could settle it for the offered version and population. If several criteria must all hold, say so. If either of two checks suffices, name that alternative. Use [OM.M04](../models/OM.M04-missing-scope-and-false-forecast-confidence.md) if the plan omits part of the promise.
3. Find the rule or agreement that gives a person, role or service authority to decide. Record when the rule requires the appointment to be valid and whether the decision can cover part of a delivery. Identify who owns any outstanding part. A reviewer's technical opinion can supply evidence for the decision.
4. Compare the proposed wording with the agreement in force. Ask the authorized parties to settle differences that change what will be made, checked or promised. For a change of criteria, state which version first comes under the new terms. Until then, use the terms that apply to the version at issue.
5. If parties return with a version already offered, recover its terms and the accepting party's authority at the time specified by the rule. For a dispute about the record establishing either fact, use [OM.P04](OM.P04-qualify-the-evidence.md). Return the clarified conditions to [OM.P11](OM.P11-verify-acceptance-and-closure.md) for the decision on that version.

<a id="OM.P03:example"></a>
## A receiving agreement for a shift

**Constructed example.** A warehouse supervisor asks for a pick list before the evening shift. The order covers released orders at two depots. The performer preparing the lists proposes a single spreadsheet. Each shift lead can open only their own depot's file.

| Part of the agreement | What the parties can settle |
| --- | --- |
| Recipient and use | Both shift leads allocate picking work at 17:00 local depot time. |
| Scope and delivery | Two lists identified by date, depot and revision, covering orders released by 16:30 at the corresponding depot. |
| Proposed checks | Reconcile order IDs against the release records at the cut-off and have each lead open the matching revision. The cut-off and checks are proposals until agreed. |
| Authority and partial acceptance | The shift agreement assigns acceptance to the supervisor on duty at the decision time. Check whether the agreement permits separate acceptance by depot. |

The supervisor requested the lists and the shift leads are the recipients. The duty rule determines who can accept them. If the agreement requires both lists, one usable list leaves part of the obligation open. If it permits separate acceptance, record the decision and any outstanding work for each depot. Suppose revision 4 was delivered under criterion K1 yesterday and a new supervisor is on duty for today's decision. The new supervisor can judge revision 4 under K1. A proposed criterion K2 needs its own agreement and effective version.

**Constructed investigation.** A committee must decide whether a second branch can support a pilot. It commissions an assessment by Friday covering both shifts and agrees to accept a finding that night-shift capacity is still unknown if the report identifies the missing observation and who could obtain it. The analyst can deliver that finding with the day-shift assessment. If the agreement instead requires an observed night trial, the report alone leaves that obligation open. Accepting an assessment and authorizing a pilot are separate decisions.

<a id="OM.P03:handoff"></a>
## What can the performer use now?

Give the performer, recipient and anyone responsible for acceptance the result description and its agreed, proposed and open conditions. Identify who or what can settle any open choice that changes the next step. If the way to produce the result remains open, give the agreed scope and useful time to [OM.P16](OM.P16-select-a-method-and-prepare-the-next-step.md). When a version and its evidence are ready, the decision maker authorized to accept it can use [OM.P11](OM.P11-verify-acceptance-and-closure.md).

The distinction between promised work, a required state and the later evaluation draws on Anatoly Levenchuk's *FPF Library*, A.2.3. The agreement procedure and examples are AOM applications. [FPF A.2.3](https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L5828-L6383) · [Source licensing](https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/LICENSING.md)
