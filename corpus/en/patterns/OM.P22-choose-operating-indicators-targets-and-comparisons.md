---
id: OM.P22
kind: pattern
title: Choose Operating Indicators, Targets and Comparisons
version: 0.2.1
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - service-portfolio
  - flow-capacity
  - commitments-forecasting
intended_use: Design or revise a decision-bound set of operating indicators, measurement contracts, comparison baselines and target roles without turning proxies or generic benchmarks into distorting mandates.
receiving_result: "An indicator contract names each decision and recipient the measure serves, its reproducible definition and clock, the role it plays in each decision, paired protections against proxy distortion and the policy-pin conditions that reopen comparison."
applicability:
  - An operating owner or team needs to choose, rebuild or audit a set of operating metrics, KPIs, OKRs, SLAs or dashboards for a service, line or pilot.
  - Existing measures reward local scores while harming recipient outcomes, hiding waiting across handoffs or confusing targets with forecasts and commitments.
source_refs:
  - id: FPF-OPS15-5ce4207
    url: https://github.com/ailev/FPF/blob/5ce420715e5c6924280ce3c53374995af9261af1/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L4863-L5065
    description: Operations Management Principles Framework, OPS.15; build a decision-specific operating account tied to its actual readers and receiving questions.
  - id: FPF-OPS15.1-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5066-L5274
    description: Operations Management Principles Framework, OPS.15.1; derive operating quantities from events, counted subjects, clocks and observation windows.
  - id: FPF-OPS21-5ce4207
    url: https://github.com/ailev/FPF/blob/5ce420715e5c6924280ce3c53374995af9261af1/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L6596-L6752
    description: Operations Management Principles Framework, OPS.21; choose operating aims, comparisons and target uses before fixing numbers.
  - id: FPF-E13-5ce4207
    url: https://github.com/ailev/FPF/blob/5ce420715e5c6924280ce3c53374995af9261af1/FPF-Spec.md?plain=1#L112608-L112819
    description: FPF Core E.13; keep proxy measures aligned with recipient value, type each proxy use and ask what got worse.
  - id: FPF-C16-5ce4207
    url: https://github.com/ailev/FPF/blob/5ce420715e5c6924280ce3c53374995af9261af1/FPF-Spec.md?plain=1#L61367-L61742
    description: FPF Core C.16; fix measurand, subject, characteristic, scale resolution, unit and time stance before interpreting numbers.
  - id: FPF-C18-5ce4207
    url: https://github.com/ailev/FPF/blob/5ce420715e5c6924280ce3c53374995af9261af1/FPF-Spec.md?plain=1#L63845-L64192
    description: FPF Core C.18; record policy-pin regime boundaries so comparisons do not splice incompatible rules.
  - id: NEAVE-2014-CH11
    description: Henry R. Neave, Organization as a System (Russian edition, Alpina Publisher, 2014, ISBN 978-5-9614-3317-3), chapter 11; passing a binary specification threshold does not eliminate avoidable loss within tolerance.
  - id: HOPE-FRASER-2003-CH1
    description: Jeremy Hope and Robin Fraser, Beyond Budgeting (2003), chapter 1; separating fixed performance contracts from adaptive operating guidance.
  - id: BOGSNES-2016-CH4
    description: Bjarte Bogsnes, Implementing Beyond Budgeting (2016), chapter 4; distinct purposes of targets, forecasts and resource allocation.
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored measurement-contract, probabilistic-tail and counterexample guidance informed by the cited flow sources; public editions and limits are identified in the bibliography.
relations:
  - type: tests_hypothesis
    target: OM.M13
    note: Check whether a proposed target, ranking or score-based incentive will distort work selection or reporting rather than improve service.
  - type: tests_hypothesis
    target: OM.M05
    note: Prevent indicator definitions that confuse status labels, missing coverage or shifted boundaries with actual recipient outcomes.
  - type: continues_with
    target: OM.P04
    note: Qualify actual historical records and event logs against the chosen measurement contract before publishing a baseline or chart.
    condition: "The proposed indicator depends on existing records whose coverage, timestamps, definitions or exclusions are unverified."
    result: "Named decision, measurand, counted unit, clock, boundary events and required coverage."
    reuse_or_stop: "Reuse already qualified records when they match the exact unit, clock and boundary; stop if no historical baseline is needed yet."
  - type: continues_with
    target: OM.P20
    note: Use the agreed indicator contract, roles and policy-pin baseline to interpret periodic performance, signals or regime trade-offs.
    condition: "Observed period results, alerts or post-change trade-offs now require interpretation and a supported response."
    result: "Indicator contract, declared roles, paired counter-measures, comparison basis and active policy pin."
    reuse_or_stop: "Stop after delivering the indicator contract when no current period review or response decision is requested."
  - type: continues_with
    target: OM.P13
    note: Evaluate whether a proposed practice or policy change actually moves the protected recipient outcome rather than only a local proxy.
    condition: "A stable but unsatisfactory outcome or a proposed workflow change requires a bounded comparison under protected conditions."
    result: "Principal recipient outcome, paired counter-measures, policy-pin boundary and practically meaningful difference."
    reuse_or_stop: "Stop at indicator design when no intervention or practice trial is being evaluated."
