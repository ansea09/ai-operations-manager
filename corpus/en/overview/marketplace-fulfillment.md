---
id: OM.G11
kind: guide
title: Marketplace Fulfillment and Pickup Networks
version: 0.3.2
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-13
editorial_status: published
distribution: public
topics:
  - marketplace-fulfillment
intended_use: Help marketplace and logistics operators decide which orders their network can promise, where a handoff or capacity limit threatens that promise, and how to recover the goods and service.
applicability:
  - A marketplace, fulfillment provider or parcel network operates logistics as a service to sellers, buyers or merchants.
  - A decision spans seller supply, inventory placement, warehouses, distribution or sortation centers, transport, pickup points, home delivery or reverse logistics.
source_refs:
  - id: Warehouse-Distribution-Science-2019
    description: Receiving, putaway, replenishment, order picking and the work introduced by batching.
  - id: factory-physics-2008
    description: Inventory position, eligible stock and the effects of batching and waiting at shared resources.
  - id: Marketplace-Operator-Documentation
    description: Public operator examples of service models, regional inventory and transfers, pickup terms, partial collection, returns and refunds.
  - id: Operations-Science-Applied-2026
    description: The cited source supports workload by service mix, complete-order readiness, replenishment position, qualified capacity lead time, policy discrepancies and transitions, alongside inventory, time and capacity protection.
  - id: TENDON-TAMEFLOW-2022
    description: Chapters 11 and 13–14 supply the DBR, CCPM/MOVE and protective-capacity distinctions; network examples are authored applications of the common AOM method.
  - id: AOM-DECISION-DPF-0.6-SERVICE
    description: Selected methods support feasible alternatives, worthwhile distinguishing evidence, decision deadlines and reconsideration of affected assumptions.
  - id: AOM-MARKETING-DPF-0.3-SERVICE
    description: The complete offer includes the customer's useful result, contribution, available assistance and alternatives; communication and fulfillment remain distinct.
  - id: AOM-FINANCE-DPF-0.3-SERVICE
    description: FDP.01, FDP.03 and FDP.04 support whose money is available, by which date, and the funding of a feasible service alternative.
  - id: AOM-MONETIZATION-DPF-0.6-SERVICE
    description: Selected methods distinguish parties, promised provision, effective terms, money flows, allocation decisions and remaining duties.
  - id: GROMOV-TOLOLAEVA-OBLIGATIONS-2025
    description: The obligations source supports party, performance, change and remaining-duty distinctions under the actual terms of a case.
  - id: PHILLIPS-PRICING-2021
    description: Conditional commitments and demand-sensitive offers inform future acceptance choices without rewriting existing promises.
  - id: FPF-SERVICE-CHOICE-9d38fbf
    description: Selected PSDA and MKT contributions support an attainable choice and the customer participation needed to obtain the service.
  - id: FPF-FIN2-9d38fbf
    description: FIN.2 supports dated money, actual availability and single counting of payments and settlement.
  - id: FPF-ECO-SERVICE-9d38fbf
    description: ECO.1 and ECO.5 support attainable alternatives and conditional economic consequences rather than a single local ratio.
  - id: FPF-OPS-MARKETPLACE-9d38fbf
    description: OPS.10, OPS.12 and OPS.14 connect qualified provision and participant work with complete operating alternatives, changed payments and early funding.
relations:
  - type: uses_model
    target: OM.M08
    note: Check whether a temporary manual fallback shifts reconciliation, exception handling or continuing service load onto another role or queue.
  - type: explains
    target: OM.P12
    note: Compare complete fulfillment and recovery arrangements, including customer effort, partner terms, payment dates and displaced promises.
  - type: explains
    target: OM.P13
    note: Distinguish execution, changed conditions and a deficient operating rule before choosing a correction or a useful trial.
  - type: explains
    target: OM.P14
    note: Recover return handling, customer assistance and recovery work when parcel counts conceal demand on shared people and windows.
  - type: explains
    target: OM.P06
    note: Locate the limiting handoff by comparing due parcels with ready work and the next node's actual intake.
  - type: explains
    target: OM.P08
    note: Check storage, processing, departures and pickup-point intake on one calendar before releasing more work.
  - type: explains
    target: OM.P09
    note: Carry the feasible receiving event and any unmet conditions into the customer promise.
  - type: explains
    target: OM.P15
    note: Establish custody at the parcel or item level when shipments split or receiving evidence disagrees.
  - type: explains
    target: OM.P04
    note: Interpret due-order service, parcel movement, item disposition and cost against their own populations.
---

# Marketplace Fulfillment and Pickup Networks

