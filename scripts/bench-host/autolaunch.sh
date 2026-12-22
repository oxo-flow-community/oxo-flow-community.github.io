#!/bin/bash
# The queue drainer: turn the bench from "manually ignited" into fully
# automatic live testing of every cataloged workflow (cron every 5 min, via
# bootstrap.sh's tagged block).
#
# Policy per tick:
#   1. Candidates = repos under $BENCH_HOME/runs/repos that are NOT parked
#      and NOT currently running (pgrep wf-run or the flock lane holder +
#      /proc/<pid>/cwd, the same
#      technique lane-supervisor.sh and publish-bench.py use).
#   2. Cadence gate (charter directive 3): a repo is eligible for a
#      (re)launch when ANY of:
#        a) it has never been launched (no test-state line);
#        b) its last verdict failed (exit != 0) — retry regardless of age;
#        c) the checkout's current HEAD differs from the recorded one;
#        d) BENCH_ENGINE_VERSION differs from the recorded engine;
#        e) the recorded launch is older than BENCH_FULL_PASS_DAYS
#           (default 30) — the periodic full re-verification.
#      A recorded launch only counts as verified when the last verdict was
#      produced AFTER it (a run killed before writing one retries). Otherwise
#      the repo is skipped this tick:
#        "skip <repo>: verified <age>d ago; unchanged".
#      BENCH_VERIFY_ALL=1 is the operator override: everything is eligible.
#      State: $BENCH_HOME/var/test-state.tsv, one line per repo —
#        "<repo>\t<head_sha>\t<engine>\t<launched_at_iso>"
#      ("-" / "unknown" when HEAD / engine version is unavailable). It is
#      written AT LAUNCH TIME, so a failed launch counts as recent while the
#      FAIL priority below still retries it.
#   3. Priority: never-run first, then last-verdict-failed, then
#      longest-since-green (verdict ISO timestamps sort lexicographically).
#   4. Launch at most (BENCH_MAX_LANES - running) repos (BENCH_MAX_LANES from
#      host.env, default 2, valid 1-64) so no more than that many wf-run
#      processes ever execute — the per-lane flock stays the hard concurrency
#      bound. Each run is profiled -j 4 --max-threads 8 (the cu02 step is
#      8 threads / 32 GB).
#   5. Workflow file discovery: <short-name>.oxoflow, else main.oxoflow,
#      else skip with a log line (no guessing).
# `--dry-run` prints the same launch/skip decisions and starts nothing; it
# never writes the state file.
# Docs: docs/about/operations.md "Bench heartbeat".
set -u

BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
SITE="$BENCH_HOME/site"
# Cluster configuration: the engine launcher. Default = the repo's oxo-node
# (login-node execution when BENCH_NODE_EXEC is empty, the scheduler step
# otherwise). A launch without it would fail exit=127 on hosts where the
# engine is not on PATH.
# shellcheck disable=SC1091
[ -r "$BENCH_HOME/etc/host.env" ] && . "$BENCH_HOME/etc/host.env"
# Launch mode (host.env):
#   node  — wrap the whole engine in one scheduler step (oxo-node):
#           srun … <engine>, rules run inside that single allocation.
#   slurm — run the engine as the driver on the login node and let its
#           native [cluster] backend submit ONE JOB PER RULE to Slurm
#           (per-rule [resources] drive scheduler limits; --max-threads/
#           --max-memory/--skip-env-setup are inert on this path). Needs a
#           profiles/<BENCH_SLURM_PROFILE>.toml in each repo's checkout —
#           materialized below when missing.
LAUNCH_MODE="${BENCH_LAUNCH_MODE:-node}"
if [ "$LAUNCH_MODE" = "slurm" ]; then
  OXO_BIN="${BENCH_OXO_BIN:-$BENCH_HOME/engine/oxo-flow}"
else
  OXO_BIN="${BENCH_OXO_BIN:-$SITE/scripts/bench-host/oxo-node}"
