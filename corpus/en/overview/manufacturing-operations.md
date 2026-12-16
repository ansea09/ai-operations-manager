---
id: OM.G10
kind: guide
title: Manufacturing Operations
version: 0.1.7
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-13
editorial_status: published
distribution: public
topics:
  - manufacturing-operations
intended_use: Decide what quantity can enter a manufacturing operation or reach its recipient by the agreed deadline, given material, quality, resource and release conditions.
applicability:
  - A production planner, supervisor or sales coordinator needs to release an order, recover lost good output or confirm a delivery.
  - Product families share components, qualified labour, equipment, transport or downstream acceptance windows.
source_refs:
  - id: factory-physics-2008
    description: Wallace J. Hopp and Mark L. Spearman, Factory Physics, third edition, 2008. Chapters 2, 7–10 and 12–18 cover stock, capacity, variability, batching, release and delivery.
  - id: Pound-Bell-Spearman-2014
    description: Edward S. Pound, Jeffrey H. Bell and Mark L. Spearman, Factory Physics for Managers, 2014. Chapters 3–9 connect operational choices with inventory, customer service and financial consequences.
  - id: Operations-Science-Applied-2026
    description: Mark Spearman, Jeff Bell and Ed Pound, Operations Science Applied, 2026. This guide draws on chapters 3, 5–6, 9, 12–13 and 15–16 on buffer choices, replenishment, service promises and shared production capacity.
  - id: Roser-Pull-2021
    description: Christoph Roser, All About Pull Production, 2021. Section 6.7.1 distinguishes two events for returning a CONWIP card.
  - id: TENDON-TAMEFLOW-2022
    description: Chapters 11 and 13–14 supply the narrower DBR, CCPM/MOVE and protective-capacity distinctions used through the common AOM method.
relations:
  - type: explains
    target: OM.P07
    note: Checks the inputs, quality disposition and authority needed for the next manufacturing operation.
  - type: explains
    target: OM.P06
    note: Tests a proposed production constraint against ready work, starvation, blocking and competing uses.
  - type: explains
    target: OM.P08
    note: Builds a feasible use of shared equipment and people and an explicit release rule for the production boundary.
  - type: explains
    target: OM.P09
    note: Separates the feasible quantity and forecast from a delivery commitment agreed by the authorised parties.
  - type: explains
    target: OM.G11
    note: Follow finished goods into a marketplace distribution network when the promise extends to fulfillment or customer collection.
  - type: explains
    target: OM.P13
    note: Tests an operating change against accepted good output, due orders and consequences for the other families.
---

# Manufacturing Operations

A service depot asks for nine calibrated temperature recorders at its receiving bench by 16:05. All nine units are on the test cart. The answer depends on who can run two chamber cycles, when the courier closes the load and whether the depot will sign for a partial shipment. Counting finished assemblies answers none of those questions.

