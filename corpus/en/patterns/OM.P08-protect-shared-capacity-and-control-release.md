---
id: OM.P08
kind: pattern
title: Protect Shared Capacity and Control Release
version: 0.3.0
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-11
editorial_status: published
distribution: public
topics:
  - flow-capacity
  - service-portfolio
intended_use: Construct a feasible use of shared capacity and an explicit release rule while retaining returns, protected service and affected commitments.
receiving_result: "A schedule and release rule show the queue or resource owner what fits. If the work cannot fit or feasibility is unresolved, the owner gets the limiting bound or the next check."
applicability:
  - Several works or services claim the same capability or resource window.
  - A new start, return, batch policy or WIP change could alter what can be completed.
source_refs:
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
  - id: TENDON-TAMEFLOW-2022
    description: Steve Tendon, The Book of TameFlow, edition 17 January 2022; chapters 8–9, 11, 13–14 and 17. Future workload, distinct buffer purposes and recovery alternatives are adapted without universal thresholds or gains.
  - id: AOM-OPERATING-GUIDES
    description: AOM draws on the operating guides listed in the bibliography. The examples are constructed.
  - id: FPF-OPS102-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L3433-L3696
    description: Operations Management Principles Framework, 27 October 2026 edition; OPS.10.2, especially sections 4.2–4.6 and 5.2–5.4; source commit 423f9d3fef92bafec7b092b910e8ce056a0f607d.
  - id: Roser-Pull-2021
    description: Christoph Roser, All About Pull Production, 2021; CONWIP workload control and card-return timing sections.
  - id: Pound-Bell-Spearman-2014
    description: Edward S. Pound, Jeffrey H. Bell and Mark L. Spearman, Factory Physics for Managers, 2014, Chapter 4 Practical Math for Managers; cycle-time components, CONWIP and batching sections.
  - id: Operations-Science-Applied-2026
    description: Chapters 3, 9 and 12–13 connect inventory, time and capacity protection to the service promise, replenishment and changing costs.
  - id: FPF-OPS8-9d38fbf
    description: OPS.8 distinguishes a queue from useful protection and requires eligible content, timely replenishment and a feasible response.
relations:
  - type: continues_with
    target: OM.P21
    note: Pass checked alternatives and their affected service, reserve and commitment conditions when the remaining decision crosses cases or horizons; do not impose a portfolio model on a settled local start.
    condition: "Checked local arrangements conflict across cases, services or consequential future horizons."
    result: "Adequate local operations, schedules or bounds, shared-resource identities and the particular cross-case conflict."
    reuse_or_stop: "Retain an adequate incumbent arrangement; stop without portfolio escalation when one local check settles the question."
  - type: requires_result
    target: OM.P17
    note: Recover an adequate operation and resource account only where it is missing.
    condition: "Scheduling depends on a materially missing operation, resource identity, predecessor or receiving condition."
    result: "The consequential operation and resource account with versions, calendars, dependencies and receiving conditions."
    reuse_or_stop: "Reuse an adequate current account; obtain only the missing connection before relying on the affected sequence."
  - type: continues_with
    target: OM.P09
    note: Reconcile changed scope and promises after a resource consequence is established.
    condition: "The checked resource consequence changes a requested forecast or affects an existing promise."
    result: "The feasible arrangement or bound, affected scope and current commitment with its unchanged authority conditions."
    reuse_or_stop: "Stop at the resource result if no forecast or commitment decision remains; preserve the promise until a valid revision takes effect."
  - type: continues_with
    target: OM.P10
    note: Resolve an urgent claim and its displacement using the actual shared windows.
    condition: "The capacity account identifies an urgent claim whose priority, displacement or exception remains unresolved."
    result: "The current shared windows, affected operations, protected work and known displacement consequences."
    reuse_or_stop: "Reuse an effective urgency rule and current disposition; do not create an expedite decision from resource conflict alone."
---

# OM.P08 — Protect Shared Capacity and Control Release

<a id="OM.P08:use"></a>
## Use this when

A queue owner, resource owner or service coordinator needs to decide what may start, what must wait or which current plan must change. Return a usable sequence and release decision for the named interval, or a precise reason why feasibility is ruled out or remains unresolved.

A sum of available hours can conceal conflicting assignments, an unavailable skill, a missed predecessor or an unusable gap in the calendar. A WIP limit controls the unfinished population inside a defined boundary; it does not create capacity or choose a competent performer. Selecting the next operation inside existing WIP and admitting a new item are separate decisions.

