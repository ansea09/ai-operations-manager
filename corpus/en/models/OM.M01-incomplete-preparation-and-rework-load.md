---
id: OM.M01
kind: model
title: Incomplete Preparation and Rework Load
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
  - flow-capacity
intended_use: Explain how a missing decision at the start of a job can consume a later review or production slot.
applicability:
  - Work returns for correction and someone proposes more preparation or review before every start.
source_refs:
  - id: AOM-PUBLIC-CORPUS
    description: P02 distinguishes the purpose of a request from the proposed solution. P07 and P16 distinguish readiness from method choice. The causal account and label example are AOM constructions.
relations:
  - type: explains
    target: OM.P07
    note: A specific preventable return sets a limit on what an extra admission check might save.
  - type: explains
    target: OM.P02
    note: The recipient’s intended use may have been available when the team chose what to make.
  - type: shows_boundary
    target: OM.M02
    note: A job can wait for a qualified slot even when the original requirements were clear.
---

# OM.M01 — Incomplete Preparation and Rework Load

A team starts with an unresolved choice. Later a reviewer discovers that the version produced cannot serve its recipient. Correcting the work and repeating a check can consume a slot promised to another job. The explanation depends on two links. Could the team reasonably have settled the choice earlier? Did the correction use time that mattered to another result?

<a id="OM.M01:return"></a>
## Why did this job come back for rework?

Start with one return. Put the request and the version available at the start beside the rejected version, the reason for return and the earliest dated source of the missing condition. Ask the recipient what they needed to do. Ask the performer whether the proposed method could produce that result with the inputs and skills available then.

| Possible explanation | Fact to look for | What it changes |
| --- | --- | --- |
| The purpose or a known condition was missed | An earlier agreement or example would have ruled out the delivered version. | Try one question or sample before committing the costly step. |
| The purpose was clear but the method lacked an input or capability | The team knew the requirement and could not produce or check it with the means available. | Change the method, supply the missing input or defer that step. |
| The requirement changed, or a planned experiment answered an open question | The new condition arose after the start, or the work was commissioned to learn the answer. | Account for the new scope or the cost of learning. Earlier review may have saved nothing. |
| The result waited without any correction | The same version passed when a reviewer, tool or test environment became available. | Investigate availability if the delay still matters. |

<a id="OM.M01:load"></a>
## Which work lost time?

Separate correction and repeat checking from elapsed waiting. Find the qualified person or machine, the time used, the booking affected and the next feasible slot. If the extra work fitted spare capacity, report the extra effort. A downstream delay needs evidence of a lost window and inadequate time to recover.

**Constructed example.** A print shop remakes labels after its customer finds that the barcode cannot be read on curved bottles. A dated order already specified the bottle. The remake took 40 minutes on the only available press and the booking log shows that another order started later. Whether that order missed dispatch is still open. A curved-surface sample before printing might have avoided the remake. If the customer changed from flat boxes to bottles after approving the proof, the same remake is weak evidence for adding a mandatory sample to every order.

<a id="OM.M01:decision"></a>
## What should change before the next start?

Give the work owner the two versions, the first knowable condition, the extra effort by role and any displaced booking. Mark an uncertain cause and name the record that would settle it. Compare likely avoided returns with the cost of preparing and reviewing every affected job, including delay to simple jobs. Start with a limited check for the exposed class of work.

Use [OM.P02](../patterns/OM.P02-ground-and-qualify-a-work-request.md) if the purpose is still unclear, [OM.P16](../patterns/OM.P16-select-a-method-and-prepare-the-next-step.md) if the method cannot meet it, or [OM.P07](../patterns/OM.P07-prepare-and-admit-work-proportionately.md) if one missing input changes whether work can start. If new scope explains the return and no admission decision remains, update that job and stop. A single return cannot establish the cause of a whole queue.
