---
id: OM.G02
kind: guide
title: Classify Work for a Decision
version: 0.3.7
language: en
updated: 2026-12-19
author: Anna Lubenchenko
license: CC-BY-4.0
license_url: https://creativecommons.org/licenses/by/4.0/
editorial_status: published
distribution: public
topics:
  - work-requests
  - flow-capacity
intended_use: Choose a classification and work-item boundaries that support a specific decision about scope, routing, resources, release or forecasting.
applicability:
  - A mixed intake needs a usable classification.
  - Someone needs to coordinate a shared result, identify a useful next part or interpret a change in completion counts.
  - New tracker fields are proposed without a defined receiving decision.
source_refs:
  - id: AOM-OPERATING-GUIDES
    description: The guide distinguishes origins of unplanned work according to the decision at hand.
  - id: FPF-OPS-WORK-UNITS-9d38fbf
    description: OPS.3 and OPS.Reference section 4 distinguish the work unit, the product, the event and its record.
  - id: ATLASSIAN-JIRA-VERSIONS-2026-11-30
    description: Official Jira Cloud documentation describes Version records and Fix versions associations. The release work-item convention is an authored application.
  - id: AOM-WORK-ITEM-BOUNDARIES-2026-12-01
    description: Authored principles for choosing a whole or part for a decision, preserving the remaining scope and checking what a change in detail permits one to forecast or count.
relations:
  - type: explains
    target: OM.P17
    note: Separate classes only where routing, provision or receiving conditions affect the model.
  - type: explains
    target: OM.P16
    note: The intended decision selects a useful distinction and its evidence.
  - type: continues_with
    target: OM.P13
    note: Test the effect of using a proposed classification before making it routine.
    condition: "A proposed work distinction is meant to change a route, allocation, forecast or other operating decision, and its practical effect is still uncertain."
    result: "The proposed distinction, the decision it is intended to change, and the recipient result and current comparison that would reveal a useful effect."
    reuse_or_stop: "Use comparable evidence already available. Test only a distinction whose effect could change what the decision maker keeps, simplifies or stops."
  - type: continues_with
    target: OM.P15
    note: Reconcile accepted receiving responsibility and later waiting before comparing handoff delays across teams.
    condition: "A proposed classification is evaluated against cross-team handoff delays, and differing status labels or records leave accepted receiving responsibility separate from when work starts."
    result: "The proposed classes, the cross-team transfer boundary under review, and the events or status records available on the sending and receiving sides."
    reuse_or_stop: "Stop when transfer rules already separate accepted responsibility from later waiting before start; do not open handoff reconciliation for a local classification question."
---

# Classify Work for a Decision

A classification is useful when distinguishing its classes changes a decision or the grounds for it. Start with that decision and an actual mixed set of requests. Do not begin by making every available attribute mandatory.

| Decision | Distinction that may matter | What the label alone does not establish |
|---|---|---|
| Choose a route | Incident response, standard service, unfamiliar investigation or planned change | Readiness, priority or permission to act |
| Allocate provision | Required capability, access, shared equipment and need for joint work | Availability in the relevant interval |
| Reconsider order | Consequence of delay, applicable commitment and protective response rule | Urgency merely because the requester is senior |
| Forecast a result | Comparable work family, receiving completion event, calendar and relevant conditions | A deadline from an arbitrary size label |
| Explain a changing backlog | Stable case identity and comparable entry/exit rules | The effort or completion date of each remaining case |

Select the smallest set of distinctions that supports the question. Test it on real examples: does it route a case differently for a stated reason, identify missing provision or prevent a misleading forecast? If two cases require different actions but receive the same label, refine the consequential distinction. If extra labels never change the use, consider omitting them and their maintenance burden.

When the question is whether to keep a classification practice, use [OM.P13, Test a Practice Change and Decide What to Keep](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md). For each proposed distinction, name the decision it should change and compare it with handling comparable cases under the current rule. Check the recipient's usable result alongside any earlier handoff and count the effort of maintaining the distinction. When teams use different status names or handoff timestamps do not separate accepted receiving responsibility from later waiting before work starts, reconcile that boundary first with [OM.P15, Reconcile Handoffs and Recover Orphaned Work](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md). Keep a distinction when it improves the decision and supports the intended result within the agreed burden. Simplify when the same decisions and results hold without a field. Stop the trial when the added work or lost protection makes continued use unsuitable. If the cases or observation window cannot support the judgment, state which choice remains open.

Keep the original request linked to its internal work items. A request may need several routes and an eventual join. A split may create new work items. Preserve the request's original waiting time and count accepted results under the recipient's completion rule. A parent case, an implementation task and a work product have different counting rules.

<a id="OM.G02:choose-work-item-boundaries"></a>
## Choose work-item boundaries

Identify who needs the information and what they will decide with it. Consider a constructed example. A maintainer wants to find changes touching a map component. A filter over existing items answers that question. A product owner deciding which work to keep so that trail crews can use maps offline needs to track the entire capability, even when its list of tasks changes.

