#!/bin/bash
# ff-site.sh — fast-forward the bench's site checkout to origin.
#
# Cron runs this so deployed host behaviour converges on merged code
# without re-running bootstrap (the cron block is installed once; the
# scripts it calls change). It never discards local changes: a dirty
# tree, a non-fast-forward head, or an egress failure is logged and the
# next tick retries. A running script is unaffected — git replaces files
# atomically, so an executing bash keeps reading its old inode.
set -u
BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
SITE="$BENCH_HOME/site"
BRANCH="${BENCH_SITE_BRANCH:-main}"
LOG="${BENCH_FF_LOG:-$BENCH_HOME/var/log/ff-site.log}"
LOCK="$BENCH_HOME/var/ff-site.lock"

log() { echo "$(date -Is) $(hostname) $*" >>"$LOG"; }

[ -d "$SITE/.git" ] || { log "skip: $SITE is not a git checkout"; exit 0; }
mkdir -p "$(dirname "$LOG")" "$(dirname "$LOCK")"

# Non-blocking: a previous tick still fetching skips this one.
exec 9>"$LOCK"
if command -v flock >/dev/null 2>&1; then
  flock -n 9 || { log "skip: previous ff-site still running"; exit 0; }
fi

if [ -n "$(git -C "$SITE" status --porcelain 2>/dev/null)" ]; then
  log "skip: working tree dirty (operator edits kept)"
  exit 0
fi

# Bound the fetch: a half-open connection can otherwise stall forever and
# starve every later tick on the lock. `timeout` when available; git's own
# low-speed abort covers hosts without it (macOS dev boxes).
FETCH_TIMEOUT=""
if command -v timeout >/dev/null 2>&1; then FETCH_TIMEOUT="timeout 300"; fi
if ! $FETCH_TIMEOUT git -C "$SITE" \
      -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=60 \
      fetch --quiet origin "$BRANCH" 2>/dev/null; then
  log "skip: fetch failed or stalled (egress)"
  exit 0
fi

old="$(git -C "$SITE" rev-parse --short HEAD)"
if git -C "$SITE" merge --ff-only --quiet "origin/$BRANCH" 2>/dev/null; then
  new="$(git -C "$SITE" rev-parse --short HEAD)"
  if [ "$old" = "$new" ]; then log "up to date ($old)"; else log "ff $old -> $new"; fi
else
  log "skip: not a fast-forward (local commits?)"
fi
