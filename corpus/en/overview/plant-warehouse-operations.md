---
id: OM.G11
kind: guide
title: Plant Warehouse Operations
version: 0.1.0
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-01
editorial_status: published
distribution: public
topics:
  - plant-warehouse-operations
intended_use: Help a warehouse lead or planner determine how much usable stock an order can claim and whether the warehouse can hand it over where and when promised.
applicability:
  - A plant holds raw materials, components, work between operations or finished goods for a named recipient.
  - Stock records, reservations, physical access or a cutoff affect whether a production line or customer order can be supplied.
source_refs:
  - id: factory-physics-2008
    description: Chapter 2 distinguishes on-hand stock, outstanding replenishment orders and backorders.
  - id: Pound-Bell-Spearman-2014
    description: Inventory availability, accuracy by location, service measures and the dye-lot constraint in the Dixie case.
  - id: Operations-Science-Applied-2026
    description: Stock policy, the release signal, immediate demand satisfaction and the wait experienced when stock runs out.
  - id: Warehouse-Distribution-Science-2019
    description: Selected sections of edition 0.98.1 on warehouse operations and the tradeoff between forward picking and replenishment.
relations:
  - type: explains
    target: OM.G10
    note: Extends production decisions from the plant stock point to confirmed line-side, carrier or customer handover.
  - type: explains
    target: OM.P02
    note: Defines physical stock, location accuracy and the events and populations that support a service measure.
  - type: explains
    target: OM.P05
    note: Tests the actual resource windows for replenishing a pick face and meeting competing handover commitments.
  - type: explains
    target: OM.P06
    note: Relates a feasible warehouse schedule and an agreed receiving event to a delivery promise.
  - type: explains
    target: OM.P12
    note: Distinguishes stock issue, physical transfer and the receiving party's acceptance.
---

# Plant Warehouse Operations

At the start of a shift the service desk wants a firm carrier booking, and the assembly supervisor wants parts on the next tugger, the vehicle that takes loaded carts to the line. Both orders call for the same component. Deciding whether to protect the booking or the line run takes two pieces of work. Allocate the actual stock to the orders together. Then put the moves for those allocations on the equipment calendar. A favorable result from either check can disappear in the other.

Use this guide for component stores, work held between operations and finished goods at a plant. For a decision about starting the build, carry the confirmed material quantity, location and delivery time into [Manufacturing Operations](manufacturing-operations.md).

<a id="OM.G11:handover"></a>
## Which event would keep each promise?

Ask the assembly supervisor which kit must be accepted at which workstation, in what quantity and by what time. Check the current bill of materials, revision, units per assembly and permission to substitute or deliver part of a kit. Work back from the line's need time through travel, cart close, kitting and any quality release or stock move still due. Posting an issue to the job can precede the cart's arrival. A confirmed kit supplies one input to the production planner's decision about starting the work.

For the outbound order, read the delivery term with the person who owns the promise. Warehouse pickup, carrier acceptance and receipt at the customer's site produce different deadlines. For carrier acceptance, establish when the carrier stops taking complete consignments and what paperwork must accompany them. For arrival at site, add the journey and the customer's receiving window. A printed label or closed manifest records preparation. Ask for the carrier's receipt or the customer's acceptance when that is the agreed event. [P12, Reconcile Handoffs and Recover Orphaned Work](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md) · [P06, Reconcile Scope, Forecast and Promise](../patterns/OM.P06-reconcile-scope-forecast-and-promise.md)

<a id="OM.G11:competing-reservations"></a>
## Can both recipients claim the trays they need?

**Constructed shift decision.** Assembly needs 12 sealed trays of valve cartridges. The service desk needs nine trays for a field replacement order. Assembly accepts either released lot and permits mixing. The customer's order specifies lot K throughout. Both recipients require the full quantity. The count below has been checked at the storage locations. All trays contain the specified revision.

| Physical lot | Trays on site | Claims and restrictions at the time of the count | Free and released |
| --- | ---: | --- | ---: |
| K | 12 | Four reserved for the field order, three for an unrelated repair | 5 |
| J | 15 | Five reserved for assembly, four on quality hold | 6 |
| **Total** | **27** | **Nine assigned to the two orders, three to the repair and four on hold** | **11** |

The two orders together can claim 20 trays and need 21. Calculated alone, the field order could take its four plus the five free K trays. Assembly could take its five plus any seven of the eleven free trays. Ask the person with authority over these commitments which to protect. If the field order takes all five free K trays, assembly reaches only 11. Protecting assembly instead requires at least one free K tray even after assigning all six free J trays to the line. At most eight K trays then cover the field order. The warehouse can protect either complete order at this point.

