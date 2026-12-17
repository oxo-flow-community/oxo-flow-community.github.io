#!/bin/bash
# Pre-build workflow conda environments on the LOGIN node (cron hourly, via
# bootstrap.sh's tagged block) at the HASHED names runs resolve.
#
# Naming (fleet finding, wave-3A): the engine's `env create` materializes
# plain spec names, but `run --skip-env-setup` resolves content-hash names
# (<stem>-<sha256(spec)[:8]>) — and sharing one plain env across repos is
# UNSOUND (whichever repo stages that name last stomps the contents). So
# this builds at the HASHED names directly with the system conda, from the
# owning repo's spec: per-repo content-correct, idempotent (the hash
# directory existing + pin-complete = done), race-free across repos.
#
# Every build is verified pin-complete (spec `dependencies:` pins vs the
# env's conda-meta — sections parsed properly, channels/pip subsections
# excluded) before being counted; failures retry next tick. pixi.toml
# specs are materialized with `pixi install` in the repo (the engine's
# pixi backend reads the manifest there). Single-instance flock keeps
# overlapping solves off the shared login node. Docs:
# docs/about/bench-fleet.md and docs/about/operations.md.

set -u

BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
RUNS_ROOT="${RUNS_ROOT:-$BENCH_HOME/runs}"
ENGINE="${BENCH_ENGINE_BIN:-$BENCH_HOME/engine/oxo-flow}"
# shellcheck source=scripts/bench-host/env-specs.sh
. "$(dirname "$0")/env-specs.sh"
LOG_DIR="$BENCH_HOME/var/log"
LOG="$LOG_DIR/env-prebuild.log"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

# shellcheck disable=SC1091
[ -r "$BENCH_HOME/etc/host.env" ] && . "$BENCH_HOME/etc/host.env"
# conda (env builds) + pixi (pixi-spec repos) must be visible here.
export PATH="${BENCH_NODE_PATH_PREPEND:-}:$PATH"
CONDA_ENVS="${CONDA_ENVS:-$HOME/.conda/envs}"
if [ "$DRY" = 0 ]; then mkdir -p "$LOG_DIR" "$CONDA_ENVS"; fi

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

# Per-build bound: a post-link data download (checkm pulls a multi-GB
# Zenodo tarball) can otherwise hold the prebuild lock for hours and
# starve every later tick (observed twice: 1h45m, 2h16m). On timeout the
# prefix is removed and the next pass retries; -k 30 reaps grandchildren
# (the downloader is a child of conda, not of this shell).
BUILD_TIMEOUT="${BENCH_ENV_BUILD_TIMEOUT:-5400}"
case "$BUILD_TIMEOUT" in ''|*[!0-9]*) BUILD_TIMEOUT=5400 ;; esac

# Pin audit: dependencies-section pins must resolve in the env's
# conda-meta. Section-aware (channels:/pip: subsections are not packages),
# top-level list items only.
verify_env_pins() {  # <env_dir> <spec_file>
  # Section-aware pin audit (channels/pip subsections excluded) —
  # scripts/bench-host/check_env_pins.py (tested in test_env_pins.py).
  python3 "$BENCH_HOME/site/scripts/bench-host/check_env_pins.py" "$1" "$2"
}

