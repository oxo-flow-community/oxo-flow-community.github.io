---
description: "Maintainer runbook for the oxo-flow catalog: adding a workflow, updating metadata, tokens, the bench heartbeat, local checks and failure triage."
---

# Operating the catalog

This is the maintainer runbook. The model behind it is in
[Architecture](architecture.md); the repository contract is in
[Workflow repository specification](workflow-repo-spec.md); the evidence
standard is in [Live testing](live-testing.md).

## Routine

| When | What runs | Where to look |
|---|---|---|
| Daily 05:17 UTC | `fleet.yml` verifies every registry entry and publishes `status` | Actions → fleet; `/status/` |
| Daily 06:30 UTC | `sync-registry.yml` syncs repository metadata; opens a PR only on changes | Actions → sync-registry; open PRs |
| Every push to `main` | `deploy.yml` drift gate, engine spot-check, Pages deploy, smoke test | Actions → deploy |
| Every 5 minutes | bench server publishes `bench.json` | `/status/` bench panel; `bench` branch |
| Manual | `bench-check.yml` probes `BENCH_TOKEN` and the publisher | Actions → bench-check |

A typical maintainer loop is: merge a workflow/registry PR → let `deploy.yml`
build it → let the next fleet run (or dispatch one) verify it → check
`/status/` and the pipeline page → merge the next sync PR if its diff is
expected.

## Add a workflow

### 1. Build the repository

Follow the [workflow repository specification](workflow-repo-spec.md). At
minimum the repository has an entry `.oxoflow` (usually `main.oxoflow`; see the
resolution order), `test/run.sh`, `metadata.json`, a README and LICENSE.
`test/run.sh` must pass `validate`, `lint` and `dry-run` with a released engine.

`metadata.json` owns repository facts. Do **not** treat its `rating` as
authoritative; the fleet derives the effective rating. See the registry
contract for the exact allowlist.

### 2. Add the registry entry

Add one entry to `data/pipelines.json` in this repository. The essential
fields are `name`, `title`, `origin`, `engine`, `source` (ports), `created`,
`domain`, `tags`, `scope`/`excluded`, `installation`, `repo_url`, `license`,
`quickstart`, `rule_count`, `tools` and optional `compute`. Stage a clone of
the workflow, run the parameter/DAG generator, then the page generator:

```bash
scripts/regen-configs.py       # staged clone -> data/configs.json + DAG SVGs
python scripts/generate.py     # pages + docs/javascripts/pipelines-data.js
```

The catalog lands in one of three origins: official port, original, or
community listing. The registry is curated by hand; the daily sync updates the
allowlisted repository facts and, with the active policy, may align the
registry `rating` when the approved attestation matches the derived value.

### 3. Pin the engine if needed

Normally the fleet verifies against the latest engine release. If the latest
engine breaks a workflow for a known engine-side reason, add a pin with a
reason and an issue URL to `data/engine-compat.json`:

```json
{
  "oxo-flow-example": {
    "engine": "0.35.0",
    "reason": "why the latest release cannot be used yet",
    "issue": "https://github.com/Traitome/oxo-flow/issues/..."
  }
}
```

The pin is a deliberate, reviewable exception — not a way to hide a failing
workflow.

### 4. Add an attestation

`data/attestations.json` records human review (maintainer/author, review type,
approved rating, reviewed commit and source) and is bound to a **surface
hash**. Compute the current pair directly, before the first fleet run:

```bash
python -m scripts.fleet_status surface --repo-dir <clone>
```

Copy `hash` and `version` into the attestation. The fleet's verify artifact and
the per-workflow status JSON carry the same pair after a run. An attestation for
an older surface no longer counts. For a bulk reseed,
`python -m scripts.fleet_status seed-attestations --registry data/pipelines.json
--download-root <dir> --out data/attestations.json --policy active` rewrites
the file; review the diff before committing.

Without an attestation the fleet still reports checks and upstream state, but
the derived rating is `community` (or the last registry value while checks are
unknown). A material workflow change requires a fresh review and a new
attestation.

### 5. Add live evidence when available