<a id="OM.P08:inputs"></a>
## Minimum inputs and actual capability

Obtain or reuse the required results, current WIP, ready candidates and relevant returns, retaining each item's identity and original recipient waiting time. For consequential operations identify predecessors, duration basis, setup, resource occupation, interruption/restart conditions and completion evidence. [OM.P17](OM.P17-reconstruct-the-operating-arrangement.md) supplies this account when needed; do not reconstruct a sufficient current one.

Recover actual calendars and commitments for each shared person, tool, environment and acceptance role. Confirm the needed skill and access in the window, including joint availability where two people must work together. Include support, recovery, handover and applicable protected conditions; do not add an allowance twice when it is already included in the duration. Unknown availability remains unresolved.

Recover the governing admission and WIP rules and their owners: controlled boundary, unit, limit, release signal, return handling, candidate selection and exceptions. If no rule exists, the proposed rule below is a design for its authorized owner to accept. It is not permission for the agent to impose one.

<a id="OM.P08:procedure"></a>
## Procedure

1. **Bound the decision and controlled population.** Identify the result, interval, included operations and recipients. Preserve waiting before internal admission. State whether the limit counts cases, active episodes, physical stock or remaining demand on a particular resource; these units cannot be substituted silently.
2. **Combine demand on each actual resource.** Place continuing commitments, preparation, returns and proposed starts against the same person's or tool's calendar. An autonomous run occupies its machine for the run, but occupies a person only for the required loading, supervision and completion work. Reserved availability can still make a resource unavailable to another use; inspect its actual terms.
3. **Check necessary bounds and usable windows.** Compare required demand with usable time before the relevant event. Check uninterrupted spans, simultaneous participation and predecessor readiness. Three hours split into two plus one do not admit a noninterruptible three-hour operation. If a bound fails, report the impossibility within those assumptions. Do not add protected rest or unapproved overtime as available time.
4. **Construct a candidate schedule when the bound permits one.** Give each operation its resources and start/finish times. Verify precedence, calendar inclusion, concurrent capacity, interruptions/setup, completion and acceptance windows. Account for every shared-resource neighbour whose slot changes. Try a materially different order or available arrangement if the first fails. Failure of one heuristic means that schedule failed; it does not prove all schedules impossible.
5. **Make reserve usable.** Name the event or work the reserve protects, its resource, location in the sequence and availability when needed. Check the normal and relevant adverse cases. One final margin cannot be spent independently by several sequential operations. A ready-work buffer protecting an occupied resource and time margin protecting a delivery date answer different questions. Neither gives a delay probability by itself.
6. **Specify and replay the release rule.** State the permit unit and limit, the exact event that frees it, eligibility/readiness, choice among eligible candidates, and how returns compete with new work. A permit can be returned at local completion or a later downstream event depending on the population controlled; use the actual chosen boundary. Replay events against before/after WIP and workload. A free permit does not authorize a start whose access, capability or required input is absent.
7. **Check whether the unit controls the relevant demand.** A count limit can work when count is an adequate control for the mix. With sharply different requirements, also inspect remaining load on the shared resource or use an authorized workload limit. Specify the load estimator and update rule; do not add hours from different resources or elapsed waiting into one unexplained load. Retain blocked/returning work in the appropriate account instead of hiding it to create a slot.
8. **Compare batching choices only if they affect this decision.** Separate the production batch that shares setup from the transfer batch released to the next operation or recipient. Recalculate setup, transfer/review cost and first/last useful completion. Smaller transfers may allow earlier independent use; smaller production batches may consume more capacity. A mandatory joint acceptance still needs its full bundle.
9. **Return the authorized continuation or decision proposal.** Identify what can start under existing authority, what waits, whose arrangement or promise must change and what observation should reopen it. If performing starts is outside the assignment, return a recommendation. Recheck affected plans after an actual return, urgent response or lost window; do not update a tracker as a substitute for the decision.

<a id="OM.P08:result"></a>
## Required work product and short path

For a small case, one table with **operation → predecessors → resource occupation → start/finish → completion evidence**, plus a short release rule, is sufficient. Give it to the queue/resource owner who can use it to admit or schedule work. The result must say which of these has been established:

| Result | Meaning |
|---|---|
| Feasible under named conditions | A checked sequence provides a constructive example; it is neither necessarily optimal nor a probability claim |
| Impossible under named conditions | A violated necessary bound or complete argument rules out the required result; show the argument and scope |
| Unresolved | Missing inputs or incomplete search prevent either claim; state the useful next check or alternative |

If an existing authorized rule and a current slot already settle a routine start, apply them and record the relevant event. No solver, new dashboard or enterprise-wide model is required.

Give [OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md) the shared specialist's actual available windows, the order of ready work and the resulting feasible delivery times. Include the protected prior booking and any assumption about the recipient's hours. If the calendar settles the release decision and no promise is affected, the scheduler can use it directly.

<a id="OM.P08:constructed-example-the-order-changes-feasibility"></a>
## Constructed example: the order changes feasibility

A technician and a test rig are available from 09:00 to 12:00. Package A needs one hour of setup using both, then two hours of autonomous rig processing. The accepted run result is available at the end under this example's supplied completion rule. Package B needs one uninterrupted technician-hour and no rig. Both inputs are ready, all permissions hold, B is due at 11:00 and A at 12:00; this scenario has no return.

| Operation | Predecessor | Technician | Rig | Supported result |
|---|---|---|---|---|
| A setup | Ready A input | 09:00–10:00 | 09:00–10:00 | Run can begin at 10:00 |
| A autonomous run | A setup | None | 10:00–12:00 | A result at 12:00 |
| B operation | Ready B input | 10:00–11:00 | None | B result at 11:00 |

The technician has no conflict and the rig is continuously available. Starting the shorter B first at 09:00 would leave A setup at 10:00–11:00 and its run at 11:00–13:00, outside the rig window. That failed order does not make the deadline impossible: the table demonstrates another feasible order. Counting the autonomous run as two technician-hours would wrongly reject it as well.

**Changed condition:** A's run now requires the technician continuously. The table is invalid; restore that occupation and check another qualified arrangement or a revised promise. Do not reuse the earlier conclusion because the total rig time stayed the same.

<a id="OM.P08:constructed-event-replay-a-slot-and-a-return"></a>
## Constructed event replay: a slot and a return

The authorized example rule limits review-to-acceptance WIP to two episodes. Acceptance returns a permit; local completion alone does not. A ready return has precedence over fresh work, and every start still needs current access. Paused work remains within the boundary. This is one possible control design, not a universal acceptance-only rule.

| Event | State before | Permit and eligible candidates | Action and state after |
|---|---|---|---|
| 09:00, C requests admission | A and B inside; WIP 2 | No permit; C ready | Hold C outside; retain its original waiting origin |
| 10:00, A locally complete | A and B inside; WIP 2 | No permit; acceptance still pending | Keep WIP 2; do not start C |
| 10:15, A accepted; earlier item R returns | A and B inside | One permit; R and C ready | Admit R under the stated return rule; B and R inside, WIP 2 |
| 10:30, B accepted; C access has expired | B and R inside | One permit; C not ready | Keep R inside, WIP 1; obtain valid access or another ready candidate |
| 10:45, C access restored | R inside, WIP 1 | One permit; C ready | Admit C; R and C inside, WIP 2 |

Keep R related to its original case and earlier acceptance; its return consumes capacity again without being counted as a new customer result. If R needs four specialist-hours and C only one, this count replay alone does not settle the resource fit: apply the actual workload/calendar check. Moving C's waiting outside WIP does not shorten its recipient's wait.

<a id="OM.P08:constructed-batching-comparison-and-counterexample"></a>
## Constructed batching comparison and counterexample

Four units each require half an hour of machine processing. A production batch requires one hour of setup. With one batch of four, required machine time is `1 + 4 × 0.5 = 3` hours. If the downstream method permits separate units and transfer adds no machine or handling time in this example, unit transfers can occur at hours 1.5, 2, 2.5 and 3 instead of holding all units until hour 3. The first useful result arrives earlier without increasing setups.

Changing the production batch to one gives four setups: `4 × (1 + 0.5) = 6` hours. It cannot fit a four-hour machine window. If the recipient accepts only the complete set, the earlier unit transfers also do not establish earlier final acceptance. Restore real transfer/inspection cost when it exists; this example's zero transfer cost is not a general assumption.

<a id="OM.P08:choose-buffer-protection"></a>
## Choose the protection the operation actually needs

