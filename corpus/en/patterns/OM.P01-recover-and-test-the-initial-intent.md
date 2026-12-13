---
id: OM.P01
kind: pattern
title: Recover and Test the Initial Intent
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
intended_use: Establish what a request or a person's own initiative is meant to achieve when plausible readings would lead to different work.
applicability:
  - An artifact or action has been named, but people could use it to answer materially different questions.
  - A proposed solution, a later clarification or a result already produced may have changed which question the performer is answering.
source_refs:
  - id: FPF-B5PI-0ddb71c
    url: https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L53032-L53267
    description: Start from an episode of work and test a consequential question against the recipient's use.
  - id: FPF-C39QR-0ddb71c
    url: https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L88133-L88379
    description: Recover the initiating question independently of the proposed answer and return the result to it.
  - id: FPF-E170-0ddb71c
    url: https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/FPF-Spec.md?plain=1#L114295-L114860
    description: Select a way of describing the subject by the reader's question and the distinctions that can change the answer.
receiving_result: The initiator and the performer can use a confirmed purpose for the time it applies or identify the plausible readings still open and what each would change in the recipient's decision.
relations:
  - type: continues_with
    target: OM.P02
    note: Establish the contribution needed from the performer once the different purposes and their consequences are visible.
    condition: The performer's contribution remains open under a confirmed purpose or under explicitly identified alternative purposes.
    result: The confirmed purpose and the time it applies, or the working hypotheses and the decision each would change, with the initiator's response when available.
    reuse_or_stop: Use the existing assignment when it settles the contribution. While the purpose is open, a common authorized step can proceed and work that depends on the choice waits.
  - type: continues_with
    target: OM.P03
    note: Agree what the recipient will receive when recovering the purpose changes the expected result.
    condition: The contribution is known and the terms of the result still need agreement.
    result: The purpose, known assignment and the difference the recipient must be able to recognize in the result.
    reuse_or_stop: Use the current agreement directly when it already covers that use.
---

# OM.P01 — Recover and Test the Initial Intent

<a id="OM.P01:use"></a>
## What will the recipient use this for?

A request for slides, a corrected record or a new check can name the work long before anyone says what decision it should serve. Return to the occasion that prompted it. The same method works when you initiated the work yourself. If the original request and its applicable clarifications already settle the purpose, use that answer.

This is the first question in *From Intent to an Agreed Result*. Start at whichever question is open. An identified purpose can lead straight to [Ground and Qualify a Work Request](OM.P02-ground-and-qualify-a-work-request.md). When the contribution is also clear, [Frame the Agreed Result](OM.P03-frame-the-agreed-result.md) helps settle what the parties will accept.

<a id="OM.P01:procedure"></a>
## How to test a reading of the request

1. Read the original words in context. Identify who raised the matter, what occasion prompted it and who would use the result. A draft answer, an example and the requested format can all help locate the question. State separately what the recipient still needs to decide or accomplish.
2. Follow one concrete episode into its next use. For each plausible purpose, ask what the recipient would need to distinguish, what would count as an adequate answer, and what they might do differently. Keep a reading only if it has grounds in the request or the work. A job title alone supplies little evidence of someone's purpose.
3. Choose a fact or consequence on which the readings part company. Start with the material already available. If it settles the question, identify the passage and when it applied. Otherwise put the consequential difference to the initiator. For your own initiative, use the same comparison to decide which purpose you are pursuing.
4. Preserve the time of the answer. The initiator can confirm what an earlier request meant by referring back to it, revise it, or state the purpose now. A decision today may settle what to do next while leaving the earlier purpose unknown. Until a source or a response settles the matter, identify your readings as hypotheses.

<a id="OM.P01:example"></a>
## What does Friday's committee need to decide?

**Constructed example.** A product lead asks an analyst for slides about the success of a pilot in the first branch, for Friday's committee. The branch met its service target with daily manual support. The analyst tests two readings against that same fact.

| Possible committee decision | What the slides would have to show |
| --- | --- |
| Accept the completed pilot phase | Which obligations were met in the first branch, what the support cost and which items remain open. |
| Decide whether to open a second branch | Whether the second branch can provide the support the result depended on. A recommendation to defer could answer this question. |

The analyst asks, “If the second branch cannot staff that support, what does the committee need from us on Friday?” If the lead answers, “We are deciding about the second branch,” the analyst can use that as the current purpose. Whether to investigate staffing or assemble existing findings is still a question about the assignment. If Friday's agenda already states the decision unambiguously, the analyst can use it without another exchange.

<a id="OM.P01:handoff"></a>
## What can proceed while the purpose is open?

Pass on the confirmed purpose and its time, or each plausible reading with its consequence. Attribute a response to the initiator only if one was received. Where the performer's contribution remains open, qualify it conditionally for each reading. Work that depends on choosing between them waits. A step already authorized and useful under both can proceed.

For example, “do what was agreed for the two registers” could refer to delivering a discrepancy list or correcting both registers. If checking the signed revision is already permitted, read it now. A signed list-only agreement settles that obligation. A later, authorized agreement to correct both registers changes what is owed. Check permission for each write before changing a record.

<a id="OM.P01:attribution"></a>
## Sources

This AOM method applies B.5.PI to the occasion for inquiry, C.39.QR to recovery of the initiating question, and E.17.0 §4.8 to the choice of distinctions that matter to the recipient. The method and examples adapt those contributions to an operating request. All three FPF texts are by Anatoly Levenchuk and were read at snapshot `20261211T112923Z-5ea3f67b9a23991b`. [FPF licensing notice](https://github.com/ailev/FPF/blob/0ddb71c2e35f03633dfeccb6be32635bbc7c81ad/LICENSING.md)
