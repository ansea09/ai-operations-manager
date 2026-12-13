---
id: OM.M13
kind: model
title: Targets Can Distort Work and Reporting
version: 0.2.9
language: en
updated: 2026-12-13
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - service-portfolio
  - commitments-forecasting
intended_use: Test whether the consequences attached to targets, forecasts, resource requests and rewards explain changes in real work or its reporting before changing the governing arrangement.
applicability:
  - The same number is used to express an expectation, set a performance demand and authorize resources, with potentially conflicting consequences.
  - A metric improves while the recipient's result, case selection, resource use or reporting behavior changes in a way the aggregate does not explain.
source_refs:
  - id: AOM-SEVEN-BOOKS-2026-11-26
    description: Authored application informed by the cited seven-book sources; public editions, bounded contributions and transfer limits are identified in the bibliography.
  - id: HOPE-FRASER-2003-CH1
    description: Jeremy Hope and Robin Fraser, Beyond Budgeting—How Managers Can Break Free from the Annual Performance Trap, Harvard Business School Press, 2003, chapter 1, pp. 9–13; ISBN 978-1-57851-866-1. Fixed performance contracts, resource statements, reporting and behavioral consequences, including the authors' responsible-use qualification.
  - id: BOGSNES-2016-CH4
    description: Bjarte Bogsnes, Implementing Beyond Budgeting—Unlocking the Performance Potential, second edition, Wiley, 2016, chapter 4, pp. 139–142; ISBN 978-1-119-15247-7. Distinct purposes of targets, forecasts and resource allocation.
  - id: FPF-OPS18-423f9d3
    url: https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/DPFs/Management%20DPF%20Suite/OPERATIONS-MANAGEMENT-PRINCIPLES-FRAMEWORK.md?plain=1#L5814-L6055
  - id: AOM-OPERATING-GUIDES
    description: See the bibliography for the sources used in this model. The examples are constructed.
relations:
  - type: explains
    target: OM.P20
    note: Supplies a candidate explanation when the observed population or report changes under a target or allocation rule.
  - type: shows_boundary
    target: OM.M12
    note: A metric can change through selection or reporting without a physical process change or reactive adjustment of its settings.
---

# OM.M13 — Targets Can Distort Work and Reporting

Use this causal model to investigate how a target changes an operating choice or a reporting decision. A target, resource limit or reward can be useful. Its existence alone establishes neither distorted reporting nor harmful work. Constructed examples illustrate the inquiry.

<a id="OM.M13:question"></a>
## Question and boundary

