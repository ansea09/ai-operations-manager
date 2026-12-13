---
id: OM.C04
kind: case
title: Reconciling Flow and DORA Signals in a Batched Software Pipeline
version: 0.1.1
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - flow-capacity
  - service-portfolio
  - handoffs-acceptance
intended_use: Follow a constructed software pipeline ledger through AI-assisted coding, a new pre-deploy verification gate, tracker hold zones and a niche client truncation defect, reconciling flow and five-metric DORA signals step by step.
applicability:
  - A software team sees faster coding and zero transport deployment failures after adding an AI assistant and a batch verification gate, while end-to-end lead time grows and a client niche reports broken responses.
  - Built-in platform DORA charts, tracker Ready-for-Release statuses and batched deployments produce conflicting claims about delivery speed and stability.
source_refs:
  - id: DORA-GUIDES-2024-2025
    description: Five-metric 2024–2025 DORA delivery definitions (DF, CLT, FDRT, CFR, DRR) applied to a constructed batched software pipeline.
  - id: FPF-SOFTWARE-DELIVERY-TELEMETRY-36dfaa5
    description: Artifact promotion, deployment verification and multi-system boundary distinctions applied to constructed release and client-niche checks.
  - id: FPF-OPS15.1-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5066-L5274
    description: Operations Management Principles Framework, OPS.15.1; event-derived durations, non-additive stage medians under batching and open-cohort retention at a cutoff.
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored constructed teaching case informed by the cited flow sources; no enterprise or client dataset is reproduced.
relations:
  - type: illustrates
    target: OM.G18
    note: Applies the five-metric DORA model, clock-boundary qualification, batching math and client-niche checks to one constructed software pipeline.
  - type: illustrates
    target: OM.P22
    note: Replaces vanity commit counts and truncated platform charts with a decision-bound indicator contract, minute/hour clocks and a PolicyPin.
  - type: illustrates
    target: OM.P04
    note: Reconstructs full Change Lead Time from first branch commit, separates batch-holding wait, accounts for zero-deploy days and keeps Ready-for-Release items in open flow.
  - type: illustrates
    target: OM.P20
    note: Interprets the post-gate trade-off between eliminated transport failures and longer batch wait alongside avoidable loss in a constrained client niche.
  - type: shows_boundary
    target: OM.P08
    note: Single-concurrency deployment serialization protects release verification without turning cached checks into a DBR prepared-work buffer.
---

# OM.C04 — Reconciling Flow and DORA Signals in a Batched Software Pipeline

This is a constructed teaching case. Every timestamp, deployment batch, tracker record and client-niche limit below is a supplied assumption licensed under CC BY 4.0; no private or enterprise records are used. It shows how an engineering lead can reconcile conflicting flow and DORA signals using [OM.G18](../overview/software-delivery-telemetry.md), [OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md), [OM.P04](../patterns/OM.P04-qualify-the-evidence.md), [OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md) and [OM.P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md).

<a id="OM.C04:scenario-and-decision-question"></a>
## Scenario and decision question

A fictional logistics API team (*Northwind Parcel API*, working under Kanban without Scrum sprints) made two changes on Monday (`Day 1`, `00:00 UTC`): developers adopted an AI coding assistant, and the release owner introduced a serialized `WIP = 1` pre-deploy contract gate (`PolicyPin: gate-v2`) after three broken deployments in the prior month (`3/15 = 20%` `CFR`, pre-gate `First Commit → Live` median `45` minutes).

At Friday `24:00 UTC` (end of a five-day, `120`-hour post-pin window), four reports disagree:
1. **Tracker board:** `"8 work items Done this week; average Cycle Time = 1 calendar day."`
2. **Git/CI platform DORA widget:** `"Deployment Frequency = 1.0/day; Lead Time for Changes P50 = 57.5 minutes; Change Fail Rate = 0%."`
3. **Developers:** `"Coding takes 10 minutes, but PRs wait nearly two hours to reach production."`
4. **Warehouse support:** `"Since Friday's release D3, handheld barcode scanners fail on multi-parcel manifests, even though API health checks are 100% HTTP 200."`

