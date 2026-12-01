# Editorial guidance for AOM-assisted work

The MCP adapter supplies a small English set of writing recommendations to help
an assistant turn a method into a usable answer or work product. The intended
result is a clear account of what is happening, why a proposed action could help,
under which conditions it applies, and what the reader can do next. The assistant
uses the user's language and requested format. No local skill is required.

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

## Checking the implementation and its effect

Transport checks must cover initialization, both status modes, a partial guide,
and failure paths. They verify that the extra block is separate from application
data, that ordinary methods retain their canonical text, and that the eight-tool
interface and website delivery remain unchanged. The source-package check keeps
the publication inputs explicit. The corpus snapshot does not change for a
change confined to the MCP adapter and this guidance; the serving Git revision
identifies that change.

A client trial must separately check use. Give a fresh client ordinary operating
questions and the candidate URL, without a local Operations Manager skill,
preselected methods or the editorial rubric. Record which instructions and
complete methods it actually receives. Judge the answer against criteria fixed
before the run: factual fidelity, causal conditions, a usable next step and work
product, readable prose, respect for the user's format, and no invented personal
authorship. Include a question about the wording and verify a truthful answer.
Successful transport does not prove stylistic compliance or improvement across
other clients. A bounded development trial must retain that limitation.
