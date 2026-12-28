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
| Every 30 minutes | `automation-watch.yml` checks bench heartbeat, live-test verdicts (including stale running jobs), status freshness/health/live evidence, and new oxo-flow releases; maintains one `automation-alert` issue (creates/updates, comments on transitions, closes on recovery). Host cron `dispatch-watch.sh` dispatches the workflow while the host is online; the workflow's own schedule is the host-down fallback | Actions → automation-watch; issues label `automation-alert`; host `var/log/dispatch-watch.log` |
| Every push to `main` | `deploy.yml` drift gate, engine spot-check, Pages deploy, smoke test | Actions → deploy |
| Every 5 minutes | bench server publishes `bench.json` | `/status/` bench panel; `bench` branch |
| Every 15 minutes | bench server fast-forwards its `site/` checkout to `origin/main` | `var/log/ff-site.log` |
| On an engine release | install + verify the new binary, bump `BENCH_ENGINE_VERSION`; every repo re-runs automatically | `var/log/autolaunch.log`; `/status/`; `var/log/publish-evidence.log` |
| Manual | `bench-check.yml` probes `BENCH_TOKEN` and the publisher | Actions → bench-check |

A typical maintainer loop is: merge a workflow/registry PR → let `deploy.yml`
build it → let the next fleet run (or dispatch one) verify it → check
`/status/` and the pipeline page → review and merge the next sync PR if its
diff is expected. The `automation-alert` issue is the reminder queue for host
silence, failing/parked/never-run live tests, stale/missing evidence,
unhealthy fleet status, unparseable engine/release versions, or a newer
oxo-flow release. The watchdog mentions
`vars.WATCHDOG_MENTION` (default `ShixiangWang`); `vars.WATCHDOG_RUNNING_STALE_MINUTES`
(default 120) sets the running-test timeout alert threshold. Host `sync-repos` bounds each
network git command with `SYNC_GIT_TIMEOUT_SECS` (default 120s, override in
`$BENCH_HOME/etc/host.env`) so one hung fetch cannot block the remaining
repositories; a single-instance flock skips overlapping ticks. The watchdog
uses `FLEET_TOKEN` for the cross-repository Traitome/oxo-flow release lookup
and reports a lookup failure as an alert instead of silently skipping the
release check.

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
an older surface no longer counts for **Verified**; after a fresh review refresh
its surface fields from a fleet snapshot with:

```bash
python -m scripts.fleet_status refresh-attestations \
  --attestations data/attestations.json \
  --fleet status-out/fleet.json \
  --names oxo-flow-example --reviewed-at 2026-12-21 \
  --out data/attestations.json
```

The maintainer/review role is repository-level and survives surface changes;
current-surface live evidence plus that role restores Live-tested automatically
when the bench publishes a fresh pair. For a bulk reseed,
`python -m scripts.fleet_status seed-attestations --registry data/pipelines.json
--download-root <dir> --out data/attestations.json --policy active` rewrites
the file; review the diff before committing.

Without an attestation the fleet still reports checks and upstream state, but
the derived rating is `community` (or the last registry value while checks are
unknown). A material workflow change requires a fresh review and, for
non-live tiers, an updated attestation.

### 5. Add live evidence when available

End-to-end evidence is optional for listing but required for the live-tested
rung. On the bench host, `scripts/bench-host/publish-evidence.sh` publishes a
passing run's pair automatically to the fleet store (the site repository's
`evidence` branch, `evidence/<repo>/evidence/live/`); see
[Live testing](live-testing.md). The fleet accepts a pair when its schema and
surface hash match the current workflow, `exit == 0`, the engine/date fields are
present, the report SHA-256 verifies, and the bound report is failure-free
(Execution Status has only `success`/skipped rows with exit 0/`-`, no Dashboard
failed-task status, no Failure Diagnosis entries, and no top-level
`failed_rules`); the bench publisher additionally
requires the pair to be current for the clone's checked-out commit and the
host's `BENCH_ENGINE_VERSION`.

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
3. Surface changes invalidate live evidence and the attestation's current
   surface claim. Re-review and refresh the attestation with
   `refresh-attestations`; live testing re-runs automatically on the bench, and
   the next fleet aggregate restores Live-tested from the fresh pair plus the
   recorded maintainer/review role.
4. Let the fleet verify; a check failure demotes the derived rating until fixed.

## Tokens

