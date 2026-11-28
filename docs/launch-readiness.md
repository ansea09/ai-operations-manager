# Public source and deployment readiness

Version 0.4.0 deployment preview · 28 November 2026.

The [public repository](https://github.com/ansea09/ai-operations-manager) exists, and Render is the selected first hosting route. This edition prepares its launch. No paid service, custom domain or live public MCP endpoint has been provisioned by this work. The ready source package and a running, accepted internet service are different deliverables.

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
| Local implementation checks | 184 tests passed with no skips on Python 3.13.5/macOS arm64, using MCP SDK 1.30.0 and the declared serving/authoring pins. This is implementation and transport evidence, not practitioner acceptance. |
| SDK advisory repair | The 1.26.0 advisory results were mapped to eight unique reports and the compatible 1.30.0 pin was installed and tested. Its exact OSV query returned no matches at the recorded check. [Detailed dependency record](dependency-review.json). |
| Public package checks | Explicit path/hash/license list, local-link and generic credential/path checks, exact source-tree verification. Refresh updates only declared records; it does not admit new files by directory discovery. |
| Render configuration | Blueprint validated against the official Render JSON Schema. Oregon, one smallest paid instance, persistent 1 GB disk and manual deployments. `AOM_PUBLIC_ORIGIN` references the same service's `RENDER_EXTERNAL_URL`; no manual hostname input is required. No resource was created. |
| Linux verification | [GitHub Actions](https://github.com/ansea09/ai-operations-manager/actions/workflows/ci.yml) installs the pins, checks the public package, runs the complete tests and builds/activates all 33 bodies. Inspect the actual result for the candidate Git commit; the workflow's existence is not a claim that a future run has passed. |

The public adapter was also exercised as a real local HTTP process, using the configured public Host and the official SDK. Complete canonical bodies were compared with their selected files. That checks the application boundary; it does not exercise public DNS, Render's ingress, a publicly trusted TLS certificate or an external end-user application.

## Remaining conditions for the Render launch

1. The selected [Blueprint](../render.yaml) uses Oregon, one `starter` / `0.5c-512mb` paid instance and a 1 GB disk. Confirm the displayed charge and identify the operating owner before provisioning; no paid resource has been created.
2. Create the service when provisioning is authorized. Verify that the Blueprint-resolved `AOM_PUBLIC_ORIGIN` matches its actual assigned `onrender.com` URL; a purchased domain is optional. Keep the persistent disk and one-process contract. A later custom domain requires replacing the Blueprint origin binding as described in the deployment guide.
3. Record the exact deployed Git commit and snapshot. Test HTTPS, readiness, unsupported Host/Origin requests, the full corpus and planned-body responses through the real ingress.
4. Test two distinct end-user MCP clients, including discovery, search, complete reading and snapshot reporting. Official-SDK tests are a separate kind of evidence.
5. Check provider/proxy logs and retention, publish the actual operator contact and region, and exercise the quota/health-check interaction. `/healthz` shares capacity and can return 429/503 under load; the provider's response to those results needs measurement.
6. Rehearse restart, an intended edition update, rollback and recovery from the persistent-store backup. Retain current withdrawal decisions. Disk-backed deployment includes an interruption; no zero-downtime or public availability claim is made.

[The deployment guide](deployment.md) gives the concrete commands, settings, exceptions and VPS fallback. [The privacy notice](privacy.md) distinguishes application behavior from still-unverified provider practices. The app's 10-second body timer starts after ASGI headers exist; ingress must also control connection/slow-header behavior. Aggregate limits are not per-user fairness or DDoS protection, and worker capacity is not a hard CPU execution deadline.

The public reading layout is informed by [fpf.tools](https://fpf.tools/) and its [connection guide](https://fpf.tools/connect): English source texts, a human reader, a read-only MCP endpoint and source-edition visibility. AI Operations Manager is an independent project. Normal reading uses no OpenAI or other model API; client model usage and server hosting costs remain separate.

The preparation used FPF's distinction between check results, permission and performed publication (A.21, source revision `9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf`, current cached context) and the complex 2.0 work protocol. Neither the public-source grant nor passing local tests is treated as acceptance of an untested hosted service. Full v1 content, A/B/C evaluation and independent methodological acceptance remain outside this deployment preview.

© 2026 Anna Lubenchenko. [CC BY 4.0](../LICENSES/CC-BY-4.0.txt).
