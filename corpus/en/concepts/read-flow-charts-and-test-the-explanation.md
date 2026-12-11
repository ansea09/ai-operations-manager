---
id: OM.G03
kind: guide
title: Read Flow Charts and Test the Explanation
version: 0.2.0
language: en
updated: 2026-12-02
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - flow-capacity
  - service-portfolio
intended_use: Use a relevant flow view to identify and test an operating explanation without treating chart shape as a cause or an automatic instruction to intervene.
applicability:
  - A cumulative flow, cycle-time, aging or throughput chart is being used to explain delay or justify a change.
  - A visible pattern may arise from operating behavior, population selection or the observation procedure.
source_refs:
  - id: TENDON-STANDING-ON-BITS-2022
    description: Pages 63–65 compare age at successive workflow checkpoints. AOM calculates empirical percentiles from observations and distinguishes the mean from the median when using pp. 39 and 62.
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
  - id: Vacanti-ActionableAgile-2015
    description: Daniel S. Vacanti, Actionable Agile Metrics for Predictability, supplied EPUB with title-page version 23 March 2015; chapters 4-6 and 9-12, especially CFD interpretation, approximate cycle time, scatterplots, histograms and flow debt.
  - id: Vacanti-Seele-FlowMetrics-2022
    description: Daniel Vacanti and Will Seele, Flow Metrics for Scrum Teams, Leanpub edition dated 10 August 2022; chapters 4, 7 and 9, aging views and retrospective interpretation.
  - id: FPF-OPS15.1-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5066-L5274
    description: Operations Management Principles Framework, OPS.15.1; compatible quantities, event populations and cut observation windows.
relations:
  - type: requires_result
    target: OM.P04
    note: Use an adequate existing measurement account or qualify consequential event and population meanings.
    condition: "A consequential chart interpretation depends on unresolved event meanings, population, clock or coverage."
    result: "A qualified measurement account for the chart subject, events, population and observation window."
    reuse_or_stop: "Reuse an adequate current account; obtain only the missing measurement basis and retain independently supported quantities."
  - type: explains
    target: OM.P06
    note: Chart patterns identify candidate questions, while discriminating evidence supports a constraint diagnosis.
  - type: explains
    target: OM.P20
    note: Connect a supported observation to the actual protection, investigation or response policy.
  - type: shows_boundary
    target: OM.M12
    note: A target miss or visual excursion does not by itself justify repeated process adjustment.
  - type: illustrates
    target: OM.M05
    note: Selection, recording delay and changed boundaries can change a chart without the claimed service change.
---

# OM.G03 — Read Flow Charts and Test the Explanation

Use a chart when it helps an operating owner answer a particular question: what is still waiting, whether accepted output stopped, or which change needs explanation. A chart organizes observations. It does not identify a bottleneck, explain a tail or authorize a priority change by its shape alone.

Start from the existing adequate view. If a few events or a known resource window already settle the decision, use them directly. This guide does not require a dashboard, every chart below or a new monitoring project. Its examples are constructed teaching data.

<a id="OM.G03:select-the-view-for-the-question"></a>
## Select the view for the question

Before interpreting a consequential shape, recover the counted subject, entry and exit events, clock, population, as-of time or observation window, and known coverage gaps. [OM.P04](../patterns/OM.P04-qualify-the-evidence.md) supplies that account when it is missing. A change to any of these can change the chart even if service behavior is unchanged.

| View | Construct it from | Useful question and limit |
| --- | --- | --- |
| Entry/exit cumulative view | Initial population plus cumulative entries and all relevant exits under one case rule | Is unfinished work accumulating? Separate accepted output from other exits; their counts answer different questions |
| Multi-stage cumulative flow diagram | Consistent stage boundaries and declared treatment of returns, bypasses and route versions | Where does the represented population accumulate? A stage is not a resource, and a wide band does not establish the limiting mechanism |
| Completed cycle-time scatterplot | One point per eligible completion: completion time on x, residence on y | Which completed cohorts or periods need explanation? Open cases are absent; preserve multiplicity when points overlap |
| Aging view | Still-open cases at one as-of time: full selected-boundary age on y, current state or another useful grouping on x | Which current cases need a feasible response? Age is not time spent in the current column unless that is explicitly the selected measurement |
| Throughput series | Eligible accepted counts for every covered calendar period | How much accepted output occurred? Preserve real zero periods and distinguish unknown coverage |
| Duration histogram | The declared completed-duration sample, with explicit bins or exact-value frequencies | How is observed duration distributed? The view discards time order and does not establish a probability model for the future |

A WIP snapshot counts units present at one time. Mean WIP is the population-time area divided by a positive window length. They can differ substantially. For a fixed unit without splitting or merging, the cumulative entry/exit difference gives population when initial work and all exits are included. If only successful acceptances are subtracted, cancelled cases remain incorrectly counted unless the separate cancellation exits are also accounted for.

