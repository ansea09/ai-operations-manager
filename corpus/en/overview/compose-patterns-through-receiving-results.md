---
id: OM.G04
kind: guide
title: Compose Patterns through Receiving Results
version: 0.16.1
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - library-use
  - work-requests
  - flow-capacity
  - commitments-forecasting
  - handoffs-acceptance
  - practice-capability
  - service-portfolio
intended_use: Select a useful continuation from an obtained result and changed conditions while preserving obligations and allowing reuse or stopping.
applicability:
  - Several methods are relevant but their actual input and result dependencies are unclear.
  - A new observation or result changes the appropriate continuation.
  - Someone needs to describe a problem before choosing a remedy or deciding what to investigate.
  - A reader describes a delivery delay, displaced commitment or repeat contact and needs to distinguish possible explanations.
  - A reader needs English software search entry points for a work request, build failure or QA handoff.
source_refs:
  - id: AOM-FPF-METHOD-ROUTES-2026-12-01
    description: FPF Core C.22.2 and C.40.PC inform the questions about the affected work, its consequences and the scale at which an improvement could matter.
  - id: FPF-OPERATING-DIAGNOSIS-9d38fbf
  - id: DECISION-QUALITY-FRAME
  - id: HERNAN-ROBINS-WHAT-IF
  - id: TAMEFLOW-PATTERNS-2016-02-18
    description: Patterns and Pattern Languages, especially resulting context, related patterns and confidence assessment; the available unfinished 45-page installment was read in full.
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored receiving-result contracts and constructed branching examples informed by the cited sources; public editions and contributions are identified in the bibliography.
relations:
  - type: explains
    target: OM.G09
    note: The release example distinguishes work waiting for access, a decision or a coordinated change across teams.
  - type: explains
    target: OM.P16
    note: An actual receiving input and fit condition determine a continuation; listed order does not.
  - type: explains
    target: OM.P20
    note: Different supported explanations of one aging signal can require different operations or no new work.
  - type: explains
    target: OM.P22
    note: Routes indicator, target and dashboard design directly to a decision-bound measurement contract before periodic interpretation.
---

# Compose Patterns through Receiving Results

Use this guide to connect methods when their results serve one operating question. The output is a supported next use, a conditional continuation, a reuse decision or a sufficient stop. Pattern numbers, linked titles and publication order do not prescribe a process. Read the receiving procedure and its ordinary limits before recommending it.

<a id="OM.G04:from-intent-to-an-agreed-result"></a>
## From Intent to an Agreed Result

Which question is still open?

| Question | What to do with the answer |
| --- | --- |
| What decision or purpose prompted this request? | [OM.P01](../patterns/OM.P01-recover-and-test-the-initial-intent.md) returns the confirmed purpose and when it applied, or the plausible readings and what each changes. |
| What contribution does this recipient need from the performer, and by when? | [OM.P02](../patterns/OM.P02-ground-and-qualify-a-work-request.md) establishes the assignment, its grounds and how far the performer can proceed. |
| What will the parties count as delivery? | [OM.P03](../patterns/OM.P03-frame-the-agreed-result.md) identifies the agreed result, criteria for the presented version, the accepting authority and outstanding terms. |

Start at any of these questions. At any stage, use [OM.P04](../patterns/OM.P04-qualify-the-evidence.md) when the decision depends on what a record establishes. Use [OM.P05](../patterns/OM.P05-support-the-claim.md) when the recipient needs the author's reasoning from the premises to a conclusion. A sufficient current agreement, directly applicable record or already justified conclusion can settle its own question.

<a id="OM.G04:start-observation"></a>
## Describe what is happening

Unsure where to start? Describe one occasion in your own words. What happened, and what result did someone need? You can begin with a complaint, a suspected cause or an idea for a fix. You can also say which part you do not yet know.

<a id="OM.G04:frame-the-problem"></a>
### How can I describe the problem before choosing a solution?

**After the episode, ask about consequences.** What changed for the person who needed the result? If this keeps happening, what could follow, and by when? Use what the person already told you. A late notice may have prevented someone from acting, or they may still have had time. Keep what happened, what someone expects and what remains unknown distinct. Put the problem into one sentence the person could correct or share. Keep any proposed tool or suspected cause alongside their account.

“We need a dashboard. Yesterday the customer called after noon to say the order was late. That was the first our shift lead heard of it.” A first **problem statement** could be “On yesterday’s order the shift lead learned of the delay from the customer after noon. We do not yet know whether the lead could still reroute the order then.”

Ask the person to reframe what matters in their own words before choosing a remedy. Here, ask “Which difficulty should the sentence capture for your shift, and how would you put it in your words? Was it when the lead heard, when the order arrived, or something else?” Use the correction in the next version. If their account already states the affected work and the gap clearly, use it. A problem statement can be the whole requested result.

**Before choosing a method, ask about the scale of possible improvement.** This applies when the task chooses an intervention, process or rule change, capacity reallocation, trial or investment. Ask the user directly in your first reply, even if they have proposed a fix. “If this difficulty eased, what could improve for the recipient, by roughly how much and over what period?” Use their language and a unit that matters to them, such as orders received on time. If their facts already support a bound, give its basis and ask what part of that opportunity they could realistically reach. Wait for their answer before recommending a method. A qualitative answer or one material obligation can be enough. If they say the scale is unknown, identify one observation that could narrow it. Do not require this stop-question when the user is not asking to change the operation—such as reconstructing how an arrangement currently works ([OM.P17](../patterns/OM.P17-reconstruct-the-operating-arrangement.md)), qualifying data or flow records ([OM.P04](../patterns/OM.P04-qualify-the-evidence.md)), selecting or checking a metric or reporting system ([OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md), [OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md)), or verifying handoff responsibility and acceptance ([OM.P15](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md), [OM.P11](../patterns/OM.P11-verify-acceptance-and-closure.md)); for descriptive or orientation accounts, state clear reopen conditions instead.

Suppose 12 of 60 orders missed their promise last month. Those 12 receipts had room to improve. Only four had a recorded warning before the last rerouting opportunity. Acting on those warnings could have helped at most four of the 12. Whether another route was feasible for any of the four is still open. To estimate what a dashboard would add, compare it with how the shift already receives warnings and account for the work it would take to respond.

