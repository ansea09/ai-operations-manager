# MCP access with an unchanged VPN

Keep the public HTTP AOM connection as the normal route. A local stdio edition
is an explicitly selected reserve. These controls tolerate transient failures;
they do not establish the cause of an earlier network incident.

## Codex connection limits

In the existing AOM server table, set `startup_timeout_sec = 30` and
`tool_timeout_sec = 60`. Preserve its URL, credentials if present and other
server settings. The startup limit covers initialization, not a separately
configurable TLS phase. These settings do not configure network retries.
See the [Codex MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).
Existing clients may keep their loaded configuration; verify a fresh process.

## Diagnostic and operational probes

Run from the checked source root with the pinned serving environment:

```bash
python -B scripts/probe_rollout.py --mode diagnostic --observation-point client --samples 10 > client-diagnostic.jsonl
python -B scripts/probe_rollout.py --mode operational --observation-point client --samples 10 > client-operational.jsonl
```

Diagnostic mode retains a seven-second operation/connection limit and makes no
network retry. Operational mode uses twelve seconds and permits one retry after
one second for transient transport failures. Both bound a whole sample, including
connection setup, five MCP operations, retry and cleanup, to thirty seconds.
These are initial operating values, not an estimated optimum. CLI flags expose
the limits. TCP/TLS phase limits also remain subject to the MCP operation deadline.

Only this probe's fixed discovery and read-only AOM calls may be retried. A retry
opens a new session and rereads the active edition. Within each session the HTTP
client is reused. Certificate verification, invalid results, application errors
and local pool exhaustion do not qualify for a network retry. An arbitrary MCP
write is outside this policy. Snapshot-rollover recovery remains distinct from
`network_attempt` and cannot expand the whole-sample time budget.

Every first failure remains in JSON Lines output. A recovered sample has
`recovered_after_retry: true`; its endpoint remains `degraded` even if the command
returns zero because all final samples succeeded. Inspect first-attempt successes,
recoveries and final failures separately. Do not treat exit zero as evidence that
the path had no errors. A run with a final failed sample returns nonzero.

The probe records bounded peer IP and TLS negotiation/phase metadata, including
the peer before a failed handshake. It retains no request payload, authorization
header, private key, certificate contents or raw exception text. On runtimes
without the optional TLS event callback, that coverage is explicitly unavailable.
The probe uses the Python TLS context with certificate and hostname verification.
It honors `SSL_CERT_FILE` first, then `SSL_CERT_DIR`, and otherwise uses the
pinned `certifi` bundle. The manual probe uses the checked-out interpreter
and dependencies. The scheduled or explicitly periodic run retains the
historical client and interpreter pinned in the workflow.

## Keep the two observation points separate

Run the same probe revision in an independently hosted environment with
`--observation-point independent`. An alternate domain from the same Mac is not
an independent network. The manual workflow `MCP access observation` prepares
that run without deployment or scheduled background work. Retain its JSONL
artifact and compare it with the Mac log:

```bash
python -B scripts/compare_probe_paths.py --client client-diagnostic.jsonl --independent independent.jsonl
```

The comparison preserves each path's state and counts, checks observation-window
overlap and reports whether measurement settings/code match. An independent
success does not establish Mac usability; a Mac failure does not by itself
establish a server failure. Missing, partial and non-concurrent observations
remain distinct. Window overlap is not pairing every request. No VPN, provider
or server cause is inferred from these outcomes alone.

## Prepare an explicit local reserve

Create a persistent virtual environment outside the source tree and install
`requirements-serving.lock`. The helper verifies the exact serving pins; it does
not silently update dependencies. Use a reviewed public source package whose
manifest verifies. Keep its source commit and, when parity is required, obtain
the expected snapshot from the public `get_corpus_status` response.

```bash
python -B scripts/local_mcp.py --root /absolute/client prepare \
  --source-root /absolute/reviewed-source --python /absolute/client/venv/bin/python \
  --expected-current none --expected-snapshot HASH_FROM_PUBLIC_STATUS \
  --source-revision REVIEWED_SOURCE_COMMIT
python -B scripts/local_mcp.py --root /absolute/client status
```

The helper checks and copies the explicit source package, builds and activates
an isolated content-addressed store, verifies its identity, then atomically
selects the local edition. Wrong content, a changed expected edition, failed
build or another active update leaves the selected pointer unchanged. A separate
edition/store allows existing readers to finish against their pinned edition.
Do not put the store or environment inside the copied source root.

Install the helper and `check_public_package.py` together in a stable tools
directory, then configure a second Codex entry with `enabled = false`, an absolute
Python executable and arguments `-B /absolute/tools/local_mcp.py --root
/absolute/client run`. Keep the original HTTP entry unchanged. The helper sets
the package working directory and executes stdio; it binds no port and performs
no network refresh at startup. It checks package integrity and the selected
snapshot before startup. A local process does not prove the copy is current.

For a later update, repeat `prepare` with the new reviewed source, its expected
snapshot and `--expected-current` equal to the **edition** returned by local
`status`. Edition/package identity and library snapshot are separate hashes.
Read the new status and check the full guide through MCP before using it. No
periodic updater is installed. An older retained edition can be selected by
preparing its verified source with the same current-edition guard.

## Check the configured client and choose a route

```bash
python -B scripts/check_codex_mcp.py --server ai-operations-manager
python -B scripts/check_codex_mcp.py --server ai-operations-manager-local --enable-disabled --expected-snapshot HASH_FROM_PUBLIC_STATUS
```

These start a fresh Codex app-server with an ephemeral context, run no model turn,
discover tools and verify status, search and the complete guide digest. The second
command enables the reserve only for that check process. It does not switch the
normal connection or create a saved chat.

If the user chooses the reserve for work, explicitly enable the local entry and
disable HTTP for that client session, then confirm the chosen edition. Reverse
those two settings to return to HTTP. There is no silent fallback or merge of
readings from different editions. Preserve the verified local snapshot until a
replacement is successfully prepared and checked.
