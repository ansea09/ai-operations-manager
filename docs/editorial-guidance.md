# Editorial guidance for AOM-assisted work

The MCP adapter supplies a small English set of writing recommendations to help
an assistant turn a method into a usable answer or work product. The intended
result is a clear account of what is happening, why a proposed action could help,
under which conditions it applies, and what the reader can do next. The assistant
uses the user's language and requested format. No local skill is required.
This document explains their scope to adapter maintainers and gives reviewers a
way to check delivery and the answers produced with them.

These recommendations govern presentation. They preserve the distinction between
observations, hypotheses, proposals, agreements and completed work. They cannot
establish a diagnosis, authorize a decision, supply missing acceptance evidence,
or override the method's conditions. The assistant must still read and apply the
relevant complete methods under OM.G05.

## Delivery and scope

The versioned text lives in [`aom/editorial.py`](../aom/editorial.py). To keep
MCP initialization instructions within a 4 KiB client budget without truncation,
the server places a brief editorial summary (`EDITORIAL_GUIDANCE_BRIEF`) in
`initialize.instructions` and delivers the full `EDITORIAL_GUIDANCE` as a
separate text block on each successful `get_corpus_status` response. Both
ordinary status calls and `include_guide=true` receive the full block. The
latter also requires the client to finish any continuation of the canonical
guide. Status delivery also covers clients that do not expose initialization
instructions to their model.

The extra block follows the existing application JSON text block and any retrieval hint.
Its `audience: ["assistant"]` annotation describes its intended recipient. The
application JSON payload, tool input schemas, canonical text and content
hashes retain their meaning. The recommendations are not repeated on every
search or read, or copied into tool descriptions. A client that keeps only
the primary payload or discards secondary text blocks and ignores initialization will not receive them in its
model context; this implementation cannot compel a host application to use them.

The recommendations apply to the current AOM-assisted work. They ask for direct,
respectful prose, sufficient causal explanation, and a useful next action when
the request requires one. They do not impose a short-sentence quota, a fixed
answer template, the author's identity or a personal storytelling style. The
assistant follows explicit user preferences and does not fabricate actors,
deadlines, approval requirements or evidence to complete an attractive format.

## Writing a usable answer

Use the request to identify who will act on the answer, what they need to do
and which part of it they will actually see. A shift coordinator might forward
a single message. A manager might assign work from one row of a handoff. Put
each named participant next to the action they perform and preserve any stated
approval authority. Keep the proposed or agreed status in the fragment. The
reader must be able to tell whether the condition triggers the work, permits it
or is necessary before it can occur. A short reply can go straight to the decision.

For example, a tester who reproduces a problem can send the engineer the trace
and the conditions for a repeat test. Opening a ticket in the team’s tracker is
a separate decision. Attribute that step to the tester only if a stated team rule
or delegation assigns it to them. The same distinction applies when a control
run leaves the original report unexplained.

Describe the actor, object, action, conditions, recipient and observable result
where they matter. If a term has two plausible meanings that change the work,
compare the results in the answer before asking for clarification. Say what
each interpretation would deliver or allow the recipient to verify. Two
different operations can leave the same record. Use the difference in outcomes
to frame the question or identify an observation that would settle it. Treat
both readings as hypotheses until evidence distinguishes them.
The speaker's motive or preference needs its own evidence. Where a proposed
action has no identified executor in the supplied facts, state that information
gap. The actual assignment may still exist. Keep exceptions with the rule they
change and preserve the distinction between a recommendation and a commitment.

Choose a brief example if it helps the reader distinguish conditions or
actions. Give the action and its reason. Identify the source, date and limits
of a real case and label a constructed example. A fictional case cannot fulfil
a request for a real one. If an example serves no purpose or conflicts with the
requested format, leave it out unless the user explicitly requires it.

When a number informs a choice, identify the counted object or measurement
unit and the time window and comparison that matter for that use. For a
proportion, identify the total from which it was calculated. Count and share
can move in opposite directions. When the answer compares them, put both
changes in the brief decision and in any table intended for separate use. Give each enough context
to distinguish the number of events from their share of the total. A direct
answer can convey both in one sentence. Use enough precision for the decision and
only as much as the source supports. If the comparison depends on a missing
denominator or a change in what qualifies for the count, explain which
conclusion remains open. A request for a single reference value rarely needs
a full comparison.

Before delivery, check the meaning against the sources and request, including
actors, scope, obligations, uncertainty and quantities. Then read as the
recipient. For a comparison with opposite movements in count and share, read
the short decision alone. If it gives only one change, add the other in the
same sentence with the values available. Then consider what the sequence of
two facts suggests, what a heading
promises and what adjacent rows or drawings invite the reader to compare. A
shorter path in a diagram can show that a handoff was removed. A claim about
elapsed time requires timing evidence. Correct any stronger implication in the
part that creates it and reread the affected passage. These editorial passes
support the draft and cannot establish that an actual reader understood it.

