# Public source and deployment readiness

Version 0.4.2 source verification and hosted deployment history · 28 November 2026.

The [hosted preview](https://ai-operations-manager-e6nn.onrender.com/) runs on Render in Oregon, with one Starter instance and a 1 GB persistent disk. Its [MCP endpoint](https://ai-operations-manager-e6nn.onrender.com/mcp) serves the English library without authentication. The initial deployment used public commit `0ba550bfaec839a8ec3419ac95327bd5000886f9`; the checks below distinguish that live result from the 0.4.1 source update and the remaining operating checks.

## Provenance of the public repository

The public history starts at [92496e0](https://github.com/ansea09/ai-operations-manager/commit/92496e0d7e9f87b680ec78491af9b9bb194c8a53), a root commit with no parents. It imported exactly 95 files: 94 selected sources plus a manifest. Import verification checked every selected file's SHA-256, the complete file set, the absence of Git object alternates and the lack of history entries in the source ZIP.

The import ZIP SHA-256 was `6f992c130c5a80ea9edb5355c2e7fd951cd9a9d374d7145eece1053c9e294cc4`; its source content ID was `5e669b8a4f160f6cb9e5da2a25e7ecbece68e189dfc949ad9e1d2647e6ada657`. Those identify the original import. The current [package manifest](../package-manifest.json) identifies the subsequent, explicitly reviewed public file set. The private authoring repository, its history, client evidence, transcripts and evaluation answers were not copied.

## What was implemented and checked

| Result | Evidence and boundary |
| --- | --- |
| Scoped open licensing | MIT code/configuration and CC BY 4.0 authored texts, with original third-party notices. Corpus remains 33 drafts plus eight planned, unavailable bodies. |
| Anonymous public reading profile | Every library call admits the same verified public snapshot that supplies its result. An internal active snapshot is refused without revealing its identifier. No HTTP administration route was added. |
| Bounded public ingress | Exact HTTPS origin/Host policy, duplicate-header rejection, input limits, aggregate token bucket and separate limits for active HTTP requests and actual worker execution. Application access logs are disabled. |
| Persistent startup | First activation, unchanged restart, explicit compare-and-swap promotion and current operating dispositions are tested. A restart preserves the cursor key and policy. |
| Local implementation checks | 198 tests passed with no skips on Python 3.13.5/macOS arm64, using MCP SDK 1.30.0 and the declared serving/authoring pins. This is implementation and transport evidence, not practitioner acceptance. |
| SDK advisory repair | The 1.26.0 advisory results were mapped to eight unique reports and the compatible 1.30.0 pin was installed and tested. Its exact OSV query returned no matches at the recorded check. [Detailed dependency record](dependency-review.json). |
| Public package checks | Explicit path/hash/license list, local-link and generic credential/path checks, exact source-tree verification. Refresh updates only declared records; it does not admit new files by directory discovery. |
| Render configuration | Blueprint validated against the official Render JSON Schema. Oregon, one smallest paid instance, persistent 1 GB disk and manual deployments. `AOM_PUBLIC_ORIGIN` references the same service's `RENDER_EXTERNAL_URL`; no manual hostname input is required. The existing service has this configuration; automatic code deployment and Blueprint auto-sync are off. |
| Linux verification | [GitHub Actions](https://github.com/ansea09/ai-operations-manager/actions/workflows/ci.yml) installs the pins, checks the public package, runs the complete tests and builds/activates all 33 bodies. Inspect the actual result for the candidate Git commit; the workflow's existence is not a claim that a future run has passed. |

The public adapter was also exercised as a real local HTTP process, using the configured public Host and the official SDK. Complete canonical bodies were compared with their selected files. That checks the application boundary; it does not exercise public DNS, Render's ingress, a publicly trusted TLS certificate or an external end-user application.

## Hosted preview and client evidence

On 28 November 2026, the actual public HTTPS ingress passed readiness and reader/connect/privacy/status checks. An official MCP SDK client discovered all seven tools, searched the library and read all 33 canonical bodies byte-for-byte. A planned body returned unavailable and an unknown ID returned not found. The snapshot was `6a6bc5a61e4a67026cdc78888bf03ba87385e37558620f584a59d49801b81fe9`.

After user configuration and restart, Codex desktop exposed all seven tools in a real chat. Native corpus-status, publication, search and complete P13/P14 reads succeeded against that same snapshot. No client records were sent to the public service. This establishes one end-user client, separately from the SDK checks.

## Search update and verification

The 0.4.1 update ranks literal AND matches first by the number of distinct query terms found in the title, then by weighted BM25 and ID. The title check uses SQLite's own tokenizer. Queries do not gain Boolean operators, stemming or semantic expansion. Ranking and filters stay in SQL before pagination; only the page's verified canonical bodies are read for snippets.

Snippets omit front matter and headings, choose a paragraph with the greatest query-term coverage, and use applicability as a tie-breaker or fallback. They preserve source wording with collapsed whitespace and visible truncation, up to 240 characters. They remain discovery aids; read the complete method before using it.

| Constructed query, pattern filter | Intended entry | Previous rank | Updated rank |
| --- | --- | --- | --- |
| method selection | OM.P14 | 6 | 1 |
| next step | OM.P14 | 4 | 1 |
| task framing | OM.P13 | 1 | 1 |
| capacity | OM.P05 | 2 | 1 |
| practice change | OM.P10 | 2 | 1 |
| handoff | OM.P12 | 1 | 1 |

[The recorded query results](search-relevance-check.json) contain all 15 inputs, before/after result IDs, representative excerpts, code hashes and all 33 canonical-read digests. All 15 result sets remained equal. Eight named discovery tasks, independent constructed ranking cases, Unicode, frontmatter whitespace, literal query semantics, bounded snippets with context for end-of-paragraph matches, pagination and old-cursor rejection are covered by [the search tests](../tests/test_search_relevance.py). The full suite passed 198 tests without skips. The suite also caught an omitted snippet module in internal recovery bundles; the module is now included, while older archive inventories remain admissible.

The corpus, index format and snapshot remain unchanged. Cursor rules advance from v2 to v3, so a pre-update continuation must restart discovery instead of silently continuing a different order. Full reads retain their original front matter and exact text. This is a bounded regression check on known public terminology, not a held-out relevance benchmark or evidence of management-method effectiveness.

## Deployed search verification

On 28 November 2026, Render successfully deployed public commit `28414bc086423fd5077061de5189c4a13c90c75b` from main. [The source CI run](https://github.com/ansea09/ai-operations-manager/actions/runs/46165866041) passed. The public MCP handshake reported application 0.4.1 and the unchanged snapshot above. All seven tools were discoverable; readiness, reader, connect, privacy and status routes returned HTTP 200.

Through public HTTPS, all 15 query result orders and first excerpts exactly matched the recorded local results, and all 33 complete reads matched the canonical source bytes. Native Codex tools independently returned P14 first for both `method selection` and `next step`, read P13/P14 completely with matching digests, continued a new search cursor, and rejected the cursor captured before deployment with `invalid_argument`. The public HTML search also displayed P14 first with the method excerpt. The `hosted_verification` block in [the result record](search-relevance-check.json) preserves these checks and their limits. Later documentation-only commits do not change the exact runtime revision recorded here.

## English entry guidance and client skill, 0.4.2

The source candidate adds conditional software entry points to P13 0.3.3 and P12 0.3.3, and a navigation table to G04 0.2.0. P14 remains 0.4.2. The [optional client skill](../skills/operations-manager/SKILL.md) is now included under CC BY 4.0; its empty-result rule preserves the question, shortens generalized English terms, checks filters and stops at a fitted full method or an explicit gap. `snapshot_mismatch` and other errors are separate from successful empty responses. A nonempty result still needs an applicability check. The server does not install or update a client skill automatically.

The [public constructed cases](search-entry-cases.json) were fixed before the content edits. Eight of twelve routes find their intended candidate directly within the first three pattern results; three recover after a successful empty search, and one uses a reformulation after a nonempty result does not supply the intended candidate. The three literal negative queries remain empty. The first three previously empty queries—`CI build failure`, `UI label change`, `integration contract`—now find P13 first; `QA result handoff` finds P12 first. The existing named-method search regressions still pass. These are development regressions, not an undisclosed relevance benchmark or estimates for all user language.

Local verification passed **201 tests without skips**, public file/hash/license checks, relation and application-contract checks, and skill structure validation. All 33 full reads matched canonical bytes. A separate same-effort agent used the skill on five constructed requests, recovered three empty searches, preserved small-repair/reuse boundaries, declined to substitute an operating method for technical syntax, and recovered from an actual old-snapshot error. Its two invalid read arguments were recorded and corrected; this is not an independent external evaluation.

The new reading edition is `aom-0.4.2-search-entry`, snapshot `55384320d025a4ee4174b99492912caeea4b9afe67116107504b3c52aa75dd09`, still 33 drafts plus eight planned bodies. Search algorithm and cursor-rule version are unchanged. A local rehearsal rejected promotion without the expected old snapshot, then performed old → new → old → new and an unchanged restart while preserving cursor-signing state and operating dispositions. This is local recovery evidence, not a hosted rollback rehearsal.

Deploy this edition with `AOM_EXPECTED_CURRENT` set to the observed active snapshot, then clear the staged expectation after successful activation. The historical hosted checks above describe 0.4.1; the checks in this section establish the 0.4.2 source candidate. Confirm the deployed Git revision, health, current snapshot and complete reads on the actual host before treating deployment as complete.

## Remaining operating checks

1. Exercise a second distinct end-user MCP client. SDK and native Codex results do not establish compatibility with every client.
2. Check provider/proxy logs and retention, publish the operator's agreed contact, and exercise unsupported Host/Origin requests and the quota/health-check interaction on the actual host. Local rejection tests do not measure ingress behavior under load.
3. Rehearse restart, an intended edition update, rollback and recovery from the persistent-store backup. Retain current withdrawal decisions. Disk-backed deployment includes an interruption; no zero-downtime or public availability claim is made.

[The deployment guide](deployment.md) gives the concrete commands, settings, exceptions and VPS fallback. [The privacy notice](privacy.md) distinguishes application behavior from still-unverified provider practices. The app's 10-second body timer starts after ASGI headers exist; ingress must also control connection/slow-header behavior. Aggregate limits are not per-user fairness or DDoS protection, and worker capacity is not a hard CPU execution deadline.

The public reading layout is informed by [fpf.tools](https://fpf.tools/) and its [connection guide](https://fpf.tools/connect): English source texts, a human reader, a read-only MCP endpoint and source-edition visibility. AI Operations Manager is an independent project. Normal reading uses no OpenAI or other model API; client model usage and server hosting costs remain separate.

The preparation used FPF's distinction between check results, permission and performed publication (A.21, source revision `9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf`, current cached context) and the complex 2.0 work protocol. Neither the public-source grant nor passing local tests is treated as acceptance of an untested hosted service. Full v1 content, A/B/C evaluation and independent methodological acceptance remain outside this deployment preview.

© 2026 Anna Lubenchenko. [CC BY 4.0](../LICENSES/CC-BY-4.0.txt).