First check whether an existing work item and its links already account for that result. Give the whole its own identity if the decision requires separate coordination of its scope, resources or result. Identify the recipient, what they need to be able to do, who will keep the account current, and which changes can continue under the same item. In the map example, those boundaries might include downloading a regional map and opening it in the field. If a new map format is required, it can change the work while the crew's required result stays the same. A proposal to add live tracking calls for a separate scope decision.

For each linked item, say whether its work belongs to the whole, contributes to the result, or supplies something the team needs from outside. Include the work of integrating, checking and handing over the combined result. Show what is already represented by separate items, what is known but still undivided and what remains to be learned. Coordinating the entire offline capability and arranging a field trial have different scopes. If someone needs to manage the trial separately, that unit covers the trial work.

<a id="OM.G02:decompose-work-for-the-next-decision"></a>
## Decompose work for the next decision

Give a part its own work item when it has a bounded result or question and separate attention will change what someone can do next. Identify who will use the result, the inputs, skills and dependencies that matter, and how the recipient can check it. “Larger” and “smaller” describe relative scope. Establish effort, duration, difficulty and staffing separately. Even a small part can involve several people and checks. A familiar sequence performed by one person can stay in the item's checklist if nobody needs to coordinate those actions separately.

In the trail-map example, an engineer can prepare one region for offline use and a field tester can check whether a downloaded map opens after the device restarts without a signal. Separate the trial if its evidence will determine the next design choice. The tester can return observations and identify conditions still untested. The owner can use that finding to commission another trial without promising that the design will work. Publishing all regions, checking their compatibility and handing the result to the crews remain visible in the overall scope. If two changes use the same test dataset, track its preparation once and link both uses.

Keep the parent when it still answers a question about the whole. If two successor items replace it, record when that happened, the work already done, and which remainder each successor carries. In either case retain the original request, waiting time, costs and commitments. An actual change to the promised result needs its own decision. Stop adding items when another division would add maintenance, handoffs or switching without clarifying a decision, a transfer or a forecast.

<a id="OM.G02:forecast-and-count-after-decomposition"></a>
## Forecast and count after decomposition

Dividing the work can reveal a test that must precede integration or an unknown that a trial can resolve. That new information can support a forecast for the next part while later work remains provisional. To forecast when the whole result will be available, account for the order of the parts, access to shared people or equipment, waiting, integration and possible returns. Two tests that each occupy the same device for six hours require twelve device-hours in total. Their finish date also depends on the device's available windows and when each build arrives. [Reconcile scope, forecast and promise](../patterns/OM.P09-reconcile-scope-forecast-and-promise.md).

Check the complete result against its own receiving conditions. Four closed tasks out of five tell the owner how many tasks closed. The remaining task could be the first check of whether the parts work together, and it could consume more effort than the other four combined. For throughput, compare the same population, unit, entry and exit events across periods. If the team starts counting checks that used to be steps within one item, establish which historical data still support a service level expectation for an item of the newly defined kind. Forecast the whole release against its own scope and completion event. Count the shared device demand once and count the crew's delivery when the crew's receiving condition is met. [Qualify the evidence](../patterns/OM.P04-qualify-the-evidence.md).

<a id="OM.G02:version-group-release-item-and-release-type"></a>
## Version group, release item and Release type