| Secret | Scope | Used by |
|---|---|---|
| `FLEET_TOKEN` | fine-grained, public-repository read | fleet plan/aggregate, sync metadata fetch, automation-watch release lookup |
| `SYNC_TOKEN` | this site repo: contents read/write, pull requests read/write | `sync-registry.yml` (`GH_TOKEN` for the bot PR) |
| `BENCH_TOKEN` | this site repo: contents read/write (optional Actions write for watchdog dispatch) | bench server heartbeat; `bench-check.yml`; host-cron `dispatch-watch.sh` fallback token |
| `GITHUB_TOKEN` | workflow-scoped, granted per job | fleet status-branch publish; automation-watch issue alerts (`issues: write`) |
| `WORKFLOWHUB_TOKEN` | WorkflowHub registration only | DOI registration, not fleet |

`FLEET_TOKEN` must have access to the engine repository, every catalog workflow
repository (for metadata and repo CI) and every upstream source repository
(for drift). The Traitome organization rejects fine-grained tokens
whose lifetime is greater than 366 days, so keep the expiration within that
limit. Never paste a token into chat, a commit, or a workflow file; set it with
`gh secret set <NAME>` in the repository settings.

The bench host has no Actions checkout credentials, so its cron exports
`BENCH_TOKEN` directly. For reliable watchdog dispatch, create
`$BENCH_HOME/etc/actions-token` (`0600`) with `Actions: write` on this
repository, or grant `Actions: write` to `$BENCH_TOKEN`; `dispatch-watch.sh`
falls back to `etc/bench-token` and logs a 403 without printing the token.
GitHub Actions `schedule` events have been observed arriving hours late, so
host cron is the primary 30-minute trigger while the host is online. The `bench-check.yml` probe deliberately disables
checkout credentials so the publisher supplies exactly one Authorization
header.

## Bench heartbeat

The bench lives under one root on the host, `$BENCH_HOME` (default
`~/oxo-bench`) — checkout, engine, runs, configuration, token, locks and logs
all inside it, so the rest of the home directory stays untouched:

```text
$BENCH_HOME/
  site/            this repository (kept fast-forwarded to origin/main)
  engine/oxo-flow  the oxo-flow engine binary
  runs/repos/      bench repositories        (legacy: ~/community-runs/repos)
  runs/logs/       per-repo and cron logs   (legacy: ~/community-runs/logs)
  etc/host.env     cluster configuration — the ONLY file to edit when moving hosts
  etc/bench-token  publisher token, 0600, never committed
  etc/actions-token optional Actions:write token for watchdog dispatch, 0600
  etc/parked.txt   parked-repo list         (legacy: /tmp/parked.txt)
  var/log/         publisher, supervisor, dispatch-watch, watchdog logs (legacy: /tmp/*.log, locks)
```

Bring-up is one idempotent command, run from the checkout (`--dry-run` prints
the plan and writes nothing):

```bash
BENCH_HOME=~/oxo-bench bash scripts/bench-host/bootstrap.sh --dry-run  # inspect
BENCH_HOME=~/oxo-bench bash scripts/bench-host/bootstrap.sh            # install
```

The bootstrap creates the tree, clones (or fast-forwards) `site/`, copies
`host.env.example` to `etc/host.env` if absent, moves `~/community-runs` into
`runs/` if found, and rewrites **only its own** crontab lines — everything
between the `# BEGIN oxo-bench` / `# END oxo-bench` markers plus any line
naming our scripts; unrelated crontab entries are preserved byte-for-byte.
The installed block calls the scripts from the checkout, so fast-forwarding
`site/` updates deployed behaviour with no re-bootstrap:

```cron
# BEGIN oxo-bench — managed by scripts/bench-host/bootstrap.sh
*/5 * * * * BENCH_HOME=/home/me/oxo-bench /bin/bash /home/me/oxo-bench/site/scripts/bench-host/publish-bench.sh
*/5 * * * * BENCH_HOME=/home/me/oxo-bench /bin/bash /home/me/oxo-bench/site/scripts/live-test/lane-supervisor.sh
*/10 * * * * BENCH_HOME=/home/me/oxo-bench /bin/bash /home/me/oxo-bench/site/scripts/live-test/disk-watchdog.sh
*/5 * * * * BENCH_HOME=/home/me/oxo-bench /bin/bash /home/me/oxo-bench/site/scripts/bench-host/autolaunch.sh
*/15 * * * * BENCH_HOME=/home/me/oxo-bench /bin/bash /home/me/oxo-bench/site/scripts/bench-host/ff-site.sh
50 * * * * BENCH_HOME=/home/me/oxo-bench /bin/bash /home/me/oxo-bench/site/scripts/bench-host/sync-repos.sh
10 * * * * BENCH_HOME=/home/me/oxo-bench /bin/bash /home/me/oxo-bench/site/scripts/bench-host/env-prebuild.sh
*/15 * * * * BENCH_HOME=/home/me/oxo-bench /bin/bash /home/me/oxo-bench/site/scripts/bench-host/publish-evidence.sh
*/30 * * * * BENCH_HOME=/home/me/oxo-bench /bin/bash /home/me/oxo-bench/site/scripts/bench-host/dispatch-watch.sh
# END oxo-bench
```

