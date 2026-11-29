# Public source and deployment readiness

Version 0.5.1 hosted deployment and verification history · 29 November 2026.

The [hosted preview](https://operationsmanagement.tools/) runs on Render in Oregon, with one Starter instance and a 1 GB persistent disk. Its [MCP endpoint](https://operationsmanagement.tools/mcp) serves the English library without authentication. The [Render address](https://ai-operations-manager-e6nn.onrender.com/) and its `/mcp` endpoint remain available. The initial deployment used public commit `0ba550bfaec839a8ec3419ac95327bd5000886f9`; the checks below distinguish historical deployed revisions, the current deployment and remaining operating checks.

## Provenance of the public repository

The public history starts at [92496e0](https://github.com/ansea09/ai-operations-manager/commit/92496e0d7e9f87b680ec78491af9b9bb194c8a53), a root commit with no parents. It imported exactly 95 files: 94 selected sources plus a manifest. Import verification checked every selected file's SHA-256, the complete file set, the absence of Git object alternates and the lack of history entries in the source ZIP.

The import ZIP SHA-256 was `6f992c130c5a80ea9edb5355c2e7fd951cd9a9d374d7145eece1053c9e294cc4`; its source content ID was `5e669b8a4f160f6cb9e5da2a25e7ecbece68e189dfc949ad9e1d2647e6ada657`. Those identify the original import. The current [package manifest](../package-manifest.json) identifies the subsequent, explicitly reviewed public file set. The private authoring repository, its history, client evidence, transcripts and evaluation answers were not copied.

## What was implemented and checked

| Result | Evidence and boundary |
| --- | --- |
| Scoped open licensing | MIT code/configuration and CC BY 4.0 authored texts, with original third-party notices. Corpus now contains 34 drafts plus eight planned, unavailable bodies. |
| Anonymous public reading profile | Every library call admits the same verified public snapshot that supplies its result. An internal active snapshot is refused without revealing its identifier. No HTTP administration route was added. |
| Bounded public ingress | Exact HTTPS origin/Host policy, duplicate-header rejection, input limits, aggregate token bucket and separate limits for active HTTP requests and actual worker execution. Application access logs are disabled. |
| Persistent startup | First activation, unchanged restart, explicit compare-and-swap promotion and current operating dispositions are tested. A restart preserves the cursor key and policy. |
| Local implementation checks | 209 tests passed with no skips on Python 3.13.5/macOS arm64, using MCP SDK 1.30.0 and the declared serving/authoring pins. This is implementation and transport evidence, not practitioner acceptance. |
| SDK advisory repair | The 1.26.0 advisory results were mapped to eight unique reports and the compatible 1.30.0 pin was installed and tested. Its exact OSV query returned no matches at the recorded check. [Detailed dependency record](dependency-review.json). |
| Public package checks | Explicit path/hash/license list, local-link and generic credential/path checks, exact source-tree verification. Refresh updates only declared records; it does not admit new files by directory discovery. |
| Render configuration | Oregon, one smallest paid instance, persistent 1 GB disk and manual deployments. The 0.5.1 Blueprint declares the custom origin and derives its Render alias from the same service's `RENDER_EXTERNAL_URL`, with `renderSubdomainPolicy: enabled`. Actual deployment checks are recorded separately below. Automatic code deployment and Blueprint auto-sync are off. |
| Linux verification | [GitHub Actions](https://github.com/ansea09/ai-operations-manager/actions/workflows/ci.yml) installs the pins, checks the public package, runs the complete tests and builds/activates all 34 bodies. Inspect the actual result for the candidate Git commit; the workflow's existence is not a claim that a future run has passed. |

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

## Server-delivered usage guidance, 0.5.0

[OM.G05: Using AI Operations Manager](../corpus/en/overview/using-ai-operations-manager.md) becomes the canonical usage guide. It preserves the client skill's receiving-question, full-reading, bounded search recovery, applicability, evidence and authority rules, and adds explicit MCP argument and continuation instructions. The selected corpus now has 34 draft bodies plus eight planned bodies. The optional skill becomes a small bootstrap to the same guide; no local skill is required to retrieve or apply it through the server.

The implementation sends short startup guidance in initialization and the seven tool descriptions. Contextual hints accompany selected MCP responses as separate text content, leaving their structured application results unchanged. Full guidance remains a versioned corpus body, read through `read_section` after obtaining the active snapshot. The HTTP connection page describes the URL-only path and an explicit first-use prompt for clients that do not automatically retrieve the guide. This arrangement preserves the distinction between instructions delivered, instructions read and methods applied correctly.

The candidate requires source/contract tests, complete guide retrieval through both transports, snapshot-change and search-recovery checks, and a recorded assistant session without the Operations Manager skill. Local tests and an author-run model trial must remain identified separately. They do not establish two-client interoperability, an independent A/B/C result or universal model compliance. Record actual candidate results and the deployed revision before marking this increment verified on Render.

## Dual-domain hosting, 0.5.1

The deployed version configures `https://operationsmanagement.tools` and preserves `https://ai-operations-manager-e6nn.onrender.com` as an exact additional origin. The same bounded configuration supplies the application and MCP Host/Origin checks and the hostname middleware. It also admits the exact `www` origin for Render health probes; Render is configured to redirect public `www` requests to the root. `/connect` derives its MCP endpoint from the validated request Host; forwarded headers cannot substitute another origin. Both direct addresses use one process, one store and the same aggregate limits. The Blueprint keeps the Render subdomain enabled and resolves `AOM_RENDER_ORIGIN` from `RENDER_EXTERNAL_URL`.

Local verification passed **219 tests with no skips**. Added checks cover both admitted hosts, complete MCP initialization/tool calls, the address displayed by `/connect`, invalid or unconfigured aliases, forged forwarded headers, default and explicit ports, deduplication and startup/CLI propagation. Source-package, relation and application-contract checks passed. Render's authenticated Blueprint validator returned `valid: true`; validation did not apply the Blueprint or provision another service.

The application changes to 0.5.1; the corpus remains `aom-0.5.0-server-guidance`, snapshot `abc5c37db6256889edecf814a809bcbe3dc326cb9c770f5fb2e3eab049e91802`. A fresh build reproduced this snapshot, so this hosting change requires no edition promotion. Before the change, the hosted service ran 0.5.0 from public commit `3dc074fd7fb8f81a54a77f0010ccd80f6ad0b6a7`.

At candidate preparation on 29 November 2026, the custom domain still resolved to GoDaddy parking addresses. Adding the domain in Render and passing local tests do not establish public availability. DNS verification, a trusted TLS certificate and real HTTPS/MCP checks on both addresses were the domain-launch conditions. The [deployment guide](deployment.md#connect-the-custom-domain-without-replacing-the-render-address) records the settings and sequence.

The existing service deployed public commit `be16184000a2ffd1a87596d3c3087cd558f7330f` on 29 November 2026 at 01:14 MSK (28 November at 22:14 UTC), after [PR #6](https://github.com/ansea09/ai-operations-manager/pull/6) and its [successful CI run](https://github.com/ansea09/ai-operations-manager/actions/runs/46195423422). Real HTTPS checks on the Render address passed: five routes returned 200, initialization reported 0.5.1, all seven tools exposed the guide route, and all 34 complete canonical bodies matched the reviewed source hashes. Search, HTTP-to-HTTPS, the address-specific connection page, rejection of an unknown Origin and resistance to forged forwarded-host headers passed. The corpus snapshot remained unchanged. This first record establishes the Render deployment; the subsequent custom-domain acceptance is recorded below.

### Custom-domain acceptance, 29 November 2026

GoDaddy saved the root A record as `216.24.57.1`, TTL 600. The existing `www` CNAME to the root was retained. Render confirmed both names as verified at 01:23 MSK; local DNS resolved both to the new Render address. The early TLS checks still failed after DNS verification. The root domain first returned a TLS-verified health response at 01:26 MSK, illustrating why domain verification alone was insufficient.

The subsequent official-SDK check passed through `https://operationsmanagement.tools/mcp`: application 0.5.1, seven tools, the server-delivered G05 route, search and all 34 complete bodies with exact source hashes. All five website routes returned 200. The connection page showed `https://operationsmanagement.tools/mcp`, HTTP redirected to HTTPS, the unknown Origin was rejected with 403 and forged forwarded-host headers did not change the advertised endpoint. A fresh check on the Render address after domain verification passed the same checks and preserved its own endpoint. Both direct addresses reported the same unchanged snapshot above. These are observed deployment and transport results, not an additional end-user-client or method-effectiveness evaluation.

The separate `www` TLS check passed at 01:29 MSK: a normal HTTPS request to `https://www.operationsmanagement.tools/connect` returned 301 to the root-domain connection page, and following that redirect returned 200 with certificate verification enabled. This retained the existing `www` CNAME chain. Earlier TLS failures were preserved in the deployment evidence; no certificate checks were disabled. Chrome also opened the root-domain connection page and displayed the expected MCP endpoint and usage-guide instructions.

## Privacy and recovery check, 29 November 2026

Render listed a snapshot of the operating instance's 1 GB disk created on 28 November at 23:59:53 UTC. The operator verified the Hobby workspace plan, Starter instance in Oregon and log-stream lookups. The [privacy notice](privacy.md) records the scope of the seven-day log window and a public contact for general enquiries.

An isolated rehearsal used two real public editions, a stopped store and an archive with 76 files. All bytes and file modes matched after recovery into an empty directory. A previous cursor continued correctly. The client verified all 34 current texts, 33 after a controlled edition rollback and 34 after returning to the current edition. The rehearsal also checked a damaged archive, stale predecessor and a newer policy preventing activation. A separate on-host rehearsal copied the actual mounted store under a shared administration lock and restored the archive into a private temporary directory. The source inventory was stable across the copy. All 111 files in three editions matched byte-for-byte, the permission comparison passed including eight setgid directories, and all 34 active texts matched the deployed source. The temporary archive and restored tree were removed. Restore from a Render-managed snapshot, recovery on a replacement host and elapsed time to recover from a regional incident remain unmeasured.

## Remaining operating checks

1. Exercise a second distinct end-user MCP client. SDK and native Codex results do not establish compatibility with every client.
2. Recheck the published contact and logging facts after a workspace or provider change. Exercise the quota/health-check interaction on the actual host. Local rejection tests do not measure ingress behavior under load.
3. Verify recovery from a current, independently stored copy of the actual hosted store, including the latest withdrawal decisions. Disk-backed deployment includes an interruption; no zero-downtime or public availability claim is made.

[The deployment guide](deployment.md) gives the concrete commands, settings, exceptions and VPS fallback. [The privacy notice](privacy.md) records application behavior, the inspected Render configuration and the limits of that inspection. The app's 10-second body timer starts after ASGI headers exist; ingress must also control connection/slow-header behavior. Aggregate limits are not per-user fairness or DDoS protection, and worker capacity is not a hard CPU execution deadline.

The public reading layout is informed by [fpf.tools](https://fpf.tools/) and its [connection guide](https://fpf.tools/connect): English source texts, a human reader, a read-only MCP endpoint and source-edition visibility. AI Operations Manager is an independent project. Normal reading uses no OpenAI or other model API; client model usage and server hosting costs remain separate.

The preparation used FPF's distinction between check results, permission and performed publication (A.21, source revision `9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf`, current cached context) and the complex 2.0 work protocol. Neither the public-source grant nor passing local tests is treated as acceptance of an untested hosted service. Full v1 content, A/B/C evaluation and independent methodological acceptance remain outside this deployment preview.

© 2026 Anna Lubenchenko. [CC BY 4.0](../LICENSES/CC-BY-4.0.txt).


### Local verification of the server-guidance candidate

The complete suite passed **209 tests with no skips** using the pinned serving and authoring environment. Eight new SDK tests build and serve a source copy with the `skills/` directory absent. They check startup and tool-description routes to the guide, complete and partial canonical reads, HTTP and stdio, empty-search hints and recovery, old-snapshot rejection, changed-guide activation and rollback, missing-guide subsets, and the existing withdrawal/public-admission boundary. Structured results still equal the first JSON text block; contextual hints are separate MCP text content. Clients that consume only structured results can ignore those hints, so tool descriptions retain the guide route.

A bounded author-run development trial loaded the guide through MCP before choosing methods for three constructed requests. It distinguished an owned review queue from lost work, accepted a sufficiently grounded linter repair, and kept reported test success separate from established receiving acceptance. No local Operations Manager skill was read. The surrounding Codex environment still supplied personal instructions and a skill catalogue; this is not an isolated external API baseline or proof of compatibility with every cloud client.

The checks found and corrected two problems before release. G05 initially displaced the specialized G04 guide for `software search entry`; its recovery instruction now reads the known G04 directly, and the existing discovery regression passes. The development agent also exhausted search pages after finding adequate candidates; G05 now explains that a continuation cursor does not require exhausting the results. These changes preserve bounded search and source-reading obligations. Delivery of the text, observed behavior on these examples and field effectiveness remain separate claims.

The candidate edition is `aom-0.5.0-server-guidance`, snapshot `abc5c37db6256889edecf814a809bcbe3dc326cb9c770f5fb2e3eab049e91802`. Corpus metadata remains draft/public with method validation `not_run`. Source licensing/privacy checks, relation checks, application contracts and the optional skill validator passed. Hosted deployment must still be tied to the actual Git revision and public HTTPS checks; the earlier hosted records above retain their historical scope.
