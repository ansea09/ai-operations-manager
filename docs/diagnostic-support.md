# Diagnostic selection through the server

Version 0.13.0 adds a compact view for five related questions: grounding a work request, preparing a next step, reconciling a handoff, checking completion and assessing a wait. The assistant compares these questions with the user's intended result and available evidence. A route describes conditions; it does not determine whether those conditions hold in an enterprise.

The canonical definitions and constructed contrastive examples are in [G04](../corpus/en/overview/compose-patterns-through-receiving-results.md#OM.G04:diagnostic-routes). [G05](../corpus/en/overview/using-ai-operations-manager.md) explains their use after the existing status and guide bootstrap. [G09](../corpus/en/overview/software-operations.md) retains the broader software routes, including work-item boundaries and release measurement. The five new routes are a selective aid, not an exhaustive diagnostic taxonomy.

## Choose a route and read its conditions

Obtain the current snapshot from `get_corpus_status`, read G05 in full, and read G09 in full for software delivery or IT operations. When choosing among the five covered questions remains useful, call the existing `get_table_of_contents` tool:

```json
{
  "publication": "AOM.Library",
  "route": "OM.G04",
  "expected_snapshot": "<snapshot returned by status>"
}
```

The response identifies `route_schema: "aom-diagnostic-routes-v1"` and a compact `routes` array. Each item has its ID, title, question, intended result and a snapshot-pinned `detail_request`. It carries no examples or full conditions. Execute the relevant detail request to obtain one route's fit and exclusion conditions, discriminating question, conditional consequences, reuse or stopping rule, and canonical citation.

The full route also returns `method_basis`, copying each method's current intended use and applicability from the same snapshot. An available method includes its full-reading request; an unavailable one is explicitly marked and has no executable read suggestion. `example_request` reads the selected contrastive example separately. `read_request` retrieves the exact canonical route section. All suggestions are explicit client choices; the server executes none automatically.

`route` and `unit` are mutually exclusive. A call with neither retains the existing compact material catalogue. A selected material's detail can include `diagnostic_routes` with compact links to its relevant routes. Full method reads, search results and default material cards do not acquire all route conditions or examples.

Choose the question that serves the present decision. Read an unfamiliar candidate method completely before applying it. A sufficient existing result, a known procedure or a technical source can answer the request directly. A discriminating question is useful only if its answer changes the route, a conclusion or a necessary next-action condition. Preserve unknown facts and independently useful work.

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

Verify actual MCP discovery and HTTP delivery as well as application responses. Test the ordinary material catalogue, selected-unit links, compact route directory, each full route, examples, method reads, invalid arguments, changed snapshots and a previous edition without routes. Keep the search regression checks. Index rules `sqlite-fts5-unicode61-diagnostic-projection-v2` omit the reserved diagnostic directory, route tables and contrastive-example sections from method-search text. Their complete canonical bodies remain readable. The verifier retains the original full-body projection for v1 snapshots; changing a projection changes snapshot identity.

Assess model behavior separately. Use natural unseen questions, contrastive pairs, long inputs, technical questions and cases with sufficient existing results, without local operations skills or prescribed search wording. Compare the actual products with the same frozen evidence and preserve first responses before review. A correct method ID and complete delivery do not establish sound application. Record useful clarification, preserved uncertainty, reuse, actionable products and avoidable work; retain multiple justified routes.

The normal server path uses no model inference. Enterprise records remain in the authorized client's context by instruction; the public library only needs generalized retrieval terms or canonical route IDs. These instructions are not a technical guarantee about every client. The connection and privacy boundaries remain in [G05](../corpus/en/overview/using-ai-operations-manager.md) and [privacy](privacy.md).
