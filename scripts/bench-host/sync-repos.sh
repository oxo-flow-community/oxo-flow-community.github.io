#!/bin/bash
# Sync $BENCH_HOME/runs/repos with the site catalog (data/pipelines.json):
# clone every cataloged workflow repo that is missing, fast-forward the ones
# already present. Pre-existing directories are never deleted: a directory
# without .git is left untouched for manual inspection, and a failed clone
# cleans up only its own partial copy (the directory did not exist before
# the attempt). Repos with a live wf-run are not fast-forwarded mid-run.
# Cron: hourly (see bootstrap.sh). Egress on bench hosts is flaky: each
# clone/fetch retries a few times before deferring to the next tick, and
# every network git command is bounded (SYNC_GIT_TIMEOUT_SECS, default 120,
# configurable in $BENCH_HOME/etc/host.env) so one hung connection cannot
# block the remaining repositories; a fallback watchdog bounds commands on
# hosts without timeout/gtimeout, and flock prevents overlapping hourly ticks.
# Docs: docs/about/operations.md "Bench heartbeat".
set -u

BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
if [ -r "$BENCH_HOME/etc/host.env" ]; then
  # shellcheck disable=SC1090
  . "$BENCH_HOME/etc/host.env"
fi
SITE="$BENCH_HOME/site"
REPOS="$BENCH_HOME/runs/repos"
LOG_DIR="$BENCH_HOME/var/log"
LOG="$LOG_DIR/sync-repos.log"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1
PY="${BENCH_PYTHON:-python3}"
GIT_TIMEOUT_SECS="${SYNC_GIT_TIMEOUT_SECS:-120}"
if [ "$DRY" = 0 ]; then
  mkdir -p "$LOG_DIR" "$REPOS"
  if command -v flock >/dev/null 2>&1; then
    LOCK="$BENCH_HOME/var/sync-repos.lock"
    exec 8>>"$LOCK"
    if ! flock -n 8; then
      echo "$(date -Is) $(hostname) another sync-repos holds the lock; skipping" >>"$LOG"
      exit 0
    fi
  fi
fi

run_git_limited() {
  if command -v timeout >/dev/null 2>&1; then
    timeout -k 10 "$GIT_TIMEOUT_SECS" "$@" < /dev/null 8>&-
    return $?
  fi
  if command -v gtimeout >/dev/null 2>&1; then
    gtimeout -k 10 "$GIT_TIMEOUT_SECS" "$@" < /dev/null 8>&-
    return $?
  fi
  "$PY" - "$GIT_TIMEOUT_SECS" "$@" 8>&- <<'PYFALLBACK'
import os
import signal
import subprocess
import sys

limit = float(sys.argv[1])
cmd = sys.argv[2:]
try:
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                            start_new_session=True)
except OSError as exc:
    print(exc, file=sys.stderr)
    sys.exit(127)
try:
    sys.exit(proc.wait(timeout=limit))
except subprocess.TimeoutExpired:
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except OSError:
        pass
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        proc.wait()
    sys.exit(124)
PYFALLBACK
}


log() {
  if [ "$DRY" = 1 ]; then echo "[sync-repos] $*"
  else echo "$(date -Is) $(hostname) $*" >>"$LOG"; fi
}

running_repo_dir() {  # echoes repo dirs with a live wf-run, one per line
  pgrep -af "bash .*wf-run.sh" 2>/dev/null | while IFS= read -r line; do
    pid=${line%% *}
    readlink "/proc/$pid/cwd" 2>/dev/null
  done
}

has_commits() {  # true when the repo has at least one commit (unborn HEAD = empty clone)
  git -C "$1" rev-parse -q --verify HEAD < /dev/null >/dev/null 2>&1
}

# A hijacked/flaky egress clone can "succeed" with zero commits. That is
# OUR debris (nothing was ever checked out) and is re-cloned: safe to rm
# only while the worktree holds no files beside .git.
empty_clone_debris() {
  ! has_commits "$1" && [ -z "$(ls -A "$1" 2>/dev/null | grep -vxF '.git')" ]
}

# The catalog inventory: name + repo_url for every workflow on the site.
INVENTORY="$("$PY" - "$SITE/data/pipelines.json" <<'PYEOF'
import json, sys
for e in json.load(open(sys.argv[1])):
    print(e["name"], e.get("repo_url", ""))
PYEOF
)" || { log "ERROR: cannot read $SITE/data/pipelines.json"; exit 1; }

CLONED=0; UPDATED=0; FAILED=0
RUNNING_DIRS="$(running_repo_dir)"
while read -r name url; do
  [ -n "$name" ] || continue
  [ -n "$url" ] || { log "skip $name: no repo_url in registry"; continue; }
  dest="$REPOS/$name"
  if [ -d "$dest/.git" ] && empty_clone_debris "$dest"; then
    # Hijacked/flaky clone: "succeeded" with zero commits. Nothing was ever
    # checked out, so this is our own debris — re-clone it now.
    if [ "$DRY" = 1 ]; then log "+ re-clone empty debris $dest"; continue; fi
    log "WARN $name: empty clone (no commits) — re-cloning"
    rm -rf "$dest"
    if run_git_limited git clone --quiet "$url" "$dest" 2>/dev/null && has_commits "$dest"; then
      CLONED=$((CLONED + 1)); log "re-cloned $name"
    else
      rm -rf "$dest"
      FAILED=$((FAILED + 1)); log "WARN re-clone failed: $name"
    fi
  elif [ -d "$dest/.git" ]; then
    if printf '%s\n' "$RUNNING_DIRS" | grep -qx "$dest"; then
      log "WARN ff deferred: $name has a live wf-run"
      continue
    fi
    if [ "$DRY" = 1 ]; then log "+ ff $dest"; continue; fi
    ok=0
    for i in 1 2 3; do
      if run_git_limited git -C "$dest" fetch --quiet origin 2>/dev/null \
         && { git -C "$dest" merge --ff-only --quiet origin/HEAD < /dev/null 2>/dev/null \
              || git -C "$dest" merge --ff-only --quiet origin/main < /dev/null 2>/dev/null; }; then
        ok=1; break
      fi
      if [ "$i" -lt 3 ]; then sleep 20; fi
    done
    if [ "$ok" = 1 ]; then UPDATED=$((UPDATED + 1)); else FAILED=$((FAILED + 1)); log "WARN ff failed: $name"; fi
  elif [ -d "$dest" ]; then
    log "WARN $dest exists without .git — left untouched, inspect manually"
    FAILED=$((FAILED + 1))
  elif [ "$DRY" = 1 ]; then
    log "+ git clone $url $dest"
  else
    ok=0
    for i in 1 2 3; do
      if run_git_limited git clone --quiet "$url" "$dest" 2>/dev/null && has_commits "$dest"; then
        ok=1; break
      fi
      # dest did not exist before this tick: any content now is our debris.
      # An empty (hijacked) clone fails the has_commits check and is retried.
      rm -rf "$dest"
      if [ "$i" -lt 3 ]; then sleep 20; fi
    done
    if [ "$ok" = 1 ]; then CLONED=$((CLONED + 1)); log "cloned $name"; else FAILED=$((FAILED + 1)); log "WARN clone failed after 3 tries: $name ($url)"; fi
  fi
done <<EOF
$INVENTORY
EOF

log "sync done: cloned=$CLONED updated=$UPDATED failed=$FAILED"
exit 0