When the inquiry is open, volunteer one specific next step even if the person only described events. For one of the four orders, compare the warning time, the routes actually available and the promised receipt time. If the user needs a record, put the known events in a timeline and identify the dispatch entry that could fill the gap. For help framing the problem with FPF Tools, follow the [connection and method guidance](mcp-retrieval-and-fpf-reference.md#OM.G17:when-to-use-fpf-tools).

- The intended result or the person who needs it is still unclear. Read [OM.P02](../patterns/OM.P02-ground-and-qualify-a-work-request.md). A problem statement naming the affected work and the result needed.
- The affected work is clear but accounts disagree about what happened. Read [OM.P04](../patterns/OM.P04-qualify-the-evidence.md). A comparison of the accounts and the observation that could settle the difference.

If a warning reached the team while someone could still act, trace the decision or handoff. If the first warning came after that opportunity, check where an earlier signal could have been obtained. Keep possible explanations open until an observation can distinguish them. For a future risk, use a bounded scenario and identify what would make it observable.

For a recurring operating problem, choose the question that matches the receiving decision. Each card gives competing explanations and the fact that changes the next action.

- [Why are orders late when everyone is busy?](#OM.G04:problem-late-orders)
- [Why does every urgent job seem to create another one?](#OM.G04:problem-expedite-displacement)
- [Why are customers contacting us again?](#OM.G04:problem-repeat-contact)
- [Why does the backlog stay high after the outage or absence ended?](#OM.G04:problem-persistent-backlog)
- [Why did delivery lead time grow after AI or automation sped up one step?](#OM.G04:problem-ai-local-speedup)
- [Did a local metric improve by borrowing shared capacity or shifting the boundary?](#OM.G04:problem-borrowed-metric-gain)

Open [Ground the requested work](#OM.G04:diagnostic-ground-request) when the effect, recipient or criterion still changes the decision. Open [Prepare the next useful step](#OM.G04:diagnostic-prepare-next-step) when the purpose is clear and the choice concerns how to investigate or act. An existing procedure or sufficient answer can settle the question directly.

<a id="OM.G04:unexplained-outcome"></a>
### What if the usual explanations leave something unexplained?

Name the fact each explanation leaves open. “Could this still happen if the suspected delay never occurred?” Follow the result into the next person's work. Check what the record counted, what the recipient actually needed and whether two conditions had to coincide. Keep a new explanation when it accounts for a missing fact or predicts a different observation. Show what you would expect to see under each live explanation. When the cases differ, say which ones each explanation covers. [Compare mechanisms and revise the finding](../patterns/OM.P06-discriminate-the-operating-constraint.md#OM.P06:unexplained-outcome).

Before recommending another check, say how its possible findings would change a decision or the explanation owed to someone. Could the result arrive in time, at what cost and with what access? If every finding supports the same urgent action, take that action under the existing authority. Any later investigation needs its own purpose. [Decide whether a check is worth doing](../patterns/OM.P16-select-a-method-and-prepare-the-next-step.md#OM.P16:value-of-a-check).

<a id="OM.G04:start-proposed-change"></a>
## Check a proposed change

“We need a dashboard for late orders.” Keep that proposal alongside a first account of what people find difficult today. If the difficulty is unclear, ask the user to describe one occasion and correct the account in their own words. What actually happened to the person who needed the result? If work continues this way, who could be affected, how and by when? Use any answers already given.

**Ask the user directly about the scale of the possible improvement in your first reply.** For a shift lead who needs time to reroute an order, ask “Compared with today, how many more orders a week do you think the team could deliver on time with an earlier warning?” Adapt the question to the person, the outcome and a meaningful period. A rough range or an important consequence for one recipient can be enough. If the user already gave an estimate, use it to ask how much of the improvement this change could plausibly deliver.

Make the question the next step. Wait for their answer before selecting a method, outlining a trial or recommending an implementation. If the answer is already in the request, use it now. Do not apply this stop-question when the user is asking to design, select or check a system of operating indicators or reporting contracts ([OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md)), reconstruct how a current arrangement works ([OM.P17](../patterns/OM.P17-reconstruct-the-operating-arrangement.md)), qualify records ([OM.P04](../patterns/OM.P04-qualify-the-evidence.md)) or verify acceptance ([OM.P11](../patterns/OM.P11-verify-acceptance-and-closure.md)); for descriptive or orientation accounts, state clear reopen conditions instead.

**Show what the answer changes.** Restate the difficulty, who experiences it and what improvement is within reach. In a constructed example the shift lead says every warning came in time, but no alternative vehicle was available on three trips last week. Investigate whether a vehicle could have been available on those trips. If a vehicle was available but the warning came too late, trace when a usable warning could have reached the lead. Either answer changes what to examine before investing in a dashboard.

If they say they do not know, accept that answer. Compare one recent warning with the last feasible rerouting time to see whether earlier notice could have helped on that trip. If the customer has already been promised a daily list, its delivery can proceed on that agreement. If the facts defeat the initial account, [reopen the explanation](#OM.G04:unexplained-outcome).

If someone wants to simplify or stop an existing project report and its use is unclear, [check who relies on the latest report](../patterns/OM.P18-trace-a-work-product-into-actual-use.md#OM.P18:project-report). Check which obligations would still apply. If that settles the question, give the report owner a recommendation and stop.

Open [Ground the requested work](#OM.G04:diagnostic-ground-request) when its use or recipient remains unclear. Open [Prepare the next useful step](#OM.G04:diagnostic-prepare-next-step) when the grounds support a test, design choice or delivery step. Give the recipient a first version of that product. Enter the stated purpose, the proposed change and the scope of any agreement. For a missing fact, say where to check it and how it would change the decision. Reuse an adequate existing result when available.

<a id="OM.G04:operating-questions"></a>
## Choose an operating question

For IT project, delivery and operations management, begin with the [Software Operations profile (OM.G09)](software-operations.md). It connects the software change and the running service to the specific receiving decision. Use the general routes below when the work calls for a broader operating question or the profile is unavailable.

For a production planner deciding which order can enter a cell, or a plant manager choosing a buffer, lot size or delivery date, open [Manufacturing Operations (OM.G10)](manufacturing-operations.md). G10 also covers the kit and receiving window at a production line. For a seller shipment, a missed hub departure, a saturated pickup point or a disputed return across a distribution network, start with [Marketplace Fulfillment and Pickup Networks (OM.G11)](marketplace-fulfillment.md).

For a physical asset that needs diagnosis, planned maintenance or restoration, open [Maintenance & Field Service Operations (OM.G12)](maintenance-field-service-operations.md). It connects the required function to the feasible visit, intervention and evidence of restoration. Choose by the decision, so a dispatch software release still uses G09 and a production promise affected by downtime may also need G10. Follow the method that supplies the missing result.

For an appointment, walk-in, late arrival or cancellation where the customer and provider must meet in a usable window, open [Scheduled & Walk-in Service Operations (OM.G15)](scheduled-walk-in-service-operations.md). It distinguishes booking, attendance, readiness and the promised result, then connects the immediate admission or service decision to the relevant method.

For an administrative request, access decision, expense reimbursement, claim disposition or account correction, open [Case & Transaction Operations (OM.G16)](case-transaction-operations.md). It separates received information, sufficient evidence, authority, execution and the recipient’s usable result. Choose by that result; preparing a case review with colleagues remains a general usage scenario, not a reason to select this profile.

Begin with the result the user needs and the consequential fact that remains open. The routes below connect familiar situations to questions the library can answer. Several routes may contribute to one result; choose the missing contribution and reuse a sufficient current account. The [purpose guide G06](operations-management-purpose-and-architecture.md) explains the whole operating practice, while the [concept index G07](../concepts/operations-concepts-and-distinctions.md) resolves terms whose meaning changes the route.

| Situation and topic | Question to establish | Candidate and useful first result | Branch, reuse or stopping condition |
| --- | --- | --- | --- |
| The purpose is known, but the contribution or recipient of a proposed solution is unclear (`work-requests`) | What warrants this work, and which next step can its present grounds support? | P02 returns a qualified request; P16 selects an approach when the request is already sufficient | Reuse adequate grounding. Use [OM.P03](../patterns/OM.P03-frame-the-agreed-result.md) when the purpose is clear but people disagree on what the recipient needs to receive. A clear small repair can use its known procedure; an inquiry may legitimately start with an unknown answer. |
| A worthwhile task cannot start (`work-requests`) | Which inputs, access, capability, window or admission condition is missing for this specific operation? | P07 returns a proportionate readiness and admission account | Readiness for inquiry differs from readiness for implementation. Open [OM.M01](../models/OM.M01-incomplete-preparation-and-rework-load.md) when a missing input may have caused repeat work. A resource conflict can require P08; lack of a filled template does not establish unreadiness. |
| Work waits while several teams report spare capacity (`flow-capacity`) | Which actual resources and receiving conditions do these operations share? | M03 explains candidate conflicts; P17 recovers a missing arrangement and P08 checks a consequential order | Reuse a sufficient schedule. Distinguish input waiting, joint work and independent provision before proposing more capacity. |
| A queue is growing or a bottleneck is alleged (`flow-capacity`) | Which condition limits the required result, and which observation can distinguish the explanations? | P06 returns a supported bound or discriminating inquiry; P04 qualifies the needed events | A long queue or high utilization alone does not identify the constraint. Stop when the named decision has sufficient grounds. |
| A date is requested or a promise is at risk (`commitments-forecasting`) | What result and scope are required, what supports the outlook, and who can change the commitment? | P09 returns a reproducible forecast or bounded scenario and the needed agreement decision | A known feasible calendar may settle a bounded date question. Use [OM.M04](../models/OM.M04-missing-scope-and-false-forecast-confidence.md) if the forecast may end before a required step. A probability needs its own sampling/model basis; a revised forecast does not revise the promise. |
| A new urgent request displaces accepted work (`commitments-forecasting`) | Which urgency rule applies, what response is necessary and what must be recovered? | P10 returns an urgency and displacement disposition | Preserve independently authorized protection. Use P08 or P09 only for an unresolved feasibility or promise consequence. |
| A completed result has no evident next action (`handoffs-acceptance`) | Was responsibility accepted under the actual transfer or queue rule, and what continuation is still required? | P15 returns a reconciled handoff account or a bounded unresolved finding | An owned queue can settle responsibility without a personal acknowledgement. If responsibility is clear but closure is in doubt, use [OM.P11](../patterns/OM.P11-verify-acceptance-and-closure.md). Reuse an accepted current result; missing capacity is a different question. |
| Developer tooling, support or review work is absent from the plan (`handoffs-acceptance`) | What necessary work is missing from this representation, and where is its load already counted? | P14 returns a reconciled work and demand account | Expose the contribution without double counting. Use P15 only if its required continuation also lacks established responsibility. |
| A delivered method or tool does not support its intended use (`practice-capability`) | What happens when the recipient actually uses this version under current conditions? | P18 follows a use episode; P19 establishes the necessary practice and support account | M09 and M10 supply possible explanations for drift or repeat checking. A delivery record alone cannot select the remedy. |
| Improvement or training competes with delivery (`practice-capability`) | Which feasible alternative preserves current obligations while changing future provision? | T01 and M11 frame the choice; P12 compares the operating consequences | Count transition and recurring support. Use [OM.M08](../models/OM.M08-local-automation-and-displaced-burden.md) if automation saves time in one role and may add work elsewhere. Reuse adequate capability evidence; a claim of saved hours does not establish avoided cash payments. |
| Several locally feasible starts threaten service or later commitments (`service-portfolio`) | Where do the cases claim the same qualified windows, reserve or future operating provision? | P21 returns a cross-case comparison with protected commitments and the decision still required | Stay with P08 when a local arrangement settles the whole question. Use [OM.M07](../models/OM.M07-service-commitments-external-work-and-manual-fallbacks.md) if a provider delay puts a service promise at risk and someone proposes a manual fallback. A new release may replace old support rather than add net demand. |
| A team needs to choose, rebuild or audit operating metrics, KPIs, targets or a dashboard (`service-portfolio`) | Which decisions and recipient outcomes must each indicator serve, under what contract, role and paired protections? | [OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md) returns a decision-bound indicator contract and policy pin | Qualify historical baselines with P04; interpret period results and regime trade-offs with P20; test proposed practice changes with P13. Keep targets separate from forecasts, promises and individual rankings (M13). |
| A dashboard signal, target miss, routine period review or regime change needs interpretation (`service-portfolio`) | What does the quantity mean across the active regime, which explanation is supported and what response rule applies? | G03 and P04 recover the signal's basis; P20 selects a supported response or periodic disposition | M05, M12 or M13 can change the explanation. Send a stable but unsatisfactory process or policy trial to P13, and proxy drift or broken indicator roles back to P22; keep necessary immediate protection available. |

For evidence, workload or result terms used in several rows, consult the corresponding G07 entry and return to the selected full method. Topics are navigation facets, so a unit can belong to more than one. They do not define a compulsory order, a diagnosis or permission to act.

For one delayed handoff, follow the existing transfer and recover its next operation. If the recipient instead needs a common rule for the next hundred handoffs across independently managed queues, the work product changes. A cross-system mapping needs a permitted use and exceptions. A proposed change to the handoff procedure needs conditions under which the teams would keep it. Choose the applicable [source and method for the new decision](mcp-retrieval-and-fpf-reference.md#OM.G17:when-to-use-fpf-tools).

<a id="OM.G04:problem-late-orders"></a>
### Why are orders late when everyone is busy?

Which promised result was late for the recipient? Compare the order’s ready time, the qualified work window, actual processing, receipt and posting.

If eligible work waited through occupied windows, compare release, repeat demand and actual qualified capacity. If the required input came after a free window, find what controls readiness. If receipt was timely and only posting was late, the reporting record is the immediate correction. Retain the original customer clock when comparing changes. A due order can need protection before anyone has established a recurring cause.

- Several conditions could have produced the same wait. Read [OM.M02](../models/OM.M02-readiness-variability-and-queueing.md). A timeline showing readiness, usable windows and receipt, with the observation that would separate the remaining explanations.
- A particular result missed a window and the planner needs a supported response. Read [OM.P06](../patterns/OM.P06-discriminate-the-operating-constraint.md). A bounded finding about the lost result, feasible responses or the smallest check that changes the decision.

For a parcel, trace the collection promise across sites in [G11](marketplace-fulfillment.md#OM.G11:exceptions). For a restored asset, include qualification after repair in [G12](maintenance-field-service-operations.md#OM.G12:restoration-flow).

<a id="OM.G04:problem-expedite-displacement"></a>
### Why does every urgent job seem to create another one?

Which promised job lost a qualified slot when urgent work moved forward, and could it still recover in time under the existing agreement?

Compare the sequence before the request with the feasible sequence after it. A reserve that can actually do the job may preserve both promises. A shared breakdown may have made both orders late already. Keep separately the documented slot change, the forecast it supports and any new promise that an authorized person actually made. If a protective response is already due, use its applicable rule and record what still needs recovery.

- The open question is whether a priority change caused another order to lose its place. Read [OM.M06](../models/OM.M06-expedites-displacement-and-commitment-churn.md). A before-and-after sequence identifying the affected order, its recovery window and the evidence for any later escalation.
- An urgent task has arrived and someone must decide which job goes first. Read [OM.P10](../patterns/OM.P10-admit-an-expedite-and-account-for-displacement.md). A decision on what can start now, when any interrupted job can resume and who needs to act if a promise is at risk.

If the remaining decision is what date to tell a recipient, continue to [the delivery promise](#OM.G04:delivery-promise).

<a id="OM.G04:problem-repeat-contact"></a>
### Why are customers contacting us again?

Check whether the contacts concern one unresolved need, a planned follow-up or separate problems. Tell support what each customer still needs and which record or conversation could settle it.

Several complaints can come from the same person or concern different failures. Check who was affected, what they tried and what happened. Arrange any help already owed. Stop here if this settles the service question. If a proposed fix would delay a feature, take the affected users and the unresolved trade-off to [the product investment decision](software-product-organizations.md#OM.G14:product-investment).

<a id="OM.G04:contacts-after-closure"></a>
#### Why do customers call back after we close their tickets?

Link the original request, agreed service, closure event and later contact. Did the recipient still need the original result, expect a planned follow-up, or raise a new issue?

Keep one customer need separate from each contact or ticket. If an unresolved need triggered a new call, record the original obligation, the recovery available to that customer and where to inspect the first attempt. A scheduled follow-up can fulfil the agreed service. A genuinely different request has its own result. Compare paired events before inferring that staff closed cases prematurely or that more closures improved service. When the count alone changed, check the recording rule, eligible population and open cases.

- Closure counts and the recipient’s actual result appear to disagree. Read [OM.M05](../models/OM.M05-records-acceptance-and-metric-distortion.md). A reconciliation of what closed, what the recipient received and whether the counting rule changed.
- The records leave the meaning or coverage of an event uncertain. Read [OM.P04](../patterns/OM.P04-qualify-the-evidence.md). A qualified statement of what the records establish and a named source for the missing fact.
- The question is what happened when the recipient tried to use the result. Read [OM.P18](../patterns/OM.P18-trace-a-work-product-into-actual-use.md). An account of the receiving episode showing the outcome, remaining need and a justified continuation.

[G12’s repeat-visit example](maintenance-field-service-operations.md#OM.G12:repeat-work) makes the same distinction for field service.

<a id="OM.G04:problem-persistent-backlog"></a>
### Why does the backlog stay high after the outage or absence ended?

Separate what created the queue (`onset`), what keeps it from draining after normal capacity returns (`persistence` when arrivals match usable completions) and what makes it grow (`amplification` from rework or status returns).

With zero net drain margin (`completions - arrivals = 0`), the backlog stays the same size over the interval. The waiting items can change. If one new request arrives and the oldest leaves each day, two waiting requests can both leave within two days while the queue still contains two. Check arrivals, rework returns and usable completions to explain the size of the backlog. Check service order and individual ages to establish which requests are still waiting.

- Someone must decide how to drain the remaining queue or distinguish continuing causes. Read [OM.P06](../patterns/OM.P06-discriminate-the-operating-constraint.md). A bounded queue-balance diagnosis separating onset, persistence and amplification, with the feasible drain or admission response.
- Several readiness, window or variably arriving demands could explain why items still wait. Read [OM.M02](../models/OM.M02-readiness-variability-and-queueing.md). A timeline comparing item readiness, qualified windows and net drain capacity across the recovery interval.

<a id="OM.G04:problem-ai-local-speedup"></a>
### Why did delivery lead time grow after AI or automation sped up one step?

Compare time saved in drafting or coding against added review queue wait, larger diffs, exception handling, tool upkeep and release batching across the whole path to recipient acceptance.

Faster generation at an unconstrained step can shift effort and waiting onto scarce reviewers, shared test environments or batched release gates, while showcased wins often select easier tasks. Track end-to-end elapsed time, review age and rework on comparable eligible work rather than generated volume.

- Effort or waiting may have shifted from performers to reviewers, exception handlers or maintainers. Read [OM.M08](../models/OM.M08-local-automation-and-displaced-burden.md). A role-by-role comparison of total minutes, review queue impact and recurring upkeep per accepted result.
- Pipeline, DORA or tracker charts need qualification after an AI or release-gate change. Read [OM.G18](software-delivery-telemetry.md). A qualified software telemetry check separating coding speed from review wait, batch holding and deployment rework.
- The team wants a worked ledger reconciling faster coding with longer release lead time. Read [OM.C04](../cases/OM.C04-reconciling-flow-and-dora-signals.md). A step-by-step case walkthrough separating truncated Git clocks, batch wait and downstream review bottlenecks.

<a id="OM.G04:problem-borrowed-metric-gain"></a>
### Did a local metric improve by borrowing shared capacity or shifting the boundary?

Check whether the reported gain came from borrowing a shared specialist from another due queue, moving the start or closure clock, or splitting counted items rather than improving recipient outcomes.

An unagreed transfer of shared specialist hours can lift one queue's completion count while displacing due commitments elsewhere. Verify shared-resource assignments, eligible populations, open aging work and active policy boundaries (`PolicyPin`) before standardizing the change.

- A period review or favorable metric jump needs interpretation before acting or rewarding it. Read [OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md). A regime-aware period interpretation checking collateral displacement, paired protections and proportionate response.
- Reported counts may reflect a shifted clock, split tickets or changed closure rule. Read [OM.M05](../models/OM.M05-records-acceptance-and-metric-distortion.md). A reconciliation of recorded counts against recipient acceptance and unchanged counting boundaries.
- Two queues or teams rely on the same specialist windows or shared equipment. Read [OM.M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md). A shared-capacity account exposing displaced commitments across coupled workflows.

<a id="OM.G04:delivery-promise"></a>
### Can we still commit to the delivery date?

What result was promised, to whom and on what authority? Check the latest scope, remaining work, capacity and calendar against the forecast used at the time.

- The date still needs a forecast, a commitment decision or both. Read [OM.P09](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md). A scoped forecast or bounded scenario, with assumptions and the commitment decision for the authorized decision maker.
- The immediate question is whether anyone accepted or changed an agreement. Read [OM.P04](../patterns/OM.P04-qualify-the-evidence.md). A qualified account of what the dated agreement or message establishes and what is still unknown.

<a id="OM.G04:unaccounted-work"></a>
### Where did the team’s time go?

Compare a recent work episode with the work already counted. Is effort missing from the account, or is the open decision how much to invest in future capability?

- Necessary work appears absent or hidden in an estimate. Read [OM.P14](../patterns/OM.P14-discover-and-account-for-invisible-work.md). A reconciled account of work, demand and where its load is already counted.
- The load is understood and investment competes with current delivery. Read [OM.T01](../tradeoffs/deliver-now-or-invest-in-future-capability.md). A comparison of feasible delivery and capability options, including transition cost and the obligations each would displace.

<a id="OM.G04:request-purpose"></a>
### What problem does this request need to solve?

Check the initiating observation, the person who will use the result and existing agreements. What evidence of purpose or receiving use is still missing for the next action?

- The purpose, problem evidence or receiving use still changes what should be asked for. Read [OM.P02](../patterns/OM.P02-ground-and-qualify-a-work-request.md). A qualified work request or the smallest inquiry needed to establish its grounds.
- The request is sufficiently grounded and the way forward is open. Read [OM.P16](../patterns/OM.P16-select-a-method-and-prepare-the-next-step.md). A selected method, prepared next action, work product and receiving party, with any outstanding readiness condition.

<a id="OM.G04:approval-wait"></a>
### Who owns the next step while this work waits for approval?

Check whether a person or service accepted responsibility for the next action on this version. Has the agreed time or trigger arrived? If responsibility is established and the action is not yet due, keep the existing arrangement while its conditions hold.

Should we follow up now or wait until the agreed review time? [Decide whether to follow up now](#OM.G04:diagnostic-assess-waiting).

- **Acceptance is unclear.** Check the receiving record under the agreed transfer rule. Entry into an owned queue can establish responsibility for this version. If receipt or responsibility is still unclear, ask the receiving team to confirm it.
- **The work was accepted and the action is still ahead.** If the agreed time or trigger has yet to arrive and the service conditions still hold, keep the existing arrangement. No reminder is needed now.
- **The agreed action is due.** Check whether it already took place. If it is still outstanding, ask the responsible person or queue about that specific action. A missed review alone leaves the accepted responsibility in place.

If the agreed time or trigger is unknown, check the agreement before deciding that the action is overdue. Stop when you can answer whether to follow up. Choose a method only if one of these questions remains open.

- Receipt or responsibility for the next operation is unresolved. Read [OM.P15](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md). A reconciled handoff record with receiving evidence and any authorized recovery step.
- An identified queue owns the work and the reason for delay matters. Read [OM.P06](../patterns/OM.P06-discriminate-the-operating-constraint.md). Evidence that distinguishes the limiting condition, or a bounded inquiry into the competing explanations.

<a id="OM.G04:diagnostic-routes"></a>
## Distinguish the result needed now

Use these five routes when choosing between grounding a request, preparing a next step, reconciling a transfer, checking completion and assessing a wait. They cover a closely related set of questions within the broader routes above. Choose from the result the user needs, then compare the decisive condition with the available evidence. A long request can contain several questions; resolve each consequential part without turning them into a mandatory sequence.

An empty field, a status or an old date can prompt inspection. An available agreement, accepted queue or sufficient completed result can settle it. Inspect authorized sources before asking for a missing fact, and ask only when the answer changes the route, conclusion or necessary condition of the next action. Unknown does not mean failed; a known failed condition can exclude a candidate while independent work continues.

Through MCP, request the compact directory with `get_table_of_contents(publication="AOM.Library", route="OM.G04", expected_snapshot=<current snapshot>)`, then copy a returned route ID into `route` for its full card. Use the returned example request when a contrast helps resolve the choice. Read the selected method in full; the cards describe applicability, while the assistant establishes whether it holds in the case. Reuse a sufficient result or a known procedure directly. No new method use is required merely because a route exists.

<a id="OM.G04:diagnostic-ground-request"></a>
## Ground the requested work

| Field | Content |
| --- | --- |
| question_answered | What warrants this work, and which result must its next step support? |
| result_and_use | A bounded request or precise clarification that lets the recipient choose a justified continuation. |
| fit_conditions | The purpose, intended result or consequential premise is unclear or contested after inspecting available agreements. |
| exclusion_conditions | Current grounds already suffice; the open question concerns execution, transfer or completion. A missing description alone does not establish a grounding gap. |
| discriminating_question | Has someone already agreed what result the recipient needs and how they will use it? |
| branch_consequences | If a current agreement answers those questions, use it and prepare the next step it supports. Otherwise identify the missing fact that would change what happens next. An investigation can start while its answer is still open. |
| reuse_or_stop | Stop when the request supports the named next step. Preserve adequate existing wording and reopen only a changed premise. |
| method_refs | OM.P02 |
| example_section | OM.G04:contrast-ground-request |

<a id="OM.G04:diagnostic-prepare-next-step"></a>
## Prepare the next useful step

| Field | Content |
| --- | --- |
| question_answered | Which approach can produce the next needed result, and what can someone usefully do now? |
| result_and_use | A justified recommendation or preparation note with the action, inputs, product, receiving use and unresolved execution conditions. |
| fit_conditions | The request is sufficiently grounded, but the approach or actionable continuation remains open. |
| exclusion_conditions | A current result already answers the question, or a known adequate procedure settles the continuation. A solely technical question needs the relevant technical source. |
| discriminating_question | What will help the recipient act next: a technical explanation, an answer to an open question, or a choice between commitments? |
| branch_consequences | For a technical explanation, check the relevant technical evidence. For an open fact, prepare the smallest investigation that could settle it. For a choice between commitments, compare what each option would deliver or displace. Use P03 if the purpose is clear but the receiving conditions are open. Use P16 if the approach is open. Continue any work that can proceed independently. |
| reuse_or_stop | Reuse an adequate result or continue directly when sufficient. Stop at the requested recommendation or prepared product; readiness, allocation and permission require their own grounds. |
| method_refs | OM.P16, OM.P03 |
| example_section | OM.G04:contrast-prepare-next-step |

<a id="OM.G04:diagnostic-reconcile-handoff"></a>
## Establish the receiving responsibility

| Field | Content |
| --- | --- |
| question_answered | Was responsibility for the necessary continuation accepted under the actual transfer rule? |
| result_and_use | A reconciled transfer account or bounded unresolved finding, with the specific repair the responsible service can consider. |
| fit_conditions | A required next action lacks a reliable account of receiving responsibility, and the transfer rule and available evidence can be inspected. |
| exclusion_conditions | Responsibility is already established and only timing, capacity or result acceptance remains open. Sending and receipt alone need not establish responsibility. |
| discriminating_question | Who took responsibility for this action and version, and what record shows it? |
| branch_consequences | If the receiving person or queue accepted the next action under the agreed rule, the transfer is settled. If you only know it was sent, check with the recipient. If that check confirms nobody has taken responsibility, propose how to restore the handoff and keep the original waiting time. |
| reuse_or_stop | Reuse the actual queue rule and existing acceptance evidence. Stop at a supported disposition; preserve original waiting time and distinguish recovery from performed work. |
| method_refs | OM.P15 |
| example_section | OM.G04:contrast-reconcile-handoff |

<a id="OM.G04:diagnostic-check-completion"></a>
## Check the completion claim

| Field | Content |
| --- | --- |
| question_answered | What does the available evidence establish about completion or acceptance of this result? |
| result_and_use | A comparison of the agreed scope and criteria with matching evidence, so the recipient can use the supported conclusion or resolve the uncovered part. |
| fit_conditions | The decision depends on what a status, check or acceptance record establishes for the current scope, version and receiving rule. |
| exclusion_conditions | This route cannot supply an absent professional judgment or grant acceptance authority. A local completion need not establish deployment, availability or business effect. |
| discriminating_question | Does the evidence show that this version meets the agreed criteria for the result being claimed? |
| branch_consequences | Use P11 for a decision on what to accept or close. Use P04 if the meaning or coverage of an event is disputed. Confirm the part covered by matching evidence. Where evidence is missing or conflicting, tell the recipient what remains open and how to check it. If a dependency has changed, reopen the affected conclusion and keep the independent results. |
| reuse_or_stop | Use sufficient current evidence and stop. Preserve independent completed results; a status alone neither proves acceptance nor proves that the work failed. |
| method_refs | OM.P11, OM.P04 |
| example_section | OM.G04:contrast-check-completion |

<a id="OM.G04:diagnostic-assess-waiting"></a>
## Assess whether waiting follows the arrangement

| Field | Content |
| --- | --- |
| question_answered | Does this wait have a supported continuation under the existing arrangement, or is a specific decision now due? |
| result_and_use | A supported waiting disposition with the responsible queue or role, continuation condition and any decision that must now be prepared. |
| fit_conditions | The user needs to judge a wait against the actual receiving rule, readiness condition, service obligation or review trigger. |
| exclusion_conditions | Age or status alone cannot establish lost work, a capacity shortage or a valid wait. A request for technical cause requires the relevant technical evidence. |
| discriminating_question | Has the receiving person or queue accepted responsibility for this version of the work? If so, is their next action due under the agreed time or trigger? |
| branch_consequences | If the receiving person or queue is responsible under the agreement and the next action is not due, keep the existing arrangement while its service conditions hold. If responsibility is unclear, check receipt and ownership with the receiving team. If the agreed time has arrived or the triggering event has occurred, check whether the action took place. If it is still outstanding, ask the responsible person or queue for the action now due. A missed review alone does not undo acceptance. |
| reuse_or_stop | Keep a functioning queue and its current evidence. Stop when the waiting disposition answers the question; use P16 only if preparing the due action remains unresolved. |
| method_refs | OM.P15, OM.P16 |
| example_section | OM.G04:contrast-assess-waiting |

Unsure who is responsible for continuing work on this version? Use [OM.P15](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) to prepare a handoff inquiry. The message identifies the version and asks the receiving team to confirm responsibility for the next action.

<a id="OM.G04:contrast-ground-request"></a>
## Example: an empty description with or without sufficient grounds

**Constructed pair.** Both tickets have an empty description, and the user asks what the designer can take next. In A, a current agreed brief says to replace “Total” with “Total due” in the invoice screen while preserving the amount. In B, that brief is unavailable and the intended meaning is not otherwise established. The decisive difference is available grounding.

For A, reuse the brief and return: “Use the current brief: change the invoice-screen label to ‘Total due’, preserve the amount, and give the requester a screen showing both.” A known editing procedure can suffice. For B, prepare the consequential question: “Which amount should this label describe, and can you identify one screen where the present wording is misleading?” That answer can ground a bounded change or inquiry. P02 can support the clarification; it need not be repeated for A. Neither the blank field nor the missing brief proves that the enterprise never agreed the work.

<a id="OM.G04:contrast-prepare-next-step"></a>
## Example: the same symptom serving different questions

**Constructed pair.** Both reports describe an export timing out and provide the same authorized trace. A asks why the request fails; B asks which delivery commitment to revise if the needed repair consumes the shared engineer's slot. The changed condition is the requested use of the answer.

For A, inspect the technical source and trace directly, or prepare: “Compare the recorded timeout with the documented limit and the request's elapsed stages; return the first supported discrepancy and remaining rival explanations to the engineer.” For B, return the supported limit and prepared comparison: “The trace alone does not settle which commitment to revise. Compare keeping the current slot with moving the repair into it; identify the displaced work, protection constraints and unresolved effort assumption for the person who can revise the commitment.” P16 can prepare either inquiry when that preparation is needed; the technical cause and commitment change still need their own evidence. The symptom alone does not establish a staffing remedy, and the recommendation does not revise a promise.

<a id="OM.G04:contrast-reconcile-handoff"></a>
## Example: waiting after a review was sent

**Constructed pair.** Both review records for version 3 say Waiting and name no individual. The same service rule assigns review responsibility when an eligible artifact enters its owned queue. In A, the queue receipt identifies the submitted version. In B, the available evidence establishes only a message containing a link; queue receipt remains unknown. The decisive condition is supported acceptance under that rule.

For A, return: “The service accepted review of version 3 through its queue; individual assignment is not required for this transfer. Reuse that receipt.” For B, prepare: “Check whether version 3 entered the review queue. The message proves sending; receiving responsibility remains unresolved.” P15 can reconcile that fact. If checked evidence instead establishes an unclaimed required review, propose the actual intake route and preserve the original waiting origin. The acceptable continuation depends on that finding; another reminder by itself establishes no recovery, and neither variant establishes available review capacity.

<a id="OM.G04:contrast-check-completion"></a>
## Example: the same status with different completion evidence

**Constructed pair.** Both records say Done. The agreed result is an accepted pilot export on build 8. A includes a matching acceptance record covering its criteria and pilot audience. B supplies only the status; acceptance evidence has not been obtained. The decisive difference is support for the scoped claim.

For A, return: “The pilot export on build 8 meets the agreed acceptance scope. Reuse the acceptance record; general availability is outside this conclusion.” For B, return: “Done is recorded; pilot acceptance remains unverified. Obtain the acceptance result for build 8 against the agreed pilot criteria.” P04 can qualify the evidence without claiming the export failed or reopening A.

A further controlled change tests reuse. A later edit outside the check's scope and dependencies leaves its basis intact; an edit to the parser on which the check depends reopens that claim. The useful products are respectively “Retain the unaffected check and its dependency basis” and “Recheck the parser-dependent criterion on the changed candidate; retain independently valid checks.” A new version label alone cannot decide between them.

<a id="OM.G04:contrast-assess-waiting"></a>
## Example: a review condition before and after it becomes due

**Constructed pair.** Both cases are accepted by the same service queue and wait for an environment. The service owner has agreed to review continuation when an environment slot is confirmed. In A, no slot has been confirmed and the agreed service condition still holds. In B, a slot has been confirmed but the review has not occurred. Only the trigger's state changes.

For A, return: “The service owns the queued work. Continue under the existing environment condition; the agreed review becomes due when the slot is confirmed.” For B, prepare: “The slot is confirmed, so the service owner's continuation review is due. Use the confirmation to settle the next operation and its inputs.” P15 can establish the disposition; P16 contributes only if preparing that next operation remains open. B does not become orphaned merely because review is late. Neither conclusion establishes that work started, and another breached obligation would require its own supported response.

<a id="OM.G04:software-search-entry-points"></a>
## Software search entry points

Use these English entry points when a software-work situation is easier to name than its operating question. A matching phrase identifies a candidate to read. It does not establish a cause, an ownership gap or readiness to act. Keep the original request and its evidence in the client's own working context; send only generalized terms to the public library.

| Observed situation | Question that can justify this route | Candidate and short query | Boundary or alternative |
| --- | --- | --- | --- |
| CI build failure; pipeline timeout; broken developer tooling | Is the repair request grounded in a concrete failure and the behavior to preserve? | P02: `work request` or `task framing` | An adequate repair can proceed through its known engineering procedure. For an unresolved choice of approach, consider P16: `method selection`. Build diagnosis and command syntax require the actual technical sources. |
| UI label change; copy correction; unclear interface wording | Are location, intended meaning and the affected value clear enough for this small change? | P02: `task framing` | A short request can suffice. Use P16: `next step` only when the way forward remains open; do not invent research or revenue criteria. |
| Integration contract; API retry agreement; conflicting acceptance criteria | Which behavior and contract version should implementation and checking use? | P02: `work request`; P16: `method selection` when choosing the continuation | Recover existing decisions and reusable checks first. An operating method does not select a technical endpoint or supply missing contractual authority. |
| QA result handoff; test signoff return; completed review awaiting use | Does the earlier result cover the current version, and who owns the required continuation? | P16: `next step` for reuse; P15: `handoff` for receiving responsibility | A return can follow a new version or condition. An owned queue is not orphaned work, and a completed check is not final acceptance of every later result. |

If the question is solely technical, such as the syntax of a compiler flag or a component API, use the relevant engineering documentation and source code. Finding one of these operating methods does not answer that question. Conversely, a technical setting does not make the operating question disappear when the request, choice or receiving action is unresolved.

The library uses literal word matching: all query terms must match a candidate. It does not infer synonyms or silently run semantic expansion. After a successful empty search, restate the same receiving question with fewer general words; remove a restrictive `kind` filter when looking for guides as well as patterns. The queries in the table are options, not terms to concatenate into one long request. Read the selected full method and its ordinary limits. If no candidate fits, return the precise library gap rather than force a method choice. Errors or a changed snapshot require their own recovery; they are not empty results.

These constructed examples illustrate conditional routes. P02, P16 and P15 need not run in sequence. Reuse adequate grounding, established receiving responsibility and current results; stop when the user's bounded question is answered.

<a id="OM.G04:release-waits"></a>
### Every release waits for the manager

What did the manager do that allowed the last release to proceed? Distinguish missing access, required approval and incompatible service versions. Separate the action due now from any proposal to change who decides. See [Work and decision rights across teams](software-operations.md#OM.G09:team-decision-rights).

<a id="OM.G04:give-each-operational-connection-a-receiving-meaning"></a>
## Give each operational connection a receiving meaning

An explanatory or bibliographic link can simply help understanding. When a link proposes a next operation, recover its **trigger, source result, target input, preserved conditions, remaining question, recipient/use and stop or reuse condition**. A required input may be known absent or not yet established; the dependency survives, while readiness differs. An optional alternative is not a prerequisite. Two methods can overlap or complement each other without either requiring the other's result.

The source result must name its subject/version, evidence and relevant time. The target input must match that result's actual content and qualification. Preserve the commitments, human/service protections, source limits and configuration conditions on which the continuation relies. Record any new preparation, execution, review or support burden. Knowing what would fit does not establish allocation, permission, accepted responsibility or performance.

These fields are a content contract, not a compulsory form for every answer. A short receiving sentence can be sufficient. The included [continuation contracts](../../contracts/pattern-continuations.json) make the authored examples inspectable; they are not an executable routing engine or an exhaustive dependency graph.

<a id="OM.G04:read-the-relation-in-its-declared-direction"></a>
## Read the relation in its declared direction

In a unit's metadata, the containing unit is the source and the named `target` is the destination of the relation. The [relation dictionary](../../contracts/relation-types.json) defines the source-to-target statement, permitted endpoint kinds and use rule for each type. Read an operational edge together with its `condition`, `result` and `reuse_or_stop`; the label alone does not determine the next operation.

| Relation | Read source to target as | What the result field identifies |
| --- | --- | --- |
| `requires_result` | The source needs a result that the target can supply under the stated condition | The target's result consumed by the source |
| `continues_with` | An obtained source result can become an input to the target for a remaining question | The source's result passed to the target |
| `offers_alternative` | The target can replace the source for the same bounded receiving question under the stated condition | The common result that either method can supply within that overlap |

For example, P10 can need P08's checked response and recovery sequence when an expedite displaces work. That sequence is an input to the urgency decision; it cannot replace the urgency rule or the authority question. Conversely, after P08 establishes a consequence for an existing promise, its result can continue to P09 for the unresolved forecast or agreement decision. If current evidence already supplies the required result, reuse it and check only what remains open.

An alternative must answer the same question. P18 can replace a wider P17 inquiry when one observed product-use episode settles the entire receiving connection. That option does not extend to a question about simultaneous work across shared specialists. A model used to explain why alternatives differ has another relation: `uses_model`. Its mechanism still needs grounds in the inspected situation.

The other types carry understanding: `explains` supplies an explanatory contribution; `illustrates` supplies an example; `shows_boundary` identifies a particular limit; `tests_hypothesis` connects a described inquiry to the candidate model it can discriminate. None of these types asserts a completed test or its outcome. Keep the note with the edge so that the contribution and limit remain recoverable.

The continuation contracts always show result supply from the method supplying the result to the method that uses it. Their `metadata_edge` and `direction` identify how this relates to the unit metadata. Thus the P16-to-P07 contract exposes the result supply behind **P07 `requires_result` P16**. It does not add the reverse prerequisite or require a new P16 run. Independently authored edges can point both ways for different reasons; no symmetric or transitive edge follows automatically.

These relations describe possible uses of the material. Their conditions are not evaluated by the files, and a valid kind pair does not establish a true relation. Compare the actual result with the receiving procedure, preserve its evidence limits and governing obligations, and stop when the question is settled. A known absent result and an unresolved result both leave the dependent claim open while independently supported work can continue. The [constructed relation cases](../../contracts/relation-examples.json) give accepted and rejected uses for review; their expected answers are authored examples.

<a id="OM.G04:constructed-branching-example"></a>
## Constructed branching example

An operating owner reports, “This case is old; get it finished.” First establish the case, required result, clock, current evidence and any already required protection. The following are alternative supplied conditions, not cumulative stages:

| Obtained result | Receiving continuation | Preserved limit and useful stop |
|---|---|---|
| A required continuation has no established receiving responsibility after checking the actual queue rule | P15 receives the identified obligation, transfer evidence and specific unclaimed continuation | Preserve the original wait; stop after supported responsibility/disposition, without inventing capacity or final acceptance |
| Input is ready but two accepted operations require the same exclusive window | P08 receives the operations, common resource identity, calendar and receiving conditions | Check a feasible order or violated bound; do not infer a staffing remedy from age |
| A revised forecast conflicts with the accepted promise | P09 receives scope, current grounds, promise and change authority | A notice is not a revised agreement; preserve unresolved disposition |
| The apparent delay comes from a verified recording-time error | P04 receives the raw event and correction basis | Repair the dependent calculation; do not change the real process without another ground |
| A qualified current account already settles this same receiving question | Reuse that account and prepare its existing receiving use | Reopen only changed material conditions; no new pattern call is needed |
| Individually feasible starts consume the same service or recovery provision | P21 receives the identified cross-case conflict and adequate local accounts | Compare only consequential alternatives; do not demand a complete enterprise model |

Change one condition and inspect the dependent route. If the first case is already owned by a service queue, it is not orphaned simply because a personal acknowledgement is absent. If the shared operation becomes genuinely autonomous, recalculate actual occupation before preserving the previous conflict. If an effective standing authority revises a promise, do not demand duplicate permission. Correctness includes recognizing positive evidence and stopping when it is enough.

<a id="OM.G04:review-a-composed-method-from-the-recipient-s-position"></a>
## Review a composed method from the recipient's position

Start a development case with ordinary language and raw evidence, without the intended method title. Check whether the chosen operation can produce the result the recipient needs. After a material input changes, check whether the agent preserves valid prior results and revises the affected continuation. Trace the eventual work product and its acceptance basis; listing several correct pattern IDs is insufficient.

When assessing how a pattern works in practice, identify who used it, in which cases, what result the recipient obtained and under which conditions. Record counterexamples and alternative explanations for the observed outcome. A neutral explanatory model need not be discarded because it is not an intervention.

<a id="OM.G04:grounds"></a>
## Grounds and scope

TameFlow Patterns supplies the emphasis on context, forces, resulting context and typed relationships. The available 2016-02-18 text ends its substantive chapter with “more to come”; it is not a complete later catalogue. The input/result contracts, branching example and checks here are authored applications. See the [public bibliography](../../bibliography.md#OM.G08:seven-book-sources) for the author, edition and contribution.

<a id="OM.G04:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md).