End-to-end evidence is optional for listing but required for the live-tested
rung. The operator commits the evidence pair under the workflow repository's
`evidence/live/` directory; see [Live testing](live-testing.md). The fleet
accepts it only when the surface hash matches, `exit == 0`, and the report
SHA-256 verifies.

### 6. Merge and verify

Open the registry PR with the generated pages. After merge:

```bash
gh workflow run fleet.yml --ref main
gh run list --workflow=fleet.yml --limit 1
gh run watch <run-id>
```

Check the workflow's page, `/status/`, and the badge JSON. If it is `unknown`,
the verify artifact is missing or the engine could not run; if `failing`, read
the per-check detail in `status/status/<name>.json`. The next
`sync-registry.yml` run will also pick up repository metadata changes.

No workflow-specific GitHub Actions change is needed in the site repo: the
matrix is generated from the registry.

## Update an existing workflow

1. Change the workflow repository and its `metadata.json`/README together.
2. If rules or config changed, regenerate the site artifacts:
   `scripts/regen-configs.py`, then `scripts/generate.py`; commit the generated
   pages and DAG SVGs in the same PR.
3. Surface changes invalidate the old attestation and live evidence. Re-review
   and update the attestation, and/or re-run live testing.
4. Let the fleet verify; a check failure demotes the derived rating until fixed.

## Tokens

| Secret | Scope | Used by |
|---|---|---|
| `FLEET_TOKEN` | fine-grained, public-repository read | fleet plan/aggregate, sync metadata fetch |
| `SYNC_TOKEN` | this site repo: contents read/write, pull requests read/write | `sync-registry.yml` (`GH_TOKEN` for the bot PR) |
| `BENCH_TOKEN` | this site repo: contents read/write | bench server heartbeat; `bench-check.yml` |
| `GITHUB_TOKEN` | workflow-scoped, granted per job | fleet status-branch publish |
| `WORKFLOWHUB_TOKEN` | WorkflowHub registration only | DOI registration, not fleet |

`FLEET_TOKEN` must have access to the engine repository, every catalog workflow
repository (for metadata and repo CI) and every upstream source repository
(for drift). The Traitome organization rejects fine-grained tokens
whose lifetime is greater than 366 days, so keep the expiration within that
limit. Never paste a token into chat, a commit, or a workflow file; set it with
`gh secret set <NAME>` in the repository settings.

The bench host has no Actions checkout credentials, so its cron exports
`BENCH_TOKEN` directly. The `bench-check.yml` probe deliberately disables
checkout credentials so the publisher supplies exactly one Authorization
header.

## Bench heartbeat

On the bench server, the cron entry calls a small host-side wrapper:

```cron
*/5 * * * * /bin/bash "$HOME/oxo-bench/publish-bench.sh"
```

The wrapper — which lives on the bench host, not in this repository, because
the token is in the host's secret store — owns the two things the bare
publisher call cannot express on its own: a non-blocking `flock` and an exit
code the cron log can show:

```bash
#!/bin/bash
# publish-bench.sh — one heartbeat tick, never two at once.
set -u
TOKEN_FILE="$HOME/.config/oxo/bench-token"
SITE="$HOME/oxo-bench/site"
PY=/hpc/software/tools/conda26.3.2_mini/bin/python   # system python3 is too old
ENGINE=0.35.0                                        # engine version this host runs
HOSTNAME_LABEL=csu-bioinfo-login01
LOG="$HOME/community-runs/logs/publish-bench.log"
LOCK="$HOME/community-runs/.publish-bench.lock"

mkdir -p "$(dirname "$LOG")"
if [ ! -s "$TOKEN_FILE" ]; then
  echo "$(date -Is) $(hostname) no token file at $TOKEN_FILE; skipping" >>"$LOG"
  exit 0
fi

exec 9>>"$LOCK"
if ! flock -n 9; then
  echo "$(date -Is) $(hostname) another publisher holds the lock; skipping" >>"$LOG"
  exit 0
fi

BENCH_TOKEN="$(tr -d '[:space:]' <"$TOKEN_FILE")" \
  timeout 1200 "$PY" "$SITE/scripts/live-test/publish-bench.py" \
  --runs-root "$HOME/community-runs" \
  --branch bench \
  --host "$HOSTNAME_LABEL" \
  --engine "$ENGINE" >>"$LOG" 2>&1
rc=$?
echo "$(date -Is) $(hostname) publish-bench exit=$rc" >>"$LOG"
exit "$rc"
```