The engineering lead must answer two questions for Monday's operating review: **what actually happened to speed, flow and reliability after `gate-v2`**, and **which immediate action and next process decision are supported?**

<a id="OM.C04:pipeline-ledger-at-friday-cutoff"></a>
## The five-day post-pin ledger (`gate-v2`)

All timestamps are normalized to `UTC` minutes inside the five-day window (`Days 1–5`). Six pull requests (`PR1`–`PR6`, each implementing one discrete `Service Change` work item `W1`–`W6`) shipped in three batched production deployments (`D1` on Day 1, `D2` on Day 3, `D3` on Day 5; Days 2 and 4 had **zero** deployments). Two more merged items (`W7`, `W8`) sit in `Ready for Release` awaiting Monday's batch, and one started item (`W9`) is paused `On Hold` waiting for partner credentials.

| Item / PR | First non-merge commit → Merge (`min`) | Merge → Prod Live (`min`, batch + gate) | True `CLT`: First commit → Prod Live (`min`) | Inclusive calendar days (`FD - SD + 1`) | Deployment batch and day |
| --- | ---: | ---: | ---: | ---: | --- |
| `W1 / PR1` | 20 | 100 | 120 | 1 day | `D1` (Day 1) |
| `W2 / PR2` | 30 | 20 | 50 | 1 day | `D1` (Day 1) |
| `W3 / PR3` | 25 | 95 | 120 | 1 day | `D2` (Day 3) |
| `W4 / PR4` | 40 | 15 | 55 | 1 day | `D2` (Day 3) |
| `W5 / PR5` | 15 | 115 | 130 | 1 day | `D3` (Day 5) |
| `W6 / PR6` | 90 | 10 | 100 | 1 day | `D3` (Day 5) |

Additional open work at the Friday `24:00 UTC` cutoff:
- **`W7` and `W8`:** code merged; sitting in `Ready for Release` with open elapsed ages `36` hours and `28` hours. The tracker's board filter maps `Ready for Release` to `"Done"`, inflating reported completions from `6` shipped items to `8`.
- **`W9`:** started `50` hours ago, flagged `On Hold` for `30` hours waiting on partner credentials; hidden from the tracker's active `WIP` gadget.
- **Client-niche observation on `D3`:** `D3` returns `HTTP 200` on all endpoints (`transport CFR = 0/3`). However, `PR5` expanded verbose JSON metadata from `5 KiB` to `11 KiB`. Web browsers and partner servers parse it normally, while warehouse **Handheld Scanner v2** clients enforce a hard `8 KiB` response ceiling and truncate the payload.

<a id="OM.C04:step-by-step-reconciliation"></a>
## Step-by-step reconciliation across AOM methods

1. **Qualify the clocks, populations and batch medians ([OM.P04](../patterns/OM.P04-qualify-the-evidence.md), [OM.G18](../overview/software-delivery-telemetry.md)):**
   - **Calendar-day collapse:** inclusive calendar days report `"1 day"` for all six shipped items, masking a `2.6×` spread (`50` vs `130` minutes). Minute-level clocks are required ([OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md)).
   - **Platform `CLT` truncation and non-additive medians:** the platform widget started its clock at `merged_at`, reporting `P50(Merge → Live) = (20 + 95) / 2 = 57.5` minutes. Meanwhile `P50(First Commit → Merge) = (25 + 30) / 2 = 27.5` minutes (`PR6` took `90` minutes from first commit to merge, including any review). Adding the two stage medians gives `27.5 + 57.5 = 85` minutes, whereas true per-change `P50(First Commit → Live)` across `[50, 55, 100, 120, 120, 130]` is **`(100 + 120) / 2 = 110` minutes**. For `PR1`, `PR3` and `PR5` the intervals from merge to production were `100`, `95` and `115` minutes. These include both waiting and verification. Use the gate timestamps to separate them.
   - **Zero-deploy days in `DF`:** dividing `3` deployments by `3` active days falsely reported `1.0/day`. Across the full `5`-day window (including `2` `zero_days`), channel `DF` is **`3 / 5 = 0.6` deployments/day** (`6` shipped changes = `1.2` changes/day).
   - **Unshipped and paused `WIP`:** overlapping the development exit with release-queue intake keeps `W7` (`36h`) and `W8` (`28h`) in open `WIP` rather than `"Done"`, and keeps `W9` (`50h` total age, `30h` blocked in `reason log`) visible. The production count is `6` changes. The other two merged changes still await deployment.
