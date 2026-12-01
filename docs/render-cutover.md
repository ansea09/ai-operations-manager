# Rolling out the public library on Render

The application release contains the corpus and its SQLite search index. Render starts a replacement instance while the current instance serves requests. Each process verifies the packaged snapshot against the release selection, obtains the current publication decision and uses a private temporary store. The readiness endpoint exercises a known search and a complete canonical read for the expected edition. Keep the existing Render service, region, custom domains and enabled Render subdomain when migrating. [Render deploy sequence](https://render.com/docs/deploys#zero-downtime-deploys) and [health checks](https://render.com/docs/health-checks).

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

Set the private pagination key on each instance from the same Render secret. Preserve the current 32-byte key when migrating. Newly generated keys belong to independent test installations. Pagination across replacement instances is supported for the same snapshot and compatible cursor rules. On an edition change, a client receiving snapshot_mismatch obtains the active snapshot and restarts the affected operation.

## First migration from a Render disk

1. Record the current service ID, both direct hostnames, exact Git commit, disk ID, active and previous snapshots, disposition revision and deployment settings. Keep an independently restorable encrypted copy of the entire disk store, including its hidden files, history, indexes and cursor key. Coordinate administrative writes during backup. Recheck the state immediately before cutover. Follow the [portable restoration procedure](deployment.md#backup-and-isolated-restoration). Keep secrets and backup material out of Git and build artifacts.
2. Restore to an isolated store. Verify the retained snapshots and current operating decisions. Create the shared publication record for the current and intended rollback editions from that verified state. Retain restrictions and the approval history. Confirm a query cursor issued on the running edition can continue on the restored edition.
3. Build the candidate and rehearse on a separate temporary diskless web service in the same region and plan. Give that service its own hostname and test key. Run MCP initialization, discovery, search and complete reading. Carry a cursor across two deployments of the same edition. Sample the endpoint throughout an update and a rollback. Record the old and new deploy IDs, exact snapshots, sampled failures and longest observation gap. Keep production on its original service ID.
4. On the original service, stage the release-mode configuration and an exact approved commit. Keep the old disk as a recovery source while verifying the process uses the build artifact and ephemeral store. Confirm both public hostnames, the restored cursor and the current publication decision. During this first transition Render still applies disk-backed deployment behavior. Arrange an acceptable switch window or an independently routed fallback for clients that require uninterrupted access during the migration itself.
5. Render exposes permanent disk deletion. Omitting the disk from a Blueprint does not prove detachment. Verify the production backup, independent restoration, staging rehearsal, working release-mode deployment, forward recovery path and current resource identity before authorizing that deletion. Verify the service details afterwards. Keep both hostnames attached to this service.
6. Repeat a rolling deployment on the diskless production service with probes for both URLs. Record real MCP operations throughout and distinguish unobserved intervals from successful samples. Keep the independent backup. Remove or suspend the temporary service when the rehearsal is complete. [Render disk limits](https://render.com/docs/disks#disk-limitations-and-considerations).

## Later releases and rollback

Build and validate the source package and both client-facing operations. Publish an explicit decision for the new snapshot, retain the permitted previous release and deploy the exact tested commit. Keep the same cursor secret. On a failure before readiness, leave traffic on the healthy edition and inspect the candidate. Keep the two URLs and TLS settings serving through the same Render service.

From a monitoring host with the locked serving dependencies installed, start the probe before triggering the deployment and continue until the new instance has served requests on both addresses. For example, sample for ten minutes with:

```sh
python -B scripts/probe_rollout.py --duration 600 --interval 3 \
  --url https://operationsmanagement.tools/mcp \
  --url https://ai-operations-manager-e6nn.onrender.com/mcp
```

The JSON Lines output records timestamps, endpoint, operation and outcome. Each sample initializes an MCP client, checks the active edition, searches for the usage guide and verifies the digest of its complete text. A snapshot change permits one retry against a newly acquired edition. Keep the log with the exact Render deploy IDs and inspect failed samples and gaps. Increase the observation window if the deployment is still in progress.

For rollback, choose a tested release-mode deployment whose snapshot still permits activation under the current policy. Check origins, secret configuration, the policy URL and availability of the target artifact. Render restores several deploy-specific settings. An older disk-dependent command requires the archived disk-store recovery path. Verify the actual deploy and run search and full read after switching. [Render rollback semantics](https://render.com/docs/rollbacks).

One paid instance addresses planned replacement. Availability during an unexpected instance or regional failure requires a separately sized redundancy design.
