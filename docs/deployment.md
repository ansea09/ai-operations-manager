<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Deploying the public reading service

The Render web service serves the English corpus from a snapshot built with each release. A new instance verifies its edition, serving decisions and reading path before receiving traffic. The service keeps its Oregon Starter plan and both existing public addresses. Operators migrating a disk-backed installation should follow the [cutover procedure](render-cutover.md) before applying the Blueprint.

## Selected route and operating owner

| Option | Suitable operating arrangement | Prepared files |
| --- | --- | --- |
| Paid Render service — selected | Managed runtime without assigning a Linux administrator. Someone must still own cost, deployments, publication decisions, release backups, incidents and privacy settings. | [render.yaml](../render.yaml) |
| Linux VPS with Caddy and systemd — fallback | A named operator will maintain the OS, Python, TLS proxy, firewall, storage, backups and updates. This gives direct control over those settings. | [Caddyfile](../deploy/Caddyfile.example), [systemd unit](../deploy/aom.service.example), [environment file](../deploy/public.env.example) |

The Render configuration uses one paid instance. Each release includes its search index. The VPS files describe the persistent-store installation. The existing Render service also owns the custom domain `operationsmanagement.tools`.

## Runtime contract

Both templates use Python 3.13.5 and the locked serving dependencies. Render runs the release builder at build time and supplies the resulting directory to the startup script. The VPS template builds and activates the selection in its persistent store. In that mode promotion of a different snapshot requires the observed predecessor in `AOM_EXPECTED_CURRENT`. A withdrawal from discovery permits exact reads while disabling search.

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

The default process-wide limits are 20 requests per second with a burst of 60, eight concurrent requests, 64 KiB request bodies, a 10-second receive deadline, 8 KiB request targets and 16 KiB headers. These are aggregate bounds across all configured addresses, not per-person quotas or a DDoS protection service. The application receive deadline bounds request-body collection after the HTTP server has parsed headers; it does not bound a slow TCP/header sender. The Caddy template separately allows five seconds for header reads. Render ingress header/time limits must be checked on the actual platform. Scaling to multiple workers would multiply process-local limits and is outside these templates.

## Test the release candidate before deployment