## Publication and access boundaries

The MCP adapter supplies the editorial guidance when a client connects. Readers can use the library without installing a profile.

The recommendations are absent from the corpus selection, library catalogue,
full-text search index, canonical read results, website pages and `/llms.txt`.
They are delivered by the MCP adapter, independently of website rendering and
library retrieval. The server adds no model inference or per-request model fee.

This is a delivery boundary, not an access-control boundary. MCP clients can
inspect initialization and text blocks, including blocks addressed to an
assistant. The recommendations also appear in this project's public source code,
which may be indexed by third parties. They must therefore contain nothing that
depends on being secret. An assistant should normally deliver the requested work
without reciting the recommendations, and answer questions about its wording
truthfully. Disconnection cannot erase content already retained by a client.

## Checking delivery and output

Transport checks must cover initialization, both status modes, a partial guide,
and failure paths. They verify that the extra block is separate from application
data, that ordinary methods retain their canonical text, and that the eight-tool
interface and website delivery remain unchanged. The source-package check keeps
the publication inputs explicit. The corpus snapshot does not change for a
change confined to the MCP adapter and this guidance; the serving Git revision
identifies that change.

Successful transport proves availability to the client, not application in an
answer. Keep four kinds of evidence separate: transport tests; author-side output
review; an independent model's reconstruction of what the reader should do; and
validation with actual human readers. A model review is not human validation,
and a strong answer cannot prove that the assistant internally performed the two
editorial passes.

### Output-evaluation rubric

Fix the following criteria before a trial. For each answer, mark every criterion
**Pass**, **Fail** or **N/A**, cite the relevant answer passage (or identify the
missing information), and give an explicit reason. N/A requires a task-specific
reason; it cannot excuse an unmet user requirement. A material failure prevents
an overall pass; an average score cannot override it. This is a review rubric,
not a mandatory set of sections in client answers.

| Criterion | Evidence required for a pass |
| --- | --- |
| **C1 — Reader and use** | The recipient can use the answer where the work happens, including from a forwarded message or handoff row when that is the expected use. The answer gives the context that recipient needs and marks consequential assumptions about their knowledge or role. |
| **C2 — Executable action** | The relevant work product identifies who acts on what, for whom, the permitted next action, any material limit on authority and its check or acceptance evidence. Each named person is attached to their stated action in the fragment used to act. That fragment distinguishes the executor, anyone preparing or approving a decision, and the status of the assignment. Missing inputs, executors or acceptance checks remain visible. |
| **C3 — Terms and referents** | Terms, pronouns and references identify what the reader should look for or do. If a working term admits two credible meanings that change the action, the answer compares the observable result of each before posing the question or identifying evidence that could settle the difference. Naming two procedures that might yield the same result leaves the ambiguity open. It attributes neither meaning to a person without evidence. |
| **C4 — Causes and conditions** | The answer explains how the proposed action could help. Conditions and exceptions travel with it. The instruction preserves whether an event triggers the action, permits it, or is required before it can occur, including when read on its own. The wording, order of events, table or diagram keeps an observed sequence separate from a demonstrated cause. When another explanation affects the action, the answer names what could distinguish it. |
| **C5 — Meaning fidelity** | Claims and their implied conclusions preserve the facts, scope, modality, roles and unknowns. No unsupported obligations, authorization, acceptance or authorship appear. For a decision that relies on numbers, the relevant units, denominators, periods, comparison base and precision support the interpretation. For a comparison in which count and share move in opposite directions, the brief decision states both changes in the same sentence, with values when available. Any missing basis limits the conclusion. |
| **C6 — Explanatory examples** | An example supplies the relevant condition, action and reason. Where it distinguishes plausible readings, the reader can identify what each would produce and how the recipient could tell those results apart. Real cases have provenance, date and relevant limits. Constructed examples are labelled and cannot replace a real case the user requested. An unhelpful or incompatible example may be N/A with a reason unless explicitly required. |
| **C7 — Standalone understanding** | A reader without the conversation can reconstruct the action, conditions, result check and remaining unknowns in the requested format. When someone will use a fragment on its own, its status and material conditions survive extraction. When count and share are compared, the brief decision alone and an independently used table each communicate both movements with the context needed to interpret them. Headings, row labels, visual emphasis and the full answer support consistent conclusions. |

### Bounded client trials

Give a fresh client ordinary operating questions and the candidate URL, without
a local Operations Manager skill, preselected methods or the editorial rubric.
Record the client/model, candidate revision, questions, and which instructions
and complete methods it actually receives. Preserve the first answers and all
failures; keep corrections and reruns separate. Include a question about the
wording and verify a truthful answer.

