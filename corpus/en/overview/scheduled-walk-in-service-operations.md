---
id: OM.G13
kind: guide
title: Scheduled and Walk-in Service Operations
version: 0.1.0
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-02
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
    description: The local dossier supplies selected capacity, variability and service cases, including joint resources and protection of a named start; numerical targets and reported gains are not transferred.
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
relations:
  - type: explains
    target: OM.P04
    note: Prepare and admit the next useful service operation, including a diagnostic visit whose eventual remedy is unknown.
  - type: explains
    target: OM.P05
    note: Fit customer participation, qualified staff, space, equipment and turnover into usable windows while protecting existing commitments.
  - type: explains
    target: OM.P06
    note: Distinguish a booking, a conditional outlook and an agreed start or result promise, including changes after a missed window.
  - type: explains
    target: OM.P07
    note: Apply the actual priority rule to an urgent arrival and account for displaced appointments and recovery.
  - type: explains
    target: OM.P12
    note: Carry the case and remaining responsibility from reception through the service and any later result delivery.
  - type: explains
    target: OM.P02
    note: Preserve request, booking, arrival, readiness, start and result events, including unfinished waits and cancellations.
  - type: uses_model
    target: OM.M03
    note: Explain how shared service capacity and future arrivals can create waiting even while the current station is free.
  - type: explains
    target: OM.P15
    note: Recover the consequential service route and joint-resource arrangement when the booking calendar omits them.
---

# Scheduled and Walk-in Service Operations

A customer arrives without an appointment. The practitioner is free, but the next booking starts in twenty minutes. Can reception offer service now? Establish what the new service needs through completion and restoration of the resources, what the existing booking promises, and which conditions permit the service to start. The next customer being absent now does not settle any of those questions.

Use this profile when a service needs the customer and qualified provider to participate together within a usable time window. Examples include consultations, visitor services, individual lessons, personal services and customer service centres. Participation can be remote. The operating problem is combining appointments and unscheduled arrivals with actual readiness, variable durations, limited resources and obligations to other customers. An unused service hour cannot be stored for a later customer, although materials, information and some preparation can be provided beforehand.

<a id="OM.G13:scope"></a>
## Which service and promise are we deciding?

Start with the result the recipient needs and the decision due now. An appointment can promise a start time, arrival window, place in a queue, consultation or completed result by a later date. Recover its actual terms. Booking a consultation does not establish a remedy; completing the consultation does not establish delivery of a separately promised report. A routine service with ready inputs and an adequate standing rule can proceed without a new planning exercise.

Choose by the decision, not the organization's industry. For the diagnosis, maintenance or restoration of an identified physical asset, use [G12](maintenance-field-service-operations.md); this guide can supply a customer-attendance decision within that service. For a parcel's network route and pickup commitment use [G11](marketplace-fulfillment.md). For software delivery or production quantities use [G09](software-operations.md) or [G10](manufacturing-operations.md). An asynchronous case whose customer need not participate at a scheduled time may need only the general methods in [G04](compose-patterns-through-receiving-results.md).

In healthcare, the relevant professionals and governing arrangements supply clinical priority, eligibility, safe procedures and required aftercare. In other services, retain their own professional, accessibility and duty-of-service conditions. This profile organizes the operating choice; a utilization calculation supplies no authority to change those conditions. An independently authorized urgent response follows its applicable rule, with consequences for other work accounted for.

<a id="OM.G13:events-and-waits"></a>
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

**Constructed clock example.** A request arrives Monday at 09:00. The customer attends Wednesday at 09:00, service starts at 09:20 and ends at 09:40. The promised reviewed result is delivered Thursday at 12:00. On the stipulated continuous calendar clock, the initial wait is 48 hours, the in-day wait is 20 minutes, contact lasts 20 minutes and request-to-result time is 75 hours. Reducing the in-day wait changes one component; it does not establish that the later delivery became earlier. Use a business-time clock only when that is the declared measure. [P02, Qualify the Evidence](../patterns/OM.P02-qualify-the-evidence.md)

<a id="OM.G13:readiness"></a>
## What must be ready before booking and before starting?

