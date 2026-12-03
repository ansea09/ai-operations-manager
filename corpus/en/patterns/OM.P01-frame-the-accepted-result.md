---
id: OM.P01
kind: pattern
title: Frame the Accepted Result
version: 0.1.0
language: en
updated: 2026-12-03
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - work-requests
  - handoffs-acceptance
intended_use: Agree what the recipient must receive and how the parties will recognize completion before committing work.
applicability:
  - The purpose is understood, but different interpretations of the output, scope or receiving rule would change the work.
source_refs:
  - id: AOM-PUBLIC-CORPUS
    description: P13 grounds the purpose, P14 supports method choice and P12 distinguishes taking responsibility from accepting a result. The result description and warehouse example are AOM constructions.
receiving_result: The maker and recipient get a short result description with agreed conditions, proposed checks, the accepting authority and the one open choice most likely to change the work.
relations:
  - type: uses_model
    target: OM.M04
    note: Check what falls outside the current plan but inside the promised result.
  - type: continues_with
    target: OM.P13
    note: Resolve a disputed purpose before specifying a costly deliverable.
    condition: Different accounts of the need imply different receiving conditions.
    result: The competing descriptions of the result and the intended use that would distinguish them.
    reuse_or_stop: Use the existing agreement if it already settles the purpose.
  - type: continues_with
    target: OM.P08
    note: Revisit the receiving conditions when a candidate is ready.
    condition: A version has been delivered or offered for acceptance and a closure decision is due.
    result: The result, scope, mandatory criteria and accepting authority identified here.
    reuse_or_stop: Reuse a matching disposition if the authorized decision is already recorded.
---

# OM.P01 — Frame the Accepted Result

Before people commit work, give the maker and recipient the same short description of what would count as delivery and acceptance. The description can guide work before a candidate version exists. Mark each condition as agreed, proposed or open.

<a id="OM.P01:receiving-rule"></a>
## What counts as done?

Identify the recipient, the version or scope they need and the last useful time to receive it. Find the applicable agreement and who can accept the result. Agree on acceptance criteria before work starts. For each required condition, propose an observable check. Mark any condition that still needs agreement.

Use this method when two people could deliver different things and both claim to have satisfied the request. If an existing request, rule or contract already answers the question, cite the relevant part and reuse it. Investigation can itself be the agreed work. Its product may be an account of what remains unknown and what would settle it.

<a id="OM.P01:procedure"></a>
## How to describe the result before work starts

1. Ask what the recipient will do with the result or which obligation it fulfils. If that is disputed, use [OM.P13](OM.P13-ground-and-qualify-a-work-request.md) to ground the request. A technical contribution can end at an agreed interface. Establish the next use without requiring its maker to promise the whole business effect.
2. Name the work product and how to identify the candidate version, configuration or batch. List the people, sites, items and exceptions in scope. Identify any exclusions that would change a promise.
3. Separate preparation, submission, access, taking responsibility for the next step and acceptance of the result. State which event must occur by which time. Identify the person, service or standing rule authorized to decide, and any permitted partial acceptance.
4. For each mandatory criterion, name the observation or record that would establish it and what population it must cover. Link the necessary work and dependencies to those checks. Use [OM.M04](../models/OM.M04-missing-scope-and-false-forecast-confidence.md) if the plan covers less than the promise.
5. Put the proposed wording beside the current agreement. Ask the authorized parties to settle only differences that would change what is made, checked or promised. Until then retain the agreement in force and flag the unresolved choice.

<a id="OM.P01:example"></a>
## A receiving agreement for a shift

**Constructed example.** A warehouse supervisor asks for a pick list before the evening shift. The agreed rule covers released orders at two depots. The maker suggests a single spreadsheet. The supervisor explains that each shift lead can open only their own depot’s file.

| Part of the proposed agreement | Filled entry |
| --- | --- |
| Recipient and use | Both shift leads allocate picking work at 17:00 local depot time. |
| Work product and scope | Two depot lists identified by date and revision, covering orders released by 16:30 at that depot. |
| Checks | Reconcile order IDs against the release record at the cut-off. Each lead opens the matching revision before allocation. |
| Authority and unresolved point | The supervisor can accept both lists. Ask whether one depot may proceed if the other list is late. |

The cut-off and checks are proposals until agreed. If an existing rule permits separate acceptance, retain each depot’s decision. If the agreement requires both, one usable list leaves the overall obligation open. Choosing a spreadsheet alone would settle neither question.

<a id="OM.P01:handoff"></a>
## What can the maker use now?

The maker and recipient get a short result description with agreed conditions, proposed checks, the accepting authority and the one open choice most likely to change the work. Fill it from the facts already available. Name who or what can settle an open condition and how either answer would change the next step.

Stop once the agreement is sufficient for the next decision. Use [OM.P14](OM.P14-select-a-method-and-prepare-the-next-step.md) if the means of producing the result remain open. Use [OM.P08](OM.P08-verify-acceptance-and-closure.md) once a particular version and evidence exist. A proposed check is still future work.
