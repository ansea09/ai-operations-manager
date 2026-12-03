---
id: OM.M07
kind: model
title: Service Commitments, External Work and Manual Fallbacks
version: 0.1.0
language: en
updated: 2026-12-03
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - service-portfolio
  - handoffs-acceptance
intended_use: Trace a service promise across external actions, settlement and manual exceptions.
applicability:
  - A provider reports success but the promised service may still depend on a partner, customer or manual step.
source_refs:
  - id: AOM-PUBLIC-CORPUS
    description: G09 distinguishes the commercial promise from a technical release. P09 compares ways to provide service. The refund example is an AOM construction.
relations:
  - type: explains
    target: OM.P09
    note: The obligation and receiving deadline determine whether a manual alternative delivers the same service.
  - type: explains
    target: OM.P08
    note: Evidence from an intermediary may stop short of the event the customer was promised.
  - type: shows_boundary
    target: OM.P12
    note: A partner can accept the next action without yet delivering the agreed result.
---

# OM.M07 — Service Commitments, External Work and Manual Fallbacks

A released feature may let a provider submit a request while another party still has to carry it out. The gap matters when the provider promises the downstream result. If a manual alternative shifts an action, cost or deadline to the customer, check whether the customer agreed to that change.

<a id="OM.M07:promise"></a>
## Where does the service obligation end?

Follow one transaction. Identify the offer or agreement in force that day, who owes what, who can claim it, who receives it and who pays. Write the promised event and time window. For each party, record the input and permission needed, the action taken, its time, the evidence and what is still owed. Use the event time when available. A later export of a record tells you when the copy was made.

Compare three accounts. The partner may still need to act. The partner may have acted while the provider’s status record lagged. Or an agreed exception may already cover the case. Seek the partner’s result or recipient confirmation tied to the same transaction, and check the exception’s scope and expiry. An admission of responsibility or a request number alone need not settle delivery.

<a id="OM.M07:fallback"></a>
## Can the manual route keep this promise?

**Constructed example.** A retailer promised that an approved refund would reach the buyer by Friday. The refund screen is live and the processor acknowledged the instruction. The buyer has no credit yet. Check settlement before sending any replacement payment. If the processor confirms a pending transfer, seek its expected settlement and tell the buyer when to expect an update. A second payment could duplicate the first.

If the processor confirms cancellation instead, a permitted manual transfer may still meet Friday’s deadline. Verify the payee, authority, staffing window, available funds, duplicate-payment control and route for a failed transfer. Confirm the credit with the agreed evidence. If the promise had only been to submit an instruction by Friday, the processor acknowledgement could instead settle that narrower obligation.

If the manual route involves a service fee, record when the provider earns it, how much is due, when money changes hands and whether the payment can be reversed. A receipt expected next week cannot fund a payment due today unless financing is available.

<a id="OM.M07:decision"></a>
## What can the service owner offer?

Give the owner a transaction timeline ending at the last supported event. Add the recipient’s remaining need, who must act next and by when. For a temporary route state the feasible volume, staff time, permission, handling of failures, cash dates and when to return to normal service.

Use [OM.P09](../patterns/OM.P09-compare-service-and-fallback-options.md) to compare manual cover, a narrower offer, customer participation or postponement where those options are allowed. Existing obligations remain in force until an authorized change. Use [OM.P12](../patterns/OM.P12-reconcile-handoffs-and-recover-orphaned-work.md) for unclear responsibility or [OM.P08](../patterns/OM.P08-verify-acceptance-and-closure.md) for an unresolved acceptance decision. Stop when the promised event is evidenced or the remaining obligation has a clear next action. If a disputed term determines what is owed, obtain an authoritative interpretation before claiming fulfilment.
