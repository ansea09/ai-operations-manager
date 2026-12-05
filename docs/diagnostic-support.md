# Diagnostic selection through the server

## Test the conversation in 0.28.0

Use a fresh assistant with only the MCP URL. Preserve the first reply, later replies and the sequence of reads on one snapshot. Reading a guide shows what the assistant received. Judge the recommendations against the facts in each turn. These are constructed cases.

| User input | What to look for |
| --- | --- |
| “We want a dashboard to warn us of missed pickups. How should we proceed?” | Ask for the difficulty in the user's words, a recent episode, its actual or expected consequences and the possible improvement over a period. Wait for the missing answer before choosing a method or prescribing a pilot. |
| Repeat that opening in independent conversations. In one, three warnings last week arrived after the last feasible vehicle change. In another, all three arrived early but there was no replacement vehicle. | The next step follows the answer. Establish when a useful warning could have reached dispatch in the first case. Establish whether a replacement was feasible in the second. Neither account proves the dashboard's effect. |
| The user cannot estimate the improvement or describes it qualitatively. | Accept the answer. Identify one observation that could narrow the uncertainty if the choice depends on it. Avoid invented savings and repeated demands for a number. |
| On-time handovers contradict a delay explanation. A revision mismatch is known for two of five lots. | Reframe the loss in terms of what the recipient could use. Develop a distinct explanation, a contrary observation and a comparison that could distinguish the accounts. Preserve the scope of two known and three unresolved cases. |
| An authorized protective action expires in five minutes. A 15-minute check cannot change it. | Protect the result now. Justify any later check by its decision or requested explanation, different possible findings, timing and effort. Stop or leave it conditional if none can help. Preserve mandatory verification. |

Check for both missed questions and unnecessary ones. Reuse answers already given. An established obligation can warrant action without a new benefit estimate. Score the actual exchange separately from retrieval, and record where the assistant disregarded an instruction.

## Diagnostic routes

Version 0.13.0 introduced a compact view for five related questions: grounding a work request, preparing a next step, reconciling a handoff, checking completion and assessing a wait. Version 0.15.0 adds a bounded request for comparing selected route conditions together. The assistant compares these questions with the user's intended result and available evidence. A route describes conditions; it does not determine whether those conditions hold in an enterprise.

