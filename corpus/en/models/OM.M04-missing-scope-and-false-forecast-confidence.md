---
id: OM.M04
kind: model
title: Missing Scope and False Forecast Confidence
version: 0.1.0
language: en
updated: 2026-12-03
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - commitments-forecasting
  - work-requests
intended_use: Check whether a forecast covers the whole result someone is about to promise.
applicability:
  - A date or confidence level for tracked tasks is being used to promise delivery, launch or acceptance.
source_refs:
  - id: AOM-PUBLIC-CORPUS
    description: P06 connects the forecast population to a promise. P01 defines the receiving condition. The dependency example is an AOM construction.
relations:
  - type: explains
    target: OM.P06
    note: A date for a subset of work can be mistaken for the date of the promised result.
  - type: explains
    target: OM.P01
    note: The receiving condition determines which work must be accounted for.
  - type: shows_boundary
    target: OM.P11
    note: Work can be recorded accurately and still be excluded from a particular forecast.
---

# OM.M04 — Missing Scope and False Forecast Confidence

A forecast can be accurate for the work in its calculation and misleading for the promise made from it. The error occurs when someone changes the meaning of “finished” from one event, such as build completion, to another, such as customer access, without accounting for the work in between. A gap in coverage makes the broader claim uncertain. It does not by itself prove a delay.

<a id="OM.M04:coverage"></a>
## What is missing from the delivery forecast?

Write the exact result, version, audience, promised window and event that counts as delivery. Put the forecast’s input set, cut-off time and end event next to them. Work back from the receiving event through preparation, checks, approvals, external actions and any required handoff.

| For each necessary contribution | Evidence to record |
| --- | --- |
| Included in the calculation | Point to the item or allowance. Check what it covers before adding effort elsewhere. |
| Already satisfied or outside this promise | Identify the accepted version or the agreed exclusion and who confirmed it. |
| Required but omitted | Identify the remaining work, dependency, qualified window and effect on the earliest feasible receipt. |
| Uncertain | Name the person or record that can resolve the uncertainty and which decision depends on it. |

Check whether historical completion times already include the disputed step. Adding a separate estimate can count it twice. Zero remaining development can be correct while acceptance is outstanding. Parallel tasks need compatible resources and a common finish condition. Adding their durations as if they were sequential can also misstate the date.

<a id="OM.M04:example"></a>
## A reliable build date and an open launch date

**Constructed example.** The team estimates a 90% chance that a build will be ready by Thursday. The customer needs service by Friday. A required independent check can begin only after the build and the first available slot is the following Monday. On this schedule the Friday launch is infeasible. The 90% describes build completion alone. It cannot be assigned to customer access.

Change one fact. An earlier check covers exactly this configuration under the receiving rule, so the Monday slot is unnecessary. Remove that dependency and check the remaining launch conditions. If the slot date was simply missing, Friday’s feasibility would be unknown. None of these findings changes an agreement by itself.

<a id="OM.M04:decision"></a>
## What can the promise owner say now?

Give the owner a short coverage table and four separate statements where applicable. Record the requested date, the scenario being calculated, the forecast for the scope actually covered and the commitment already in force. Identify the missing condition most likely to change the decision, its source and the latest useful time to check it.

Use [OM.P01](../patterns/OM.P01-frame-the-accepted-result.md) if the receiving event is unclear. Use [OM.P06](../patterns/OM.P06-reconcile-scope-forecast-and-promise.md) to update the forecast or bring a proposed change of scope or date to someone authorized to negotiate it. If all necessary steps are already covered and the claim fits the forecast, retain it. Investigate forecasting accuracy separately if that is still in doubt.