A buyer chooses a pickup point because the marketplace offers collection there tomorrow. Which seller can supply the order, which departure will carry it, and can the point actually receive, locate and issue it during opening hours? Start from the service the buyer chose and the promise the seller or logistics provider accepted. Follow the order across organizations until the relevant recipient can use the result. This guide is for operators who sell or provide logistics as a service, including third-party fulfillment and pickup networks. For materials supplied to a factory workstation, open [Manufacturing Operations](manufacturing-operations.md#OM.G10:kit).

<a id="OM.G11:network"></a>
## Which parties and sites does this order actually need?

Draw the route for the order in question. A seller can send bulk stock to a fulfillment center (FC) for storage, picking and packing. A seller can also hold stock and hand over a packed parcel at a drop-off point. A seller that arranges delivery may owe the marketplace a confirmation while retaining responsibility for the physical journey. Establish which party owns inventory, has custody now, can change routing, and owes each recipient a service. The answers depend on the agreement.

A distribution center (DC) can receive inventory, replenish other sites or transfer shipments; a sortation hub can separate parcels by destination and dispatch them without storing saleable stock. A facility can perform both roles. Trace the first mile, any transfers and linehaul departures, the final delivery round and the staffed pickup point or home-delivery handoff that the order uses. Cross-docking can bypass storage. Several sellers, parcels or routes can contribute to one order. Keep the links from order line to item, parcel, container and trip so a container scan has a defined scope.

<a id="OM.G11:service-terms"></a>
## Who owes which result, and when can that promise change?

Alongside the physical route, identify the actual commitments: who owes the buyer collection or delivery, who owes the seller storage or settlement, who performs each part, and who pays. Inventory ownership, custody, performance, a claim for payment and the obligation to supply a service are different relations. One organization may hold several roles. Use the distinctions that affect the decision; an ordinary handover under settled terms needs no new contract map.

A carrier accepting a parcel or a pickup partner agreeing to receive it does not by itself transfer the promise made to the buyer. Recover the arrangement that establishes each party's duties and who can change them. If a transfer of responsibility actually takes effect under those terms, use the changed arrangement. Do not keep the original provider responsible indefinitely by assumption, or release it merely because another party is doing the work.

Distinguish a proposed alternative, an authorized routing change and an effective change to the customer's service. A different vehicle can preserve the same agreed pickup with no new buyer decision. A different point, extra journey, fee, identification step or date may change what the buyer accepted. Check the existing terms and authority; obtain agreement when those terms require it. Preserve the original promise and the time and scope of any effective change. A revised estimate or a message announcing a new point does not establish the buyer's agreement by itself. A rule already authorizing an equivalent diversion remains usable under its conditions.

The paid provision can be maintained access or reserved capability over a period, a performed handling operation, or both. A seller's fee for an available storage and dispatch service need not require a parcel movement every day. Check whether the promised capability was actually maintained, and separately whether due picking, dispatch, reporting or settlement was performed. A paid fee and an empty queue alone establish neither result. When a relationship ends, identify which duties actually end and which remain, such as release of stored goods, a refund, a retained parcel or a final settlement. Close a duty when its actual completion or discharge condition is met; do not invent a new confirmation for an already settled case. [P09](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md)

<a id="OM.G11:customer-work"></a>
## Can the buyer and seller obtain the service offered?

Include the work the offer requires from the recipient: travel, opening hours, identification or authentication, packing, documentation, device access, payment and the ability to carry the goods away. The seller may also have preparation, labeling or supply duties. Establish which conditions are actually required for this service and what help is available. An instruction explains what to do; it does not supply a missing means or demonstrate that the step can be completed. Conversely, a suitable instruction and adequate means can be enough. Assistance is not mandatory where the recipient can and wants to act independently.

When the route includes an external release, clearance, activation or other prerequisite, name its required result, the party that supplies it and how the next participant can establish it. A parcel can be physically present while that prerequisite is still open. A successful payment or transmitted request proves only its own event; it does not prove that the recipient can use the next service. Rapid notification of an external decision does not establish how soon that decision will be made. If the prerequisite is already satisfied, or does not apply to this route, ordinary fulfillment can continue. If the agreed service is collection with a disclosed customer setup afterward, do not silently make that later setup a prerequisite for collection. Do not impose every possible external check on every order.

**Constructed service choice.** A buyer chose evening collection of a bulky item at a nearby staffed point. Diverting it to a distant locker that cannot hold the item fails the alternative before price comparison. A suitable point that the buyer can reach, or a qualified home-delivery option with attainable receiving conditions, can be offered under the applicable terms. If the original offer already permits the nearby alternative and all its conditions hold, use that authority. Compare the complete arrangements, including extra travel and assistance, rather than treating a shorter provider route as a better customer result. [P12](../patterns/OM.P12-compare-service-and-fallback-options.md)

A refusal, uncollected expiry or low response to reminders does not alone establish the customer's reason or the absence of demand. Check the obstacle that changes the next action, without inferring motives. A supported account of inaccessible hours calls for a different response from a missing notification or a voluntary decision not to collect.

<a id="OM.G11:availability"></a>
## Can a seller's inbound supply support an offer today?

Distinguish booked inbound, arrived, counted and accepted, released from inspection, put away or cleared for direct transfer, and accessible for picking. For a seller-packed order check ready-to-ship quantity and the seller's handover cutoff instead. Ask what is still open for the given route. At a receiving dock decide whether to protect a booked slot, accept a partial delivery under the agreement, or rebook. Include time for discrepancies and the space to hold unidentified or damaged goods. Give the seller the accepted quantities and the exceptions requiring a response.

<a id="OM.G11:competing-reservations"></a>
## Which stock can we promise to which order?

Allocate by item, seller or authorized shared pool, condition, location and time. Respect reservations, holds, pack size and any shelf-life requirement at handover. Count a transfer once throughout its journey. **Constructed allocation.** Nine units at the local FC include three reserved for existing orders and two on hold, in disjoint groups. Four are eligible for a new five-unit order. One unit at another FC covers the gap only if a split or transfer is permitted and both parts can meet the promised event. Check current reservations before confirming. If the buyer requires one complete pickup and the second parcel will arrive later, offer a later complete window or an authorized alternative. [P09, Reconcile Scope, Forecast and Promise](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md)

For a promise of one complete pickup, check the joint availability of all required lines, documents and release conditions at the same point and time. Item fill rate, a mean parcel arrival time or the percentage of successful node handoffs cannot establish this complete-order result. Use observations of comparable complete orders, or a model whose dependence assumptions fit. Several parcels can share the same delayed inbound trip or failed system, so multiplying their individual success rates as if independent can misstate the promise. If partial collection is agreed and useful, evaluate each permitted part and the remaining promise explicitly; do not force a complete kit where the service does not require one.

<a id="OM.G11:replenishment"></a>
## Where should we hold inventory before the next peak?

Compare seller replenishment into a regional FC, transfer from another DC and direct dispatch from the current location. Estimate demand by region, item and service class, separating orders seen while the offer was available from periods when customers could not order. Check the origin's commitments, eligible units, inbound lead time, storage space, transfer departures and downstream intake before moving stock. Set a replenishment trigger early enough for the next usable receipt. A move from reserve storage to a pick face changes local availability while leaving the facility total unchanged.

For a promotion or a new region, compare adding a shift, a departure or a partner pickup point against changing the offer cutoff or holding extra regional stock. Track promises kept, incremental transport and handling cost, idle capacity after the peak, storage and reverse trips. Use demand scenarios where the mix or pickup rate is uncertain. Decide which booking, purchase or promise can still be changed and who can authorize it. [Warehouse & Distribution Science](../../bibliography.md#OM.G08:Warehouse-Distribution-Science-2019)

For a repeat-demand item, keep the stock decision separate from today's allocation. The relevant inventory position includes eligible stock, claims and qualifying open replenishment orders under the chosen policy. Inspect due dates, supplier confirmation and cancellations before adding another order. Goods on order may prevent a duplicate normal replenishment without covering a parcel due before they arrive. Conversely, stock recorded elsewhere or supply that cannot be used under the item's ownership or condition rules cannot silently support this position.

For known large or irregular requirements, also map uncovered demand and usable receipts by their required dates; an aggregate repeat-demand position can conceal a shortage before a particular departure. Several replenishment orders can be open at once, so a long lead time alone does not require purchasing the whole lead-time demand in one batch.

**Constructed replenishment decision.** In a stipulated single-pool policy, there are two eligible units on hand, eight confirmed units on order and four unfilled claims not yet deducted from those quantities. The policy counts all eight inbound units and triggers normal reorder at a position of five or less. The position is 2 + 8 − 4 = 6, so that rule does not trigger another normal order. Only two units are physically present, however; four claims due before the inbound receipt still have a two-unit shortage. If the eight-unit order is canceled, the position becomes −2 and the stipulated reorder condition changes. The example demonstrates different decisions, not a universal stock formula or an instruction to count reserved units twice.

<a id="OM.G11:demand-and-capacity"></a>
## What work will this demand create at each shared resource?

Translate demand into the operations it requires: receipt, inspection, put-away, replenishment, picking, packing, loading, delivery attempts, counter issue, returns, customer help and discrepancy recovery. Distinguish work already included in a time estimate from additional work so it is counted once. Parcel count, sales value and headcount can conceal changes in item size, number of lines, handling restrictions, stop density and repeat attempts. Compare the work with qualified people, equipment, space and transport in the actual windows. A period total within capacity is a necessary bound, not proof that the connected route fits its cutoffs. [P14](../patterns/OM.P14-discover-and-account-for-invisible-work.md) · [P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md)

Keep accepted orders and continuing service duties separate from prospective sellers, promotions and demand forecasts. A supported prospect can justify preparation and capacity scenarios without becoming an accepted promise or a guaranteed receipt. Translate each consequential scenario into the same shared resource calendars. Include the reverse and assistance work that can increase when the offer, channel or customer mix changes. A higher order rate may require a different mix of provision even when average parcel count per trip is unchanged.

Capacity becomes useful when it is ready for the required work. Allow for recruitment, training, equipment commissioning, partner onboarding and any actual qualification, access or operating permission. Training and setup can consume the experienced people's current windows. A signed lease, approved hire or nominal driver slot does not itself add service by tomorrow. A qualified, available partner can supply an alternative without waiting for internal hiring; check its route, capacity, terms and handover. Do not require a new qualification exercise where adequate current evidence already establishes capability.

<a id="OM.G11:buffers"></a>
## Which protection can still preserve the promised pickup?

Use the inventory, time and capacity distinction from *Operations Science Applied* to check the actual network route. Goods can be stocked before an order; the delivery of a particular buyer's parcel cannot be completed for stock in advance. A network therefore needs a combination of eligible supply, preparation, usable transport and handling capacity, and time before the relevant cutoffs. One large warehouse stock total does not protect every regional promise.

| Protection | Network application | Decision and boundary |
|---|---|---|
| **Material or saleable-goods stock** | Eligible stock by SKU, owner or authorised pool, condition and location, held against demand and replenishment variability. | Choose regional stock and replenishment while accounting for claims and the complete lead time to pickable supply. A parcel allocated to a buyer, goods in transit or returned goods awaiting inspection are not free safety stock for another order. |
| **Prepared-work buffer; DBR when supplying the identified constraint** | Eligible picked orders or parcels with current labels, routing and acceptance information before constrained packing or sortation. | Decide what to prepare and replenish so a useful constrained window is not starved. Respect downstream storage and departures; more ready parcels can otherwise fill space and wait for a missed trip. |
| **Time margin; CCPM/MOVE only where that arrangement is actually used** | Margin before load closure, a receiving window or promised readiness for pickup, with the remaining route feasible. | Choose when an exception requires recovery or diversion. A departure margin is not automatically a CCPM project buffer, and moving goods earlier may consume scarce staging or pickup space. |
| **Capacity reserve** | Qualified handling staff, functioning equipment, an available vehicle or a receiving slot in time to affect the promised result. | Decide whether a peak or failed transfer can be recovered. Include driver availability, booking and mobilisation lead time, handling at both ends and displaced obligations. A carrier's contact details alone are not reserve capacity. |

Keep storage capacity, processing rate and calendar margin distinct. In the [pickup-point example](#OM.G11:pickup-point), twenty of twenty-four large-parcel positions are occupied. Four positions remain for seven incoming parcels; three additional positions must actually become free or the arrival must change. An extra counter worker may speed handling but does not itself create those positions. Expected customer collections are not released space until the parcels leave. Occupied positions holding customer orders are committed stock in the service route; their dwell time and return path matter, but they are not a saleable safety-stock pool.

In the [dispatch example](#OM.G11:dispatch-cutoff), a diversion reaching the point at 17:10 needs fifteen minutes for receipt and ends at 17:25, five minutes before a 17:30 readiness promise. That margin is usable only if the point can receive, locate and release the parcel then. A receiving closure at 17:00 defeats the plan even if a vehicle is available. The same extra vehicle or handling window also cannot be promised independently to several simultaneous recovery routes.

Measure replenishment lead time through the point at which supply is actually accessible for the next operation, not only to the supplier's dispatch or the inbound scan. Include transit, unloading, discrepancies, inspection and put-away or clearance for direct transfer. Count each receipt once when it changes state. For a SKU with repeatable demand, an inventory policy may cover lead-time variation; for a one-off parcel with a customer deadline, reserve processing, transport or an agreed alternative route. Compare stockouts and unserved demand as well as observed sales, since unavailable goods cannot produce recorded sales.

When buffers are repeatedly exhausted, distinguish a stock-policy error from late handover, a missed cutoff, a capacity conflict or blocked space. More stock cannot repair a recurring receiving closure. More vehicles cannot help a point that has no space or authorised intake. Compare earlier preparation, replenishment changes, staffed windows, reserve capacity and agreed diversion by complete readiness at the promised point, counter waiting, damage, returns and total service cost. Preserve original promises and terms of customer consent. Use [P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md#OM.P08:choose-buffer-protection) to specify consumption, restoration, the responsible party and a response that can still finish in time.

<a id="OM.G11:dispatch-cutoff"></a>
## Which wave or departure can still keep the pickup promise?

Work back from readiness for collection through point receiving and shelving, the delivery round, hub sortation and linehaul close, FC packing and pick release. Use actual operating calendars, trailer capacity by weight and volume, staging space and the qualified people for each window. Include existing bookings and the time to transfer between tasks. When a wave raises picks per hour, check the last parcel loaded and the next site's queue. Earlier release can fill a dock without advancing a single pickup.

**Constructed cutoff.** Parcels finish packing at 14:20. Moving them to the closed-load checkpoint takes 15 minutes. The truck's loading cutoff is 14:30 and it departs at 15:00. They miss this load by five minutes even though the truck is still there. Suppose a direct run has space and reaches the point at 17:10. Intake and shelving take 15 minutes on the confirmed shift. The direct run can preserve a ready-by-17:30 promise at 17:25 if receiving is still open at arrival. If receiving closes at 17:00, even a customer counter open until 19:00 cannot make this route work. Translate site-local cutoffs to one timeline when a route crosses time zones. Give the dispatcher the last feasible alternative and affected promises. Confirm any changed promise with its owner. [P08, Protect Shared Capacity and Control Release](../patterns/OM.P08-protect-shared-capacity-and-control-release.md)

Keep the order's original waiting origin when release rules change. Moving accepted orders from a visible picking queue into an unmeasured admission queue can reduce internal WIP while leaving buyers waiting as long or longer. Compare the complete order cohort, including work not yet released. Distinguish the batch processed together from the quantity that must wait for joint transfer. Smaller transfer batches can catch a departure sooner when the route permits them; additional moves, handling or fixed departure windows can remove that advantage. Preserve the actual last-load and complete-order conditions rather than recommending smaller waves by default.

If a pick task ends early because its tote is full, preserve the remaining order lines, their reservations and the next accepted task. Check the receiving sortation position or lane before releasing the tote. Compare complete orders by cutoff, total handling, remainder work, occupied space and errors. A shorter pick task may move waiting downstream or create another visit; it can also help when the partial transfer and remaining route fit. If all required lines are picked and the downstream route is ready, no remainder task is needed merely because the system permits partial completion.

<a id="OM.G11:pickup-point"></a>
## Can this pickup point accept the round and serve the customer?

Check usable shelf or locker space by parcel size, opening and receiving hours, staffing shared between intake, collection, seller drop-off and returns, and the time to locate and issue a parcel. A vehicle unloading at the door establishes arrival. Confirm parcel-level receipt, retrievability and any other conditions of the offer before declaring it ready or notifying the buyer. Measure the time between readiness and notification separately. If the buyer comes within the agreed collection window and staff cannot retrieve a parcel announced as ready, record the failed visit even if a shelf scan exists. Record a voluntary refusal separately.

**Constructed capacity decision.** A point has 24 usable large-parcel positions, 20 occupied, each holding one parcel. The next round has seven large parcels. Four can fit now. Three forecast collections free space only when the parcels leave. Consider splitting the round, holding three upstream or offering another eligible point. Check storage and cutoffs upstream, accessibility and buyer agreement where the offer requires it. Extra receiving staff can clear an intake queue; they cannot create the missing positions. At a partner-operated point, establish who can accept a diversion, pause new promises and restore service. For home delivery check the courier slot, delivery attempt and the agreed proof of handover.

<a id="OM.G11:handover"></a>
## Which parcels changed custody and which order lines did the buyer collect?

Reconcile a dispatch manifest with acceptance at the receiving node at the same level of identity. A sealed container may have been accepted as one handling unit. If the inner contents are disputed, obtain the applicable custody terms, parcel list, counts and next physical check before assigning loss. Preserve the last verified custodian, a person or queue that accepts the investigation, affected customer promises and a time for an update. A replayed scan of the same receipt cannot add inventory twice. [P15, Reconcile Handoffs and Recover Orphaned Work](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md)

At the counter, distinguish notification, customer arrival, issue of individual lines, partial refusal and expiry without collection. If two items are issued and a third refused, record the two transfers to the buyer, remaining custody of the third and its next route. A delivered order header can coexist with a refused line. Use the buyer's permitted collection terms to decide whether the overall promise was met. [Public marketplace operator examples](../../bibliography.md#OM.G08:Marketplace-Operator-Documentation)

A change to one order line can require a change to a parcel, container or trip without canceling all the work grouped with it. Check whether the affected goods can be separated, which manifest or release information must change, and what remains permitted for the other parcels. **Constructed batch exception.** Six independently identified parcels share a dispatch cage. One buyer's cancellation becomes effective before loading, and the supplied handling rules allow that parcel to be removed and the manifest corrected. Remove and reconcile that parcel while preserving the five remaining commitments and their load window. If the cage is already sealed and cannot be opened at this stage under the applicable rule, arrange the permitted interception or next receiving action; do not record a removal that has not occurred. Reconcile any refund and partner-fee consequence separately from the physical change.

<a id="OM.G11:uncertain-outcome"></a>
## What can continue when an acknowledgment is missing?

A timeout or delayed message can leave an operation's outcome unknown. Recover the last verified business event and the affected order line, parcel or payment before deciding to repeat it. Check the recipient's record or other authoritative evidence and reconcile it with the sender's request and the physical state. Preserve event identity and distinguish the time work occurred from the time its report arrived. A repeated notification is not another delivery, stock receipt, charge or refund. If the operation did not occur and its ordinary retry conditions hold, it can be retried. If it occurred, repair the missing confirmation or representation; do not perform the business effect again. If its outcome remains unknown, use the available duplicate-prevention mechanism or hold that irreversible step while resolving the uncertainty. Continue unrelated work when its conditions are established. [P15](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md)

A manual fallback must supply the actual service: eligible orders, authorized actions, staffed windows, a usable record, reconciliation and any refund or return continuation. Set its volume and duration from the provision available, including the work of running it alongside the usual route and handing back. Naming a person or declaring a manual launch does not establish capacity. An adequate existing fallback can be used within its conditions. If the missing evidence affects only an informational display and trusted operational evidence already settles the next action, repair the display without stopping the entire network.

Before ending or extending the fallback, check whether the usual route can again complete the actual handover to the buyer. Reconcile each affected order line across both routes so a repeated confirmation cannot cause a duplicate issue, and verify that the receiving team can handle exceptions and the hand-back within its staffed windows. Use [OM.M08, Local Automation and Displaced Burden](../models/OM.M08-local-automation-and-displaced-burden.md) to trace any extra review, reconciliation or support work to the people and queues that will carry it. Name the role authorized to end or extend the fallback. If the role is unclear, check the current service or incident rule, or ask who owns that rule to confirm the authority. Set the next review against the permitted duration and available capacity.

<a id="OM.G11:returns"></a>
## What does the reverse route owe the buyer and the seller?

Start with the event that opened the reverse flow: refusal at issue, expiry without collection, damaged goods or a return after collection. Confirm which party may accept it at which point and what item and condition they recorded. Reserve reverse transport and space for segregation and inspection alongside the next outbound round. For each item trace destination, receiving acceptance and authorized disposition such as resale, quarantine, repair, return to seller or disposal.

Track the customer's refund decision and payment, seller settlement or claim, physical receipt and release to sell separately. If policy authorizes a refund without return, the buyer can be paid with zero units added to inventory. A return received but awaiting inspection can close a custody handoff while remaining unavailable to promise. Give each unresolved decision to the party who can make it under the agreement.

Close each fulfilled or effectively discharged duty on its own terms. Acceptance into return custody can be complete while the agreed refund is still unpaid. Once that refund is paid and no further buyer duty remains, a separate carrier claim need not keep the buyer's case open. A proposed voucher does not discharge a cash-refund duty unless an effective arrangement makes it do so. Net settlement can reduce outstanding claims without creating a second cash receipt; retain the actual event and basis.

<a id="OM.G11:exceptions"></a>
## Why are pickups late when every site reports its target met?

Select a cohort due at one point and trace actual event times across the route, including parcels still open. If the FC missed loading close, compare late pick release with late packing or a full staging lane. If the hub dispatched on time, compare transport arrival, point intake and time until the parcel could be found. A full point may be waiting for customer collections, backhaul of expired stock or enough staff to process arrivals. Observe the occupied spaces, aged parcels and queue by task before deciding which capacity to change. If stock or a parcel cannot be located, reconcile the last count and intervening moves at the same time and place. Keep known quantities serviceable while the discrepancy is investigated. [P06, Discriminate the Operating Constraint](../patterns/OM.P06-discriminate-the-operating-constraint.md)

<a id="OM.G11:policy-discrepancy"></a>
## Should we correct execution, change provision or revise the rule?

When replenishment, release or pickup policy repeatedly misses its intended result, distinguish failure to execute the agreed rule, a change in demand or lead time, and a false premise in the rule itself. Each calls for different work. Check what was actually performed, the relevant conditions and the expected mechanism before changing an application setting or rewriting the policy. A system can implement a rule correctly while the rule no longer fits the operation. A temporary disruption may need a bounded recovery and return to the existing rule; a sustained change may require different provision, terms or policy. Match observation and reconsideration to the time in which the chosen response can act, so repeated changes do not overtake unfinished recovery or arrive after the useful window.

**Constructed qualification discrepancy.** A receiving plan assumes three people can perform a required inspection, but only one is qualified for those goods. A larger release cannot create the missing inspection capacity. Correct the capacity account and use available qualified provision or a feasible release schedule; arrange further qualification if that future capacity is worthwhile. If all three are qualified and the observed cause is a missed assignment, correct execution instead. A sufficient known correction needs no compulsory experiment.

Choose another check only when its result could change the action before the relevant decision deadline. For a proposed release, notification or pickup-window change, compare like demand and actual exposure: order mix, point closures, unavailable offers, backlog and contemporaneous changes can explain a difference. An improved collection rate after a new message alone does not establish the message's effect. Retain the original decision assumptions and compare them with what happened; an unlucky result does not alone establish a poor decision, and a fortunate result does not excuse an unsupported one. Use a bounded trial when it is warranted and feasible, preserving accepted service and a usable fallback. [P13](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md)

<a id="OM.G11:service"></a>
## Which measure would change the network decision?

For a promise of complete readiness at a pickup point, take every order due in the interval and count those complete and retrievable there by the agreed time. Keep overdue open orders in the denominator. If customer notification is part of the offer, include its event. Report actual collection, customer waiting at the counter, uncollected expiry, loss or damage and return-to-disposition time separately. Keep original and revised promises and make the treatment of cancellations explicit. Segment by fulfillment model, lane, point and service class before assigning the cause of a difference.

**Constructed shift result.** Of 30 orders due, 25 were ready on time, three were ready late and two are still open. Readiness service is 25/30. If only 19 have been collected by the reporting cutoff, collection is 19/30 for that cohort; the difference alone cannot identify why buyers have yet to collect. For an investment decision compare cost per completed order on the same service basis, including split parcels, failed attempts, point handling and reverse transport. For a logistics provider, compare the additional service revenue with the cost of serving the extra demand, including compensation under the agreement. Check whether keeping another departure or supporting a low-volume point protects enough service to justify the cost. Hand the operating owner the due cohort, the affected node or lane, evidence distinguishing the alternatives, and the decision that can still protect the next promise. [P04, Qualify the Evidence](../patterns/OM.P04-qualify-the-evidence.md)

<a id="OM.G11:incentives"></a>
## Does the payment or target reward the service that is needed?

When an incentive is part of the problem, identify who actually chooses the action and compare the choices available to that participant. A bonus for an early ready scan can reward the scan while leaving the parcel unlocatable. A fee only for issuing parcels may leave the receipt, storage, returns and exception work unsupported. Check the evidence and terms before attributing the result to deliberate manipulation: a missing skill, impossible workload or faulty record can produce a similar observation.

Distinguish willingness to participate from the choice of action once participating. A higher fixed payment can make operating the point worthwhile without changing the relative reward for early scanning versus completing receipt. Compare arrangements that the partner can actually perform and has reason to accept, including who bears waiting, failed visits and return work. If the existing event includes a reliable retrievability check and the current arrangement supports the required service, retain it rather than adding a more elaborate score. Payment terms, observation and available means must work together; a different KPI alone does not supply missing space or staff.

<a id="OM.G11:economics"></a>
## Which complete alternative can the parties deliver and fund?

Compare keeping the route, buying additional provision, changing a future offer, or using an agreed alternative over the same relevant period. Identify whose result is being compared: marketplace, seller, fulfillment operator, carrier or buyer. Order value, logistics revenue, platform fee, management contribution, accounting profit and usable money are different quantities. A collected amount may include money owed to another party or unavailable pending settlement. Check the actual terms and account; neither its presence in a platform display nor a consolidated network surplus establishes this payer's ability to spend it. Use a qualified accounting result when revenue recognition or legal treatment matters to the decision.

Include the complete work and payments that change: receiving and storage, split parcels, extra departures, failed visits, returns, customer assistance, compensation, partner charges and transition work. Retained salaries or rent do not become cash savings when handling time falls; released time can still protect service or support an attainable additional use. Count a foregone contribution once if lost receipts and avoided payments are already in the comparison. A high contribution per parcel or scarce hour cannot by itself select a feasible route when trips are indivisible, several resources interact or existing promises bind. New offer admission and allocation of work already promised are different decisions. A more profitable new order does not authorize breaking an accepted one. [P12](../patterns/OM.P12-compare-service-and-fallback-options.md)

Lay out consequential payments and receipts by party, date and condition. A refund due now and a possible later recovery from a carrier or seller are separate flows. An unresolved dispute with the partner does not itself change the buyer's established refund terms; a valid existing arrangement may already provide the means and authority. **Constructed payment sequence.** An operator has 60 currency units usable for this case after other obligations are provided for. Its supplied terms require an 80 refund today; a confirmed partner recovery of 80 arrives in seven days. The immediate funding gap is 20 even though the case's eventual net cash change is zero. If an authorized 20 is actually available before the refund cutoff, the payment is covered. A proposed or late transfer does not close today's gap. This arithmetic neither creates a refund entitlement nor determines which party legally owes it; those are inputs to the case.

For a regional stock or network redesign, include the transition as well as the eventual arrangement. Buying missing items, moving stock, commissioning a new site and running old and new routes together can need money and capacity before excess inventory is sold, returned or consumed. A lower eventual stock total need not release cash immediately. Conversely, an executable supplier return, funded transfer or available partner provision can make the transition feasible. Check the dates and actual means instead of assuming either a cash release or a funding deficit. When offer terms or partner fees change, retain the remaining obligations of earlier orders and customer groups separately from the terms accepted for new work.

<a id="OM.G11:working-result"></a>
## What should the next participant receive?

Return a usable decision or handoff for the actual question. For an exception, include the affected order lines and goods, original and effective service terms, last verified physical and business events, open conditions, and the next action that can still protect the result. Name the actual performer or decision maker when known; otherwise keep that assignment open rather than inventing an owner. Include the receiving party, the result it needs, how it can establish acceptance, and a meaningful update or reconsideration condition. For a choice, add the serious feasible alternatives and the service, customer-work, resource and dated-money differences that change the answer. Existing records can carry the details; a separate form is unnecessary when the recipient already has them.

**Constructed short handoff.** A parcel is at the point, its receipt is confirmed, and a required external release remains unknown. The buyer has not collected it. The case note can state those facts, identify the actual release source and the party already assigned to obtain that result, and retain the buyer's promise and the next useful update time if known. It cannot report collection or successful release. Once the release is established and the remaining issue conditions hold, the point can proceed under its existing authority. A customer message, a changed tracker status and a completed physical handover retain their separate meanings.

<a id="OM.G11:attribution"></a>
## Attribution and source scope

Examples are constructed for this guide. The cited sources supply warehouse mechanisms, service models and distinct contributions to the operating decisions. Mark Spearman, Jeff Bell and Ed Pound's *Operations Science Applied* (2026) supports protection, workload composition, complete-order readiness, replenishment, release, qualified capacity, policy discrepancies and transition choices. Its joint-readiness and model-condition distinctions are applied to network operations here; no universal stock, WIP or utilization target is adopted. The DBR, CCPM/MOVE and protective-capacity distinctions come through P08 and Steve Tendon's *The Book of TameFlow* (17 January 2022), chs. 11 and 13–14.

Selected Decision Making, Marketing, Finance and Monetization DPF methods support the customer contribution, parties, effective terms, feasible choice and dated-money accounts. The obligations and pricing sources inform their distinct contributions; they supply no general legal entitlement to cancel, charge, redirect or refuse service. Selected FPF OPS, PSDA, MKT, FIN and ECO methods support qualified provision, useful next decisions, financial comparison and the incentives faced by the actual participant. Anna Lubenchenko’s DPF identifiers and FPF identifiers refer to different publications. These are AOM adaptations; use the actual seller, carrier, pickup partner and customer agreements, means and evidence for a live decision. The [bibliography](../../bibliography.md) identifies editions, passages and the scope of each contribution. [Operations Science Applied](../../bibliography.md#OM.G08:Operations-Science-Applied-2026) · [Operator sources](../../bibliography.md#OM.G08:Marketplace-Operator-Documentation) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