fi
ENGINE_BIN="${BENCH_ENGINE_BIN:-$BENCH_HOME/engine/oxo-flow}"
RUNS_ROOT="${RUNS_ROOT:-$BENCH_HOME/runs}"
# Physical path of the catalog checkouts: /proc/<pid>/cwd is symlink-free,
# so a BENCH_HOME behind a symlink must match its resolved form.
REPOS_PHYS="$(cd "$RUNS_ROOT/repos" 2>/dev/null && pwd -P || true)"
# Budget flag headroom (node mode only): production-scale rule declarations
# exceed a single bench step's physical budget, so hosts raise the *budget*
# via host.env, e.g. BENCH_LAUNCH_ARGS='--max-threads 24'. Ignored in slurm
# mode (the scheduler enforces per-rule resources instead).
SLURM_PROFILE="${BENCH_SLURM_PROFILE:-bench-slurm}"
if [ "$LAUNCH_MODE" = "slurm" ]; then
  LAUNCH_BUDGET=""
  MODE_ARGS="--profile $SLURM_PROFILE"
else
  LAUNCH_BUDGET="${BENCH_LAUNCH_ARGS:-}"
  MODE_ARGS=""
fi

# slurm mode needs the [cluster] profile inside the repo checkout (the engine
# loads profiles/<name>.toml next to the workflow). Materialize it when
# absent — operator-side file, never committed upstream.
slurm_time_spec() {  # normalize host.env walltime for sbatch --time
  # Accepted: Slurm [D-]HH:MM:SS (passed through), or Nh / Nm / Ns (converted
  # to HH:MM:SS; this sbatch rejects the "4h" suffix). Other forms pass
  # through unchanged for sbatch to judge. Arithmetic forces base 10 so
  # zero-padded values (08h/09h) are not read as invalid octal.
  local v="$1" n
  case "$v" in
    *-*|*:*:*) printf '%s' "$v" ;;
    *h)
      n=${v%h}
      case "$n" in ''|*[!0-9]*) printf '%s' "$v"; return ;; esac
      printf '%02d:00:00' "$((10#$n))" ;;
    *m)
      n=${v%m}
      case "$n" in ''|*[!0-9]*) printf '%s' "$v"; return ;; esac
      n=$((10#$n))
      printf '%02d:%02d:00' $((n / 60)) $((n % 60)) ;;
    *s)
      n=${v%s}
      case "$n" in ''|*[!0-9]*) printf '%s' "$v"; return ;; esac
      n=$((10#$n))
      printf '%02d:%02d:%02d' $((n / 3600)) $(((n % 3600) / 60)) $((n % 60)) ;;
    *) printf '%s' "$v" ;;
  esac
}
ensure_slurm_profile() {  # <repo_dir>
  local prof="$1/profiles/$SLURM_PROFILE.toml"
  [ -f "$prof" ] && return 0
  mkdir -p "$1/profiles"
  # Rules without [rules.resources] memory get no --mem line, and Slurm
  # then reserves the whole node (1 TB on cu02) — deadlocking polling rules
  # waiting on upstream jobs. The LAST #SBATCH --mem wins (verified on
  # cu02), and extra_args are emitted after the rule's directives, so this
  # default also overrides declared per-rule memory: choose the catalog max
  # (host.env BENCH_SLURM_DEFAULT_MEM).
  local mem_arg="" time_arg="" walltime="${BENCH_SLURM_WALLTIME:-12h}"
  if [ -n "${BENCH_SLURM_DEFAULT_MEM:-}" ]; then
    mem_arg=", \"--mem=${BENCH_SLURM_DEFAULT_MEM}\""
  fi
  # Rules often declare production-scale #SBATCH --time values (e.g. 20h);
  # Slurm backfill refuses such jobs while higher-priority pending jobs have
  # an earlier estimated start, so a tiny fixture can sit pending for hours.
  # extra_args are emitted after the rule's directives and the last --time
  # wins, so repeat the operator walltime there (normalized: this sbatch
  # rejects the "4h" suffix). Always emitted, using the same 12h default as
  # the profile's walltime field.
  time_arg=", \"--time=$(slurm_time_spec "$walltime")\""
  cat >"$prof" <<EOF
[cluster]
backend = "slurm"
partition = "${BENCH_SLURM_PARTITION:-cu}"
walltime = "${walltime}"
max_submitted = ${BENCH_SLURM_MAX_SUBMITTED:-4}
extra_args = ["--nodelist=${BENCH_SLURM_NODELIST:-cu02}"${mem_arg}${time_arg}]
EOF
}
# The engine must see conda for `env check` (compute nodes often cannot
# build environments themselves — see scripts/bench-host/env-prebuild.sh).
export PATH="${BENCH_NODE_PATH_PREPEND:-}:$PATH"
PARK="${PARK_FILE:-$BENCH_HOME/etc/parked.txt}"
LOG_DIR="$BENCH_HOME/var/log"
LOG="$LOG_DIR/autolaunch.log"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1
MAX_LANES_RAW="${BENCH_MAX_LANES:-2}"
case "$MAX_LANES_RAW" in ''|*[!0-9]*) MAX_LANES_RAW=2 ;; esac
# Strip leading zeros and bound the digit length first: bash 3.2 wraps
# out-of-range integers silently, so a huge operator typo must fall back
# to the default instead of becoming an arbitrary lane count.
while :; do
  case "$MAX_LANES_RAW" in 0?*) MAX_LANES_RAW=${MAX_LANES_RAW#0} ;; *) break ;; esac
done
case "$MAX_LANES_RAW" in ''|???*) MAX_LANES_RAW=2 ;; esac
MAX_LANES=$((10#$MAX_LANES_RAW))
if [ "$MAX_LANES" -lt 1 ] || [ "$MAX_LANES" -gt 64 ]; then MAX_LANES=2; fi
# -j 4 only: the threads/memory cap belongs to BENCH_LAUNCH_ARGS (host.env).
# The engine rejects duplicate --max-threads flags with exit=2, so the cap
# must come from exactly one place.
PROFILE="-j 4"
if [ "$DRY" = 0 ]; then mkdir -p "$LOG_DIR"; fi

# Cadence policy inputs (directive 3). The engine version comes from
# etc/host.env (BENCH_ENGINE_VERSION), sourced above.
STATE="$BENCH_HOME/var/test-state.tsv"
# Content-keyed env build markers (written by env-prebuild): the fast
# readiness source — no engine probe when every declared spec is staged.
STAGED="$BENCH_HOME/var/env-staged.txt"
# Days must be digits only (^[0-9]+$), parsed base-10: bash arithmetic would
# otherwise read "08"/"09" as bad octal and "060" as forty-eight.
FULL_PASS_DAYS_RAW="${BENCH_FULL_PASS_DAYS:-30}"
case "$FULL_PASS_DAYS_RAW" in ''|*[!0-9]*) FULL_PASS_DAYS_RAW=30 ;; esac
FULL_PASS_DAYS=$((10#$FULL_PASS_DAYS_RAW))
VERIFY_ALL="${BENCH_VERIFY_ALL:-0}"
ENGINE_VERSION="${BENCH_ENGINE_VERSION:-unknown}"
NOW_EPOCH="$(date +%s)"

log() {
  if [ "$DRY" = 1 ]; then echo "[autolaunch] $*"
  else echo "$(date -Is) $(hostname) $*" >>"$LOG"; fi
}

# Single instance: the env-readiness probe below can take minutes per repo,
# so a tick can outlive the five-minute cron period. Overlapping ticks plan
# from the same RUNNING snapshot and launch the same repo twice (observed:
# duplicate engines queued behind one lane lock). A tick that cannot take
# the lock skips; the next one replans from fresh state. Dry runs do not
# lock — they write nothing.
if [ "$DRY" = 0 ]; then
  mkdir -p "$BENCH_HOME/var"
  exec 9>"$BENCH_HOME/var/autolaunch.lock"
  if command -v flock >/dev/null 2>&1; then
    flock -n 9 || { log "skip: previous autolaunch still running"; exit 0; }
  fi
fi

running_repos() {
  # Count both the lane launcher and the lock holder. A wf-run.sh killed by
  # an operator (or OOM) leaves its flock child running the engine with
  # PPID 1; the flock still owns the lane and its cwd is still the repo, so
  # matching only wf-run.sh would see zero lanes and over-launch the repo
  # that is in fact being tested.
  { pgrep -af "bash .*wf-run.sh"
    pgrep -af "flock --close .*oxo-run"
  } 2>/dev/null | while IFS= read -r line; do
    pid=${line%% *}
    cwd=$(readlink "/proc/$pid/cwd" 2>/dev/null) || continue
    # Only a process working from a catalog checkout is a lane. A matching
    # command line anywhere else (an operator's diagnostic pgrep, an
    # editor) must not consume a lane slot: observed once when a pgrep
    # whose own argv named wf-run.sh counted as a running repo.
    if [ -n "$REPOS_PHYS" ]; then
      case "$cwd" in
        "$REPOS_PHYS"/*) basename "$cwd" ;;
      esac
    fi
  done | sort -u
}

# shellcheck source=scripts/bench-host/env-specs.sh
. "$(dirname "$0")/env-specs.sh"

envs_state() {  # <repo>: ready | building | unknown
  # ready    every declared spec carries its content-keyed marker
  # building at least one marker is missing — env-prebuild owns the build;
  #          a probe cannot make it ready this tick, so skip it cheaply.
  #          An invalid etc/profiles/<repo>.envs allowlist also lands here
  #          (fail closed; env-prebuild logs the warning).
  # unknown  no declared spec at all (e.g. docker-only rules) — only the
  #          engine probe can judge those
  local repo="$1" dest="$RUNS_ROOT/repos/$1" spec rel h n=0 miss=0
  local spec_list
  if ! spec_list="$(env_spec_list "$BENCH_HOME" "$repo" "$dest")"; then
    printf 'building'; return 0
  fi
  while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    spec="$dest/$rel"
    n=$((n + 1))
    if command -v sha256sum >/dev/null 2>&1; then
      h=$(sha256sum "$spec" | cut -c1-8)
    else
      h=$(shasum -a 256 "$spec" | cut -c1-8)
    fi
    grep -qxF "$repo/$rel $h" "$STAGED" 2>/dev/null || miss=1
  done <<<"$spec_list"
  if [ "$n" -eq 0 ]; then printf 'unknown'
  elif [ "$miss" -eq 0 ]; then printf 'ready'
  else printf 'building'; fi
}

is_parked() {
  grep -qx "$1" "$PARK" 2>/dev/null
}

last_verdict_rc() {  # empty when the repo has never run
  grep "run end: exit=" "$RUNS_ROOT/logs/$1.log" 2>/dev/null | tail -1 \
    | sed -n 's/.*run end: exit=\([0-9]*\).*/\1/p'
}

last_verdict_ts() {  # the "run end" line's ISO timestamp (sorts lexically)
  # Line shape: "=== <ISO-ts> run end: exit=N ===" — field 2 is the timestamp.
  grep "run end: exit=" "$RUNS_ROOT/logs/$1.log" 2>/dev/null | tail -1 | awk '{print $2}'
}

repo_head() {  # <repo>: checkout HEAD, "-" when unavailable (not a git repo)
  git -C "$RUNS_ROOT/repos/$1" rev-parse --verify HEAD 2>/dev/null \
    || printf '%s' "-"
}

repo_lane() {  # <repo>: same lane hash wf-run.sh uses (cksum % MAX_LANES)
  echo "$1" | cksum | awk -v n="$MAX_LANES" '{print $1 % n}'
}

state_line() {  # <repo>: its test-state line, empty when never launched
  [ -f "$STATE" ] || return 0
  awk -F'\t' -v r="$1" '$1==r {print; exit}' "$STATE"
}

iso_now() {  # launch timestamp; "+0800" offsets parse on GNU and BSD date
  date +"%Y-%m-%dT%H:%M:%S%z"
}

iso_epoch() {  # <iso-ts>: epoch seconds, empty when unparseable
  local ts="$1" compact
  [ -n "$ts" ] || return 0
  # Accept both +08:00 (date -Is) and +0800 (iso_now) offsets.
  compact=$(printf '%s' "$ts" | sed 's/\([+-][0-9][0-9]\):\([0-9][0-9]\)$/\1\2/')
  date -d "$compact" +%s 2>/dev/null \
    || date -j -f "%Y-%m-%dT%H:%M:%S%z" "$compact" +%s 2>/dev/null
}

cadence_reason() {  # <repo> <last_verdict_rc> <last_verdict_ts>
  local repo="$1" rc="$2" vts="$3" line rec_head rec_engine rec_ts head
  local leapts vepts age_s
  if [ "$VERIFY_ALL" = "1" ]; then printf 'launch:verify-all'; return 0; fi
  line="$(state_line "$repo")"
  [ -n "$line" ] || { printf 'launch:never-run'; return 0; }
  IFS=$'\t' read -r _ rec_head rec_engine rec_ts <<<"$line"
  # b) A failed verdict always retries, however recent the launch record is.
  if [ -n "$rc" ] && [ "$rc" != "0" ]; then printf 'launch:failed'; return 0; fi
  # c)/d) repo or engine changed since the last launch.
  head="$(repo_head "$repo")"
  if [ "$head" != "$rec_head" ]; then printf 'launch:head-changed'; return 0; fi
  if [ "$ENGINE_VERSION" != "$rec_engine" ]; then
    printf 'launch:engine-changed'; return 0
  fi
  # The launch record alone is not verification: the last verdict must have
  # been produced after the recorded launch. A run killed before writing one
  # (OOM/SIGKILL/stall-kill/launcher failure) must retry.
  leapts="$(iso_epoch "$rec_ts")"
  if [ -z "$leapts" ]; then printf 'launch:bad-state'; return 0; fi
  vepts="$(iso_epoch "$vts")"
  if [ -z "$vepts" ] || [ "$vepts" -lt "$leapts" ]; then
    printf 'launch:no-verdict'; return 0
  fi
  # e) periodic full re-verification; unparseable state is treated as stale.
  age_s=$((NOW_EPOCH - leapts))
  [ "$age_s" -lt 0 ] && age_s=0
  if [ "$age_s" -gt $((FULL_PASS_DAYS * 86400)) ]; then
    printf 'launch:aged'; return 0
  fi
  printf 'skip:%d' $((age_s / 86400))
}

record_state() {  # <repo> <head> <engine> <iso-ts>: upsert the launch record
  local repo="$1" head="$2" engine="$3" ts="$4" tmp
  mkdir -p "$(dirname "$STATE")"
  tmp="$STATE.tmp.$$"
  if [ -f "$STATE" ]; then
    awk -F'\t' -v r="$repo" '$1!=r' "$STATE" >"$tmp"
  else
    : >"$tmp"
  fi
  printf '%s\t%s\t%s\t%s\n' "$repo" "$head" "$engine" "$ts" >>"$tmp"
  mv -f "$tmp" "$STATE"
}

wf_for() {  # echoes the workflow file, or empty when neither convention exists
  dest="$RUNS_ROOT/repos/$1"
  short=${1#oxo-flow-}
  if [ -f "$dest/$short.oxoflow" ]; then printf '%s' "$short.oxoflow"
  elif [ -f "$dest/main.oxoflow" ]; then printf '%s' "main.oxoflow"
  fi
}

PLAN="$(mktemp 2>/dev/null || echo "${TMPDIR:-/tmp}/autolaunch-plan.$$")"
trap 'rm -f "$PLAN"' EXIT
: >"$PLAN"

RUNNING="$(running_repos)"
if [ -n "$RUNNING" ]; then
  N_RUNNING=$(printf '%s\n' "$RUNNING" | wc -l)
else
  N_RUNNING=0
fi
if [ "$N_RUNNING" -ge "$MAX_LANES" ]; then
  log "lanes full ($N_RUNNING running); nothing to do"
  exit 0
fi

for repo in $(ls "$RUNS_ROOT/repos" 2>/dev/null | sort); do
  [ -d "$RUNS_ROOT/repos/$repo" ] || continue
  grep -qx "$repo" <<<"$RUNNING" && continue
  is_parked "$repo" && continue
  WF="$(wf_for "$repo")"
  [ -n "$WF" ] || { log "skip $repo: no workflow file at repo root"; continue; }
  RC="$(last_verdict_rc "$repo")"; TS="$(last_verdict_ts "$repo")"
  REASON="$(cadence_reason "$repo" "$RC" "$TS")"
  case "$REASON" in
    skip:*)
      log "skip $repo: verified ${REASON#skip:}d ago; unchanged"
      continue
      ;;
  esac
  if [ -z "$RC" ]; then PRIO=0; TS="${TS:-0000-00-00}"
  elif [ "$RC" != "0" ]; then PRIO=1
  else PRIO=2
  fi
  ARGS="$PROFILE"
  # Compute nodes often cannot build conda environments (no network): when
  # the engine reports every environment ready, skip env setup entirely;
  # when not ready, defer to the hourly env-prebuild pass.
  # Per-repo budget/config overrides: etc/profiles/<repo>.args (single
  # line, e.g. `--arg nextclade_dataset=~/oxo-bench/refdata/<repo>/ds`).
  prof_args=""
  prof="$BENCH_HOME/etc/profiles/$repo.args"
  if [ -f "$prof" ]; then prof_args=$(head -n1 "$prof" | tr -d '\r'); fi
  ARGS="$ARGS${MODE_ARGS:+ $MODE_ARGS}${LAUNCH_BUDGET:+ $LAUNCH_BUDGET}${prof_args:+ $prof_args}"
  if [ -x "$ENGINE_BIN" ]; then
    # Readiness fast path: probing the engine for every repo made a tick
    # take 10+ minutes (and the lock then skipped later ticks). Content
    # markers decide "ready"; a missing marker means prebuild has not
    # finished that spec, so skip cheaply. Only a repo with no shallow
    # spec at all (nested manifests, docker-only rules) needs the probe.
    est="$(envs_state "$repo")"
    if [ "$est" = "ready" ]; then
      :
    elif [ "$est" = "building" ]; then
      log "skip $repo: envs not staged (env-prebuild will build them)"
      continue
    elif (cd "$RUNS_ROOT/repos/$repo" \
          && timeout 120 "$ENGINE_BIN" env check "$WF" >/dev/null 2>&1) 9>&-; then
      :
    else
      log "skip $repo: envs not ready (env-prebuild will build them)"
      continue
    fi
    # In slurm mode env setup never runs on the cluster path anyway.
    [ "$LAUNCH_MODE" = "slurm" ] || ARGS="$ARGS --skip-env-setup"
  fi
  printf '%s\t%s\t%s\t%s\t%s\n' "$PRIO" "$TS" "$repo" "$WF" "$ARGS" >>"$PLAN"
done

[ -s "$PLAN" ] || { log "queue empty; nothing to launch"; exit 0; }

N_RUN=$((MAX_LANES - N_RUNNING))
TAB=$(printf '\t')
# Reserve the lanes of repos already running. wf-run.sh hashes each repo name
# to lane 0..MAX_LANES-1; launching a second repo onto an occupied lane only
# queues it behind the lane lock while other lanes idle, and the drainer then
# counts both as running (observed: chipseq+ampliseq, sarek+atacseq collisions).
OCCUPIED_LANES=""
for r in $RUNNING; do
  OCCUPIED_LANES="$OCCUPIED_LANES $(repo_lane "$r")"
done
sort -t "$TAB" -k1,1n -k2,2 "$PLAN" | {
launched=0
while IFS="$TAB" read -r _prio _ts repo wf args; do
  [ -n "$repo" ] || continue
  [ "$launched" -ge "$N_RUN" ] && break
  lane="$(repo_lane "$repo")"
  case " $OCCUPIED_LANES " in
    *" $lane "*) continue ;;
  esac
  hook="$BENCH_HOME/etc/profiles/$repo.pre"
  if [ -e "$hook" ] || [ -L "$hook" ]; then
    if [ -L "$hook" ] || [ ! -f "$hook" ] || [ ! -x "$hook" ]; then
      log "skip $repo: prelaunch hook is not an executable regular file"
      continue
    fi
  fi
  envfile="$BENCH_HOME/etc/profiles/$repo.env"
  if [ -e "$envfile" ] || [ -L "$envfile" ]; then
    if [ -L "$envfile" ] || [ ! -f "$envfile" ] || [ ! -r "$envfile" ]; then
      log "skip $repo: launch env file is not a readable regular file"
      continue
    fi
  fi
  if [ -x "$hook" ]; then
    if [ "$DRY" = 1 ]; then
      log "+ prelaunch $repo"
    else
      rc=0
      ( cd "$RUNS_ROOT/repos/$repo" \
        && BENCH_HOME="$BENCH_HOME" timeout -k 10 120 bash "$hook" ) \
        </dev/null >/dev/null 2>&1 9>&- || rc=$?
      if [ "$rc" -ne 0 ]; then
        log "skip $repo: prelaunch hook failed (exit=$rc)"
        continue
      fi
      log "prelaunch $repo ok"
    fi
  fi
  if [ -f "$envfile" ] && [ "$DRY" = 1 ]; then
    log "+ env $repo"
  fi
  OCCUPIED_LANES="$OCCUPIED_LANES $lane"
  launched=$((launched + 1))
  if [ "$DRY" = 1 ]; then
    log "+ launch $repo ($wf) $args"
    continue
  fi
  cd "$RUNS_ROOT/repos/$repo" || { log "WARN cd failed: $repo"; continue; }
  [ "$LAUNCH_MODE" = "slurm" ] && ensure_slurm_profile "$RUNS_ROOT/repos/$repo"
  # Record at launch time, never in --dry-run: a failed launch stays recent,
  # while the FAIL priority above still retries it on the next tick.
  record_state "$repo" "$(repo_head "$repo")" "$ENGINE_VERSION" "$(iso_now)"
  log "launch $repo ($wf) $args"
  # wf-run.sh tees the full run into runs/logs/<repo>.log; its stdout is
  # noise. OXO_BIN/BENCH_HOME travel explicitly so the child cannot miss them.
  # 9>&-: the launched run must NOT inherit the tick's lock fd — flock is
  # bound to the open file description, so an inherited fd 9 would hold it
  # for the whole run (slurm walltime: hours) and every later tick would
  # skip while freed lanes idle.
  if [ -f "$envfile" ]; then
    # Per-repo launch env: sourced (with auto-export) inside this launch's
    # subshell only, so host-side settings such as an egress proxy or their
    # OXO_FLOW_ENV_PASSTHROUGH list reach wf-run and the engine without
    # leaking into other launches or the prebuild/repo environment. Capture
    # the launch plumbing before sourcing so an env file cannot redirect
    # BENCH_HOME/OXO_BIN/the workflow script.
    (
      launch_wf="$wf"
      launch_args="$args"
      launch_script="$SITE/scripts/live-test/wf-run.sh"
      bench_home="$BENCH_HOME"
      oxo_bin="$OXO_BIN"
      launch_lanes="$MAX_LANES"
      set -a
      # shellcheck disable=SC1090
      . "$envfile"
      set +a
      exec env BENCH_HOME="$bench_home" OXO_BIN="$oxo_bin" \
        BENCH_MAX_LANES="$launch_lanes" \
        setsid nohup bash "$launch_script" "$launch_wf" $launch_args
    ) </dev/null >/dev/null 2>&1 9>&- &
  else
    BENCH_HOME="$BENCH_HOME" OXO_BIN="$OXO_BIN" \
      BENCH_MAX_LANES="$MAX_LANES" \
      setsid nohup bash "$SITE/scripts/live-test/wf-run.sh" "$wf" $args \
      </dev/null >/dev/null 2>&1 9>&- &
  fi
done
}
exit 0
