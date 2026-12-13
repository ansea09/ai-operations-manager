---
id: OM.G15
kind: guide
title: Scheduled and Walk-in Service Operations
version: 0.2.2
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-13
editorial_status: published
distribution: public
topics:
  - scheduled-walk-in-service
intended_use: Decide what appointment or walk-in service can proceed or be promised when customers, qualified staff and other resources must meet in a usable window, while preserving existing obligations and the time to the promised result.
applicability:
  - A service coordinator combines appointments, walk-ins, late arrivals, cancellations or repeat visits with time-bound customer participation.
  - Booking capacity, actual attendance, service readiness and delivery of the promised result require different operating decisions.
source_refs:
  - id: HOPP-LOVEJOY-HOSPITAL-2013
    description: Selected original sections on synchronization, appointment and visit-day queues, preparation, cancellations and downstream completion inform the authored service application.
  - id: Operations-Science-Applied-2026
    description: The cited source contributes selected capacity, variability and service cases, including joint resources and protection of a named start; numerical targets and reported gains are not transferred.
  - id: ZABELLE-BUILT-TO-FAIL-2024
    description: Selected original passages on variability, readiness, schedule-induced bunching and service-dependent protection support conditional adaptations beyond construction.
  - id: TENDON-TAMEFLOW-2022
    description: Selected passages preserve external customer waiting, right-sized preparation and the distinction between productive, protective and excess capacity.
  - id: TENDON-MUELLER-HYPER-PRODUCTIVE-2015
    description: Chapter 18 distinguishes a replenishment signal from permission to admit more work; starting a service here does not require software boards or tokens.
  - id: TAMEFLOW-PATTERNS-2016-02-18
    description: Context-sensitive problem and solution relations inform the guide's conditional routes and counterexamples, not an appointment model.
  - id: FPF-OPS-SCHEDULED-SERVICE-9d38fbf
    description: OPS.8.2, OPS.10.2 and OPS.13 supply complete return to protected service, joint interval feasibility and commitments with their actual conditions and authority.
  - id: AOM-DECISION-DPF-0.6-SERVICE
    description: Selected Decision Making DPF 0.6 methods supply the decision boundary, useful alternatives, consequences and a worthwhile information check.
  - id: AOM-MARKETING-DPF-0.3-SERVICE
    description: Selected Marketing DPF 0.3 methods preserve the customer's useful result, complete offer, participation burden and the difference between changed communication and fulfilled service.
  - id: FPF-SERVICE-CHOICE-9d38fbf
    description: Current FPF PSDA.7, MKT.4 and MKT.11 supply an attainable next decision and alignment of choice, promise and execution; their IDs belong to different publications from Anna Lubenchenko’s DPFs.
  - id: AOM-FINANCE-DPF-0.3-SERVICE
    description: Finance DPF 0.3, FDP.01, FDP.03 and FDP.04, preserves the paying party, usable dated cash and the distinction between a feasible service option and its economic contribution.
  - id: FPF-FIN2-9d38fbf
    description: FIN.2 supplies the dated account, actual availability and single counting of advances and remaining settlement; the appointment example is an authored adaptation.
  - id: GROMOV-TOLOLAEVA-OBLIGATIONS-2025
    description: Selected obligations and contract-law passages support distinctions among parties, agreed performance and remaining duties after a change; no jurisdiction-specific legal rule is transferred.
  - id: PHILLIPS-PRICING-2021
    description: Selected pricing passages support conditional customer commitments and separate attendance, refusal, refund and compensation states in a booking policy.
  - id: AOM-MONETIZATION-DPF-0.6-SERVICE
    description: Selected Monetization DPF 0.6 methods connect the service provision, terms, payments, remaining duties, capacity and policy transition.
  - id: FPF-ECO-SERVICE-9d38fbf
    description: ECO.1 and ECO.5 supply comparison of attainable alternatives and conditional economic consequences without turning a favorable estimate into permission to break a promise.
