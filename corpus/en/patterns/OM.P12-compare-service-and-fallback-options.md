---
id: OM.P12
kind: pattern
title: Compare Service and Fallback Options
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
  - practice-capability
intended_use: Compare feasible service alternatives over one relevant period, including shared resources, commitments, changed payments and fallback conditions.
receiving_result: "A comparison of feasible service options, costs, commitments and fallback conditions lets the service owner choose an option or identify the trade-off still open."
applicability:
  - Earlier service, added capacity, reduced scope, deferral or another provider must be compared under current obligations.
  - Released hours, contribution per hour or a positive eventual cash result are being used to justify an operating choice.
source_refs:
  - id: FPF-OPS14-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L4642-L4862
  - id: FPF-PSDA9-9d38fbf
    url: https://github.com/ailev/FPF/blob/9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf/DPFs/DECISION-DESIGN-PRINCIPLES-FRAMEWORK.md?plain=1#L2209-L2441
    description: PSDA.9, conditions under which a finding holds or reverses and when further information can change a decision.
  - id: AOM-OPERATING-GUIDES
    description: The guide compares the available service arrangements under the assumptions of each example.
relations:
  - type: requires_result
    target: OM.P08
    note: Reuse a sufficient shared-resource and schedule result; investigate only missing feasibility conditions.
    condition: "Comparing service alternatives depends on shared-resource feasibility not already supported."
    result: "A sufficient schedule or feasibility bound for each consequential alternative and its displaced work."
    reuse_or_stop: "Reuse supported schedules and bounds; investigate only the feasibility difference that can change the comparison."
  - type: explains
    target: OM.T01
    note: Connect released provision and capability work to a whole feasible alternative and actual payments.
  - type: continues_with
    target: OM.P13
    note: Use a distinguishing check only when a material uncertainty warrants it; an adequate comparison needs no compulsory trial.
    condition: "A material uncertainty left by the operating comparison warrants a justified distinguishing check."
    result: "The compared alternatives, unresolved decision-changing assumption and protected operating conditions."
    reuse_or_stop: "Use the adequate existing comparison when it settles the choice; no trial is compulsory."
---

# OM.P12 — Compare Service and Fallback Options

<a id="OM.P12:use"></a>
## Use this when

A service owner must choose between continuing, accelerating, narrowing, deferring or changing how a result is supplied. A cheaper local operation may leave total payments unchanged; a profitable new order may displace a current promise; an earlier result may need money before the customer pays. The useful return is a comparison the actual decision maker can use, with each option's service, feasibility, burden, money and conditions visible.

Use a short comparison when the relevant differences are already known. A whole-period resource and economic account is needed when alternatives compete for the same provision, change expense blocks or affect one another's demand. Existing adequate schedule, financial and service results can supply those answers without being recreated here.

<a id="OM.P12:mechanism"></a>
## Mechanism and alternatives

An improvement changes a particular operation. Its useful effect depends on what happens next: the recipient accepts a result, another resource can finish it, demand exists, a payment is avoided or a protected reserve becomes available. None follows merely from a lower local effort estimate. A diagnosis of the delay also does not establish that the proposed action changes its cause or the receiving result.

Compare the actual current arrangement with serious attainable alternatives. These can include a later agreed service, a smaller independently useful result, qualified additional provision, a different method, recovery through an existing fallback or no change. A fallback must have its own trigger, available inputs, resource demand, hand-back and authority. It is not spare capacity merely because it is named in a plan.

<a id="OM.P12:inputs"></a>
## Minimum inputs

- The receiving result, acceptance and service conditions, decision maker, operation boundary and common comparison period.
- Current accepted work, continuing support, necessary protection, unfinished work and material consequences after the period.
- For each option: actual demand or its stated uncertainty, route, resource windows, competent provision, transition/recovery work and displaced results.
- Payment and receipt conditions, avoidability, expense blocks, dates and available funding when money affects the choice.

An unknown input can leave a bounded option conditional. Do not invent demand, prices, funding, permission or an acceptance event to complete a table. Obtain a qualified financial, accounting or specialist result when that result is needed; this operating comparison supplies none of its missing rules.

<a id="OM.P12:procedure"></a>
## Procedure

