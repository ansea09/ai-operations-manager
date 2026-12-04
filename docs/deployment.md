<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Deploying the public reading service

The Render web service serves the corpus and its search index from the same release. A replacement instance checks its edition, publication decision and reading path before receiving traffic. For a disk-backed installation, follow the [cutover procedure](render-cutover.md).

## Selected route and operating owner

| Option | Suitable operating arrangement | Prepared files |
| --- | --- | --- |
| Paid Render service — selected | Managed runtime without assigning a Linux administrator. Someone must still own cost, deployments, publication decisions, release backups, incidents and privacy settings. | [render.yaml](../render.yaml) |
| Linux VPS with Caddy and systemd — fallback | A named operator will maintain the OS, Python, TLS proxy, firewall, storage, backups and updates. This gives direct control over those settings. | [Caddyfile](../deploy/Caddyfile.example), [systemd unit](../deploy/aom.service.example), [environment file](../deploy/public.env.example) |

Each release includes its search index. The VPS files describe a persistent-store installation.

## Runtime contract

Both templates use Python 3.14.10 and the locked serving dependencies. Render runs the release builder at build time and supplies the resulting directory to the startup script. The VPS template builds and activates the selection in its persistent store. In that mode promotion of a different snapshot requires the observed predecessor in `AOM_EXPECTED_CURRENT`. A withdrawal from discovery permits exact reads while disabling search.

The [Python version file](../.python-version) also selects the interpreter in Source checks. An existing Render service can override that file with `PYTHON_VERSION`. Check the service setting before a planned upgrade. The release build stops with `python_version_mismatch` if the interpreter differs. For a rollback that rebuilds an older commit, restore its Python setting and serving pins together.

Start with a fresh virtual environment for MCP SDK 2.3.0. The SDK now uses `httpx2`. AOM continues to serve clients that use `initialize` and accepts `server/discover` from clients using protocol 2026-07-28. The scheduled reading probe retains its own pinned revision and interpreter for continuity.