---

# OM.P22 — Choose Operating Indicators, Targets and Comparisons

Use this method when an operating owner, manager or analyst needs to design, simplify or rebuild a set of operating indicators before collecting charts or setting targets. The result is a small, decision-bound measurement contract that keeps numbers tied to recipient outcomes and actual authority. This method does not authorize changing incentives, service commitments or enterprise reporting systems on its own.

<a id="OM.P22:use"></a>
## Use this when

A team asks which metrics to track, how to build an operating dashboard, how to set service targets or how to measure a new workflow without gaming. Start from the operating decisions that actually need support, not from whatever fields a tracker already exports or whatever benchmarks appear in an industry survey.

A useful indicator set can be small. Checking whether a queue is growing requires only comparable entry and exit counts over the same period; do not invent upfront work-type classifications unless routing, shared capacity or delivery forecasts genuinely depend on the class. Stop adding indicators once every live decision and protected quality has one grounded signal.

<a id="OM.P22:inputs"></a>
## Minimum inputs and authority

Recover the operating scope, the recipient who uses the service result, the decisions that recur over the chosen horizon (such as admission, pacing, promise revision, capacity allocation or policy review), and who holds authority to act on each decision. Identify mandatory quality, safety, compliance or service obligations that may not be traded away to improve a score.

Identify the available event sources, their recording timing and any known blind spots. If no decision changes regardless of what an indicator reads, that indicator belongs outside the core operating set.

<a id="OM.P22:procedure"></a>
## Procedure

1. **Tie every indicator to a specific decision, reader and cadence.** Name who reads the indicator, how often, and which concrete action changes when it moves. Separate indicators used to steer daily or weekly flow from broader periodic reviews. Drop vanity counts that summarize activity without distinguishing whether recipients received usable results.
2. **Specify a tethered measurement contract before plotting.** Every indicator must state three coupled elements: its **definition**, its **reproducible query or calculation rule**, and its **snapshot cutoff time** (`as-of` timestamp). Declare:
   - the **counted subject** (`customer case`, `service visit`, `order line` or `batch`) so parent requests and child tasks are not double-counted;
   - **overlapping handoff boundaries** between adjacent stages (the exit event of an upstream stage must meet or overlap the intake event of the downstream stage so completed work cannot sit uncounted in a neutral holding zone);
   - **clock resolution and calendar**: choose continuous elapsed intervals (`minutes` or `hours`) when work finishes within hours, rather than inclusive calendar days (`end_date - start_date + 1`) that collapse 95%+ of fast jobs into `1 day` and hide 30× differences;
   - **coverage and lifecycle rules**: preserve zero-activity periods separately from unobserved periods (`unknown != zero`), record unmatched or orphan records explicitly, keep unfinished work and cancellations visible instead of dropping them, and keep started work that is paused (`blocked` or `on hold`) inside `WIP` with its elapsed calendar age still running while recording pause duration and cause in a separate `reason log`;
   - **monitor verification**: verify that the measurement channel itself works by inspecting actual output payload and record counts, not merely whether a scheduled job returned a green wrapper status.