1. **Fix the choice and common basis.** State the result being compared, whose consequences count and the relevant horizon. Preserve current commitments until an authorized change takes effect. A request for one workable option needs a supported option; a claim that an option is best needs a sufficient comparison with serious alternatives.
2. **Recover the current period.** Include what will actually continue without the proposed change: accepted cases, support, rework, planned changes and protected conditions. If the baseline is already infeasible, show the conflict. Do not make it disappear by comparing only the additional order.
3. **Describe each operating change.** Follow the changed action or resource through the intermediate result to the recipient. State what can improve, what remains unaffected and what could worsen. Include setup, review, learning, coexistence, fallback and subsequent support once. Compare an indirect response or changed service agreement where appropriate; eliminating a cause is not the only useful action.
4. **Establish feasible whole alternatives.** Retain each shared resource's identity and reconcile demand in its actual windows. Include demand limits, indivisible cases, sequence, joins, deadlines and displacement. A load total within capacity is a necessary bound, not a schedule. Obtain a feasible ordering when timing changes the choice. A contribution-per-hour ranking can help under its verified assumptions, but cannot settle coupled resources, indivisible work or accepted obligations by itself.
5. **Calculate the differences that matter.** Separate accepted output, released usable provision, monetary contribution, period result and dated cash. In a declared simple management model, contribution is sales less the specified variable costs and period result is contribution less the remaining operating expense. State that model's classification; it is not statutory profit. Compare whole options, including capacity blocks and transition/support expense. Count lost receipts and avoided payments from displacement once; do not subtract the same loss again as opportunity cost.
6. **Check avoidability and dates.** Identify which future payment really changes and when. Released salaried hours can support other work or protection while salary remains payable. A cancelable hourly purchase can genuinely reduce payments when its terms allow cancellation and no required replacement cost offsets the reduction. Keep unchanged flows when needed to establish the payer's actual cash position. Compare advances and later receipts with uncommitted funds and other obligations on each date; show consequential flows just outside the horizon.
7. **Test the assumptions that could reverse the choice.** Use supported scenarios for demand, acceptance, resource loss, returns, expense steps or payment delay. Recalculate resource feasibility as well as money under the same scenario for each option. Do not manufacture probabilities or use a favorable demand assumption only for the preferred option. Seek a further check only if its attainable contribution justifies its burden.
8. **Return the choice and its execution conditions.** Recommend, retain a conditional preference, make the price of a service trade-off explicit or return the exact missing result. Name the actual authority and any unresolved permission, funding or provision. After authorized action, compare the relevant actual service and flows with the assumptions; reopen only dependent conclusions.

<a id="OM.P12:information-before-commitment"></a>
## Can a check change the decision before the offer expires?

Identify the last point at which the decision maker can still choose differently. Give them the actions available today, the specific observation a check could supply, and what they could do after each result, including an inconclusive one. Compare acting now with waiting for that observation. Include the check's cost, the service or specialist time it consumes and any option that expires during the wait. If every result leads to the same action, or the result will arrive after commitment, stop the inquiry for this decision. It can still inform a later purchase or rollout.

**Constructed example.** A verification provider offers a slot until Friday noon. Booking it commits the buyer to a nonrefundable charge. A Thursday replay using an existing test window can establish whether the current service meets the customer's acceptance condition. If it passes, decline the offered slot; if it fails, the authorized buyer can book the slot while it is available. If the replay is inconclusive, use the agreed service fallback or return the unresolved exposure to the decision maker before noon. Compare the replay's burden and delay with what could actually be avoided or protected. If the identical replay first reports on Monday, decide on Friday using the evidence then available, or secure different terms before relying on the replay.

When the option is to hold a **free specialist window** for a possible later request, first remove the hours already promised or protected for incident response. Compare the attainable result from the request in hand with what holding the remaining window preserves, when that window expires, and what happens if no other request appears. If the likelihood of later demand is unknown, show which demand or value would reverse the choice and leave its likelihood open. The portfolio owner's preference for a future request cannot free an already committed window. [PSDA.9 — test which assumptions change the choice](https://fpf.tools/PSDA.9)

**Constructed options.** A service owner can offer a pilot-only release or enable export across both branches. The counterexample in [OM.P05](OM.P05-support-the-claim.md) rules out a claim that every account already has access. For this comparison the complete rollout record also shows that the current flag enables only pilot accounts, all in the first branch. Remove an all-accounts offer that relies on this flag alone. Keep the pilot and the staffed fallback in the comparison, with their capacity and receiving conditions. Evidence of a separately configured rollout for the second branch reopens that option. Without a mapping from accounts to branches, leave branch coverage open.

<a id="OM.P12:result"></a>
## Return and short path

Return **decision and common period → current commitments → feasible alternatives and receiving results → resource and burden differences → relevant economic quantities and dates → sensitive assumptions → preference or unresolved trade-off → authority, fallback and recheck**. Existing schedules and accounts can carry the detail. A second form or a full financial model is unnecessary for a bounded choice they already settle.