| Variable | Meaning |
| --- | --- |
| `AOM_PUBLIC_ORIGIN` | Required exact HTTPS origin; no path, query or wildcard. The Render Blueprint sets `https://operationsmanagement.tools`. For another instance, supply its own origin. |
| `AOM_ADDITIONAL_ORIGINS` | Optional comma-separated exact HTTPS aliases. The Render Blueprint sets `https://www.operationsmanagement.tools`, including the redirect host in provider health checks. Empty list entries are rejected. |
| `AOM_RENDER_ORIGIN` | Optional single exact HTTPS alias. The Blueprint derives it from the same service's `RENDER_EXTERNAL_URL`, preserving automatic discovery of the assigned Render address. It uses the same validation as other origins; there is no wildcard exception. At most eight distinct origins across all three variables. |
| `AOM_STORE` | Absolute private directory. Release mode creates one temporary store per server process here. The VPS uses a persistent store. |
| `AOM_RELEASE_DIR` | Set to `.aom-release` on Render to start from the built snapshot. |
| `AOM_CURSOR_KEY_HEX` or `AOM_CURSOR_KEY_FILE` | Supply the same private 32-byte key as 64 hexadecimal characters to all instances. Choose exactly one source. |
| `AOM_RELEASE_POLICY_URL` | Stable operator-controlled HTTPS address for current publication decisions, independent of the application release. |
| `AOM_RELEASE_POLICY_RESERVE_URL` | Optional second HTTPS origin for [signed publication decisions](render-cutover.md#two-delivery-origins). In this mode both URLs serve signed copies. |
| `AOM_RELEASE_POLICY_VERIFY_KEY` | Ed25519 public key in lowercase hex. Configure it together with the reserve URL. |
| `AOM_FEEDBACK_EMAIL` | Optional public-facing mailbox for free questions. Set in the service environment when the recipient is ready to reply. See [author email](author-feedback.md) for setup and checks. |
| `AOM_FEEDBACK_14_DAY_REPLY` | Set to `1` on another installation to offer a reply within 14 calendar days of receipt. The official instance has this window for Anna’s configured mailbox. |
| `AOM_FEEDBACK_RECIPIENT`, `AOM_FEEDBACK_PUBLIC_REPO` | Recipient name and optional public GitHub repository for an independent installation. |
| `AOM_BIND` | `127.0.0.1` behind Caddy; `0.0.0.0` only behind the managed platform ingress. |
| `PORT` | Backend port: 8080 in the VPS template, 10000 in the Render template. |
| `AOM_EXPECTED_CURRENT` | Optional current snapshot hash for an intentional promotion. `none` can assert first activation; it does not bypass an existing store. |

The public process checks the selected public profile on every request, including after an active-snapshot change. The application boundary and MCP transport check the exact Host authority and any Origin header; trusted-host middleware checks the same configured hostnames. `/connect` selects its endpoint from the validated Host; forwarded headers cannot introduce another address. No wildcard domain is admitted. Direct CLI hosting supports repeated `--additional-origin` arguments together with `--public-origin`.

Each public process accepts up to 24 simultaneous user requests across the website and MCP, including all configured addresses. At most 16 may be first-page searches by situation. These places count toward the 24. When all 16 are busy, eight places remain available to other operations, including complete reads, searches by exact ID, title or section, and continuation pages. With no situation searches, readers can use all 24 places. The common rate is still 20 requests per second with a burst of 60.

The process classifies a search after receiving the bounded body and validating the MCP envelope. Free-text searches use the 16-place limit even with filters. Exact titles and headings are recognized using the latest verified, discoverable edition. Until that metadata is loaded, use an OM identifier for a direct lookup. Each worker rechecks the current edition and policy. Its search place stays occupied until the work finishes, including after client cancellation.

An excess situation search receives HTTP 503 with `Retry-After: 1` before dispatch. The caller can retry or use an exact ID or title. A full common quota returns HTTP 503, and exceeding the common request rate returns HTTP 429. Receiving an incomplete request body also occupies a common place. The eight places protect other operations from searches already admitted for processing. They do not reserve network connections or requests per second. These limits do not enable a model or change the edition.

`GET` and `HEAD /healthz` share a separate quota across all configured addresses. It admits one check at a time, replenishes one request per second and allows a burst of two. A dedicated worker checks the same live store and publication decision used by readers. In release mode it checks the expected snapshot, search index and canonical materials. It verifies a material again when its local file changes. Withdrawing all reading makes the edition unready. Withdrawing discovery alone preserves readiness for permitted direct reads.

`GET` and `HEAD` for the three packaged static assets (`/assets/library.css`, `/assets/mark.svg` and `/assets/connect.js`) are served from memory with SHA-256 `ETag` revalidation under a separate bounded quota (up to 16 concurrent asset requests, 60 requests per second, burst 120), so website asset loads do not consume the 24 reader slots or the 20 rps reader rate budget. Unknown `/assets/*` paths remain subject to the common reader quota and return 404. Uvicorn `limit_concurrency` is set to 48 in public mode so burst rejections and `/healthz` checks are handled by `PublicBoundary` rather than dropped ahead of it.

All routes share the host and origin checks, 64 KiB body limit, 10-second receive deadline, 8 KiB request target limit and 16 KiB header limit. These process-local bounds apply across configured addresses. Connections, CPU, storage and hosting ingress are shared resources. The application receive deadline begins after the HTTP server parses the headers. The Caddy template allows five seconds for header reads. Check ingress limits on the actual host. Scaling to multiple processes would multiply the local quotas.

## Test the release candidate before deployment

For new releases, use the [change-based check policy](release-checks.md) and the
reviewed scope-v2 operator workflow. It selects required AI cases from the actual
diff, runs the complete technical suite, and separates candidate quality from
public deployment checks. A route with no required AI cases still needs its
technical evidence and real MCP reads. Already-frozen version-1 runs retain the
full procedure below with their pinned controller.

1. Pin the full Git commit SHA intended for deployment. From a clean checkout of that commit, run `python -B scripts/check_public_package.py` and record the verified package content ID. Follow the [local setup](../README.md#install-and-run-locally) with the candidate's locked dependencies and a new, empty store outside the checkout. Build and activate the bundled public selection there. Record the snapshot returned by the build and connect the trial client only to this isolated candidate.
2. Before running the trials, record the questions, the behavior each answer must demonstrate, the errors that would fail it and the rule for accepting the candidate. Include cases that exercise the change and cases that must keep their existing behavior. Keep the criteria with the evaluator. Give each fresh assistant session the ordinary user question and access to the candidate MCP server, with no client skills, prior answers, suggested methods or preset search terms.
3. For each trial, retain the original question, the assistant's complete original answer and its MCP tool trace. Verify that the assistant called `get_corpus_status`, obtained the recorded snapshot, and read all of `OM.G05` with that snapshot in `expected_snapshot`. For software delivery or IT service questions, check which section it read, whether it recovered the conditions that affect the decision and whether the recipient can use the result. Check that it read the complete applicable method before using it. Honor any additional complete reads explicitly required by the frozen test. Grade the answer against the recorded criteria and cite the part of the answer that supports each judgment. Retain the evidence and judgments used for that release decision.
4. Promote only when all required trials pass on the recorded commit, content ID and snapshot. A failed trial, missing original answer or tool evidence, or a mismatch in any identifier blocks promotion. If the candidate changes, record the new identifiers and reselect the required checks under the applicable policy. Version-1 plans repeat the fresh trials. Scope-v2 plans retain only checks whose declared dependencies and environment still match. Complete this decision before setting the production predecessor or requesting any Render deployment.

## Deploy on Render

The [Blueprint](../render.yaml) uses manual code deployments. Select the plan and region for your installation in Render and check the proposed settings before applying them.

`AOM_PUBLIC_ORIGIN` is the explicit custom origin. `AOM_RENDER_ORIGIN` references this same web service through `fromService`, with `envVarKey: RENDER_EXTERNAL_URL`. Render resolves the assigned `https://…onrender.com` alias during Blueprint sync, so the operator does not need to guess it. This is a Blueprint-resolved value, not URL discovery by the application. Keep the reference's service name equal to the Blueprint service name if renaming it. `AOM_ADDITIONAL_ORIGINS` also admits the exact `www` origin because Render may use any verified custom hostname for a health probe. The Blueprint declares the root domain and `renderSubdomainPolicy: enabled`. [Self-referencing variables](https://render.com/docs/blueprint-spec#self-referencing-environment-variables), [built-in environment variables](https://render.com/docs/environment-variables), [official JSON Schema](https://render.com/schema/render.yaml.json).

1. Select the exact commit that passed the [candidate trials](#test-the-release-candidate-before-deployment). Check the proposed service, region, capacity and storage against the target installation.
2. For the existing service, update its configuration without creating another paid service. For a new installation, review the paid compute/disk configuration and replace the project-specific root and `www` domains with domains you control. A Render-only installation can omit `domains`, `AOM_ADDITIONAL_ORIGINS` and `AOM_RENDER_ORIGIN`, deriving `AOM_PUBLIC_ORIGIN` directly from `RENDER_EXTERNAL_URL` instead.
3. Use the build and start commands in the Blueprint. Configure the shared cursor secret and publish the edition decision before the deployment. `PYTHON_VERSION=3.14.10` selects the pinned runtime. [Python version setting](https://render.com/docs/python-version).
4. Verify that the full SHA selected for deployment matches the passing trial record. For an existing release-mode service, record the policy revision that admits the intended snapshot. Use the [Render preflight and deploy command](render-cutover.md#check-the-publication-decision-from-render-before-deploying) to confirm that the running instance sees that decision before submitting the commit. Then run the [hosted acceptance checks](#accept-the-actual-public-instance). Keep the actual environment and Blueprint declarations aligned: a later Blueprint sync can restore declared values. `RENDER_EXTERNAL_URL` remains the Render address. Deploy support for both exact origins before verifying the custom domain, so the health check continues to accept either Host.

### Connect a custom domain

Register the domain with the existing Render service. Follow [Render’s custom domain instructions](https://render.com/docs/custom-domains) and the instructions from the DNS provider. Configure the exact public origin and permitted aliases. Keep email and unrelated DNS records intact.

Confirm domain ownership, TLS and MCP discovery at every advertised address before giving the new address to readers.

## Portability fallback: VPS, Caddy and systemd

Use a Linux host with systemd and Caddy. Install Python 3.14.10 and Caddy through the host's maintained installation process; the template does not build Python or maintain the OS. Point the chosen hostname at the server and expose only the intended public TLS/HTTP ports and your restricted administration channel. Keep backend port 8080 private. Caddy can obtain and renew a public certificate for a reachable public DNS name. [Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https).

Place a checkout of the commit that passed the [candidate trials](#test-the-release-candidate-before-deployment) at `/opt/aom/app` and create its serving environment at `/opt/aom/venv`. Keep both owned by the deployment operator, not writable by the service user. Create an unprivileged `aom` user and group. From the checkout, the operator prepares these files:

```bash
python3.14 --version
sudo python3.14 -m venv /opt/aom/venv
sudo /opt/aom/venv/bin/python -m pip install -r /opt/aom/app/requirements-serving.lock
sudo /opt/aom/venv/bin/python -m pip check
sudo install -d -m 0755 /etc/aom
sudo install -m 0600 deploy/public.env.example /etc/aom/public.env
sudoedit /etc/aom/public.env
sudo install -m 0644 deploy/aom.service.example /etc/systemd/system/aom.service
```

Check that the first command reports exactly 3.14.10. Set the real public origin in `/etc/aom/public.env` before starting the service. The system unit creates persistent `/var/lib/aom` for that user, limits memory/CPU/tasks, keeps the source filesystem read-only and permits its state directory to remain writable. These are starting operating limits, not a load-test result. [systemd execution and state directories](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html), [resource controls](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html).

Use the Caddy template in a dedicated instance, replacing its hostname with the same value used in the origin. If the server already hosts other sites, merge the reviewed settings rather than replacing its whole configuration. The proxy preserves Host and uses Caddy's normal streaming behavior; no response buffer is configured. Caddy flushes event-stream responses immediately. [Reverse-proxy behavior](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy).

The template enables no access log and discards runtime logs, which can otherwise contain request details. It returns a fixed error message and bounds incoming header/body reads. Discarding diagnostics makes TLS/proxy failures harder to investigate; use service state, external health checks and constructed local reproductions. Do not enable raw request logging to diagnose a private query. [Access-log configuration](https://caddyserver.com/docs/caddyfile/directives/log), [global log and server options](https://caddyserver.com/docs/caddyfile/options).

After installing the reviewed Caddyfile at `/etc/caddy/Caddyfile`, validate the actual host configuration before enabling it:

```bash
sudo systemd-analyze verify /etc/systemd/system/aom.service
sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
sudo systemctl daemon-reload
sudo systemctl enable --now aom
sudo systemctl enable --now caddy
```

The supplied systemd unit restarts failures with a bounded retry window. It runs one Python process. Review host compatibility with its hardening options and inspect service state after a restart. [systemd service behavior](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html).

## Usage instructions and client updates

OM.G05 is part of the selected corpus and follows the same build, snapshot admission, complete-reading and rollback rules as the methods. A deployment that changes this guide changes the reading edition. The short MCP initialization instruction and tool descriptions tell clients how to retrieve it; they do not require a new MCP tool or a local skill file. Keep the eight-tool schema discoverable and verify both startup instructions and full guide retrieval through public HTTPS.

After deployment, refresh or reconnect clients that cache tool descriptions and start a new session if their existing context still holds the older guide. The optional skill only locates the server guide. Existing skill 0.1.0 installations retain their old embedded instructions until their owner replaces or removes them; a server deployment cannot modify client files. Clients that ignore the startup instruction can be asked explicitly to read OM.G05. Preserve that distinction in compatibility claims.

## Updates, withdrawal and recovery

For release-mode Render, use the [cutover and release procedure](render-cutover.md). For a persistent-store installation, record the deployed public Git revision, active snapshot, dependency pins, origin and current store disposition before a change. Retain the previous reviewed code and dependencies. For a forward release, complete the [isolated candidate trials](#test-the-release-candidate-before-deployment) before staging `AOM_EXPECTED_CURRENT` or deploying. If the bundled snapshot changes, read the active production hash again, set `AOM_EXPECTED_CURRENT` to that observed predecessor, then deploy the exact commit that passed. Use a maintenance window and run only one bootstrap process against the store. After success, clear that staged expectation so it does not serve as an implicit future promotion approval.

### Choose a recovery operation

| Failure | Operation | What to verify |
| --- | --- | --- |
| Application regression, healthy disk | Roll back to a compatible code revision and keep the mounted disk. | Confirm both exact HTTPS origins, health-check Host, dependency pins, active edition, current serving decisions and a full MCP read. |
| Wrong corpus edition, intact store | Use the operator CLI against the stopped store: `python -B -m aom rollback --store <store> --snapshot <target> --expected-current <observed-active>`. Start a revision whose bundled selection matches the target. | A stale predecessor or an activation prohibition must stop the change. Record the resulting generation and verify a known full body. |
| Lost or corrupt store | Recover the complete store into an empty, isolated directory and reconcile current operating decisions before serving it. | Verify the archive, file permissions, active history, indexes, cursor continuity, current policy and canonical bodies. |

Render's deployment rollback can reuse the earlier build, start command, health check and deployment-specific environment. The mounted disk and custom domains retain their current state. An older build can therefore fail on a newer edition or reject a domain that now receives traffic. If its saved environment is incompatible, redeploy the reviewed commit with deliberately selected compatible settings. Confirm the artifact is available and capture the forward recovery revision before starting. An API rollback preserves the current autodeploy setting. [Render deployment rollbacks](https://render.com/docs/rollbacks).

### Backup and isolated restoration

Render documents an encrypted disk snapshot every 24 hours with seven days of retention in the same region. In the disk's snapshot list, check the disk identity, size, mount and most recent creation time against the incident time. A provider disk restore replaces the entire live volume and discards subsequent changes. Stop public serving and arrange a maintenance window before any in-place restore. Retrieve a fresh snapshot key when acting, because the snapshot selection key returned by the API expires after 24 hours. Keep it out of logs and tickets. [Disk snapshots](https://render.com/docs/disks#disk-snapshots), [snapshot restore API](https://api-docs.render.com/reference/restore-snapshot).

For a portable backup, quiesce the application and all store writers. Archive the whole store, including hidden files, both current and retained snapshots, indexes, active history, `dispositions.json` and `.policy-required` when present, and `.cursor-key`. Retain the corresponding complete public Git revision, dependency lock, and intended deployment configuration. Keep a dated, authoritative record of current restrictions outside the disk. Protect the archive and that record with restricted access and encryption. Record and retain the archive digest separately. A source checkout or the internal `pack-release` format alone cannot recover the whole public instance.

1. Restore a trusted archive into a new private directory after checking its digest. Verify entry names, types and file hashes against the trusted inventory before setting any permissions. Safe extraction and a private umask can narrow directory modes. The Render rehearsal found eight directories carrying the setgid bit, which controls group inheritance for new files. Restore the recorded permission bits only within the new tree, with directories last, and compare modes again. Reject unexpected special files and executable privilege bits on files. Check ownership and ACLs separately when moving hosts or accounts. Keep the restored service isolated from visitors.
2. Compare the restored dispositions and marker with the latest independently held operator decisions. Apply any subsequent restrictions using the normal revision checks. If the current decisions cannot be established, keep the service closed. Never remove the policy marker or reset a disposition to make startup pass.
3. Start the matching revision with the restored path as `AOM_STORE`. Check `/healthz`, expected snapshot, MCP discovery, full canonical texts, a planned unavailable unit, and continuation of a pre-backup cursor for that edition. Compare both domain configurations before reopening traffic.
4. Record the recovery source and timestamp, observations, failures, service interruption and operator decision. Only times actually measured on the hosted recovery path can support a hosted recovery-time claim. Watch snapshot age and disk usage, and test an independent copy if the recovery objective includes loss of the hosting region.

## Accept the actual public instance

After deployment, compare the deployed Git SHA (from the Render deployment record or the VPS checkout) and the snapshot reported by the public service with the passing candidate record. Record the operator, the deployed identifiers and the checks performed. For a new hosted installation, complete the qualification below. For later releases, use the [change-based policy](release-checks.md), retain qualification evidence whose conditions still hold, and repeat the affected checks when hosting, privacy, recovery or client-compatibility conditions change. The routine MCP smoke does not replace a newly required interoperability or recovery qualification. See [Checking a published edition](launch-readiness.md) for the public reading checks.

1. Verify each configured HTTPS URL, certificate, HTTP-to-HTTPS behavior and absence of public access to the backend port. Confirm `/healthz`, `/status`, `/connect` and `/privacy` through each public address. Open each homepage as HTML, follow its `ai-catalog` link and read the URL from the inline MCP Server Card. Connect once using that URL and once using just the site address. Both calls to `get_corpus_status` must report the same snapshot. The advertised URL must use the host that served the catalog. Both public hosts must serve the same complete canonical body.
2. Inspect the reported snapshot and source revision. Search for a known pattern, read its complete text, check source/license attribution and confirm that a planned body is unavailable. The instance must refuse an internal fixture if its active pointer is changed.
3. Connect two distinct end-user MCP applications to `https://YOUR_HOST/mcp`; record their versions and actual discovery/search/full-read results. At least one acceptance session must have no Operations Manager skill loaded. Check that initialization and tool descriptions point to OM.G05, that the client actually reads that complete guide from the active snapshot, and that it applies a complete relevant method to an ordinary task without receiving preset search terms. Exercise a successful empty search, an irrelevant nonempty result and a changed-snapshot response separately. Record delivery of instructions and observed model behavior as different results. Official-SDK smoke tests alone do not establish this interoperability.
4. Exercise the request limits and incorrect Host/Origin behavior using constructed inputs. Check that query strings, bodies and client addresses do not enter application or proxy logs, and inspect provider-level settings separately.
5. Rehearse a restart, an approved public revision change and a rollback in the selected hosting mode. Verify that current withdrawal decisions survive and that interruption is understood.
6. Publish the actual operator contact, provider, region, logging/retention terms and incident/recovery responsibility. Complete the instance-specific details described in [Request privacy](privacy.md).

© 2026 Anna Lubenchenko. Documentation: [CC BY 4.0](../LICENSES/CC-BY-4.0.txt). Deployment configuration files: [MIT](../LICENSES/MIT.txt).