3. **Name each use of a number.** Identify the decision maker, decision and consequence for each use. A single value may serve several purposes. A forecast used to assign specialist time also affects resource allocation. Record both uses and check who can change each rule. The five uses below cover common operating decisions. Check for other consequences such as rewards or sanctions with [OM.M13](../models/OM.M13-targets-distort-work-and-reporting.md).
   - **Orientation signal:** contextual visibility for learning or triage; triggers inspection, never automatic punishment or intervention.
   - **Forecast:** a reproducible outlook from stated data and assumptions, with its coverage level chosen explicitly from the cost of being late or short. Keep the two probabilistic tails distinct: **date completion** asks `P(duration <= d)` for a single item or fixed scope, while **period output** asks `P(completed >= k)` over a time window, preserving unfinished work at the cutoff rather than conditioning only on closed cases.
   - **Target:** a desired system-level shift with an explicit comparison basis (prior baseline, comparable peer conditions or required capability). Never assign a shared-system target as an individual performance score when outcomes depend on upstream inputs, shared reviewers or external queues; see [OM.M13](../models/OM.M13-targets-distort-work-and-reporting.md).
   - **External commitment:** an obligation to a recipient under terms agreed by authorized parties. Record any protective margin separately. An unprotected promise still binds under its terms ([OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md)).
   - **Release or safety gate:** a pass/hold admission rule for a concrete item, lot or change ([OM.P11](OM.P11-verify-acceptance-and-closure.md)).
   - **Anti-dogmatic filter:** treat textbook or survey figures (such as `85%`, `10–30` observations, `WIP = 1`, fixed ratios or external industry maturity tiers) as local illustrations or descriptive survey slices, never as universal norms or mandatory targets. Do not use aggregate `Flow Efficiency = sum(active time) / sum(elapsed time)` as a proxy for duration quantiles or staff productivity: two queues with identical `50%` aggregate efficiency can have completely different `85th`-percentile durations (`6` vs `12` days) because averages hide tail dispersion and unlogged pauses.
