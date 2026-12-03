# Select checks for the release change

The maintainer approved this change to the release procedure on 3 December 2026.
The operator's scope-v2 controller derives requirements from two exact committed
trees. The older, already-frozen version-1 plans retain their original checks and
their pinned controller. Do not rewrite a release already in progress.

## What each route must establish

| Change | Candidate checks | Public checks |
| --- | --- | --- |
| Only internal docs, tests, CI or operator tooling | Package, relations, contracts and unit tests; no MCP deployment | None |
| CSS or the static mark, without executable or reading changes | Technical suite, MCP smoke, recorded visual review | MCP smoke and deployed identity |
| Bounded startup/readiness or publication-policy implementation | Technical suite and MCP smoke | MCP smoke and deployed identity |
| A bounded method/body edit with unchanged discovery and reading behavior | Technical suite, affected fresh AI cases and a regression case | MCP smoke and deployed identity |
| MCP, search, shared guidance, dependencies, service configuration, unknown or mixed broad impact | Technical suite, frozen regression baseline and affected cases; the whole catalogue for unknown impact | MCP smoke and fresh independent AI cases |

The technical suite includes the whole unit suite, not a guessed subset. A version
number-only change needs deployment and technical checks. Arbitrary Python changes
in the version module take the broad route. A renamed file counts as both its old
and new paths. Unknown paths widen the route. A missing scenario for a changed
material blocks planning until a specific question and criteria are added.

The catalogue is a regression floor, not evidence that every conceivable change
has been covered. Add change-specific cases when the retained cases cannot test
the changed behavior. The frozen plan records the baseline, candidate, policy,
affected files, cases, criteria and per-trial time budget. The controller recomputes
the requirements; editing a list to empty cannot waive a required test.

The comparison base is the observed live deployment, not an arbitrary candidate
ancestor. Policy `aom-release-scope-v2` binds its deployment ID, full commit,
server version and served snapshot to the plan and admission receipt. The
controller independently builds that commit and verifies its version and snapshot
against the serving MCP. A newer intermediate commit cannot hide unpublished
behavior changes and turn a broad release into a tooling-only change.

Before checks and candidate trials, and again under the service lock immediately
before submission, the observed base must still match. Another publication requires
a new plan. Resuming the same submitted deployment retains its recorded predecessor;
its own candidate becoming live is not a baseline conflict. Older frozen runs use
their original controller and candidate; the new command refuses shortened
scope-v1 receipts without the baseline binding.

## Candidate quality and actual deployment

An AI trial uses a fresh isolated assistant, the ordinary user question and only
the candidate MCP. Keep the original answer and complete tool evidence. Evaluate
the answer against the frozen criteria with quotations. Verify complete reads
of G05, the applicable method and any additional unit required by the plan.
For software decisions, check whether the chosen guidance covers the conditions
that matter. A case that explicitly requires all of G09 still requires that
read. Other software questions may use a relevant section directly. A completed
model turn alone does not establish a passing review.

Every deployed route independently checks MCP initialization, tool discovery,
the expected server version and snapshot, search for G05, and its complete text
with matching digest. The public observation must follow the recorded live
deployment and match the candidate's body. These are real protocol calls without
a model. Broad changes also retain independent public AI trials and review. The baseline is `release-unit` and `constraint-hypothesis`; affected cases are added. `--all-cases` selects the complete catalogue explicitly.

The deployment command binds commit, source package, snapshot, service, plan and
the observed configuration fingerprint. Scope-v2 admission freezes that fingerprint
before candidate checks and returns it to the deployment command. A mismatch
prevents submission or completion. The fingerprint covers repository/branch,
manual deployment mode, root, runtime, build/start commands, health route, plan,
region and instance count. It stores their digest, not command text.

Environment-variable values, secret files and provider internals are outside that
observation. The operator must declare an intended change to those conditions
when freezing the plan; it requires the broad route. The fingerprint is not proof
that every Render setting matches the Blueprint.

Read the current observed configuration without building or deploying:

```sh
python -B scripts/deploy_render.py --service "$AOM_SERVICE_ID" --configuration-only
```

Observe the completed deployment and serving edition without building or deploying:

```sh
python -B scripts/deploy_render.py --service "$AOM_SERVICE_ID" --baseline-only
```

This observation holds the service lock and refuses pending reservations or an
in-progress deployment. Provider identity is checked again after the MCP read.

## Reuse and continuation

Finish the release number, package and dependencies before expensive trials. The
workflow retains successful stages with their input fingerprints, environment,
logs and outcomes. Resume verifies those conditions before reusing the result.
An interrupted first AI attempt stays incomplete; it is not silently replaced.

Across candidates, narrow relation/contract checks can be reused when their
declared dependencies, checker implementation and runtime match. The whole unit
suite binds the complete source tree because tests may read documentation and
manifests. Package/build checks run for each new candidate. This conservative
boundary can be narrowed only after inspecting actual test dependencies.

Candidate AI evidence is reused on continuation of the same frozen release, not
relabelled as an execution against a different snapshot or server version. A
separate rerun retains the earlier attempt and requires its own review.

CI retains logs and an exact-commit receipt as workflow artifacts, including
failure outcomes. A stored artifact or dependency-cache hit is not approval for
deployment. The operator must establish origin, tested conditions and applicability
before using external evidence; the controller does not trust an arbitrary JSON
file from a download as a successful local check.

## Execution, review and duration

The operator workflow runs checks, candidate capture, admission, one deployment
and public verification. It pauses at missing AI permission, a required review or
publication permission, and reports the exact continuation. `--allow-ai` authorizes
only the selected trials; `--execute-deploy` authorizes the deployment. Neither
approves an answer or waives a failed check. The Render command retains its
per-service reservation and reconciliation of uncertain submissions.

Scope-v2 plans default to a 600-second total budget per AI trial; an explicitly
frozen budget can be 30–1800 seconds. It includes client preparation and RPC waits.
On timeout the task-owned process group is stopped and the first artifacts remain
incomplete. No automatic rerun replaces them. The report separates completed MCP
calls from other elapsed time. The remainder includes unobserved service and
network waiting; it must not be labelled model computation.

Completed tool and answer events are appended to a private `events.jsonl` journal
and synced before the runner consumes them; reasoning events are excluded. Normal
completion and handled SIGTERM export that journal as `events.json.gz`. SIGKILL
cannot run finalization, but already-written events remain in the journal. An
interrupted journal tail is retained for diagnosis, not accepted as a passing trial.

Trials remain sequential on the operator's Mac. Moving independent trials to an
approved cloud runtime is a separate operating change. This procedure changes
neither the VPN nor the primary HTTP MCP configuration.

Install the reviewed scope-v2 controller only after existing release reservations
are resolved. Retain the previous immutable controller for its recorded runs.
See [deployment](deployment.md) and [Render continuation](render-cutover.md).
