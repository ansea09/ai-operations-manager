<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Deploying the public reading service

This guide prepares one public instance of the English operations library: a website, connection instructions and a read-only MCP endpoint. Render is the selected hosting route. The VPS examples remain a portability fallback for an operator who later chooses to maintain Linux. Oregon, the smallest paid instance and a 1 GB disk are selected. Confirm the actual charge and operating owner before provisioning; creating the service and accepting the live deployment are separate steps. The repository contains deployable configuration; inspect the [launch record](launch-readiness.md) for checks actually performed on the hosted preview. Configuration alone does not prove that a new revision or client has been tested.

Use one application process and one persistent store. The corpus remains a source preview with 34 draft bodies and eight planned bodies. Hosting the reader does not complete v1, run the A/B/C evaluation or validate a management method. The [license scope](../LICENSING.md) and [third-party notices](../THIRD_PARTY_NOTICES.md) remain applicable when serving the texts.

## Selected route and operating owner

| Option | Suitable operating arrangement | Prepared files |
| --- | --- | --- |
| Paid Render service — selected | Managed runtime without assigning a Linux administrator. Someone must still own cost, deployments, the persistent store, incidents and privacy settings. | [render.yaml](../render.yaml) |
| Linux VPS with Caddy and systemd — fallback | A named operator will maintain the OS, Python, TLS proxy, firewall, storage, backups and updates. This gives direct control over those settings. | [Caddyfile](../deploy/Caddyfile.example), [systemd unit](../deploy/aom.service.example), [environment file](../deploy/public.env.example) |

The Render configuration selects Oregon, one smallest paid instance and a 1 GB disk. The VPS files document a possible later move, not a second service to create. Review the actual recurring price and responsible operator before provisioning. The first launch derives its hostname from Render; the example host `aom.example.org` used elsewhere is a placeholder.

## Runtime contract

Both templates run `python -B scripts/start_public.py` from the repository root with Python **3.13.5** and `requirements-serving.lock`. The bootstrap builds the bundled `selections/public.json`. For an empty store it activates that snapshot. If the same snapshot is active, startup checks its current permission to serve. Promoting a different bundled snapshot also requires permission to activate and `AOM_EXPECTED_CURRENT` equal to the observed active hash; a stale expectation fails. A `withdrawn_from_discovery` disposition still permits direct reads and activation while hiding discovery. Startup does not change a disposition to make a deployment pass.

| Variable | Meaning |
| --- | --- |
| `AOM_PUBLIC_ORIGIN` | Required exact HTTPS origin; no path, query or wildcard. The Render Blueprint derives it from this service's `RENDER_EXTERNAL_URL`. Set it explicitly for a custom domain or VPS, for example `https://aom.example.org`. |
| `AOM_STORE` | Required absolute persistent path outside the source checkout. |
| `AOM_BIND` | `127.0.0.1` behind Caddy; `0.0.0.0` only behind the managed platform ingress. |
| `PORT` | Backend port: 8080 in the VPS template, 10000 in the Render template. |
| `AOM_EXPECTED_CURRENT` | Optional current snapshot hash for an intentional promotion. `none` can assert first activation; it does not bypass an existing store. |

The public process checks the selected public profile on every request, including after an active-snapshot change. It checks the Host header and any Origin header against the configured origin. Its default process-wide limits are 20 requests per second with a burst of 60, eight concurrent requests, 64 KiB request bodies, a 10-second receive deadline, 8 KiB request targets and 16 KiB headers. These are aggregate bounds, not per-person quotas or a DDoS protection service. The application receive deadline bounds request-body collection after the HTTP server has parsed headers; it does not bound a slow TCP/header sender. The Caddy template separately allows five seconds for header reads. Render ingress header/time limits must be checked on the actual platform. Scaling to multiple workers would multiply process-local limits and is outside these templates.

## Deploy on Render