Identify the next service and what it needs from the customer, qualified staff, place, equipment, information and prior preparation. Establish when each contribution is needed. A long preparation lead time can constrain which appointment may be offered; another input can legitimately arrive before its later use. Recheck consequential conditions before the actual start, because the booking's earlier basis may have changed.

Make preparation usable for the customer. Explain what to bring or do, when it is needed and what help or alternative is available where the arrangement permits one. Customer effort, accessibility and ability affect feasibility. Do not treat every preparation task as free work the customer must perform. Reminders can support attendance, but an unacknowledged message does not establish receipt or readiness.

For a diagnostic consultation, the required preparation supports diagnosis; it need not contain the diagnosis or final treatment plan. **Constructed positive case:** a consultation has an authorized 20-minute window, a qualified practitioner, the required history and access. The unresolved cause is what the consultation is intended to investigate. Admit that bounded service under its standing rule and return the finding or next investigation; do not promise a completed remedy. If indispensable access is absent, hold the dependent operation and identify useful permitted work, such as obtaining that access. [P04, Prepare and Admit Work Proportionately](../patterns/OM.P04-prepare-and-admit-work-proportionately.md)

<a id="OM.G13:joint-window"></a>
## Does the complete service fit a usable window?

Recover the resource occupations, including customer participation, setup, turnover, required documentation and any downstream receiving capacity that affects continuation. A practitioner can be needed during only part of an equipment run; use the actual attendance rule. A room may remain occupied after customer contact ends. Travel, interpreters, receiving specialists, breaks and calendar closures matter when they constrain this service. Do not add a generic allowance already included in the stated duration.

Place the required occupations together. **Constructed joint-window case:** a practitioner is available 10:00–10:30 and an equipped room 10:20–10:50. A service needs both for twenty uninterrupted minutes. Their common window is only ten minutes, so this arrangement cannot supply that service. If the practitioner is instead available until 10:40 and the customer and other requirements hold, 10:20–10:40 is a feasible placement. Two separate thirty-minute totals do not establish either conclusion.

A later recovery place, review or result-delivery step can govern how many visits can start or what can be promised. Include it when the route actually needs it; not every service has the hospital's route. If the local visit can validly finish before a separately arranged result, keep both commitments visible. Pooling queues helps only to the extent that customers and tasks can use the pooled capability. Different skills, equipment, location or preparation can make an apparently spare resource ineligible. [P05, Protect Shared Capacity and Control Release](../patterns/OM.P05-protect-shared-capacity-and-control-release.md)

<a id="OM.G13:walk-in"></a>
## Can we take a walk-in before the next appointment?

Recover the existing reservation and any earlier-call protection. Compare the proposed service through resource release and readiness for the protected work. Finishing customer contact is insufficient if cleanup or handover still occupies the required resource. Use a supported duration or bounded scenario; an average does not establish an upper bound. Preserve the actual start rule and any competing priority, even when the timing fits.

**Constructed comparison.** At 09:40 the practitioner and room are ready. The next agreed service starts at 10:00; no earlier-call requirement applies. A walk-in is ready, the standing rule permits the walk-in if that start is preserved, and all consequential work uses these resources in sequence.

| Supplied work and turnover | Result and operating choice |
|---|---|
| 15 minutes of service plus 10 minutes of turnover | Resources become ready at 10:05. This option conflicts with the 10:00 start; offer another feasible service or window, or obtain an applicable revision. |
| 15 minutes of service plus 5 minutes of turnover, both fixed in this constructed case | Service 09:40–09:55, turnover 09:55–10:00. The walk-in can be admitted under the supplied rule. There is no additional margin. |
| Service may take up to 20 minutes, plus 5 minutes of turnover | The 09:40 start does not preserve 10:00 across that allowed range. A typical 15-minute service is insufficient grounds for the same promise. |

The exact-fit case is feasible on its stated premises; do not invent a mandatory buffer. If actual protection requires an earlier ready time or a response during the interval, test that condition instead. A free practitioner can make another service possible; whether it can start still depends on the other conditions.

<a id="OM.G13:changes-and-offers"></a>
## What changes after lateness, cancellation or a no-show?