relations:
  - type: explains
    target: OM.P12
    note: Compare feasible service and fallback choices with customer burden, displaced commitments, changed payments and funding dates.
  - type: explains
    target: OM.P13
    note: Investigate a consequential assumption in a proposed booking or offer change only when the obtainable result warrants the work, preserving current service terms.
  - type: explains
    target: OM.P07
    note: Prepare and admit the next useful service operation, including a diagnostic visit whose eventual remedy is unknown.
  - type: explains
    target: OM.P08
    note: Fit customer participation, qualified staff, space, equipment and turnover into usable windows while protecting existing commitments.
  - type: explains
    target: OM.P09
    note: Distinguish a booking, a conditional outlook and an agreed start or result promise, including changes after a missed window.
  - type: explains
    target: OM.P10
    note: Apply the actual priority rule to an urgent arrival and account for displaced appointments and recovery.
  - type: explains
    target: OM.P15
    note: Carry the case and remaining responsibility from reception through the service and any later result delivery.
  - type: explains
    target: OM.P04
    note: Preserve request, booking, arrival, readiness, start and result events, including unfinished waits and cancellations.
  - type: uses_model
    target: OM.M03
    note: Explain how shared service capacity and future arrivals can create waiting even while the current station is free.
  - type: explains
    target: OM.P17
    note: Recover the consequential service route and joint-resource arrangement when the booking calendar omits them.
---

# Scheduled and Walk-in Service Operations

A customer arrives without an appointment. The practitioner is free, but the next booking starts in twenty minutes. Can reception offer service now? Establish what the new service needs through completion and restoration of the resources, what the existing booking promises, and which conditions permit the service to start. The next customer being absent now does not settle any of those questions.

Use this profile when a service needs the customer and qualified provider to participate together within a usable time window. Examples include consultations, visitor services, individual lessons, personal services and customer service centres. Participation can be remote. The operating problem is combining appointments and unscheduled arrivals with actual readiness, variable durations, limited resources and obligations to other customers. An unused service hour cannot be stored for a later customer, although materials, information and some preparation can be provided beforehand.

<a id="OM.G15:scope"></a>
## Which service and promise are we deciding?

Start with the result the recipient needs and the decision due now. An appointment can promise a start time, arrival window, place in a queue, consultation or completed result by a later date. Recover its actual terms. Booking a consultation does not establish a remedy; completing the consultation does not establish delivery of a separately promised report. A routine service with ready inputs and an adequate standing rule can proceed without a new planning exercise.

Establish whether the choice concerns this customer's next service under current terms, an exception within existing discretion, or a proposed change to the offer or operating rule. Use a sufficient standing arrangement directly. For a changed arrangement, compare attainable alternatives and identify who can authorize it. A proposal for future bookings does not revise the terms of bookings already accepted.

Choose by the decision, not the organization's industry. For the diagnosis, maintenance or restoration of an identified physical asset, use [G12](maintenance-field-service-operations.md); this guide can supply a customer-attendance decision within that service. For a parcel's network route and pickup commitment use [G11](marketplace-fulfillment.md). For software delivery or production quantities use [G09](software-operations.md) or [G10](manufacturing-operations.md). An asynchronous case whose customer need not participate at a scheduled time may need only the general methods in [G04](compose-patterns-through-receiving-results.md).

In healthcare, the relevant professionals and governing arrangements supply clinical priority, eligibility, safe procedures and required aftercare. In other services, retain their own professional, accessibility and duty-of-service conditions. This profile organizes the operating choice; a utilization calculation supplies no authority to change those conditions. An independently authorized urgent response follows its applicable rule, with consequences for other work accounted for.

<a id="OM.G15:parties-and-obligations"></a>
## Who owes which service, payment or contribution?

When the distinction matters, identify the recipient, buyer, payer, party that owes the service and actual performer. They may be the same person or different parties. An employer can pay for an employee's consultation; a booking platform can receive the money; a specialist can perform the visit while the provider remains responsible under the supplied terms. Referring the customer or appointing a subcontractor does not by itself establish transfer or fulfillment of that responsibility. If a permitted transfer has actually taken effect, record its scope, new responsible party and any duties that remain.

