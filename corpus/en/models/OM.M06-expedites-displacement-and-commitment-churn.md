---
id: OM.M06
kind: model
title: Expedites, Displacement and Commitment Churn
version: 0.1.0
language: en
updated: 2026-12-02
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - commitments-forecasting
  - flow-capacity
  - service-portfolio
intended_use: Trace whether advancing one urgent job consumed a committed window, how the displaced work recovered, and which promise or priority decision remains due.
applicability:
  - After urgent jobs move forward, other customers lose slots or promises change repeatedly.
  - A planner must distinguish genuine displacement from an unused qualified reserve, independent disruptions or a change in urgency labels.
source_refs:
  - id: FPF-OPERATING-DIAGNOSIS-9d38fbf
relations:
  - type: explains
    target: OM.P10
    note: The original and revised sequences show who gains a slot and which service or protection pays for it.
  - type: explains
    target: OM.P09
    note: A missed recovery window can change a forecast and leave a separate commitment decision with the person who can make it.
  - type: shows_boundary
    target: OM.M03
    note: A shared resource is a candidate for displacement. The event sequence and recovery options establish the consequence.
---

# OM.M06 — Expedites, Displacement and Commitment Churn

A dispatcher moves an urgent order forward. The order it displaced then approaches its own deadline, and someone asks to expedite that one too. This cycle is possible when the jobs need the same qualified window, ordinary work was already promised and the next available window is too late. To explain repeated emergencies, find the particular order that lost its place and what happened to its promise. The count of red flags alone leaves that question open.

<a id="OM.M06:trace-the-change"></a>
## Which order changed position and with what consequence?

Reconstruct the sequence available when the priority decision was made. Identify the dated agreement, the consequence of waiting, who could admit the urgent response, the qualified resource, and the slot reserved for each affected order. Then record the actual priority change, resource occupation, any interruption or new setup, the earliest feasible recovery slot and the receiving event. A revised internal forecast can warn of a shortfall. Changing an external promise also requires the applicable agreement and authority.

| Candidate explanation | What would distinguish it |
| --- | --- |
| One expedite generated another urgent request | The earlier decision took an identified slot. The displaced job had no timely recovery and was subsequently escalated for that loss. Trace the events in this order. |
| A common disruption independently endangered both promises | The original schedule was already infeasible, or an independent breakdown or late input would have removed the disputed window. Recover when each condition became knowable. |
| The urgent work fitted genuine reserve | The window was qualified for the task, free of competing commitments and available under its protection rule. Check the remaining protection and actual recovery. |
| The label or reporting rule changed | Case-level commitments, resource use and receipt stayed the same as more cases acquired an urgent label. Reconcile counts, workload and the affected population separately. |

An authorized protective response may already be required. Carry it out under that rule while the planner reconstructs displacement and the authorized owner revisits any affected promise. Avoid attributing intent to the person who raised the alarm.

<a id="OM.M06:worked-sequence"></a>
## The same urgent job with and without displacement

**Constructed example.** An agreed order A needs 30 minutes of qualified processing and immediate receipt by noon. It holds 11:00–11:30. An urgent order U requires the same half-hour and is authorized for immediate handling. There is one qualified position and the next ordinary slot begins at 13:00. If U takes the booked slot, A can finish at 13:30 on this plan, 90 minutes beyond its promise. This calculation shows the consequence of the proposed sequence. The service record must still establish what actually happened, whether a feasible alternative was used and whether A was later escalated.

Change one condition. An additional eligible position is free at 11:00 for U under the reserve rule, with required protection still covered. U and A can both complete at 11:30. There is no displacement of A in this arrangement. The planner can record reserve use and review its replenishment where needed. A nominally free position that lacks the required qualification cannot supply this alternative.

<a id="OM.M06:choose-response"></a>
## Which decision follows from the explanation?

For today’s service, return both sequences with the named job, lost or retained slot, earliest supported receipt, remaining protection and decision owner where known. Compare a genuine reserve, a different capable route, a changed sequence with explicit recovery, or retaining ordinary priority if the urgency rule permits. Verify the consequential inputs and transfer costs. Do not silently cancel a service commitment.

For repeated priority changes, compare similar periods or cohorts on urgent demand, reasons for admission, displaced orders, recoveries and actual on-time receipt. Include still-open orders and any protected work pushed outside the comparison. A subsequent improvement might follow lower demand or different provision. To estimate the effect of a new admission rule, specify the alternative rule, population, period and shared resources that could affect both groups. If an existing record already settles the next decision, use it. If the earlier schedule or actual displacement cannot be recovered, give a conditional plan and identify the missing observation. [Decide what can wait when urgent work comes in](../patterns/OM.P10-admit-an-expedite-and-account-for-displacement.md) · [Reconcile Scope, Forecast and Promise](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md) · [Test a Practice Change](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md)

The schedules are AOM constructions. [Operating diagnosis and causal-use sources](../../bibliography.md#OM.G08:FPF-OPERATING-DIAGNOSIS-9d38fbf)