Use the actual terms to establish whether a reservation remains protected, may be reassigned or needs a decision. Do not invent a universal grace period. A customer missing at 09:50 for a 10:00 booking has not thereby cancelled. If an effective cancellation has released the window, check the replacement customer's readiness and arrival time before promising it. Preserve the original case and any remaining service duty.

A waiting-list offer and a confirmed booking are different events. State how long an offer holds a place, what counts as acceptance and how competing offers are resolved. Use the existing allocation mechanism where it already prevents multiple commitments. **Constructed offer case:** one released place is offered to three people under a first-confirmed rule. After the first eligible confirmation, record the reservation and close or resolve the other offers. Do not confirm that same exclusive place to all three. A different policy can hold the place for one person until an explicit expiry.

Treat overbooking as a separate operating choice. A historical 20% no-show rate does not mean that a specific fifth customer will be absent or that simultaneous attendance fits. Examine comparable arrivals, dependence between them, durations, eligible resources, waiting and overtime consequences, permitted priorities and customer terms. A forecasted benefit must be balanced against the attainable crowded case and its actual response. An established qualified policy can be used within its conditions; this profile supplies no universal overbooking percentage. [P06, Reconcile Scope, Forecast and Promise](../patterns/OM.P06-reconcile-scope-forecast-and-promise.md)

If an urgent arrival changes the order, apply the appropriate priority and authority, then identify displaced starts or results and the feasible recovery. Inform affected recipients in time for a useful choice. Communication can reduce uncertainty or enable a later arrival; it does not itself shorten the service delay. [P07, Admit an Expedite and Account for Displacement](../patterns/OM.P07-admit-an-expedite-and-account-for-displacement.md)

<a id="OM.G13:protection-and-load"></a>
## What should spare time protect, and when can it be used?

Identify the result or response that needs protection: the next booked start, a permitted urgent arrival, a variable service overrun or restoration of service later in the day. Retain staff recovery and the qualified support that must remain available. Capacity reserved for a known start differs from capacity that must respond to a call at any moment. A two-hour gap or a chosen utilization target is not a universal requirement.