Start with the result or operating window at risk. A time margin, prepared stock and available capacity can coexist and protect different things. They can also depend on one another: a prepared-work buffer is replenished through operations that need qualified capacity. The [concept distinction](../concepts/operations-concepts-and-distinctions.md#OM.G07:buffer-reserve-and-protected-availability) separates the means of protection from the DBR, CCPM and TameFlow arrangements that use them.

1. **Identify what must remain possible.** Is the decision about keeping the identified constraint supplied, making a result available by an agreed time, responding to interruptions, or meeting demand from stock? Find existing informal protection as well as documented policies. For each proposed buffer identify which disturbance it can absorb and which it cannot.
2. **Check usable provision in the required window.** For a DBR buffer, count eligible prepared input and the workload it can supply to the constraint. For a delivery buffer, preserve the required receiving event and the feasible work still ahead of it. For a capacity reserve, identify the qualified people or equipment, usable hours or rate, supporting inputs and access. For protective inventory, identify the eligible item, quantity, location and time. A contractor used in the baseline plan is planned provision; additional recovery requires an additional feasible window.
3. **Check how protection is consumed and restored.** A ready item stops covering the next start when it enters processing; its replacement must become ready before supply runs out. Material supply must complete transport, inspection and release. Reserved capacity needs a recall or replacement that finishes in time. A deadline buffer is consumed by slippage against a fixed baseline; recovery may restore margin, but moving the promise requires separate authority. Count detection, decision, mobilisation and verification time in the response.
4. **Compare feasible combinations and their costs.** Preparing more may protect a constrained window while increasing WIP, obsolescence or handling. Earlier completion may hold goods or work products longer. Holding qualified capacity can shorten recovery but has staffing and displaced-work consequences. Reducing avoidable variation or replenishment delay can reduce the protection needed. Use a queueing or inventory formula only within its stated assumptions; there is no universal percentage, equal-cost split or buffer size for every service.
5. **Choose the signal and consequential action.** In CCPM project-buffer or TameFlow MOVE-buffer control, interpret consumption together with progress toward the protected result; a red signal is not itself proof that the date has already been missed. In DBR, distinguish the routine pull that triggers replenishment from a warning that the next eligible input may arrive too late. For capacity, act before the last usable qualified window disappears. Carry the chosen quantity, action, owner and response window into the operating rule below.

**What starts DBR replenishment?** On Tendon's team board, the constraint takes an eligible item from *Waiting for* into *In process*. That pull sends the signal upstream. If the remaining ready supply is below target and the release conditions hold, the entrance can release the next fully prepared item. If the pull leaves supply at or above target, hold the additional release. Record the pull, any actual release, and the later arrival of eligible work at the constraint as distinct events. A portfolio commitment, completion of the item and customer acceptance each record something else.

If the portfolio also limits whole software packages ahead of the team, use the [two-level release example](../overview/software-operations.md#OM.G09:two-level-release) to determine which pull frees a package slot.

When someone reports “two hours of buffer,” establish which clock they mean. For DBR, compare the usable processing time covered by eligible input with the time needed for replenishment to reach the constraint. For MOVE, check progress, the agreed delivery date and feasible recovery. A red MOVE signal calls for a delivery review. The upstream DBR release still depends on the constraint's pull and the applicable release rule.

TameFlow's **protective capacity** is additional capacity on nonconstraints that allows recovery without starving or delaying the constraint. A general incident-response reserve may protect another service and should say so. The book distinguishes both from capacity beyond productive and protective needs. Do not conclude that all idle time is removable excess, or that every reserve requires keeping the constraint idle.

**When a buffer repeatedly runs out, diagnose before resizing.** Consumption is an intended use of protection; one depleted buffer does not by itself establish an inadequate size. Examine the protected service, the frequency and consequences of depletion, and the ability to restore protection. Compare the assumed demand and mix with what arrived, inspect input readiness and returns, check actual resource calendars and whether the replenishment or response happened in time. If a missing handoff consumes the margin, improving that handoff is a candidate. If the remaining variability and service requirement need more protection, size and cost a larger buffer or another feasible combination. Agree any changed service promise with the authorised party and retain the original promise in the service evidence. A longer promised wait without usable recovery capacity may simply defer the same failure.

**Constructed time-versus-capacity check.** A result needs to be accepted by 16:00; baseline completion is 14:00, leaving two hours of time margin. A discovered fault needs one qualified hour plus fifteen minutes of verification. A qualified specialist available at 14:30 can finish the correction at 15:30 and verification at 15:45, provided the verifier and receiving window are available. If the specialist is available only at 16:00, the same two-hour margin provides no timely recovery. One reserved specialist-hour also cannot independently protect two simultaneous one-hour corrections. Recheck the shared sequence or obtain another qualified provision; changing the buffer label does not resolve that conflict.

For domain applications, continue with [Software Operations](../overview/software-operations.md#OM.G09:buffers), [Manufacturing Operations](../overview/manufacturing-operations.md#OM.G10:buffers) or [Marketplace Fulfillment and Pickup Networks](../overview/marketplace-fulfillment.md#OM.G11:buffers).

<a id="OM.P08:make-each-buffer-s-operating-rule-explicit"></a>
## Make each buffer's operating rule explicit

Before interpreting a buffer signal, establish what it protects. A ready-work buffer before a constrained operation protects its usable window against missing eligible input. A time reserve before an accepted-result deadline provides room for variation and response in that result's route. Reserved capacity protects the ability to perform a specified service or recovery. Their units and events differ even when a dashboard uses the same colors.

Use the following content only where it changes the control decision; an existing rule or account may already supply it:

| Content | What must be clear |
|---|---|
| Identity and purpose | Protected resource, service or accepted result; location in the actual route rather than only a board column |
| Unit and population | Eligible ready cases, supported workload, time margin or qualified capacity; which blocked and returning work is included |
| Size basis | Replenishment path, demand/variation assumptions, resource calendar and protection sought; a local design, not a universal number |
| Events | What actually consumes, replenishes or returns provision, with counting and readiness rules |
| Observation | Current quantity, as-of time, coverage and the condition that makes the account stale |
| Response | Trigger, available action, decision holder, detection/routing time and last useful response window |
| Borrowing and recovery | Whether the rule permits another use, the work displaced, recall/hand-back conditions and evidence of restored protection |

Replay the rule against an adequate normal sequence and a consequential adverse case. A ready-item count can be suitable for a similar mix; for unequal items inspect remaining demand on the actual resource. The same margin cannot be consumed independently by several predecessor branches. Replenishment that arrives after starvation or recovery that finishes after the acceptance window does not provide timely protection.

An average rate, Little's Law or a checked deterministic sequence alone supplies no delivery or starvation probability. Nor does halving a point estimate identify its median or adding half of that duration establish an 80% completion probability. Keep locally selected thresholds distinct from measured calibration. [OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md) qualifies a forecast; [OM.P20](OM.P20-interpret-operating-signals-and-choose-a-response.md) interprets a signal and its permitted response. Repeatedly moving the baseline to hide red does not restore the obligation.

<a id="OM.P08:constructed-replay-input-protection-and-deadline-protection-disagree"></a>
### Constructed replay: input protection and deadline protection disagree

The supplied rule for a QA service retains at least two ready one-hour checks before Q, requires all inputs current, and uses Q's pull to signal replenishment when the remaining ready supply falls below two. These values are hypothetical. At 09:00 there are two eligible ready checks, and Q has a two-hour window. A separate required external certificate for package K cannot arrive until 13:00; K's only joint acceptance window ends at noon, and no permitted substitute is available.

| Observation/event | Ready-work buffer account | Commitment account and action |
|---|---|---|
| 09:00, two eligible checks ready | The supplied ready-input target is met | K still cannot be accepted by noon under the known certificate bound; route the service consequence through P09 now |
| 09:00, Q takes the first check into processing | One hour of work is now in process; one hour remains ready ahead of Q. This pull signals the entrance to replenish. Releasing a replacement there does not yet restore ready supply here | The missing certificate still blocks K |
| 10:00, first check completed; no replacement ready and Q has yet to take the second | One eligible check remains waiting. Completion changes the processed count; the first replenishment signal was sent at 09:00 | The earlier certificate finding still holds; completing another unrelated check cannot cure it |
| 10:15, a fresh item arrives without required access | It is prospective work, not eligible buffer stock | Obtain access or another ready candidate; do not count the arrival as restored protection |

In the converse scenario K has a sufficiently supported later acceptance arrangement, but Q has no ready input for tomorrow's usable window and the earliest eligible replenishment is the day after. Delivery margin can coexist with imminent resource starvation. Respond to input preparation or the permissible allocation, rather than treating the favorable deadline status as proof that no action is needed. Neither example prescribes an obligation to keep a resource busy when the service has no useful ready demand.

<a id="OM.P08:include-future-visits-before-deciding-the-next-start"></a>
## Include future visits before deciding the next start

When already admitted upstream work will use this provision, expose those future visits alongside the current ready queue. Keep commitment status, required route, actual resource, readiness, duration basis and receiving window. Include consequential post-launch service and capability/transition work. Optional candidates remain separate; unknown requirements remain unknown. [OM.M03](../models/OM.M03-shared-capacity-active-work-and-waiting.md) explains why a local empty queue can conceal a future conflict.

Do not sum unlike resource-hours or infer a throughput constraint from the longest elapsed column. Reconcile each common resource's calendar and construct the sequence the decision needs. A known future obligation can warrant holding a new start even though no current card is blocked. An independent qualified alternative can remove that conflict. Use P21 only when the remaining choice also needs cross-case service, economic or protection reconciliation.

<a id="OM.P08:compare-a-return-with-repair-at-the-point-of-discovery"></a>
## Compare a return with repair at the point of discovery

When a downstream operation finds missing information or a defect, compare the actual recovery routes: return the item through an owned upstream queue, obtain qualified help where it is, replace a valid independent contribution, or hold for a required decision. Preserve the failed condition, version, original case and waiting origin in every route. A card left in Doing while waiting is not continuously active labor.

For each route identify the qualified performer, current inputs/access, intervention window, interruption and restart work, donor obligations, affected verification and receiving acceptance. Calling an upstream specialist to help can avoid a handoff while taking that specialist away from another constrained operation. Include that displaced work and recovery before recommending a swarm. [OM.P15](OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) resolves an ownership gap; restoring ownership alone does not make the route feasible.

In a constructed case, local assistance requires one specialist-hour plus fifteen minutes to leave and resume current work; an owned return requires the same correction hour plus thirty minutes of receiving/setup work. If all inputs and permissions hold and either route fits without losing protected work, the first route uses fifteen fewer specialist minutes under those supplied assumptions. That comparison alone does not establish accepted completion or cash savings.

**Changed condition:** the specialist's current operation cannot be interrupted before a protected deadline, while a qualified return service has an available window and matching access. Local assistance is not currently feasible; an authorized return may be. A policy that prohibits all returns would discard that valid alternative. Actual corrections and rechecks remain work in either route, even when no card moves backward.

<a id="OM.P08:cost-authority-stopping-and-reopening"></a>
## Cost, authority, stopping and reopening

Schedule maintenance and workload estimates have a cost. Use only the resolution that can alter the next start or promise, while preserving material windows, identities and protections. An elaborate optimal schedule can become obsolete before use; a checked adequate one may be sufficient.

Stop at the feasible continuation, established impossibility or exact remaining gap needed by the decision owner. Scheduling authority does not automatically include changing a WIP cap, acceptance rule, protected condition or client promise. Already authorized protective response remains available under its own rule, with its resource consequences recorded.

Reopen affected operations and shared-resource neighbours when a duration basis, ready time, return, capability, calendar, interruption rule, mix, batch arrangement or acceptance event changes. Preserve useful unaffected results. Observe the original waiting population as well as internal flow, so an apparent improvement is not merely a moved boundary.

<a id="OM.P08:grounds"></a>
## Grounds and checks

OPS.10.2, by Anatoly Levenchuk, was fully read through MCP FPF Tools in source research at snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`. This method reuses its qualified scheduling result. The selected book sections support the control and batching distinctions; the calculations and software/service examples here are authored adaptations. FPF attribution follows its [licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md).

Development cases must vary operation order, calendar continuity, permit/return events and production-versus-transfer batching.

Version 0.2.6 adds the choice and recovery of time, ready-work, capacity and inventory protection. It uses the complete OPS.8 pattern at commit `9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf`, TameFlow chapters 11 and 13–14, and selected *Operations Science Applied* sections. The constructed time-versus-capacity check changes the qualified window while retaining the same deadline margin. Domain applications also vary eligible stock, receiving closure and physical space.

Version 0.2.0 (26 November 2026) adds explicit buffer operating fields, a replay separating ready-input protection from acceptance risk, future resource visits and a qualified comparison of recovery routes. The [public bibliography](../../bibliography.md) identifies the sources and rejected universal claims, including the retained Roser, Factory Physics and TameFlow contributions. New development branches must vary buffer eligibility, shared margin, missing access, donor interruption and independent qualified provision.

<a id="OM.P08:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