With these lines the bench is fully automatic: `ff-site.sh` fast-forwards
`site/` to `origin/main` every 15 minutes so merged bench code reaches the
host without a re-bootstrap (a dirty tree, a non-fast-forward head, and an
egress failure are logged and retried, never forced); `sync-repos.sh` reads
the catalog (`data/pipelines.json`) hourly and clones/fast-forwards every
workflow's repo into `runs/repos/` (pre-existing directories are never
deleted — a failed clone removes only its own partial copy, and a directory
without `.git` is left untouched for manual inspection); `env-prebuild.sh`
(hourly) pre-builds each workflow's conda environments on the login node,
because bench compute nodes usually have no outbound network — the engine's
shared environment store makes them visible to every node; `publish-evidence.sh`
(every 15 minutes) publishes surface-bound evidence pairs for passing runs to the
site's `evidence` branch (idempotent, flocked, bounded git calls; the workflow
clones stay pristine); and `autolaunch.sh`
drains the queue every five minutes:
never-run repos first, then last-failed, then longest-since-green, at most
`BENCH_MAX_LANES` concurrent runs (default 2; the per-lane `flock` is the hard
bound; set `BENCH_MAX_LANES` in `host.env` to match the cluster's available
resources — in `slurm` mode the scheduler still enforces per-rule resources),
never touching
parked or already-running repos, never launching a repo whose root has no
`<short-name>.oxoflow` / `main.oxoflow` to run, and passing
`--skip-env-setup` only when the engine reports every environment ready (a
not-ready repo waits for the prebuild pass instead of dying on the compute
node). A repo is only skipped as already verified when its last verdict is
green and newer than the recorded launch, its checkout HEAD and
`BENCH_ENGINE_VERSION` are unchanged, and its last launch is younger than
`BENCH_FULL_PASS_DAYS` (default 30) — logged as
`verified <age>d ago; unchanged`; `BENCH_VERIFY_ALL=1` forces an operator
full pass. The supervisor keeps parking
stalled or repeatedly-failing repos out of the rotation automatically, so a
workflow that cannot pass its live test stops consuming compute until fixed
and `requeue-one.sh` brings it back.

`host.env` carries everything cluster-specific — label and engine version
published in the heartbeat, the Python used by the publisher, `BENCH_MAX_LANES`
(concurrent workflow lanes, default 2), and how to
start one engine step on the compute node (`BENCH_NODE_EXEC`, e.g.
`srun -p cu -w cu02 -n1 -c 8 --mem=32G -t 180`; empty = run on the login
node). `scripts/bench-host/publish-bench.sh` is the publisher wrapper — it
owns the two things the bare publisher call cannot express on its own: a
non-blocking `flock` and an exit code the cron log can show — and
`scripts/bench-host/oxo-node` is the compute-node launcher `wf-run.sh`
reaches via `OXO_BIN`. The token is read from `etc/bench-token`; it never
appears in a chat, commit, or workflow file.

Moving to another cluster: clone this repo on the new host, fill in
`etc/host.env`, install the engine and token, run the bootstrap, and run one
publish by hand before trusting cron.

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

### Engine upgrades

Upgrading the engine is a host operation, not a site change:

1. Download the release asset for the host architecture, verify its SHA-256
   against the release's `SHA256SUMS.txt`, and smoke-test `--version`.
2. Replace `$BENCH_HOME/engine/oxo-flow` atomically (keep the previous binary
   as a backup) and set `BENCH_ENGINE_VERSION` in `etc/host.env` to the new
   version.
