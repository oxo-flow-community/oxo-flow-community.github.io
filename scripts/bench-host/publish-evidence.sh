#!/bin/bash
# Publish live evidence for passing bench runs (cron every 15 min).
#
# For each non-parked clone under runs/repos, if the last-run window ended
# exit=0 and the fleet store (site repo `evidence` branch) has no current pair
# for the clone's HEAD and BENCH_ENGINE_VERSION, build the pair from that run's
# report at the checked-out HEAD and publish it idempotently. The host clone
# stays pristine: evidence is built in a temp export of HEAD.
#
# Mirrors publish-bench.sh: non-blocking flock (skip when another tick holds
# it), skip when the token file is missing/empty, bounded git calls in the
# publisher, and one `publish-evidence exit=N` log line per tick. Dry-run
# writes nothing and needs no token. Docs: docs/about/live-testing.md.
set -u

BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
# shellcheck disable=SC1091
[ -r "$BENCH_HOME/etc/host.env" ] && . "$BENCH_HOME/etc/host.env"

LOG_DIR="$BENCH_HOME/var/log"
LOG="$LOG_DIR/publish-evidence.log"
LOCK="$BENCH_HOME/var/publish-evidence.lock"
TOKEN_FILE="$BENCH_HOME/etc/bench-token"
SITE="$BENCH_HOME/site"
PY="${BENCH_PYTHON:-python3}"
BRANCH="${BENCH_EVIDENCE_BRANCH:-evidence}"
OPERATOR="${BENCH_EVIDENCE_OPERATOR:-oxo-bench-fleet}"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

COMMON_ARGS=(
  --runs-root "$BENCH_HOME/runs"
  --park-file "$BENCH_HOME/etc/parked.txt"
  --site-checkout "$SITE"
  --engine "${BENCH_ENGINE_VERSION:-}"
  --branch "$BRANCH"
  --operator "$OPERATOR"
)

if [ "$DRY" = 1 ]; then
  "$PY" "$SITE/scripts/bench-host/publish-evidence.py" \
    "${COMMON_ARGS[@]}" --dry-run
  exit $?
fi

mkdir -p "$LOG_DIR" "$BENCH_HOME/var"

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
  echo "$(date -Is) $(hostname) another evidence publisher holds the lock; skipping" >>"$LOG"
  exit 0
fi

# Generous backstop only: the publisher bounds every git call itself
# (GIT_TIMEOUT), and a next-tick reclaim cleans any worktree left by SIGTERM.
BENCH_TOKEN="$BENCH_TOKEN" \
  timeout "${BENCH_EVIDENCE_TIMEOUT:-1800}" \
  "$PY" "$SITE/scripts/bench-host/publish-evidence.py" \
  "${COMMON_ARGS[@]}" >>"$LOG" 2>&1
rc=$?
echo "$(date -Is) $(hostname) publish-evidence exit=$rc" >>"$LOG"
exit "$rc"