Multi-stage charts need particular care when work returns. Count visits or preserve case episodes under a stated projection; do not delete original transitions merely to force monotone stage curves. If the route does not fit the projection, use a simpler event or state-population view and name what it represents. A horizontal gap between cumulative curves is not automatically the exact mean residence of an arbitrary completion cohort. Use paired events when the exact quantity matters.

<a id="OM.G03:move-from-a-shape-to-a-supported-action"></a>
## Move from a shape to a supported action

1. **Describe the observation without naming its cause.** For example: “The accepted-output curve was flat for three covered days while seven cases remained open.” A red band or a slope adjective alone is too ambiguous for a consequential decision.
2. **Identify the receiving consequence.** Determine whether a particular promise, acceptance, protected service or operating choice is affected. Apply an already required protective response when its condition is directly established; a chart is not an additional permission gate.
3. **Keep the explanations that change the response.** A downstream resource shortage, an unready input, a batch rule and delayed recording can produce similar pictures but require different actions. Do not list remote alternatives that cannot affect the current decision.
4. **Choose the smallest discriminating check.** Inspect actual versus recorded times, a ready-work event, the relevant resource window, a subgroup or the initial cohort. Reuse adequate evidence instead of collecting a second dashboard.
5. **Return the supported conclusion and continuation.** Use [OM.P06](../patterns/OM.P06-discriminate-the-operating-constraint.md) for a still-open limiting-mechanism question and [OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md) for the applicable response. State remaining uncertainty, displaced work and when a later observation could change the decision.

<a id="OM.G03:patterns-worth-checking"></a>
## Patterns worth checking

| Observed form | Live explanations to consider when consequential | A useful distinguishing check |
| --- | --- | --- |
| Entries outrun exits or one band expands | Increased arrival burst, reduced usable service, unready inputs, returns, changed eligibility | Reconcile entries/exits, actual readiness and usable service windows for a bounded set of cases |
| Accepted output has a flat segment | No demand, blocked work, holiday, unavailable acceptance, late or missing records | Establish covered calendar and event times, then inspect the next feasible acceptance |
| A cumulative curve climbs in steps | Deliberate transfer/acceptance batch, simultaneous completions, periodic data entry | Compare occurrence and recording times; distinguish production batch from the recipient's receiving batch |
| A stage band disappears | Brief residence below sampling resolution, starvation, bypass, stage redefinition or missing records | Inspect transitions and the sampling interval before concluding that the stage has no work |
| A scatterplot has a diagonal starting edge | Work started together, observation began after a known entry boundary, increasing residence or another cohort change | Recover the start cohort and initial open work; do not infer deterioration from the edge |
| A cluster of short completed durations appears | Changed mix, backlog of easy work, overtime, real improvement or shifted start boundary | Compare original cases, receiving events and resource burden; inspect still-open work |
| Large duration points remain | Genuine long cases, rework, external waiting, wrong event pairing or recording errors | Follow the specific original cases; retain genuine long observations instead of declaring them removable outliers |

The table supplies candidate checks, not automatic classifications. Several explanations can coexist. A supported service failure can require protection while its causal contribution remains unresolved.

<a id="OM.G03:constructed-example-a-triangle-without-evidence-of-worsening"></a>
## Constructed example: a triangle without evidence of worsening

Five cases enter the chosen process at time zero and complete at times 1, 2, 3, 4 and 5. There are no other cases in this example. Continuous elapsed residence therefore equals completion time:

| Case | Entry | Completion | Residence |
| --- | ---: | ---: | ---: |
| A | 0 | 1 | 1 |
| B | 0 | 2 | 2 |
| C | 0 | 3 | 3 |
| D | 0 | 4 | 4 |
| E | 0 | 5 | 5 |

Plotting completion time against residence gives a rising diagonal. These data establish a common-start cohort and its completed durations. They contain no preceding comparable cohort that could establish deterioration. At time 2, the completed-only view contains durations 1 and 2 while three cases are still open; their exposure has not vanished because they have no completion point yet.

The next check depends on the question. To explain the diagonal, the start cohort is already sufficient. To decide how to help an open case, obtain its next required operation and available response. To compare performance over time, obtain a comparable population and boundary. Do not add all three investigations automatically.

<a id="OM.G03:constructed-example-a-staircase-from-reporting"></a>
## Constructed example: a staircase from reporting

Four independent results are accepted at times 1, 2, 3 and 4. All four are entered into the tracker at time 4. The supplied matching acceptance records are complete and establish the earlier occurrence times.

| Time just after events | Cumulative actual acceptances | Cumulative tracker entries |
| --- | ---: | ---: |
| 1 | 1 | 0 |
| 2 | 2 | 0 |
| 3 | 3 | 0 |
| 4 | 4 | 4 |