1. Pin the full Git commit SHA intended for deployment. From a clean checkout of that commit, run `python -B scripts/check_public_package.py` and record the verified package content ID. Follow the [local setup](../README.md#install-and-run-locally) with the candidate's locked dependencies and a new, empty store outside the checkout. Build and activate the bundled public selection there. Record the snapshot returned by the build and connect the trial client only to this isolated candidate.
2. Before running the trials, record the questions, the behavior each answer must demonstrate, the errors that would fail it and the rule for accepting the candidate. Include cases that exercise the change and cases that must keep their existing behavior. Keep the criteria with the evaluator. Give each fresh assistant session the ordinary user question and access to the candidate MCP server, with no client skills, prior answers, suggested methods or preset search terms.
3. For each trial, retain the original question, the assistant's complete original answer and its MCP tool trace. Verify that the assistant called `get_corpus_status`, obtained the recorded snapshot, and read all of `OM.G05` with that snapshot in `expected_snapshot`. For software delivery or IT service questions, verify that it then read all of `OM.G09`. Check that it read the complete applicable method before using it. Grade the answer against the recorded criteria and cite the part of the answer that supports each judgment. Keep trial material and individual judgments in the operator's restricted release record.
4. Promote only when all required trials pass on the recorded commit, content ID and snapshot. A failed trial, missing original answer or tool evidence, or a mismatch in any identifier blocks promotion. If the candidate changes, record the new identifiers and repeat the trials in fresh sessions. Complete this decision before setting the production predecessor or requesting any Render deployment.

## Deploy on Render

The [Blueprint](../render.yaml) selects `oregon`, `starter`, one instance, ephemeral local storage and manual code deployments. The official schema still accepts `starter`; the current plan table calls the small paid tier `0.5c-512mb`. Confirm the displayed plan and price before creating it. `autoDeployTrigger: 'off'` disables automatic code deployments.

`AOM_PUBLIC_ORIGIN` is the explicit custom origin. `AOM_RENDER_ORIGIN` references this same web service through `fromService`, with `envVarKey: RENDER_EXTERNAL_URL`. Render resolves the assigned `https://…onrender.com` alias during Blueprint sync, so the operator does not need to guess it. This is a Blueprint-resolved value, not URL discovery by the application. Keep the reference's service name equal to the Blueprint service name if renaming it. `AOM_ADDITIONAL_ORIGINS` also admits the exact `www` origin because Render may use any verified custom hostname for a health probe. The Blueprint declares the root domain and `renderSubdomainPolicy: enabled`. [Self-referencing variables](https://render.com/docs/blueprint-spec#self-referencing-environment-variables), [built-in environment variables](https://render.com/docs/environment-variables), [official JSON Schema](https://render.com/schema/render.yaml.json).

1. Select the exact commit that passed the [candidate trials](#test-the-release-candidate-before-deployment) in the [public repository](https://github.com/ansea09/ai-operations-manager). Confirm that the creation settings use Oregon. Render cannot change an existing service's region; moving later requires a new service and data migration. [Region changes](https://render.com/docs/regions).
2. For the existing service, update its configuration without creating another paid service. For a new installation, review the paid compute/disk configuration and replace the project-specific root and `www` domains with domains you control. A Render-only installation can omit `domains`, `AOM_ADDITIONAL_ORIGINS` and `AOM_RENDER_ORIGIN`, deriving `AOM_PUBLIC_ORIGIN` directly from `RENDER_EXTERNAL_URL` instead.
3. Use the build and start commands in the Blueprint. Configure the shared cursor secret and publish the edition decision before the deployment. `PYTHON_VERSION=3.13.5` selects the pinned runtime. [Python version setting](https://render.com/docs/python-version).
4. Verify that the full SHA selected for deployment matches the passing trial record. For an existing release-mode service, record the policy revision that admits the intended snapshot. Use the [Render preflight and deploy command](render-cutover.md#check-the-publication-decision-from-render-before-deploying) to confirm that the running instance sees that decision before submitting the commit. Then run the [hosted acceptance checks](#accept-the-actual-public-instance). Keep the actual environment and Blueprint declarations aligned: a later Blueprint sync can restore declared values. `RENDER_EXTERNAL_URL` remains the Render address. Deploy support for both exact origins before verifying the custom domain, so the health check continues to accept either Host.

### Connect the custom domain without replacing the Render address

Use the existing service's custom-domain settings to add `operationsmanagement.tools`. Render also adds `www.operationsmanagement.tools` as a redirect to the root; inspect the resulting records before adding anything twice. Keep the Render subdomain enabled. These aliases route through the existing service. [Render custom domains](https://render.com/docs/custom-domains).

For GoDaddy DNS without ALIAS/ANAME, replace the parked root A records with one `A` record named `@` pointing to `216.24.57.1`. Render's documented setup points a new `www` CNAME directly to `ai-operations-manager-e6nn.onrender.com`. This instance retains its existing `www` CNAME to `operationsmanagement.tools`; Render verified that chain after the root A record changed. Remove conflicting AAAA records only for those web hosts; retain unrelated mail, TXT and nameserver records. If CAA restrictions exist, use Render's documented certificate-authority requirements. Verify the domain in Render after saving DNS. [DNS instructions](https://render.com/docs/configure-other-dns), [certificate requirements](https://render.com/docs/custom-domains).

DNS verification and TLS readiness are separate checks. After verification, wait for a trusted certificate covering each hostname, then exercise HTTPS and MCP over both root-domain and Render addresses. Each `/connect` page must show its own `/mcp` URL. The `www` address redirects at Render's ingress; use either direct endpoint for MCP clients instead of relying on a client to follow redirects. For a rollback to code that only accepts one origin, restore its compatible origin environment and domain/health-check arrangement before deploying it.

Render forwards requests through its ingress to the configured port; the backend must bind to `0.0.0.0`. That backend port is not itself a public listener outside the platform. [Web-service binding](https://render.com/docs/web-services#port-binding).

Only the mounted disk persists across deploys. Render makes the disk available at runtime, not in build or pre-deploy commands; a disk-backed service runs one instance and has an interruption during redeployment. This configuration does not promise zero downtime. Keep an independent recovery plan for the store. [Persistent disk behavior](https://render.com/docs/disks).

Render health checks use a verified custom domain as Host when one exists, otherwise the `onrender.com` hostname. Include every verified domain on the service as an explicit origin, including `www`: do not assume that a provider's internal probe passes through its public redirect. Test `/healthz` through each direct address and verify the public `www` redirect after any domain change. The endpoint shares the application request budgets: saturation can produce 429 or 503 even while the process is running. Measure real Render probe and restart behavior under the intended traffic before treating the configuration as an availability guarantee. [Health-check behavior](https://render.com/docs/health-checks).

## Portability fallback: VPS, Caddy and systemd

Use a Linux host with systemd and Caddy. Install Python 3.13.5 and Caddy through the host's maintained installation process; the template does not build Python or maintain the OS. Point the chosen hostname at the server and expose only the intended public TLS/HTTP ports and your restricted administration channel. Keep backend port 8080 private. Caddy can obtain and renew a public certificate for a reachable public DNS name. [Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https).

Place a checkout of the commit that passed the [candidate trials](#test-the-release-candidate-before-deployment) at `/opt/aom/app` and create its serving environment at `/opt/aom/venv`. Keep both owned by the deployment operator, not writable by the service user. Create an unprivileged `aom` user and group. From the checkout, the operator prepares these files:

```bash
python3.13 --version
sudo python3.13 -m venv /opt/aom/venv
sudo /opt/aom/venv/bin/python -m pip install -r /opt/aom/app/requirements-serving.lock
sudo /opt/aom/venv/bin/python -m pip check
sudo install -d -m 0755 /etc/aom
sudo install -m 0600 deploy/public.env.example /etc/aom/public.env
sudoedit /etc/aom/public.env
sudo install -m 0644 deploy/aom.service.example /etc/systemd/system/aom.service
```

Check that the first command reports exactly 3.13.5. Set the real public origin in `/etc/aom/public.env` before starting the service. The system unit creates persistent `/var/lib/aom` for that user, limits memory/CPU/tasks, keeps the source filesystem read-only and permits its state directory to remain writable. These are starting operating limits, not a load-test result. [systemd execution and state directories](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html), [resource controls](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html).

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

After deployment, compare the deployed Git SHA (from the Render deployment record or the VPS checkout) and the snapshot reported by the public service with the passing candidate record. Record the operator, the deployed identifiers and the results of the checks below. The [launch record](launch-readiness.md) identifies checks performed on earlier revisions.

1. Verify each configured HTTPS URL, certificate, HTTP-to-HTTPS behavior and absence of public access to the backend port. Confirm `/healthz`, `/status`, `/connect` and `/privacy` through each public address. Open each homepage as HTML, follow its `ai-catalog` link and read the URL from the inline MCP Server Card. Connect once using that URL and once using just the site address. Both calls to `get_corpus_status` must report the same snapshot. The advertised URL must use the host that served the catalog. Both public hosts must serve the same complete canonical body.
2. Inspect the reported snapshot and source revision. Search for a known pattern, read its complete text, check source/license attribution and confirm that a planned body is unavailable. The instance must refuse an internal fixture if its active pointer is changed.
3. Connect two distinct end-user MCP applications to `https://YOUR_HOST/mcp`; record their versions and actual discovery/search/full-read results. At least one acceptance session must have no Operations Manager skill loaded. Check that initialization and tool descriptions point to OM.G05, that the client actually reads that complete guide from the active snapshot, and that it applies a complete relevant method to an ordinary task without receiving preset search terms. Exercise a successful empty search, an irrelevant nonempty result and a changed-snapshot response separately. Record delivery of instructions and observed model behavior as different results. Official-SDK smoke tests alone do not establish this interoperability.
4. Exercise the request limits and incorrect Host/Origin behavior using constructed inputs. Check that query strings, bodies and client addresses do not enter application or proxy logs, and inspect provider-level settings separately.
5. Rehearse a restart, an approved public revision change and a rollback in the selected hosting mode. Verify that current withdrawal decisions survive and that interruption is understood.
6. Publish the actual operator contact, provider, region, logging/retention terms and incident/recovery responsibility. Complete the instance-specific details described in [Request privacy](privacy.md).

© 2026 Anna Lubenchenko. Documentation: [CC BY 4.0](../LICENSES/CC-BY-4.0.txt). Deployment configuration files: [MIT](../LICENSES/MIT.txt).
