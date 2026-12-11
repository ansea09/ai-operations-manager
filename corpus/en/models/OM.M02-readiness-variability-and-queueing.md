---
id: OM.M02
kind: model
title: Readiness, Variability and Queueing
version: 0.1.0
language: en
updated: 2026-12-02
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - flow-capacity
  - commitments-forecasting
intended_use: Explain why orders can wait while people are busy and identify which change could move the result the recipient needs.
applicability:
  - A delivery is late or a queue is growing, and changing capacity, preparation, release or acceptance would have different consequences.
  - A local change appears to shorten waiting, and the recipient needs to know where the elapsed time went.
source_refs:
  - id: FPF-OPERATING-DIAGNOSIS-9d38fbf
  - id: factory-physics-2008
  - id: Pound-Bell-Spearman-2014
relations:
  - type: explains
    target: OM.P06
    note: Readiness and resource windows identify observations that can distinguish explanations of a lost result.
  - type: explains
    target: OM.P08
    note: A release change affects waiting differently depending on eligible supply, shared capacity and later acceptance.
  - type: shows_boundary
    target: OM.M05
    note: Late recording can change the apparent wait after the recipient has already received the result.
---

# OM.M02 — Readiness, Variability and Queueing

Orders are late, the queue is growing and the team reports being busy. Before changing staffing or releasing fewer orders, identify the result the customer was due to receive, the promised time and how much work was ready for the operation during a usable window. A team can be busy throughout a shift while a particular order lacks the input it needs. Conversely, every input can be ready while the only qualified person or machine is occupied.

<a id="OM.M02:where-time-went"></a>
## Where did the order spend its time?

Start with one delayed order and a comparable on-time order when available. Start the clock when the customer first requested the result, including any wait before the team took the order. Record the promise, arrival, time the last required input became usable, each qualified window, actual start and finish, return visits, and receipt under the agreed terms. Include still-open orders when describing a group. If a timestamp is missing, name the event and its possible source. A gap in the log leaves the event open.

| Possible explanation | Observation that would distinguish it | Decision it could change |
| --- | --- | --- |
| Eligible work exceeded qualified capacity during the relevant window | Ready work waited throughout occupied windows. Compare the remaining work, including repeat visits, with actual qualified time. | Protect a window, change release or compare added provision and its cost. |
| Work entered the queue before it could be served | A required part, configuration, approval or companion input arrived after an otherwise usable window. | Prepare that input earlier or change the appointment. |
| Bursts or batching created a temporary queue | Compare arrival and eligible times within the period with release, transfer and service windows. Averages can hide a burst just after a cutoff. | Change the timing of release or transfer where another feasible window exists. |
| Rework used windows that appeared available for new orders | Link each return to its original unit and the time it occupied. Distinguish a required second operation. | Compare preventing avoidable returns with providing capacity for the required visits. |
| The result waited downstream, or the record was posted late | Compare completion, actual receipt and posting. Trace the receiving step if the first two events differ. | Change the receiving arrangement or correct the account, depending on which event was late. |

Several conditions can operate in the same order. Check which one affected the decision window. An aggregate queue length cannot allocate the lost time among them.

<a id="OM.M02:worked-windows"></a>
## Two orders with the same reported delay

**Constructed example.** Two comparable orders are due for acceptance at noon on different days. Each requires one valid 30-minute check. A qualified checker has a 10:00–10:30 window on both days. The next available check is at 13:00. The receiving step can accept the order immediately after the check.

On the first day the order is ready at 09:45. Another committed order occupies the whole morning window. Moving that order or adding a qualified window could make the noon promise feasible. Establish what would then happen to the other order before changing its slot. On the second day the morning window is free, but the required input arrives at 12:20. Another checker at 10:00 cannot use it. Compare an earlier input with a genuinely usable later window or a revised promise. A late internal posting calls for a different response again if dated evidence shows that the customer actually received the order on time.

<a id="OM.M02:quantities"></a>
## When would a calculation help?

For a stable single station with one server, approximately independent interarrival and effective processing times, and first-come service, the VUT approximation relates mean queue waiting time to variability, utilization and mean effective processing time. In common notation, mean waiting time is approximately **[(cₐ² + cₑ²)/2] × [u/(1 − u)] × tₑ**. Here the two c values are standard deviation divided by mean, u is the fraction of capacity used (below one), and tₑ is mean effective processing time. Use one consistent time unit and an appropriate service regime. Reservations, multiple skills, batching or repeated visits can require a different model. The approximation estimates a mean and cannot establish what delayed a particular order.

Little’s Law, **L = λW**, connects average population, flow rate and mean time for the same units and boundary under a consistent, stable long-run account. Count the customer’s original elapsed time if that is the question. Shortening the measured interval by moving the recorded start can improve the reported figure while delivery stays the same. A finite set of dated orders can often be answered directly from its events.

<a id="OM.M02:receiving-result"></a>
## What can the planner do with the result?

Return a timeline that identifies the lost window, the grounds for the explanation, any rival still consistent with the records, and the action each finding supports. Show the route from a proposed change to receipt, including any new wait before work starts or extra load downstream. Reuse an available schedule or a sufficient bound. If all known facts fit two explanations, seek the least burdensome observation that changes the choice. Protect an already threatened commitment under its applicable rule while the cause remains open. Reopen when the work mix, usable windows or acceptance terms change. [Discriminate the Operating Constraint](../patterns/OM.P06-discriminate-the-operating-constraint.md) · [Protect Shared Capacity and Control Release](../patterns/OM.P08-protect-shared-capacity-and-control-release.md)

The timelines are constructed for AOM. The sources describe queueing conditions and the limits of causal inference. [Factory Physics](../../bibliography.md#OM.G08:factory-physics-2008) · [Factory Physics for Managers](../../bibliography.md#OM.G08:Pound-Bell-Spearman-2014) · [FPF sources for operating diagnosis](../../bibliography.md#OM.G08:FPF-OPERATING-DIAGNOSIS-9d38fbf)