Recover what each party has undertaken, to whom, when it is due and what event fulfills or changes it. A service, a customer preparation step, an advance, a condition for starting and evidence of completion establish different things. Missing preparation changes the feasible service; whether it also permits refusal, a charge or a revised promise depends on the applicable arrangement. Use a sufficient existing record and rule. A separate contract review is unnecessary for every routine visit. [Obligations source](../../bibliography.md#OM.G08:GROMOV-TOLOLAEVA-OBLIGATIONS-2025)

For a membership or recurring offer, distinguish a promised visit or result from access or standby maintained over a period. Specify the covered service, eligibility, response and limits that actually apply, including concurrent demand where it can affect the promise. If the purchased service is defined availability, no call during the period does not by itself establish nonperformance; check whether the required availability was maintained. If a completed visit was promised, readiness and payment alone do not fulfill it. A guarantee of repeat service can create future work, resource use and payment obligations; include those consequences when promising the guarantee and when a qualifying case occurs. [Monetization contribution](../../bibliography.md#OM.G08:AOM-MONETIZATION-DPF-0.6-SERVICE)

<a id="OM.G15:events-and-waits"></a>
## Where does the customer's wait begin and end?

Keep the service case related to its requests, bookings, visits and results. One case can have several appointments, and a visit can produce only part of its eventual result. Use the events needed for the question; a single universal sequence is unnecessary.

| Event or condition | What it establishes |
|---|---|
| Request received | The service need and its original waiting origin are recorded; demand can exist before a place is offered. |
| Appointment agreed | A reservation or other undertaking under specified terms; it does not establish attendance or service. |
| Customer arrived or connected | Presence for this visit; necessary preparation and resources may still be missing. |
| Ready for the next operation | The conditions for that operation hold together, including the customer contribution it actually needs. |
| Service started and ended | The defined operation occurred; further processing, review or delivery may remain. |
| Promised result available or received | The actual completion or acceptance event under the service terms, supported by the relevant evidence. |

Distinguish waiting for an appointment date, waiting after arrival and elapsed time until the promised result. Some preparation can overlap these intervals; do not add overlapping times twice. Rebooking, moving a case to an information queue or changing its identifier does not erase its earlier wait. Keep service abandonment, refusal, cancellation, no-show, rescheduling and unfinished work visible under their own definitions. A customer who arrived but left before service is different from one who did not arrive. Missing arrival evidence alone does not establish either.

**Constructed clock example.** A request arrives Monday at 09:00. The customer attends Wednesday at 09:00, service starts at 09:20 and ends at 09:40. The promised reviewed result is delivered Thursday at 12:00. On the stipulated continuous calendar clock, the initial wait is 48 hours, the in-day wait is 20 minutes, contact lasts 20 minutes and request-to-result time is 75 hours. Reducing the in-day wait changes one component; it does not establish that the later delivery became earlier. Use a business-time clock only when that is the declared measure. [P04, Qualify the Evidence](../patterns/OM.P04-qualify-the-evidence.md)

<a id="OM.G15:readiness"></a>
## What must be ready before booking and before starting?

Identify the next service and what it needs from the customer, qualified staff, place, equipment, information and prior preparation. Establish when each contribution is needed. A long preparation lead time can constrain which appointment may be offered; another input can legitimately arrive before its later use. Recheck consequential conditions before the actual start, because the booking's earlier basis may have changed.

Make preparation usable for the customer. Explain what to bring or do, when it is needed and what help or alternative is available where the arrangement permits one. Customer effort, accessibility and ability affect feasibility. Do not treat every preparation task as free work the customer must perform. Reminders can support attendance, but an unacknowledged message does not establish receipt or readiness.

When the customer cannot supply a contribution, establish what prevents it. An unclear instruction may need explanation; unavailable access, time or assistance may require another arrangement; an unsuitable service may require a different offer or an informed refusal. Additional reminders address none of these by themselves. Reuse preparation already supplied and still fit for this visit.

For a diagnostic consultation, the required preparation supports diagnosis; it need not contain the diagnosis or final treatment plan. **Constructed positive case:** a consultation has an authorized 20-minute window, a qualified practitioner, the required history and access. The unresolved cause is what the consultation is intended to investigate. Admit that bounded service under its standing rule and return the finding or next investigation; do not promise a completed remedy. If indispensable access is absent, hold the dependent operation and identify useful permitted work, such as obtaining that access. [P07, Prepare and Admit Work Proportionately](../patterns/OM.P07-prepare-and-admit-work-proportionately.md)

<a id="OM.G15:joint-window"></a>
## Does the complete service fit a usable window?

Recover the resource occupations, including customer participation, setup, turnover, required documentation and any downstream receiving capacity that affects continuation. A practitioner can be needed during only part of an equipment run; use the actual attendance rule. A room may remain occupied after customer contact ends. Travel, interpreters, receiving specialists, breaks and calendar closures matter when they constrain this service. Do not add a generic allowance already included in the stated duration.

Place the required occupations together. **Constructed joint-window case:** a practitioner is available 10:00–10:30 and an equipped room 10:20–10:50. A service needs both for twenty uninterrupted minutes. Their common window is only ten minutes, so this arrangement cannot supply that service. If the practitioner is instead available until 10:40 and the customer and other requirements hold, 10:20–10:40 is a feasible placement. Two separate thirty-minute totals do not establish either conclusion.

A later recovery place, review or result-delivery step can govern how many visits can start or what can be promised. Include it when the route actually needs it; not every service has the hospital's route. If the local visit can validly finish before a separately arranged result, keep both commitments visible. Pooling queues helps only to the extent that customers and tasks can use the pooled capability. Different skills, equipment, location or preparation can make an apparently spare resource ineligible. [P08, Protect Shared Capacity and Control Release](../patterns/OM.P08-protect-shared-capacity-and-control-release.md)

<a id="OM.G15:walk-in"></a>
## Can we take a walk-in before the next appointment?

Recover the existing reservation and any earlier-call protection. Compare the proposed service through resource release and readiness for the protected work. Finishing customer contact is insufficient if cleanup or handover still occupies the required resource. Use a supported duration or bounded scenario; an average does not establish an upper bound. Preserve the actual start rule and any competing priority, even when the timing fits.

**Constructed comparison.** At 09:40 the practitioner and room are ready. The next agreed service starts at 10:00; no earlier-call requirement applies. A walk-in is ready, the standing rule permits the walk-in if that start is preserved, and all consequential work uses these resources in sequence.

| Supplied work and turnover | Result and operating choice |
|---|---|
| 15 minutes of service plus 10 minutes of turnover | Resources become ready at 10:05. This option conflicts with the 10:00 start; offer another feasible service or window, or obtain an applicable revision. |
| 15 minutes of service plus 5 minutes of turnover, both fixed in this constructed case | Service 09:40–09:55, turnover 09:55–10:00. The walk-in can be admitted under the supplied rule. There is no additional margin. |
| Service may take up to 20 minutes, plus 5 minutes of turnover | The 09:40 start does not preserve 10:00 across that allowed range. A typical 15-minute service is insufficient grounds for the same promise. |

The exact-fit case is feasible on its stated premises; do not invent a mandatory buffer. If actual protection requires an earlier ready time or a response during the interval, test that condition instead. A free practitioner can make another service possible; whether it can start still depends on the other conditions.

<a id="OM.G15:changes-and-offers"></a>
## What changes after lateness, cancellation or a no-show?

Use the actual terms to establish whether a reservation remains protected, may be reassigned or needs a decision. Do not invent a universal grace period. A customer missing at 09:50 for a 10:00 booking has not thereby cancelled. If an effective cancellation has released the window, check the replacement customer's readiness and arrival time before promising it. Preserve the original case and any remaining service duty.

Treat release of the window and discharge of the remaining duties as separate events. A refund, accepted replacement, voucher and rescheduled visit can have different consequences under the applicable terms. **Constructed cancellation case:** a valid cancellation releases the 10:00 window now, while an advance of 30 must be refunded by Thursday and has not yet been returned. The window can be reassigned under the normal start conditions; the refund remains due. If the supplied permitted terms instead retain a cancellation fee of 30 credited against that advance, the refund is zero. This alternative illustrates those stipulated terms, not a general right to retain advances. Likewise, an accepted replacement ends an earlier duty only to the extent that the effective arrangement provides; do not close every duty at the status change or keep one open after it has actually ended.

Retain the applicable terms and when a change takes effect. New deposit, cancellation or service terms can cover new bookings while existing ones retain their previous terms. An existing booking can change through a permitted mechanism whose conditions have been met; apply that effective change without requiring an invented new ceremony. The customer's cancellation and the provider's inability to serve need not have the same consequences. [Obligations and terms](../../bibliography.md#OM.G08:AOM-MONETIZATION-DPF-0.6-SERVICE)

A waiting-list offer and a confirmed booking are different events. State how long an offer holds a place, what counts as acceptance and how competing offers are resolved. Use the existing allocation mechanism where it already prevents multiple commitments. **Constructed offer case:** one released place is offered to three people under a first-confirmed rule. After the first eligible confirmation, record the reservation and close or resolve the other offers. Do not confirm that same exclusive place to all three. A different policy can hold the place for one person until an explicit expiry.

Treat overbooking as a separate operating choice. A historical 20% no-show rate does not mean that a specific fifth customer will be absent or that simultaneous attendance fits. Examine comparable arrivals, dependence between them, durations, eligible resources, waiting and overtime consequences, permitted priorities and customer terms. A forecasted benefit must be balanced against the attainable crowded case and its actual response. An established qualified policy can be used within its conditions; this profile supplies no universal overbooking percentage. [P09, Reconcile Scope, Forecast and Promise](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md)

For a proposed overbooking policy, distinguish a served customer, a no-show and an attending customer who cannot be served. For each relevant state, identify receipts, refunds, additional compensation and any recovery work still owed, at their actual dates. **Constructed payment check:** returning a received 100 and paying an additional 200 compensation requires a payout of 300. Do not count that returned 100 twice. A favorable expected receipt does not establish permission to refuse service or a second usable window. An explicitly agreed standby offer can follow its own rule; it cannot silently replace a firm start promise. If a second qualified resource becomes available, reconsider the whole feasible option and its payments. [Pricing and Revenue Optimization](../../bibliography.md#OM.G08:PHILLIPS-PRICING-2021)

If an urgent arrival changes the order, apply the appropriate priority and authority, then identify displaced starts or results and the feasible recovery. Inform affected recipients in time for a useful choice. Communication can reduce uncertainty or enable a later arrival; it does not itself shorten the service delay. [P10, Decide What Can Wait When Urgent Work Comes In](../patterns/OM.P10-admit-an-expedite-and-account-for-displacement.md)

<a id="OM.G15:protection-and-load"></a>
## What should spare time protect, and when can it be used?

Identify the result or response that needs protection: the next booked start, a permitted urgent arrival, a variable service overrun or restoration of service later in the day. Retain staff recovery and the qualified support that must remain available. Capacity reserved for a known start differs from capacity that must respond to a call at any moment. A two-hour gap or a chosen utilization target is not a universal requirement.

Protecting an accepted appointment also differs from holding an uncommitted window for possible future demand. The latter can be an economic choice between permitted offers; a more lucrative new request does not itself authorize displacing an accepted appointment. A ready walk-in that fits the complete interval and existing rule can be served without a new revenue-optimization exercise.

Useful preparation can occupy reserve if its complete interruption and return preserve the selected service. Include detection, reaching a permissible stopping point, saving or transferring the work, releasing resources and restoring the protected setup. **Constructed response case:** a supplied anytime-call rule requires readiness within five minutes. Detection takes at most one minute, stopping and saving one, and restoration three, with no other waiting or resource conflict; the complete return fits. An auxiliary activity with a noninterruptible ten-minute phase cannot meet the same claim. Calling it low priority does not change its interruption behavior. The protected service must also have the capacity it needs after the return. [OPS.8.2](../../bibliography.md#OM.G08:FPF-OPS-SCHEDULED-SERVICE-9d38fbf)

For recurring congestion, inspect arrivals and remaining work over the intervals that matter. Daily average demand and capacity can fit while all invitations or appointment blocks concentrate arrivals at one time. Compare externally variable walk-ins with peaks created by the booking or release policy. Possible responses include better preparation, changed appointment spacing, qualified pooling, protected capacity or revised promises. Each has conditions and costs; no single lever is mandatory.

Compare the same hours on similar days. If ready walk-ins regularly wait or leave unserved while appointments fill every usable window, compare the current schedule with one that reserves time for walk-ins during those hours. Keep the reserve where it reduces waiting or lost visits while preserving booked starts, preparation and turnover. Check how long customers now wait for an appointment, too. If customers are waiting for documents or a qualified practitioner, check that constraint first.

If suitable walk-in slots repeatedly go unused while requests for appointments go unmet, check for unrecorded turnaways and any other demand the reserve must cover. Consider opening some future slots for appointments if the remaining reserve can still cover that demand.

Capacity and variability interact: continuously filling a variable service can leave no timely response to overruns and future commitments. Diagnose the relevant period and route before adding staff or demanding faster work. More people waiting does not itself increase the constrained service's output. A queue of ready customers can prevent starvation, but the customers' time and the obligation to serve them remain real. The replenishment of a ready queue and permission to admit a new case are separate decisions. [M03, Shared Capacity, Active Work and Waiting](../models/OM.M03-shared-capacity-active-work-and-waiting.md)

<a id="OM.G15:choose-the-service"></a>
## Which continuation can the customer actually use?

Compare the useful result of each feasible offer, what remains unresolved, customer participation and preparation, timing, the full relevant price and terms, and available help. A shorter consultation, a later complete service, remote participation or a different qualified provider can each help under different conditions. Use the alternatives relevant to this case. Choosing a convenient time does not itself establish agreement to a different result. If the arrangement is understood and suitable and its conditions hold, complete the ordinary booking or service step.

Keep the provider's preference and the customer's consequences visible. **Constructed preparation case:** an online task would save the provider fifteen minutes but needs forty-five minutes of the customer's time and equipment the customer cannot access. The provider saving establishes neither a feasible route nor a better customer outcome. Compare supplied assistance, an onsite step or another permitted service. If the customer has the necessary means, understands the work and prefers online preparation, that alternative can be suitable; no compulsory experiment follows from offering it.

Where the customer's expectation and the available service differ, recover what was communicated, what was understood and which terms took effect. An invitation, quotation, reservation and effective undertaking can establish different things. Resolve the current case under its applicable terms and offer a supported continuation. Correct the invitation, booking interface or staff explanation that produces the mismatch. Changing future wording does not itself settle an existing obligation. The marketing account does not determine the legal effect of a communication; obtain a qualified determination only where that unresolved question affects the decision. [Marketing contribution](../../bibliography.md#OM.G08:AOM-MARKETING-DPF-0.3-SERVICE)

Before obtaining more information, name the possible answer that could change the action or establish a required condition. Compare an attainable check with proceeding under the current arrangement, offering a narrower service, waiting or declining. Include customer and staff effort, delay, displaced service and obligations created by the check. A confirmation arriving after the last useful reassignment time cannot support that earlier decision. Sufficient current evidence can settle an ordinary choice; a genuine difference in priorities cannot be resolved merely by collecting more observations. [Decision Making contribution](../../bibliography.md#OM.G08:AOM-DECISION-DPF-0.6-SERVICE)

For a proposed deposit, reminder, appointment-spacing or overbooking policy, state the future cases and terms it would cover. Separate existing reservations from new offers and retain any transition work. Changing the price, commitment or message can change who books, attends or leaves; the old no-show frequency is not automatically a forecast for the new arrangement. Use current evidence where adequate. When a further trial is warranted, specify the question, permitted scope, feasible service and cash provision, customer terms, observations and a continuation or stopping decision. Retain the unchanged alternative and comparable customer populations. A successful small trial supports only the scope justified by its demand, customer mix and provision. [P13, Test a Practice Change and Decide What to Keep](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md)

<a id="OM.G15:money-and-capacity"></a>
## Does the chosen service fit both the calendar and the money available?

Compare the whole feasible alternatives over the relevant period. Accepting a walk-in, holding an uncommitted window, offering a later visit or buying qualified cover can produce different customer results, payments and uses of scarce time. Preserve existing appointments and required priority. A higher price or contribution per hour does not authorize displacement. For an uncommitted window, use supported future-demand scenarios when holding it for another request could matter; neither an empty diary nor a successful past day establishes that request's probability. Count the work and contribution forgone once, not again under another cost label. [P12, Compare Service and Fallback Options](../patterns/OM.P12-compare-service-and-fallback-options.md)

Then check the paying party's actual money when a choice needs an earlier payment. Funds held by a booking platform, a promised payment and a usable receipt have different timing and access. Keep service performance, the customer's payment obligation, an invoice and settlement distinct. For an advance credited against the price, count the advance and the remaining balance once. A refundable advance can also create a later cash requirement under its actual terms; do not assume the whole bank balance is available for another use.

**Constructed funding case.** A technically feasible visit requires a supplier payment of 100 on Monday and brings an agreed customer payment of 200 on Tuesday. The provider has 80 usable on Monday after its other obligations; no additional reserve is required in this example. The positive 100 difference does not cover Monday's 20 shortfall. If the parties agree to advance 30 of the same price and that money becomes usable before Monday's payment, the path is **80 + 30 − 100 = 10**, then **10 + 170 = 180** on Tuesday. The price remains 200. An advance arriving only on Tuesday cannot fund Monday. The example assumes no additional fees, taxes, refunds or changed costs; include them when the actual arrangement requires them. An agreement to pay is not evidence of receipt.

Advance payment changes funding; it creates no practitioner time or permission to weaken the result. Conversely, a freed hour can supply another service or protection while the salary remains payable. Treat it as a cash saving only when a specific payment can actually be avoided under its terms. Return the feasible option, the dated funding condition and any affected obligation separately. [Finance DPF contribution](../../bibliography.md#OM.G08:AOM-FINANCE-DPF-0.3-SERVICE) · [FIN.2](../../bibliography.md#OM.G08:FPF-FIN2-9d38fbf)

<a id="OM.G15:completion-and-measures"></a>
## What result was delivered, and which cases remain open?

Follow the promised result beyond the visit when necessary. A report needing review and delivery remains outstanding after the practitioner finishes contact. Establish the receiving responsibility for that continuation and the evidence needed under the existing service terms. A booking-system status cannot establish a clinical, technical or professional result by itself. A required signature should be obtained; an extra signature is unnecessary where a sufficient standing acceptance rule already applies. [P15, Reconcile Handoffs and Recover Orphaned Work](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md)

Choose measures for the decision: time to an offered appointment, attendance, delay to start, total time at the service, time to the promised result, abandoned waits, repeat visits and affected customer classes. Define the unit, eligible population, events, clock, cutoff and observation coverage. Keep open or overdue cases in the appropriate population. A later planned visit is not automatically rework; a new booking number does not make an unresolved original problem a new success.

**Constructed service account.** Eight cases owe a reviewed result by today's cutoff. Five received it on time, one finished its visit but awaits review, one was rebooked with no effective change to the original result deadline, and one is still waiting. On this supplied basis, fulfillment is **5/8 = 62.5%**. The other dispositions remain visible. If the agreement concerns appointment attendance instead, use the attendance population and event; do not relabel this result measure. A legitimate revision can change future terms while preserving what was originally promised and when the change took effect.

Keep the result the customer expected, the service actually supplied and the result obtained distinct. A booking, payment or repeat purchase does not by itself establish usefulness. When a changed offer or preparation requirement improves attendance or internal time, inspect who can still obtain the service and what work, waiting or cost has moved to them. Choose an observation for the decision; a mandatory satisfaction survey after every visit does not follow.

When the metric improves, compare the recipient's outcome as well as the internal boundary. Moving customers outside admitted WIP can lower measured internal time while leaving their original wait unchanged. No-show and cancellation denominators need their actual eligibility rules, including when the cancellation occurred. Unobserved demand or incomplete records remain unknown, not zero. Investigate apparent changes in case mix or recording before attributing a gain to the new schedule.

<a id="OM.G15:working-result"></a>
## What should the coordinator or recipient receive next?

Return a first usable result for the question, using the facts already available. Reuse the booking or service record where it can carry the decision; these are alternative products, not a required document set.

| Question | Method and useful product |
|---|---|
| Can this visit start? | P07: the named service, readiness conditions, usable window, start decision and the exact missing contribution, if any. |
| Can we serve the walk-in without losing the next booking? | P08: an interval schedule through turnover, protected event, displaced work and supported alternatives. |
| What can we promise after a cancellation or delay? | P09: the current terms, supported offer or revision, unresolved conditions, actual decision maker and next useful update. |
| What remains after cancellation, transfer or a guarantee claim? | P09 and P15: affected parties, effective terms, released window, service or money still due, responsible recipient and the event that will fulfill or change each remaining duty. |
| Who acts after the consultation? | P15: the case, promised result, completed contribution, next receiving responsibility and handoff evidence. |
| Why are customers waiting despite apparent free capacity? | P17 and M03: the relevant service route and shared windows, competing explanations, and the observation that would distinguish them. |
| Which offer or fallback should we choose? | P12: feasible customer outcomes, participation and burden, current terms, displaced work, money by date and the supported preference or unresolved trade-off. |
| Should we change the booking policy? | P13: affected future cases, current obligations, the decision-changing assumption, adequate existing evidence or a justified check, and a retain/change/stop decision. |
| Has the change improved service? | P04: the declared population and event boundaries, original and current waits, open cases, comparable periods and limits of the evidence. |

Read the selected method in full when applying it. A simple settled case can finish with a short decision in the existing record. For an unresolved case, name the observation or qualified determination that would change the next action. Reopen affected decisions when readiness, attendance, duration, resource access, priority or the promised result changes; keep still-valid arrangements.

<a id="OM.G15:attribution"></a>
## Attribution and source scope

This is an authored AOM application profile. All numerical examples above are constructed, with their conditions stated. [Hospital Operations](../../bibliography.md#OM.G08:HOPP-LOVEJOY-HOSPITAL-2013) contributes appointment and visit-day queues, synchronization, preparation and downstream service completion. [Operations Science Applied](../../bibliography.md#OM.G08:Operations-Science-Applied-2026) contributes service-dependent protection, joint resources and the implications of variability. Overlapping cases in those sources are not independent replications; their numerical settings are not service rules here.

[Built to Fail](../../bibliography.md#OM.G08:ZABELLE-BUILT-TO-FAIL-2024) contributes readiness distinctions, schedule-induced bunching and protection tied to the service. [The Book of TameFlow](../../bibliography.md#OM.G08:TENDON-TAMEFLOW-2022) contributes right-sized preparation, external waiting and capacity distinctions. [Hyper-Productive Knowledge Work Performance](../../bibliography.md#OM.G08:TENDON-MUELLER-HYPER-PRODUCTIVE-2015) contributes the separation of replenishment and admission. [TameFlow Patterns](../../bibliography.md#OM.G08:TAMEFLOW-PATTERNS-2016-02-18) informs contextual application and connected patterns; it supplies no appointment or no-show model.

[FPF Library's OPS.8.2, OPS.10.2 and OPS.13](../../bibliography.md#OM.G08:FPF-OPS-SCHEDULED-SERVICE-9d38fbf), by Anatoly Levenchuk, at source commit `9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf`, supply complete return to protected work, joint scheduling and the distinction between a supported plan and a service commitment. Selected [Decision Making](../../bibliography.md#OM.G08:AOM-DECISION-DPF-0.6-SERVICE), [Marketing](../../bibliography.md#OM.G08:AOM-MARKETING-DPF-0.3-SERVICE), [Finance](../../bibliography.md#OM.G08:AOM-FINANCE-DPF-0.3-SERVICE) and [Monetization](../../bibliography.md#OM.G08:AOM-MONETIZATION-DPF-0.6-SERVICE) DPF methods by Anna Lubenchenko inform the choice, offer, dated funding and obligations. The [obligations](../../bibliography.md#OM.G08:GROMOV-TOLOLAEVA-OBLIGATIONS-2025) and [pricing](../../bibliography.md#OM.G08:PHILLIPS-PRICING-2021) sources inform that adaptation; selected full FPF [PSDA and MKT](../../bibliography.md#OM.G08:FPF-SERVICE-CHOICE-9d38fbf), [FIN.2](../../bibliography.md#OM.G08:FPF-FIN2-9d38fbf) and [ECO](../../bibliography.md#OM.G08:FPF-ECO-SERVICE-9d38fbf) methods provide additional current foundations.

Source boundaries and editions are retained in G08. The service examples and receiving products are AOM adaptations, not source-author endorsement. Original AOM expression: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
