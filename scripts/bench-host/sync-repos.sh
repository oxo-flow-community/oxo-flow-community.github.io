#!/bin/bash
# Sync $BENCH_HOME/runs/repos with the site catalog (data/pipelines.json):
# clone every cataloged workflow repo that is missing, fast-forward the ones
# already present, never delete anything (run state and results are kept).
# Cron: hourly (see bootstrap.sh). Existing repos keep their .oxo-flow state.
#
# Egress on bench hosts is flaky: each clone/fetch retries a few times before
# being skipped to the next hourly tick. Docs: docs/about/operations.md
# "Bench heartbeat".
set -u

BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
SITE="$BENCH_HOME/site"
REPOS="$BENCH_HOME/runs/repos"
LOG_DIR="$BENCH_HOME/var/log"
LOG="$LOG_DIR/sync-repos.log"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1
PY="${BENCH_PYTHON:-python3}"
mkdir -p "$LOG_DIR" "$REPOS"

log() { echo "$(date -Is) $(hostname) $*" >>"$LOG"; [ "$DRY" = 1 ] && echo "[sync-repos] $*"; return 0; }

# The catalog inventory: name + repo_url for every workflow on the site.
INVENTORY="$("$PY" - "$SITE/data/pipelines.json" <<'PYEOF'
import json, sys
for e in json.load(open(sys.argv[1])):
    print(e["name"], e.get("repo_url", ""))
PYEOF
)" || { log "ERROR: cannot read $SITE/data/pipelines.json"; exit 1; }

CLONED=0; UPDATED=0; FAILED=0
while read -r name url; do
  [ -n "$name" ] || continue
  [ -n "$url" ] || { log "skip $name: no repo_url in registry"; continue; }
  dest="$REPOS/$name"
  if [ -d "$dest/.git" ]; then
    if [ "$DRY" = 1 ]; then log "+ git -C $dest fetch && merge --ff-only"; continue; fi
    ok=0
    for i in 1 2 3; do
      if git -C "$dest" fetch --quiet origin 2>/dev/null \
         && git -C "$dest" merge --ff-only --quiet origin/HEAD 2>/dev/null; then
        ok=1; break
      fi
      sleep 20
    done
    if [ "$ok" = 1 ]; then UPDATED=$((UPDATED + 1)); else FAILED=$((FAILED + 1)); log "WARN ff failed: $name"; fi
  else
    if [ "$DRY" = 1 ]; then log "+ git clone $url $dest"; continue; fi
    ok=0
    for i in 1 2 3; do
      if git clone --quiet "$url" "$dest" 2>/dev/null; then ok=1; break; fi
      rm -rf "$dest"
      sleep 20
    done
    if [ "$ok" = 1 ]; then CLONED=$((CLONED + 1)); log "cloned $name"; else FAILED=$((FAILED + 1)); log "WARN clone failed after 3 tries: $name ($url)"; fi
  fi
done <<EOF
$INVENTORY
EOF

log "sync done: cloned=$CLONED updated=$UPDATED failed=$FAILED"
exit 0
