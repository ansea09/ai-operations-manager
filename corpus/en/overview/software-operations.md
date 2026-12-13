---
id: OM.G09
kind: guide
title: Software Operations
version: 0.9.4
language: en
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
updated: 2026-12-13
editorial_status: published
distribution: public
topics:
  - software-operations
  - library-use
intended_use: Help people delivering software, managing products or enabling product teams choose a method for a commitment, an investment, a change in practice or continuing service.
applicability:
  - A Project Manager, Delivery Manager or Operations Manager in IT is making an operating decision about software work.
  - An IT architect is assessing compatibility during a transition, a Release Manager is deciding whether to expand exposure, or a CTO is deciding when to invest.
  - The case concerns software delivery, release acceptance or continuing IT service, regardless of the user's job title.
source_refs:
  - id: FPF-SOFTWARE-TRANSITION-9d38fbf
    description: Engineering architecture, component compatibility, recovery and the timing of rollout observations and actions.
  - id: CIO-TAMEFLOW-2014
    description: Chapters 2, 3 and 8 inform the questions about recurring review work and the cost of borrowing a specialist.
  - id: FPF-OCE7-9d38fbf
    description: OCE.7 connects the choice of service boundaries with the allocation of work and decisions between teams.
  - id: software-decision-subprofiles
    description: Authored commercial and decision comparisons for customer promises, product investment and enablement.
  - id: SOURCE-SOFTWARE-OPERATIONS-PROFILE
    description: Anna Lubenchenko's Software Operations profile informed the treatment of initiative scope, cross-tool evidence and acceptance of software results.
  - id: AOM-WORK-ITEM-BOUNDARIES-2026-12-01
    description: Authored decision rules for grouping, splitting and counting software work and its products.
  - id: TENDON-TAMEFLOW-2022
    description: Chapters 11 and 13–14 distinguish DBR input protection, CCPM/MOVE deadline protection and productive, protective and excess capacity; the software examples are authored applications.
  - id: TENDON-STANDING-ON-BITS-2022
    description: Steve Tendon, Standing on Bits, first edition. Pages 17 and 34–38 describe the two release signals, pp. 25–31 and 44–48 distinguish three views of the constraint, and pp. 49–50 and 54–56 connect project and portfolio decisions to software work.
relations:
  - type: explains
    target: OM.T02
    note: Compare local release decisions with shared oversight once the required action and its consequences are known.
  - type: explains
    target: OM.G13
    note: Routes an existing or proposed delivery commitment to its scope, date, acceptance and authorized decision.
  - type: explains
    target: OM.G14
    note: Routes a product investment or a change to product-team practice to its recipient, evidence and continuation decision.
  - type: explains
    target: OM.G02
    note: Selects a grouping or separately coordinated scope and checks the consequences of a changed boundary.
  - type: explains
    target: OM.G07
    note: Identifies the flow unit, configuration and evidence needed to distinguish runs, packages and available releases.
  - type: explains
    target: OM.P02
    note: Identifies the software result and receiving decision that a work request needs to support.
  - type: explains
    target: OM.P15
    note: Distinguishes responsibility for the next operation from technical completion and service acceptance.
  - type: explains
    target: OM.M10
    note: Connects a change of component or configuration with the checks whose conclusions depend on it.
  - type: explains
    target: OM.P21
    note: Places project starts and release demand alongside continuing service obligations on shared resources.
  - type: explains
    target: OM.P08
    note: Selects and checks deadline margin, eligible prepared work and usable qualified capacity for software delivery and continuing service.
  - type: explains
    target: OM.G18
    note: Routes delivery telemetry, DORA metrics, tracker clock qualification and AI-pipeline flow questions to the dedicated software subprofile.
---

# Software Operations