It publishes `bench.json` (host, lanes, queue, disk, load, heartbeat) to the
`bench` branch. The site shows online/offline with a 15-minute threshold and
hides the panel when the branch/file does not exist. Two publishers must never
run against one branch (§5): each reclaims worktrees it judges stale and would
force-remove the other's live one, so `publish_status_tree` takes a blocking
`flock` beside the git dir to serialize them. The host's cron wrapper adds a
non-blocking `flock` so queued ticks skip rather than pile up. Egress from a bench
host is intermittent, so a `git push` blocked on a half-open connection would
otherwise hang a tick forever, and with it the lock; the publisher bounds each of
its own git calls (`GIT_TIMEOUT`), which is the intended backstop. Do not wrap the
call in a shorter external `timeout` — SIGTERM skips the publisher's cleanup and
leaves a worktree pinned to the branch (the next tick reclaims it, but the
leftover is avoidable).

`bench-check.yml` is the safe manual probe:

- publishes a throwaway heartbeat to `bench-token-check`;
- reads the file back;
- deletes the branch.

A successful probe proves the token and the publisher. It does **not** prove
that the bench server's cron is running; only a recent `bench` heartbeat does
that. `bench-check.yml` never writes to the real `bench` branch.

## Local checks before pushing

```bash
python -m pytest -q
python scripts/generate.py
python -m mkdocs build --strict
git status --short          # generated pages must be committed, not dirty
```

CI runs the same tests and a strict build. PR CI does **not** run the engine on
a new workflow; run `test/run.sh` locally before merge. The deploy workflow
checks that every registry entry has a built page and spot-checks representative
repositories against the engine; the daily fleet is the full engine gate.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `GitHub API 403 … fine-grained personal access tokens … greater than 366 days` | Traitome org token-lifetime policy | shorten `FLEET_TOKEN` expiration to ≤366 days, update the secret |
| `remote: Duplicate header: "Authorization"` in a probe | checkout credentials plus explicit token header | set `persist-credentials: false` on checkout (bench-check does) |
| `E023 … empty value domain` during verify | unportable fan-out over an empty config list | remove/gate the rules in the workflow repo; do not silence validation |
| `metadata identity invalid; not synced` | `metadata.json` is missing one of `name`, `title`, `description`, `origin`, `repo_url` | add the fields to the workflow repository; the fleet also marks the entry `unknown` until identity passes |
| `health: unknown` | missing verify artifact, metadata identity, engine/runtime failure | inspect Actions verify log and `status/status/<name>.json` |
| `live: stale` / `legacy` | live evidence predates the current surface, or is historical only | re-run live testing; do not expect a green badge |
| Banner says status is stale | last fleet run older than 26 h | dispatch `fleet.yml`; check schedule/permissions |
| `/status/` shows “unavailable” | `status` branch or `fleet.json` missing | run fleet and confirm the publish step |
| sync PR appears daily | upstream heads/metadata changed | review the diff; do not auto-merge without checking facts |
| bench panel missing | no `bench` branch/heartbeat | run the bench cron or `bench-check.yml`; absence is intentional |

## Merge and release checklist

- [ ] Registry and generated pages are committed together; working tree clean.
- [ ] `pytest` and `mkdocs build --strict` pass.
- [ ] A new/changed workflow has a current attestation and, for live-tested, a
      surface-matching evidence pair.
- [ ] Engine pin (if any) has a reason and issue URL.
- [ ] Fleet run is green for the entries you changed; `/status/` shows the
      expected health and derived rating.
- [ ] If the registry sync PR is merged, its generated pages were reviewed.
- [ ] Bench heartbeat is fresh if you are claiming live operations, not just
      token readiness.
