#!/bin/bash
# wf-run.sh <workflow-file> [engine args...]
# Runs one workflow through the oxo-flow CLI under a two-lane file lock,
# appending a "run start"/"run end: exit=N" verdict pair to the repo log.
#
# Every call passes --rerun: a live test is a complete run of the workflow's
# full computation, so cached "everything is up to date" skips (a 1-second
# exit 0 after an engine upgrade, or partial outputs left by a killed run)
# would not count as verification (AGENTS.md directive 2).
#
# Lanes: each repository hashes to lane 0 or 1 (cksum % 2); runners wait
# on flock, so a long queue forms a FIFO and at most 2 repos execute at
# once. Memory (not CPU) is the constraint on 4 GB boxes — do not raise
# the lane count casually.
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
LANE=$(echo "$REPO_NAME" | cksum | awk '{print $1 % 2}')
if [ "$LANE" = "0" ]; then LOCK="$RUNS_ROOT/oxo-run.lock"; else LOCK="$RUNS_ROOT/oxo-run2.lock"; fi
flock --close "$LOCK" bash -c 'export PATH="$0:$PATH"; '"$OXO"' run "$1" --rerun "${@:2}" 2>&1' "$PATH_PREPEND" "$WF_BASE" "$@" | tee -a "$LOG"
RC=${PIPESTATUS[0]:-1}
echo "=== $(date -Is) run end: exit=$RC ===" | tee -a "$LOG"