Useful preparation can occupy reserve if its complete interruption and return preserve the selected service. Include detection, reaching a permissible stopping point, saving or transferring the work, releasing resources and restoring the protected setup. **Constructed response case:** a supplied anytime-call rule requires readiness within five minutes. Detection takes at most one minute, stopping and saving one, and restoration three, with no other waiting or resource conflict; the complete return fits. An auxiliary activity with a noninterruptible ten-minute phase cannot meet the same claim. Calling it low priority does not change its interruption behavior. The protected service must also have the capacity it needs after the return. [OPS.8.2](../../bibliography.md#OM.G08:FPF-OPS-SCHEDULED-SERVICE-9d38fbf)

For recurring congestion, inspect arrivals and remaining work over the intervals that matter. Daily average demand and capacity can fit while all invitations or appointment blocks concentrate arrivals at one time. Compare externally variable walk-ins with peaks created by the booking or release policy. Possible responses include better preparation, changed appointment spacing, qualified pooling, protected capacity or revised promises. Each has conditions and costs; no single lever is mandatory.

Capacity and variability interact: continuously filling a variable service can leave no timely response to overruns and future commitments. Diagnose the relevant period and route before adding staff or demanding faster work. More people waiting does not itself increase the constrained service's output. A queue of ready customers can prevent starvation, but the customers' time and the obligation to serve them remain real. The replenishment of a ready queue and permission to admit a new case are separate decisions. [M03, Shared Capacity, Active Work and Waiting](../models/OM.M03-shared-capacity-active-work-and-waiting.md)

<a id="OM.G13:completion-and-measures"></a>
## What result was delivered, and which cases remain open?

Follow the promised result beyond the visit when necessary. A report needing review and delivery remains outstanding after the practitioner finishes contact. Establish the receiving responsibility for that continuation and the evidence needed under the existing service terms. A booking-system status cannot establish a clinical, technical or professional result by itself. A required signature should be obtained; an extra signature is unnecessary where a sufficient standing acceptance rule already applies. [P12, Reconcile Handoffs and Recover Orphaned Work](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md)

Choose measures for the decision: time to an offered appointment, attendance, delay to start, total time at the service, time to the promised result, abandoned waits, repeat visits and affected customer classes. Define the unit, eligible population, events, clock, cutoff and observation coverage. Keep open or overdue cases in the appropriate population. A later planned visit is not automatically rework; a new booking number does not make an unresolved original problem a new success.

**Constructed service account.** Eight cases owe a reviewed result by today's cutoff. Five received it on time, one finished its visit but awaits review, one was rebooked with no effective change to the original result deadline, and one is still waiting. On this supplied basis, fulfillment is **5/8 = 62.5%**. The other dispositions remain visible. If the agreement concerns appointment attendance instead, use the attendance population and event; do not relabel this result measure. A legitimate revision can change future terms while preserving what was originally promised and when the change took effect.

When the metric improves, compare the recipient's outcome as well as the internal boundary. Moving customers outside admitted WIP can lower measured internal time while leaving their original wait unchanged. No-show and cancellation denominators need their actual eligibility rules, including when the cancellation occurred. Unobserved demand or incomplete records remain unknown, not zero. Investigate apparent changes in case mix or recording before attributing a gain to the new schedule.

<a id="OM.G13:working-result"></a>
## What should the coordinator or recipient receive next?

Return a first usable result for the question, using the facts already available. Reuse the booking or service record where it can carry the decision; these are alternative products, not a required document set.

| Question | Method and useful product |
|---|---|
| Can this visit start? | P04: the named service, readiness conditions, usable window, start decision and the exact missing contribution, if any. |
| Can we serve the walk-in without losing the next booking? | P05: an interval schedule through turnover, protected event, displaced work and supported alternatives. |
| What can we promise after a cancellation or delay? | P06: the current terms, supported offer or revision, unresolved conditions, actual decision holder and next useful update. |
| Who acts after the consultation? | P12: the case, promised result, completed contribution, next receiving responsibility and handoff evidence. |
| Why are customers waiting despite apparent free capacity? | P15 and M03: the relevant service route and shared windows, competing explanations, and the observation that would distinguish them. |
| Has the change improved service? | P02: the declared population and event boundaries, original and current waits, open cases, comparable periods and limits of the evidence. |

Read the selected method in full when applying it. A simple settled case can finish with a short decision in the existing record. For an unresolved case, name the observation or qualified determination that would change the next action. Reopen affected decisions when readiness, attendance, duration, resource access, priority or the promised result changes; keep still-valid arrangements.

<a id="OM.G13:attribution"></a>
## Attribution and source scope

This is an authored AOM application profile. All numerical examples above are constructed, with their conditions stated. [Hospital Operations](../../bibliography.md#OM.G08:HOPP-LOVEJOY-HOSPITAL-2013) contributes appointment and visit-day queues, synchronization, preparation and downstream service completion. The [Operations Science Applied dossier](../../bibliography.md#OM.G08:Operations-Science-Applied-2026) contributes service-dependent protection, joint resources and the implications of variability. Overlapping cases in those sources are not independent replications; their numerical settings are not service rules here.

[Built to Fail](../../bibliography.md#OM.G08:ZABELLE-BUILT-TO-FAIL-2024) contributes readiness distinctions, schedule-induced bunching and protection tied to the service. [The Book of TameFlow](../../bibliography.md#OM.G08:TENDON-TAMEFLOW-2022) contributes right-sized preparation, external waiting and capacity distinctions. [Hyper-Productive Knowledge Work Performance](../../bibliography.md#OM.G08:TENDON-MUELLER-HYPER-PRODUCTIVE-2015) contributes the separation of replenishment and admission. [TameFlow Patterns](../../bibliography.md#OM.G08:TAMEFLOW-PATTERNS-2016-02-18) informs contextual application and connected patterns; it supplies no appointment or no-show model.

[FPF Library's OPS.8.2, OPS.10.2 and OPS.13](../../bibliography.md#OM.G08:FPF-OPS-SCHEDULED-SERVICE-9d38fbf), by Anatoly Levenchuk, were read in full through MCP FPF Tools at source commit `9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf`. They supply complete return to protected work, joint scheduling and the distinction between a supported plan and a service commitment. Source boundaries and editions are retained in G08. The service examples and receiving products are AOM adaptations, not source-author endorsement. The books and local dossiers are not distributed or licensed by the AOM text license. Original AOM expression: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