The [Blueprint](../render.yaml) selects `oregon`, `starter`, one instance, a 1 GB disk mounted at `/var/data` and manual code deployments. The official schema still accepts `starter`; the current plan table calls the small paid tier `0.5c-512mb`. Confirm the displayed plan and price before creating it. `autoDeployTrigger: 'off'` disables automatic code deployments.

`AOM_PUBLIC_ORIGIN` references this same web service through `fromService`, with `envVarKey: RENDER_EXTERNAL_URL`. Render resolves the assigned `https://…onrender.com` address during Blueprint sync, so the operator does not need to guess or enter it at creation. This is a Blueprint-resolved value, not URL discovery by the application. Keep the reference's service name equal to the Blueprint service name if renaming it. [Self-referencing variables](https://render.com/docs/blueprint-spec#self-referencing-environment-variables), [built-in environment variables](https://render.com/docs/environment-variables), [official JSON Schema](https://render.com/schema/render.yaml.json).

1. Select the reviewed branch or commit containing these deployment changes in the [public repository](https://github.com/ansea09/ai-operations-manager). Confirm that the creation preview uses Oregon. Render cannot change an existing service's region; moving later requires a new service and data migration. [Region changes](https://render.com/docs/regions).
2. Review the paid compute and disk configuration, then create the service through the Blueprint. For the first deployment, use the automatically assigned `onrender.com` HTTPS origin; purchasing a custom domain is unnecessary. Verify that the resolved `AOM_PUBLIC_ORIGIN` matches the service URL displayed by Render before accepting the deployment.
3. Keep the disk at `/var/data` and the store at `/var/data/aom-store`. The build command installs dependencies; the start command builds and activates the reading snapshot after the disk is mounted. `PYTHON_VERSION=3.13.5` selects the pinned runtime. [Python version setting](https://render.com/docs/python-version).
4. Manually deploy the reviewed revision and run the acceptance steps below. If a custom domain is introduced later, replace the `AOM_PUBLIC_ORIGIN` `fromService` binding in the Blueprint with an explicit `value` containing the new HTTPS origin. Coordinate that change with DNS and domain verification, sync the Blueprint, deploy, and repeat the host/health/client checks. `RENDER_EXTERNAL_URL` remains the `onrender.com` address; changing only the Dashboard environment value is insufficient because a later Blueprint sync can restore the declared binding.

Render forwards requests through its ingress to the configured port; the backend must bind to `0.0.0.0`. That backend port is not itself a public listener outside the platform. [Web-service binding](https://render.com/docs/web-services#port-binding).

Only the mounted disk persists across deploys. Render makes the disk available at runtime, not in build or pre-deploy commands; a disk-backed service runs one instance and has an interruption during redeployment. This configuration does not promise zero downtime. Keep an independent recovery plan for the store. [Persistent disk behavior](https://render.com/docs/disks).

Render health checks use a verified custom domain as Host when one exists, otherwise the `onrender.com` hostname. Configure one canonical hostname that agrees with `AOM_PUBLIC_ORIGIN`; additional verified domains can make that choice ambiguous. Test `/healthz` after any domain change. The endpoint shares the application request budgets: saturation can produce 429 or 503 even while the process is running. Measure real Render probe and restart behavior under the intended traffic before treating the configuration as an availability guarantee. [Health-check behavior](https://render.com/docs/health-checks).

## Portability fallback: VPS, Caddy and systemd

Use a Linux host with systemd and Caddy. Install Python 3.13.5 and Caddy through the host's maintained installation process; the template does not build Python or maintain the OS. Point the chosen hostname at the server and expose only the intended public TLS/HTTP ports and your restricted administration channel. Keep backend port 8080 private. Caddy can obtain and renew a public certificate for a reachable public DNS name. [Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https).

Place the reviewed public checkout at `/opt/aom/app` and create its serving environment at `/opt/aom/venv`. Keep both owned by the deployment operator, not writable by the service user. Create an unprivileged `aom` user and group. From the checkout, the operator prepares these files:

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

OM.G05 is part of the selected corpus and follows the same build, snapshot admission, complete-reading and rollback rules as the methods. A deployment that changes this guide changes the reading edition. The short MCP initialization instruction and tool descriptions tell clients how to retrieve it; they do not require a new MCP tool or a local skill file. Keep the seven-tool schema discoverable and verify both startup instructions and full guide retrieval through public HTTPS.

After deployment, refresh or reconnect clients that cache tool descriptions and start a new session if their existing context still holds the older guide. The optional skill only locates the server guide. Existing skill 0.1.0 installations retain their old embedded instructions until their owner replaces or removes them; a server deployment cannot modify client files. Clients that ignore the startup instruction can be asked explicitly to read OM.G05. Preserve that distinction in compatibility claims.

## Updates, withdrawal and recovery

For either host, record the deployed public Git revision, active snapshot, dependency pins, origin and current store disposition before a change. Retain the previous reviewed code and dependencies. Stop or redeploy the single service in a maintenance window; do not run two bootstrap processes against the same store. For a changed bundled snapshot, set `AOM_EXPECTED_CURRENT` to the current hash and perform one intentional deployment. After success, clear that staged expectation so it does not serve as an implicit future promotion approval.

A code rollback uses the previous reviewed public revision and its bundled selection with the same persistent store. It needs the same comparison against the current active hash. Rollback requires the target’s current activation permission. `unavailable` blocks serving and activation; `republication_blocked` permits existing direct reads but blocks activation. Discovery withdrawal alone does not block direct reading or activation. Deleting policy files or replacing the store to bypass an operator decision is not recovery. The internal `pack-release` format still does not package public-preview licensing assets. Keep the complete public source revision and the store needed for operation.

Back up the whole store while the process is stopped, including snapshots, active state, `dispositions.json`, `.policy-required` and the cursor-signing key. Restrict access to the backup. Preserve current withdrawal decisions when restoring; an older backup must not silently restore a withdrawn edition to availability. This project does not configure backup schedules or automatic deletion of old snapshots. Monitor disk usage and verify a recovery rehearsal before claiming recovery readiness.

## Accept the actual public instance

Use the [launch record](launch-readiness.md) to distinguish historical hosted checks from the candidate revision. Record the operator and actual results for changed behavior before accepting an updated instance:

1. Verify the canonical HTTPS URL, certificate, HTTP-to-HTTPS behavior and absence of public access to the backend port. Confirm `/healthz`, `/status`, `/connect` and `/privacy` through the public ingress.
2. Inspect the reported snapshot and source revision. Search for a known pattern, read its complete text, check source/license attribution and confirm that a planned body is unavailable. The instance must refuse an internal fixture if its active pointer is changed.
3. Connect two distinct end-user MCP applications to `https://YOUR_HOST/mcp`; record their versions and actual discovery/search/full-read results. At least one acceptance session must have no Operations Manager skill loaded. Check that initialization and tool descriptions point to OM.G05, that the client actually reads that complete guide from the active snapshot, and that it applies a complete relevant method to an ordinary task without receiving preset search terms. Exercise a successful empty search, an irrelevant nonempty result and a changed-snapshot response separately. Record delivery of instructions and observed model behavior as different results. Official-SDK smoke tests alone do not establish this interoperability.
4. Exercise the request limits and incorrect Host/Origin behavior using constructed inputs. Check that query strings, bodies and client addresses do not enter application or proxy logs, and inspect provider-level settings separately.
5. Restart with the persistent store, then rehearse an approved public revision change and rollback. Verify that current withdrawal decisions survive and that interruption is understood.
6. Publish the actual operator contact, provider, region, logging/retention terms and incident/recovery responsibility. Complete the instance-specific details described in [Request privacy](privacy.md).

© 2026 Anna Lubenchenko. Documentation: [CC BY 4.0](../LICENSES/CC-BY-4.0.txt). Deployment configuration files: [MIT](../LICENSES/MIT.txt).