2. **Designate indicator roles, non-Scrum unit rules and `PolicyPin` ([OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md)):**
   - Under the team's Kanban rule the flow unit is a `Service Change` (`W1`–`W9`) from intake to verified audience availability. Six changes reached production in three deployments. Check access and operation for each intended audience before counting completed service changes. The `D3` scanner failure leaves that outcome open for the affected work. The ledger does not give a total count of accepted results.
   - `gate-v2` on Monday `00:00 UTC` is a **`PolicyPin`**: pre-Monday (`45`-minute median `CLT`, `20%` `CFR`) and post-Monday (`110`-minute median `CLT` under 2-day batching) belong to different operating regimes and are never averaged together.
3. **Interpret the regime trade-off and niche loss inside tolerance ([OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md#OM.P20:variant-review-period-performance-and-regime-changes), [OM.P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md)):**
   - **Immediate protection:** `D3`'s `11 KiB` payload caused a real user-facing failure in the `Handheld Scanner v2` niche despite `HTTP 200` transport health (`avoidable loss inside formal transport tolerance`). Trigger immediate remediation for that niche rather than pointing to `"0% platform CFR"`.
   - **Trade-off diagnosis:** the median `CLT` rose from `45` to `110` minutes. The `WIP = 1` gate runs in `10` minutes and reuses checks on unchanged builds ([OM.M10](../models/OM.M10-configuration-churn-and-revalidation-loops.md)). This can save verification work. A DBR buffer would require eligible work ready for the constraint. Batch timing may explain part of the longer interval. The two-day spacing of deployments does not measure an individual change's wait. Check gate and release timestamps before attributing the increase to batching, verification or the coding change. At the Friday cutoff, a weekend wait for `W7` and `W8` is still a projection.

<a id="OM.C04:changed-condition-remediation-cfr-and-drr"></a>
## Changed condition: counting remediation under `CFR`, `DRR` and `FDRT`

Suppose `D3` went live Friday at `16:00 UTC` (`Handheld Scanner v2` degradation starts at `16:00 UTC`). The team ships forward-patch `D4` at `16:25 UTC` (trims one field to `8.4 KiB`—still over the `8.0 KiB` scanner limit, so handhelds remain broken) and ships `D5` at `16:45 UTC`, which restores verified scanner operation (`5` total production deployments `D1`–`D5` in the five-day window; postmortem ticket closes the following Wednesday).

Under the 2024–2025 five-metric DORA definitions:
- **`DF`:** `5 / 5 = 1.0` total production deployments/day (`3 / 5 = 0.6` planned release deployments/day).
- **`FDRT`:** `45` minutes (`16:00 → 16:45 UTC`, from degradation onset to verified handheld restoration—neither `25` minutes at failed patch `D4` nor `5` days to Wednesday's postmortem closure).
- **`CFR` vs `DRR`:** `D3` failed in the handheld niche and `D4` failed to restore service (`2` failed deployments out of `5` total deployments, `CFR = 2/5 = 40%`; or `1/3` of planned releases if the team also tracks planned-release failure share with an explicit denominator), while **two** deployments (`D4` and `D5`) were spent entirely on unplanned remediation rework, giving **`DRR = 2/5 = 40%`** (`2` rework deployments vs `3` planned deployments). If `D4` had not itself been counted as a new failure but as part of recovering `D3`, `CFR` on total deployments would be `1/5 = 20%` while `DRR` is still `2/5 = 40%`—showing why `DRR` exposes multi-patch remediation load that single-incident `CFR` can understate.

<a id="OM.C04:reproduce-the-case-arithmetic"></a>
## Reproduce the baseline and remediation arithmetic

```python
from fractions import Fraction


def exact_median(values):
    s = sorted(values)
    n = len(s)
    return Fraction(s[n // 2], 1) if n % 2 else Fraction(s[n // 2 - 1] + s[n // 2], 2)


commit_to_merge = [20, 30, 25, 40, 15, 90]
merge_to_live = [100, 20, 95, 15, 115, 10]
full_clt = [a + b for a, b in zip(commit_to_merge, merge_to_live, strict=True)]

p50_cm = exact_median(commit_to_merge)          # 55/2 (27.5 min)
p50_ml = exact_median(merge_to_live)            # 115/2 (57.5 min)
sum_stage_p50 = p50_cm + p50_ml                 # 85/1 (85 min)
true_p50_clt = exact_median(full_clt)           # 110/1 (110 min)

df_calendar = Fraction(3, 5)                    # 3/5 deploys/day (with 2 zero_days)
df_active_only = Fraction(3, 3)                 # 1/1 (distorted active-only shortcut)

# Remediation extension (D1..D3 planned, D3 failed on handhelds; D4, D5 rework patches):
drr_five_deploys = Fraction(2, 5)               # 2/5 (40% deployments spent on rework)
fdrt_minutes = 45                               # 16:00 -> 16:45 UTC verified restoration
print(p50_cm, p50_ml, sum_stage_p50, true_p50_clt, df_calendar, drr_five_deploys, fdrt_minutes)
```

Expected output is `55/2 115/2 85 110 3/5 2/5 45`.

<a id="OM.C04:work-product-and-limits"></a>
## Work product, next decisions and reopen conditions

The engineering lead brings a one-page operating note to Monday's review:
- **Original five-day window (`D1`–`D3`).** Six changes reached production in three deployments (`DF = 0.6/day`). The six changes had a `CLT P50` of `110` minutes. Merge-to-production intervals ranged from `10` to `115` minutes. `W7` and `W8` await release, and `W9` remains in `WIP` at age `50h`. `D3` broke `Handheld Scanner v2`. The original record leaves the recovery time unknown.
- **If the two repair deployments are included (`D1`–`D5`).** Five deployments in five days give `DF = 1.0/day`. The scanner service recovered after `45` minutes (`FDRT`). Two deployments were rework (`DRR = 2/5`). Keep the six-change `CLT` cohort separate because the ledger gives no commit times for the patches.
- **Supported actions:** (1) add an `8 KiB` contract check for the `Handheld Scanner v2` niche to the automated pre-deploy suite (`OM.P22` paired niche protection); (2) fix the tracker board so `Done` requires verified availability to the intended audience and `On Hold` stays in `WIP` with a `reason log` (`OM.P04`); (3) run a bounded two-week trial under [OM.P13](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md) testing smaller AI PR slices and daily deployment windows so `W7`–`W8` do not wait across multiple days.
- **Lowers when / Reopen if:** confidence lowers if unlinked hotfixes bypass the deployment log or if commit timestamps lack timezone normalization; reopen the `PolicyPin` baseline whenever batch cadence, PR size rules or mandatory niche checks change.

<a id="OM.C04:attribution"></a>
## Attribution and source scope

Authored AOM teaching case: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All actors, services, timestamps and payload limits are constructed assumptions; source contributions and boundaries are documented in [OM.G08](../../bibliography.md).