In Jira Cloud the Releases feature manages Version records. An issue can name several versions in its **Fix versions** field. Before using the version page to decide what is ready, establish which of the following the team means by “release.” [Atlassian's version documentation](https://support.atlassian.com/jira-software-cloud/docs/enable-releases-and-versions/).

| What the team needs | What to identify | What to do with it |
|---|---|---|
| A list for a specified version | Each issue that meets the association criterion at the chosen time | Retrieve the list and check it against the work the release requires. Different version lists can overlap. |
| One work item to coordinate a release | The work of preparing and releasing a particular version for a named audience, its scope, responsibility, continuation rule and completion condition | Link the work that contributes to this result. The native Version record can represent the work item if the team adopts that convention and maintains the agreed information there or through links. |
| A local work-item type called **Release** | The criterion for classifying release work items, such as the items for preparing versions 8 and 9 | Apply the type to those units. A Story, Bug or Task associated with either version retains its own type. |

For example, one capability can arrive in several releases, and one release can carry changes for several initiatives. Use explicit links for contributions, dependencies and commitments. For a report that needs a delivery count, read and apply [P04, Qualify the Evidence](../patterns/OM.P04-qualify-the-evidence.md) to establish the counted event and audience. A version query identifies associated issues. Reconcile mirrored records before counting distinct work items. Class membership alone leaves open whether each linked item is part of the release scope or a dependency. A manifest supplies component versions. A package and evidence from its checks and availability support the release decision. An issue linked to two versions contributes one item to the combined population and incurs its actual work cost once. [Flow units](operations-concepts-and-distinctions.md#OM.G07:flow-unit-work-item-and-work-product) and [release candidates](operations-concepts-and-distinctions.md#OM.G07:software-configuration-and-release-candidate).

<a id="OM.G02:distinguish-why-work-was-outside-the-plan"></a>
## Distinguish why work was outside the plan

Use an origin distinction when it changes the next operating decision. A common label such as “unplanned” can combine necessary work omitted from the selected representation, genuinely new demand and a newly discovered condition within accepted work. Those cases need not have the same remedy.

| Relevant origin | What to establish | Possible receiving decision |
|---|---|---|
| Necessary supporting work was absent from the representation | Whether it was already required and known, and whether its effort was already included elsewhere | Repair scope, preparation or resource accounting without counting it twice |
| New external demand arrived | The request and arrival event, actual necessity and service rule, current commitments and permission | Admit, defer, decline or reconsider competing work under the applicable authority |
| New knowledge or a material condition arose within accepted work | What changed, when it became knowable, the affected remaining work and receiving result | Revise the method, remaining scope, provision or promise through its decision maker |

These are useful origins, not a mandatory mutually exclusive taxonomy. A late-recorded external request can also have been missing from a particular plan. Keep the dimensions separate when both matter: what was known at planning, why work is necessary now, whether an applicable rule makes it urgent, whether it has started, where its load is already counted and which commitment is affected. “Unplanned” alone grants no permission to start and does not establish that the work was unforeseeable or cannot be stopped.

For a small decision, a few evidenced episodes and their consequences can suffice. If choosing an allowance or forecasting a period requires frequency and demand, preserve the population, interval, denominator, unknowns and overlapping contributions. Do not start from a universal contingency percentage. [OM.P14](../patterns/OM.P14-discover-and-account-for-invisible-work.md) can recover omitted work; [OM.P02](../patterns/OM.P02-ground-and-qualify-a-work-request.md) can reconsider its current grounds.

<a id="OM.G02:constructed-examples"></a>
## Constructed examples

Over a stated interval, twelve cases enter and four leave the same open-case boundary, with no other additions, removals, splits or merges. The open count rises by eight. Their internal complexity need not be equal for that inventory statement. The count does not establish resource shortage, a waiting-time forecast or which case should start next.

For a particular request, “change” may still be too broad: one variant can be completed by any authorized operator, while another needs two specialists together. Add that distinction for allocation. If the specialists can later perform the second variant independently under a qualified method, revise the provision assumption; do not retain the pair requirement because it was once written in a template.

An old unresolved request needs a disposition consistent with its current need and commitments. Age can trigger review; age alone does not authorize cancellation. Likewise, no universal one-to-three-day task size or utilization threshold follows from this guide. Choose work boundaries from useful receiving results, dependencies, feedback and coordination cost.

The same ten hours outside an initial plan can have different continuations. A required review omitted from the view calls for a scope/accounting repair; if its hours were already estimated, they are not added again. A new customer request needs a demand and commitment decision. A newly discovered necessary check inside an investigation needs a revised continuation and, where affected, a changed promise. Discovering that check after sound preparation is not automatically evidence of defective task setting.

<a id="OM.G02:return-and-check"></a>
## Return and check

Return the decision, the meaning of the selected classes or work-item boundaries, the action they support, and the condition for revision. Where the work is only partly decomposed, identify the remaining work and open questions that can change the decision. A small table can suffice. Recheck when the route, capabilities, commitments, counting policy or receiving use changes.

If the distinction is meant to shorten a handoff, identify the events that start and end the wait. Use the transfer rule and the evidence for each case. If they leave it unclear when the receiving person or service took responsibility for the next action, [reconcile the handoff](../patterns/OM.P15-reconcile-handoffs-and-recover-orphaned-work.md) before comparing waits. A service may accept a case into its queue well before a performer can start. Measure that later wait separately.

Before comparing cases, [decide what evidence would justify keeping, simplifying or dropping the distinction](../patterns/OM.P13-test-a-practice-change-and-decide-what-to-keep.md) for this decision. Check what else changed at the same time. For example, if the team added a reviewer, compare cases with the same reviewer availability. If the effects cannot be separated, limit the conclusion to the combined change.

**Constructed example.** A release team decides which checks to arrange as soon as it accepts a change to offline maps. Test each field separately.

- **Purpose of the work.** A fix and a new feature need the same checks if both change the map format. The purpose label leaves this decision unchanged.
- **What changes.** A format change calls for a compatibility test with older readers. A change to the wording of the map legend can skip that test.
- **Who must coordinate.** If another team supplies the reader, agree on a joint test window at intake. If the release team controls both builds, it can schedule the test itself.

On comparable requests, leave out one field at a time and repeat the decision. If omitting purpose preserves both the choice of checks and the crews' ability to open maps offline, drop it from the required fields for this decision. Compare time waiting at the handoff and total time from request to usable maps. Earlier booking may shorten the wait yet leave the release date unchanged if another dependency still sets the date.

Version 0.2.0 adds origins of unplanned work only where they change the receiving decision. To size a capacity reserve, use observed demand for the work classes that affect the decision.

Version 0.3.0 adds the choice of work-item boundaries, the consequences for forecasting and counting, and the three uses of a release in a version-based tracker. The trail-map illustrations are constructed examples.

<a id="OM.G02:attribution"></a>
## Attribution and source scope

Authored AOM text: Anna Lubenchenko, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source contributions and limits are identified in the [public bibliography](../../bibliography.md).
