---
id: OM.G12
kind: guide
title: Maintenance and Field Service Operations
version: 0.3.0
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-02
editorial_status: published
distribution: public
topics:
  - maintenance-field-service
intended_use: Decide which maintenance intervention, service visit or asset restoration can proceed or be promised, given the asset's required function, current evidence, qualified resources and return-to-service conditions.
applicability:
  - A maintenance planner, service coordinator or asset operator must maintain or restore a physical asset in its actual operating context.
  - Planned and corrective work share technicians, spares, tools, site access, travel or permissible intervention windows, in the field or a service depot.
source_refs:
  - id: FPF-MNT-9d38fbf
    description: Maintenance Engineering and Management, MNT.2, MNT.4, MNT.5, MNT.6, MNT.7, MNT.10 and MNT.11, supplies policy selection, condition interpretation, intervention readiness, bounded recommendations, complete intervention windows, qualification and return to use. The profile adapts these distinctions to service coordination.
  - id: FPF-OPS-MAINTENANCE-9d38fbf
    description: Operations Management Principles Framework, OPS.6, OPS.8, OPS.10.2, OPS.11.1, OPS.13, OPS.15.1 and OPS.18, supplies case continuation, next-operation readiness, feasible resource windows, connected operating models, commitments, event-defined measures and recovery evidence.
  - id: factory-physics-2008
    description: Chapter 8, section 8.4.2, printed pages 272–275, explains why equal long-run availability can conceal different disruption and protection needs under the stated outage model.
  - id: TENDON-TAMEFLOW-2022
    description: Chapters 9 and 14, printed pages 134–136 and 225–228, supply incomplete-join and preparation mechanisms and distinguish protective from excess capacity. This guide uses next-operation readiness and actual service-response conditions, not a universal full-case kit or utilization rule.
  - id: ZABELLE-BUILT-TO-FAIL-2024
    description: Selected passages on functional-system completion, production release, preparation and rehearsal, supply horizons, modular provision and commercial consequences support the field-service adaptations and constructed examples. Project-reported outcomes do not supply maintenance effect estimates.
  - id: Operations-Science-Applied-2026
    description: The complete local dossier supplies conditional additions on repair workload, joint kit readiness, replenishment, operating-policy discrepancies, qualified capacity lead time and the cash needed during a stock-policy transition.
  - id: AOM-DECISION-DPF-0.6-SERVICE
    description: Selected Decision Making DPF methods support actual recipient criteria, feasible alternatives and provision for a useful next action; sufficient existing evidence remains usable.
  - id: AOM-MARKETING-DPF-0.3-SERVICE
    description: Selected Marketing DPF methods connect the customer's useful result and participation to a feasible service offer and available assistance.
  - id: AOM-FINANCE-DPF-0.3-SERVICE
    description: FDP.01, FDP.03 and FDP.04 distinguish the paying party, dated usable funds and economic comparison from funding of a particular service step.
  - id: AOM-MONETIZATION-DPF-0.6-SERVICE
    description: Selected Monetization DPF methods connect service provision, effective terms, parties, payment and remaining duties after diagnosis, replacement or completion.
  - id: AOM-ECONOMICS-DOSSIER-2026
    description: The Economics research dossier supplies a source map for the commercial contribution, separately from the current FPF ECO publication.
  - id: GROMOV-TOLOLAEVA-OBLIGATIONS-2025
    description: The obligations dossier supports distinctions among parties, performance, changed terms and remaining duties; the service cases use their stipulated arrangements rather than general legal rules.
  - id: PHILLIPS-PRICING-2021
    description: The pricing dossier supports conditional customer commitments and the difference between a proposed service offer and already accepted terms.
  - id: FPF-SERVICE-CHOICE-9d38fbf
    description: Selected PSDA and MKT methods support an attainable choice and the contributions the customer can actually supply.
  - id: FPF-FIN2-9d38fbf
    description: FIN.2 supports the dated account and actual availability of money, with advances and remaining settlement counted once.
  - id: FPF-ECO-SERVICE-9d38fbf
    description: ECO.1 and ECO.5 support comparison of real alternatives and conditional consequences, preserving the obligations and means that make an option attainable.

relations:
  - type: explains
    target: OM.P09
    note: Compare complete service and fallback arrangements with recipient effort, actual changes in expense, funding dates and remaining obligations.
  - type: explains
    target: OM.P10
    note: Change an operating or replenishment rule when the identified discrepancy warrants it, preserving current service and the transition needed to apply the new rule.
  - type: explains
    target: OM.P04
    note: Establish readiness for the next diagnostic, repair or verification operation without requiring its future result in advance.
  - type: explains
    target: OM.P05
    note: Fit technicians, tools, compatible parts, travel and site access into one feasible arrangement while preserving reserve and known return work.
  - type: explains
    target: OM.P06
    note: Separate a visit or diagnostic commitment from a supported promise of restored asset function.
  - type: explains
    target: OM.P07
    note: Account for the planned work and recovery displaced by an urgent field intervention.
  - type: explains
    target: OM.P12
    note: Carry the asset's current condition and accepted next responsibility across field, depot, supplier and operating handoffs.
  - type: explains
    target: OM.P18
    note: Interpret a maintenance signal and distinguish performed work, qualified function and the conditions for resuming use.
  - type: explains
    target: OM.P15
    note: Connect work orders, shared resources, returned modules and qualification to the receiving restoration result.
  - type: uses_model
    target: OM.M03
    note: Test whether work released upstream creates future demand or waiting at a shared maintenance or qualification resource.
  - type: uses_model
    target: OM.M13
    note: Investigate whether reporting or commercial consequences change work selection or recording, while retaining rival explanations.
  - type: explains
    target: OM.P02
    note: Keep requests, visits, asset downtime, restored functions and repeat work distinct in service measures.
---

# Maintenance and Field Service Operations

A technician is free tomorrow, but the reported fault is preliminary and the replacement part has not been matched to the installed unit. What can the service coordinator promise: a call, an inspection, a repair attempt or restored operation? Start with the physical asset and the function its recipient needs. Asset restoration requires evidence that the required function is available under the relevant operating conditions. A booked service visit establishes a different commitment.

