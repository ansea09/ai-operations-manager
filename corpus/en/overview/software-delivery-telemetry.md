---
id: OM.G18
kind: guide
title: "Software Delivery & Service Telemetry: Flow, DORA and Pipeline Signals"
version: 0.1.1
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-13
editorial_status: published
distribution: public
topics:
  - flow-capacity
  - service-portfolio
  - practice-capability
intended_use: Choose, qualify and interpret DORA delivery metrics, software flow signals, tracker records and AI-accelerated pipeline telemetry without confusing survey tiers, compliance mandates or platform shortcuts with recipient outcomes.
applicability:
  - An engineering, delivery or platform lead is selecting, auditing or interpreting DORA delivery metrics, flow metrics or pipeline signals for a software team or service.
  - Built-in Git/CI/tracker dashboards, Scrum vs Kanban counting rules or AI-assisted coding speed distort reported lead times, failure rates or recipient usability.
source_refs:
  - id: DORA-GUIDES-2024-2025
    description: Canonical 2024–2025 five-metric DORA delivery model (DF, CLT, FDRT, CFR, DRR) and continuous integration, test automation and deployment automation capabilities; industry clusters remain descriptive survey slices.
  - id: EU-DORA-2022-2554
    description: Regulation (EU) 2022/2554 (Digital Operational Resilience Act), referenced to separate regulated ICT change-evidence and emergency-bypass obligations from software delivery telemetry.
  - id: FPF-SOFTWARE-DELIVERY-TELEMETRY-36dfaa5
    description: Systems engineering and clarity-lattice distinctions for continuous integration feedback (SYSE.31), artifact promotion versus rebuild (SYSE.32), runtime deployment verification (SYSE.41), multi-system boundaries (SYSE.1) and acting performers versus scripts (A.7).
  - id: SOURCE-SOFTWARE-OPERATIONS-PROFILE
    description: Anna Lubenchenko's Software Operations profile connects software work items, release candidates, deployment configurations and verified recipient availability.
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored software flow-unit, Scrum versus non-Scrum boundary, batching and probabilistic-tail guidance informed by the cited seven-book sources.
relations:
  - type: explains
    target: OM.P22
    note: Applies decision-bound indicator contracts, roles and policy pins to software delivery, DORA and pipeline telemetry.
  - type: explains
    target: OM.P20
    note: Interprets diverging throughput and instability signals, batching trade-offs and regime changes across software release periods.
  - type: explains
    target: OM.P04
    note: Qualifies truncated Git/CI clocks, tracker state compression, unmatched deployments and batched release medians before acting on charts.
  - type: explains
    target: OM.P11
    note: Separates DORA delivery telemetry from regulated ICT change-evidence gates and emergency bypass closure.
  - type: uses_model
    target: OM.M08
    note: Explains how AI-accelerated coding shifts queues downstream into contract alignment, large-diff review, shared verification and batch release windows.
  - type: uses_model
    target: OM.M13
    note: Prevents turning descriptive DORA survey clusters, velocity or flow efficiency into distorting team mandates or individual engineer rankings.
---

# Software Delivery & Service Telemetry: Flow, DORA and Pipeline Signals

**Disambiguate the acronym `DORA` on the first line before choosing any metric or control.** In software and financial technology, **DORA** names two unrelated frameworks: **DORA software delivery metrics** (*DevOps Research and Assessment*, the five-metric model of post-commit delivery throughput and instability) and **EU DORA** (*Digital Operational Resilience Act*, Regulation (EU) 2022/2554 governing ICT operational resilience and traceable change evidence in regulated financial services). Establish which question the recipient needs answered before designing a dashboard or changing a release gate.

<a id="OM.G18:dora-homonym-and-anti-dogma"></a>
## Disambiguate DORA first and reject benchmark dogma

