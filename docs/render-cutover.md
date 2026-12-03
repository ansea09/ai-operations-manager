# Rolling out the public library on Render

The application release contains the corpus and its SQLite search index. Render starts a replacement instance while the current instance serves requests. Each process verifies the packaged snapshot against the release selection, obtains the current publication decision and uses a private temporary store. The readiness endpoint exercises a known search and a complete canonical read for the expected edition. Check the domains and service selected for the migration. [Render deploy sequence](https://render.com/docs/deploys#zero-downtime-deploys) and [health checks](https://render.com/docs/health-checks).

## Publication decisions and cursors

Maintain a small JSON file on a dedicated operator-controlled HTTPS branch or endpoint that survives application rollback. Keep its URL fixed across releases. The service needs read access. Operators update the record through their own authenticated accounts. Publish only the technical snapshot identifiers, disposition and optional replacement. Keep the supporting decisions, backup and cursor key in restricted storage.

For example, replace the placeholder below with the actual snapshot SHA-256, verified against the release artifact and current admission decisions.

```json
{
  "format": "aom-publication-control-v1",
  "revision": 1,
  "editions": {
    "<snapshot SHA-256>": {"disposition": "available", "replacement": null}
  }
}
```

An unlisted snapshot cannot start. The dispositions use the existing admission rules. A withdrawal from discovery continues to allow exact reads. Republication blocked prevents a new activation. Unavailable stops serving the edition. A corrected edition identifies its replacement. Preserve the previous decisions when changing a record. Use a new, increasing revision, compare the branch head before writing and never force-push it. Retain the policy history. A change to an application commit has no power to undo a subsequent withdrawal.

The server caches a successful policy read for at most 30 seconds per process. Allow for source publication and network propagation. When refresh fails, requests requiring a decision fail closed until the source recovers. Monitor this dependency alongside the application. For an urgent change, verify the effective behavior on each public address. Routinely test that withdrawing discovery retains authorized direct access. A service pinned to an obsolete policy URL would break the rollback guarantee.

At startup, the instance waits for its own snapshot's publication decision before activation or opening the HTTP listener. Transient transport failures, HTTP 408/429/500/502/503/504 and an unlisted snapshot are retried within a 60-second budget. Requests use a five-second timeout, shortened to the remaining budget; pauses increase from one to two, four and then eight seconds. Each attempt bypasses the process cache and adds a fresh CDN query key. It retains the last observed revision so a retry cannot accept an older or inconsistently rewritten decision. This tolerates short source outages and delayed publication without requiring a new Render deployment. It does not guarantee recovery from a longer outage or a source that keeps returning stale data.

An explicit activation or serving prohibition, invalid policy document, conflicting revision, missing or invalid policy URL, failed TLS certificate verification or other HTTP error stops startup immediately. A retry never substitutes a local approval, an expired permit or an empty policy. Runtime refresh keeps its existing two-second timeout and fail-closed behavior; startup waiting does not extend the lifetime of a running instance's permit.

Inspect the structured startup log before repeating a failed deployment. `startup_retry` names the reason, snapshot, attempt and next delay. `startup_refused` names the failed phase and reason, without exception text, credentials or filesystem paths. `publication_policy` distinguishes a missing decision (`policy_snapshot_unlisted`, visible in retry records), transport errors, an explicit prohibition (`policy_activation_forbidden`) and a revision conflict (`policy_revision_conflict`). `policy_startup_deadline_exceeded` means the retry budget was exhausted; use the preceding retry records to find the underlying condition. Other phases identify configuration, cursor key, release artifact, staging store, activation, persistent-store preparation or listener setup. A failed artifact or key check requires correcting that input; a new deployment alone does not correct it. Keep these records with the exact deploy ID and commit. A generic `startup_refused` from an older version cannot establish which of these conditions occurred.

Set the private pagination key on each instance from the same Render secret. Preserve the current 32-byte key when migrating. Newly generated keys belong to independent test installations. Pagination across replacement instances is supported for the same snapshot and compatible cursor rules. On an edition change, a client receiving snapshot_mismatch obtains the active snapshot and restarts the affected operation.

### Two delivery origins

The optional replicated mode distributes the same edition decisions to two read-only HTTPS origins. An operator commits `policy.json` once to the writable `aom-publication-control` branch. Two delivery workers fetch that branch independently and sign their copies using the operator's Ed25519 key. AOM needs only the public key. The decision still applies to an edition, including its exact historical citation links. The public receipt identifies the decision's revision and content hash across both origins.

Choose two separately available read/write paths and one writable decision repository accessible during the planned outage. Give each origin an authenticated, atomic HTTPS PUT for one object and an HTTPS GET for the resulting public object. The issuer uses a direct URL and accepts a successful PUT with status 200, 201 or 204. Use a private worker host with a synchronized clock, authenticated Git reads, and one persistent state directory and write credential per destination. An outage of the repository or both delivery workers eventually closes reading when the last signed decisions expire.

1. Outside the source tree, run `python -B scripts/publish_policy.py keygen --key "$ISSUER_KEY"` once. Retain the owner-only signing key on the trusted worker host and record the printed public key. Use a dedicated key for each authority and environment.
2. Run one supervised instance of the following command per origin, each with its own state directory and destination. Supply the destination's write credential to its worker through `AOM_POLICY_WRITE_TOKEN` when the destination uses bearer authentication. Configure the object for atomic replacement and restrict write access to its issuer.

   ```bash
   python -B scripts/publish_policy.py deliver --repository "$POLICY_REPOSITORY" \
     --state-dir "$WORKER_STATE" --key "$ISSUER_KEY" --destination "$WRITE_URL"
   ```

   Each worker confirms the current branch at the writable authority every ten seconds. Its persistent Git reference records the last accepted commit. A failed fetch, a backwards history or a conflicting revision prevents renewal. A frozen checkout is unsuitable as an authority. Use `--once` for a single delivery.
3. Check that both origins return fresh signed decisions for the intended snapshot. Set `AOM_RELEASE_POLICY_URL` to the first signed object, `AOM_RELEASE_POLICY_RESERVE_URL` to the second and `AOM_RELEASE_POLICY_VERIFY_KEY` to the printed public key. Configure the three values together. Sites using the original single URL continue to serve the v1 policy document. If the writable authority is outside the usual GitHub repository, set `AOM_OPERATOR_POLICY_REPOSITORY` on the machine running the release preflight.
4. Rehearse a switch with the primary origin offline. From one operator push, time how long the other origin takes to receive an edition withdrawal and when the site's historical link and MCP guidance stop offering it. Verify complete reads in the active edition throughout. For rollback to a single-source application, first confirm the legacy v1 endpoint is updated by the current authority and enforces its latest withdrawals. Rolling back the code cannot establish that fact.

The 30-second validity starts before the worker fetches the decision. A delayed delivery or a repeated GET cannot renew it. Keep issuer and reader clocks synchronized. If the reader starts with a fast clock or its clock jumps ahead while serving, it can resume on a newer signed decision after its clock is corrected. A permit that appeared nearly expired on the first read keeps its short deadline. The reader keeps its last policy revision and observed expirations, and uses signed issue times to check later renewals without restarting. A slow or unavailable primary, an expired signed copy or a copy older than the revision already seen allows a reserve read within the request's existing timeout budget. A definitive denial applies immediately on acceptance. A bad signature, conflicting content at an accepted revision or failed TLS verification closes the read. Monitor each worker's delivery result, revision and absolute expiration. A successful HTTP GET alone cannot establish freshness.

## First migration from a Render disk

1. Record the current service ID, both direct hostnames, exact Git commit, disk ID, active and previous snapshots, disposition revision and deployment settings. Keep an independently restorable encrypted copy of the entire disk store, including its hidden files, history, indexes and cursor key. Coordinate administrative writes during backup. Recheck the state immediately before cutover. Follow the [portable restoration procedure](deployment.md#backup-and-isolated-restoration). Keep secrets and backup material out of Git and build artifacts.
2. Restore to an isolated store. Verify the retained snapshots and current operating decisions. Create the shared publication record for the current and intended rollback editions from that verified state. Retain restrictions and the approval history. Confirm a query cursor issued on the running edition can continue on the restored edition.
3. Build the candidate and rehearse on a separate temporary diskless web service in the same region and plan. Give that service its own hostname and test key. Run MCP initialization, discovery, search and complete reading. Carry a cursor across two deployments of the same edition. Sample the endpoint throughout an update and a rollback. Record the old and new deploy IDs, exact snapshots, sampled failures and longest observation gap. Keep production on its original service ID.
4. On the original service, stage the release-mode configuration and an exact approved commit. Keep the old disk as a recovery source while verifying the process uses the build artifact and ephemeral store. Confirm both public hostnames, the restored cursor and the current publication decision. During this first transition Render still applies disk-backed deployment behavior. Arrange an acceptable switch window or an independently routed fallback for clients that require uninterrupted access during the migration itself.
5. Render exposes permanent disk deletion. Omitting the disk from a Blueprint does not prove detachment. Verify the production backup, independent restoration, staging rehearsal, working release-mode deployment, forward recovery path and current resource identity before authorizing that deletion. Verify the service details afterwards. Keep both hostnames attached to this service.
6. Repeat a rolling deployment on the diskless production service with probes for both URLs. Record real MCP operations throughout and distinguish unobserved intervals from successful samples. Keep the independent backup. Remove or suspend the temporary service when the rehearsal is complete. [Render disk limits](https://render.com/docs/disks#disk-limitations-and-considerations).

## Check the publication decision from Render before deploying

For each release to the existing service, test the candidate, publish its snapshot in the independent publication record and record the revision that admits it. The operator and Render can receive different copies of that record during propagation.

From a clean checkout of the approved Git commit, use an authenticated GitHub CLI and Render CLI. Set `AOM_SERVICE_ID` to the target service ID, `AOM_COMMIT` to the full approved Git SHA and `AOM_POLICY_REVISION` to the policy revision that admitted the candidate. Run the preflight on its own to see whether Render is ready.

```sh
python -B scripts/deploy_render.py --service "$AOM_SERVICE_ID" \
  --commit "$AOM_COMMIT" --min-revision "$AOM_POLICY_REVISION"
```

The command builds the corpus snapshot from that checkout and checks that the published decision permits both activation and serving. It asks the running Render service for `GET /ops/publication-policy`. This read-only route returns the revision and SHA-256 of the policy document the instance currently accepts. The command compares both values with the operator's copy. An older revision can mean that the decision is still propagating. A document with the same revision and a different digest requires investigation.

### Admit the candidate and deploy it once

New scope-v2 releases follow the [change-based check policy](release-checks.md).
The controller runs a real public MCP smoke for every deployment and repeats AI
scenarios when the frozen change plan requires them. The descriptions of identical
candidate/public suites below still apply to legacy version-1 plans and the broad
scope-v2 route. Keep a running release on its original immutable controller.

Keep Render automatic deployments off. Run the release command from a macOS operator workstation with the operator’s release controller, the corrected URL-only client runner and its Codex runtime. The read-only publication preflight above runs independently.

Install the trusted release controller before the first release. Check out its **reviewed full Git commit** in a dedicated, clean worktree. Create `~/.config/ai-operations-manager/release-controller.json` with the absolute resolved path to that checkout's `scripts/release_client_gate.py` and its commit. If you use `XDG_CONFIG_HOME`, create the `ai-operations-manager` directory there. The directory and the file must belong to the operator, with write access limited to the owner. For example:

```json
{"path":"/absolute/operator/checkout/scripts/release_client_gate.py","revision":"<full reviewed Git commit>"}
```

Keep the pinned checkout available through the public trial. Updating this installation is a separate operator action after reviewing the new controller. The release command checks the pinned revision, tracked script and clean source. An optional `--trial-controller` argument must match the installation. Store the trial directory outside both source repositories with access limited to its operator. It holds the frozen scenarios, exact candidate identity, first answers and the review.

Start the rollout probe below. With the candidate trials complete and reviewed, submit the release:

```sh
python -B scripts/deploy_render.py --service "$AOM_SERVICE_ID" \
  --commit "$AOM_COMMIT" --min-revision "$AOM_POLICY_REVISION" \
  --trial-run "$AOM_TRIAL_DIR" --deploy
```

The controller must admit this exact commit and rebuilt snapshot for this service. The command checks main, the Render queue and publication policy, checks the same approval again, then saves its submission intent before requesting the commit once. It waits for Render to report that specific deploy ID and commit live. It records the first live observation and passes it to the controller to run the frozen scenarios against `https://operationsmanagement.tools/mcp` using the isolated client. It records `public_verified` when the public receipt matches the candidate plan, deploy ID, live observation, commit, snapshot and service, and the same deployment is still live.

If public answers await review, complete the review in the operator’s trial directory and resume. Resume after an interruption, wait timeout or uncertain create response with the same checkout, run directory and release arguments:

```sh
python -B scripts/deploy_render.py --service "$AOM_SERVICE_ID" \
  --commit "$AOM_COMMIT" --min-revision "$AOM_POLICY_REVISION" \
  --trial-run "$AOM_TRIAL_DIR" --resume
```

Resume reads the existing submission and its first public answers. When no deploy ID was returned, it compares Render history with the pre-submission history and requires exactly one new deployment for this commit. An ambiguous or missing match stops recovery. Retain `render-deployment.json` with the trial results. A per-service lock and reservation under `$XDG_STATE_HOME/aom-render-releases` (default `~/.local/state/aom-render-releases`) serialize runs on the operator machine, including time spent waiting for public review. The reservation holds the authoritative submission and first live observation. Resume reconstructs the run-directory copy from that record. A confirmed terminal Render failure or successful public verification releases the reservation. If a confirmed public regression requires a corrective release, record the failed public review, coordinate with the release owner, confirm the actual service, deploy and queue, then retire the matching `<service-id>.pending` reservation under the service lock. Preserve the original run and use a fresh candidate and plan for the correction. Operators sharing a service across machines must coordinate ownership of the release window.

### Historical migration for a service predating the policy receipt

An instance running a version that predates the receipt route returns HTTP 404. For that transition, open the existing service's **Shell** in the Render dashboard. In the command below, substitute the snapshot from the tested build and the revision of its published decision. Run it in the current instance immediately before submitting the approved commit.

```sh
python -B - CANDIDATE_SNAPSHOT POLICY_REVISION <<'PY'
import sys
from aom.admission import FLAGS
from aom.common import canonical_bytes, sha256_bytes
from aom.release_policy import _current

snapshot, minimum = sys.argv[1:]
policy = _current(refresh=True, timeout=5)
decision = policy["editions"][snapshot]
serve, _, activate = FLAGS[decision["disposition"]]
if policy["revision"] < int(minimum) or not (serve and activate):
    raise SystemExit("This instance cannot confirm the release.")
print(snapshot, policy["revision"], sha256_bytes(canonical_bytes(policy)))
PY
```

Compare the printed revision and digest with the current operator decision. The digest is SHA-256 over the parsed policy serialized by `aom.common.canonical_bytes`. The original migration required a successful command and all three values to match the release record. For a service that already provides the receipt route, an unexpected 404 stops the automated release. Restore that route before submitting a candidate.

## Later releases and rollback

The replacement instance checks permission again at startup. The policy may have changed since preflight, or the replacement may read it through a different cache. Keep the same cursor secret, both hostnames and TLS settings. If the replacement fails before readiness, the healthy instance continues serving while the operator inspects the candidate.

From a monitoring host with the locked serving dependencies installed, start the probe before triggering the deployment and continue until the new instance has served requests on both addresses. For example, sample for ten minutes with:

```sh
python -B scripts/probe_rollout.py --duration 600 --interval 3 \
  --url https://operationsmanagement.tools/mcp \
  --url https://ai-operations-manager-e6nn.onrender.com/mcp
```

The JSON Lines output records timestamps, endpoint, operation and outcome. Each sample opens a fresh HTTP client and separately measures MCP initialization, tool discovery (`tools/list`), the active edition, a search for the usage guide and the digest of its complete text. Discovery is explicit because the pinned SDK otherwise fetches the tool list inside the first successful `call_tool`: that combined duration or failure cannot be attributed to `get_corpus_status` alone. The probe consumes the bounded HTTP 202 response to the initialization notification so the SDK can reuse the connection for subsequent requests. A snapshot change permits one retry against a newly acquired edition. Keep the log with the exact Render deploy IDs and inspect failed samples and gaps. Increase the observation window if the deployment is still in progress.

For a failed operation, inspect `timeout_kind` and `http_requests`. The latter records allowlisted RPC/tool names, HTTP status when received, elapsed time, the last observed transport phase and phase durations. It keeps no arguments, response bodies, arbitrary headers or exception text. `connect_tcp` includes name resolution; `start_tls` measures the TLS handshake; `receive_response_headers` includes the network, provider ingress and server wait, so it is not an application execution measurement. When interrupted, the phase elapsed time describes the observation at the deadline. A missing HTTP record means no HTTP request was observed by the hook; it does not establish a server outage.

The default seven-second MCP response deadline includes connection establishment and TLS after the SDK has queued the RPC. The same number also configures HTTP connect/read/write/pool timeouts; those phase limits are not additional time beyond the MCP deadline. A six-second handshake can therefore leave less than one second for the response. Keep the threshold explicit when comparing runs. Raising it changes the availability test and cannot establish that network delays were repaired. Ordinary failures remain failures, without automatic retry; skipped dependent operations are not successes. Compare a cold connection with subsequent calls on that connection, and use an independent monitoring location when distinguishing the monitoring host's network path from a service-wide failure. Provider logs and metrics must refer to the same observation window. A later successful sample does not erase a failed one.

For rollback, choose a tested release-mode deployment whose snapshot still permits activation under the current policy. Check origins, secret configuration, the policy URL and availability of the target artifact. Render restores several deploy-specific settings. An older disk-dependent command requires the archived disk-store recovery path. Verify the actual deploy and run search and full read after switching. [Render rollback semantics](https://render.com/docs/rollbacks).

Size redundancy for the availability requirements of your installation.

For separate client-path and independent-network observations, bounded operational retries and an explicit local stdio reserve, see [MCP client resilience](client-resilience.md). The default probe remains diagnostic; endpoint summaries preserve first-attempt failures even when an operational retry succeeds.