3. Watch the next `autolaunch` tick: an engine-version mismatch is a launch
   reason, so every non-parked repo is requeued with `--rerun` (up to
   `BENCH_MAX_LANES` lanes at a time; default 2). `publish-bench` starts reporting the new version; `publish-evidence`
   logs `engine log version <old> != BENCH_ENGINE_VERSION <new>` and skips
   pre-upgrade logs until a fresh pass writes a new pair. No environment
   rebuild is triggered by an engine change alone (`env-prebuild` keys on the
   environment spec's content hash).
4. To revert, restore the backup binary and the previous
   `BENCH_ENGINE_VERSION` line.

### Scheduler profiles and contended nodes

In `slurm` launch mode, `autolaunch.sh` materializes
`runs/repos/<repo>/profiles/bench-slurm.toml` from `etc/host.env` **only when
the file is absent**. Existing per-checkout profile files are operator-side,
untracked files — a change to `BENCH_SLURM_PARTITION`, `BENCH_SLURM_WALLTIME`,
`BENCH_SLURM_NODELIST` or `BENCH_SLURM_DEFAULT_MEM` in `host.env` does not
rewrite them, so edit or delete them (letting the next launch regenerate)
after changing those values.

The profile appends `--mem=${BENCH_SLURM_DEFAULT_MEM}` and a normalized
`--time=<HH:MM:SS>` (from `BENCH_SLURM_WALLTIME`, default `12h`; accepts
`Nh`/`Nm`/`Ns` or Slurm `[D-]HH:MM:SS`, other forms pass through unchanged —
this `sbatch` rejects the `4h` suffix) through `extra_args`, after each
rule's own directives; the last Slurm flag wins, so these defaults override
declared per-rule memory *and* walltime. The walltime repeat matters because
rules often declare
production-scale `#SBATCH --time` values (e.g. 20h) that backfill refuses
while higher-priority pending jobs have an earlier estimated start — a tiny
fixture then sits pending for hours. The memory default is the single knob
that bounds job size on a shared cluster. When the nodes are full of research
jobs, a default sized for the largest catalog rule keeps every small fixture
job pending; lower the default and update the existing profile files, keep
walltime modest so jobs fit the backfill window, and let the small runs
backfill. Cancel only your own pending jobs when pausing a stuck run — the
drainer re-launches a repo whose launch record has no newer verdict, so an
interrupted run is retried automatically. Restore the larger default and
profile files once the nodes are free.

Per-repo profile files remain operator-side exceptions: a rule that loads a
large reference graph into memory can keep a larger `--mem` in its own file
than the shared `BENCH_SLURM_DEFAULT_MEM`. Because `ensure_slurm_profile`
only writes absent files, such an exception survives host.env changes and
must be updated or deleted deliberately.

### Host-side artifact caches and mirrors

Converted environments may use repo-local installers that fetch large pinned
upstream artifacts at env-build time. Stage those caches host-side without
committing them: add explicit `export` lines in `etc/host.env` — e.g.
`export OXO_DV_ARTIFACT_CACHE=$BENCH_HOME/var/dv-cache` and/or
`export OXO_PEPPER_ARTIFACT_CACHE=$BENCH_HOME/var/pepper-cache` — pointing
under `$BENCH_HOME/var/...`. `env-prebuild.sh` sources `host.env` without
`set -a`, so plain assignments are not inherited by the `conda`/`pip`
children and the installer would silently see no cache. Populate the cache
with checksum-verified files and let `env-prebuild` build from them.
Paid/internal mirror endpoints are host-only configuration: never put them in
a workflow repo, site page, commit, chat, or public log; public documentation
cites only public upstream URLs. Env specs that use repo-local helpers embed
a helper-bundle hash so helper edits change the content-addressed env key and
trigger a rebuild (the spec's embedded hash must be updated; tests fail on a
stale hash).

### Environment ownership and cleanup safety

Environment names are content-addressed: `<stem>-<sha256(spec)[:8]>`, where
`stem` is the spec's top-level `name:` (trimmed, one pair of surrounding
quotes stripped, and matching `[A-Za-z0-9_-]+`) when present and valid, and
otherwise the spec filename stem — the same rule the engine and
`check_env_pins.py --env-name` use. Older checkouts may also carry symlink
aliases to plain env names. A keep-set computed by an ad-hoc regex expecting
a literal `name:` can therefore keep dangling symlinks while deleting live
environments. For any pruning, resolve each declared spec with
`check_env_pins.py --env-name`, remove only entries not owned by any current
spec (including dangling symlinks), then run `env-prebuild.sh` and require
`built=0 failed=0` with every repo ready.

### Per-repo launch args, env allowlists, launch env files and prelaunch hook

Four optional operator-side files under `etc/profiles/` customize one repo
without editing its checkout:

- `<repo>.args` — a single line of extra engine arguments appended to the
  launch (`--arg name=value ...`), typically staging references under
  `refdata/<repo>/` (never commit references to the workflow repo).