A forecast states what is expected under stated conditions. A target expresses a desired outcome. Resource allocation permits particular spending, people or capacity to be used. A commitment creates an accepted obligation. A reward or sanction attaches a consequence to a result or reported value. One number can serve several of these purposes. Name each decision, who can make it and what consequence follows, as in [OM.P22](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md#OM.P22:roles-table).

Use this model when those uses may conflict. An accurate forecast can become costly to report if it automatically tightens the target or reduces needed provision. A closing metric can affect case selection if only closed records receive credit. The question is what the actual governing rule makes consequential and whether that consequence explains a supported change in work or observation.

Bound the inquiry to the affected service, decision maker, population, configuration and period. Do not infer dishonesty from a miss, a clustering of values near a threshold or a discrepancy between two reports. A recording error, migration defect, changed case mix or genuine improvement can produce the same aggregate pattern.

<a id="OM.M13:mechanism-and-evidence-needed"></a>
## Mechanism and evidence needed

The candidate mechanism has two paths:

> A reported value affects a target, commitment, resource decision or reward → participants adapt to that consequence → they change which work is selected, when it is performed or how much provision is requested; or they change the timing, category or unit of its recording → the metric changes and may become less informative about the recipient's result.

Both paths can operate together, and either may be absent. Earlier recording can leave physical work unchanged. Deferring difficult cases changes real service even when every recorded event is accurate. A legitimate decision to serve a different population can also change the metric; whether it violates anything depends on the actual commitments and authority.

Recover the following inputs without treating every field as a mandatory new form:

| Input | What must be distinguishable |
|---|---|
| Number or event and its declared purpose | Unit, population, interval and whether it is observation, forecast, target, authorization or accepted commitment |
| Actual decision consequences | Who sets the target, permits the resource, evaluates the result and can change the rule; include consequential practice as well as the written policy |
| Work and recording route | Case selection, starts, deferrals, transfers, completion, acceptance, returns and any changed recording rules |
| Independent comparison | Evidence for the receiving result and original cases that does not simply recalculate the disputed proxy |
| Change history | Incentive or allocation rule changes, system migration, measurement repairs, population and operating configuration |
| Material burden and obligations | Transition and coordination work, displaced cases, service and human protections, resource limits and existing promises |

An aggregate report may locate the discrepancy without settling its cause. Preserve source and date, distinguish participants' explanations from directly observed acts, and use only authorized access to records. A causal claim about people's intentions requires its own evidence; this model usually needs the rule and observable consequence instead.

<a id="OM.M13:test-the-mechanism-and-choose-a-response"></a>
## Test the mechanism and choose a response

1. **Map the consequential use of the number.** For each disputed value, state its purpose, decision maker and actual consequence. Recover who can change the governing rule. A published promise to use forecasts for learning does not settle what a different resource owner does with them.
2. **Reconstruct work independently of the score.** Follow original cases through the receiving result, including unfinished, rejected, transferred and returned cases where relevant. Compare recording changes with actual work. This prevents counting a split record or delayed entry as a new delivery or a capacity change.
3. **Establish a plausible response path.** Look for a rule that makes the adaptation useful to the participant and a time-ordered trace of the predicted adaptation. These two checks make the hypothesis plausible; they do not prove that the rule caused the aggregate result. Retain a serious rival and any common changes that could explain both the rule and the result.
4. **Choose indicators for the test.** When the test requires deciding what to count, target or reward, read and apply [OM.P22, Choose Operating Indicators, Targets and Comparisons](../patterns/OM.P22-choose-operating-indicators-targets-and-comparisons.md) to define the event, comparison and paired checks. For example, before changing a bonus per closed ticket, test whether more tickets now close before the customer accepts the service. Use [OM.M05, Records, Acceptance and Metric Distortion](OM.M05-records-acceptance-and-metric-distortion.md) to compare closure times with independent evidence of when customers accepted the service. For comparable requests before and after the bonus began, check closure counts alongside the share of requests with confirmed acceptance and the share with repeat contacts about the same need. Allow equal follow-up time and distinguish missing evidence from refusal.
5. **Discriminate only as far as the decision needs.** Reconcile migrated records when a data error is plausible; compare case eligibility before and after when selection changed; inspect a bounded set of original events when recording timing matters. Use an already adequate reconciliation before collecting new data. Seek stronger causal evidence only if a proposed intervention or claim depends on it.
6. **Compare a feasible rule change with the relevant alternatives.** Possible responses include correcting the data, clarifying the outcome definition, preserving a justified rule, or separating forecast, target and resource decisions where a conflict is supported. Separation may allow a candid expectation without automatically changing a promise or spending permission. It does not itself establish forecast accuracy, remove resource constraints or cancel agreed obligations.

| Serious rival | Evidence that changes the interpretation |
|---|---|
| A migration or ordinary recording error changed the count | Original case identities and events reconcile to the unchanged work; correct the report and withdraw the unsupported behavioral claim. |
| The served population changed legitimately | The changed eligibility and commitments are explicit; compare like populations and report the service scope before calling the difference an improvement. |
| A real method or capacity change improved the result | Receiving results improve under comparable definitions, with supported work and resource changes; retain that explanation rather than forcing an incentive story. |
| The same value serves compatible purposes | Decision rights and consequences are coherent, the forecast remains distinguishable from permission, and no material distortion is supported; no redesign follows from numerical reuse alone. |

<a id="OM.M13:constructed-case-and-changed-condition"></a>
## Constructed case and changed condition

A service unit submits an expected completion count and a request for a specialist's time. In the supplied example policy, reporting a lower expected count automatically reduces the next period's specialist allocation, while the earlier delivery commitment remains in force. The policy is hypothetical. It is not a recommended budgeting rule.

Original event records in the example show that difficult cases remain unfinished while simple cases receive the available specialist windows. Participant accounts say that the completion metric affects allocation; the decision record confirms that rule. The case count improves, but the original receiving commitments include the deferred cases. These inputs support a mismatch between the measured population and the promised result, and a plausible path from the allocation rule to case selection. They do not establish each participant's intention or quantify the rule's causal contribution.

The usable return identifies the allocation rule, its owner, deferred commitments and resource consequences. The owner can compare retaining the arrangement with separately recording the conditional forecast, the existing commitment and a justified resource decision. A bounded permitted trial would retain the same original case identities, receiving criteria and resource account, while stating which allocation consequence changes. It would observe difficult-case aging and accepted results as well as reported count. Count the setup and administration of the trial, reconciliation work, displaced service and any specialist time it requires. Neither a better-looking forecast nor a changed form establishes additional capacity.

**Changed condition:** the same report discrepancy appears after migration to a new tracker, but there is no allocation link and the original event records show the same accepted cases. The migration duplicated some closed records and dropped others from the denominator. Repair and reconcile the dataset. The discrepancy does not support an incentive-induced work change or an allegation against the participants.

**Changed authority:** the written separation between forecast and allocation stays in place, but a new resource decision maker starts using the forecast as an automatic ceiling. Recheck actual consequences and affected reporting behavior. The document's continued existence does not establish that the separation remains effective; it also does not invalidate unrelated receiving-result evidence.

<a id="OM.M13:variant-consequential-deadlines-and-delayed-bad-news"></a>
## Variant: consequential deadlines and delayed bad news

An additional candidate mechanism is **a local deadline or performance consequence makes an early finish or candid delay report costly → participants retain hidden reserve, postpone a handoff or delay the warning → the successor cannot use the early result or intervention window → the whole-result promise loses protection**. This can occur even when the task board looks orderly. It is a hypothesis about actual decision consequences, not an accusation and not a reason to remove all deadlines.

Recover when the version became usable, when it was offered and accepted, the successor's genuine availability, the coordination milestone or external promise, and the actual consequence of early or late reporting. Compare required batching, incomplete acceptance, unavailable recipients, delayed recording and legitimate reserve with the incentive hypothesis. A participant's report is evidence of their account; independent event and decision records qualify a stronger claim. Preserve service obligations and necessary checkpoints while comparing a less harmful reporting or release rule.

**Constructed branches:** a usable package is retained until Friday because handing it over earlier resets the next task target, while the receiving verifier had a Wednesday window. The supplied rule and event sequence support a plausible lost-window mechanism. In a different branch, the package was not complete until Friday or the verifier was unavailable on Wednesday. The early-handoff explanation no longer applies. A third branch preserves an external Friday promise while allowing Wednesday handoff; ending punitive local timing does not cancel that promise.

For completion targets, inspect original open cases as well as completed cases. [OM.M05](OM.M05-records-acceptance-and-metric-distortion.md) explains why clearing a long-waiting case can increase completed mean duration. Repeated expedites can keep displacing ordinary work despite an expedite WIP cap of one; account for actual occupied time and the deferred obligations. Independent qualified capacity can remove that displacement, so do not infer it from the label alone.

If bad-news reports become earlier after a governance change, qualify what changed, the affected population and concurrent changes. Do not claim that publishing a dashboard created trust or that earlier reports prove improved delivery. Return a trace of the observed response and a supported proposal, including management attention and transition cost. CIO Guide chapters 3/4/8 and TameFlow's trust and signal discussions motivate these authored variants; the [public bibliography](../../bibliography.md#OM.G08:seven-book-sources) identifies these contributions and their limits.

<a id="OM.M13:usable-return-burden-and-short-path"></a>
## Usable return, burden and short path

Return **number/event → purpose and population → actual decision maker and consequence → observed work or recording change → supported mechanism and serious rival → independent check → retained rule or proposed bounded change → decision maker and review condition**. Keep facts, participant accounts and hypotheses distinguishable. [OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md) provides the procedure when the discrepancy changes an operating response.

Compare the full burden of changing governance: preparing forecasts, reviewing permissions, reconciling reports, maintaining parallel meanings, training decision makers, transition work and displaced service. Keep lawful and agreed resource limits, acceptance criteria and independent protections in force. A lower administrative burden is not sufficient if the alternative loses a necessary allocation or service decision. Conversely, creating several new reporting systems is unnecessary when one record can preserve distinct meanings and rights.

The ordinary short path is to reuse a current purpose-and-consequence map and an adequate event reconciliation. If they establish an ordinary error, correct that error without redesigning incentives. Stop when the current decision has a supported account and action or a precise missing input. Reopen affected claims after a changed decision maker, reward or allocation rule, metric definition, population, recording system or accepted commitment.

<a id="OM.M13:grounds"></a>
## Sources and scope of the explanation

Hope and Fraser's 2003 book, chapter 1, supplies the link between performance contracts, targets, rewards, resources and reporting, and acknowledges that such arrangements can be used responsibly. Bogsnes's second edition (2016), chapter 4, separates the purposes of target setting, forecasting and allocation. Their discussion informs the comparison between a combined and a separate forecast and resource decision. Allow for ordinary forecast error in either arrangement. This model does not prescribe replacing an organization's entire budgeting system.

OPS.18 supplies the narrower requirement to recover observation coverage and affected populations before interpreting an apparent service improvement, and to retain protected conditions in the response. Its complete body was read through MCP FPF Tools at snapshot `20261125T054841Z-7b084255babf17c2`, commit `423f9d3fef92bafec7b092b910e8ce056a0f607d`. Attribution: Anatoly Levenchuk, FPF Library; see the [source licensing notice](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md). The combined causal model and constructed cases are authored applications; OPS.18 is not presented as a general theory of incentives.

<a id="OM.M13:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md). FPF sources are by Anatoly Levenchuk, FPF Library, under CC BY 4.0. This AOM adaptation adds operating instructions, explanations and constructed examples under the stated limits; it does not reproduce or implement every source method.