STAGED_FILE="$BENCH_HOME/var/env-staged.txt"
if [ "$DRY" = 0 ]; then touch "$STAGED_FILE"; fi
# Parked repos stop consuming compute until fixed (AGENTS.md directive 8):
# their unresolvable specs otherwise retry and hold the prebuild lock for
# up to BUILD_TIMEOUT every pass (mag checkm/metabinner hung 90 minutes).
PARK_FILE="${PARK_FILE:-$BENCH_HOME/etc/parked.txt}"
READY=0; BUILT=0; FAILED=0
for repo in $(ls "$RUNS_ROOT/repos" 2>/dev/null | sort); do
  dest="$RUNS_ROOT/repos/$repo"
  [ -d "$dest" ] || continue
  if [ -f "$PARK_FILE" ] && grep -qx "$repo" "$PARK_FILE"; then
    log "skip $repo: parked"
    continue
  fi
  short=${repo#oxo-flow-}
  if [ -f "$dest/$short.oxoflow" ]; then WF="$short.oxoflow"
  elif [ -f "$dest/main.oxoflow" ]; then WF="main.oxoflow"
  else continue; fi

  if [ "$DRY" = 1 ]; then log "+ stage envs for $repo ($WF)"; continue; fi
  if ! spec_list="$(env_spec_list "$BENCH_HOME" "$repo" "$dest")"; then
    log "WARN invalid env allowlist: $repo (etc/profiles/$repo.envs)"
    continue
  fi
  while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    spec="$dest/$rel"
    [ -f "$spec" ] || continue
    pixi_env_dir="$(dirname "$spec")/.pixi/envs/default"
    stem=$(basename "$spec"); stem=${stem%.*}
    hash8=$(sha256sum "$spec" | cut -c1-8)
    marker="$repo/$rel $hash8"
    case "$spec" in
      *.toml) target="" ;;
      *)
        # The engine derives <env>-<hash8> from the spec's `name:` field,
        # NOT the filename. Build under the same name or the run cannot
        # find it (observed: erv fastp built as fastp-<hash8> while the
        # engine asked for erv-fastp-<hash8> -> EnvironmentLocationNotFound).
        spec_name=$(python3 "$BENCH_HOME/site/scripts/bench-host/check_env_pins.py" --env-name "$spec" 2>/dev/null || true)
        [ -n "$spec_name" ] && stem="$spec_name"
        target="$CONDA_ENVS/$stem-$hash8"
        ;;
    esac
    if grep -qxF "$marker" "$STAGED_FILE"; then
      # A marker alone is not proof of readiness: earlier passes keyed the
      # env name on the filename, so a marked spec can have no env at the
      # engine's name. Only skip when the env actually exists there.
      case "$spec" in
        *.toml) [ -d "$pixi_env_dir" ] && continue ;;
        *) [ -d "$target" ] && verify_env_pins "$target" "$spec" && continue ;;
      esac
    fi
    case "$spec" in
      *.toml)
        # pixi manifest: materialize via the manifest FILE path (the engine
        # runs `pixi run --manifest-path <spec>` for both root and per-module
        # manifests); conda cannot read TOML. The materialized project env
        # lives next to the manifest (.pixi/envs/default) — mark ready only
        # when it exists, so a stale marker cannot hide a deleted env.
        # 9>&-: a build must not inherit the prebuild lock fd — flock is
        # bound to the open file description, so an orphaned child would
        # keep the lock after its parent died and wedge every later tick.
        if (cd "$dest" && timeout -k 30 "$BUILD_TIMEOUT" pixi install --manifest-path "$rel" >/dev/null 2>&1) 9>&- \
           && [ -d "$pixi_env_dir" ]; then
          grep -qxF "$marker" "$STAGED_FILE" || echo "$marker" >>"$STAGED_FILE"
          log "staged pixi env $repo/$rel"
        else
          # A stale marker for a now-missing env must not keep readiness green.
          if grep -qxF "$marker" "$STAGED_FILE"; then
            { grep -vxF "$marker" "$STAGED_FILE" || true; } >"$STAGED_FILE.tmp.$$"
            mv "$STAGED_FILE.tmp.$$" "$STAGED_FILE"
          fi
          log "WARN pixi install failed: $repo $rel"
        fi
        continue
        ;;
    esac
    target="$CONDA_ENVS/$stem-$hash8"
    if [ -d "$target" ] && verify_env_pins "$target" "$spec"; then
      echo "$marker" >>"$STAGED_FILE"
      log "ok $repo/$rel ($target already pin-complete)"
      continue
    fi
    # Content-correct build at the hashed name (conda directly — the
    # engine's env create materializes plain names, the naming-gap defect).
    # 9>&-: do not leak the prebuild lock into the build (see pixi branch).
    if timeout -k 30 "$BUILD_TIMEOUT" \
         conda env create -n "$stem-$hash8" -f "$spec" >/dev/null 2>&1 9>&- \
       && verify_env_pins "$CONDA_ENVS/$stem-$hash8" "$spec" \
       && [ -d "$CONDA_ENVS/$stem-$hash8" ]; then
      echo "$marker" >>"$STAGED_FILE"
      log "built $repo/$rel ($stem-$hash8)"
      BUILT=$((BUILT + 1))
    else
      conda env remove -n "$stem-$hash8" >/dev/null 2>&1 9>&- || true
      log "WARN env build failed: $repo $rel"
    fi
  done <<<"$spec_list"
  if timeout 120 bash -c "cd '$dest' && '$ENGINE' env check '$WF' >/dev/null 2>&1" 9>&-; then
    READY=$((READY + 1))
  else
    FAILED=$((FAILED + 1)); log "WARN envs still not ready: $repo ($WF)"
  fi
done
log "env-prebuild done: ready=$READY built=$BUILT failed=$FAILED"
exit 0