Use this guide when someone must promise a delivery, choose what to put on the floor, or decide which loss of good output to address. Start at the point where the decision takes effect. For a customer promise, work back from receipt. For a shift decision, find ready work that can use a real resource window. For a recurring shortage, examine the stock policy and production capacity over several replenishments. Link order lines, work orders and production lots by quantity and revision. A lot can serve several orders, and an order can draw on several lots. Follow the actual routing and acceptance rule far enough to see who bears the consequence. For a missing kit, jump to [the lot check](#OM.G10:kit). For a machine that alternates between idle shifts and late orders, start with [the shift evidence](#OM.G10:capacity).

For the maintenance policy, repair or return to use of an identified installed asset, use [Maintenance and Field Service Operations](maintenance-field-service-operations.md). Stay with this guide for the resulting production quantity, stock, release or delivery decision. A plant can need both: the maintenance plan supplies an equipment availability condition, and the production plan tests what conforming output can reach its recipient under that condition.

<a id="OM.G10:promise"></a>
## Can the depot rely on the 16:05 delivery?

Ask the recipient what counts as delivery. In this example the depot needs the nine serial numbers together, each with a valid calibration record. Dispatch must accept the sealed consignment by 15:35 for a 15:40 departure. Transit takes fifteen minutes and receiving needs ten more. A plant timestamp of 15:35 can establish dispatch readiness. The receiving record establishes whether the promise was kept. [P15, Reconcile Handoffs and Recover Orphaned Work](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md)

The chamber holds up to six recorders. Each run occupies the chamber and its qualified operator for 36 minutes, including loading and unloading. A separate packer needs three minutes per cleared recorder and can pack one rack while the next runs. All nine have serial records, the packer is available, and dispatch will accept the sealed box as soon as it is packed.

| Work in the agreed sequence | Confirmed window | Result |
|---|---|---|
| Qualify six, then pack them | Chamber and operator 13:45–14:21. Packer 14:21–14:39. | Six can go into the box. |
| Qualify the remaining three | Chamber and operator 14:38–15:14. | The packer receives the last three at 15:14, assuming they pass. |
| Pack the last three and seal the box | 15:14–15:23, with sealing included. | Twelve minutes remain before dispatch closes the load. |

The latest start for the second run is **14:50**. Work back nine packing minutes and 36 chamber minutes from 15:35. If another department needs the operator until 14:57, the chamber can sit empty while the order misses dispatch by seven minutes. Labour hours totalled across the afternoon conceal this conflict. Check the chamber and operator calendars together. The authorised planner can protect the original slot, find another qualified operator or price a courier that can still meet the depot’s window. Shipping six on the original run changes the receiving terms and needs the depot’s agreement.

Record the proposed quantity and handover, the evidence behind the forecast, the person authorised to commit and the event that reopens the decision. Here the timetable assumes all units pass and transport runs to plan. Use comparable test outcomes and actual transport and receiving times to quantify the chance of meeting the window. A feasible sequence alone gives no service percentile. While a required slot or release is pending, name the condition, its latest useful time, its owner and the next update. Include queueing before release and travel to any subcontractor or second site in the customer’s elapsed time. Preserve the original commitment when terms change. [P09, Reconcile Scope, Forecast and Promise](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md)

<a id="OM.G10:release"></a>
## What should get the next place on the floor?

With a full line, another release puts more orders into competition for the same equipment. With an empty workstation, another release can still fail to help if the job cannot reach that station ready to run. Keep two decisions visible. The production lead establishes that a particular operation has what it needs. The release rule grants permission for an eligible unit of work to enter a defined part of the plant.

Write down the entry and exit, what consumes an authorisation, how much is allowed inside, which waiting order has priority and what returns the authorisation. A station kanban can replenish a specific item after consumption. A CONWIP loop can let a different eligible order enter when capacity under the loop’s work-in-process (WIP) limit becomes free. For jobs of unequal size, a count of orders can admit very different loads. One option is to reserve expected hours at the limiting resource and update the estimate when scope changes. Make queued requests visible outside the loop with their age, workload and due dates. A line with steady internal cycle time can still offer progressively later deliveries as that queue grows. Within the loop, retain queued, blocked and returning work in the count until the defined exit. If several loops draw on one inspector or machine, check their combined load. [P08, Protect Shared Capacity and Control Release](../patterns/OM.P08-protect-shared-capacity-and-control-release.md) · [Operations Science Applied, pp. 124–131](https://bookshelf.vitalsource.com/reader/books/9781939297327/pageid/123)

Decide what happens to the card at the end. Returning it on completion releases a place while the finished item waits for collection. Protect outbound space separately if collection can stall. Returning it on withdrawal counts that wait inside the limit. A delayed collection can then stop new releases, even with idle machines. This choice matters when the customer's pickup schedule differs from the plant's production rhythm. Roser discusses these two return events in §6.7.1.

For a rush order, use an available, deliberately reserved slot or identify the order that will move back, its new completion forecast and the person authorised to accept the change. Record the bypass if someone releases it above the limit. If the waiting list continues to grow, compare incoming work with sustainable good output by family. Change the demand accepted, capacity, terms or mix with the decision maker authorized to change each condition. Raising the limit can simply put the same wait on the shop floor. [P10, Decide What Can Wait When Urgent Work Comes In](../patterns/OM.P10-admit-an-expedite-and-account-for-displacement.md) · [P21, Reconcile Portfolio Starts, Buffers and Operating Commitments](../patterns/OM.P21-reconcile-portfolio-starts-buffers-and-operating-commitments.md)

For a stable boundary over a representative interval, average WIP equals average exit rate multiplied by average time inside. Count the same unit on both sides. For example, including all serials that enter test in WIP while counting only passing serials as exits leaves scrap unaccounted for. Track scrapped units as exits for the material balance and accepted good units separately for service. For a simple repeatable line the bottleneck rate multiplied by the raw processing time gives the *critical WIP* of an ideal line without variability. Use that quantity as a reference. Select an operating limit using observed starvation, flow time, mix, variability and the service the line must provide.

First take any action the quality rule requires for the affected batch. Before changing the usual release rule or process setting in response to a single rejected batch or unexpected result, compare similar shifts and check whether an operating condition changed.

If a disturbance has already passed, a correction for it can push the next batch away from target. That batch's result reflects both the adjustment and its own ordinary variation. Correcting each new deviation can amplify the swings even when operating conditions are stable. Trace each adjustment to the first result it could have affected, allowing for the process response time. Use [OM.M12, Reactive Adjustment Can Amplify Process Variation](../models/OM.M12-tampering-amplifies-process-variation.md) to check this explanation.

<a id="OM.G10:kit"></a>
## How many can actually meet at the next operation?

Trace one order from its drawing or approved repair instruction to the point of use. Check the version, effective bill of materials, usage per unit, approved substitutions, lot restrictions, quality release, location and existing allocations. For interdependent parts, test whether compatible quantities will reach the same place before the resource window closes. Record the specific shortage and the operation it prevents. Work with an independent result may still be eligible. Assembly or final test can need every branch of the route.

For example, a rebuild uses three matched friction discs from one heat lot per clutch. The stockroom has thirteen released discs from heat A, three already assigned elsewhere, and two free from heat B. Dividing the twelve free discs by three suggests four clutches. The lot rule permits only three sets from A and none from B. The production lead can release three rebuilds if the routing and release rule permit a split and the remaining parts and resource window are ready. A fourth could use one more released disc from heat B. Using heat A would take two discs already reserved for the other order. A change to the matching rule requires approval. Give both quantities and due times to the person who can resolve the claim. An unapproved substitution, a purchase order or a receipt awaiting inspection cannot close that shortage. [P07, Prepare and Admit Work Proportionately](../patterns/OM.P07-prepare-and-admit-work-proportionately.md)

For interchangeable components with fixed usage, take the smallest whole-number quotient of free usable pieces to pieces required across the bill. Matching and exclusivity constraints may reduce it further. Reconcile work already issued to the job as well as free stock, so a booked transfer is neither lost nor counted twice. A release for a subassembly has its own recipient and acceptance condition. The parent order remains open until the complete configuration can be accepted. For a coating mix, resin or another bulk material, trace mass or volume through yield and loss by lot. Check minimum charge and whole-batch quality release before treating a fraction as independently transferable. For line-side supply, check the released lot at its actual address, allocate competing reservations once and schedule the picker, lift and cart before the line's need time. Verify kit acceptance at the workstation. If the dock and line need the same lift, schedule both on one calendar and identify the commitment exposed by each sequence. For the onward journey of finished goods sold through a marketplace, follow the order into [Marketplace Fulfillment and Pickup Networks](marketplace-fulfillment.md).

<a id="OM.G10:demand"></a>
## Which stage should the plant complete before the order arrives?

Find the last production stage at which different orders can still use the same output. Stock there can protect several customer configurations. Beyond it, the plant may be financing an item that only one buyer can use. Set the policy by family, demand pattern, shelf life, obsolescence exposure and time the customer will allow. One site can apply several policies along a single route. Agree who carries advance stocks made obsolete by a revision, and which service classes have first claim on scarce stock or capacity.

| What the plant can prepare | Decision when demand arrives |
|---|---|
| **Make to stock.** Hold released finished units where demand can draw them. | Calculate which units can actually be allocated by the required date. Project competing issues, confirmed receipts and their availability after inspection. |
| **Assemble to order.** Pool common components or modules before the final configuration is known. | Establish compatible sets and reserve finishing, testing and dispatch capacity for the mix sold. |
| **Make to order.** Prepare generic material, routing knowledge or supplier and machine capacity. | Check the specified order against material availability, the external order queue and the remaining route. |
| **Engineer to order or repair of unknown extent.** Prepare a design or diagnostic capability and a means of obtaining long-lead items. | First commit to the engineering review, teardown or inspection result the customer can use. Reassess parts, route, quote and authority when that result establishes the scope. |

For replenishment, the elementary continuous-review inventory position is on-hand stock plus outstanding replenishment orders minus backorders. For the next issue, use released, compatible, physically accessible stock after other claims. Map reservations and backorders to what the local system has already deducted. A replenishment order can move the inventory position today and still contribute nothing to a shift starting tomorrow.

<a id="OM.G10:buffers"></a>
## Which combination of stock, time and capacity protects the delivery?

Choose protection from the promised service and the production route. *Operations Science Applied* distinguishes inventory, time and capacity as ways to absorb variability, then checks the combination against service and cost. The choices differ between repeat goods made to stock, common modules configured to order and a prototype whose design is still changing. Advance modules can protect several configurations; final assembly, calibration and dispatch still need their own usable windows.

| Protection | What must be available | Decision and boundary |
|---|---|---|
| **Material or finished-goods stock** | Released, compatible, accessible quantity at the needed place, with competing claims accounted for. The protection depends on demand during the complete replenishment lead time. | Choose where common stock can protect service without excessive cash, space or obsolescence cost. Not every stocked unit is safety stock; quarantine and an outstanding purchase order cannot supply today's operation. |
| **Prepared-work buffer before a constraint; DBR in that arrangement** | Useful eligible lots or kits ready for the constrained operation, with current routing, quality disposition and the resources required to start. | Protect the constraint from input starvation. Size by meaningful quantity or workload coverage and timely replenishment; a pile of incomplete kits does not protect its window. |
| **Time margin; CCPM/MOVE where that control is used** | Margin along a feasible route to the promised receiving event, including test, pack, transport and receipt. A project or MOVE buffer is managed with progress and response, beyond merely quoting a longer lead time. | Decide how much delay the route can absorb and when recovery must start. The margin does not supply another operator, machine cycle or departure. |
| **Capacity reserve** | Qualified labour, equipment, maintenance support or transport that can act in the same required window. | Recover variation or peaks without displacing an unaccounted-for commitment. TameFlow protective capacity on nonconstraints can replenish the constrained operation's input; not all nominal unused machine-hours are usable reserve. |

In the [depot sequence](#OM.G10:promise), the box is planned to be ready at 15:23 and dispatch closes at 15:35. That leaves twelve minutes of margin before dispatch; the 16:05 receipt still requires the booked departure, transit and receiving time. If the second chamber run starts seven minutes late with all other conditions unchanged, packing finishes at 15:30 and only five minutes remain. If the operator is available only at 14:57 rather than 14:38, packing finishes at 15:42 and misses the cutoff. More finished assemblies on the cart cannot replace that qualified operator window. Calling the twelve-minute gap a CCPM buffer would require an actual project-buffer arrangement and its progress/response rule.

For replenishment, include ordering, manufacture, transport, inspection and release in the time until stock becomes usable. Stock in transit contributes to inventory position under the chosen convention, but is not eligible material at the workstation. A high total fill rate can hide a repeatedly missing low-volume component. Check the compatible set needed for assembly, not only each component's average availability. Shared supplier delays can also defeat an independence assumption. [P07, Prepare and Admit Work Proportionately](../patterns/OM.P07-prepare-and-admit-work-proportionately.md)

For a make-to-order or repair route, prepared generic material and diagnostic capability can help before the exact job is known. A finished bespoke item cannot safely be assumed substitutable for a future request. A planned extra shift becomes protection only when the required skills, machines, materials and receiving support coincide. Regular subcontracted production belongs in the baseline capacity account; any additional recovery window needs its own availability check.

When protection is repeatedly exhausted, inspect replenishment delay, kit completeness, returns, setups, mix and the actual qualified calendar before adding stock or extending every due date. Compare earlier transfer of eligible material, smaller transfer batches, less rework, usable reserve and changed stock levels against good accepted output, waiting before release and affected deliveries. Common stock ties up cash and space; a capacity reserve has staffing and opportunity costs; a longer quoted wait may lose the order. Do not transfer a particular queueing approximation, target utilisation or cost balance from the book to an unlike route. Use [P08's operating rule](../patterns/OM.P08-protect-shared-capacity-and-control-release.md#OM.P08:make-each-buffer-s-operating-rule-explicit) to set a response that can finish before the protection is needed.

<a id="OM.G10:capacity"></a>
## Which lost minutes can become accepted output?

Reconstruct a representative shift at the resource suspected of limiting output. For each interval establish which job was physically ready, which qualification or asset it needed, what ran and whether downstream could take the result. A line that misses its target can contain an idle constraint, a busy nonconstraint and a full transfer lane at the same time.

| Shift evidence | Discriminating check | Decision supported |
|---|---|---|
| Idle machine, urgent orders upstream | Follow the missing released kit, tooling, operator or routing instruction to its first available time. | Protect its arrival or remove that dependency, then observe how many good units the machine can complete. |
| Completed units cannot leave | Inspect the output lane, receiving shift, carrier, inspection release and storage space. | Restore acceptance or transfer and check for downstream accumulation. |
| Ready queue persists while the machine runs | Convert the due mix and all expected visits into minutes. Check operator overlap and the next constrained resource. | Test shorter setups, qualified coverage, another routing or capacity for this mix. |
| Work appears to finish twice | Trace serials through first pass, failure, disposition, repair, retest, scrap and acceptance. | Add return visits to the correct resources and separate first-pass yield from final accepted yield. |

For a concrete load check, suppose a test bench receives 80 fresh devices. Sixteen are expected to need exactly one repeat test. At seven minutes per visit, testing needs 672 bench minutes, before changeovers and downtime. If rejection can recur independently with probability 0.20 at every visit and every reject returns, the expected load is instead 80 × 7 ÷ (1 − 0.20) = 700 minutes. If some units are scrapped, measure exits and replacement demand under the actual policy. If a failure returns for repair at another station, charge that station the repair minutes as well. Use the model that matches the recorded path.

Compute workload separately for each machine, skill and time interval. Sum processing over visits, add setups for the actual sequence, and deduct breaks, maintenance and other commitments from the capacity actually available. Account for failures or other losses once, either in effective times or in available capacity. Check whether a standard is per unit started or per good unit accepted and when it was last observed. Distinguish unattended machine time from work requiring the operator throughout. A continuous cycle needs an unbroken equipment window and qualified cover for any required loading or unloading. Compare required with available minutes, then place coupled operations on the same calendar. Near full use, variation in arrivals, processing and repairs can lengthen queues sharply. Treat a calculated overload and a snapshot of utilisation as hypotheses until changing the suspected loss improves good output for the recipient. [P06, Discriminate the Operating Constraint](../patterns/OM.P06-discriminate-the-operating-constraint.md) · [P08, Include Future Visits Before Deciding the Next Start](../patterns/OM.P08-protect-shared-capacity-and-control-release.md#OM.P08:include-future-visits-before-deciding-the-next-start)

<a id="OM.G10:batch"></a>
## How much should run together, and how much should move together?

A coating line owes 48 blue and 48 grey pieces per shift. Coating takes 2.5 machine minutes per piece. Each run, including the first, uses 18 minutes for cleaning and setup. There are 312 usable machine minutes. If alternating runs are required and both colours must be completed in the shift, the lot policy changes the load even though demand stays the same.

| Pieces per run | Runs | Machine minutes required | Consequence |
|---:|---:|---:|---|
| 8 | 12 | 240 + 216 = 456 | This mix cannot fit. |
| 24 | 4 | 240 + 72 = 312 | Even a small interruption carries work into the next shift. |
| 48 | 2 | 240 + 36 = 276 | There are 36 minutes left for variation. The second colour starts later. |

The next station can take trays of six while the coating line continues in the same colour. Ignoring transport time, the first tray becomes eligible 33 minutes from the start of setup. Waiting for the whole 48 takes 138 minutes. Check that each tray can be released and traced independently, a handler can make the trips and the receiving station has space and someone to use the earlier delivery. A whole-lot quality hold removes this particular gain. For a simultaneous process such as the test chamber, every rack uses the full cycle even when partly empty. Waiting to fill a rack also costs time.

For repeat demand, compare the extra cost per order or setup with holding cost. In the elementary economic order quantity (EOQ) model, annual demand D, incremental order cost S and annual holding cost H per unit give Q = √(2DS/H). It assumes stable demand and an immediately received replenishment lot. With finite in-house production rate p above demand rate d, the economic production quantity (EPQ) uses the factor (1 − d/p) in the holding-cost denominator, with d and p expressed over the same time unit. Treat these as candidate lot sizes. Test machine and storage limits, cash, shelf life, supplier packs, finite labour, competing families and the recipient’s deadline. Allocated overhead that stays the same when one setup disappears is a poor estimate of S. In the Yankee Carpet example, a larger run on a heavily used resource reduced setup load and the model predicted shorter cycles for the system. The book reports a scenario comparison on pp. 140–141. The service and cost effect at another plant requires that plant’s mix and a measured trial. [Operations Science Applied, pp. 133–141](https://bookshelf.vitalsource.com/reader/books/9781939297327/pageid/132)

<a id="OM.G10:review"></a>
## Did the recipient get a better result?

Build the review from the commitment register and the receiving evidence. If eighteen orders were due, fourteen arrived complete on time, two arrived late and two are still overdue, service against the original terms is 14/18, or 77.8%. Reporting 14/16 from completed deliveries would hide both open failures. Keep the due cohort and original terms, then show how performance looks against any agreed revisions. A partial shipment counts toward a unit measure if the contract allows it. For a complete-order measure the outstanding balance keeps that order open. [P04, Qualify the Evidence](../patterns/OM.P04-qualify-the-evidence.md)

Use the measure that answers the buyer’s question. Immediate unit fill measures demanded units supplied at the agreed point without waiting. Cycle service counts replenishment cycles without a stockout. Backorder quantity and age show how much unserved demand remains and for how long. The fraction of time without a backorder answers yet another question. Report accepted good output alongside gross completions, first-pass yield, internal WIP and the external wait. Break down the change by family and receiving window, including orders that lost a slot to the trial.

For the coating trial, changing from 24 to 48 pieces reduces setups but can delay grey. Agree with both recipients what needs to arrive, compare representative shifts with similar demand, and count handling trips, overtime, scrap, stock held and missed receipts. Keep a change when the service gained is worth its cost and the effect on other commitments is acceptable to their owners. Freed minutes have commercial value only where someone can use them. For an investment decision, identify saleable extra output, the costs that change and when cash will be paid or received. Reopen the choice when the mix, receiving window, rework path or available skills change. [P12, Compare Service and Fallback Options](../patterns/OM.P12-compare-service-and-fallback-options.md) · [P13, Test a Practice Change and Decide What to Keep](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md)

<a id="OM.G10:attribution"></a>
## Sources and attribution

Anna Lubenchenko authored this AOM guide. The depot, clutch, bench, coating and service calculations are constructed examples. Wallace J. Hopp and Mark L. Spearman’s *Factory Physics*, third edition (2008), provides the stock model (ch. 2), flow bounds, buffering and batching (chs. 7–9), pull (ch. 10) and quality mechanisms (ch. 12). Edward S. Pound, Jeffrey H. Bell and Mark L. Spearman’s *Factory Physics for Managers* (2014), ch. 7, pp. 248–251, connects orders waiting for release to quoted lead times and capacity decisions. Mark Spearman, Jeff Bell and Ed Pound’s *Operations Science Applied* (2026) supplies the buffer, replenishment and production-control contributions from chs. 3, 5–6, 9 and 12–13, with the shared-route applications from chs. 15–16. Steve Tendon's *The Book of TameFlow* (17 January 2022), chs. 11 and 13–14, supplies the narrower DBR, CCPM/MOVE and protective-capacity distinctions used through P08. Christoph Roser’s *All About Pull Production* (2021), §6.7.1, supplies the comparison of card-return events. [Public Sources and Attribution](../../bibliography.md) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