Use this profile first for operating decisions faced by Project Managers, Delivery Managers and Operations Managers in IT. An architect can use it to compare transition paths and give the release owner the limits of the evidence. A CTO can use the same finding to weigh a platform investment against delivery. Use it also when the work itself establishes the context, for example when a team asks whether it can ship a change while protecting on-call coverage. Start with the decision due now, the person who will use it and the software or service result that person needs. If you already know the question, [choose a method for the decision due now](#OM.G09:choose-the-method). A job title alone may leave the domain unclear. If the actual case concerns another domain, use the [general operating questions in G04](compose-patterns-through-receiving-results.md).

<a id="OM.G09:software-subprofiles"></a>
## Which decision does the recipient need?

Separate delivery and investment decisions. Count shared work once.

**Software guides**

- [What can we promise this customer?](software-project-organizations.md#OM.G13:commitment) Separate agreement, forecast and approval.
- [Did the customer change the requirement?](software-project-organizations.md#OM.G13:requirement-change) Trace changes.
- [Should we invest in a change for this customer group?](software-product-organizations.md#OM.G14:product-investment) Compare options and evidence.
- [Does this tool or practice help product teams?](software-product-organizations.md#OM.G14:product-operations) Can the next team act?
- [Can the assistant publish the customer update?](software-product-organizations.md#OM.G14:assistant-action) Check authority and delivery.
- [How should we use flow and DORA metrics?](software-delivery-telemetry.md) Check DORA, flow and pipeline signals.
- [What should the team track, split or count?](#OM.G09:choose-what-to-track) Separate items, candidates and counts.
- [Did we meet the sprint plan?](#OM.G09:sprint-scope) Compare original and revised scope.
- [Do fewer bugs mean better quality?](#OM.G09:release-quality) Check user impact.
- [What can start before a dependency is ready?](#OM.G09:portfolio-dependencies) Separate start and delivery.
- [Why does every release wait for the manager?](#OM.G09:team-decision-rights) Check access, authority and coordination.
- [Did this release reach its intended users?](#OM.G09:identify-the-result) Check version, audience and acceptance.
- [Pause work for an incident or signal?](#OM.G09:incident-priority) Start required response now.
- [How much capacity should we reserve for incidents?](#OM.G09:buffers) Check overlapping calls and qualified cover.
- [What changed our forecast?](software-project-organizations.md#OM.G13:replan-delivery) Reassess the promised date.
- [Which milestone is at risk?](software-project-organizations.md#OM.G13:programme-milestone) Trace the delay.
- [Can versions coexist?](#OM.G09:architecture-transition) Check recovery with the architect.
- [Can we release this build?](#OM.G09:release-decision) Check release conditions.
- [Address technical debt now?](#OM.G09:technical-debt) Show CTO delivery and support costs.
- [Can PMO compare team times?](#OM.G09:compare-teams) Match start and completion events.

**Shared AOM methods**

- [Can we start another project with committed people?](../patterns/OM.P21-reconcile-portfolio-starts-buffers-and-operating-commitments.md) Show displaced work and authority.
- [Can recovery and planned work share people?](../patterns/OM.P08-protect-shared-capacity-and-control-release.md) Show feasible windows and cover.
- [Did anyone accept the handoff?](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) Check responsibility and due action.

Read applied methods in full. [Other questions](#OM.G09:choose-the-method)

<a id="OM.G09:commercial-basis"></a>
## What, if anything, does this integration entitle the customer or supplier to receive?

**Constructed comparison.** A customer wants its payroll export integrated. The same engineering change appears in all three cases. Establish who uses it, who can accept it, which terms apply, who would pay, and what event would make a payment due.

| What the available terms establish | What to do with that evidence |
| --- | --- |
| The current subscription already includes the integration by an agreed date. | Give delivery the scope, date, receiving test and ongoing support owed under the existing terms. Include the delivery in the operating plan. Attribute a separate fee only if an additional charge has a basis. |
| The customer signed an add-on order with separate acceptance and payment terms. | Identify the order, the acceptance evidence and the actual invoicing and payment dates. Model the incremental receipts, changed costs and capacity over the same period. An invoice issued and cash collected are different events. |
| The customer says the integration would influence renewal. | Give the product decision maker the renewal hypothesis, evidence from the person making that choice and a bounded way to test it. Keep the possible receipt conditional. A sales estimate alone establishes neither a delivery promise nor a renewal. |

If the agreement is unavailable, preserve the reported request and ask for the clause, order or confirmation from the person authorized to bind the parties. Delivery to one customer does not settle whether to offer the integration to a segment. Compare adoption, future support and funding across cohorts before widening it. [Decision and economic sources](../../bibliography.md#OM.G08:software-decision-subprofiles)

<a id="OM.G09:architecture-transition"></a>
## Can the old and new versions run together?

Identify what each consumer must still be able to do during the change and after recovery.

**Constructed example.** A branch must distinguish orders still awaiting review from orders approved for dispatch. Writer B introduces a pending-review status. A batch reader on A rejects it. The proposed recovery restores application A and retains the database and queued events. The architect can rule out enabling B's new writes while that reader is required. Restoring code A after the first such write leaves unreadable orders.

| Transition to compare | Evidence the architect needs |
| --- | --- |
| Keep the old writer while upgrading readers | Every required reader handles the existing records and queued events. Delay the new behaviour until the readers can preserve its meaning. |
| Introduce a compatibility adapter before enabling B | The exact reader, adapter and writer versions preserve pending review in processing and replay. Mapping it to approved would wrongly permit dispatch. Include the adapter's support cost and retirement condition. |

**Changed condition.** A tested adapter preserves the status for the batch reader. That removes one incompatibility. Check other consumers, including the recovery version, against data and messages B can leave behind. Identify who controls writes during migration, how concurrent updates survive any backfill and which external effects need reconciliation. Hold the affected transition if a mandatory condition fails or its evidence is missing.

Give the engineering owner a proposed architecture decision record. State the behaviour to preserve, selected component versions and bindings, intermediate states, evidence for each critical path, rejected alternatives, remaining risks and the change that would reopen the choice. One working combination establishes only that combination. The [release decision](#OM.G09:release-decision) and [investment decision](#OM.G09:technical-debt) each retain their own authority.

[Engineering and control architecture sources](../../bibliography.md#OM.G08:FPF-SOFTWARE-TRANSITION-9d38fbf)

<a id="OM.G09:release-decision"></a>
## Can we release this build or expand the rollout?

Match each required check to the build, configuration, environment and audience before recommending release.

**Constructed example.** The mandatory export check passed on A. Configuration B changes that path. Its check is still open. Tell the Release Manager to hold the affected release decision under that rule. Carry forward unaffected evidence with its scope. Ask the engineering owner what the recovery procedure can restore across code, stored data, queued work and external actions. Record any remaining condition and who may decide. A deadline or an empty error dashboard cannot satisfy the check.

**Changed condition.** The check passes on B, recovery is demonstrated for the changed state and the authorised owner permits a pilot. Define which user task must succeed, which failures require stopping, how soon observations arrive and who can act in time. A pilot can produce three different answers.

- If the agreed evidence covers the pilot task and audience, present the next permitted expansion for decision.
- If a stop condition is observed, follow the authorised protection procedure. Confirm that exposure changed and that affected users recovered.
- If results are late, missing or cannot be attributed to B, report the decision as inconclusive and keep the agreed protection in place. A report sampled before B went live says nothing about B even if it arrives now.

If the first reliable signal can arrive only after an irreversible effect, a stop command alone cannot protect users. Obtain an earlier check or a limited exposure that the owner can actually contain. After release, [verify reach and acceptance](#OM.G09:identify-the-result) separately.

In automated or assistant-supported release lines, keep three roles distinct: the automated script or check (which evaluates a specified rule), the operator or assistant executing the step, and the authority entitled to grant an override or accept residual risk. Running a script or passing an override flag does not itself establish authority to waive a mandatory condition.

[What needs rechecking](../models/OM.M10-configuration-churn-and-revalidation-loops.md) · [Compatibility during transition](#OM.G09:architecture-transition) · [Engineering and control architecture sources](../../bibliography.md#OM.G08:FPF-SOFTWARE-TRANSITION-9d38fbf)

<a id="OM.G09:technical-debt"></a>
## Should we delay delivery to reduce technical debt?

Compare the next delivery with a limited repair and a full transition over the same period.

**Constructed example.** The only integration specialist would spend two weeks replacing a shared component. The platform team expects fewer manual checks. The CTO needs evidence of which checks would disappear, what that would enable, who would maintain both versions and which customer commitment would move. Ask the architect for the [compatible transition options](#OM.G09:architecture-transition) and the cost of keeping the current design. Faster checks alone establish neither a higher delivery rate nor a lower payment.

**Changed condition.** The organisation requires supported versions, and support for the current component ends before the next delivery. Keeping it unchanged beyond that date is outside the rule. Compare the remaining compliant paths, funding dates, staffing and how to preserve service. If none is shown feasible, give the decision maker the gap and latest useful decision time. Record what would trigger a review.

[Deliver now or invest in future capability](../tradeoffs/deliver-now-or-invest-in-future-capability.md) · [Scarce expertise](../models/OM.M11-scarce-expertise-and-deferred-capability-work.md)

<a id="OM.G09:compare-teams"></a>
## Can we compare delivery times across teams?

Check what starts and ends each clock before combining the records.

**Constructed example.** PMO is asked which team delivers sooner. Both report the same number of items over a month. One stops its clock at code merge and the other at customer acceptance. Report the two intervals by name. A ranking by delivery time is unsupported.

**Changed condition.** Both teams can now identify acceptance events. Match each event to the same kind of deliverable and a comparable start. Retain open items at the cutoff, cancellations, returns and differences in work mix. If only a subset can be compared, name that subset, the omitted population and the decision the comparison can inform. Missing timestamps stay unknown. When changes ship in batches, separate batch-holding wait from deployment time, do not add stage medians across different counting units, and split series where mandatory release gates changed. Give PMO the mapping and a worked record it can reproduce.

[Qualify the evidence](../patterns/OM.P04-qualify-the-evidence.md) · [Check for metric distortion](../models/OM.M05-records-acceptance-and-metric-distortion.md) · [Assess a practice change](software-product-organizations.md#OM.G14:product-operations)

<a id="OM.G09:identify-the-result"></a>
## Identify the software result and who can accept it

**Did this release reach its intended users?** Match the deployed version to the intended audience. Check who could use the promised behaviour and when. Tell the delivery lead which groups have confirmed access, what is still unknown and whether acceptance was recorded. Stop if that answers the question.

A successful deployment and a flag enabled for a pilot group justify different statements. If a pilot user has completed the intended step, report that observation for that user and version. Check other groups separately. Actual use, formal acceptance and a business effect each need their own evidence.

**When to continue**

Deployment, rollout or access records leave a gap that matters to the answer. Read [OM.P04](../patterns/OM.P04-qualify-the-evidence.md) to establish which claim each record supports.

**What the recipient gets**

A status note for the delivery lead with the version, audience and time each source covers, and the next access check.

For a project or initiative, establish the promised behaviour, intended users, required parts and applicable scope version. Then follow the links that matter for the decision. A work item coordinates a portion of work. A tracker record describes it. A build identifies a configuration. A deployment puts that configuration in an environment. Availability establishes who can actually use the behaviour under specified conditions. Acceptance applies the agreed criteria to a particular result. An expected business effect needs its own observation period and evidence.

When the roadmap, tracker and release record disagree, write down the disputed claim, the source identifier on each side, what the link means and the version or time it covers. The same release label can group several work items. One test run can support two deliveries. Count an execution once when measuring resource use, and evaluate its relevance separately for each delivery. For each claim, identify the record that can establish it. A release entry can establish which issues were linked to the version at that time. Reconcile those links with the intended scope. The deployment log supplies environment and build, and an enablement record can establish audience. An unknown mapping stays open. If a component, audience or scope changes, return the affected forecast or acceptance decision to its owner and retain the evidence whose conditions still hold. Do not assume that identically named fields across tools (`version`, `revision`, `live`, `released`, `approved`) refer to the same subject or event; check what each system's field actually identifies before combining records. For a reusable cross-system mapping rule, follow [OM.G17:when-to-use-fpf-tools](mcp-retrieval-and-fpf-reference.md#OM.G17:when-to-use-fpf-tools).

<a id="OM.G09:team-decision-rights"></a>
## How should teams divide the work and decide who can release a change?

“Every release waits for the manager.” Start with the most recent release. **What did the manager do that allowed the work to continue?** Ask the people involved and check the record for that version. The manager may have run the deployment, approved the release or arranged a cutover with another team. A tracker can show the same wait in all three cases.

If you are considering a change to organizational architecture, make the decision rights explicit. Who may decide to release? Who may carry out the deployment, and can they do so? What must another team do for the change to work? If the record says only “waiting,” keep the cause open. Ask for the action that ended the wait and the rule or technical condition that made it necessary.

In these three constructed cases, Delivery calculates the expected delivery date. Orders wants customers to see that date on their order details page. The rules in each case are illustrative.

**1. The team made the release decision. The assigned operator could not deploy.**

Orders has authority to release this change. The required checks passed and the team approved the release. The deployment system denied access to the assigned operator. The manager ran the deployment instead.

For a release still waiting, confirm the operator's entitlement for the target environment and request restoration through the approved process. If time is short, check whether another qualified, authorized operator is available. If this recurs, check how assignments and access are kept in sync. On the next eligible release, verify that the assigned operator can carry out the deployment. Closing an access request alone leaves that question open.

**2. The operator can deploy. The release rule requires the manager's approval.**

Orders changes only how it displays the date Delivery already supplies. The previous display can be restored. Checks passed, but the rule still requires approval for every release. For this release, obtain the manager's approval or use a substitute expressly authorized by the rule.

For future releases, ask what the manager checks and what evidence the team would need to make that judgment. If the same error keeps coming back from review, find where the team could catch it earlier. Keep mandatory reviews in place. If the team can make the judgment itself, send a proposal like this one to whoever may change the rule.

> Orders may decide to release a display-only change if the calculation, shared data formats and customer commitments are unchanged, all required checks pass and the team has verified how to restore the previous display. If any condition fails or is unknown, use the existing approval process. An unmet mandatory check still blocks release.

The proposal grants no authority until it is approved and takes effect. Use [Local Autonomy or Shared Oversight](../tradeoffs/local-autonomy-or-shared-oversight.md) to specify which decision would move and which obligations would remain.

**3. Both teams may release. Their service versions cannot run together during the change.**

Delivery is changing the date format in a shared schema. A compatibility check shows that the current Orders version cannot read the new format and the new Orders version cannot read the old one. The manager usually coordinates the two teams. Approval alone leaves either deployment order unsafe.

Hold this release until both teams have agreed and tested a safe transition. Specify who changes the schema and each service, how orders are protected during the switch, who may halt it and how service and data will be recovered if only one part changes.

For future releases, compare a coordinated cutover with a named coordinator and escalation conditions against a staged migration that temporarily supports both formats. Test the mixed versions before claiming the teams can release independently. Include the frequency and cost of joint releases and the work of supporting and retiring the old format. [FPF OCE.7](https://fpf.tools/OCE.7) develops this joint decision about the product and the organization.

**Record two decisions separately**

- For this release, record the outstanding action, who may decide and who can perform it, the remaining conditions and how to check the customer result. For the intended customer and order, verify that the displayed date agrees with Delivery's calculation. Check the agreed acceptance conditions with [OM.P11](../patterns/OM.P11-verify-acceptance-and-closure.md).
- For recurring work, record the proposed change or the reason to keep the rule, its scope, who may approve it and when to reconsider it. Compare waiting time, customer results and work shifted to other teams. If a specialist helps with the cutover, identify which commitment would move and who will support the service afterward. Check that the specialist is available for both demands.

One release can explain one wait. Before generalizing, use [OM.P17](../patterns/OM.P17-reconstruct-the-operating-arrangement.md) to trace comparable releases, including ones that went ahead without the manager. Conditions can coexist. Restoring access still leaves any required approval and compatibility checks in force.

The questions about repeated review and shared specialists draw on [Hannan, Müller and Robinson](../../bibliography.md#OM.G08:CIO-TAMEFLOW-2014). The release scenarios and proposed rule are AOM examples.

<a id="OM.G09:choose-what-to-track"></a>
## What should the team track, split or count?

Start with the decision and its recipient. A delivery manager looking up all issues tagged for a version can use a saved view. A release owner deciding whether an audience can use a change needs the release scope, the actual package and the evidence for that audience. If someone must coordinate an overall result as contributions change, name its boundary, who owns the next decision, what can change within the same item and how the recipient will accept it. An existing Version record can represent that work under the team's agreement. Use the [version grouping and release coordination example](../concepts/classify-work-for-a-decision.md#OM.G02:version-group-release-item-and-release-type).

When a team asks how small its tickets should be, find the next decision the current description leaves open. A separately tracked part can earn its place through an independently checkable result, a handoff, a dependency or a learning decision. A checklist may be enough for steps one person can already coordinate. Keep integration, outstanding questions and the original waiting time visible. Use the [boundary decision](../concepts/classify-work-for-a-decision.md#OM.G02:choose-work-item-boundaries) and [decomposition method](../concepts/classify-work-for-a-decision.md#OM.G02:decompose-work-for-the-next-decision) to work out what to keep together.

When the recipient asks for a number such as “releases delivered”, use [P04, Qualify the Evidence](../patterns/OM.P04-qualify-the-evidence.md). Read the full method and use it to name the subject, counted event, audience, interval and evidence for the number going into the report. If the audience or completion rule is undecided, show how the answer changes with the rule and give the report owner the decision to settle. For example, an installation log can establish a successful run while an access check is still needed to count that site as served.

For a progress report, say what travels through the chosen boundary and which entry and exit events count. Track a work item through coordination, an identified package through checks, and a usable release through availability to its audience. One release item may cover two candidate packages and three test runs. An audience availability claim requires its own observation. Read [flow units](../concepts/operations-concepts-and-distinctions.md#OM.G07:flow-unit-work-item-and-work-product) and [release candidates](../concepts/operations-concepts-and-distinctions.md#OM.G07:software-configuration-and-release-candidate) for identity and evidence. After a split, use the [forecasting and counting guidance](../concepts/classify-work-for-a-decision.md#OM.G02:forecast-and-count-after-decomposition) before carrying a historical service level expectation into the new population.

A report about one release can often be settled from its scope, package and audience records. If several teams will reuse a common delivery measure, establish when each team's event qualifies for that measure. A supplier's `Done` and a customer's `Accepted` may represent different events for the same delivery. Follow the [cross-system mapping route](mcp-retrieval-and-fpf-reference.md#OM.G17:when-to-use-fpf-tools) when the report owner needs a reusable rule. For a missing confirmation on this release, ask for the relevant receiving record.

<a id="OM.G09:sprint-scope"></a>
## Did we meet the sprint plan?

Match accepted items to the original plan and each agreed revision at the same cutoff. Check the Sprint Goal separately.

**Constructed example.** The team selected eight items, A–H. By Friday's review the recipient had accepted A–F and two urgent items, X and Y. G and H are still open. The delivery lead needs a progress report. Count each item once, using the same acceptance rule throughout.

| Evidence of replanning | What the lead can report on Friday |
| --- | --- |
| No revision recorded | Six of the original eight accepted (75%). Two urgent items also accepted. Which plan now governs G and H is open. |
| The team agreed to add X and Y and keep A–H | Eight of ten accepted (80%) under the expanded plan. G and H remain in scope. |
| The team agreed to replace G and H with X and Y | Eight of eight accepted (100%) under the revised plan. G and H left this sprint. Check who still needs them and when. |

All three reports retain 6/8 for the original selection. Call that share **commitment reliability** only if it measures a commitment under the team's rule. Replanning a forecast leaves any customer promise in force until the authorized parties change it. Suppose the Sprint Goal was to let a dispatcher reschedule a pickup. Check whether the dispatcher could do so by Friday. Even 100% of a revised list leaves that question open if H contained the only way to reschedule.

If the dashboard calls a ratio **focus factor**, ask for its numerator, denominator, unit and period. For example, 60 hours spent on planned work out of 80 available hours measures allocation (75%). The same percentage of accepted items above answers a different question. [Reconcile the forecast and promise](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md) if a delivery is at risk. [Account for displacement](../patterns/OM.P10-admit-an-expedite-and-account-for-displacement.md) if the urgent work changed another recipient's outlook. When a team explicitly uses Scrum and wants flow metrics or probabilistic sprint forecasts—or needs to choose a flow unit outside Scrum without assuming Product Backlog Items—use [Software Delivery & Service Telemetry](software-delivery-telemetry.md#OM.G18:flow-units-scrum-boundary-and-batching).

<a id="OM.G09:release-quality"></a>
## Do fewer bugs mean better quality?

Say up front that these defect counts alone cannot establish whether overall release quality changed. Name the measure that rose or fell. If asked “Did quality improve?”, avoid a bare yes or no, even in a headline. Compare the work covered and the observation periods.

**Constructed example.** The QA lead counts each confirmed defect once, against the change that introduced it. Both releases use the same rule for what counts as a shipped change. The count includes defects in those changes first found during testing or in the first 14 days of user access. Here **bug leakage** means the share of those defects first found after release.

| Release | Shipped changes | Defects found | Defects per change | First found after release |
| --- | ---: | ---: | ---: | ---: |
| Earlier | 12 | 24 | 24/12 = 2 | 6/24 = 25% |
| Later | 6 | 18 | 18/6 = 3 | 9/18 = 50% |

**Note to the QA lead.** We can’t tell from these counts whether overall release quality changed. Total confirmed defects fell from 24 to 18, while defects per change rose from 2 to 3. More defects were first found after release (6 to 9), and their share rose from 25% to 50%.

The share tells us when defects were found. It gives a typo and a blocked payment equal weight. It can also rise if testing finds fewer defects, even when the number first found after release stays the same. A falling share has the same limitation.

For a broader assessment, agree which user outcomes matter. Check, for example, how often users could complete a payment and how severe the failures were. Compare change size, risk, usage and detection effort. If several later defects affected the same user action, inspect whether a representative check would have caught them. A serious incident can require an immediate response under the existing rule.

**Change one condition.** If the later figures cover only two days of user access, label them provisional. Compare both releases through day two if records allow, or return at day 14. Keep the confirmed incidents visible. [Qualify the evidence](../patterns/OM.P04-qualify-the-evidence.md) and [interpret the signal](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md) before attributing a change to the team or process.

<a id="OM.G09:check-action-and-agreement"></a>
## What can start, and what has been agreed?

Before calling work blocked, identify the action or decision that depends on the outstanding condition and the point when it must be met. A condition for accepting a release may leave room for reversible preparation in parallel. Use the evidence already available, check that the preparation has its own inputs, permission and capacity, and name the work product someone can use. If the missing condition applies to the first step itself, that step waits. State what the team can prepare now under a named assumption, including a reversible change and its tests when feasible. Identify what must wait and which evidence the decision maker needs at that later point. Introduce a prerequisite only when the source or a real dependency makes it necessary.

**Constructed example.** A sketch shows a printable timetable alongside a stop map. The customer’s pilot lead will decide whether the two must be accepted together. While that question is open, a designer with time and access to the approved sample timetable can use it to produce a PDF proof for the lead. A trial on the station printer has a different start condition. If the printer is reserved for ticketing, the trial waits for an available slot.

In team decisions and customer updates, keep a proposed relationship conditional until there is evidence that the person authorised to settle it has done so. Here, “As agreed, the pilot will include both” would turn a sketch into a promise. Give the pilot lead the proof and ask, “Would you accept the timetable on its own for the pilot, or do you need to review it with the map?” Read the proposed customer message on its own. Even a question can imply a choice the customer has yet to make. Leave each live option open in the actual wording. If the lead has already confirmed joint acceptance in the pilot brief, cite that decision and say directly that both items are required for pilot acceptance.

Carry the open decision into the work product and its completion criteria. If two rules can apply in the same situation, a separate example for each rule leaves the overlap unresolved. Ask the authorised person what happens to the existing behaviour when the proposed rule applies: is it kept as well, replaced, or governed by a different condition? Record the answer and its source against that shared situation. Until settled, mark that row open in both the acceptance record and the message to the recipient. Ask only about relationships that could change this decision.

<a id="OM.G09:portfolio-dependencies"></a>
### Which dependency gates development, and which gates delivery?

**What can we build before the dependency is ready?** List what can start now, what must wait and what the recipient must verify before delivery. If those checks settle the start decision, stop here.

**When to continue**

The team still needs to choose how to test whether work can start. Use [OM.P16](../patterns/OM.P16-select-a-method-and-prepare-the-next-step.md) to prepare the next step.

**What the recipient gets**

A note for the team naming the next test, who needs its result and which work stays on hold.

**Constructed example.** Two proposed features use the same partner API. If its contract is still undecided, hold the implementation that depends on it. Once the contract is agreed and a compatible test double is available, the teams can build and test their integrations in parallel with partner activation, subject to capacity. Before accepting either feature for customers, verify the real service, access for the intended audience and the agreed behaviour. Put each dependency against the action it actually gates. [Standing on Bits, pp. 54–56](../../bibliography.md#OM.G08:bits-dependencies)

<a id="OM.G09:portfolio-capacity-and-value"></a>
## How much specialist time do these features need, and what would each deliver?

**Constructed example.** Two proposed features share a partner API. Over the period under review, the shared component takes six specialist-hours. The integrations take another two and three hours respectively. Both features together need **11 specialist-hours**. Count the shared build once when comparing the pair with other uses of the specialist’s time. For the paid feature, identify the sale it enables, its contribution after truly variable costs and when cash is due. Count a shared sale once. If the other feature aims to reduce failed sign-ups, name who will observe that change and over what period. An exploration can buy a go/no-go decision within a spending limit. An incident fix can avoid an estimated loss under a stated scenario. Keep each of those results visible in the comparison. [Standing on Bits, pp. 54–56](../../bibliography.md#OM.G08:bits-dependencies)

<a id="OM.G09:handoff-within-scope"></a>
## When can this request go to the team?

A request can describe several workflows to explain where one change belongs. Start with the behaviour requested, who will use it, and what the receiving team needs to do next. Ask for a concrete example if the team still lacks an in-scope fact. For each other question, ask yourself: if it stays unanswered, what exactly can the recipient no longer do on this request, and what evidence establishes that dependency? A mention of a neighbouring workflow establishes context. It does not assign the team work on it.

A requester may name a tool when describing the problem. Record it as their proposal unless the request establishes a binding design constraint. In the question to the requester, ask what the person needs to notice, decide or do in one real episode. In the example handed to the team, state what that person should be able to do and how they would recognise success. Check both texts by substituting a different feasible tool: could the recipient still confirm the same outcome? If so, keep the suggested tool out of the required steps and acceptance criteria. When a tool really is mandatory, identify the requirement and its source and carry it forward.

Once the recipient can act on the agreed scope, hand over the example and the evidence they need. Leave adjacent questions out of the handoff criteria. If a follow-up is useful, label it optional and keep it separate in both the message to the requester and the team's work product. There is no need to obtain a decision to exclude work the requester never included. If someone later requests a wider change, capture who authorised it and revisit the affected decision.

**Constructed example.** A station asks for larger departure times on its printed timetable and mentions that travellers also consult a stop map. Once the station lead has identified the hard-to-read line and the reading distance, the designer can take the example and prepare a proof. Asking the lead whether the map should also be redesigned would add a decision the designer does not need. The answer changes if a signed print specification requires a shared type size on the timetable and map. In that case the print owner must provide the map's minimum type size before the designer can select the final size. The designer can still measure the available space while waiting.

<a id="OM.G09:incident-priority"></a>
## Should we pause planned work for an incident or an operating signal?

Follow any mandatory incident response now. A warning alone may leave the impact unclear. For choices still open, check who needs help, by when, whether a safe workaround will do and which promise is at risk if someone switches tasks.

If a response plan or service agreement requires immediate action, start it or alert the designated responder without waiting for an estimate or a priority meeting. If you cannot establish which rule applies, ask the on-call lead now. An incident label alone tells you neither its severity nor how many users need help.

**When to check the signal**

A signal has arrived and it is unclear what happened or whether it calls for intervention. Use [OM.P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md) to check its meaning while any required response proceeds.

**What the responder gets**

A note for the responder with the observed event, affected users, what remains uncertain and the next check that could change the response. If no intervention is due, keep the current plan and state when to check again.

**When to continue**

The response rules leave a choice between a workaround and diverting someone from planned work. Use [OM.P12](../patterns/OM.P12-compare-service-and-fallback-options.md) to compare both options through the next service deadline. Check that the workaround is permitted, that someone can deliver it in time and that the recipient can use the result. Estimate which promised work would move if the same specialist handles recovery. If the required response already settles staffing, report the effect on planned work and stop.

**What the recipient gets**

A recommendation for the incident lead and the owner of the affected work, with the help due now, the commitment at risk, who can agree to a change and when to reconsider. Include the next check if impact or recovery time is unknown. For example, bring the decision back immediately if the workaround cannot meet the next deadline.

For future on-call cover, [check the capacity to reserve](#OM.G09:buffers). If repeated complaints raise a separate decision about postponing a feature, [compare the product options](software-product-organizations.md#OM.G14:product-investment).

<a id="OM.G09:buffers"></a>
## Which protection does this release or service need?

**How much capacity should we reserve for incidents?** A monthly total cannot justify booking a percentage of next week. Test the proposed share against the response owed, overlapping calls and qualified cover by window. Until then, leave the amount open.

**When to continue**

Recovery and planned work may need the same qualified capacity. Use [OM.P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md) to compare feasible arrangements.

**What the recipient gets**

A proposal for the service owner showing cover by window, the workload it can absorb, work displaced and when to revise the reserve.

Record any proposed percentage as a scenario for comparison. Before allocating hours, replay recent calls against next week’s rota. For each call, mark the arrival, the response deadline, the time and skills needed, and who could respond if the first engineer were busy. A quiet week can still contain two calls in the same hour. Keep the current cover in place while the service owner checks any gaps.

A release date, a ready backlog and an on-call rota do not describe the same provision. Start with the result at risk: an accepted release for a specified audience, a constrained verification window, or restoration of a client's service. Identify the buffer even when the team has only an informal habit of preparing early or keeping a qualified colleague available. Use [P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md#OM.P08:choose-buffer-protection) for the shared method and its operating rule.

| Protection | Software application | Decision it supports |
|---|---|---|
| **Time margin; CCPM/MOVE buffer when managed under that arrangement** | Margin between planned completion of the required release work and the agreed availability or acceptance event. The remaining route includes verification, deployment and any receiving window. | Whether current progress and margin leave a feasible recovery before the promised event, or require an authorised change of scope or promise. A gap on a calendar alone does not establish a CCPM/MOVE control policy. |
| **Prepared-work buffer; DBR when protecting the identified constraint** | Current builds, test inputs, access and instructions sufficient for the next useful operation at a constrained test facility or specialist. An investigation can be ready for diagnosis before its solution is known. | Whether useful eligible work will reach the constrained window in time, and which preparation must finish next. A queue of tickets missing necessary inputs is not this buffer. Likewise, reusing cached check results for an unchanged build shortens repeat verification (OM.M10) without feeding the constraint during an arrival pause, and isolated workspaces or branches reduce interference rather than holding a prepared-work buffer. |
| **Qualified capacity reserve** | A developer, operations specialist, reviewer or test environment available in the required window for correction or recovery, with access and necessary support. | Whether the response can actually be performed alongside continuing service and other promises. The same specialist-hour cannot independently cover several simultaneous incidents or releases. |

The capacity reserve may protect planned delivery from interruptions or protect incident response itself. State which. TameFlow's narrower **protective capacity** concerns additional capacity on nonconstraints that can recover disturbances and keep the constraint supplied. Its **excess capacity** is what remains beyond productive and protective needs; an idle interval alone does not establish excess. A named contractor or a rota entry supplies no reserve unless the person is qualified, reachable and available soon enough, with any displaced obligation accounted for.

**Constructed release check.** A candidate is planned to be ready at noon for a 15:00 acceptance window. A fault found at noon needs two developer-hours and one verification hour, sequentially. With both resources available from the required starts, the work fills the entire three-hour margin and leaves no further protection. If the qualified developer can start only at 14:00, correction ends at 16:00 and verification at 17:00. The calendar still showed three hours of margin at noon; the usable recovery capacity did not support the promise. Conversely, reserving the developer does not help if the required test environment is unavailable until the next day. These are deterministic checks under supplied assumptions, not completion probabilities.

For an infrastructure incident, distinguish the time allowed by the service agreement, the qualified response capacity and preparation for the next diagnostic operation. The whole SLA allowance is not automatically a spare time buffer. Keep the client's original waiting origin and service deadline. Readiness checks should support an authorised protective response; do not hold an urgent restoration behind a complete solution specification. Ask for the evidence, access and safe scope that the next operation actually needs.

If protection regularly runs out, inspect the delayed operations: missing input, approval or access; correction and retesting; unavailable shared specialists; failed mobilisation; or changed demand. More ready tickets may increase waiting without helping the release. A longer date may leave the same unavailable specialist. Compare preparation, reduced rework, a qualified reserve, a different sequence and an agreed service change by their effect on accepted releases and continuing service, retaining original promises in the evidence.

<a id="OM.G09:two-level-release"></a>
### When can the next item or the next package enter?

In a two-level Drum–Buffer–Rope (DBR) arrangement, specify the smallest package that will deliver a named outcome to its recipient. Tendon calls this a *Minimal Outcome-Value Effort* (MOVE). Identify the front package in the queue before the constrained team and the items from that package the team still has to take. Two events can occur at different places and times.

| Observed event | Release decision |
| --- | --- |
| The constrained operation takes an eligible item from waiting into processing. | Apply the [item replenishment rule in P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md#OM.P08:choose-buffer-protection). Check the eligible supply left against its target. If it falls below target and the start conditions hold, release the next prepared item from the front package into the team's process. Record its later arrival at the constrained operation separately. |
| The constrained team takes **its last outstanding item from the front package into the team's process**. | The front package leaves the queue before that team. Move the queued packages forward. The vacant slot at the back signals that the portfolio may admit the next prepared package into the overall flow. Check its inputs, system work-in-process limit and available capacity before recording an actual admission. |

Suppose team B has four items in the front package and another team still owes a deployment. A pull at B's constrained verification step leaves the supply below target. B admits its third item at the team entrance. The package stays at the front. When B admits its fourth item after a later pull, one package slot opens even though B still has work in process and deployment is outstanding. If the next package lacks access, hold it at the entrance. A repeated notification or the later completion of B's fourth item frees no second slot. The recipient's acceptance and the remaining time margin belong to the delivery promise. [Standing on Bits, pp. 17, 34–36, 38](../../bibliography.md#OM.G08:bits-release)

<a id="OM.G09:help-or-replan"></a>
### Who needs help today, and when should the portfolio change pace?

Name the recipient's result and due date. Look back at comparable completed passages to find where items spent time, including waiting. Look ahead at each team's share of the selected packages. Some of those items may still be upstream. Estimate clearance as **assigned volume / observed throughput** in consistent units. For example, B has 12 comparable items at 3 per week (4 weeks), and C has 10 at 5 per week (2 weeks). The counts include any work already ahead, the stated capacity remains available, and no extra work arrives or competes for it. At zero throughput the ratio gives no finite clearance time. For a delivery promise, also check readiness, dependencies, variability and acceptance. [Standing on Bits, pp. 25, 27, 29–31, including the correction on p. 30](../../bibliography.md#OM.G08:bits-constraint)

For work in progress, follow **the same package and team** across successive readings. Suppose B advances from 40% to 70% of its package scope while its share of delivery margin consumed rises from 65% to 68%. C advances from 40% to 45% while its margin use rises from 50% to 80%. Investigate C first. If C is waiting for one customer's test data, help obtain them and check whether C resumes.

If C can now sustain only 2 items per week, its ten items would take 5 weeks, longer than B's four. Before moving the pacing point, trace late handoffs to the recipient, check whether the change persists and whether relieving C would improve the result. If those checks support C as the new constraint, reconsider where to replenish eligible work and sequence the remaining packages against C's capacity and existing commitments. [Constraint diagnosis in P06](../patterns/OM.P06-discriminate-the-operating-constraint.md#OM.P06:procedure) · [Standing on Bits, pp. 44–46, 48](../../bibliography.md#OM.G08:bits-constraint)

<a id="OM.G09:critical-chain-software"></a>
### Which package comes first when software feeds a critical-chain project?

When software feeds a shared project milestone, use the agreed Critical Chain Project Management (CCPM) plan to order the software packages. The team releases individual items when their inputs, capacity and pull conditions permit. For a Friday test on a physical stand, identify the compatible build, the person who can verify it, and the latest handover the test team can use. A higher-margin feature later in the queue may use a genuinely spare slot. Moving it ahead on the same reviewer requires checking what happens to the test.

If the reviewer can deliver the build only after the stand window, give the [project owner](../concepts/operations-concepts-and-distinctions.md#OM.G07:operating-roles-and-work) the earliest feasible handover time. The task owner for the build checks what remains to be done and who can perform it. Compare securing review capacity, agreeing a smaller testable scope and booking another stand window. The person authorised to change the joint commitment confirms any change with the affected teams. Once the window or scope changes, update the package order and test the individual starts again. [Portfolio commitments in P21](../patterns/OM.P21-reconcile-portfolio-starts-buffers-and-operating-commitments.md) · [Standing on Bits, pp. 49–50](../../bibliography.md#OM.G08:bits-critical-chain)

<a id="OM.G09:choose-the-method"></a>
## Choose the method by the decision due now

Read the selected material in full. Several rows may describe the same ticket. Choose the one whose result someone needs next, and carry any established evidence forward.

If the unresolved choice concerns the request's grounds, next action, receiving responsibility, completion evidence or waiting disposition, compare the [five compact routes in G04](compose-patterns-through-receiving-results.md#OM.G04:diagnostic-routes). Through MCP, request `get_table_of_contents(publication="AOM.Library", route="OM.G04", expected_snapshot=<current snapshot>)`, then inspect the relevant returned route. Use its decisive condition to choose the contribution needed now. Reuse an adequate agreement, accepted queue or completed check; a status or empty field alone cannot select the remedy. Continue directly when a sufficient result or known procedure settles the question. The decisions below remain available for the wider software operating scope.

| What the manager needs to decide | What to check and what to return |
| --- | --- |
| **[What problem are we solving, and what can start?](compose-patterns-through-receiving-results.md#OM.G04:request-purpose)** | When the receiving decision or intended behaviour is unclear, use [P02](../patterns/OM.P02-ground-and-qualify-a-work-request.md) to obtain the clarification that changes the work. With the purpose established, [P16](../patterns/OM.P16-select-a-method-and-prepare-the-next-step.md) prepares a method, inputs, next action, work product and recipient. Use [P07](../patterns/OM.P07-prepare-and-admit-work-proportionately.md) if permission and readiness to start remain open. |
| **[What should the team track, split or count?](#OM.G09:choose-what-to-track)** | Distinguish a version grouping, a coordinated release work item, a software configuration or release candidate and a counted delivery event. Use [G02](../concepts/classify-work-for-a-decision.md#OM.G02:version-group-release-item-and-release-type) for boundaries and splitting, [G07](../concepts/operations-concepts-and-distinctions.md#OM.G07:software-configuration-and-release-candidate) for flow units and release candidates, and [P04](../patterns/OM.P04-qualify-the-evidence.md) for delivery counts. |
| **[Can we promise this release or admit another project?](compose-patterns-through-receiving-results.md#OM.G04:delivery-promise)** | Identify remaining work, the shared reviewer or environment, protected support time and the actual calendar. Distinguish selection for the plan, admission to a staffed slot and observed start. [P08](../patterns/OM.P08-protect-shared-capacity-and-control-release.md) compares feasible sequences and identifies what a new start would displace. [P09](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md) returns a forecast with its scope and assumptions to the person who can make or revise the promise. Use [P21](../patterns/OM.P21-reconcile-portfolio-starts-buffers-and-operating-commitments.md) when several initiatives draw on the same service or recovery provision. |
| **What is delaying delivery?** | Reconstruct one request through its actual operations and waiting periods. [P06](../patterns/OM.P06-discriminate-the-operating-constraint.md) tests competing explanations. If the clue is a chart or status count, use [P04](../patterns/OM.P04-qualify-the-evidence.md) to check the unit, entry and exit events, and clock before using it to change staffing or admission. Compare an open item's age with [time from the same start to the current checkpoint](../concepts/read-flow-charts-and-test-the-explanation.md#OM.G03:age-at-checkpoints). If a blocker went beyond the team, [trace the decision back to resumed work](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md#OM.P15:escalation-return). |
| **Why does a displayed count move in the wrong direction?** | Use the [counter check](#OM.G09:check-counter-meaning) to compare the named quantity and the work remaining against the same events. Include the distinguishing step in the investigation prepared with [P16](../patterns/OM.P16-select-a-method-and-prepare-the-next-step.md). |
| **[Did the work reach its next owner?](compose-patterns-through-receiving-results.md#OM.G04:approval-wait)** | With [P15](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md), trace sending, receipt, the rule assigning responsibility and the next required operation. A staffed queue may already own the continuation. If it is unclaimed, identify the actual receiving route and retain the original waiting time. |
| **[Where did engineering time go?](compose-patterns-through-receiving-results.md#OM.G04:unaccounted-work)** | With [P14](../patterns/OM.P14-discover-and-account-for-invisible-work.md), trace tooling, environment repair, support or review to the work it enabled. Reconcile time already charged elsewhere. If an investment competes with today's service, [T01](../tradeoffs/deliver-now-or-invest-in-future-capability.md) compares present protection, transition cost and the conditions under which the capability can free usable time. |
| **Can QA evidence support this release?** | Identify the build or candidate, affected interfaces, environment, tested criteria and intended audience. [M10](../models/OM.M10-configuration-churn-and-revalidation-loops.md) explains how a changed dependency can invalidate a previous check. Reuse the checks that still apply and hand the specific uncovered condition to its existing recipient. |
| **How should we respond to a production signal?** | Establish the affected users, episode and service obligation. Use the agreed protection procedure within the responder’s authority. Confirm restoration for the affected users. If rollback is proposed, ask the engineering owner which code, stored data and external effects the procedure can actually restore. [P12](../patterns/OM.P12-compare-service-and-fallback-options.md) compares fallback coverage and recovery conditions. [P20](../patterns/OM.P20-interpret-operating-signals-and-choose-a-response.md) tests what the signal supports and what observation would justify further change. Account for displaced delivery work if response consumes shared capacity. |

<a id="OM.G09:check-counter-meaning"></a>
## Which quantity is the counter showing?

When a counter labelled “Accepted” starts at the plan and falls as work is processed, test whether it shows the number of items remaining. The label tells the user what the screen claims to show. Check the agreed definition or acceptance example to establish what the counter should count. If that definition is missing, keep both meanings open. The direction of the counter alone cannot establish which events it counted. Give QA two predictions to compare with the actual display, alongside the source events for one identified batch on one build. Take the first reading before any event, then record each known outcome, including a rejection. If the report involves two displayed counts, such as “Accepted” and “Rejected”, ask QA to record both actual readings before the first event and after every event, even when one count stays unchanged. Put these two observed columns next to the predictions and source event IDs in the engineer's copy. The previous row supplies the before reading for the next event.

**Constructed example.** An import has four files. Each file gets one final outcome; a rejected file finishes processing. These are expected values for the same events. QA fills in the actual display readings during the run.

| Event | Accepted so far | Rejected so far | Remaining to process | Plan minus accepted |
| --- | ---: | ---: | ---: | ---: |
| Before the first file | 0 | 0 | 4 | 4 |
| Accept file A | 1 | 0 | 3 | 3 |
| Reject file B | 1 | 1 | 2 | 3 |
| Accept file C | 2 | 1 | 1 | 2 |

Write down which meaning of “remaining” the process uses. A rejection that can return for another attempt may still be outstanding. Use the actual rule for retries and count unique items at the same cutoff. Keep observations from different batches separate. A final total or a pair of screen values cannot establish the outcomes of individual items.

At the first discrepancy, follow that item from the known action to the recorded event, the stored aggregate, the named field in the service response and the displayed value. Do this even when the screen exactly matches the remaining count: an incorrect aggregate can produce the same number. If the event is missing, duplicated or misclassified, give the event owner that first incorrect transition. If the events are right but the aggregate or service field is already wrong, give the owner of the summary the last correct and first incorrect values. If the service sends the correct counts but the screen displays the remaining field as accepted, give the interface owner the field names, values and labels for that step.

**If the defect does not reproduce**, give QA two actions in the handoff. First, keep the conditions and results of the control run: build, environment, test batch, sequence of events, and expected and observed values at each step. Second, ask the person who reported the defect for comparable evidence from the original affected batch. For a shipment, request its identifier, the terminal build or time of receipt, and the source events and counter readings around the reported discrepancy. If the reporter has only a shipment ID and a time, the engineer can use them to locate the relevant records. Give the engineer the control trace and the request for the original evidence together. Record that the original discrepancy remains unexplained. The person authorised under the team’s policy decides the issue status.

Once a discrepancy has been located and corrected, verify the intended quantity before, during and after processing on the candidate build.

<a id="OM.G09:use-the-evidence-and-stop"></a>
## Use the evidence and stop when the recipient can act

**Constructed example.** A delivery manager is asked whether a new data export is available to all customers. The acceptance record identifies a tested build, and the deployment log places that build in production. The rollout record enables the feature only for pilot accounts. The manager can report the accepted build and identify the audience with access. General availability remains open. Send the rollout owner the audience condition and the existing deployment evidence. If the promise covered only the pilot, the same evidence can support closure once the pilot acceptance criteria are met. A claim that the export reduced support effort still needs evidence from use.

For a report of a failed export, the next useful product may be smaller still. Use P16 to prepare a bounded investigation. Give the engineer one affected episode, the relevant build and the observation that would distinguish an access restriction from a processing failure. If that evidence already sits in an owned investigation, use it there. The manager's answer should make clear what is established, who can act now and which change would require revisiting the decision.

<a id="OM.G09:attribution"></a>
## Attribution and source scope

Anna Lubenchenko authored this English application guide. Its treatment of scope, cross-tool evidence and acceptance draws on her Software Operations profile. The buffer section applies the shared AOM method and Steve Tendon's *The Book of TameFlow* (17 January 2022), chs. 11 and 13–14, preserving the distinctions between prepared input, deadline margin and qualified capacity. The source entries are `source:SOURCE-SOFTWARE-OPERATIONS-PROFILE` and `source:TENDON-TAMEFLOW-2022` in [OM.G08](../../bibliography.md). Each linked AOM material identifies its own methodological sources. The timetable, release, import and export examples are constructed. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The two release decisions, the three views of a constraint, software package dependencies and critical-chain coordination draw on Steve Tendon's [Standing on Bits, first edition](../../bibliography.md#OM.G08:TENDON-STANDING-ON-BITS-2022). The package, team, API and test-stand examples use constructed inputs.