Use one allocation for all competing claims. In a warehouse management system (WMS) whose “free” field already deducts reservations, add back the current order's eligible reservation once. When starting from physical stock, retain its reservation within the total. Record the selected assignments against identifiable stock and recheck the balance for concurrent picks before confirming the result. No calculation confers authority to lift a hold or take the repair's material.

**A changed fact.** At 09:58 the quality owner releases one identified J tray and the warehouse verifies its location and access. Three J trays remain on hold. Assign seven free J trays to assembly alongside its five, and all five free K trays to the field order alongside its four. Both quantities now fit. A release of the same size after the cart departs would support a later run. The lot restriction matters: in the published Dixie case, an aggregate stock figure also concealed the inability to supply a single matching dye lot. [Factory Physics for Managers, p. 332](../../bibliography.md#OM.G08:Pound-Bell-Spearman-2014)

<a id="OM.G11:dispatch-cutoff"></a>
## Which move should get the lift truck at 10:00?

Continue the constructed case with the confirmed allocations. Cart and dock teams have checked their availability. The only qualified lift truck and driver become free at 10:00. They must perform two uninterrupted tasks. The durations include all truck travel and handling between tasks. The tugger has its own driver, and dock staff can check and load the outbound order while the lift truck serves the line.

| Requirement | Remaining route | Last feasible lift-truck start in isolation |
| --- | --- | --- |
| Assembly accepts 12 trays by 10:22 | Nine minutes to collect the trays and hand the loaded cart to the tugger crew. Carts close at 10:11 inclusive. This departure reaches the line and completes handover at 10:20. The next run completes handover at 10:50. | **10:02** |
| Carrier accepts nine trays by 10:21 inclusive | Seven minutes to bring the field order to the dock, then six minutes for the staffed check, packing, documents, loading and carrier acceptance. | **10:08** |

**Serve the line first.** The truck delivers the cart at 10:09. The tugger delivers it to assembly at 10:20 on the scheduled run. The truck then delivers the outbound trays to the dock at 10:16. The remaining six minutes would take the work to 10:22, one minute beyond carrier acceptance. Keep the shipment open and obtain the next confirmed collection. Whether this changes the customer's delivery date depends on its receiving window and the onward route.

**Serve the dock first.** The outbound trays reach the dock at 10:07 and the carrier can accept at 10:13. The truck can prepare the assembly cart only by 10:16. The line therefore gets its kit at 10:50 on the following run, 28 minutes after the need time. Ask the supervisor about work already at the station before attributing 28 minutes of lost production to the delay.

The shift owner can now compare two specific consequences. If the line must go first, backing up from 10:21 by 6 + 7 + 9 minutes gives **09:59** as the latest start that would preserve both commitments. That minute was occupied. Count it as available only if its existing assignment can be changed by the authorized owner, or test a different permitted route on its own resources. The example assumes no other ready truck, no split truck tasks and no partial acceptance. Record the quantity and the feasible handover for each order. A choice between commitments belongs to the person authorized to change them. [P05, Protect Shared Capacity and Control Release](../patterns/OM.P05-protect-shared-capacity-and-control-release.md)

<a id="OM.G11:availability"></a>
## How do you establish what a stock record represents?

Trace one load from arrival to its current address. A receiving scan can start inspection, unloading or a financial posting. A usable receipt also needs the correct item and count, disposition of damage or quarantine, and a location from which the material can be retrieved. If receiving transfers it straight to a waiting line, record that route and the named recipient. Otherwise confirm putaway by matching the load to its physical storage address. A pallet travelling from rack to staging remains one pallet through both postings. Picked and staged material stays assigned until the agreed issue or handover occurs. [Warehouse & Distribution Science, §§3.1–3.2 and 4.1–4.2](../../bibliography.md#OM.G08:Warehouse-Distribution-Science-2019) · [Factory Physics for Managers, pp. 116–117](../../bibliography.md#OM.G08:Pound-Bell-Spearman-2014)

Before allocation, resolve the handling unit. An order for pieces can require a case pick, a separate broken-case pick or permission to open a sealed pack. Apply lot, revision, traceability, quality and expiry conditions together. If a customer specifies remaining shelf life on receipt, test it at the customer's date. Apply the agreed rotation rule among the lots that pass. A pallet in a blocked aisle can be physically present and still miss the required pick time.

<a id="OM.G11:replenishment"></a>
## Will moving stock solve the shortage?

Follow the first pick that cannot be completed. If the item is in reserve storage, establish whether the local route permits a full pallet to go directly to the user or requires a lift to refill the forward picking location. An internal transfer changes the two location balances and leaves the plant's total unchanged. Check available space, handling unit, travel, the lift queue and any period during which the aisle is closed to pickers. When allocating space to a popular item, compare the walking saved on ordinary picks with the space and lift trips required to keep the location supplied. A group of orders picked in one trip still needs sorting and room for incomplete orders at packing. A larger pick batch can delay the next departure even when picks per hour rise. [Warehouse & Distribution Science, §§3.3–3.5 and 7.1.1–7.1.2](../../bibliography.md#OM.G08:Warehouse-Distribution-Science-2019)

If the plant itself is short, the buyer or planner checks inventory position. In the continuous-review model it equals units on hand plus outstanding replenishments minus backorders. Identify which of these an enterprise resource planning (ERP) field already contains. For commitments on specific dates, place each eligible receipt after the inspection and placement it still requires, then apply outstanding demand in time order. An open purchase order enters inventory position as soon as it is placed. The promised kit remains short until eligible material can reach it on time. Where a withdrawal or completion returns a production authorization, identify the event chosen for that loop before sending the signal. [Factory Physics, pp. 72–73, eq. 2.19](../../bibliography.md#OM.G08:factory-physics-2008) · [Operations Science Applied, pp. 110–116](../../bibliography.md#OM.G08:Operations-Science-Applied-2026)

<a id="OM.G11:exceptions"></a>
## What if the last tray cannot be found?

Capture the item, lot, location, unit of measure and count time. Reconcile the physical count with the WMS snapshot by tracing the movements between their two timestamps. Check a neighboring address, open transfers, a late issue posting and a pack-size conversion where relevant. Recalculate the affected promises as soon as a discrepancy puts them in doubt. The person accountable for accuracy in a physical zone can coordinate the recount and cause investigation. Determine separately who may adjust the record, who may release the material and who can revise replenishment. Give each the specific discrepancy and affected order. Check subsequent counts for recurrence.

A customer return re-enters the warehouse at receipt. Record its identity and condition, the disposition decision and its destination address. Only the portion released for the next intended use enters that order's eligible stock. In routine cycle counts check both quantity and location and choose frequency using error history and consequences in that zone. [Factory Physics for Managers, p. 237](../../bibliography.md#OM.G08:Pound-Bell-Spearman-2014)

<a id="OM.G11:service"></a>
## What should the next shift count?

Use the agreed event for the question. For production supply, take every kit due at a workstation in the period and count the kits accepted there complete by need time. For customer delivery, take every order due in the period, including overdue open orders, and count those delivered complete at the agreed point by the deadline. Keep original and renegotiated dates. Report against either basis by using that same basis to select due orders and test each handover.

The stock planner may need a different answer. Suppose a three-line order requests 1, 1 and 40 pieces. One piece from each of the first two lines is issued immediately and reaches the customer on time. All 40 on the last line must wait and arrive late. Immediate unit fill is 2/42, on-time lines are 2/3, and complete orders on time are 0/1. A helpful diagnostic for the people who had to wait is the duration of their shortage. To explain a change in service, trace delays from receipt to usable stock, reserve to pick face, staging to cutoff and carrier to recipient against the actual affected orders. [Factory Physics for Managers, pp. 127–133](../../bibliography.md#OM.G08:Pound-Bell-Spearman-2014) · [Operations Science Applied, ch. 13, pp. 218–223](../../bibliography.md#OM.G08:Operations-Science-Applied-2026) · [P02, Qualify the Evidence](../patterns/OM.P02-qualify-the-evidence.md)

Leave the next shift a decision it can use. Name the order, recipient, eligible stock by address and confirmed allocation, then give the agreed handover and the latest verified timing. For an uncovered commitment, record what would change the answer, who owns that decision and when the next check is due.

<a id="OM.G11:attribution"></a>
## Attribution and source scope

Anna Lubenchenko authored this guide. The valve-cartridge shift and the three-line order are constructed examples. The dye-lot case is credited to Pound, Bell and Spearman. The warehouse layout and handling references use the selected sections of Bartholdi and Hackman's *Warehouse & Distribution Science*, edition 0.98.1. [Public bibliography](../../bibliography.md) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
