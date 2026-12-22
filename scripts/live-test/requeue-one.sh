#!/bin/bash
# requeue-one.sh <repo-dir-name> [workflow-file] [config overrides...]
# Kill every existing wf-run entry for the repo, then launch exactly one.
#
# RESUME mode: when the workflow file's content is unchanged since the
# previous launch, keep results and .oxo-flow metadata; wf-run.sh still
# clears the engine checkpoint and old reports before every run so each
# report reflects only the current run. A changed workflow wipes state.
# NOTE: this hashes the main workflow file only — if an INCLUDED module
# changed but the main file did not, force a clean restart by deleting
# .oxo-flow and results first.
set -u
REPO="$1"; shift
WF="${1:-main.oxoflow}"; shift || true
BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
REPOS_ROOT="${REPOS_ROOT:-$BENCH_HOME/runs/repos}"
RUNS_ROOT="${RUNS_ROOT:-$BENCH_HOME/runs}"
PARK="${PARK_FILE:-$BENCH_HOME/etc/parked.txt}"
SIGS="$RUNS_ROOT/parked-sig.txt"
cd "$REPOS_ROOT/$REPO" || exit 1

# Requeueing is the documented way to clear a fix's parking: drop the repo
# from the parked list and its stale failure signature so the supervisor
# does not immediately re-park the fresh attempt or the publisher skip it.
if [ -f "$PARK" ]; then
  grep -vxF "$REPO" "$PARK" > "$PARK.tmp.$$" || true
  mv -f "$PARK.tmp.$$" "$PARK"
fi
if [ -f "$SIGS" ]; then
  grep -v "^$REPO " "$SIGS" > "$SIGS.tmp.$$" || true
  mv -f "$SIGS.tmp.$$" "$SIGS"
fi

for p in $(pgrep -f "^bash .*wf-run.sh"); do
  cwd=$(readlink "/proc/$p/cwd" 2>/dev/null)
  case "$cwd" in *"/$REPO") kill "$p" 2>/dev/null;; esac
done
for p in $(pgrep -f "flock.*oxo-run.*lock"); do
  cwd=$(readlink "/proc/$p/cwd" 2>/dev/null)
  case "$cwd" in *"/$REPO") kill "$p" 2>/dev/null;; esac
done
sleep 1
NOW=$(sha256sum "$WF" 2>/dev/null | cut -d' ' -f1)
PREV=""
[ -f .oxo-flow/workflow_hash ] && PREV=$(cat .oxo-flow/workflow_hash)
if [ -n "$NOW" ] && [ "$PREV" = "$NOW" ]; then
  RESUME=1
else
  RESUME=0
  rm -rf .oxo-flow results
fi
mkdir -p .oxo-flow
echo "$NOW" > .oxo-flow/workflow_hash
setsid nohup bash "$(dirname "$0")/wf-run.sh" "$WF" -j 2 "$@" > /dev/null 2>&1 < /dev/null &
echo "requeued one: $REPO ($WF) resume=$RESUME"