If a compliance officer, auditor or risk owner asks for *"DORA readiness across production releases and hotfixes"*, a dashboard of deployment frequency and change lead time will not satisfy the requirement. Regulated ICT change control requires traceable evidence linking an authorized request, tested artifact, approval or automated gate verdict, production change and recovery capability—and under emergency hotfix rules, an **emergency bypass** means **deferred assembly of the required evidence chain within a fixed closing window, never skipping the gate or erasing accountability**. Route regulated release evidence and emergency-change closure to [OM.P11](../patterns/OM.P11-verify-acceptance-and-closure.md) and [OM.G09:release-decision](software-operations.md#OM.G09:release-decision); see [OM.G07:dora-homonyms-and-measurement-vs-compliance](../concepts/operations-concepts-and-distinctions.md#OM.G07:dora-homonyms-and-measurement-vs-compliance).

When the question genuinely concerns **software delivery and service telemetry**, apply the indicator contract and anti-dogmatic rules in [OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md):

- **Survey clusters are not targets or grades.** Published DORA report tiers (`Elite`, `High`, `Medium`, `Low`) summarize self-reported industry survey cohorts across heterogeneous architectures (mobile apps, embedded firmware, regulated core ledger systems, SaaS APIs). Never turn a survey cluster into a mandatory team grade, an OKR quota or an individual engineer KPI ([OM.M13](../models/OM.M13-targets-distort-work-and-reporting.md)).
- **Every metric needs a tethered contract.** Before plotting a number, record its `definition + reproducible query + snapshot cutoff`, the counted subject, the clock resolution and the concrete operating decision that changes when the signal moves.

<a id="OM.G18:five-dora-metrics-and-predictors"></a>
## The 2024–2025 five-metric DORA model and leading pipeline signals

Modern DORA guidance (2024–2025) groups **five** delivery metrics into **Throughput** (moving recovery time out of stability into throughput) and **Instability** (adding deployment rework alongside change failure), complemented by leading engineering predictors upstream of deployment.

| Group and indicator | Grounded software definition and boundaries | Common trap to rule out |
| --- | --- | --- |
| **Throughput — Deployment Frequency (`DF`)** | Separate three distinct events: (a) **technical deployment** to production infrastructure, (b) **release batch shipment**, and (c) **verified recipient availability** (feature flag enabled, client compatibility confirmed and audience able to use the change; [OM.G09:identify-the-result](software-operations.md#OM.G09:identify-the-result)). Count over the full calendar window including **`active_days` and `zero_days`**. | Averaging deployments only across active deploy days, or counting silent infrastructure pushes as customer releases. |
| **Throughput — Change Lead Time (`CLT`)** | Elapsed time from a change's **first non-merge commit** on its branch to running in production, decomposed across `First Commit → Review Open → Merge → Verification/Stage → Prod Live`. Report `Prod Live → Verified Recipient Availability` separately for each relevant audience. A disabled feature flag can leave that second interval open after `CLT` is known. Keep `DORA CLT` separate from **Customer/Service Lead Time** (from customer request) and **Quoted/SLA Lead Time** ([OM.G07](../concepts/operations-concepts-and-distinctions.md#OM.G07:lead-time-and-elapsed-clock-boundaries)). | Accepting built-in platform charts that start the clock at `merged_at` and discard coding and code-review queues. |
| **Throughput — Failed Deployment Recovery Time (`FDRT`)** | Elapsed time from the **onset of recipient-affecting degradation** (or trigger of a fail-closed runtime policy gate) caused by a deployment until **verified service restoration** for affected users. Replaces ambiguous general `MTTR`. | Measuring until a postmortem or incident ticket is administratively closed days later. |
| **Instability — Change Fail Rate (`CFR`)** | Share of production deployments (`failed_deployments / total_production_deployments`, reported with both raw counts and ratio) that require a hotfix, rollback, forward patch or emergency intervention within an attribution window matched to the service's actual usage cycle (not a dogmatic `"14-day"` constant). | Mixing pre-release CI gate stops into `CFR`, confusing `CFR` with post-release `Bug Leakage` ([OM.G09:release-quality](software-operations.md#OM.G09:release-quality)), or hiding the denominator. |
| **Instability — Deployment Rework Rate (`DRR`)** | Share of production deployments on the release channel consumed by **unplanned fixes, rollbacks and remediations** rather than planned delivery. Read `CFR` and `DRR` as a pair: one bad release (`1` failed deployment) that takes three emergency patch deployments to stabilize yields `DRR > CFR` and exposes how much release capacity rework absorbs. | Tracking only `CFR` and missing multi-patch remediation chains that starve planned releases. |

**Leading engineering predictors (`Trunk-Based Development` and CI feedback):** DORA outcomes lag behind daily engineering habits. Pair them with three leading pipeline signals ([OM.G08:DORA-GUIDES-2024-2025](../../bibliography.md#OM.G08:DORA-GUIDES-2024-2025), [OM.G08:FPF-SOFTWARE-DELIVERY-TELEMETRY-36dfaa5](../../bibliography.md#OM.G08:FPF-SOFTWARE-DELIVERY-TELEMETRY-36dfaa5)):
1. **Active branch count and branch age:** how many branches coexist and how long commits wait before mainline integration.
2. **Flaky test rate and CI feedback latency:** share of test runs with nondeterministic outcomes on unchanged bytes, paired with wait-plus-execution time to a trustworthy mainline verdict. Do not mask flaky checks with automatic `"rerun until green"` or indefinite quarantine: distinguish a real product race condition, shared-fixture test interference and environment failure (`SYSE.31`).
3. **Manual approval handoffs:** count and waiting time of external sign-offs on the path from commit to production ([OM.G09:team-decision-rights](software-operations.md#OM.G09:team-decision-rights)).

<a id="OM.G18:flow-units-scrum-boundary-and-batching"></a>
## Pairing flow metrics with DORA, the Scrum PBI boundary and batching math

DORA telemetry observes only the **right side** of the delivery line (after version-control commit). A team can report sub-hour `Change Lead Time` while customer requests sit for weeks in upstream refinement, architecture review or an unowned `"Ready for Release"` column. Pair DORA with end-to-end flow metrics (`WIP`, `Work Item Age`, `Cycle Time`, `Throughput`) and enforce **overlapping handoff boundaries** ([OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md)): the exit event from development or QA (`Ready for Release`) must coincide with intake into the release queue so finished work cannot vanish between clocks.

**Strict methodological boundary when choosing the software unit of flow ([OM.G02](../concepts/classify-work-for-a-decision.md), [OM.G09:sprint-scope](software-operations.md#OM.G09:sprint-scope)):**

- **Only when a team explicitly works under Scrum** is the **`PBI` (*Product Backlog Item*)** the team flow unit (rather than technical subtasks or `Story Points`). In that Scrum setting, extend the team's `Definition of Workflow` (`DoW`) wider than a coding-only `Definition of Done` (`DoD`) so release and recipient validation stay visible, inspect `Work Item Age` in the Daily Scrum, and support Sprint Planning and Sprint Review with probabilistic Monte Carlo forecasts—`How Many` (`P(K >= k)`) for period count and `When` (`P(tau <= d)`) for single-item completion—preserving unfinished items in the historical sample ([OM.P09](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md)).
- **Under Kanban, TameFlow, or whenever a methodology is not explicitly chosen, never assert that `PBI` is the unit of flow.** Instead, define the discrete **work item** or result carrier in the workflow's `DoW` at the level the decision requires (`Customer Request`, `Feature`, `Service Ticket`, `Verification Package`, `MOVE`, etc.), with explicit `started` and `finished` events and a context-specific **Service Level Expectation (`SLE`)** (`forecast` chosen from error cost, never a universal `85%` rule).
- **Granularity pins (`split/merge`):** splitting epics or stories into smaller tickets changes the counted unit (`PolicyPin` in [OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md)) without increasing accepted customer outcomes.

**Batching in verification and release (`transfer batch` vs `process batch`):**
- In QA and staging, separate the **transfer batch** (individual changes handed over for check) from the **process batch** (the bundle verified together under one shared environment setup or release run; [OM.P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md)).
- When small pull requests merge continuously into a serialized `WIP = 1` release controller or scheduled deployment batch, early merges can wait longer than later ones. **Stage medians need not add up to the end-to-end median** ([OM.P04](../patterns/OM.P04-qualify-the-evidence.md)). Compute `CLT` for each change from its first non-merge commit to production, then take the median. Report the channel's `DF` separately.

**Qualifying popular *Flow Framework* and *KMM* labels (`flow velocity`, `flow distribution`, `flow load`, `flow efficiency`):**
- **Flow velocity** (`Throughput`) and **flow load** (`WIP`) are valid only under a stable unit definition and explicit `on-hold` rules.
- **Flow distribution** (share of features, defects, risks and technical debt) describes capacity allocation over a window; treat it as an orientation signal for portfolio trade-offs ([OM.T01](../tradeoffs/deliver-now-or-invest-in-future-capability.md)), never as a rigid quota such as `"75% features / 25% tech debt"`.
- **Flow efficiency** (`active time / elapsed time`) in issue trackers is doubly unreliable: trackers miss unlogged micro-waits and context switches, and identical aggregate efficiency (`50%`) can hide a `2×` or `5×` worse `85th`-percentile tail ([OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md)). Conversely, if a `Cycle Time Scatterplot` suddenly compresses into a tight near-zero band without a workflow redesign, check for **hidden overtime**, skipped verification or ticket splitting before celebrating higher speed ([OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md#OM.P20:variant-review-period-performance-and-regime-changes)).

<a id="OM.G18:platform-and-tracker-traps"></a>
## Platform, tracker and deployment-record traps

Before trusting an engineering scorecard, qualify raw records under [OM.P04](../patterns/OM.P04-qualify-the-evidence.md) and [OM.M05](../models/OM.M05-records-acceptance-and-metric-distortion.md) against four recurring software distortions:

1. **Truncated Git/CI lead times and unmatched artifacts:** built-in platform DORA widgets often measure `Lead Time for Changes` only from `merged_at` to `prod_deploy`, erasing branch coding and code-review queues. Reconstruct `CLT` by traversing the Git graph to the branch's first non-merge commit, normalize commit author timezones (`+03:00` vs `UTC`) before subtraction, and report `unmatched_deploys` (hotfixes or manual runs without PR links) and `unmatched_prs` explicitly.
2. **Overwritten cloud deployment states:** hosting platforms frequently overwrite prior live deployment statuses to `deactivated` or `superseded` when a newer build ships. Reconstruct historical `DF`, `CFR` and `DRR` from immutable deployment-event logs rather than current mutable status badges.
3. **Tracker status compression and history mutation:**
   - **Premature `Done`:** analytics profiles that count `In Development` or `Ready for Release` as completed hide unshipped queues waiting for production release.
   - **`Impediment / On Hold / Blocked`:** started work paused on an external dependency stays in `WIP` with its elapsed calendar age still running; log pause duration and blocker category in a separate `reason log` rather than moving tickets back to backlog.
   - **Rework vs UI misclick:** clear a stage timestamp only when correcting an immediate accidental UI click; when review or QA genuinely returns an item for rework, preserve the earlier timestamps so return loops and wait remain visible.
   - **Silent baseline edits:** check whether sync scripts overwrite original `duedate`, omit `Cancelled` items from cohort denominators or rewrite prior months' throughput when a closed issue is `Reopened`.
4. **Source rebuilds vs artifact promotion and green-wrapper monitors:** testing one build on a developer workstation while the cloud host rebuilds source from Git on another operating system with unversioned environment variables tests two different artifacts (`SYSE.32`, `SYSE.41`; [OM.M10](../models/OM.M10-configuration-churn-and-revalidation-loops.md)). Likewise, verify automated release probes by inspecting the **measurement payload and error counters inside the artifact**, never by trusting a `0` exit code from a scheduled CI wrapper.

<a id="OM.G18:ai-accelerated-delivery"></a>
## Measuring AI-accelerated and hybrid software pipelines

Introducing coding assistants or autonomous software agents changes pipeline dynamics in five ways that break conventional dashboards:

1. **Switch clocks from calendar days to minutes or hours (`C.16`).** Inclusive calendar-day formulas (`end_date - start_date + 1`) suit multi-day manual queues, but on an AI-assisted pipeline where `90%+` of pull requests merge and deploy on the same day, day-level clocks collapse `10`-minute changes and `9`-hour waits into the same `"1 day"` bucket.
2. **Watch the constraint move downstream ([OM.M08](../models/OM.M08-local-automation-and-displaced-burden.md)).** When code generation drops to minutes, elapsed time shifts into upstream specification/contract alignment, reviewing large AI-generated diffs, shared QA environments and human-confirmed deployment batching. Measure PR diff size, review queue age, verification wait and `DRR`—never lines of code generated, raw commit counts or prompt volume.
3. **Separate `Explore` from `Exploit` branches (`C.18`).** Parallel agent branches are not homogeneous WIP debt. Distinguish live delivery **`Exploit` WIP** (bound to active commitments) from bounded **`Explore` spikes/prototypes** (governed by an explicit trial budget and stop rule) and immutable reference branches.
4. **Pair transport `CFR` with a client-niche usability matrix.** A release can pass health checks with `HTTP 200` and `CFR = 0%` while response size, latency or schema formatting breaks a specific client niche (for example, mobile or constrained-token clients—avoidable loss inside formal tolerance, [OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md)). Track usability across distinct client niches side by side instead of averaging them into one aggregate availability score.
5. **Preserve attribution integrity and `PolicyPin` boundaries.** Never run scheduled bots or AI agents under an engineer's personal access token (PAT) or a shared generic account: separate identities are required to audit verification load and rework by source. Whenever a team introduces a new automated pre-deploy gate or release scope policy, record a **`PolicyPin`** and compare pre-gate and post-gate trade-offs under [OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md#OM.P20:variant-review-period-performance-and-regime-changes) rather than treating the series as stationary.

For a complete constructed walkthrough combining these effects in one ledger, read [OM.C04: Reconciling Flow and DORA Signals in a Batched Software Pipeline](../cases/OM.C04-reconciling-flow-and-dora-signals.md). When the task moves beyond operating diagnosis into **engineering a multi-system production or release line** (separating the product runtime `SoI`, the creator pipeline and a continuous fail-closed policy gate), escalate to external FPF methods via [OM.G17:when-to-use-fpf-tools](mcp-retrieval-and-fpf-reference.md#OM.G17:when-to-use-fpf-tools).

<a id="OM.G18:decision-routes-and-reopen"></a>
## Quick routing table, confidence limits and reopening

| Software telemetry question | Method to read in full | Receiving work product |
| --- | --- | --- |
| Which DORA, flow or SLA/SLO indicators should we set up for our team or AI pipeline? | [OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md) | Decision-bound indicator contract (`definition + query + snapshot`), roles, paired counter-measures and `PolicyPin`. |
| Can we trust our GitLab/GitHub/Jira lead-time, velocity or CFR chart? | [OM.P04](../patterns/OM.P04-qualify-the-evidence.md) | Qualified record map naming exact start/end events, clock resolution, unmatched items and open `Ready for Release` tails. |
| Why did lead time rise while CFR fell after adding an AI tool or release gate? | [OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md#OM.P20:variant-review-period-performance-and-regime-changes) | Regime-split period review weighing batch wait against eliminated failures and niche losses, with a proportionate next step. |
| How do we satisfy EU DORA `2022/2554` release evidence and emergency hotfix rules? | [OM.P11](../patterns/OM.P11-verify-acceptance-and-closure.md) · [OM.G09:release-decision](software-operations.md#OM.G09:release-decision) | Traceable acceptance/release evidence checklist and bounded closing window for deferred emergency evidence. |
| Should we shrink release batches or keep a new pre-deploy gate after a pilot? | [OM.P13](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md) · [OM.P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md) | Bounded trial comparison protecting shared reviewers, QA windows and recipient reliability. |

- **Lowers when:** platform `CLT` starts at `merged_at` instead of first branch commit; `zero_days`, `unmatched_deploys` or `Ready for Release` queues are omitted; `On Hold` tickets are excluded from `WIP` age; `PBI` is assumed outside an explicitly confirmed Scrum workflow; or bots/agents share human credentials.
- **Reopen if:** a release gate, batching rule, branch policy or work-item granularity changes (`PolicyPin`); `DRR` or downstream review/QA queue age grows while coding time shrinks; or a client niche experiences truncation or compatibility failures despite `CFR = 0%`.

<a id="OM.G18:attribution"></a>
## Attribution and source scope

Anna Lubenchenko authored this English Software Operations subprofile under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The five-metric DORA taxonomy (`DF`, `CLT`, `FDRT`, `CFR`, `DRR`) and CI/CD capability references draw on the public DORA guides (`source:DORA-GUIDES-2024-2025` in [OM.G08](../../bibliography.md)); Regulation (EU) 2022/2554 is cited solely for homonym disambiguation (`source:EU-DORA-2022-2554`). Systems-engineering distinctions for CI feedback, artifact promotion, deployment readback, multi-system boundaries and acting performers draw on Anatoly Levenchuk's FPF Library (`source:FPF-SOFTWARE-DELIVERY-TELEMETRY-36dfaa5`, CC BY 4.0). Scrum versus non-Scrum flow-unit boundaries and probabilistic forecasting limits draw on `source:AOM-SEVEN-BOOKS-2026-11-26` and `source:SOURCE-SOFTWARE-OPERATIONS-PROFILE`. All pipeline scenarios, rules and numbers are constructed for AOM and contain no enterprise or client records.
