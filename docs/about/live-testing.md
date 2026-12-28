---
description: "The community practice for live-testing catalog workflows end-to-end on a real server: the checklist, the evidence a run must leave, and the rating it can earn."
---

# Live testing — the community practice

This page codifies the practice developed while live-testing catalog
workflows end-to-end on a real server with the oxo-flow CLI
(2026-08 founding campaign; today's per-rating counts are the live counters
on the [catalog home page](../index.md) — ratings re-verify as ports move).
It is a **reference paradigm**, not a policy: follow the checklist with or without an AI
assistant — the AI layer (the [`live-test` skill](https://github.com/oxo-flow-community/oxo-flow-community.github.io/blob/main/skills/live-test/SKILL.md))
just executes the same steps faster.

**Why live-test at all** — `dry-run` proves the graph parses and the
plan is schedulable; it does not prove tools run, environments resolve,
or outputs validate. Every workflow in the catalog must therefore pass
a full `oxo-flow run` against minimal real data before it earns the
*live-verified* rating. The practice below is the cheapest reliable way
to get there.

## The four principles

1. **Minimal data, maximal coverage** — at least 2 samples/pairs, tiny
   enough to finish in minutes, structured enough that every tool in
   the pipeline has real signal to compute (see [fixture design](#fixture-design)).
2. **One generator, three products** — genome, annotation and reads are
   emitted by a single deterministic script. Mixed-origin fixtures are
   the single most common live-test failure class.
3. **Never change semantics** — fixes tune resource labels, naming,
   isolation and environment pins; they never alter what the pipeline
   computes. Anything that needs user-scale data becomes a documented
   [gated contract](#gated-contracts), not a silent change.
4. **Evidence over guessing** — the checkpoint file is the source of
   truth for failures ([diagnosis](#diagnosis)); every fix commit cites
   the live error it addresses.

## Before you start

- **Group by difficulty.** Sort workflows: pure-conda before docker,
   single-sample before cohort, no-reference before reference-gated.
   Work the list easy → hard; never deadlock on one repository — park
   it and move on.
- **Right-size the machine.** 4 vCPU / 4 GB RAM runs every catalog
   workflow *except* the user-data-gated steps; that is deliberate — a
   small box exposes resource bugs a big one hides. Anything smaller
   than 2 GB starts failing for the wrong reasons.
- **Lane budget.** Run at most `BENCH_MAX_LANES` repositories concurrently
   (default 2). On a small 4 vCPU / 4 GB box keep 2: beyond that, memory
   contention (conda solver + R + JVM peaks) kills unrelated runs and wastes
   the whole queue. On a cluster bench with spare scheduler capacity (e.g.
   `slurm` mode, where per-rule resources are enforced by Slurm), raise
   `BENCH_MAX_LANES` in `host.env`. The harness enforces the bound with
   per-lane file locks.
- **Mirror neutrality.** A workflow repository must work against both
   international sources and CN mirrors — pins go in the repo, mirror
   choice goes in the environment. Test-environment proxy or mirror
   configuration must **never** be committed to a workflow repository.

## Fixture design

The pattern that works (one `test/fixtures/generate_fixtures.py` per
workflow, fixed seed, committed alongside the generated files):

- **Reads are derived from the shipped genome** — drawn from feature
  regions so alignment, quantification and annotation steps all see
  signal; ~0.5 % substitution error; Phred-30+ qualities.
- **The annotation is self-consistent** — unique transcript ids, exons
  inside transcript bounds, `gene_id` matching the gene feature. Tools
  like gffutils/RSeQC hard-fail on reused ids across loci
  (`End of last exon (2000) does not match end of feature (500)`).
- **Tool-shaped signal, added on demand** — preseq needs a duplicate
  count curve (≥4 multiplicity levels); DamageProfiler needs per-position
  depth above its `-t` threshold; DADA2 needs amplicon template
  structure; circRNA callers need back-splice junctions; DESeq2 needs a
  two-condition signal. Add each only when a tool demands it, and note
  why in the generator docstring.
- **Read-name contracts** — `/1` `/2` mate suffixes (AdapterRemoval v2
  rejects files without them); duplicate tags *before* the suffix
  (`@read_dup1/1`, never `@read/1_dup1` — bwa mem pairs by name after
  stripping the trailing `/1` or `/2`).
- **Paired-end arithmetic** — inserts sized so mergers (AdapterRemoval)
  can overlap; spliced reads assemble exon segments along the
  transcription direction.
- **Regeneration is idempotent** — the generator overwrites its
  outputs; one-shot post-processors (e.g. adding duplicates) must start
  from the pristine fixtures (`git checkout` the base first), or they
  stack tags on tags.

## Resource adaptation

The engine gives every rule two pairs of placeholders — `{threads}` /
`{memory}` (the declaration, pool semantics) and `{effective_threads}`
/ `{effective_memory_mb}` (the machine-clamped reality). Rules that
embed resource-sized flags use the effective pair:

- `bwa -t {effective_threads}`, `samtools sort --threads {effective_threads} -m 512M`
  (samtools' default 768 MB/thread over-allocates and dies with
  `couldn't allocate memory for bam_mem` on small boxes);
- `-Xmx{effective_memory_mb}m` for JVM tools instead of HPC-scale
  hardcodes;
- container `--memory` is clamped to the machine by the engine itself
  (a `72G` label runs as `--memory 4G` on a 4 GB box — cgroup-aware
  tools like Cell Ranger see an honest limit);
- **the machine ceiling counts swap** — RAM + swap is the backable
  budget the kernel will actually use under pressure; pass
  `--max-memory` to pin it to RAM only when latency matters more than
  headroom.

These are the semantics-preserving fixes: the workflow still declares
its upstream labels, only the *tool-facing* numbers adapt.

**Scheduled clusters.** When the engine submits one job per rule to a batch
scheduler (for example the `slurm` backend), let the scheduler enforce
per-rule resources instead of clamping threads. Keep fixture jobs small in
memory and walltime so they backfill around production workloads: a job
asking for more memory than the busy nodes have free, or for a walltime
longer than the backfill window, sits pending while smaller jobs start.
Know which layer sets the job limit: a scheduler profile's default memory and
walltime passed as extra arguments can be appended after per-rule directives
(last flag wins) and override declarations — a rule-declared production-scale
walltime (e.g. 20h) otherwise keeps a tiny fixture pending under backfill —
and per-checkout profile files generated "when absent" do not pick up host
configuration changes — update them with the configuration. Under contention,
stop your own pending runs and cancel your own jobs cleanly; never disturb
other users' work.

## Gated contracts

Some pipelines legitimately require data no repository can ship.
Instead of failing or faking, the port documents a **gated contract**:

- the gate is an explicit config switch (e.g. `run_gtdbtk = false`,
  `annotate_vep = false`, `skip_ref_downloads = true`);
- the README states exactly which rules the gate covers and what the
  user must provide to lift it (GTDB-Tk's ~100 GB database, a VEP
  cache, a GRCh38 bundle…);
- the live test runs with the gate closed, and the catalog entry's
  `quickstart_note` says so honestly.

Engine 0.37+ makes `dry-run` refuse missing required source inputs. The fleet
static check therefore passes `--data-gated` for registry entries whose
`quickstart` is `oxo-flow dry-run ...`: a clean-checkout dry-run whose *only*
blockers are `missing_source` findings is recorded as passing with a
`data-gated: N missing-source input(s)` note (the plan still rendered). Any
validate/lint failure or non-`missing_source` blocker (shell safety, command
preparation, wildcard validation, cluster plan gate) still fails the check.
This proves the DAG/plan renders cleanly without claiming the external data is
present.

Gated does not mean untested. Every gated/optional branch must have an
**executed test with the gate enabled** — using a minimal deterministic fixture
or stubbed tool at the boundary when real data/runtime is unavailable — and
must assert real outputs/exit behavior, not merely plan rendering. Clearly
separate what was executed from what was only statically inspected; a branch
that cannot be executed is an explicit blocker/boundary, not a silent pass.
Gated branches remain rated below live-verified until evidence covers them,
even when their separate executed tests pass — see the
[curation ladder](curation.md).

## Branch-complete testing

A default-path green is not full validation. Every logic branch in the
workflow — including default-off/gated branches — must be exercised with the
gate enabled and pass before the repository is considered verified:

- **Execute the branch**, not just `dry-run`/`grep`: provide a minimal
  deterministic fixture or a stub at the external-tool boundary and run the
  rule/script; assert concrete output contents/counts/exit status.
- **Failure and rerun paths**: inject a tool failure and verify the rule exits
  non-zero and does not leave stale/placeholder outputs; rerun twice and verify
  old results are cleared or replaced atomically.
- **Numeric/scientific assertions**: where a branch computes a statistic or
  transforms records (odds ratios, filtering, merging, aggregation, sample
  columns), test a known synthetic input against the expected value.
- **Honest labeling**: the PR/test output states which branches were executed
  and which checks are static-only; never describe a static check as an
  executed test. Reviewers verify this evidence matrix.

## What a live verdict covers

A live test proves the workflow runs end to end in the configuration that was
executed: the shipped tiny fixtures plus any profile or fixture overrides the
operator supplied, with branches gated off by that configuration skipped. It
does not silently generalize to gated branches, network downloads, or
fixture-specific overrides.

Each workflow page therefore carries a **Live-test profile** section (rendered
from the registry's optional `live_profile` field) that records:

- what the live run exercised and in which configuration;
- **Profile overrides** — fixture, reference, or config overrides supplied by
  the operator profile or shipped as fixture defaults;
- **Not exercised by the live run** — branches, downloads and opt-in modes
  outside that configuration, with a link to the workflow repository README
  for the full boundary.

A live-tested verdict means every scheduled rule in that configuration
completed; it is not a claim about paths the profile gated off. Where a run
used overrides or has off-path branches, the entry's Live-test profile lists
them; the workflow repository README remains the authoritative source for the
complete fidelity and verification boundary. Complete verification additionally
requires branch-complete executed tests (see above) and independent scientific
audit; neither replaces the honest live-verdict boundary.

## Execution & monitoring

The `scripts/live-test/` harness (documented in the [skill
reference](https://github.com/oxo-flow-community/oxo-flow-community.github.io/blob/main/skills/live-test/references/harness-scripts.md)) runs
the queue:

- **`BENCH_MAX_LANES` lanes (default 2)** via `flock` on one lock file per
  lane — blocked runners form a FIFO; only that many repositories execute at
  any moment (`wf-run.sh` hashes repo names with
  `cksum % BENCH_MAX_LANES`; lane 0 uses `oxo-run.lock`, lane k uses
  `oxo-run<k+1>.lock`). An explicit `BENCH_MAX_LANES` env wins; otherwise
  `wf-run.sh` extracts only that key from `etc/host.env` without sourcing
  the file, so per-repo launch env exported by `autolaunch.sh` reaches the
  engine and compute jobs intact; malformed values fall back to 2 lanes.
- **Fresh report per run** — before invoking the engine, `wf-run.sh`
  clears stale `.oxo-flow/checkpoint.json`, its `.status` marker, and older
  `.oxo-flow/reports/report-*.json` files under the lane lock, so a report
  bound to the current surface reflects only the current run and cannot carry
  historical failed rules; cleanup is path-guarded and fails closed.
- **A supervisor** parks repositories that stall (>30 min without rule
  activity) or fail three times with the same signature — parked repos
  stay out until a fix lands.
- **Verdicts** are the `run end: exit=N` lines; exit 0 is the only
  pass. On success the engine also writes
  `.oxo-flow/reports/report-*.json` — the reference snapshot for
  reviewers.

Run the supervisor and a disk watchdog from cron on the test server —
after reboots, crontabs vanish and the queue degrades silently.

## Diagnosis

When a run fails, read the **checkpoint**, not the log tail:

```bash
python3 - <<'EOF'
import json
d = json.load(open(".oxo-flow/checkpoint.json"))
print("failed:", d["failed_rules"])
for k, v in d["rule_runs"].items():
    if v.get("exit_code") not in (0, "0") and v.get("exit_code") is not None:
        print(k, "|", v.get("exit_code"), "|", str(v.get("stderr_tail", ""))[-400:])
EOF
```

Two traps the campaign hit repeatedly:

- **The visible ✗ is not the failure.** The engine aborts fast and the
  last scheduled rule's WARN lines sit right before the generic
  `workflow execution failed` — the *real* failing rule is in
  `failed_rules`, its stderr in `rule_runs`.
- **`Shell exited 0 but declared outputs are missing`** means the tool
  wrote somewhere else (cwd quirks, `%`-placeholder naming, stale
  state) — locate the actual artifacts before touching the shell.

Recurring failure classes, each with its live symptom, root cause and
fix pattern, live in the [failure catalog](https://github.com/oxo-flow-community/oxo-flow-community.github.io/blob/main/skills/live-test/references/failure-catalog.md)
— consult it before debugging from scratch.

## Rerun safety

The fleet always runs the full graph with `--rerun` (see
[Bench heartbeat](#bench-heartbeat)); a live test must therefore survive a
dirty work directory and give the same verdict twice. A cached "nothing to
do" green is not a live test. Rerun-only failures recur in four shapes:

- **Tools that refuse to overwrite** — VEP refuses an existing
  `--stats_file`, Manta/Strelka config rules refuse an existing run
  directory, rMATS reuses a stale temp prefix from an earlier run,
  `gzip`/`pigz` refuse an existing `.gz`, `bcftools index` writes only with
  `-f`, and MultiQC reuses a report directory. Remove the rule's stale
  output at the start of the rule **and** pass the tool's overwrite flag
  (`--force_overwrite`, `-f`, `--force`, `--overwrite-output`); either
  alone is fragile.
- **Stale publish directories** — a rule that regenerates into a directory
  which already exists nests the new tree inside the old one
  (`mv new old` → `old/new`) or leaves inactive files behind for the next
  consumer. Clear the rule-scoped output directory before publishing, not
  only the files you expect.
- **Stale tool scratch** — temp/prep directories keyed only by sample name
  keep settings from an earlier run (a read-length change in the config is
  ignored because the temp metadata still says the old value). Clear the
  tool's scratch before it validates or reuses it.
- **Stale derived files inside a directory input** — consumers read every
  file matched by a pattern; old-format files left by earlier runs break
  them. Constrain the glob or clean the producer's output.

Guard the fixes in `test/` with static checks (shell/AST assertions that
the cleanup or overwrite flag is present) and include a mutation self-test
that reverts the fix and expects the check to fail — a check satisfied by a
docstring or an unrelated line is worse than none.

## Isolation and strict shells

Live runs execute rules in parallel and reruns reuse the work directory;
both expose shared state.

- **Private scratch per rule instance.** Create a unique directory with
  `mktemp -d "${TMPDIR:-/tmp}/<rule>.<instance>.XXXXXX"`, trap its removal
  on `EXIT`, have the tool write there, then validate and `mv` the declared
  outputs into place. Never use a fixed `tmp.txt`, a shared `--TMP_DIR`, or
  another rule's working directory for scratch — including per-sample tools
  invoked in parallel.
- **Never write beside a tool's inputs.** Inputs are often symlinks to
  shared staged references or to another rule's output; a tool's implicit
  sidecar (an index, a report, FastQC's default `<input>_fastqc/`) lands in
  that shared directory and races with other instances. Give the tool an
  explicit output directory (`--outdir`, `-o`, `--out`, `-T`) and move the
  result into the rule's own declared path.
- **Make failure impossible to mask.** Put `set -euo pipefail` on every
  shell, then remove the masking patterns that make a broken rule look
  green: `touch` placeholders before the command, `tee` inside a pipeline
  without `pipefail`, `cmd || true`, a trailing `mv`/`rm` whose status
  hides the failed command, and `[ -f x ] && ...` chains used as guards.
  Replace them with explicit checks that fail closed, and validate outputs
  are non-empty where the consumer requires it.
- **Strictness also exposes races.** Under `set -e`, an idempotent-looking
  guard such as `[ ! -f link ] && ln -s src link` fails with `EEXIST` when
  two instances create the same link concurrently. Use
  `if [ ! -e link ]; then ln -s src link 2>/dev/null || true; fi` followed
  by a fail-closed `[ -f link ] || exit 1` check, and exercise it
  concurrently.
- **Every declared output exists on every branch.** A zero-cell or
  empty-input branch still has to emit the file its consumers declare (an
  empty-but-valid table); if that is impossible, the branch must be gated
  off, not silently skipped.

## Fix discipline

1. One commit per fix, body citing the live evidence
   (`Live: 'sort: invalid option -- F' from the pinned image's samtools…`).
2. Push, sync the test server, requeue — and verify the *fixed* tree
   actually ran (server trees drift: stale checkouts, partial syncs,
   mirrors lagging on branch refs).
3. Update the docs the fix affects in the same change.
4. A second reviewer diffs and merges; live-verified evidence is
   stamped only against the exact tree that passed.
5. Record every new failure class in the [failure catalog](https://github.com/oxo-flow-community/oxo-flow-community.github.io/blob/main/skills/live-test/references/failure-catalog.md)
   — that file *is* the accumulating institutional memory this page
   promises. Update it as part of the fix that discovered the class.
6. Exercise every gated/optional branch when enabled with executed tests
   (minimal deterministic fixture or boundary stub), including failure and
   rerun injection; the independent reviewer checks that evidence and blocks a
   default-path-only validation.
7. A container→conda/pixi conversion must replace every container directive
   with a real pinned environment (or trusted pinned installer whose artifacts
   are checksum-verified); wrapper-only packages and missing entry points are
   blockers, and helper edits must change the env key.
8. Every finding from an independent scientific/reliability audit must be
   verified, fixed, tested (including gated branches), and re-reviewed by a
   fresh non-author subagent before it is closed.

## With or without AI

- **Without AI**: follow the checklists above literally; the harness
  scripts run the queue for you; the failure catalog short-circuits
  most debugging.
- **With AI (Claude Code)**: install the
  [`live-test` skill](https://github.com/oxo-flow-community/oxo-flow-community.github.io/blob/main/skills/live-test/SKILL.md) (`/live-test`),
  point it at a server and a batch of repositories; it executes the
  same loop — group, fixture-check, run, diagnose via checkpoint, fix,
  archive the finding — with the campaign scripts and catalog as its
  reference.

Either way, the acceptance bar is the same: **every catalog workflow
runs end-to-end via the CLI on real minimal data, or it is honestly
documented as gated.**

## Bench heartbeat

The bench server publishes an operational heartbeat to the site's orphan `bench`
branch every five minutes, and — with the automation lines in the same cron
block — also keeps the whole catalog under live test by itself: hourly
`sync-repos.sh` clones/fast-forwards every workflow in `data/pipelines.json`
into `runs/repos/`, and the five-minute `autolaunch.sh` drainer launches
never-run, then failed, then stale-green repos (`BENCH_MAX_LANES` concurrent
lanes, default 2, parked repos excluded, the supervisor keeps park/unpark
decisions). Repos are skipped
as already verified only when their last verdict is green and newer than the
recorded launch, their HEAD and `BENCH_ENGINE_VERSION` are unchanged, and the
launch is younger than `BENCH_FULL_PASS_DAYS` (default 30 days);
`BENCH_VERIFY_ALL=1` forces a full pass. The cron block is
installed by `scripts/bench-host/bootstrap.sh` (see `docs/about/operations.md`
"Bench heartbeat" for the unified `$BENCH_HOME` layout); one of its lines is
equivalent to:

```cron
*/5 * * * * BENCH_HOME=$HOME/oxo-bench /bin/bash $HOME/oxo-bench/site/scripts/bench-host/publish-bench.sh
```

The token (`BENCH_TOKEN`) is a fine-grained token with `contents:write` on the site
repository only (and optionally `Actions: write` for the host-cron watchdog
dispatch; a dedicated `$BENCH_HOME/etc/actions-token` is preferred), and lives in
`$BENCH_HOME/etc/bench-token` on the host — never in a
chat, commit, or workflow file.

**Engine upgrades are re-verification events.** When a new engine release lands,
install the binary and update `BENCH_ENGINE_VERSION` in `host.env`; the next
drainer tick sees the engine version differs from each repo's launch record
and re-runs every non-parked repo with `--rerun`. Launch records carry the
engine version, so an upgraded host never treats old-engine evidence as
current: the evidence publisher logs `engine log version <old> !=
BENCH_ENGINE_VERSION <new>` and skips those repos until a fresh pass publishes
a new pair. Environments are keyed by environment-spec content, not by engine
version, so an engine upgrade alone rebuilds no environment. A site-side
`data/engine-compat.json` pin constrains site/CI verification for a known
engine-side incompatibility; the bench host does not consult that file and
still re-runs the repo on an engine change.
The `/status/` page shows `bench online/offline`, the running lanes, queue length, and
free disk. The heartbeat is operational state, not evidence: a stale heartbeat is
displayed as offline, and live evidence comes from the fleet store — the
surface-bound pair on the site repository's `evidence` branch. A bench pass is an
operational verdict until `publish-evidence.sh` has published that pair; the rating
then follows the store on the next fleet run.

Exactly one publisher per host (§5) — but the guarantee has two layers, because a
second publisher corrupts the first: each reclaims worktrees it judges stale and
would force-remove the other's live one, which still has the branch checked out.
`publish_status_tree` therefore takes a blocking `flock` on a lock file beside the
repo's git dir, so concurrent calls serialize instead of racing (and, on shared
storage, so do publishers on different login nodes). Because that lock *blocks*,
the repo-shipped wrapper (`scripts/bench-host/publish-bench.sh`) adds a non-blocking
`flock` of its own and exits 0 when another tick is mid-flight, so queued ticks can
never pile up.

The publisher bounds each of its own git calls (`GIT_TIMEOUT` in
`scripts/fleet/publish.py`), so one stalled connection cannot hold either lock
forever: the call fails, the tick ends, and the lock is released. Do not wrap the
call in a shorter external `timeout`: SIGTERM skips the publisher's cleanup,
leaving a worktree pinned to the branch, and it manufactures that leftover on every
slow tick. If a belt-and-braces backstop is wanted, make it generous enough never to
fire mid-tick. The publisher reclaims such leftovers on the next tick, but a
repeating `git checkout --orphan` failure means the cleanup is being cut short (see
the failure catalog).

To check the token and publisher without touching the real `bench` branch, run the
manual `bench-check.yml` workflow. It publishes a throwaway heartbeat, reads it back
and deletes the probe branch. It proves token/publisher readiness, not that the
server's five-minute cron is alive — only a fresh `bench` heartbeat proves that.

## Live evidence

A passing run becomes machine-checkable evidence when a surface-bound pair is
published to the fleet store — the site repository's `evidence` branch — under the
workflow's name:

```
evidence/<repo>/evidence/live/<surface-version>-<surface-hash>.json
evidence/<repo>/evidence/live/<surface-version>-<surface-hash>.report.json
```

The bench host automates this. `scripts/bench-host/publish-evidence.sh` runs from
cron every 15 minutes (installed by `bootstrap.sh`). For each non-parked clone in
`runs/repos`, it reads the last-run window the same way the heartbeat does; only a
pass (`exit=0`) with a report from that run qualifies. The run is bound to the
checked-out commit by the engine log header (`.oxo-flow/logs/oxo-flow.log`, plus
rotated `.1`, `.2`, …): its `started_at` must fall inside the last-run window, its
`git_sha` must equal the clone's `HEAD`, and a recorded launch state mismatch in
`var/test-state.tsv` skips until a fresh run exists at that HEAD. The newest
`.oxo-flow/reports/report-*.json` must have mtime inside the engine run window;
absent or ambiguous reports are skipped with a logged warning. The surface hash
comes from the recorded commit sha (`git archive <sha>`) in a temporary export —
the host clone is never left dirty — and `HEAD` is re-read before publishing,
skipping if it moved. The store is checked read-only for an entry with
`exit == 0`, the same commit, the host's `BENCH_ENGINE_VERSION`, and a verifying
report SHA-256; when current, it skips. Otherwise it builds and publishes the
pair idempotently, using the same
`$BENCH_HOME/etc/bench-token`, non-blocking `flock`, per-branch publisher lock,
and bounded git timeouts as the heartbeat publisher.

The fleet accepts the evidence only when the schema and surface hash match the
current workflow, `exit == 0`, the engine/date fields are present, the report
hash verifies, and the report is failure-free: Execution Status contains only
`success` rows (exit `0`) and `skipped (when false)` rows (exit `-`), Dashboard
Pipeline Status does not report failed tasks, Failure Diagnosis is absent or
empty, and top-level `failed_rules` is empty. Malformed report JSON fails
closed. The live runner clears `.oxo-flow/checkpoint.json`, its `.status`
marker, and old engine reports before each run so historical failed rules
cannot be folded into a current report. A stale or unclean entry shows
`stale <date>`, not a green badge. Manual
publication into the same store is still available:

```bash
python scripts/live-test/publish-evidence.py --repo-dir <clone> \
  --commit <sha> --engine-version <version> \
  --report .oxo-flow/reports/report-*.json \
  --operator <handle> --store --site-checkout <site checkout>
```
