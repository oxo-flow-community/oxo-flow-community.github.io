---
description: "The automated live-test fleet: charter, protocol, and runbook for executing every catalog workflow end-to-end on the bench server."
---

# The bench fleet — charter, protocol, and runbook

The automated live-test fleet runs every catalog workflow end-to-end on the
bench server, publishes each verdict publicly (every 5 minutes), and turns
every failure into a triaged, reviewed fix. This page is the program's
charter: what it must do, the rules it operates under, and how to run it.

## Charter (program directives)

1. **Coverage**: every workflow in the catalog (`data/pipelines.json` is the
   source of truth) is live-tested automatically — no repo is tested only
   when someone remembers.
2. **Honest verdicts**: a live test is a complete run of the workflow's full
   computation on real (simulated, tiny) data. A verdict is operational: it
   becomes a ✔ Live-tested rating only when the surface-bound evidence pair is
   published in the fleet store (the site repository's `evidence` branch) and
   accepted by the fleet. Cached "up-to-date" greens do
   not count as verification; `scripts/live-test/wf-run.sh` passes `--rerun`
   on every launch so the engine re-executes the full graph (a stale
   checkpoint or partial outputs cannot yield a cached green). Each workflow
   page's **Live-test profile** discloses the configuration that run exercised
   — fixture/profile overrides and branches gated off — so the badge never
   claims more than the evidence covered.
3. **Cadence**: a repo or engine change triggers a run immediately; with no
   changes, a full re-verification at most once per month (configurable).
   The drainer (`scripts/bench-host/autolaunch.sh`) enforces this: a repo is
   (re)launched when it has never run, its last verdict failed, its checkout
   HEAD or the engine version (`BENCH_ENGINE_VERSION`) changed, or its last
   launch is older than `BENCH_FULL_PASS_DAYS` (default 30 days). Unchanged
   repos are skipped with `verified <age>d ago; unchanged`. Launch state is
   kept in `$BENCH_HOME/var/test-state.tsv`, written at launch time; set
   `BENCH_VERIFY_ALL=1` for an operator-forced full pass.
4. **Visibility**: verdicts, failing rules, and the engine's own root causes
   are published on the [status page](/status/) with every heartbeat. Fixes
   and their effects are publicly traceable.
5. **Accuracy**: every fix is validated with the real engine on the bench
   host before its PR, and every PR is independently reviewed by a fresh
   non-author agent against the GitHub remote before merge.
6. **Merge policy**: PRs to catalog workflow repos are auto-merged after an
   independent review passes — except `WangLabCSU/oxo-flow-venus`, which is
   PR-only and merged by a human.
7. **Portability**: the whole deployment lives under one `BENCH_HOME` root,
   configured by one `etc/host.env`, installed by one idempotent bootstrap —
   moving hosts is a re-run, not a migration project.
8. **Good citizenship**: everything lives under `BENCH_HOME`; the fleet
   touches only its own crontab block; environment solves are
   single-instanced so they never contend with research workloads; parked
   repos stop consuming compute until their fix lands.

## The loop

```
sync-repos (hourly)      catalog → runs/repos (clone/ff; never deletes)
env-prebuild (hourly)    stage every declared env spec login-side
                         (built at the content-hash names runs resolve;
                         pin-audited via check_env_pins.py)
autolaunch (5 min)       never-run → failed → oldest-green; ≤2 lanes;
                         --skip-env-setup gated on env readiness
compute                  wf-run → engine (slurm: driver on login host, one job
                         per rule; node: whole engine in one scheduler step)
lane-supervisor (5 min)  parks stalled / 3×same-signature failures
publish-bench (5 min)    heartbeat: lanes, queue, and the tests table
publish-evidence (15 min) passing run → surface-bound pair in the site
                         `evidence` branch → valid Live-tested badge
```

Container-dependent repos (rules declaring docker/singularity where those
backends are unavailable) are parked until the backend lands, rather than
burning lanes on doomed launches.

## Triage workflow

Every failure is diagnosed from the last-run window (accumulated log history
lies) with the engine's own `diagnose-checkpoint.py`, classified, and fixed
at the layer it belongs to:

| Class | Example fix | Precedent |
|---|---|---|
| Fixture/config defaults | align the default cohort with shipped fixtures | oxo-flow-mag #46 |
| Declared-output contract | declare + publish the directory the consumers require | oxo-flow-mag #47/#48 |
| Byte-exact linking artifacts | drop unducable directory inputs (depends_on covers ordering) | oxo-flow-mag #49/#50 |
| Backend unavailable | port docker directives to conda env specs | oxo-flow-atacseq #12, oxo-flow-chipseq #17 |
| Threads over budget | clamp to the node (deviation-commented) | oxo-flow-clindet #22 |
| Env staging gap | stage the declared specs (store dedupes) | env-prebuild v2 |
| Rerun-only overwrite failure | clear rule-scoped stale outputs + pass overwrite flags; guard tests | oxo-flow-varlociraptor #29, oxo-flow-tcasia #6, oxo-flow-clindet #28 |
| Masked shell failure | strict `set -euo pipefail` + fail-closed validation | oxo-flow-sarek #30/#31, oxo-flow-atacseq #14/#15, oxo-flow-circrna #16 |
| Shared scratch race | per-rule/per-sample `mktemp -d` scratch with staging into declared outputs | oxo-flow-chipseq #19, oxo-flow-methylseq #19, oxo-flow-rnaseq #37 |
| Scheduler contention | lower default memory + update per-repo scheduler profiles; retry no-verdict runs | engine 0.36.0 wave, 2026-12-16 |

Fix PRs carry the bench error they fix, the root cause, and before/after
engine validation. After merge, the hourly sync carries the fix into the
bench clone and the drainer retries — a green verdict then publishes its
evidence pair, closing the loop from failure to publicly verifiable pass.

## Operating the fleet

See [operations.md](operations.md) for the unified `BENCH_HOME` layout, the
bootstrap, `host.env`, and the tagged cron block. Fleet state lives in
`bench/bench.json` (every 5 min) and `status/fleet.json` (fleet runs);
the raw snapshots are linked from the [status page](/status/).
