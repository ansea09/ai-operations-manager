# Efficient reading through MCP

Version 0.15.0 lets clients retrieve the materials needed for a decision with less repeated guidance, metadata and round trips. Use this document when implementing a client or checking its retrieval behavior. [G05](../corpus/en/overview/using-ai-operations-manager.md) remains the canonical method-use instruction: complete reading, applicability, evidence, authority and stopping conditions still apply.

The server offers five related changes. Choose the one that fits the next retrieval decision; there is no reason to load every available unit because a grouped request is possible.

| Retrieval decision | Request or behavior | What remains required |
| --- | --- | --- |
| Start a conversation that lacks the usage guide | `get_corpus_status({"include_guide": true})` returns status and a bounded G05 reading at one snapshot | Inspect the guide item and finish its continuation before claiming a complete reading. For software work, open the relevant section or the short G09 overview. |
| Read several already selected complete units | `read_materials` accepts 1–16 unique full unit IDs | Inspect every item and assemble any portions. Select only materials needed for the current result. |
| Read canonical text without repeating detailed metadata | `detail_level: "compact"` on full-text tools | Preserve the text and attribution; use the returned `metadata_request` when detailed sources or relations matter. |
| Compare several live diagnostic alternatives | `get_table_of_contents` with `routes` accepts 1–8 unique anchored route IDs | Inspect each route's conditions and status. A route is authored guidance, not evidence about the case. |
| Discover tools without receiving the full workflow repeatedly | Concise initialization instructions and short tool-specific descriptions share a brief entry reminder | Read G05 once per available edition/context. Clients that ignore initialization still receive an entry reminder in each tool description. |

## First use and reuse

Call status with `{"include_guide": true}` when G05 is not already read and available in the current context. A successful response has the normal status information plus `data.startup`, which has the same shape as `read_materials.data` and contains only G05. It uses the response's top-level snapshot. The status-and-guide application JSON is bounded to 65,536 bytes; follow `data.startup.next_request` if the guide does not fit. The continuation is an ordinary `read_materials` call pinned to the same snapshot.

Status can succeed when a local edition lacks G05. Inspect the startup item's `status` and `error`; report the unavailable guide and use the available catalogue. Success of the outer status call does not establish that the guide was read. Startup never loads G09 or the rest of the library automatically. For software work, read the relevant section directly or open `OM.G09:software-subprofiles` with compact detail at the same snapshot. Follow the selected request and read any method you apply in full.

When a complete guide reading remains available and the edition is unchanged, reuse it. If only a fresh status check is needed, call `get_corpus_status` with `{}`; its existing payload is preserved. Retrieve the guide again after an edition change or loss of reading context. A saved response, a remembered title or another agent's claim of reading does not make the source text available to the current reasoning.

Clients using the previous startup sequence can continue to call status and then `read_section` for G05. `read_pattern` and `read_section` default to `detail_level: "compact"` (preserving canonical text with compact metadata and a `metadata_request`); pass `detail_level: "full"` when detailed unit metadata is needed, and omit `limit` and `offset` for all selected text.

## Read a selected bundle

MCP initialization and successful status responses additionally carry a separate
[editorial guidance](editorial-guidance.md) block. It is not part of the bounded
application JSON and is not repeated on ordinary reads or searches. Include this
block and transport framing when measuring actual MCP bytes; the application
byte budget (65,536 bytes for startup, 32,768 bytes by default for `read_materials`)
does not bound the complete MCP response.


This is a request shape for two known candidate methods, not a recommendation to apply both:

```json
{
  "tool": "read_materials",
  "arguments": {
    "publication": "AOM.Library",
    "units": ["OM.P15", "OM.P02"],
    "expected_snapshot": "<snapshot returned by status>",
    "detail_level": "compact",
    "max_bytes": 32768
  }
}
```

Use actual snapshot and unit IDs from the current edition. `units` preserves the requested order and accepts any full unit kind. It must contain 1–16 unique full unit IDs; subsection addresses do not belong in this request. Read a subsection or inclusive section range with `read_section` instead.

The application response retains its normal `tool`, `status` and `snapshot` envelope. A successful bundle's `data` contains `publication`, `detail_level`, `max_bytes`, `items`, `complete` and `next_request`. Each item identifies its `id` and `status`, with reading `data` on success or `error` on failure. A valid bundle can contain both successful and failed items; inspecting only the outer status loses that distinction.