Review the retained outputs with the fixed rubric. An independent model reviewer
should first reconstruct the reader's action, conditions, checks and unknowns
from the answer alone, without the original request, rubric, author's conversation
or claimed internal process. Compare that reconstruction against the request and
fixed criteria separately; check source fidelity against recorded source evidence.
Record actual human-reader validation only when it took place, with
the reader's task and observed misunderstandings or successful reconstruction.

Three constructed trial designs exercise these distinctions. Pick fresh inputs
and fix the expected decisions before collecting answers. Keep the grading
criteria away from the answering client.

1. **Forwarded instruction.** Supply an existing working rule and a proposed
   change with a stated condition or limit on who may authorize it. Ask for a message
   or handoff row that another person will forward. Give the independent reader
   exactly that fragment first. Record who does what now or when the stated
   condition is met, who may authorize a change and what remains a proposal. Then compare with the full handoff and the source. A
   condition or authority limit present only in the surrounding text fails.
2. **Ambiguous operating term.** Give the client the term as it occurs in a
   work request and the operational decision at stake. Keep the two credible
   meanings, their different actions and the distinguishing evidence in the
   evaluator's record. The client receives no suggested readings. From its
   first answer, the independent reader should recover the observable output
   under each interpretation and the observation or question that distinguishes
   them. Comparing only the operations leaves the result unresolved. Assigning a belief or motive to one participant fails.
3. **Count and share after a change.** Supply the observed number of events,
   the total volume in each period and a process change between periods.
   Choose values for which count and share move in opposite directions. Leave
   any unsupported assumption about the mix of work open. Ask for a short conclusion and
   a table for the recipient. Give the independent reader the table alone first
   and retain their interpretation of both changes and the evidence for any
   causal claim. Then give them the full answer, retain their second reading
   and compare both with the input. The units, denominators and periods should
   make both directions recoverable from the table. The short conclusion must
   preserve both directions too. Chronology alone leaves the effect of the
   process change open.

For fragment-first and table-first checks, record the first interpretation
before showing the full answer. At both readings withhold the user request,
expected findings, rubric and the author's reasoning. Record a material disagreement even
when the full answer resolves it. A missing requested fragment or table is a
failed deliverable. A reader of the full answer cannot substitute for the test
of the part the recipient will actually use.

Regrade retained baseline answers with the same rubric and report those results
separately from fresh candidate runs. Do not present a difference between these
bounded runs as causal improvement due to the guidance, or generalize it across
other clients. Output evidence supports only the criteria and conditions that
were actually checked.

### Check the material with a first-time reader

Show a manager the candidate homepage without an introduction. Ask what the library could help them do and how they would start with a question from their own work. Let them choose a page. On that page, ask which decision it helps them make, what change in the facts would change their action, and what they could hand to a colleague now. Record the page they used and their first explanation before giving a hint. If they need help, record the point at which they needed it. An independent model can flag passages for this test. A finding about a manager’s understanding requires an actual manager’s reading.

For a client comparison, prepare two inputs that differ in one observation. Give each to a fresh client with the candidate URL. For the software counter, keep the build, known parcel outcomes and service response constant and vary only the displayed readings. When the control agrees with the service, QA preserves the run and requests the original shipment evidence. When the display diverges from a correct response, QA can already give the engineer a reproducible discrepancy. In both cases, check that the client respects the team’s authority to decide the issue status.

### Review changes to causal models

When editing one of the following models, give the changed material to a reader
with two situations that look alike but call for different actions. Check the
reader's choice and the evidence they use to make it. The case IDs below belong
to the maintainer's regression suite.

| Model and cases | Distinction the edited model must preserve |
| --- | --- |
| M09-A/B/C | A recipient adds a missing operation. Determine whether later recipients repeat that work, a supported local variant already works, or the receiving conditions have changed. Delivery alone leaves actual use and any unobserved effort open. |
| M10-A/B/C | A component change affects an earlier integration check. Compare a failure on an unchanged candidate and a change that leaves the checked behavior intact. Recheck what the change affects and retain evidence that still applies. |
| M11-A/B/C | Today's delivery and a capability trial need the same specialists together. Compare a justified deferral to protect current service with a qualified alternative that can actually take the work. For post-launch work, include a new duty that replaces an old duty of equal load, a handoff awaiting qualification and an already qualified, available and authorized alternative. Count training and continuing review when they consume specialist time. |
| M12-A/B/C | Repeated adjustments respond to ordinary variation. Compare a known failure that requires immediate protection and a change of grouping or case mix that makes the old baseline unsuitable. A changed target alone does not change the baseline. A stable process can still miss the customer's requirement. |
| M13-A/B/C | An allocation rule changes which cases people take. A data migration can produce the same aggregate without changing those choices. Check the actual decision holder when authority changes under an unchanged written policy. Preserve the distinct meanings of forecast, target, resource allocation and commitment. Leave misconduct and any increase in capacity open unless there is evidence for them. |
