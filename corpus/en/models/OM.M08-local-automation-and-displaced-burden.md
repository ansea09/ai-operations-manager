---
id: OM.M08
kind: model
title: Local Automation and Displaced Burden
version: 0.1.1
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - practice-capability
  - flow-capacity
intended_use: Estimate work saved or shifted across the whole operation when one step is automated.
applicability:
  - A faster tool is credited with a saving while review, exceptions, upkeep or receiving work may have increased.
source_refs:
  - id: AOM-PUBLIC-CORPUS
    description: P14 accounts for work outside the tracker. P13 and P18 distinguish a change trial and use of its result. The labour comparison is an AOM construction.
relations:
  - type: explains
    target: OM.P14
    note: Work removed from the performer’s record may reappear as review, exception handling or tooling support.
  - type: explains
    target: OM.P13
    note: Compare the current and proposed practice over a common workload and quality threshold.
  - type: shows_boundary
    target: OM.M03
    note: Even lower total effort may require more time at a constrained review step.
---

# OM.M08 — Local Automation and Displaced Burden

An assistant drafts a document in minutes. A specialist now checks every figure, resolves ambiguous entries and maintains the tool. The author’s time saving may be real even if total work rises. A busy reviewer can also become the reason recipients wait longer.

<a id="OM.M08:comparison"></a>
## Did automation save work or move it?

Choose the recipient, the result they can use, the acceptance criteria and the observation period. Compare similar incoming work with and without the tool. Check whether the team already had an adequate procedure or automated check. Include failed attempts, returns and open items so that work which never reached acceptance stays visible.

List minutes by role spent preparing inputs, producing, checking, correcting, handling exceptions and maintaining the tool. Separate one-time setup from recurring upkeep. Allocate shared effort once and show the allocation rule. Report elapsed time, quality and unfinished work separately. One hour released in preparation does not make an hour of specialist review available.

<a id="OM.M08:example"></a>
## How much time changed hands?

**Constructed example.** In each of two comparable weeks a team received 20 requests and delivered 20 accepted estimates of the same kind. There was no carryover. These are person-minutes for the whole week, including all attempts.

| Activity | Existing process | With the assistant |
| --- | ---: | ---: |
| Prepare and draft | 400 | 160 |
| Check and correct | 100 | 280 |
| Handle exceptions and maintain templates or tools | 20 | 100 |
| Total | 520 | 540 |
| Minutes per accepted estimate | 26 | 27 |

Drafting took 240 fewer minutes. The other activities took 260 more. The team spent 20 more minutes overall. If 80 of the 100 minutes for exceptions and maintenance went to one-time setup, recurring work at this volume would be 460 minutes, assuming the other times persist. The observed week still cost 540. Check future upkeep, errors found after receipt and the reviewer’s queue before extending the trial. Neither comparison establishes a cash saving.

<a id="OM.M08:decision"></a>
## What would justify extending the change?

A harder workload, a stricter specification or a new reviewer could also explain the difference. Compare similar items under the same requirements and track which changes produced each return. If the specification and the tool changed together, report the combined observation. A separate tool effect remains unknown.

Give the owner the comparison, the role that gained or lost time, the quality threshold, any missing effort and the decision that another observation could change. Use [OM.P14](../patterns/OM.P14-discover-and-account-for-invisible-work.md) when upkeep or exception work is missing, [OM.P18](../patterns/OM.P18-trace-a-work-product-into-actual-use.md) when recipient use is uncertain, or [OM.P13](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md) for a bounded comparison with the current practice. Keep, limit or withdraw automation according to the result and the capacity available. A count of generated tests, pages or tokens cannot settle that choice.