4. **Pair every output or speed indicator with protected qualities and check losses inside tolerance.** For each primary indicator, ask **what could get worse while this number looks better** (`E.13`). Pair throughput or speed with rework, returns, escaped defects, unfinished age and load shifted onto shared resources. Always report ratios alongside their absolute numerator and denominator. Even when a binary SLA or acceptance gate reads `100%` pass, inspect whether specific recipient groups or downstream operations still suffer avoidable loss within formal tolerance (Neave, ch. 11)—for example, deliveries arriving inside the contract window but clustering after the recipient's usable shift.
5. **Pin the operating regime (`PolicyPin`) and state local reopening rules.** Record the active rules that make a series comparable: admission criteria, verification gates, recording conventions, clock rules and unit granularity. Splitting or merging items (`split/merge`) changes the counting unit: more smaller tasks do not establish higher external demand or more accepted customer deliveries. Whenever a rule, gate, boundary or unit changes, place a `PolicyPin` marker and start a new comparison base instead of averaging across two regimes.
6. **Qualify the records and hand off to periodic review.** Before trusting historical baselines, check raw records under [OM.P04](OM.P04-qualify-the-evidence.md). Once the contract is active, interpret period results and regime trade-offs under [OM.P20](OM.P20-interpret-operating-signals-and-choose-a-response.md#OM.P20:variant-review-period-performance-and-regime-changes), and test proposed method changes under [OM.P13](OM.P13-test-a-practice-change-and-decide-what-to-keep.md).

<a id="OM.P22:roles-table"></a>
## Five common uses of an operating number

| Role | Decision it serves | Required companion | Misuse to prevent |
| --- | --- | --- | --- |
| Orientation signal | Spot where to look next | Definition, query, cutoff, coverage | Treating a cue as an automatic target or verdict |
| Forecast | Estimate feasible date `P(tau <= d)` or count `P(K >= k)` | Sample window, unfinished tail, error-cost choice | Presenting one historical percentile as a promise or universal `85%` rule |
| Target | Guide system improvement over a horizon | Comparison basis, paired counter-measures, feasible means | Turning shared-flow targets into individual rankings ([OM.M13](../models/OM.M13-targets-distort-work-and-reporting.md)) |
| External commitment | State an obligation to a recipient | Agreed terms, authority and any protective margin ([OM.P09](OM.P09-reconcile-scope-forecast-and-promise.md)) | Auto-revising promises from a raw forecast |
| Release / safety gate | Admit or hold a concrete item or lot | Criteria, evidence and any permitted exception with its authority and expiry ([OM.P11](OM.P11-verify-acceptance-and-closure.md)) | Inferring zero recipient harm from a `100%` binary pass rate |

**Constructed indicator pairings.** For a release team, compare review duration for changes eligible in the same week with the fraction of those changes that skipped a required review. Report the skip count over all changes requiring review, including those bypassed. State the review start and decision events and list still-open reviews and their ages at the cutoff. For a case desk, compare time to first substantive reply with the fraction of replied cases returning for the same reason within 14 days. Use replied cases with a complete 14-day follow-up as the denominator. Report newer cases awaiting follow-up and cases still awaiting a first reply separately. Keep the arrival cohort, clock and cutoffs fixed across the comparison.

<a id="OM.P22:result"></a>
## Usable product and ordinary short path

The result can be a compact one-page contract in an existing operating note:

> **Decision, recipient and cadence → indicator contract (`definition + query + snapshot`, subject, overlapping boundaries, clock, `zero/unknown/on-hold` rules) → each use, its decision maker and consequence (including any allocation or reward) → paired counter-measures and inside-tolerance check → active `PolicyPin` → `Lowers when / Reopen if` conditions.**

For a narrow question (for example, whether an intake queue is growing faster than completions), a single tethered entry-versus-exit count with explicit cutoff and cancellation handling can settle the need without designing a full scorecard.

<a id="OM.P22:constructed-example"></a>
## Constructed example: regional equipment repair desk

A regional repair center handles customer equipment failures. Management proposes a single KPI: *"Close 90% of repair tickets within 2 calendar days, with 60% flow efficiency."* Two distortions already exist: technicians close tickets when repair finishes on the bench—leaving repaired units waiting up to 3 days in an uncounted *"Ready for Dispatch"* shelf—and urgent cases paused for customer-supplied parts are moved out of `WIP` to keep averages low.

Applying `OM.P22`:
- **Decision and recipient:** the operations lead decides weekly whether to rebalance bench capacity, dispatch pickups or parts expediting; customer service decides what return date to promise.
- **Tethered contract:** counted subject is one **customer repair case** (not individual bench visits). Start clock is receipt at the intake counter; end clock is confirmed customer hand-back (overlapping bench exit with dispatch intake eliminates the hidden shelf gap). Because 70% of bench repairs take 3–9 hours, elapsed time is measured in **hours**, not inclusive calendar days. Cases paused for customer parts stay in `WIP` with running total age, while wait duration and cause are logged in a `reason log`.
- **Roles separated:** weekly intake-vs-hand-back balance and aging list are **orientation signals**; historical hand-back hours support a **forecast** (`P(tau <= d)` at a coverage level chosen from re-rental penalty cost, keeping still-open repairs in the tail); the customer return date is an **external commitment** with buffer; post-repair calibration check is a **release gate**. The `60%` flow-efficiency target is dropped because aggregate efficiency cannot distinguish a `6`-hour `85th` percentile from a `30`-hour tail.
- **Paired protections and inside-tolerance check:** median and `85th`-percentile hand-back hours are paired with **repeat-failure returns within 30 days** (count and rate) and **dispatch queue age**. Even when 100% of Priority-A units meet the 48-hour contract ceiling, the desk checks how many arrive after 16:00 when client sites cannot install them until the next morning (avoidable loss inside tolerance).
- **PolicyPin:** adding a mandatory post-repair calibration check on `2026-12-01` is pinned as a regime boundary; pre-December and post-December durations are reported separately.

**Changed condition:** if the center later splits multi-module repairs into separate module tickets, raw ticket throughput rises without more customer units returned. Under the `PolicyPin` rule, unit granularity changed; customer-case throughput remains the external output series, and the ticket series starts a new base.

<a id="OM.P22:stopping-and-reopen"></a>
## Stopping, confidence limits and reopening

Stop designing indicators once each active decision has a tethered measure, a clear role and paired protections. Adding more charts without a decision maker increases reporting load and invites post-hoc cherry-picking.

- **Lowers when:** event timestamps lack reliable coverage or clock alignment; a proposed ratio is reported without its denominator or unfinished population; an indicator has no identified decision maker or person responsible for acting; or an upstream/downstream handoff leaves an unmeasured holding zone.
- **Reopen if:** a mandatory gate, admission rule, recording convention, clock resolution or unit granularity (`split/merge`) changes (`PolicyPin`); a paired counter-measure degrades while the primary score improves; or a recipient subgroup reports recurring harm despite `100%` formal SLA compliance.

<a id="OM.P22:grounds"></a>
## Grounds and checks

This pattern is an authored application of `OPS.15`, `OPS.15.1`, `OPS.21`, `E.13`, `C.16` and `C.18` by Anatoly Levenchuk, FPF Library, read in full through MCP FPF Tools at snapshot `20261205T183337Z-50a127b2c5a601b9`, commit `5ce420715e5c6924280ce3c53374995af9261af1` (with `OPS.15.1` retained from the corpus's cited edition; see the pinned source links above and the [public bibliography](../../bibliography.md)).

Beyond Budgeting (Hope & Fraser ch. 1; Bogsnes ch. 4) informs separating targets, forecasts and resource allocation; Neave ch. 11 informs checking avoidable loss within formal tolerance; Vacanti and Tendon (see [seven-book sources](../../bibliography.md#OM.G08:seven-book-sources)) inform probabilistic tails, unfinished-mass preservation and the aggregate flow-efficiency counterexample. All examples and the tethered indicator contract are constructed for this corpus and do not prescribe universal numerical thresholds.

<a id="OM.P22:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
