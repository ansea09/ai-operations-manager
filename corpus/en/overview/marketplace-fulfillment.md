---
id: OM.G11
kind: guide
title: Marketplace Fulfillment and Pickup Networks
version: 0.2.1
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-01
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
    description: The author's local dossier supplies selected readings of chapters 3, 5–6, 9 and 12–13 on inventory, time and capacity protection, replenishment lead time, service measures and the capacity needed for parcel delivery.
  - id: TENDON-TAMEFLOW-2022
    description: Chapters 11 and 13–14 supply the DBR, CCPM/MOVE and protective-capacity distinctions; network examples are authored applications of the common AOM method.
relations:
  - type: explains
    target: OM.P03
    note: Locate the limiting handoff by comparing due parcels with ready work and the next node's actual intake.
  - type: explains
    target: OM.P05
    note: Check storage, processing, departures and pickup-point intake on one calendar before releasing more work.
  - type: explains
    target: OM.P06
    note: Carry the feasible receiving event and any unmet conditions into the customer promise.
  - type: explains
    target: OM.P12
    note: Establish custody at the parcel or item level when shipments split or receiving evidence disagrees.
  - type: explains
    target: OM.P02
    note: Interpret due-order service, parcel movement, item disposition and cost against their own populations.
---

# Marketplace Fulfillment and Pickup Networks

