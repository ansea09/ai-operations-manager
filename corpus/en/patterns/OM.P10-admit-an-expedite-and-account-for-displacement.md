---
id: OM.P10
kind: pattern
title: Decide What Can Wait When Urgent Work Comes In
version: 0.3.2
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - commitments-forecasting
  - service-portfolio
intended_use: Decide whether a new urgent task should go first, what the team can do in time, and how to pick up any work it interrupts.
receiving_result: "The performer knows what to do next. For a displaced task, the task owner gets the return window or the missing condition and the promise that may need to change."
applicability:
  - A request marked urgent competes with work already booked or under way, and waiting may have a real consequence.
  - The team has already switched tasks, or repeated rush requests leave it unclear whose work can go first.
source_refs:
  - id: AOM-OPERATING-GUIDES
    description: AOM draws on the operating guides listed in the bibliography. The examples are constructed.
  - id: FPF-OPS7-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L1968-L2170
    description: Operations Management Principles Framework, 27 October 2026 edition; OPS.7, especially sections 4.1–4.7 and 5.1.
  - id: FPF-OPS13-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L4413-L4639
    description: Same edition; OPS.13 sections 4.4–4.5, supported response and review timing.
relations:
  - type: uses_model
    target: OM.M06
    note: Compare the original schedule with what happened to see whether moving one job forward cost another its slot.
  - type: requires_result
    target: OM.P08
    note: Check who or what the jobs share and when each job can actually run.
    condition: The jobs compete for the same time, and it is unclear whether the urgent response and the return to other work both fit.
    result: A workable sequence that preserves protected work, or an account of what can fit and what is still unknown.
    reuse_or_stop: Use an existing schedule if it settles the question. Carry out any protective action that is already authorized and feasible.
  - type: continues_with
    target: OM.P09
    note: Take a change in the forecast to the person who can revise the promise.
    condition: Moving the urgent job forward changes when the team expects to deliver on an existing commitment.
    result: The proposed or actual response, the job that loses time, when it can recover and what was originally promised.
    reuse_or_stop: If the team can still meet the agreed terms, it can keep them. A revised promise takes effect under the applicable agreement.
  - type: requires_result
    target: OM.P14
    note: Bring missing work into the picture if it could change which job goes first.
    condition: Work missing from the schedule could change the decision about urgency or which job would lose its slot.
    result: What was left out, how it arose, where it may already have been counted and whose time it needs.
    reuse_or_stop: Use the existing account if it is adequate. An omission alone gives no reason to jump the queue or audit everyone's time.
  - type: continues_with
    target: OM.P16
    note: Help the person returning to an interrupted job recover their next step.
    condition: Time is available to resume, but the performer is unsure where they left off or what to do next.
    result: The interrupted job and its version, the time available and what is still owed.
    reuse_or_stop: If the next step is clear and authorized, take it. Record the restart when the work actually resumes.
---

# OM.P10 — Decide What Can Wait When Urgent Work Comes In

<a id="OM.P10:use"></a>
## A new task just landed. What happens to the work already under way?

Suppose a customer moves tomorrow’s meeting to this morning and asks for a revised quote. The analyst who can prepare it is halfway through a report due today. Does the customer need the new figures to make a decision in the meeting, or would an update this afternoon still help? If the quote has to come first, can a colleague with pricing access handle it, or will the report have to wait?

If the new task is already at the top of the queue, check whether anyone has actually switched to it. If they have, find out what they stopped, where they left off and who is waiting for it.

An incident may already meet the conditions for an immediate protective response. If the person on duty has the authority, skills, access and time to act safely, they can act right away under that rule. The team can work out what to reschedule while the responder acts. If you’re advising the team, get the relevant facts to the person who can act while there’s still time.

<a id="OM.P10:inputs"></a>
## Find out what waiting would cost

Start with the request, the current schedule and any agreement already in force. Ask only for information that could change the decision.