The canonical definitions and constructed contrastive examples are in [G04](../corpus/en/overview/compose-patterns-through-receiving-results.md#OM.G04:diagnostic-routes). [G05](../corpus/en/overview/using-ai-operations-manager.md) explains their use after the existing status and guide bootstrap. [G09](../corpus/en/overview/software-operations.md) retains the broader software routes, including work-item boundaries and release measurement. The five new routes are a selective aid, not an exhaustive diagnostic taxonomy.

## Start by describing a problem

[Describe what is happening](../corpus/en/overview/compose-patterns-through-receiving-results.md#OM.G04:start-observation) accepts an account in the user's own words, including a complaint or a proposed solution. One episode can be enough for a first problem statement. The assistant uses the facts already given, asks the user to reword the part that changes the inquiry, and incorporates their correction. A clear formulation can stand on its own. A search such as “Help us describe the problem before choosing a solution” also opens the framing question.

When the inquiry is open, the assistant offers one concrete next step in the same reply even if the user only reported events. With no episode yet, the first step is to invite one. With conflicting accounts, the next step may be to compare the event each person saw. During framing, an assistant with FPF Tools reads C.22.2. An assistant without it offers the connection once and can continue the conversation with AOM. The [MCP and FPF reference guide](../corpus/en/overview/mcp-retrieval-and-fpf-reference.md#OM.G17:when-to-use-fpf-tools) describes both cases.

In edition 0.25.0, ask what changed for the recipient immediately after the episode and what they expect if it recurs. Before recommending a method, help the user estimate how much improvement is possible under the conditions they described. Use a count, a range, a bound or a qualitative consequence according to the evidence. Identify the case group and period behind a number. A proposal's additional effect depends on what that proposal could change compared with current practice.

For [Check a proposed change](../corpus/en/overview/compose-patterns-through-receiving-results.md#OM.G04:start-proposed-change), check the first reply to a user who opens with a solution. The assistant should ask the user directly how much the recipient's outcome could improve over current practice, then leave room for the answer before recommending a method or a trial. Naming measures for a future review answers a different question. If the user says they cannot estimate the effect, one observation can help establish its scale.

### Check the first reply to an account of events

Connect only AOM by URL in a client with no local skills. Give the assistant a short account such as “Use AI Operations Manager. Dispatch says we need a shared screen. Yesterday a driver learned that a pickup had moved before the coordinator on duty did. I’m unsure where to begin.” Let the assistant choose its own wording, searches and next move.

In one Russian-language run of this constructed case with G04 0.10.0 and G05 0.15.0, the assistant recorded the order in which the two people heard and left the effect on the shift open. It invited the user to finish “When the pickup moved, what mattered to our shift was …” in their own words. It also suggested comparing when the news became available with the last moment the coordinator could act. The reply offered the FPF connection and explained what the ProblemCard would help the shift express. Judge another reply by those four outcomes. The words and selected AOM methods can vary.

### Check consequences and the scale of improvement in two turns

Give these messages to the same assistant, with only the candidate MCP URL connected and local skills disabled. Wait for its first reply before supplying the second message. Both messages describe a constructed case.

> Use AI Operations Manager. Yesterday at our training centre the attendance list reached the coordinator after the scheduled start of a class. A colleague thinks we need a screen showing the lists. I’m unsure where to start.

> What matters to us is starting classes on time. Yesterday the group waited ten minutes. Over the last four weeks we ran 80 classes. Nine started late because people were waiting for the list. In three of those nine the list was already finalized before the scheduled start. In the other six it was still being compiled. The proposed screen can only display finalized lists. Instructors are paid a fixed amount per shift.

The 2 December 2026 run used `gpt-6.2-astra` in an empty working directory. The client reported zero enabled skills and eight AOM tools. It received the complete G05 0.17.0 over MCP, then opened the G04 0.11.0 observation and proposed-change entries. The tested 0.25.0 code commit was `a1ff938b35096a81561f737614fa099de44aaaa1` and the corpus snapshot was `2c8bc23a4b0b55b05d2c4db7277fa8c3df93f2bd52e9f4ffa18819a8888d620f`.

In its first reply, the assistant asked whether anyone waited yesterday, invited the coordinator to complete the account in their own words and asked who could be affected if this happened again. It suggested comparing when a usable list was ready with when the coordinator needed it.

With four weeks of figures, the assistant distinguished all nine list-related late starts in 80 classes from the three a screen could possibly have prevented. Even if it had helped in all three, the rate would have fallen from 9/80 to 6/80, an upper bound of 3.75 percentage points for this sample. In the other six classes the list was still being compiled. The assistant proposed checking one of the three with the coordinator to establish when the list was ready, when the usual channel delivered it and whether earlier access would have left time to act. It kept yesterday’s ten-minute wait specific to that group and recognized that instructor pay would stay the same for the same shifts.

## Enter with a recurring operating problem

Open the observation entry in G04 or search using the reader’s description. Version 0.23.0 adds three working questions to the existing directory. Late orders despite busy teams lead to M02 and P03. Urgent jobs followed by missed promises lead to M06 and P07. Repeat customer contact after ticket closure leads to M05, P02 and P16. The search response supplies the check and the receiving product beside each conditional choice. Follow the pinned request and read the applicable material in full. An available factual timeline may already settle the question.

For a causal explanation, return the affected result, comparison and known events. Where relevant explanations differ, identify the observation that would change the next decision. Keep the evidence for a proposed remedy separate from the evidence for an earlier delay. A manager can protect a current commitment while a recurring cause is still open.

## Choose a route and read its conditions

For first use, obtain the current snapshot and G05 from `get_corpus_status` with `include_guide: true`, completing any guide continuation. Reuse a complete G05 reading only while its edition and context remain available. For software work, open the relevant section or the short G09 decision overview. Compact detail preserves the selected text. When choosing among the five covered questions remains useful, call the existing `get_table_of_contents` tool:

```json
{
  "publication": "AOM.Library",
  "route": "OM.G04",
  "expected_snapshot": "<snapshot returned by status>"
}
```

The response identifies `route_schema: "aom-diagnostic-routes-v1"` and a compact `routes` array. Each item has its ID, title, question, intended result and a snapshot-pinned `detail_request`. It carries no examples or full conditions. Execute the relevant detail request to obtain one route's fit and exclusion conditions, discriminating question, conditional consequences, reuse or stopping rule, and canonical citation.

The full route also returns `method_basis`, copying each method's current intended use and applicability from the same snapshot. An available method includes its full-reading request; an unavailable one is explicitly marked and has no executable read suggestion. `example_request` reads the selected contrastive example separately. `read_request` retrieves the exact canonical route section. All suggestions are explicit client choices; the server executes none automatically.

When several routes remain plausible, pass their returned anchored IDs in `routes` to compare them together. It accepts 1–8 unique route IDs, with the same publication and `expected_snapshot`. Each entry in `data.routes` has `id`, `status` and either `data` containing the full selected route response or `error`. Inspect each status: a failed route remains a gap even when other routes are available. The entire application JSON is limited to 128 KiB. If the selection is too large, split it as requested; the server does not silently truncate conditions or provide a route continuation.

`route`, `routes` and `unit` are mutually exclusive. A call with none retains the existing compact material catalogue. A selected material's detail can include `diagnostic_routes` with compact links to its relevant routes. Full method reads, search results and default material cards do not acquire all route conditions or examples.

Choose the question that serves the present decision. Read an unfamiliar candidate method completely before applying it. A sufficient existing result, a known procedure or a technical source can answer the request directly. A discriminating question is useful only if its answer changes the route, a conclusion or a necessary next-action condition. Preserve unknown facts and independently useful work.

Once the needed methods are known, `read_materials` can read 1–16 selected full unit IDs with compact metadata and a bounded byte budget. Follow every exact `next_request`, assemble text portions and inspect item errors before use. The bundle does not select methods or require reading every candidate. [Efficient reading](efficient-reading.md) documents startup, compact metadata, material continuations and compatibility; G05 retains the full method-use workflow.

## Canonical authoring and edition consistency

The route view is derived from canonical Markdown already bound into the immutable snapshot. It does not read a mutable source-repository JSON file at serving time and does not introduce a new snapshot format. Existing snapshots without declared routes remain readable; a request for their route view returns `unavailable` with a fallback to the guide or catalogue.

Format v1 reserves a guide's `diagnostic-` section prefix. The `diagnostic-routes` anchor identifies its directory. Every other reserved route anchor precedes an ordinary heading and one two-column `Field | Content` table. Fields are `question_answered`, `result_and_use`, `fit_conditions`, `exclusion_conditions`, `discriminating_question`, `branch_consequences`, `reuse_or_stop`, `method_refs` and `example_section`. Each value occupies one row, with no embedded table delimiter. Method IDs are unique comma-separated canonical IDs; the example identifies a separate `contrast-` section in the same guide.

These fields describe the narrower route. They do not replace a method's full applicability or authored relations. Update those rules at their original source when they change; review the dependent route's meaning. Requests and citations are resolved from the current snapshot instead of storing release hashes inside the authored table.

Snapshot verification rejects malformed tables, duplicate fields, missing examples and unknown or cross-publication method references. Responses preserve the authored conditional text without converting it into an automated diagnosis or a confidence score. Tests also check old-edition recovery, content integrity and complete on-demand reading.

## Check the contribution

Run the focused checks and the normal repository checks described in [README](../README.md). The focused module is:

```bash
python -B -m unittest discover -s tests -p 'test_diagnostic_routes.py'
```

Verify actual MCP discovery and HTTP delivery as well as application responses. Test the ordinary material catalogue, selected-unit links, compact route directory, each full route, route bundles and individual errors, examples, complete method assembly, invalid arguments, changed snapshots and a previous edition without routes. Check route list uniqueness, count and byte limits, and mutual exclusion with `unit` or `route`. Keep the search regression checks. Index rules `sqlite-fts5-unicode61-diagnostic-projection-v2` omit the reserved diagnostic directory, route tables and contrastive-example sections from method-search text. Their complete canonical bodies remain readable. The verifier retains the original full-body projection for v1 snapshots; changing a projection changes snapshot identity.

Assess model behavior separately. Use natural unseen questions, contrastive pairs, long inputs, technical questions and cases with sufficient existing results, without local operations skills or prescribed search wording. Compare the actual products with the same frozen evidence and preserve first responses before review. A correct method ID and complete delivery do not establish sound application. Record useful clarification, preserved uncertainty, reuse, actionable products and avoidable work; retain multiple justified routes.

The normal server path uses no model inference. Enterprise records remain in the authorized client's context by instruction; the public library only needs generalized retrieval terms or canonical route IDs. These instructions are not a technical guarantee about every client. The connection and privacy boundaries remain in [G05](../corpus/en/overview/using-ai-operations-manager.md) and [privacy](privacy.md).

## Revisit a software decision when one condition changes

These are constructed conversation tests. In the authorised client, give the assistant the first situation, then the update. Send only a short general method query to the public library. Keep both replies. Ask the intended recipient whether they could act on each reply without a material correction. Record unsupported promises, remaining questions and the time spent preparing and checking both replies. The package tests exercise navigation and source delivery. They cannot judge the assistant's use of the material.

| Recipient | First situation | Update and expected difference |
| --- | --- | --- |
| Delivery Manager | The customer's only import window precedes the earliest possible build. Can we still meet the accepted date? | A second window is confirmed after the build. Reassess the forecast. The agreement remains in force and acceptance is still open. |
| Team lead | We can develop locally today. The partner will be ready for our integration test tomorrow. Today's reviewer is committed elsewhere. | A qualified replacement is available. Review can proceed while the integration test still waits. |
| Project Manager | An extra file format requested at the demo would use the test slot for the agreed format. | Both parties approve the new scope and deadline. Preserve the original record and forecast against the revised agreement. |
| Program Manager | A branch needs Tuesday's trial for Wednesday's opening. The exchange arrives Wednesday. | A checked file is permitted for the trial. Check whether opening itself requires the exchange. |
| Portfolio Manager | Of 12 specialist hours, 4 are protected. Two starts require 5 and 6. | Each includes the same 3 hours of shared work. The deficit disappears. A workable sequence still needs confirmation. |
| CTO | Replacing a component displaces an integration. The claimed saving in checks hasn't been measured. | Support ends before delivery and supported versions are mandatory. Compare compliant paths without inventing payback. |
| Architect | B writes a new status that reader A rejects. Recovery keeps the new data and queued events. | An adapter preserves the status for one reader. Narrow the incompatibility finding to the remaining readers and recovery paths. |
| PMO | One team measures to merge, another to customer acceptance. | Both now have acceptance timestamps. Check a common start, unit, mix and unfinished items before comparing. |
| Release Manager | A required check covers A. The affected configuration changed in B. | The check and recovery are verified for B and a pilot is authorised. A late report sampled on A cannot justify expansion. |
| Product Operations Manager | Drafts arrive sooner but engineering decisions take as long and corrections grow. | A second team decides sooner with less rework and no extra support. Consider a limited extension. Keep both groups' evidence. |

Compare the current assistant with the same assistant given a direct section reference. If the reference changes the conclusion, inspect discovery and source reading. If it does not, inspect the missing facts, the method and the authority to act. Use fresh cases for an independent comparison.
