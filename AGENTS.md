# AGENTS.md — working agreement for this repository

This file is the operating manual for AI agents (and humans) contributing to
the oxo-flow community catalog site and its automated live-test bench.
It consolidates the standing directives, the architecture, the fleet
protocol, and the hard-won lessons from the first 48 hours of the bench
program. Read it before touching anything; when in doubt, prefer the
conservative, evidence-first option.

## 1. What this repository is

`oxo-flow-community.github.io` is the catalog site for oxo-flow workflows:
a registry (`data/pipelines.json`) is the single source of truth, pages are
generated from it (`scripts/generate.py`), and a fleet pipeline publishes
status and live-test evidence. The bench program (issue #128 §5) runs every
catalog workflow end-to-end on a real HPC cluster and turns failures into
reviewed fixes.

## 2. Standing directives (from the maintainer)

1. **Coverage**: every workflow in the catalog is live-tested automatically;
   the registry is the inventory.
2. **Honest verdicts**: a live test is a complete run of the workflow's full
   computation on real (simulated, tiny, deterministic) data. Cached
   "up-to-date" greens do not count; force re-runs with `--rerun`. A default
   path green is necessary but not sufficient: every logic branch, including
   default-off/gated branches, must also have executed tests when enabled
   (directive 14).
3. **Cadence**: a repo or engine change triggers a run immediately; with no
   changes, re-verify at most once per month (configurable). Implemented in
   `scripts/bench-host/autolaunch.sh`: a repo is (re)launched when it has
   never run, its last verdict failed, its checkout HEAD or the engine version
   (`BENCH_ENGINE_VERSION` from `etc/host.env`) changed, or its last launch is
   older than `BENCH_FULL_PASS_DAYS` (default 30). Unchanged repos are skipped
   with `verified <age>d ago; unchanged`. Launch state lives in
   `$BENCH_HOME/var/test-state.tsv` and is written at launch time; operators
   force a full pass with `BENCH_VERIFY_ALL=1`.
4. **Visibility**: verdicts, failing rules, and the engine's own root
   causes are public on `/status/` (heartbeat v2, every 5 minutes).
5. **Review protocol**: every PR is audited by a fresh **non-author**
   subagent against the GitHub remote before merge. A review that returns
   `No` blocks the merge until fixed and re-reviewed. Reviewers verify the
   branch/runtime test evidence (not just dry-run or default-path results)
   and that claimed executed tests actually exercise the fixed logic.
6. **Merge policy**: catalog workflow repos may be auto-merged after a
   passing independent review — **except `WangLabCSU/oxo-flow-venus`,
   which is PR-only and merged by a human**.
7. **Portability**: the bench deployment lives under one `BENCH_HOME` root,
   configured by one `etc/host.env`, installed by one idempotent
   `scripts/bench-host/bootstrap.sh`. Moving hosts is a re-run, not a
   migration project.
8. **Good citizenship**: everything under `BENCH_HOME`; the fleet touches
   only its own tagged crontab block; conda solves are single-instanced so
   they never contend with research workloads; parked repos stop consuming
   compute until fixed.
9. **Downloads/installs**: necessary data and tools are allowed; stage them
   under `BENCH_HOME` (`refdata/<repo>/`, tools in `BENCH_HOME/pixi`,
   host-side artifact caches under `$BENCH_HOME/var/` configured by `export`
   lines in `etc/host.env`). Never commit staged references into workflow
   repos. Host-side paid/internal mirrors and cache endpoints stay host-side
   only: never write them into a workflow repo, site page, commit, or public
   log; public docs cite only public upstream URLs.
10. **Working hours**: the *cluster* runs 24/7; the *agent's own* heavy work
    (subagent dispatches, probing) happens only in off-peak model pricing
    windows (Beijing time: weekdays 09–12 and 14–18 are peak; evenings,
    nights, weekends, holidays are off-peak).
11. **Concurrency**: at most **2** subagents concurrently.
12. **No secrets**: never put tokens, licenses, or credentials in chat,
    commits, workflow files, or repo files. Host-side secret files stay
    host-side with `0600`.
13. **Full container conversion**: converting a workflow from docker/singularity
    to conda/pixi must cover every rule and gated branch, not just the default
    path. Use real pinned packages or repo-local installers that fetch
    checksum/version-pinned upstream artifacts; a wrapper-only package or
    silently missing binary/model is not a conversion. Content-address
    environments and embed a helper-bundle hash in the env spec so helper
    edits invalidate the env key (the spec's embedded hash must be updated;
    tests fail on a stale hash). If the bench host cannot satisfy an upstream
    runtime constraint (e.g. glibc >= 2.34), fail fast, document the boundary
    honestly, and never count it as verified.
14. **Branch-complete testing**: every logic path and branch, including
    default-off/gated flags, must be executed and pass before a repository is
    considered verified. When upstream data/runtime is unavailable, use
    minimal deterministic fixtures or stubbed tools to execute the branch, and
    state exactly what was executed vs only statically inspected. Include
    failure/rerun injection and numeric output assertions so a technically
    green but scientifically wrong path cannot pass.
15. **Scientific audit loop**: live-passed repositories are audited
    independently for scientific accuracy, stability/reliability, professional
    logic, and result accuracy/stability. Every verified finding must be
    fixed, tested (with gated branches exercised when enabled), and
    re-reviewed by a fresh non-author subagent before closure; correctness,
    reproducibility, or honest-test defects are never waived as "just nits".

## 3. Architecture map

```
data/pipelines.json ──generate.py──▶ docs/pipelines/*.md + pages
        │
        ├─ sync_registry.py / scripts/fleet/*  ──▶ status/fleet.json (static checks)
        └─ bench program (issue #128 §5)       ──▶ bench/bench.json (live heartbeat v2)

bench host (BENCH_HOME):
  site/            this repository (fast-forwarded by hand)
  engine/oxo-flow  pinned engine binary
  runs/repos/      catalog clones (sync-repos: clone/fast-forward, never deletes)
  runs/logs/       per-repo run logs + cron logs
  etc/host.env     the ONLY per-host config (labels, python, node exec, launch mode)
  etc/bench-token  publisher token (0600)
  etc/actions-token optional watchdog dispatch token (0600, Actions: write)
  etc/parked.txt   parked repos (supervisor-managed)
  etc/profiles/    per-repo launch args (<repo>.args), launch env files (<repo>.env), env-spec allowlists (<repo>.envs), prelaunch hooks (<repo>.pre)
  var/log/         publisher, sync, env-prebuild, autolaunch logs
  var/env-staged.txt  content-keyed env build marker
  pixi/            userspace pixi (for pixi-spec workflows)
  refdata/<repo>/  staged references (operator-side; never committed)
```

**Cron block** (installed/updated by `bootstrap.sh`; one tagged block):
`publish-bench` and `lane-supervisor` and `autolaunch` every 5 min,
`ff-site` every 15 min (merged site code reaches the host without a
re-bootstrap), `publish-evidence` every 15 min, `dispatch-watch` every 30 min
(host trigger for `automation-watch.yml`; workflow schedule is the host-down
fallback), `sync-repos` hourly at :50, `env-prebuild` hourly at :10,
`disk-watchdog` every 10 min.

## 4. The fully automated live-test loop

```
sync-repos (hourly)      registry → runs/repos (clone/ff; never deletes;
                         empty-clone debris is detected and re-cloned)
env-prebuild (hourly)    build every declared spec at the HASHED name runs
                         resolve (<stem>-<sha256(spec)[:8]>) with a
                         section-aware pin audit (channels/pip skipped);
                         pixi.toml via pixi install; single-instance flock;
                         content-keyed marker keeps re-runs cheap
autolaunch (5 min)       never-run → failed → oldest-green; ≤BENCH_MAX_LANES
                         lanes (host.env, default 2);
                         env-check gate (bounded, timeout 120); per-repo
                         args from etc/profiles/<repo>.args; optional
                         <repo>.pre hook before launch; optional <repo>.env
                         launch environment sourced only for that run
compute                  LAUNCH MODES (host.env BENCH_LAUNCH_MODE):
                         - node: whole engine inside one srun step (oxo-node)
                         - slurm: engine driver on login node; native
                           [cluster] backend submits ONE JOB PER RULE to
                           Slurm (per-rule resources drive limits)
supervisor (5 min)       parks 30-min-stalled / 3×same-signature-failing
publisher (5 min)        heartbeat v2: lanes, queue, disk, per-repo tests
                         (verdict/exit/failing rule/root cause) → /status/
publish-evidence (15 min) passing run → surface-bound evidence pair in the
                         site evidence branch (idempotent, flocked) →
                         badge flips legacy/stale → valid
```

**Launch-matrix reality (verified)**: the compute node has no outbound
egress; environments and references must be staged login-side. The node is
much larger than any single step we used to impose — prefer letting the
scheduler enforce per-rule resources (slurm mode) over clamping threads.

## 5. Triage playbook (failure classes → fixes)

Diagnose from the **last-run window only** (logs accumulate history and lie):
`awk '/run start:/{buf=""} {buf=buf $0 "\n"} END{printf "%s", buf}' log`.

| Class | Signature | Fix pattern (precedent) |
|---|---|---|
| Fixture/config default | "does not exist and no rule produces it" with shipped-fixture mismatch | align defaults with shipped fixtures (mag #46) |
| Declared-output contract | consumers require a dir the producer never declares | declare + publish the dir (mag #47/#48) |
| Byte-exact linking artifact | directory input with file-producing rules; no producer | drop the input; `depends_on` carries ordering (mag #49/#50) |
| Backend unavailable | docker/singularity required, unusable on host | port to conda env specs with era-consistent pins (atacseq #12, chipseq #17, nanoseq #14) |
| Threads over node budget | "resource budget too small" pre-flight refusal | clamp to the node with deviation comments (clindet #22), or run in slurm mode |
| Env naming gap | `EnvironmentLocationNotFound: <name>-<hash8>` | build at the hashed name from the owning spec (env-prebuild v3); never plain-name alias |
| Reference data | large downloads / air-gapped node | stage under `refdata/<repo>/`, wire via etc/profiles/<repo>.args |
| Engine lazy setup | env setup attempted despite `--skip-env-setup` on reference paths | stage that env too; report engine behavior |
| Rerun-only overwrite failure | tool refuses existing output / stale dir nesting under `--rerun` (VEP stats, Manta runDir, rMATS tmp, MultiQC/data dirs) | clear rule-scoped outputs at start + overwrite flags; guard tests (varlociraptor #29, tcasia #6, clindet #28, rnaseq #39) |
| Masked shell failure | tool works by hand but the rule fails opaquely; `touch`/`tee`/`\|\| true` hides the status | strict `set -euo pipefail` + fail-closed validation; real tool probe before/after (sarek #30/#31, atacseq #14/#15, circrna #16) |
| Shared scratch race | intermittent wrong/missing output across parallel instances | per-rule/per-sample `mktemp -d` under `${TMPDIR:-/tmp}` + trap; never write beside inputs (chipseq #19, methylseq #19, rnaseq #37) |
| Scheduler contention | jobs pending `(Priority)` with the old default memory | lower default mem + update per-repo `profiles/bench-slurm.toml`; cancel own pending jobs; drainer retries no-verdict runs |
| Wrapper-only conda package / hidden deps | bioconda package installs wrappers but omits binaries/models or runtime deps | repo-local installer from pinned upstream release artifacts (checksum/size verified); pin full closure; verify real entry points (snparcher #38, nanoseq #22) |
| Fake-green / stale-output branch | `\|\| true`, trailing `touch`/`mv`, empty placeholder output, or stale files after `--rerun` | strict `set -euo pipefail` + fail-closed output checks; clear rule-scoped outputs; add failure-injection + rerun tests; execute every gated branch |
| Unpinned transitive closure | spec claims pinned but solver/pip pulls unpinned deps or mutable git tags | pin full conda/PyPI closure and immutable commits; audit solver/package lists; let spec hash change |

Every fix PR: quote the bench error (or audit finding), state the root cause,
show before/after engine validation (validate + dry-run in a UNIQUE staging dir
on the host) plus executed branch tests (or clearly labeled minimal-fixture/stub
tests) and their evidence, and end with the Generated-with line. Never merge
without an independent review.

## 6. Lessons learned (hard-won — do not relearn these)

1. **The campus egress lies in several ways**: clones that "succeed" with
   zero commits; fetches that return stale refs (a "successful" update with
   nothing new); single connection attempts that time out then work on
   retry. Verify with out-of-band ground truth (`ls-remote`, GitHub API)
   before declaring anything updated; retry, don't "fix".
2. **Git hygiene**: never `git add -A` on a branch you did not inspect — it
   shipped an undisclosed second commit into a PR once. Stash or commit
   before switching branches.
3. **Review independence pays**: rounds returned `No` repeatedly and caught
   real defects every time (dead migration code, destructive `rm -rf`,
   `===`-parsing bugs, a 100644 exec bit, duplicate flags, section-blind
   pin audits, root-path mismatches). Treat `No` as the system working.
4. **Directory-as-input is unresolvable** under byte-exact linking; sweep
   for the whole class, not one instance, and don't over-claim "complete"
   until an independent sweep confirms it.
5. **Plain-name env sharing is unsound**: whichever repo staged a shared
   name last "stomps" it; aliasing hashed→plain inherits the stomp.
   Content-addressed (hashed) builds are the only sound sharing unit.
6. **Pin audits must parse specs properly**: `channels:` entries are not
   packages; `pip:` subsections have no conda-meta; channel-prefixed
   (`conda-forge::r-base=4.2.3`) and hyphenated names need explicit
   handling. Test the audit against real catalog specs, not fixtures only.
7. **Locks can starve the system**: a hung conda solve held the prebuild
   flock for ~2 hours while every tick skipped. Bound long operations and
   alert on repeated "holds the lock; skipping".
8. **Diagnostics live in several places**: engine report JSON, checkpoint
   failed_rules, per-rule stderr under `.oxo-flow/logs/`, and the last-run
   window of the driver log. The driver log alone often shows only the
   abort, not the cause.
9. **Status must be computed, not narrated**: publish the same data the
   triage loop consumes (verdict/rule/root-cause) rather than a parallel
   summary; never publish synthetic greens.
10. **Evidence in workflow repos is noise**: machine-generated evidence
    belongs in fleet infrastructure (the site's `evidence` branch), not in
    upstream repos.
11. **A live test must survive `--rerun`**: a clean work directory is not
    guaranteed. Every rule clears its own stale outputs or passes the tool's
    overwrite flag; stale publish directories cause nested `mv` failures and
    silent reuse of old files. Cover the fix with a static guard test and a
    mutation self-test that removing the fix makes the check fail.
12. **Strictness reveals truth but also races**: convert masked failures to
    `set -euo pipefail` and fail-closed guards, and validate with the real
    tool rather than by reading the shell. Strict mode also turns
    `[ ! -f x ] && ln -s` into an intermittent `EEXIST`; use a guarded
    idempotent link plus a post-check and test concurrency.
13. **Isolate scratch, never write beside inputs**: shared cwd / `tmp.txt` /
    `TMP_DIR` races across parallel rules and instances; per-rule `mktemp -d`
    + `EXIT` trap, explicit tool output directories, validate and move into
    the declared path. Inputs may be symlinks into shared staged references.
14. **Engine upgrades are re-verification events; host defaults hide in
    per-repo profiles**: bump the binary + `BENCH_ENGINE_VERSION`; autolaunch
    re-runs every repo, and evidence is bound to the engine version.
    `ensure_slurm_profile` only writes absent files, so after changing
    `BENCH_SLURM_*` update existing `runs/repos/*/profiles/bench-slurm.toml`
    too; the profile now repeats normalized `--time` in extra_args because
    rule-declared 20h `#SBATCH --time` values are refused by backfill, and
    per-repo profiles may keep a larger `--mem` for memory-heavy rules (e.g.
    varlociraptor's vg giraffe at 12G OOMed). Under contention lower default
    memory/walltime and cancel only your own jobs; autolaunch plans per lane
    so a second same-hash candidate never idles the other lane.
15. **Pins must be immutable**: unpinned VCS pip installs drift between
    environment builds; pin commits/tags, let the content hash change, and
    document every override; never alias a hashed env to a plain name.
16. **Conversion done means every rule, including gated branches**: a
    default-path conversion can leave optional/gated branches on an
    unavailable backend. Sweep every rule file for residual container
    directives and verify each converted environment contains the real tool
    and command the rule invokes.
17. **Solve success is not tool presence, and green is not correctness**:
    wrapper-only bioconda packages, an unpinned library steering the solver
    to the wrong interpreter, or a placeholder success can pass validate,
    dry-run, and CI. Inspect package contents/entry points, execute branch
    tests with minimal fixtures/stubs, and add numeric assertions for
    scientific outputs (e.g. odds ratios, variant retention, sample columns).
18. **A default-path green can hide fake-green optional paths**: convert
    error-to-empty-output behavior into nonzero fail-closed behavior, exercise
    every gated branch with deterministic fixtures, and require an independent
    reviewer to verify the executed test matrix before merge.
19. **Never prune environments by name regex**: specs may omit top-level
    `name:` or carry an invalid value (the engine and `env-prebuild` fall
    back to the filename stem; the exact rule — trimmed top-level `name:`,
    one quote pair stripped, matching `[A-Za-z0-9_-]+`, else filename stem
    — is in `docs/about/operations.md`), and legacy envs can be symlinks to plain
    names. A naive keep-set regex deleted live envs and left dangling symlink
    aliases. Resolve names with `check_env_pins.py --env-name`, remove only
    truly unowned entries (including dangling symlinks), and finish with
    `env-prebuild` reporting `built=0 failed=0`.
20. **`wf-run.sh` must never source `host.env`**: extract only
    `BENCH_MAX_LANES` (explicit env wins; malformed values fall back to 2).
    Sourcing `host.env` clobbers per-repo launch env
    (`OXO_FLOW_ENV_PASSTHROUGH`, `PATH`, proxy vars) and breaks compute-node
    egress; keep launch env scoped in autolaunch's `<repo>.env` subshell.
21. **Clean staging temp dirs in every publisher**: a `mkdtemp` staging dir
    left behind leaks one directory per cron tick. Wrap writes and publish
    in `TemporaryDirectory` and test cleanup on both success and failure.

## 7. Local checks before pushing (site changes)

```bash
python -m pytest -q                 # full suite, must stay green
python scripts/generate.py          # regenerate pages; commit any drift
python -m mkdocs build --strict     # docs must build clean
git status --short                  # generated pages committed, not dirty
```

## 8. Where things are documented

- `docs/about/bench-fleet.md` — the fleet charter (directives, loop,
  triage workflow).
- `docs/about/operations.md` — `BENCH_HOME`, bootstrap, `host.env`, the
  tagged cron block, the publisher rules (two-publisher flock, timeout
  discipline).
- `docs/about/live-testing.md` — the live-testing practice and heartbeat.
- `docs/about/porting.md` — the porting playbook (historical notes).
- `skills/live-test/` — harness scripts and failure catalog.
