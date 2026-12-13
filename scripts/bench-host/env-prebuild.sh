#!/bin/bash
# Pre-build workflow conda environments on the LOGIN node (cron hourly, via
# bootstrap.sh's tagged block), then alias any content-hash env names that
# runs observed missing (engine create-vs-run naming gap) to their plain
# envs — the self-healing form of the engine's documented symlink workaround.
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

# Single instance: conda solves are expensive (CPU/RAM on the shared login
# node); overlapping hourly runs would contend with research workloads.
if [ "$DRY" = 0 ]; then
  LOCK="$BENCH_HOME/var/env-prebuild.lock"
  exec 9>>"$LOCK"
  if ! flock -n 9; then
    echo "$(date -Is) $(hostname) another env-prebuild holds the lock; skipping" >>"$LOG"
    exit 0
  fi
fi

BUILT=0; READY=0; FAILED=0

# Engine naming bridge (engine issue #159 class): `env create` materializes
# the plain spec name, while `run --skip-env-setup` resolves a content-hash
# suffixed name. The engine's own WARN documents the symlink workaround —
# automate it: every hashed env name observed missing in the fleet's run
# logs gets aliased to its plain-named env when that exists. This turns the
# per-incident manual symlink into a self-healing mechanism.
fix_env_aliases() {
  local store="${OXO_ENV_STORE:-$HOME/.conda/envs}"
  local hashed seen
  seen=$(grep -rhoE "\.conda/envs/[a-zA-Z0-9_]+-[0-9a-f]{8}\b" \
    "$RUNS_ROOT"/logs/*.log 2>/dev/null | sed "s|.*envs/||" | sort -u)
  for hashed in $seen; do
    [ -e "$store/$hashed" ] && continue
    base=${hashed%-*}
    [ -d "$store/$base" ] || continue
    ln -sfn "$store/$base" "$store/$hashed"
    log "aliased env $hashed -> $base (engine naming gap)"
  done
}
fix_env_aliases
# `env check` validates SPECS, not store presence (fleet finding: repos with
# all-valid specs and zero staged envs were skipped forever while launches
# kept dying on missing hashed envs). So: create EVERY declared spec — the
# store dedupes by content hash, and the staged-file marker keeps the hourly
# pass cheap (a spec is created exactly once unless its line is removed).
STAGED_FILE="$BENCH_HOME/var/env-staged.txt"
if [ "$DRY" = 0 ]; then touch "$STAGED_FILE"; fi
for repo in $(ls "$RUNS_ROOT/repos" 2>/dev/null | sort); do
  dest="$RUNS_ROOT/repos/$repo"
  [ -d "$dest" ] || continue
  short=${repo#oxo-flow-}
  if [ -f "$dest/$short.oxoflow" ]; then WF="$short.oxoflow"
  elif [ -f "$dest/main.oxoflow" ]; then WF="main.oxoflow"
  else continue; fi

  if [ "$DRY" = 1 ]; then log "+ stage envs for $repo ($WF)"; continue; fi
  built_here=1
  for spec in "$dest"/envs/*.yaml "$dest"/envs/*.yml "$dest"/pixi.toml; do
    [ -f "$spec" ] || continue
    rel="${spec#"$dest"/}"
    grep -qxF "$repo/$rel" "$STAGED_FILE" && continue
    if (cd "$dest" && "$ENGINE" env create "$rel" >/dev/null 2>&1); then
      echo "$repo/$rel" >>"$STAGED_FILE"
      log "staged $repo/$rel"
    else
      built_here=0
      log "WARN env create failed: $repo $rel"
    fi
  done
  if (cd "$dest" && "$ENGINE" env check "$WF" >/dev/null 2>&1); then
    READY=$((READY + 1))
    [ "$built_here" = 1 ] && BUILT=$((BUILT + 1))
  else
    FAILED=$((FAILED + 1)); log "WARN envs still not ready: $repo ($WF)"
  fi
done

log "env-prebuild done: ready=$READY built=$BUILT failed=$FAILED"
exit 0