A buyer chooses a pickup point because the marketplace offers collection there tomorrow. Which seller can supply the order, which departure will carry it, and can the point actually receive, locate and issue it during opening hours? Start from the service the buyer chose and the promise the seller or logistics provider accepted. Follow the order across organizations until the relevant recipient can use the result. This guide is for operators who sell or provide logistics as a service, including third-party fulfillment and pickup networks. For materials supplied to a factory workstation, open [Manufacturing Operations](manufacturing-operations.md#OM.G10:kit).

<a id="OM.G11:network"></a>
## Which parties and sites does this order actually need?

Draw the route for the order in question. A seller can send bulk stock to a fulfillment center (FC) for storage, picking and packing. A seller can also hold stock and hand over a packed parcel at a drop-off point. A seller that arranges delivery may owe the marketplace a confirmation while retaining responsibility for the physical journey. Establish which party owns inventory, has custody now, can change routing, and owes each recipient a service. The answers depend on the agreement.

A distribution center (DC) can receive inventory, replenish other sites or transfer shipments; a sortation hub can separate parcels by destination and dispatch them without storing saleable stock. A facility can perform both roles. Trace the first mile, any transfers and linehaul departures, the final delivery round and the staffed pickup point or home-delivery handoff that the order uses. Cross-docking can bypass storage. Several sellers, parcels or routes can contribute to one order. Keep the links from order line to item, parcel, container and trip so a container scan has a defined scope.

<a id="OM.G11:availability"></a>
## Can a seller's inbound supply support an offer today?

Distinguish booked inbound, arrived, counted and accepted, released from inspection, put away or cleared for direct transfer, and accessible for picking. For a seller-packed order check ready-to-ship quantity and the seller's handover cutoff instead. Ask what is still open for the given route. At a receiving dock decide whether to protect a booked slot, accept a partial delivery under the agreement, or rebook. Include time for discrepancies and the space to hold unidentified or damaged goods. Give the seller the accepted quantities and the exceptions requiring a response.

<a id="OM.G11:competing-reservations"></a>
## Which stock can we promise to which order?

Allocate by item, seller or authorized shared pool, condition, location and time. Respect reservations, holds, pack size and any shelf-life requirement at handover. Count a transfer once throughout its journey. **Constructed allocation.** Nine units at the local FC include three reserved for existing orders and two on hold, in disjoint groups. Four are eligible for a new five-unit order. One unit at another FC covers the gap only if a split or transfer is permitted and both parts can meet the promised event. Check current reservations before confirming. If the buyer requires one complete pickup and the second parcel will arrive later, offer a later complete window or an authorized alternative. [P06, Reconcile Scope, Forecast and Promise](../patterns/OM.P06-reconcile-scope-forecast-and-promise.md)

<a id="OM.G11:replenishment"></a>
## Where should we hold inventory before the next peak?

Compare seller replenishment into a regional FC, transfer from another DC and direct dispatch from the current location. Estimate demand by region, item and service class, separating orders seen while the offer was available from periods when customers could not order. Check the origin's commitments, eligible units, inbound lead time, storage space, transfer departures and downstream intake before moving stock. Set a replenishment trigger early enough for the next usable receipt. A move from reserve storage to a pick face changes local availability while leaving the facility total unchanged.

For a promotion or a new region, compare adding a shift, a departure or a partner pickup point against changing the offer cutoff or holding extra regional stock. Track promises kept, incremental transport and handling cost, idle capacity after the peak, storage and reverse trips. Use demand scenarios where the mix or pickup rate is uncertain. Decide which booking, purchase or promise can still be changed and who can authorize it. [Warehouse & Distribution Science](../../bibliography.md#OM.G08:Warehouse-Distribution-Science-2019)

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

When buffers are repeatedly exhausted, distinguish a stock-policy error from late handover, a missed cutoff, a capacity conflict or blocked space. More stock cannot repair a recurring receiving closure. More vehicles cannot help a point that has no space or authorised intake. Compare earlier preparation, replenishment changes, staffed windows, reserve capacity and agreed diversion by complete readiness at the promised point, counter waiting, damage, returns and total service cost. Preserve original promises and terms of customer consent. Use [P05](../patterns/OM.P05-protect-shared-capacity-and-control-release.md#OM.P05:choose-buffer-protection) to specify consumption, restoration, the responsible party and a response that can still finish in time.

<a id="OM.G11:dispatch-cutoff"></a>
## Which wave or departure can still keep the pickup promise?

Work back from readiness for collection through point receiving and shelving, the delivery round, hub sortation and linehaul close, FC packing and pick release. Use actual operating calendars, trailer capacity by weight and volume, staging space and the qualified people for each window. Include existing bookings and the time to transfer between tasks. When a wave raises picks per hour, check the last parcel loaded and the next site's queue. Earlier release can fill a dock without advancing a single pickup.

**Constructed cutoff.** Parcels finish packing at 14:20. Moving them to the closed-load checkpoint takes 15 minutes. The truck's loading cutoff is 14:30 and it departs at 15:00. They miss this load by five minutes even though the truck is still there. Suppose a direct run has space and reaches the point at 17:10. Intake and shelving take 15 minutes on the confirmed shift. The direct run can preserve a ready-by-17:30 promise at 17:25 if receiving is still open at arrival. If receiving closes at 17:00, even a customer counter open until 19:00 cannot make this route work. Translate site-local cutoffs to one timeline when a route crosses time zones. Give the dispatcher the last feasible alternative and affected promises. Confirm any changed promise with its owner. [P05, Protect Shared Capacity and Control Release](../patterns/OM.P05-protect-shared-capacity-and-control-release.md)

<a id="OM.G11:pickup-point"></a>
## Can this pickup point accept the round and serve the customer?

Check usable shelf or locker space by parcel size, opening and receiving hours, staffing shared between intake, collection, seller drop-off and returns, and the time to locate and issue a parcel. A vehicle unloading at the door establishes arrival. Confirm parcel-level receipt, retrievability and any other conditions of the offer before declaring it ready or notifying the buyer. Measure the time between readiness and notification separately. If the buyer comes within the agreed collection window and staff cannot retrieve a parcel announced as ready, record the failed visit even if a shelf scan exists. Record a voluntary refusal separately.

**Constructed capacity decision.** A point has 24 usable large-parcel positions, 20 occupied, each holding one parcel. The next round has seven large parcels. Four can fit now. Three forecast collections free space only when the parcels leave. Consider splitting the round, holding three upstream or offering another eligible point. Check storage and cutoffs upstream, accessibility and buyer agreement where the offer requires it. Extra receiving staff can clear an intake queue; they cannot create the missing positions. At a partner-operated point, establish who can accept a diversion, pause new promises and restore service. For home delivery check the courier slot, delivery attempt and the agreed proof of handover.

<a id="OM.G11:handover"></a>
## Which parcels changed custody and which order lines did the buyer collect?

Reconcile a dispatch manifest with acceptance at the receiving node at the same level of identity. A sealed container may have been accepted as one handling unit. If the inner contents are disputed, obtain the applicable custody terms, parcel list, counts and next physical check before assigning loss. Preserve the last verified custodian, a person or queue that accepts the investigation, affected customer promises and a time for an update. A replayed scan of the same receipt cannot add inventory twice. [P12, Reconcile Handoffs and Recover Orphaned Work](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md)

At the counter, distinguish notification, customer arrival, issue of individual lines, partial refusal and expiry without collection. If two items are issued and a third refused, record the two transfers to the buyer, remaining custody of the third and its next route. A delivered order header can coexist with a refused line. Use the buyer's permitted collection terms to decide whether the overall promise was met. [Public marketplace operator examples](../../bibliography.md#OM.G08:Marketplace-Operator-Documentation)

<a id="OM.G11:returns"></a>
## What does the reverse route owe the buyer and the seller?

Start with the event that opened the reverse flow: refusal at issue, expiry without collection, damaged goods or a return after collection. Confirm which party may accept it at which point and what item and condition they recorded. Reserve reverse transport and space for segregation and inspection alongside the next outbound round. For each item trace destination, receiving acceptance and authorized disposition such as resale, quarantine, repair, return to seller or disposal.

Track the customer's refund decision and payment, seller settlement or claim, physical receipt and release to sell separately. If policy authorizes a refund without return, the buyer can be paid with zero units added to inventory. A return received but awaiting inspection can close a custody handoff while remaining unavailable to promise. Give each unresolved decision to the party who can make it under the agreement.

<a id="OM.G11:exceptions"></a>
## Why are pickups late when every site reports its target met?

Select a cohort due at one point and trace actual event times across the route, including parcels still open. If the FC missed loading close, compare late pick release with late packing or a full staging lane. If the hub dispatched on time, compare transport arrival, point intake and time until the parcel could be found. A full point may be waiting for customer collections, backhaul of expired stock or enough staff to process arrivals. Observe the occupied spaces, aged parcels and queue by task before deciding which capacity to change. If stock or a parcel cannot be located, reconcile the last count and intervening moves at the same time and place. Keep known quantities serviceable while the discrepancy is investigated. [P03, Discriminate the Operating Constraint](../patterns/OM.P03-discriminate-the-operating-constraint.md)

<a id="OM.G11:service"></a>
## Which measure would change the network decision?

For a promise of complete readiness at a pickup point, take every order due in the interval and count those complete and retrievable there by the agreed time. Keep overdue open orders in the denominator. If customer notification is part of the offer, include its event. Report actual collection, customer waiting at the counter, uncollected expiry, loss or damage and return-to-disposition time separately. Keep original and revised promises and make the treatment of cancellations explicit. Segment by fulfillment model, lane, point and service class before assigning the cause of a difference.

**Constructed shift result.** Of 30 orders due, 25 were ready on time, three were ready late and two are still open. Readiness service is 25/30. If only 19 have been collected by the reporting cutoff, collection is 19/30 for that cohort; the difference alone cannot identify why buyers have yet to collect. For an investment decision compare cost per completed order on the same service basis, including split parcels, failed attempts, point handling and reverse transport. For a logistics provider, compare the additional service revenue with the cost of serving the extra demand, including compensation under the agreement. Check whether keeping another departure or supporting a low-volume point protects enough service to justify the cost. Hand the operating owner the due cohort, the affected node or lane, evidence distinguishing the alternatives, and the decision that can still protect the next promise. [P02, Qualify the Evidence](../patterns/OM.P02-qualify-the-evidence.md)

<a id="OM.G11:attribution"></a>
## Attribution and source scope

The numeric examples are constructed for this guide. The public sources illustrate warehouse mechanisms and service models. The buffer section uses Mark Spearman, Jeff Bell and Ed Pound's *Operations Science Applied* (2026), through the author's local dossier: chs. 3 and 5–6 for buffering and replenishment, ch. 9 for service and parcel-delivery capacity, and chs. 12–13 for control and inventory-service choices. The DBR, CCPM/MOVE and protective-capacity distinctions come through P05 and Steve Tendon's *The Book of TameFlow* (17 January 2022), chs. 11 and 13–14. Their application to marketplace and pickup operations is authored for AOM. Use the actual seller, carrier, pickup partner and customer agreements for a live decision. [Operations Science Applied source scope](../../bibliography.md#OM.G08:Operations-Science-Applied-2026) · [Operator sources](../../bibliography.md#OM.G08:Marketplace-Operator-Documentation) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