Use this guide for planned maintenance, preventive or condition-based maintenance, breakdown response, equipment repair and field service across an installed asset base. It applies to onsite and depot work. The coordinating decision is what work can proceed, what service can be promised, which obligations compete and what establishes return to use. Equipment-specific engineering procedures and the actual operating authority supply the technical intervention, acceptance and permission conditions.

<a id="OM.G12:scope"></a>
## Which asset and function does this service owe its recipient?

Identify the asset, its location, configuration and relevant duty. A pump may run while failing to supply the required flow at pressure. A replacement module can pass a bench check while the installed assembly remains unavailable. Record the observed condition and the function at issue, including any currently permitted restricted use. Keep the service request, work order, visit and physical asset linked without treating them as the same object. One request can need several visits; a visit can inspect several assets.

Recover the agreement's actual result and clock. A response within four hours, arrival within four hours and restored function within four hours are different promises. The recipient may also need a diagnostic report, an inspection result or a replacement unit by a specific time. Use those results when they are what was requested; do not turn every inspection into a restoration obligation. A narrower next-step commitment leaves any existing restoration obligation visible until the authorized parties revise it.

The required function can belong to a connected system spanning several assets, sites or work orders. **Constructed system-restoration case:** a pump repair, drive check and valve task are each complete, but the recipient needs delivery through the connected circuit at its stated duty. Link those results to the evidence needed for that joint function. Their separate completion does not establish it. An applicable engineering basis may already relate the component evidence to the system claim; use it where sufficient and preserve any separately required test. A contract for one component remains that narrower obligation. Accept a separately usable part when its actual technical and agreement conditions allow it. This adapts the construction distinction between progress by area and commissioning by functional system. [Built to Fail, PDF pp. 175–176](../../bibliography.md#OM.G08:ZABELLE-BUILT-TO-FAIL-2024)

Choose the profile by the operating decision. For producing and delivering quantities of conforming goods, use [Manufacturing Operations](manufacturing-operations.md). For an installed machine's maintenance policy, intervention or return to use, remain here even when that machine is inside a factory. Its outage can feed the production plan without replacing that plan. For software changes and restoration of an IT service, use [Software Operations](software-operations.md). For goods moving through a seller, warehouse, carrier and pickup network, use [Marketplace Fulfillment and Pickup Networks](marketplace-fulfillment.md). A mixed case can need more than one guide for its different receiving results.

<a id="OM.G12:service-terms"></a>
## Who owes which service, and what changes its terms?

Where the distinction affects the decision, identify the customer or receiving operator, the party that owes the result, the actual performer and the payer. A provider can send a partner's technician while retaining its obligation to the customer. Assigning a work order or receiving a third party's payment does not by itself establish transfer or fulfillment. When a permitted transfer has taken effect, record its actual scope and residual duties. For an internal maintenance team, use the enterprise's actual assignments, service arrangements and spending authority; a commercial contract is not a prerequisite for routine internal work.

A new diagnostic finding changes what work is technically needed. It does not by itself establish the customer's agreement to a changed result or additional price. Use the applicable terms and any existing discretion or agreed allowance. A replacement already included in that scope can proceed when its other conditions hold. Work outside that scope remains a proposed change until the stipulated acceptance or other effective mechanism occurs. Return the finding, the current obligation, the work already permitted and the specific change still needed; do not require another approval where existing authority is sufficient. [Obligations source](../../bibliography.md#OM.G08:GROMOV-TOLOLAEVA-OBLIGATIONS-2025)

For a service period, distinguish a particular repair, scheduled inspections, access to support, maintained response capability and a promised asset function. The payment cycle does not define the provision. **Constructed coverage case:** the supplied agreement buys a qualified response available within four hours throughout the covered period. No calls occur. Check whether that capability was actually maintained; the absence of repairs does not establish nonperformance, and payment alone does not establish readiness. If a quarterly inspection is also due, unused callout capacity does not fulfill it. Retain covered assets, conditions, required provision and evidence for each distinct undertaking. Price and terms for new offers can be reconsidered without silently changing accepted service. [Monetization contribution](../../bibliography.md#OM.G08:AOM-MONETIZATION-DPF-0.6-SERVICE)

<a id="OM.G12:restoration-flow"></a>
## What must the whole route deliver before more work starts?

When visits or repairs increase without a corresponding receiving result, trace one consequential service case through diagnosis, provision, intervention, qualification and hand-back. Include external work, joins and returns that affect that result. A case may branch or reuse sufficient evidence rather than perform every named operation. Identify what each transition needs, what it produces, its resources and the event that makes the result usable. Use [P15, Reconstruct the Operating Arrangement](../patterns/OM.P15-reconstruct-the-operating-arrangement.md) when the existing account cannot answer this question; a current adequate account needs only the affected check.

For a continuing service or fleet, separate scheduled incoming work, unscheduled failures, additional work discovered during dismantling and repeat visits. A known arrival date does not establish the repair scope. Translate the supported mix and possible branches into demand on the actual specialties, bays, tools and qualification steps, including accepted later work. Total visits or revenue do not establish those resource hours. Keep accepted service commitments separate from prospective contracts. A supported prospect can inform preparation and capacity scenarios without establishing an accepted obligation or guaranteed receipt. Retain scenarios when diagnosis or demand is open; use a sufficiently known route directly when it is settled. The useful product is the affected resource demand and its basis, not a compulsory fleet model for a single visit. [Operations Science Applied: workload](../../bibliography.md#OM.G08:Operations-Science-Applied-2026)

One candidate explanation is that additional repair crews finish more mechanical work while the same qualified testers must receive every repair. If ready testing demand exceeds their usable windows, work accumulates before restoration. More dispatches need not change the receiving output. But if those tests await configuration records, an eligible load or operator access, an extra tester may leave the delay unchanged. Recover readiness and resource occupation before selecting the intervention. [M03, Shared Capacity, Active Work and Waiting](../models/OM.M03-shared-capacity-active-work-and-waiting.md)

Before admitting discretionary starts, include later resource visits already implied by accepted work, corrections and current commitments. Compare a changed release rule with qualified additional provision, better preparation or a different feasible route. Retain blocked cases and their original waiting boundary; moving them off a board does not remove unfinished obligations. Check whether less released work would leave the limiting operation without ready inputs. No fixed work-in-progress limit follows from the book, and an authorized urgent protective response must retain its required timing. [P05, Protect Shared Capacity and Control Release](../patterns/OM.P05-protect-shared-capacity-and-control-release.md)

Return the affected case route, next operation, needed provision and receiving implication. Record the evidence that would reopen the explanation. This extends *Built to Fail*'s reported fabrication/installation and drilling/completion cases to maintenance; their project outcomes do not prove this service team's bottleneck or the effect of its proposed release rule. [PDF pp. 208–210 and 294](../../bibliography.md#OM.G08:ZABELLE-BUILT-TO-FAIL-2024)

<a id="OM.G12:policy"></a>
## Should we intervene now, plan maintenance or continue observing?

Start from the function, failure mechanism, consequence and current technical requirement. Compare only choices that the asset's conditions permit: an immediate corrective intervention, a scheduled preventive task, a condition-based intervention, an inspection, a supported restriction, replacement or continued operation. An urgent protective rule already applicable to the observed condition can determine the next action. A generic ranking in which predictive maintenance is always superior cannot make this choice.

A scheduled task needs grounds that its timing and method address the relevant deterioration. A condition-based policy needs an observable indication and enough time to interpret it, obtain the necessary provision, access the asset, intervene and verify the result before the protected function is lost. Running to failure is an admissible option only where the actual consequences, recovery provision and governing conditions allow it. If those engineering grounds are missing, obtain the specific result from the qualified provider; a cost comparison alone cannot supply it. [Maintenance policy basis](../../bibliography.md#OM.G08:FPF-MNT-9d38fbf)

**Constructed warning-window decision.** For one specified failure mode, the supplied engineering result establishes at least eight elapsed hours between a detectable indication and loss of the required function. It also establishes that the chosen check can detect that indication under the intended duty. A supported upper bound of five hours covers interpretation, mobilization, parts, intervention and verification after detection. In this constructed case, the permitted histories include this joint sequence: an indication appears just after a check and remains detectable, the next check occurs six hours after the previous check, the subsequent response takes five hours, and the required function is lost eight hours after indication onset. The response finishes almost eleven hours after onset and therefore misses that loss. This jointly attainable sequence disproves a claim that the six-hour check policy protects every admitted sequence; the separate bounds alone would not establish that counterexample. It does not prove that every intervention will be late.

If checks can actually occur at most two hours apart, the same five-hour response finishes within seven hours under these supplied bounds, leaving at least one hour. Before selecting that policy, fit the checks and response into the real calendars and confirm that their detection and duration bounds still apply. No probability is inferred. If access is unavailable overnight or two failures compete for the same reserve technician, the five-hour response may no longer hold. Compare an earlier planned intervention, different support or another permitted operating condition when the monitoring arrangement cannot protect the function.

Compare the whole feasible alternative: planned downtime, specialist and operator work, spares, support, service loss, displaced commitments and consequential payments. When uncertain failures change the choice, retain supported scenarios or obtain an applicable reliability estimate. Do not invent a failure probability to fill a spreadsheet. [P09, Compare Service and Fallback Options](../patterns/OM.P09-compare-service-and-fallback-options.md)

<a id="OM.G12:diagnosis"></a>
## What can we establish before promising the repair?

Use current observations to select the next diagnostic result that can change the intervention, its scope or the promise. Separate a reported symptom from a confirmed cause. An inspection can identify the installed revision, discriminate a sensor fault from a mechanical failure or establish the extent of damage. Name the procedure, qualified performer, accessible inputs and expected result for that check. If the existing evidence already supports the required action, reuse it. A complete root-cause account is unnecessary when the plausible explanations support the same sufficiently grounded, permitted correction.

For the opening case, a technician may be able to perform an authorized remote diagnosis or onsite inspection while part compatibility is still unresolved. The coordinator can confirm that diagnostic result and its feasible time if the required conditions are settled. A promise of restored operation still depends on the repair scope, provision and verification route. If one explanation requires a different part or intervention authority, obtain the observation that distinguishes it before relying on the corresponding repair plan.

Return a usable diagnostic finding: the identified asset and evidence, what the finding supports, the remaining consequential uncertainty, the next permissible operation and its receiving use. A changed diagnosis reopens dependent parts, competence, access, duration, cost and promise decisions. Preserve completed observations and unrelated valid reservations. A successful diagnostic task does not establish that the asset's present condition has changed. [P14, Select a Method and Prepare the Next Step](../patterns/OM.P14-select-a-method-and-prepare-the-next-step.md)

<a id="OM.G12:service-choice-and-money"></a>
## Which service arrangement can the recipient use and the provider fund?

Where several permitted arrangements remain, compare the useful result, timing, relevant full price and terms, preparation, transport, participation and remaining work. Keep the receiving operator's consequences and the provider's consequences identifiable. Restoring the customer's production can have value without being the maintenance provider's own revenue. An internal choice can use the enterprise's operating criteria rather than a sales margin.

Establish whether the customer or operator can supply the required contribution and what help is actually available. **Constructed service-choice case:** a depot can perform the qualified repair, but the offer requires the customer to transport equipment and the customer has no suitable vehicle. Clarifying the instruction does not supply transport. Compare available collection and return, a permitted onsite arrangement or other feasible assistance. If the customer has the required means, understands the terms and prefers self-delivery, use that ordinary route. A provider's saved time does not establish that the transferred work is feasible or useful for the customer. The comparison alone creates no additional trial or approval. [Decision Making](../../bibliography.md#OM.G08:AOM-DECISION-DPF-0.6-SERVICE) · [Marketing](../../bibliography.md#OM.G08:AOM-MARKETING-DPF-0.3-SERVICE)

Compare the complete economic alternatives over a common relevant horizon. A module exchange may change removal and transport, replacement provision, installation, qualification, repair of the returned core, repeat work and the remaining service obligations. Include payments, refunds or compensation only where their actual conditions apply. Count a change once and preserve uncertainty where it changes the preference. Freed technician time can support another feasible use or protection while salary remains payable; call it a cash saving only when the payment can actually be avoided. An exchange with a more expensive part can still be a supported choice when its achievable service and complete consequences justify it. A favorable comparison supplies neither technical permission nor agreement to a new customer charge. [P09, Compare Service and Fallback Options](../patterns/OM.P09-compare-service-and-fallback-options.md) · [Economic contribution](../../bibliography.md#OM.G08:FPF-ECO-SERVICE-9d38fbf)

Where procurement, shipment or mobilization depends on an earlier payment, establish the paying party, amount, deadline and funds usable then. An approved budget, a customer's promise or reimbursement after acceptance does not supply that earlier money. An indemnity or recovery from a partner is a separate claim with its own conditions and timing. Obtain a supported payment arrangement, revise permitted timing or choose another feasible provision. An adequate existing credit or payment arrangement settles that condition; no universal advance requirement follows. This check does not delay independently authorized protective work whose own conditions hold. For an advance credited against the price, retain the remaining settlement rather than counting the advance and full price as separate receipts.

**Constructed funding case:** a supported exchange needs a supplier payment of 100 before dispatch. The paying provider has 80 usable then after its other obligations; a customer receipt of 200 is due after acceptance. With no additional reserve or costs in this example, the earlier shortfall is 20 despite the later positive difference. An agreed advance of 30 within that same price, actually usable before dispatch, gives **80 + 30 − 100 = 10** at dispatch and **10 + 170 = 180** after settlement. If the advance arrives after dispatch must occur, it does not close the earlier gap. The example establishes neither permission to spend nor any extra qualified capacity. Return the selected service, customer contribution, dated funding condition and affected obligation in the existing record. [Finance DPF](../../bibliography.md#OM.G08:AOM-FINANCE-DPF-0.3-SERVICE) · [FIN.2](../../bibliography.md#OM.G08:FPF-FIN2-9d38fbf)

<a id="OM.G12:readiness"></a>
## Is this next operation ready for a useful visit?

Define readiness for the particular operation. Diagnosis, dismantling, repair and functional qualification can need different inputs and permissions. Do not require the functional evidence that a test is intended to produce as a precondition for that same test; its other applicable prerequisites still apply. Conversely, a free technician and a dispatched part cannot establish readiness when the site will not admit either. Use the existing work order or service plan to hold the conditions that actually matter.

| Condition for the selected operation | What the coordinator establishes |
|---|---|
| Identified scope and technical basis | Asset identity, installed configuration, current finding and the applicable diagnostic or intervention method. |
| Qualified people and usable time | The named technician or eligible team, required competence, actual availability, necessary assistance and any protected work sharing that person. |
| Suitable parts and tools | Compatible and usable items, their current location, competing reservations, required tool capability and applicable calibration or inspection status. |
| Access and permissible intervention | Site contact, access and asset-release window, operating restrictions and the permission the particular work requires. |
| Travel and physical transfer | Time to obtain the kit, travel to the site, gain entry, move the asset or return it from a depot, where these are needed. |
| Result and receiving use | What the operation produces, how it will be checked, who needs the result and how the case can continue if the expected finding changes. |

**Constructed spare allocation.** A depot shows four modules of the required revision. One is quarantined and two different modules are reserved for earlier repairs. One is eligible for the new job, provided it is accessible and its condition meets the intervention's requirements. Two new jobs cannot both claim that one module. An incoming module covers the second only if its compatibility, receipt and release for use occur before that job needs it. If the two new jobs need different revisions, the total of four says even less about their readiness.

For repairable spares, distinguish the serviceable pool, an installed module, an item returning to the depot, inspection, repair and release back to the pool. A returned core is not another usable spare until its required disposition is established. Retain the return and replacement links so one transfer is not counted twice. A reservation can protect a part but cannot create the technician's access window. Continue independent, useful preparation when its own conditions hold. [P04, Prepare and Admit Work Proportionately](../patterns/OM.P04-prepare-and-admit-work-proportionately.md)

Separate three supply decisions: securing future availability, reserving eligible provision and assembling the kit for a confirmed next operation. An order for a long-lead component can be necessary before the repair scope is fully settled; retain the assumptions, commitment and change conditions that make that order useful. A reservation identifies which suitable item is claimed. Kitting brings the required items together at the place and time where the particular operation can use them.

Choose what to hold with a technician, at a depot or with a supplier from response requirements, replenishment time and reliability, configuration variety and handling burden. A remote stock balance cannot protect a visit that needs the part before it can arrive. Conversely, assembling every possible repair kit early can tie up scarce parts and create obsolete kits as findings change. When diagnosis, revision or access changes, inspect the affected kit and reservation; preserve still-valid provision and useful independent work. A ready diagnostic operation need not wait for its eventual repair kit. The Heathrow supply example motivates this separation, but its daily horizons, consolidation centers and reported performance are not universal service-network rules. [Built to Fail, PDF pp. 224–231](../../bibliography.md#OM.G08:ZABELLE-BUILT-TO-FAIL-2024)

For a repair needing a complete kit or converging component results, check joint readiness at the actual time of use. A high demand-weighted fill rate can hide a frequently missing low-volume critical item. Good average component turnaround can likewise hide the final component that prevents assembly. Retain the required items and results, their needed dates, shared causes of delay and the consequential missing element. Individual item service measures do not establish the probability of a complete kit; multiplication requires appropriate marginal probabilities for the same readiness event and justified independence. Suitable joint observations can instead support a claim within their coverage. **Constructed kit case:** nine of ten required components are eligible now, but the tenth is absent and has no permitted substitute. This kit cannot support the repair. When that last component is received, qualified and available by its needed time, the shortage is closed; retain the other start conditions. This does not require every future part before a diagnostic visit. [Operations Science Applied: kits](../../bibliography.md#OM.G08:Operations-Science-Applied-2026)

<a id="OM.G12:replenishment"></a>
## Does the spare supply need another order or a different arrangement?

Separate the decision to supply this intervention from the decision to replenish stock. For replenishment, reconcile eligible stock, actual claims on it and ordered supply not yet available, using consistent units and dates. An inventory position can combine those quantities for the chosen stock policy; it does not make incoming items usable now. Count an item undergoing receipt once in its actual state. Use dated uncovered requirements where future jobs are known or demand is lumpy. A simple stock threshold may be insufficient for that demand.

**Constructed replenishment case:** physical stock is zero and two compatible modules are already ordered. If their supported receipt and release dates cover the only two committed needs, the zero balance alone does not justify a third ordinary order. Neither module supports a repair that needs it before those dates. If one delivery slips beyond its job's need, compare supported expediting, another eligible source, a different permitted route or additional supply against the remaining requirements. The useful result is the dated supply decision and any uncovered service, not an automatic order or a blanket prohibition on ordering.

For the lead time, include the steps from the need to replenish through ordering, production or repair, transport, receipt, qualification and availability, as applicable. Keep supply assumptions and the signal for reconsideration. An ERP minimum, pack size or nominal supplier lead time needs its actual operational meaning before use. This extends the next-operation kit check into a replenishment decision; it does not prescribe a universal stock level or reproduce a stock-optimization formula. [Operations Science Applied: replenishment](../../bibliography.md#OM.G08:Operations-Science-Applied-2026)

When changing stock policy, compare the transition as well as the eventual arrangement. Required scarce items may need buying now while excess other items are consumed over months. An eventual reduction in inventory value does not establish an immediate cash release, nor do unsuitable expensive parts replace a missing compatible item. Return the purchase, consumption or permitted disposal dates, actual payments and receipts, and service available during the transition. If a timely sale or supplier return of excess stock is supported, include its real proceeds and conditions. Existing adequate funding can settle the choice; do not invent a temporary deficit merely because stock is changing. [Finance and dated provision](../../bibliography.md#OM.G08:AOM-FINANCE-DPF-0.3-SERVICE)

<a id="OM.G12:schedule"></a>
## Can the visits fit their access windows and existing promises?

Build a feasible sequence through the recipient's completion event. Include the occupations that consume shared technician, specialist, vehicle, tool, test-rig or operator time. A travel interval and onsite work cannot occupy the same person simultaneously. Check whether a task needs uninterrupted attendance, whether another phase may run unattended and which site windows apply. Count actual shared work once. Summing estimated labor hours is a necessary load check, not a schedule.

**Constructed two-site schedule.** A technician is available from 09:00 to 15:00 and can start at either site at 09:00. At A, repair takes one hour followed by thirty minutes of verification by that technician; the site allows both activities until 15:00. At B, repair takes ninety minutes followed by thirty minutes of verification; B permits these activities only from 09:00 to 11:00. Travel between the sites takes thirty minutes. Parts, permissions and equipment are ready, durations are stipulated and no other occupation is required inside this planning window.

| Proposed sequence | Occupied intervals | Receiving result |
|---|---|---|
| A then B | A 09:00–10:30; travel 10:30–11:00; B would need 11:00–13:00. | B's required two-hour intervention does not fit its access window. |
| B then A | B 09:00–11:00; travel 11:00–11:30; A 11:30–13:00. | Both repairs and their verification fit the stated conditions. |

Both sequences contain four hours of technician occupation. Only the second fits the site calendars. A failed first sequence therefore does not establish that the day's work is impossible. If B's window ends at 10:30, its continuous two-hour occupation no longer fits at all under the stated arrangement. The useful next question is whether the authorized window or qualified provision can change; shortening the recorded verification time does not make the work feasible. This deterministic example supports feasibility under its premises, not a promised success percentile. [P05, Protect Shared Capacity and Control Release](../patterns/OM.P05-protect-shared-capacity-and-control-release.md) · [P06, Reconcile Scope, Forecast and Promise](../patterns/OM.P06-reconcile-scope-forecast-and-promise.md)

When diagnosis, a late part or site access changes the plan, refit the affected remainder. Follow both successor work and other jobs sharing its resources. Retain unaffected completed facts. Give the promise owner the new feasible result, remaining gap and last useful decision time. A review scheduled after mobilization must begin cannot protect that visit.

For an intervention that interrupts service, calculate the complete elapsed outage. Distinguish preparation that can genuinely occur during operation from shutdown and protected access, intervention, controlled testing, restoration of the working configuration and return of control. Include each necessary person's or facility's window. Establish that proposed overlap is technically permitted and resource-feasible; preparation requiring the same isolated machine cannot simply move outside the outage.

**Constructed outage comparison.** A permitted outage is four hours. The stipulated sequential plan requires 30 minutes for shutdown and protected access, 180 for repair, 45 for the prescribed test and its state transitions, and 15 for final restoration and hand-back. These are separate durations without overlap or hidden contingency: **30 + 180 + 45 + 15 = 270 minutes**, exceeding the 240-minute window by 30. The repair alone fits; this plan does not. Obtain a different permitted window, supported fallback or qualified change in the work. Do not shorten the recorded test or omit hand-back to make the total fit. Where contingency is needed, identify what existing estimates already include before adding it. [Whole-intervention basis, MNT.7](../../bibliography.md#OM.G08:FPF-MNT-9d38fbf)

For a rare, consequential or unfamiliar intervention, a proportionate rehearsal or first-run study can resolve uncertain access, sequence, preparation or duration before the outage. Use a model, walkthrough or trial that answers the open question; a 3D model is not mandatory. Record what was learned and which conditions the real job must preserve. The CAPE cases in *Built to Fail* motivate this preparation but do not establish a maintenance time saving. In the actual plan, identify the latest decision point at which a qualified return, safe hold or permitted extension remains attainable, who holds that decision and the signal that prompts it. [PDF pp. 141–145](../../bibliography.md#OM.G08:ZABELLE-BUILT-TO-FAIL-2024)

<a id="OM.G12:protection"></a>
## Which provision protects planned work and urgent response?

Maintain the required response capability alongside planned interventions. A roster with unused hours can still have no qualified person within reach of the site. A callout agreement can still depend on dispatch, travel, permission or equipment. When urgent work arrives, apply the actual priority and authority, identify displaced maintenance or service, and recompute the affected promises. Use an existing authorized protective response when it settles the action; broader planning need not delay it. [P07, Admit an Expedite and Account for Displacement](../patterns/OM.P07-admit-an-expedite-and-account-for-displacement.md)

| Provision | Protected event and practical limit |
|---|---|
| Compatible serviceable spares | The next repair can obtain an eligible part in time. Pool counts retain condition, revision, reservations, location and replenishment or repair turnaround. |
| Prepared eligible work | A scarce specialist or repair bay can perform useful work when its window opens. A list of jobs awaiting diagnosis, access or different parts is not a ready-work buffer. |
| Time margin | A feasible intervention and its verification can absorb a stated delay before the promised event. Margin after a site closes cannot replace lost access before closure. |
| Qualified response capacity | A disturbance can receive a capable response within the required interval. Include recall, travel, support and the work already claiming that same reserve. |

Name the disturbance, what consumes the provision, who restores it and which signal leaves enough time to respond. If a standby technician performs auxiliary work, establish when that work can stop and how long the technician needs to return. Preserve necessary breaks and other governing human conditions in the actual calendar. The same reserve cannot independently cover several simultaneous calls unless the joint demand fits.

For a future expansion of service, establish when additional qualified capability will actually be available. Approved headcount, a vehicle or an empty bay does not by itself supply the needed skill at the required time. Recruitment, training, qualification and access can delay availability, while training may occupy current specialists. Retain commitments that must be supported during that interval. An already qualified, available contractor can be a real alternative under the actual terms; include that provision rather than assuming all growth must await a new employee. This planning question is unnecessary for a routine visit already covered by sufficient capability. [Operations Science Applied: qualified provision](../../bibliography.md#OM.G08:Operations-Science-Applied-2026)

The Operations DPF library's *Factory Physics* treatment shows why equal long-run availability need not imply equal disruption to the receiving operation: outage duration and its variability matter under the model's conditions. Inspect the downtime episodes and their effects on service before treating two maintenance policies as equivalent. The book does not provide this asset's failure distribution or a universal maintenance interval. TameFlow distinguishes capacity protecting the flow from capacity available for other work; applying that distinction here requires actual response windows and capability. It does not prescribe one reserve percentage for every field team. [Factory Physics](../../bibliography.md#OM.G08:factory-physics-2008) · [The Book of TameFlow](../../bibliography.md#OM.G08:TENDON-TAMEFLOW-2022)

When choosing onsite repair or modular exchange, compare both the customer's restoration and any continuing provision the arrangement requires. Exchange needs an eligible interchangeable module, installation and qualification under the actual technical basis. Follow removal, disposition and replenishment through their actual routes. A program relying on a repairable pool must include return transport, depot diagnosis, repair, testing and release back into that pool, with their shared resources and already promised withdrawals. A one-time replacement or a program using new modules can instead have a different supply and disposal route. A faster visit can remain a good immediate result while the provision for later promises becomes unsustainable.

**Constructed exchange case.** Technicians restore the first customers by exchanging qualified modules. Removed modules reach the depot. In this stipulated continuing flow, returns arrive faster than mandatory qualification can release repaired modules, while exchanges withdraw eligible modules faster than the pool is replenished. Returned cores therefore accumulate while the eligible pool declines. Counting those cores as available stock would support promises the arrangement cannot meet. Check actual receipt and release events, pool eligibility, commitments and qualification windows. Compare qualified additional depot capacity, another supported source, a different permitted repair route or revised future promises; retain existing obligations and the value of completed restorations. This repair-pool loop is an AOM adaptation of the book's modular provision and whole-route comparison, not a result measured in its Better Place case. [Built to Fail, PDF pp. 206 and 272–274](../../bibliography.md#OM.G08:ZABELLE-BUILT-TO-FAIL-2024)

<a id="OM.G12:return-to-service"></a>
## What establishes that the asset can return to use?

Separate the work performed, the resulting configuration, evidence of the required function, the effective permission or transfer of control, and observation that service actually resumed. The technician's completion report can support the first claims it records; its status label alone does not establish all of them. Follow the applicable acceptance and return conditions. Standing authorization may permit use as soon as specified conditions hold. A new customer signature or a separate approving person is required only when the actual arrangement requires one.

Match verification to the intended function and duty. An unloaded run does not establish loaded performance unless the applicable engineering basis supports that inference. If flow and pressure must hold together, separate maximum readings do not establish their joint condition. Use applicable evidence for the resulting configuration and retain an independently required witnessed test even when other evidence is adequate. If the evidence leaves a consequential gap, identify the missing verification and the restriction or next action supported by the current conditions. Immediate functional acceptance does not require proof of lifetime reliability.

A required duration of operation does not by itself specify test duration. Use the applicable technical basis for the test conditions and the relation by which its results support the required duty; preserve a test duration explicitly required by that basis. If the test duration is unspecified, keep that condition open rather than deriving it from the service promise.

Supported restricted operation can be a valid result before full repair. State the permitted duty, duration or review event, monitoring and receiving operator's ability to maintain the restriction. A temporary unit or bypass changes the service arrangement and can introduce installation, verification and return work. A part delay does not silently extend the permitted restricted-use period. Compare that fallback against the remaining service obligation under the actual authority. [P18, Interpret Operating Signals and Choose a Response](../patterns/OM.P18-interpret-operating-signals-and-choose-a-response.md)

At handoff give the receiving operator or service party the identified asset and current configuration, completed work and evidence, supported function, limitations and remaining work that affect use. Establish who accepts each necessary continuation, such as monitoring, obtaining a part, returning a loan unit or investigating recurrence. One party may hold several roles; do not create a new approval layer merely to fill a form. Missing evidence of assignment is a reason to verify responsibility, not proof that nobody has it. [P12, Reconcile Handoffs and Recover Orphaned Work](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md)

After restoration, cancellation or replacement, establish which obligations the effective event fulfills or ends and which remain. Technical return to use, customer acceptance, settlement, refund and return of a loan unit can occur at different times. A package of equipment, installation and support can have linked obligations; separate invoice lines alone establish neither independence nor a right to a whole-package refund. Use the supplied arrangement and obtain a qualified determination only where an unresolved consequence changes this decision.

**Constructed exit case:** an effective agreed exit ends the repair obligation and requires a refund and return of the loan unit. Release provision reserved solely for the ended repair when its other conditions permit; carry the refund and loan-unit return to their actual receiving parties. If the provider has only offered a service credit and the required acceptance has not occurred, that proposal does not establish the same exit. Conversely, do not keep an obligation open after it has actually ended. The existing case should record the event, discharged duties, remaining actions or payments, their basis and recipient. An ordinary fully settled service can close without inventing additional duties. [Obligations and completion](../../bibliography.md#OM.G08:GROMOV-TOLOLAEVA-OBLIGATIONS-2025) · [Monetization](../../bibliography.md#OM.G08:AOM-MONETIZATION-DPF-0.6-SERVICE)

<a id="OM.G12:repeat-work"></a>
## Why did the asset need another visit?

Keep planned phases, an incomplete repair, a recurrence of the same failure and a different new fault distinct. A second visit to install a part after a planned diagnosis is not automatically a failed first-time repair. Conversely, changing the work-order number cannot erase an unresolved loss of function. Link the visits and evidence to the asset, condition and originating request.

Compare explanations that change the response. A repeated call may follow an incompatible part, an intervention that did not address the fault, missing load verification, changed operating conditions or a new failure. Trace what happened and seek a discriminating observation where the alternatives require different action. If all supported explanations call for the same qualified correction, that correction can proceed under its conditions while the causal question remains explicit. Verify the immediate result separately from later exposure and recurrence. A single clean return does not establish that a preventive change reduced the future failure rate. [P03, Discriminate the Operating Constraint](../patterns/OM.P03-discriminate-the-operating-constraint.md)

<a id="OM.G12:policy-discrepancy"></a>
## Why is the operating rule no longer delivering the expected service?

When a recurring dispatch, replenishment or release rule gives a worse result, identify the rule, its expected result and the conditions on which it depends. Inspect the consequential discrepancy before replacing the whole arrangement. Did actual execution depart from the agreed rule? Did demand, case mix, supply lead time or resource availability move outside its supported range? If execution and conditions still fit, which model assumption or observation may be wrong? Use available discriminating evidence; this is not a mandatory sequence of investigations when the cause is already settled.

**Constructed qualification case:** a plan treats three inspectors as interchangeable, but only one is qualified for the installed revision that requires the final check. Orders followed the dispatch rule and demand stayed within its planned range. Correct the eligibility and shared-window account; blaming dispatch discipline or assuming three usable inspectors does not address this mismatch. If the three inspectors are actually eligible and a supported lasting demand increase changes the needed load, reconsider the affected resource and service parameters instead.

Match the response to that finding: restore adequate execution, address a specific model or evidence error, make a bounded temporary adjustment for a temporary change, or revise the affected provision and rule for a sustained change. Preserve existing commitments, authorized urgent responses and the actual holder of any change decision. Compare a proposed practice change through P10 when that further question is live; a fresh experiment is unnecessary for a correction already established by sufficient evidence. Return the discrepancy, its supported explanation or open rival, the affected choice and the observation or event that would reopen it. [P18, Interpret Operating Signals and Choose a Response](../patterns/OM.P18-interpret-operating-signals-and-choose-a-response.md) · [P10, Test a Practice Change and Decide What to Keep](../patterns/OM.P10-test-a-practice-change-and-decide-what-to-keep.md) · [Operations Science Applied: operating rules](../../bibliography.md#OM.G08:Operations-Science-Applied-2026)

<a id="OM.G12:measures"></a>
## Which service measure would change the decision?

Define the measured subject and events before using a dashboard. Keep response time, time to arrival, active intervention, time to supported restoration and the asset's loss-of-function interval separate. The customer can wait before dispatch and while a job sits outside the team's active queue. Downtime may have started before the service request. Report each from the boundary the actual question needs. At a reporting cutoff, retain overdue open cases and incomplete downtime episodes; a missing restoration event does not prove either restoration or continuous failure when other evidence is available.

**Constructed service account.** Eight cases require full functional restoration by today's cutoff. Five meet that condition on time, one has only permitted restricted operation, one has a completed repair visit with required verification still outstanding, and one has not reached restoration. On this declared basis, on-time full restoration is **5/8 = 62.5%**. The restricted-use result can be useful and separately reportable, but it does not meet this cohort's full-restoration promise. If a different agreement accepts the specified restricted function as its result, apply that agreement to its own population; do not retrospectively improve today's eight-case denominator.

For first-time restoration, state the eligible case population, the required result, what constitutes a return and the observation interval. Report planned multi-visit jobs separately when the question concerns avoidable rework. Compare like asset configurations and duty where those differences affect interpretation. Visit productivity, mean repair time, uptime and service fulfillment answer different questions. Show the long interruptions or repeatedly affected class when an average hides the actionable problem. For technician occupation, merge overlapping records for the same person and interval rather than charging travel or diagnosis twice. [P02, Qualify the Evidence](../patterns/OM.P02-qualify-the-evidence.md)

If a reported improvement conflicts with the receiving result, recover how the number affects payment, evaluation, allocation or work selection. A closed-order target could favor easy tasks while cases needing final qualification remain open; a visit payment could make another visit count as commercial output without establishing restoration. These are candidate mechanisms, not accusations or inevitable properties of those arrangements. Compare actual selection and recording with the original cases and required function. A changed case mix, recording migration or genuine capacity improvement can explain the same aggregate change. Preserve legitimate narrower services such as paid inspections. [M13, Targets Can Distort Work and Reporting](../models/OM.M13-targets-distort-work-and-reporting.md)

Return the discrepancy, actual rule and authority, supporting observations and the check that distinguishes a consequential rival. Change an incentive or contract only through its applicable decision process. More telemetry does not settle an ambiguous event: technician arrival, part receipt and qualified restoration concern different subjects and conditions. Select a signal for the decision it can change. The book's commercial and digital examples supply questions for this inquiry; neither establishes misconduct or the effectiveness of a new rule in this service. [Built to Fail, PDF pp. 89–93 and 291–294](../../bibliography.md#OM.G08:ZABELLE-BUILT-TO-FAIL-2024)

<a id="OM.G12:working-result"></a>
## What should the next participant receive?

Use the existing service record when it can carry a result the recipient can act on. Prepare only the product needed for the current question; an uncomplicated intervention with an adequate procedure does not need every document below.

| Current question | Useful next result |
|---|---|
| What can we promise now? | The promised event, asset and scope; supported timing and unresolved conditions; authority for the commitment; and the next update that can still affect delivery. |
| Can the technician go? | A plan for the named operation with confirmed provision and access, the feasible travel and work window, the result expected and any still-unmet condition, including a dated payment condition where mobilization depends on one. |
| What changed after diagnosis? | The qualified finding and its scope, the affected repair and promise assumptions, the next permissible operation and the result its recipient needs. |
| Which service arrangement can the recipient use? | Feasible alternatives for the useful result, timing, customer contribution and available help, actual economic changes and the selected or still-open choice. |
| What changed in the service terms? | The affected parties and current undertaking, work already permitted, proposal versus effective change, and the acceptance or authority actually needed. |
| What remains after completion or exit? | The effective event, duties fulfilled or ended, remaining service, money or loan-unit obligations and their receiving responsibility. |
| Should we replenish or expand provision? | Eligible and ordered supply against dated needs, the time to usable qualified capacity, funding and service through any transition. |
| Why is the recurring rule missing its result? | The actual rule and execution, changed conditions or defective assumption, evidence that distinguishes the alternatives, and an appropriate correction or reconsideration. |
| Can the asset or connected system be used? | The resulting configuration, links between contributing work and the required function, applicable evidence, effective return conditions, restrictions and continuing responsibilities. |
| Can this outage or campaign be promised? | The complete time and resource arrangement, preparation outside the outage, retained service conditions and the latest useful decision for an attainable return. |
| Can we sustain more starts or module exchanges? | The affected restoration route, future shared demands, eligible pool and replenishment conditions, remaining commitments and a supported operating choice. |
| Should we change the maintenance policy? | Comparable feasible alternatives for the stated function and consequences, the supporting mechanism and time conditions, and the observation or decision that can settle the remaining difference. |

A useful next step identifies the work and the result that enables the next decision. For example: confirm the installed revision and its compatible replacement through the qualified source, then give scheduling an eligible part and a supported repair scope. When the evidence does not identify the assigned party, retain that as a specific unresolved responsibility and seek the actual assignment. Do not invent a technician, approver or deadline to make the record look complete.

For a repeated campaign across an installed fleet, reuse a qualified work package within its declared asset configurations and operating conditions. Retain the method, provision and evidence it supplies; check each site's actual access, interfaces, environment and window. An allowed adjustment can use the package's existing rule. A deviation outside that basis returns the affected question to engineering or the responsible provider. Standardization does not make all sites identical or require reopening unchanged results.

<a id="OM.G12:attribution"></a>
## Attribution and source scope

This is an authored AOM application profile. Its numeric cases are constructed; they demonstrate decisions under stated premises rather than observed field outcomes. [Maintenance Engineering and Management](../../bibliography.md#OM.G08:FPF-MNT-9d38fbf), MNT.2, MNT.4, MNT.5, MNT.6, MNT.7, MNT.10 and MNT.11, and the [Operations Management Principles Framework](../../bibliography.md#OM.G08:FPF-OPS-MAINTENANCE-9d38fbf), OPS.6, OPS.8, OPS.10.2, OPS.11.1, OPS.13, OPS.15.1 and OPS.18, were read through MCP FPF Tools at source commit `9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf`. Their contribution is adapted to the service decisions described here; the adaptation is not source-author endorsement.

The local Operations DPF library supplies selected original passages from Hopp and Spearman, *Factory Physics*, third edition (2008), §8.4.2, printed pp. 272–275, and Tendon, *The Book of TameFlow* (17 January 2022), ch. 9, printed pp. 134–136, and ch. 14, printed pp. 225–228. The first supports the conditional distinction between average availability and disruption; the second supports preparation at joins and the distinction between protective and excess capacity. The field examples, artifacts and profile boundaries are AOM adaptations. Neither book supplies the live asset's engineering limits, service terms or failure probabilities. [Source details](../../bibliography.md) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Todd R. Zabelle's [*Built to Fail*](../../bibliography.md#OM.G08:ZABELLE-BUILT-TO-FAIL-2024) (Forbes Books, 2024), selected passages in chapters 3–7, 9 and 10, supplies the additional functional-system, release, preparation, supply and modular-provision examples. Page references above are physical PDF pages in the supplied edition. The fleet-package application also draws on PDF pp. 265–270. This contribution uses the source dossier and selected original passages; the page ranges identify the material used. The maintenance examples and diagnostic questions are authored adaptations. Reported project results, joint interventions and forecasts do not establish isolated causal effects, universal stock or WIP limits, mandatory digital tools, or predicted maintenance gains. Source book text and illustrations are not reproduced or licensed by the AOM text license.

The [Operations Science Applied dossier](../../bibliography.md#OM.G08:Operations-Science-Applied-2026) contributes the workload, complete-kit, replenishment, operating-rule, qualified-capacity and stock-transition distinctions in this revision. Its complete nine-file dossier was read; the book's reported outcomes are not predictions for field service. The [obligations](../../bibliography.md#OM.G08:GROMOV-TOLOLAEVA-OBLIGATIONS-2025), [pricing](../../bibliography.md#OM.G08:PHILLIPS-PRICING-2021) and [Economics](../../bibliography.md#OM.G08:AOM-ECONOMICS-DOSSIER-2026) dossiers, selected [Decision Making](../../bibliography.md#OM.G08:AOM-DECISION-DPF-0.6-SERVICE), [Marketing](../../bibliography.md#OM.G08:AOM-MARKETING-DPF-0.3-SERVICE), [Finance](../../bibliography.md#OM.G08:AOM-FINANCE-DPF-0.3-SERVICE) and [Monetization](../../bibliography.md#OM.G08:AOM-MONETIZATION-DPF-0.6-SERVICE) DPF methods, and selected current FPF [PSDA/MKT](../../bibliography.md#OM.G08:FPF-SERVICE-CHOICE-9d38fbf), [FIN.2](../../bibliography.md#OM.G08:FPF-FIN2-9d38fbf) and [ECO](../../bibliography.md#OM.G08:FPF-ECO-SERVICE-9d38fbf) contributions inform the service, terms, choice and money additions. Existing technical-policy and return-to-use conditions retain their engineering basis. G08 identifies the editions and contribution boundaries. The public text provides original applications and constructed cases; local dossiers and book transcripts are not distributed with it.
