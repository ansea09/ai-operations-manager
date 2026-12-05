---
id: OM.P08
kind: pattern
title: Verify Acceptance and Closure
version: 0.1.1
language: en
updated: 2026-12-05
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - handoffs-acceptance
intended_use: Decide what a particular delivery, check or acceptance record permits the owner to close.
applicability:
  - A result is reported complete and someone needs to know which version and scope are accepted or still open.
source_refs:
  - id: AOM-PUBLIC-CORPUS
    description: M05 and M10 distinguish recorded events from acceptance and preserve evidence for unchanged scope. P12 and P16 address responsibility and actual use. The depot example is an AOM construction.
receiving_result: The decision owner gets a closure note naming the accepted scope, matching evidence, open obligations and the next authorized action.
relations:
  - type: uses_model
    target: OM.M05
    note: Distinguish the recorded completion event from the event required by the agreement.
  - type: uses_model
    target: OM.M10
    note: A revised configuration may change what earlier checks cover.
  - type: continues_with
    target: OM.P12
    note: Recover responsibility for a necessary next action.
    condition: An open condition requires another party to act and the receiving rule leaves responsibility unresolved.
    result: The exact version and the action still needed for disposition.
    reuse_or_stop: Use an established queue or owner. Stop if the agreement calls for no further action.
  - type: continues_with
    target: OM.P16
    note: Trace actual use only if a receiving question remains.
    condition: The recipient needs to know whether the accepted result was used or had the intended effect.
    result: The accepted version and the boundary of the recorded decision.
    reuse_or_stop: Stop at acceptance if it settles the request and use is outside the obligation.
---

# OM.P08 — Verify Acceptance and Closure

A ticket is closed. A test ran. A recipient received a file. What, exactly, can the owner now call complete? Start with the claim the next person is about to rely on. Check it against the agreement in force for that version. The owner may have enough evidence to close one part and keep another open.

<a id="OM.P08:disposition"></a>
## Can we accept this result and close the work?

Match each required condition to the delivered version and the evidence covering it. Check who or what rule can accept it and what that decision permits the owner to close. Preserve any supported partial result.

<a id="OM.P08:procedure"></a>
## How to check acceptance and closure

1. Recover the agreed output, recipients, scope, window, mandatory checks, accepting authority and closure rule. If the terms are unclear, seek the agreement that applied. [OM.P01](OM.P01-frame-the-accepted-result.md) can help frame a clarification for the parties. New criteria require their agreement before they can govern an earlier delivery.
2. Identify the actual candidate and what reached each recipient. Pair each required condition with a dated observation or decision record. Check the build, configuration, site or batch covered. Record whether a check ran, what it found and what it left unexamined.
3. For a changed version, retain evidence for unchanged parts where the rule permits it. Recheck affected dependencies. If two records conflict, identify which source can settle the disputed part. Use [OM.P02](OM.P02-qualify-the-evidence.md) for that evidence question or [OM.M10](../models/OM.M10-configuration-churn-and-revalidation-loops.md) for repeated changes of configuration.
4. Locate the authorized decision, including a standing rule if it suffices. Record any waiver, its scope, authority and expiry. Silence counts only when an applicable rule explicitly gives it that meaning and all its conditions hold. Distinguish self-verification by the same performer or agent from independent acceptance: a self-check can confirm that a step ran, but it does not substitute for an independent reviewer or clean run where the rule in force requires one.
5. State what can close, what remains owed and who receives the next request. Prepare a closure note for the person authorized to decide. Writing the note does not change a ticket, accept someone else’s work or grant a waiver.

<a id="OM.P08:outcomes"></a>
## What should stay open?

| Finding | What to tell the owner |
| --- | --- |
| The evidence and required acceptance cover the whole claim | Close the covered work under the applicable rule. Report use or business effect only if separately established. |
| Criteria are met and an additional decision is due | Report readiness for acceptance. Request the decision from the designated authority. |
| A required check failed or the recipient declined | Identify the version, unmet condition and permitted corrective action. |
| Evidence is missing, inconsistent or for a different version | State what is unknown. Request the smallest matching record or check that could change the disposition. |
| Only part is accepted or an exception is authorized | Name the exact part or exception. Keep any remaining obligation visible even if an administrative record closes. |

<a id="OM.P08:example"></a>
## Two depots and one changed list

**Constructed example.** The agreement allows a supervisor to accept each depot’s pick list separately after reconciling order IDs and confirming that its shift lead can open the list before allocation. Both checks passed for North revision 3 and the supervisor accepted it. South revision 3 passed reconciliation. Its lead could open revision 2, and the ticket for the two lists is closed.

A note to the supervisor can say, “North revision 3 is accepted. South revision 3 reconciles with the order record. Access to that revision and its acceptance are still open. Ask the South lead to open revision 3 before allocation and record your decision for South. North needs no repeat check.”

If the record confirms timely access and the supervisor accepts South revision 3, close the remaining obligation. Neither branch establishes that orders were picked on time.

<a id="OM.P08:handoff"></a>
## What belongs in the closure note?

The decision owner gets a closure note naming the accepted scope, matching evidence, open obligations and the next authorized action. If responsibility for that action is uncertain, use [OM.P12](OM.P12-reconcile-handoffs-and-recover-orphaned-work.md). If actual use matters beyond acceptance, use [OM.P16](OM.P16-trace-a-work-product-into-actual-use.md). Stop when the recipient can act on the supported disposition.
