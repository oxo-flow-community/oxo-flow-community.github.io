#!/bin/bash
# wf-run.sh <workflow-file> [engine args...]
# Runs one workflow through the oxo-flow CLI under a lane file lock,
# appending a "run start"/"run end: exit=N" verdict pair to the repo log.
#
# Every call passes --rerun: a live test is a complete run of the workflow's
# full computation, so cached "everything is up to date" skips (a 1-second
# exit 0 after an engine upgrade, or partial outputs left by a killed run)
# would not count as verification (AGENTS.md directive 2).
#
# The engine merges historical failed_rules from .oxo-flow/checkpoint.json
# into every new report. Before each run (under the lane lock) we remove the
# stale checkpoint + its status marker and older report-*.json files, so the
# report reflects only this run. Cleanup is path-guarded and fails closed
# (exit 125) rather than running over an unsafe or uncleaned state.
#
# Lanes: each repository hashes to a lane (cksum % BENCH_MAX_LANES; default
# 2, valid 1-64); runners wait on that lane's flock, so at most
# BENCH_MAX_LANES repos execute at once and same-lane runners form a FIFO.
# Lane 0 uses oxo-run.lock; lane k uses oxo-run<k+1>.lock. Raise the count in
# host.env only when the scheduler has spare capacity (in slurm mode the
# per-rule [resources] still bound what actually runs on the nodes).
#
# Env: BENCH_HOME (default: ~/oxo-bench — the unified bench root), OXO_BIN
# (default: oxo-flow on PATH; bench hosts point it at
# scripts/bench-host/oxo-node), RUNS_ROOT (default: $BENCH_HOME/runs),
# OXO_PATH_PREPEND (default: rustup + miniforge bin dirs — override for
# other server layouts) — logs land in $RUNS_ROOT/logs/<repo>.log.
set -u
WF_BASE="${1:-main.oxoflow}"; shift || true
REPO_NAME=$(basename "$PWD")
BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
RUNS_ROOT="${RUNS_ROOT:-$BENCH_HOME/runs}"
OXO="${OXO_BIN:-oxo-flow}"
PATH_PREPEND="${OXO_PATH_PREPEND:-$HOME/.cargo/bin:$HOME/miniforge3/bin}"
LOGDIR="$RUNS_ROOT/logs"
mkdir -p "$LOGDIR"
LOG="$LOGDIR/$REPO_NAME.log"
echo "=== $(date -Is) run start: $WF_BASE $* ===" | tee -a "$LOG"
# Lane count comes from BENCH_MAX_LANES (autolaunch passes it explicitly;
# direct callers fall back to host.env). Extract ONLY that one value from
# host.env — never source the file here: per-repo launch env (etc/profiles/
# <repo>.env) and autolaunch's exported environment must reach the engine
# intact, and sourcing host.env would clobber OXO_FLOW_ENV_PASSTHROUGH,
# PATH, BUSCO_CONFIG_FILE and other launch-time settings. Invalid values
# fall back to 2.
if [ -z "${BENCH_MAX_LANES:-}" ] && [ -r "$BENCH_HOME/etc/host.env" ]; then
  BENCH_MAX_LANES=$(awk '/^[ \t]*(export[ \t]+)?BENCH_MAX_LANES=/ {
    line = $0
    sub(/^[ \t]*(export[ \t]+)?BENCH_MAX_LANES=/, "", line)
    # Strip a trailing comment only when whitespace precedes # (inside an
    # unquoted value a # is part of the value and will fail digit checks).
    sub(/[ \t]+#.*$/, "", line)
    sub(/^[ \t]+/, "", line)
    sub(/[ \t]+$/, "", line)
    # Accept one pair of matching quotes around the value, then reject any
    # remaining whitespace/quotes so malformed text cannot collapse into a
    # different lane count (e.g. "4 2" must not become 42).
    if (line ~ /^"[^"]*"$/ || line ~ /^\047[^\047]*\047$/) {
      line = substr(line, 2, length(line) - 2)
    }
    if (line ~ /[ \t"\047]/) line = ""
    v = line
  } END { if (v != "") print v }' "$BENCH_HOME/etc/host.env")
fi
LANES_RAW="${BENCH_MAX_LANES:-2}"
case "$LANES_RAW" in ''|*[!0-9]*) LANES_RAW=2 ;; esac
# Strip leading zeros and bound the digit length first: bash 3.2 wraps
# out-of-range integers silently, so a huge operator typo must fall back
# to the default instead of becoming an arbitrary lane count.
while :; do
  case "$LANES_RAW" in 0?*) LANES_RAW=${LANES_RAW#0} ;; *) break ;; esac
done
case "$LANES_RAW" in ''|???*) LANES_RAW=2 ;; esac
LANES=$((10#$LANES_RAW))
if [ "$LANES" -lt 1 ] || [ "$LANES" -gt 64 ]; then LANES=2; fi
LANE=$(echo "$REPO_NAME" | cksum | awk -v n="$LANES" '{print $1 % n}')
case "$LANE" in ''|*[!0-9]*) LANE=0 ;; esac
if [ "$LANE" = "0" ]; then
  LOCK="$RUNS_ROOT/oxo-run.lock"
else
  LOCK="$RUNS_ROOT/oxo-run$((LANE + 1)).lock"
fi
flock --close "$LOCK" bash -c '
set -u
PATH_PREPEND="$1"; OXO="$2"; WF="$3"; shift 3
export PATH="$PATH_PREPEND:$PATH"
if [ -L ".oxo-flow" ] || { [ -e ".oxo-flow" ] && [ ! -d ".oxo-flow" ]; }; then
  echo "wf-run: refusing to clean unsafe .oxo-flow path (symlink or non-directory)" >&2
  exit 125
fi
if [ -d ".oxo-flow" ]; then
  for stale in ".oxo-flow/checkpoint.json" ".oxo-flow/checkpoint.json.status"; do
    if [ -L "$stale" ] || [ -e "$stale" ]; then
      if [ -d "$stale" ] && [ ! -L "$stale" ]; then
        echo "wf-run: refusing to remove directory $stale" >&2
        exit 125
      fi
      rm -f -- "$stale" || {
        echo "wf-run: failed to remove stale $stale" >&2
        exit 125
      }
    fi
    if [ -L "$stale" ] || [ -e "$stale" ]; then
      echo "wf-run: stale $stale still present after cleanup" >&2
      exit 125
    fi
  done
  if [ -L ".oxo-flow/reports" ] || { [ -e ".oxo-flow/reports" ] && [ ! -d ".oxo-flow/reports" ]; }; then
    echo "wf-run: refusing to inspect unsafe .oxo-flow/reports path" >&2
    exit 125
  fi
  if [ -d ".oxo-flow/reports" ]; then
    for old_report in .oxo-flow/reports/report-*.json; do
      if [ -e "$old_report" ] || [ -L "$old_report" ]; then
        if [ -d "$old_report" ] && [ ! -L "$old_report" ]; then
          echo "wf-run: refusing to remove directory $old_report" >&2
          exit 125
        fi
        rm -f -- "$old_report" || {
          echo "wf-run: failed to remove stale $old_report" >&2
          exit 125
        }
      fi
    done
  fi
fi
exec "$OXO" run "$WF" --rerun "$@"
' _ "$PATH_PREPEND" "$OXO" "$WF_BASE" "$@" 2>&1 | tee -a "$LOG"
RC=${PIPESTATUS[0]:-1}
echo "=== $(date -Is) run end: exit=$RC ===" | tee -a "$LOG"