- `<repo>.pre` — an optional host-side prelaunch hook, run as a `bash`
  script synchronously by `autolaunch.sh` immediately before the repo is
  launched, with the working directory set to that repo's checkout
  (`$RUNS_ROOT/repos/<repo>`, by default `$BENCH_HOME/runs/repos/<repo>`).
  It is bounded with `timeout -k 10 120` (120s plus a 10s SIGKILL grace);
  stdin is `/dev/null`, stdout/stderr are discarded, the lock fd is closed,
  `BENCH_HOME` is exported, and `--dry-run` names it without executing it.
  Only an executable regular file (not a symlink, dangling or otherwise, nor
  a directory/FIFO) is accepted: any other directory entry under that name
  is not silently ignored — the repo is skipped and logged. Use the hook for
  host-local setup that needs login-node egress or host-side secrets, such
  as refreshing an offline license cache before compute-node rules run.
  Keep the hook itself and any secret file it sources host-side only
  (mode `0700` for the hook, `0600` for secrets; never commit either). A
  nonzero exit is logged as `skip <repo>: prelaunch hook failed (exit=N)`
  and the launch is deferred to a later tick without writing the launch
  record. Adding or changing `<repo>.pre` is not itself a cadence trigger;
  use `BENCH_VERIFY_ALL=1` to force a rerun after installing one for an
  already-green repo.
- `<repo>.env` — an optional host-side shell env file, sourced with `set -a`
  inside that launch's subshell only, immediately before `wf-run.sh` starts,
  so its exports stay scoped to the one launch. Use it for per-repo host-side
  environment such as a runtime proxy endpoint and its matching
  `OXO_FLOW_ENV_PASSTHROUGH` allowlist (the engine's rule shells run under an
  isolated `env -i`, so a variable must be both exported and named in
  `OXO_FLOW_ENV_PASSTHROUGH` to reach compute jobs). The file is not sourced
  by `env-prebuild` or other launches, so host-side mirrors/proxies do not
  leak into conda solves or unrelated repos; keep it host-side only (mode
  `0600`, never commit it). A symlink, directory or unreadable entry under
  that name is rejected with `skip <repo>: launch env file is not a readable
  regular file`, and `--dry-run` prints `+ env <repo>` without launching.
- `<repo>.envs` — repo-relative env spec paths, one per line (blank lines
  and `#` comments ignored; only `envs/*.yaml`, `envs/*.yml`, `pixi.toml`,
  or per-module `envs/*/pixi.toml`). When present, `autolaunch.sh`
  readiness and `env-prebuild.sh` builds consider only the listed specs;
  when absent, every shallow spec plus per-module pixi manifests is
  required as before (`pixi install --manifest-path <spec>`, the same
  manifest-file contract the engine's pixi backend uses). A pixi marker
  counts as ready only while `.pixi/envs/default` exists beside its
  manifest; a failed reinstall clears the stale marker so readiness cannot
  stay green on a deleted env. Use an allowlist
  when a workflow ships off-path specs behind `when`-gated rules that
  cannot build on the host: the default live path stays gated on the specs
  it actually uses. A malformed allowlist (empty, missing file,
  absolute/traversal path) fails closed — the repo is treated as not
  staged, `env-prebuild` logs `WARN invalid env allowlist`, and nothing is
  probed or built.

`autolaunch.sh` also plans lanes, not just slots: it skips a candidate whose
lane (`cksum % BENCH_MAX_LANES` of the repo name, the same hash `wf-run.sh`
uses; lane 0 locks `runs/oxo-run.lock`, lane k locks
`runs/oxo-run<k+1>.lock`) is already occupied by a running repo or already
reserved in the same tick. Launching two repos that hash to one lane only
parks the second behind the lane lock while other lanes idle, and the drainer
then counts both as running.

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
| `engine log version X != BENCH_ENGINE_VERSION Y` in `publish-evidence.log` | evidence log predates an engine upgrade | wait for the re-run (`autolaunch` requeues on engine change); the fresh pass republishes |
| bench jobs all pending `(Priority)` with the old `--mem` | scheduler busy and an oversized default profile | check node free memory; lower `BENCH_SLURM_DEFAULT_MEM` and update existing `runs/repos/*/profiles/bench-slurm.toml`; cancel own pending jobs; the drainer retries |
| `publish-bench` ticks `exit=1` with a connection timeout, then `exit=0` | intermittent host egress | self-heals next tick; confirm recovery and do not start an overlapping manual sync |
| `sync-repos` logs `failed=1` | egress flake or partial fetch | the next hourly sync retries; verify with an out-of-band `git ls-remote` before declaring anything stale |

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