`detail_level` defaults to `compact`. Both compact and full detail return canonical text; full detail adds the detailed unit metadata. In compact mode, each reading includes a `metadata_request` for the full selected-unit card at the same snapshot. Execute it when the source records, authored relation conditions or section inventory are needed. Their omission from compact metadata does not mean they are absent.

`max_bytes` defaults to 32,768 and accepts 4,096–131,072. It bounds the entire serialized application response in UTF-8, including errors, metadata and the continuation request. A small budget can require more calls. MCP carries the application JSON in the primary text content block, with any retrieval hint, editorial guidance and transport framing around it; the MCP response can therefore exceed the application byte limit. The byte limit is not a token budget.

## Finish portions before using a method

When `next_request` is non-null, execute that exact request. It keeps the publication, ordered units, detail level, byte budget and expected snapshot and includes the continuation cursor. Do not change that selection while continuing. If different materials or a different budget are needed, start a new request rather than reusing its cursor.

A response can end between units or partway through a unit. Collect successful portions by unit ID and join their text in `offset` order. Require the first offset to be zero, no gap or overlap, a terminal `next_offset: null`, and the expected `total_characters`. Verify the assembled UTF-8 text against `selection_sha256`; for a complete unit, `content_sha256` identifies the same canonical text. Check that all portions use the same snapshot and selection. A final portion with `complete: true` cannot recover a missing earlier portion.

At bundle level, `complete: true` with `next_request: null` means the request is exhausted, including item errors. It does not mean all units succeeded. Preserve each failed item as a missing contribution; use only complete methods that were actually read. Client truncation is also a reading gap even when the server delivered a complete response. If the snapshot changes, discard the old continuation and restart affected discovery and readings. Do not combine unverified portions from different editions.

## Compare route conditions in one request

Read the compact route directory with `get_table_of_contents`, `publication: "AOM.Library"` and `route: "OM.G04"` at the current snapshot. Copy the relevant anchored IDs into `routes` when several alternatives remain live. The `routes` list accepts 1–8 unique IDs and is mutually exclusive with `route` and `unit`. A single `route` request and the default material catalogue continue to work.

Each entry in `data.routes` carries `id`, `status` and either `data` with the selected route's full response or `error`. Inspect every entry. The bundle is bounded to 128 KiB of application JSON; an oversized selection is rejected with an instruction to split it, rather than silently omitting conditions. Unlike a text bundle, this route response does not provide text continuation. Read methods only after selecting their contribution, and read a constructed example separately when it helps distinguish the alternatives. See [diagnostic support](diagnostic-support.md) for canonical authoring and checks.

## Compatibility, costs and verification

All eight tools are read-only. The new `read_materials` operation is application-level grouping: each MCP call still invokes one tool through the standard request envelope. It does not require JSON-RPC batch support. Because the tools declare no `outputSchema`, the adapter returns the application JSON once in the primary text content block without duplicating it in `structuredContent`. The MCP specification describes [tool result compatibility](https://modelcontextprotocol.io/specification/2026-07-28/server/tools); [the 2025-06-18 changelog](https://modelcontextprotocol.io/specification/2025-06-18/changelog) records removal of protocol-level JSON-RPC batching.

Normal library operations use no model inference and require no model API key. Hosting, bandwidth and the client's model are separate costs. The changes avoid specific repeated payloads or round trips, but measured savings depend on which materials are needed, their size, the chosen byte budget and the client's handling of tool results. No percentage, latency improvement or model-cost reduction is established by the interface alone.

Check first-time startup and reuse separately. For the same edition and selected canonical materials, compare call count, application bytes, actual MCP bytes and end-to-end time; record client model usage separately if the client exposes it. Verify the complete assembled text and error handling before interpreting a smaller response as an improvement. Test missing and unavailable items, very small budgets, Unicode text, stale or altered cursors, changed snapshots, route limits and clients that ignore initialization instructions. Delivery checks do not establish correct method application; assess the final receiving result separately.

Retain source authorship, versions, citations, license notices and [attribution requirements](../LICENSING.md) when caching or redistributing material. The compact response changes delivery detail, not the terms of reuse. This public documentation contains interface examples only; enterprise evidence remains in the authorized client context.
