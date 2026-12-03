---
id: OM.G13
kind: guide
title: "Project Organizations: Project & Program Delivery"
version: 0.2.0
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-03
editorial_status: published
distribution: public
topics:
  - commitments-forecasting
  - service-portfolio
intended_use: Prepare a supportable delivery promise, protect an existing obligation or put a specific change to the person who can agree it.
applicability:
  - A customer, sponsor or receiving service needs a defined software result under proposed or agreed conditions.
  - Several commitments compete for the same qualified person, supplier or acceptance window.
source_refs:
  - id: SOURCE-SOFTWARE-OPERATIONS-PROFILE
    description: The AOM Software Operations profile distinguishes conditions of starting, delivering and accepting work.
  - id: software-decision-subprofiles
    description: Conditions that change the preference between alternatives and the value of obtaining further evidence.
relations:
  - type: explains
    target: OM.P06
    note: Turn a forecast under stated conditions into an input for the person who can make or revise a promise.
  - type: explains
    target: OM.P07
    note: Identify which commitment an expedited use of shared capacity would displace.
  - type: explains
    target: OM.P09
    note: Compare keeping the present arrangement with buying or reserving an eligible delivery window.
  - type: explains
    target: OM.P19
    note: Reconcile several delivery claims with continuing service on the same calendar.
---

# Project Organizations: Project & Program Delivery

A customer asks, “Can you give us this integration by the end of the month?” Establish what the customer needs to receive, whether someone has already promised it, and who needs your answer. A request for an estimate calls for a forecast. A signed delivery date calls for a feasible way to honour it, or a specific change for the parties who can agree it. This distinction applies to a project firm, an internal programme and a team that owns a product.

<a id="OM.G13:commitment"></a>
## What can we promise, and what has already been agreed?

Recover the applicable agreement or proposal. Identify the receiving party, scope, date, audience and acceptance event. Check who can approve a commitment or change it. A project manager can prepare options within their remit. An account note documenting customer interest gives neither side authority to promise a release or claim a payment.

**Constructed example.** An integration would let a customer's receiving system import a delivered file. Read the [commercial basis for the integration](software-operations.md#OM.G09:commercial-basis). If the current subscription includes it, identify the service and acceptance terms already owed. If a separately signed order buys it, recover its milestone, acceptance criteria and payment trigger. If sales expects it to help a renewal, keep that expectation conditional and use [the product investment question](software-product-organizations.md#OM.G14:product-investment). The same feature title can describe all three cases.

Separate the condition for starting each operation from the condition for customer use. Given an agreed file format and representative test data, a team with authority and capacity can implement and test the import. If acceptance requires a successful import at the customer site, confirm the site window, access and recipient before promising acceptance. A passing test in the team's environment establishes the result of that test. A missing site window can change the delivery forecast while allowing preparation to continue. [Software dependencies](software-operations.md#OM.G09:portfolio-dependencies) · [Reconcile Scope, Forecast and Promise](../patterns/OM.P06-reconcile-scope-forecast-and-promise.md)

Give the recipient what they can use now. With a signed date, identify the existing obligation, the first dependency at risk, a feasible recovery and the date or scope change that would require consent. Until the parties change the agreement, preserve the original promise in the account. With an open request, give the bounded forecast, its assumptions and the decision still due.

<a id="OM.G13:requirement-change"></a>
## When does a request at a demo change the agreed scope?

**Constructed example.** A depot manager wants yesterday’s dispatch report. Use requirements traceability to find the agreed behaviour, the work that implements it and the check the customer will use. These entries can share one record.

| Record | Entry for the dispatch report |
| --- | --- |
| Customer brief | Each morning the depot manager reconciles yesterday’s dispatches with the carrier’s list. |
| Agreed specification, R4 revision 1 | The manager selects a day and manually exports the depot’s report as a CSV file. Acceptance is due Friday. The manager checks that the file lists each dispatch ID for that depot and local calendar day exactly once, with no others. |
| Team task T12 | Add the export action. Test with dispatches from two depots across midnight. Give the manager the candidate build and sample records for the acceptance check. |

