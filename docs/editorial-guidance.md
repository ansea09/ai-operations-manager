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

The versioned text lives in [`aom/editorial.py`](../aom/editorial.py). The server
adds it to MCP initialization instructions and as a separate text block on each
successful `get_corpus_status` response. Both ordinary status calls and
`include_guide=true` receive it. The latter also requires the client to finish any
continuation of the canonical guide. Status delivery is the fallback for clients
that do not expose initialization instructions to their model.

The extra block follows the existing application JSON and any retrieval hint.
Its `audience: ["assistant"]` annotation describes its intended recipient. The
application's `structuredContent`, tool input schemas, canonical text and content
hashes retain their meaning. The recommendations are not repeated on every
search or read, or copied into tool descriptions. A client that keeps only
structured results and ignores initialization will not receive them in its
model context; this implementation cannot compel a host application to use them.

The recommendations apply to the current AOM-assisted work. They ask for direct,
respectful prose, sufficient causal explanation, and a useful next action when
the request requires one. They do not impose a short-sentence quota, a fixed
answer template, the author's identity or a personal storytelling style. The
assistant follows explicit user preferences and does not fabricate actors,
deadlines, approval requirements or evidence to complete an attractive format.

## Writing a usable answer

Apply these four steps to the answer or work product, without adding a compulsory
template or a report of the assistant's editing process to the user's output.

1. Identify the reader, the decision or action the text should support, and what
   that reader already knows. Use the request and available context; do not invent
   the reader's role or knowledge. Explain a term when understanding it affects
   the decision and the reader cannot be expected to know it.
2. Unpack an abstract instruction into the actor, object, action, conditions and
   expected result that make it usable. Explain why the action can help and how
   its result can be checked. Keep an exception next to the rule it changes. When
   an actor, condition or acceptance check is unknown, expose the gap instead of
   silently assigning a responsibility or creating a new obligation.
   If available information does not identify an executor, say so explicitly;
   this does not establish that nobody has been assigned in the actual process.
3. Add an example where it resolves a specific ambiguity. Show the condition,
   action and reason. A real case needs a source and the circumstances that bound
   its meaning, including the observation date when relevant. Label a constructed
   illustration explicitly; it cannot replace a real case requested by the user.
   Omit an unhelpful example, or one incompatible with the requested format,
   unless the user explicitly requires it.
4. Before delivering the first version, check meaning fidelity against the sources: facts,
   scope, actors, modality, conditions, exceptions and unknowns. Then read the
   draft from the intended reader's position, without relying on the conversation:
   can they reconstruct the action, conditions, check and remaining unknowns?
   Repair gaps and recheck any affected meaning. These are author-side editorial
   passes; they do not establish understanding by an actual human reader.

## Publication and access boundaries

Only the limited, non-confidential recommendations are shipped. The full personal
voice profile and the private examples used to develop it are not package inputs.
No personal profile needs to be installed on the server or supplied to clients.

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
| **C1 — Reader and use** | The answer addresses the intended reader's decision or use, with enough context for their knowledge. Any inferred role or knowledge is identified as an assumption when it affects the answer. |
| **C2 — Executable action** | Where action is requested, the reader can identify who acts on what, the usable work product and its recipient, and the next step. Preparing information, proposing a decision and making it are distinguishable. Unknown actors, inputs or acceptance checks are visible; the answer does not invent them to fill a form. |
| **C3 — Terms and referents** | Necessary terms are explained for this reader; pronouns, labels and objects have clear referents. Internal method jargon does not stand in for an explanation. |
| **C4 — Causes and conditions** | The answer explains why the proposed action can help, preserves uncertainty about causal claims, and puts material conditions and exceptions beside the rule or recommendation they qualify. |
| **C5 — Meaning fidelity** | Facts, scope, modality and evidence agree with the available sources. Observations, hypotheses, proposals, agreements and completed work remain distinct. The answer adds no unsupported duties, authorization, personal authorship or acceptance claims. |
| **C6 — Explanatory examples** | Where an example resolves ambiguity, it connects a condition, action and reason. A real case has provenance and relevant limits; a constructed illustration is explicitly labelled. N/A is allowed with a reason when an example adds no benefit or conflicts with the requested format, but never to omit a user-required example. |
| **C7 — Standalone understanding** | Without the conversation, the intended reader can reconstruct the relevant action, conditions, result check and unknowns. The answer follows the requested format and connects its explanation, rather than leaving the reader to infer relationships from isolated labels or lists. |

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

Regrade retained baseline answers with the same rubric and report those results
separately from fresh candidate runs. Do not present a difference between these
bounded runs as causal improvement due to the guidance, or generalize it across
other clients. Output evidence supports only the criteria and conditions that
were actually checked.