| Question | What to look for |
| --- | --- |
| What gets worse if we wait? | Name the consequence, who faces it and the latest time a response would still help. Work back from that time. Allow for reaching the right person, getting access, doing the work, checking the result and getting word to whoever needs it. |
| What is the smallest response that would help in time? | Ask someone qualified to judge what will work. Check who can do it, what inputs and equipment they need, and whether they have enough time without interruption if the work requires it. Immediate containment may buy time for a repair. |
| Who else has a claim on that time? | Check the job in progress, the next booking, any protected service or on-call cover, and the people needed to review or accept the result. Include time to hand work over and pick it up again. |
| Who can make each decision? | Check who can change the queue, authorize an exception to a work-in-progress (WIP) limit, approve the technical action or release, and revise a promise to a customer. One person may hold several of these powers. |

The age of a request, the seniority of the person asking and the number of reminders tell you little about what another hour will cost. An unplanned task might be a new request, work left out of the plan, or something the team discovered while doing a job it had already taken on. If omitted work could change today’s choice, [check what the schedule leaves out](OM.P14-discover-and-account-for-invisible-work.md). If the useful window has already closed, find out what remedy is still possible.

<a id="OM.P10:procedure"></a>
## Should you expedite the new task?

1. **Compare the options that can actually work.** Can the task wait for its usual turn? Is a qualified person free, or is there time set aside for just this kind of request? Check what cover would remain if you used it. If someone must switch tasks, find the earliest point where they can safely stop what they’re doing. When several jobs need the same person or equipment, [check their windows together](OM.P08-protect-shared-capacity-and-control-release.md).
2. **Make the decision within the authority you have.** Move the new task ahead, keep it in the queue, defer it until a named condition is met, or decline it. A team lead might accept a fix and put it first while the engineer still needs access and approval to release it. Tell whoever can provide the missing input or permission exactly what is needed and by when. An emergency rule can authorize a particular exception. Its other limits still apply. If the rule delegates the choice to the performer, they can make it. If it leaves competing priorities unresolved, tell the decision maker what would happen if each job had to wait.
3. **Give any interrupted work a way back.** Identify the job and slot it will lose. Find out what must be saved before stopping, how much work is left, what must be checked again, when the team can finish, and when the recipient can review it. A paused job may still count against the WIP limit. If you’re reconstructing a switch that already happened, [compare the original booking with the actual sequence](../models/OM.M06-expedites-displacement-and-commitment-churn.md) before attributing a delay to the urgent task.
4. **Deal with any promise that is now at risk.** Give the person responsible for it the original terms, the revised forecast and the options still open. Notify the affected recipient in time to act and confirm receipt if the agreement requires it. If a new date is needed, [take the options to whoever can revise the commitment](OM.P09-reconcile-scope-forecast-and-promise.md). The agreement determines what makes a change effective. Until then, the original promise stands.

<a id="OM.P10:result"></a>
## Tell people where that leaves their work

The person doing the urgent work needs to know what to do now, under whose authority and by when. The person whose job moves needs to know where to stop, who will pick it up and when. Whoever is responsible for the promise needs to know whether the team can still keep it. An entry in the existing incident or queue record is enough. If a qualified person is free, the work is ready and the rule already authorizes it, record what happened and carry on.