The team’s Definition of Done requires code review and passing automated tests. T12 can meet those conditions while the manager’s acceptance check is still pending.

**Demo note, Tuesday.** “Could you email it to me every morning?” Record this as proposal C5 against R4. Hand T12 to the team with the existing scope and acceptance check. Tell the manager, “Friday’s acceptance check covers manual export. For the proposed email, what time would you need it and who should receive it?”

**Change one condition.** Suppose both parties’ authorised representatives sign C5 on Wednesday with a mailbox and a daily cutoff. Keep revision 1 and record the signed change.

> C5 approved Wednesday. R4 revision 2 retains manual export and adds daily email. The manager also checks that yesterday’s CSV arrives in the agreed depot mailbox by 08:00 depot time without a manual export and contains the same dispatch IDs. Acceptance is still due Friday.

Link T12 and the new email task to revision 2. Check whether the team can build, review and test the change before Friday’s scheduled send. If the depot mailbox will only be available the following Monday, tell the manager, “Acceptance of both functions is due Friday. Can you make the mailbox available before Friday’s send? Otherwise, we propose checking the manual export on Friday and agreeing a later date for email.” Take that proposal to the authorised representatives. Friday’s obligation stands until they agree a change.

<a id="OM.G13:protect-the-window"></a>
## Expedite this delivery or keep the specialist's window?

Place the urgent work, previously accepted work and protected service coverage on the same calendar. Check who can actually use the window, what has to finish first and which acceptance event would move. If an agreed service already needs the only qualified specialist then, raising another ticket's priority leaves that conflict intact. Give the holder of the relevant authority a feasible alternative and name the affected recipient. [Admit an Expedite and Account for Displacement](../patterns/OM.P07-admit-an-expedite-and-account-for-displacement.md)

**Constructed example.** A supplier offers a Friday verification slot that can be held until Tuesday noon. A customer's test input may arrive on Monday. Compare booking now, holding the slot under the supplier's terms, or taking a later slot. Identify any payment due before customer acceptance, whether cancellation avoids it, the consequence of the slot going unused and which commitment loses the specialist in each option. If the input is already usable and preserving Friday's service requires the specialist elsewhere, look for a qualified alternative or take the conflict to the decision holder. Across projects, include post-launch support and common engineering work once. [Compare Service and Fallback Options](../patterns/OM.P09-compare-service-and-fallback-options.md) · [Reconcile Portfolio Starts, Buffers and Operating Commitments](../patterns/OM.P19-reconcile-portfolio-starts-buffers-and-operating-commitments.md)

<a id="OM.G13:information-before-commitment"></a>
## Can a trial change the decision before the commitment?

Ask which observation would lead the decision holder to take a different option, when they will have it, and what delay, trial work or reservation fee that entails. In the Friday-slot example, a Monday trial could establish whether the customer's sample imports successfully. If it passes before Tuesday noon, the holder can confirm the slot subject to remaining access and staffing. If it exposes an incompatible format, the team can return the sample for correction and release the hold under its terms. If the result arrives on Wednesday, it can inform the next verification attempt. For Tuesday's decision, compare the available reservation, staged commitment and later slot using the evidence already in hand. [Check information before committing](../patterns/OM.P09-compare-service-and-fallback-options.md#OM.P09:information-before-commitment)

Record the choice or recommendation, who may act on it, the supporting conditions, and when to stop spending or reopen the decision. Use a check only when its result can change a consequential action in time. A team can also be deciding whether to make the integration standard for a customer segment. Protect the signed delivery and prepare the [separate product decision](software-product-organizations.md#OM.G14:product-investment), counting shared work and any shared sale once. For a release, incident or other service question that can already be answered directly, return to [Software Operations](software-operations.md#OM.G09:choose-the-method).

<a id="OM.G13:attribution"></a>
## Attribution and source scope

An English application guide for AI Operations Manager, © Anna Lubenchenko, CC BY 4.0. The examples are constructed. [PSDA.9](https://fpf.tools/PSDA.9) informs the check for a decision that timely information could change. The linked AOM patterns supply the delivery, resource and commercial comparisons. [Sources for the software decision subprofiles](../../bibliography.md#OM.G08:software-decision-subprofiles)
