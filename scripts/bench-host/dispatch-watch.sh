#!/bin/bash
# Reliable host-side trigger for automation-watch.yml (cron every 30 min).
# GitHub Actions schedule events are heavily delayed on this repository, so
# while the bench host is online this dispatches the workflow through the
# GitHub API.  Missing/unprivileged token is logged, never printed; the
# workflow's own schedule remains the fallback for host-down detection.
# Token: $BENCH_HOME/etc/actions-token (0600, Actions: write) preferred, or
# grant Actions: write to $BENCH_HOME/etc/bench-token.
# Docs: docs/about/operations.md.
set -u
umask 077

BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
if [ -r "$BENCH_HOME/etc/host.env" ]; then
  # shellcheck disable=SC1091
  . "$BENCH_HOME/etc/host.env"
fi
if [ -n "${GITHUB_API_URL:-}" ]; then export GITHUB_API_URL; fi
LOG_DIR="$BENCH_HOME/var/log"
LOG="$LOG_DIR/dispatch-watch.log"
PY="${BENCH_PYTHON:-python3}"
REPO="${BENCH_WATCH_REPO:-oxo-flow-community/oxo-flow-community.github.io}"
SCRIPT="$BENCH_HOME/site/scripts/bench-host/dispatch_watch.py"
mkdir -p "$LOG_DIR"
if [ ! -r "$SCRIPT" ]; then
  echo "$(date -Is) $(hostname) dispatch-watch.py missing at $SCRIPT" >>"$LOG"
  exit 0
fi
OUT="$("$PY" "$SCRIPT" --bench-home "$BENCH_HOME" --repo "$REPO" 2>&1)"
RC=$?
echo "$(date -Is) $(hostname) $OUT (exit=$RC)" >>"$LOG"
exit 0
