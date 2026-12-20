#!/bin/bash
# lane-supervisor.sh — keep the 2-lane queue flowing (run every 5 min via cron).
#
# Rules:
# 1. A repo whose run produced NO new rule-activity line for 30 min
#    (stalled on network/I-O) gets evicted and PARKED.
# 2. A repo with >=3 consecutive failures carrying the same error
#    signature gets PARKED (needs an off-lane fix, not retries).
# 3. Parked repos are never requeued by the supervisor; they stay out
#    until a fix lands (then requeue-one clears the parking).
# 4. Everything is logged to $RUNS_ROOT/supervisor.log.
#
# IMPORTANT: cron entries do not survive server reboots — re-check
# `crontab -l` as part of bring-up.
BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
PARK="${PARK_FILE:-$BENCH_HOME/etc/parked.txt}"
RUNS_ROOT="${RUNS_ROOT:-$BENCH_HOME/runs}"
touch "$PARK"

log() { echo "$(date -Is) $*" >> "$RUNS_ROOT/supervisor.log"; }

for repo in $(ls "$RUNS_ROOT/repos/" | sort -u); do
  [ -f "$RUNS_ROOT/repos/$repo" ] && continue
  grep -qx "$repo" "$PARK" && continue

  LOG="$RUNS_ROOT/logs/$repo.log"
  [ -f "$LOG" ] || continue
  RUNNING=$(pgrep -f "^bash .*wf-run.sh" | while read p; do readlink /proc/$p/cwd 2>/dev/null; done | grep -c "/$repo$")

  # --- failure signature: last 3 run-end lines of this log ---
  # Match the exact exit=1 token: a plain "exit=1" substring also matches
  # exit=130/137/143, which would misclassify SIGINT/SIGKILL/SIGTERM
  # cancellations as ordinary failures.
  FAIL_RE='run end: exit=1([^0-9]|$)'
  LAST3=$(grep "run end: exit=" "$LOG" | tail -3 | grep -o "exit=[0-9]*" | tr '\n' ' ')
  FAILS=$(echo "$LAST3" | tr ' ' '\n' | grep -cx "exit=1")
  if [ "$FAILS" -ge 3 ]; then
    SIG=$(grep -B12 -E "$FAIL_RE" "$LOG" | grep -oE "(Error in [^:]+|syntax error[^:]*|NoSpaceLeft|PackagesNotFound|invalid option[^:]*|Could not create[^:]*|Error matrix is NULL|Cannot find assay [A-Za-z]+|blind_rounds=[0-9]+)" | tail -3 | sort -u | tr '\n' '|')
    if [ -z "$SIG" ]; then
      # Generic failure line fallback (e.g. "Error: workflow execution failed").
      SIG=$(grep -B12 -E "$FAIL_RE" "$LOG" | grep -oE "Error: [^[:cntrl:]]{1,100}" | tail -1 | tr -s ' ' | cut -c1-120)
    fi
    PREV=$(grep "^$repo " "$RUNS_ROOT/parked-sig.txt" 2>/dev/null | tail -1 | cut -d' ' -f2-)
    # Park only when no run is active (a live retry must be allowed to
    # finish; observed 21:25: immune-repertoire's new 0.36.0 run was parked
    # one second before it started and then succeeded, yet the publisher kept
    # skipping it as parked) and the most recent failure is recent. Stale
    # day-old failures must not re-park a repo that was just unparked for a
    # fixed tree; a genuine failure loop produces fresh failures every few
    # minutes. date parse failure (LAST_END_EPOCH=0) never parks.
    LAST_END_TS=$(grep -E "$FAIL_RE" "$LOG" | tail -1 | awk '{print $2}')
    LAST_END_COMPACT=$(printf '%s' "$LAST_END_TS" \
      | sed 's/\([+-][0-9][0-9]\):\([0-9][0-9]\)$/\1\2/')
    LAST_END_EPOCH=$(date -d "$LAST_END_COMPACT" +%s 2>/dev/null || echo 0)
    NOW_EPOCH=$(date +%s)
    AGE=$((NOW_EPOCH - LAST_END_EPOCH))
    if [ "$RUNNING" -eq 0 ] && [ "$LAST_END_EPOCH" -gt 0 ] \
       && [ "$AGE" -le 21600 ] && [ -n "$SIG" ] && [ "$SIG" = "$PREV" ]; then
      log "PARK $repo — 3 consecutive failures, same signature: $SIG"
      echo "$repo" >> "$PARK"
      for p in $(pgrep -f "^bash .*wf-run.sh"); do
        cwd=$(readlink "/proc/$p/cwd" 2>/dev/null)
        case "$cwd" in *"/$repo") kill "$p" 2>/dev/null;; esac
      done
    fi
    echo "$repo $SIG" >> "$RUNS_ROOT/parked-sig.txt"
    continue
  fi

  # --- stall: no rule activity in 30 min while the run is live ---
  # Judge activity from the LAST-RUN WINDOW only: the log accumulates
  # history, and an old activity line with an old parseable timestamp made
  # the age arithmetic land in the stall range and would park a healthy
  # slurm run whose ref jobs were still in flight.
  if [ "$RUNNING" -gt 0 ]; then
    WINDOW=$(awk '/run start:/{buf=""} {buf=buf $0 "\n"} END{printf "%s", buf}' "$LOG")
    LAST_ACT=$(printf '%s' "$WINDOW" | grep -E "Running: |✓ rule|✗ rule" | tail -1 | grep -oE "[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]+Z?" | head -1 | sed "s/Z$//")
    if [ -n "$LAST_ACT" ]; then
      AGE=$(( $(date +%s) - $(date -d "$LAST_ACT" +%s 2>/dev/null || echo 0) ))
      if [ "$AGE" -gt 1800 ] && [ "$AGE" -lt 86400 ]; then
        log "PARK $repo — stalled $AGE s (last activity $LAST_ACT)"
        echo "$repo" >> "$PARK"
        for p in $(pgrep -f "^bash .*wf-run.sh"); do
          cwd=$(readlink "/proc/$p/cwd" 2>/dev/null)
          case "$cwd" in *"/$repo") kill "$p" 2>/dev/null;; esac
        done
      fi
    fi
  fi
done
exit 0