Suppose an analyst puts an investigation aside to respond to an incident. Booking Tuesday at 10:00 gives the analyst time to return. The investigation resumes when the analyst actually performs the next authorized check. If they’ve lost their place, [recover the next step](OM.P16-select-a-method-and-prepare-the-next-step.md#OM.P16:resume-short) from the case version, the last finding that still holds and the question left open.

<a id="OM.P10:constructed-example-response-now-promise-decision-separately"></a>
## How a 45-minute response can delay acceptance by 75 minutes

**Worked example.** At 10:00 a specialist has two hours left on a customer job. The specialist is the performer. The service owner is also the task owner for this customer job and remains responsible during any interruption. The team and customer have agreed on sign-off by 12:15. The customer has set aside 12:00–12:15 to review the work. An incident comes in. The standing rule authorizes this specialist to respond, and the response must be complete by 11:00. The specialist has access and is available until 14:00. The response takes 45 minutes, including verification.

The WIP limit is two jobs. The customer job still occupies one slot while it is paused. The second slot is free for the incident. In this example the specialist needs 15 minutes to leave the customer job at a safe stopping point and another 15 to pick it up again.

| Time | What the specialist and customer can do |
| --- | --- |
| 10:00–10:15 | Save the customer job at a point where it is safe to stop. |
| 10:15–11:00 | Respond to the incident and verify the result. |
| 11:00–11:15 | Restore the saved work and check that it is safe to continue. |
| 11:15–13:15 | Finish the two hours of customer work. |
| 13:15–13:30 | The customer can check and accept the result **if this slot is available and confirmed**. |

The incident takes 45 minutes. Stopping and restarting add 30. Acceptance could now finish at 13:30, **75 minutes later** than the agreed 12:15. As task owner, the service owner checks for other claims on the later slot and contacts the customer. The incident rule allows the specialist to act immediately. The 12:15 commitment stands until a new time takes effect under the service agreement.

A third job arriving while both places are occupied must wait unless a separate exception applies. A place opens when the incident reaches the release point defined by the WIP rule. The estimate of 11:00 is a forecast of when that might happen.

Change one fact. If the customer job cannot be interrupted safely before 12:00, this specialist cannot finish the incident response by 11:00. Look immediately for another qualified responder, an authorized containment action or a decision under the applicable emergency rule. If instead a qualified responder is already free and authorized, the incident can go ahead without moving the customer job or seeking another approval.

<a id="OM.P10:counterexample-apparent-urgency-and-conflicting-priorities"></a>
## When the new task can wait

A task was left off yesterday’s plan. Someone marks it urgent when they spot the omission. It can wait until tomorrow without affecting the outcome, and no rule calls for action today. Another customer already has the slot. Keep that booking and give the omitted task its normal place in the queue.

If rush requests repeatedly override a stated priority, trace a few actual decisions. Check the service duties, who was assigned to cover them and what people are held accountable for. The person who seemed to ignore the project may have been the designated incident responder. If two rules genuinely require the same person at the same time, show both obligations and the feasible alternatives to whoever can resolve the conflict. Use those cases when deciding whether extra cover, protected time or different service terms would help.

<a id="OM.P10:costs-stopping-and-reopening"></a>
## Follow up while there’s still time to act

Set the next check early enough to change course. If you were asked for a decision, your part can end once the people responsible know what to do or which decision is still open. If you also own the response, check its actual result before closing it. Service may be back while a repair, verification or required investigation is still open. Leave each outstanding job with someone who can act on it. Follow the interrupted job through its actual restart and acceptance if those are part of your responsibility.

Revisit the decision if the consequence of waiting changes, access or a shared slot is lost, the response fails, or a new acceptance window or agreement becomes available. If waiting for the scheduled check would use up the last chance to act, alert the decision maker now. Use actual cases to estimate the cost of interruption before setting aside a permanent allowance for urgent work.

<a id="OM.P10:grounds"></a>
## Sources

This AOM method draws on Anatoly Levenchuk’s OPS.7 for the consequences of delay and the distinction between changing priority and changing a commitment. OPS.13 supplies the guidance on choosing a feasible response and checking early enough to act. The two sources are pinned to FPF Library snapshot `20261125T054841Z-7b084255babf17c2`. The examples and times are constructed for this pattern. [OPS.7 §§4.1–4.7 and 5.1](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L1968-L2170) · [OPS.13 §§4.4–4.5](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L4413-L4639)

<a id="OM.P10:attribution"></a>
## Attribution

This method previously appeared as *Admit an Expedite and Account for Displacement*.

Anna Lubenchenko wrote the AOM method. The FPF source contributions are by Anatoly Levenchuk. Both are available under CC BY 4.0. [AOM bibliography](../../bibliography.md) · [Creative Commons licence](https://creativecommons.org/licenses/by/4.0/) · [FPF licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md)
