#!/bin/bash
# Publish one bench heartbeat (cron every 5 min). The portable replacement for
# the per-host wrapper that used to live only on the bench host.
#
# Self-locating: resolves BENCH_HOME from the environment (cron exports it),
# falling back to the tree that contains this checkout (…/site → …).
# Semantics kept identical to the deployed legacy wrapper: non-blocking flock,
# skip (exit 0) when the token file is missing/empty or the lock is held, a
# generous `timeout 1200` backstop, and one `publish-bench exit=N` log line
# per tick. Docs: docs/about/operations.md "Bench heartbeat".
set -u

BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
# shellcheck disable=SC1091
. "$BENCH_HOME/etc/host.env"

LOG_DIR="$BENCH_HOME/var/log"
LOG="$LOG_DIR/publish-bench.log"
LOCK="$BENCH_HOME/var/publish-bench.lock"
TOKEN_FILE="$BENCH_HOME/etc/bench-token"
SITE="$BENCH_HOME/site"
PY="${BENCH_PYTHON:-python3}"
mkdir -p "$LOG_DIR" "$BENCH_HOME/runs"

if [ ! -r "$TOKEN_FILE" ]; then
  echo "$(date -Is) $(hostname) no token file at $TOKEN_FILE; skipping" >>"$LOG"
  exit 0
fi
BENCH_TOKEN="$(tr -d '[:space:]' <"$TOKEN_FILE")"
if [ -z "$BENCH_TOKEN" ]; then
  echo "$(date -Is) $(hostname) token file is empty; skipping" >>"$LOG"
  exit 0
fi

exec 9>>"$LOCK"
if ! flock -n 9; then
  echo "$(date -Is) $(hostname) another publisher holds the lock; skipping" >>"$LOG"
  exit 0
fi

BENCH_TOKEN="$BENCH_TOKEN" \
  timeout 1200 "$PY" "$SITE/scripts/live-test/publish-bench.py" \
  --runs-root "$BENCH_HOME/runs" \
  --park-file "$BENCH_HOME/etc/parked.txt" \
  --branch bench \
  --host "$BENCH_HOST_LABEL" \
  --engine "$BENCH_ENGINE_VERSION" >>"$LOG" 2>&1
rc=$?
echo "$(date -Is) $(hostname) publish-bench exit=$rc" >>"$LOG"
exit "$rc"