The entry-time curve has one step. The receiving account shows four separate acceptance times. Repair the chart's event meaning and expose the recording delay; these inputs do not support changing the receiving batch policy. If the earlier records instead establish only production completion and actual acceptance occurs jointly at time 4, the service conclusion changes. The same tracker staircase then cannot establish earlier availability to recipients.

<a id="OM.G03:keep-distribution-time-order-and-reference-lines-distinct"></a>
## Keep distribution, time order and reference lines distinct

The sequences `[1, 1, 4, 4]` and `[1, 4, 1, 4]` have the same duration frequencies and mean. Their time order differs. This small example does not prove a shift in either process; it shows why a histogram alone cannot answer a question about when behavior changed. Retain time order or a relevant regime label when that distinction matters.

A historical percentile line describes the selected sample under a stated quantile convention. With ties or a small sample, the observed proportion at or below that value may differ from the nominal label. Record sample membership, size and the convention when the value is consequential. Extending the line into the future requires a suitable forecasting basis; extending it to an already-old open item requires an adequate conditional account. [OM.P09](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md) retains those limits.

In an aging view, a historical completed-duration line is a reference for review, not remaining time or an automatic priority instruction. A case's current blocker, acceptance window and useful available response can make a younger case more urgent. A local service target can be useful even without historical data, but it has no empirical probability merely because a chart labels it “85%.”

A service requirement and a process-monitoring limit also have different meanings. Do not draw ordinary mean-plus-sigma lines on an unqualified series and call them assurance. Do not conclude that all control charts are invalid because durations are skewed. Use an applicable monitoring design and response rule through [OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md); [OM.M12](../models/OM.M12-tampering-amplifies-process-variation.md) addresses disturbance from unsupported repeated adjustment.

<a id="OM.G03:age-at-checkpoints"></a>
## Compare age from one start to the exit of each stage

Choose a comparable work class, route and calendar. For each item, measure from the same start to the exit of analysis, development and testing. Each checkpoint has its own distribution. Include waiting and processing. If items can skip a stage or return to it, specify which passages and which exit qualify. For an open item, keep the original start when it changes columns and record where it is waiting or being worked on now.

Five items on the same route reached these exits after the stated number of calendar days. For the empirical 80th percentile (P80), sort the five values within each row and take rank `ceil(0.80 × 5) = 4`.

| Days from the same start | A | B | C | D | E | P80 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| To exit from analysis | 0.5 | 1 | 2 | 1 | 4 | 2 |
| To exit from development | 1 | 2 | 3 | 7 | 6 | 6 |
| To exit from testing | 2 | 3 | 4 | 8 | 18 | 8 |

The testing row has mean 7 days, median 4 and P80 of 8. Multiplying the mean by a fixed factor cannot establish the percentile. Taking P80 separately for time spent *within* each stage and adding those values would give 2 + 2 + 1 = 5 days for these same items. Measure the elapsed time to the checkpoint directly.

A sixth item enters testing on day 9 after waiting for data. Its age already exceeds the 8-day reference. Check whether the tester received usable data and can still use the acceptance window. If the data are missing, ask their owner to supply them. Keep this open item's age alongside the five observed exits. At the cutoff its time to exit testing is right-censored. For a remaining-time forecast, account for the age already reached and for open items that could change the comparison. [Standing on Bits, pp. 39, 62–65](../../bibliography.md#OM.G08:bits-age)

<a id="OM.G03:return-stop-and-reopen"></a>
## Return, stop and reopen

Return **question → chart construction and coverage → literal observation → consequential explanations → discriminating evidence → supported conclusion/action or precise gap**. Keep the small underlying table and settings when they are needed to reproduce a consequential view. The chart can be omitted from the final answer if the corresponding numbers and explanation communicate the result more clearly.

Stop when the requested conclusion is supported and any required response has its next usable step. Drawing more charts consumes attention and can create spurious inquiries. Reopen after a changed event meaning, population, workflow, observation cadence, baseline, useful response window or new evidence that alters an affected explanation.

<a id="OM.G03:grounds"></a>
## Grounds and checks

The chart vocabulary comes from the specified chapters of Vacanti and Vacanti/Seele, read in full within the two books. Their diagrams were used to check meaning; none is reproduced here. The small source tables, routing procedure and examples are authored. They are open development material.

OPS.15.1 by Anatoly Levenchuk was read in full through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`; see its pinned source and [licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md). It supports the measurement constructions, not a universal shape-to-cause detector. Development checks vary initial cohorts, delayed entry, real acceptance batches, returned visits, multiplicity and current response windows. A correctly drawn figure does not establish a correct diagnosis or operating improvement.

<a id="OM.G03:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
