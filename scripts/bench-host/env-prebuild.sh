#!/bin/bash
# Pre-build workflow conda environments on the LOGIN node (cron hourly, via
# bootstrap.sh's tagged block).
#
# Why: bench compute nodes often have no outbound network, so any rule that
# needs a fresh conda environment dies there (real fleet finding: every
# catalog workflow without pre-built envs failed exit=1 on cu02). Environments
# live in the engine's shared store on the shared filesystem — built once
# here, reused everywhere. Launches then pass --skip-env-setup (autolaunch.sh
# gates on `env check`).
#
# For every repo with a workflow: `env check <wf>`; when not ready, create
# every declared spec (envs/*.yaml) — the store dedupes by content hash, so
# re-creating an existing environment is cheap. Flaky egress is tolerated:
# failures defer to the next hourly tick. Docs: docs/about/operations.md
# "Bench heartbeat".
set -u

BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
SITE="$BENCH_HOME/site"
RUNS_ROOT="${RUNS_ROOT:-$BENCH_HOME/runs}"
ENGINE="${BENCH_ENGINE_BIN:-$BENCH_HOME/engine/oxo-flow}"
LOG_DIR="$BENCH_HOME/var/log"
LOG="$LOG_DIR/env-prebuild.log"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

# shellcheck disable=SC1091
[ -r "$BENCH_HOME/etc/host.env" ] && . "$BENCH_HOME/etc/host.env"
# The engine must see conda to check/build environments.
export PATH="${BENCH_NODE_PATH_PREPEND:-}:$PATH"
if [ "$DRY" = 0 ]; then mkdir -p "$LOG_DIR"; fi

log() {
  if [ "$DRY" = 1 ]; then echo "[env-prebuild] $*"
  else echo "$(date -Is) $(hostname) $*" >>"$LOG"; fi
}

BUILT=0; READY=0; FAILED=0
for repo in $(ls "$RUNS_ROOT/repos" 2>/dev/null | sort); do
  dest="$RUNS_ROOT/repos/$repo"
  [ -d "$dest" ] || continue
  short=${repo#oxo-flow-}
  if [ -f "$dest/$short.oxoflow" ]; then WF="$short.oxoflow"
  elif [ -f "$dest/main.oxoflow" ]; then WF="main.oxoflow"
  else continue; fi

  if (cd "$dest" && "$ENGINE" env check "$WF" >/dev/null 2>&1); then
    READY=$((READY + 1))
    continue
  fi
  if [ "$DRY" = 1 ]; then log "+ build envs for $repo ($WF)"; continue; fi
  for spec in "$dest"/envs/*.yaml "$dest"/envs/*.yml; do
    [ -f "$spec" ] || continue
    if ! (cd "$dest" && "$ENGINE" env create "${spec#"$dest"/}" >/dev/null 2>&1); then
      log "WARN env create failed: $repo ${spec#"$dest"/}"
    fi
  done
  if (cd "$dest" && "$ENGINE" env check "$WF" >/dev/null 2>&1); then
    BUILT=$((BUILT + 1)); log "built envs for $repo"
  else
    FAILED=$((FAILED + 1)); log "WARN envs still not ready: $repo ($WF)"
  fi
done

log "env-prebuild done: ready=$READY built=$BUILT failed=$FAILED"
exit 0