If two authorized methods deliver the same accepted service in the same window, all protected conditions hold and the only changed payment is a confirmed cancelable purchase, their payment difference can settle that narrow question. Wider claims about long-term investment, funding, taxes or statutory recognition need the corresponding qualified account.

<a id="OM.P12:constructed-example-an-additional-capacity-block-changes-the-comparison"></a>
## Constructed example: an additional capacity block changes the comparison

The following numbers are invented to explain the calculation, not measured enterprise performance. All amounts use one currency unit and one month. Under the supplied management model, the current operation has sales of 20,000, variable costs of 5,000 and other operating expense of 12,000. Its contribution is 15,000 and period result is 3,000. Current commitments, support and protection are included and remain unchanged in every option.

In this constructed scenario, confirmed demand supports selling any whole number from zero through 20 additional independent services; the operation has not yet committed to them. Each is accepted by day 30 and paid on day 30 at 200. Each needs direct inputs supplied before its work slot with a 60 payment due on day 10, 1.5 engineering hours followed by 0.5 QA hours. No other expense or later support differs in this constructed case. After current commitments, engineering has thirteen 1.5-hour slots on days 6–18 plus a later 0.5-hour fragment; QA has a 0.5-hour slot on each day 6–21. Each day's engineering slot precedes its QA slot. Thus 13 complete additional services fit without purchases; the remaining engineering fragment does not complete another service.

A qualified engineering block costs 1,800 for 20 hours, payable on day 1; its supplied calendar can provide the needed engineering slots on days 19–25. A separate QA block costs 600 for four hours on the same payment terms and can provide the needed QA slots on days 22–25. Blocks cannot be prorated. The supplied schedules, access, acceptance route and human conditions allow the combinations below; the extra engineering block alone does not create QA time.

| Option for the whole month | Additional services; engineering / QA hours | Additional contribution | Additional other expense | Whole-operation period result |
|---|---:|---:|---:|---:|
| Use existing residual windows | 13; 19.5 / 6.5 | 13 × (200 − 60) = 1,820 | 0 | 3,000 + 1,820 = 4,820 |
| Buy engineering block only | 16; 24 / 8 | 16 × 140 = 2,240 | 1,800 | 3,000 + 2,240 − 1,800 = 3,440 |
| Buy both blocks | 20; 30 / 10 | 20 × 140 = 2,800 | 2,400 | 3,000 + 2,800 − 2,400 = 3,400 |

Keeping only the current base remains available at 3,000. Both purchases raise the result relative to that base, yet the 13-service option exceeds the engineering-only option by 1,380 and the two-block option by 1,420. Ranking additional services by contribution per engineering hour would miss the QA limit and the price of indivisible blocks. This comparison supports the 13-service option on the stated period-result criterion; it does not establish that demand or schedules exist outside this constructed case.

Suppose 1,000 is available on day 1 after current obligations have been funded, with no further receipts before day 30. The 13-service option needs 780 on day 10, so its additional cash sequence is 1,000 → 220 → 2,820 after receiving 2,600. Its net cash change is 1,820. The engineering-only option already lacks 800 for its day-1 block payment; the two-block option lacks 1,400 on that date. Their later input payments of 960 and 1,200 also need timely funding. Day-30 receipts cannot fund the earlier payments. A favorable final period result grants neither cash nor spending permission.

**Changed demand or commitment:** if the customer has already been promised all 20 services this month, the 13-service option is not an admissible replacement until the actual decision makers agree to change that promise. Show the funded service alternative or the unresolved conflict. If a purchased block is already paid and noncancelable, retain its expense in the whole-period account but compare the remaining future changes from the new baseline.

**Changed labor terms:** reducing ten salaried hours while salary is unchanged confirms no payroll cash saving. Reducing ten externally purchased hours at 50 each saves 500 only if those hours can actually be canceled under the supplied terms, no minimum block remains payable and required service/replacement work is still covered. The labor label alone establishes neither answer.

<a id="OM.P12:grounds"></a>
## Checks and grounds

Evaluate the common-period comparison, shared-resource and commitment constraints, expense steps, avoidability and early funding separately. Use the supplied assumptions to check the arithmetic of each alternative.

OPS.14 by Anatoly Levenchuk, FPF Library, was read in full through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`. It supplies the bounded alternatives, quantity distinctions, incremental account, horizon and funding conditions. See the pinned source above and [licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md). The procedure and example are an authored operating application; they do not replace specialist finance, accounting or investment appraisal.

<a id="OM.P12:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
