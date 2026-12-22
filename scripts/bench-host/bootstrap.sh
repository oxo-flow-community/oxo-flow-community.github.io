#!/bin/bash
# Bootstrap (or re-converge) a bench host into $BENCH_HOME. Idempotent and
# safe to re-run; --dry-run prints the plan and writes nothing.
#
# Layout created (everything lives under one root; nothing else on the host
# is touched except the tagged crontab block):
#   $BENCH_HOME/
#     site/            checkout of this repository (fast-forwarded to origin)
#     engine/oxo-flow  the oxo-flow engine binary (installed by you)
#     runs/repos/      bench repositories (migrated from ~/community-runs)
#     runs/logs/       per-repo run logs
#     etc/host.env     cluster configuration (from host.env.example)
#     etc/bench-token  publisher token, 0600 (never committed)
#     etc/actions-token optional watchdog dispatch token, 0600 (Actions: write)
#     etc/parked.txt   parked-repo list
#     var/log/         publisher, supervisor, watchdog logs
#   crontab: one tagged "# BEGIN oxo-bench" block; unrelated lines preserved.
#
# Docs: docs/about/operations.md "Bench heartbeat".
set -euo pipefail

BENCH_HOME="${BENCH_HOME:-$HOME/oxo-bench}"
REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

run() {
  if [ "$DRY" = 1 ]; then echo "+ $*"; else "$@"; fi
}
note() { echo "[bootstrap] $*"; }

# 1. Root parent dir ----------------------------------------------------------
# Only `runs` itself: the legacy migration below moves repos/logs INTO it, and
# its guard tests for runs/repos — creating that here would make the guard
# always false (the migration would silently never run).
run mkdir -p "$BENCH_HOME/runs"

# 2. Legacy data migration (~/community-runs -> $BENCH_HOME/runs) -------------
if [ -d "$HOME/community-runs/repos" ] && [ ! -d "$BENCH_HOME/runs/repos" ]; then
  run mv "$HOME/community-runs/repos" "$BENCH_HOME/runs/repos"
  if [ -d "$HOME/community-runs/logs" ]; then
    run mv "$HOME/community-runs/logs" "$BENCH_HOME/runs/logs"
  fi
  note "migrated ~/community-runs into $BENCH_HOME/runs"
fi

# 3. Remaining tree -----------------------------------------------------------
for d in runs/repos runs/logs etc var/log; do
  [ -d "$BENCH_HOME/$d" ] || run mkdir -p "$BENCH_HOME/$d"
done

# 4. Site checkout (cloned or fast-forwarded) ---------------------------------
SITE="$BENCH_HOME/site"
if [ ! -d "$SITE" ]; then
  run git clone --branch "${BENCH_SITE_BRANCH:-main}" \
    "${BENCH_SITE_REPO:-https://github.com/oxo-flow-community/oxo-flow-community.github.io.git}" \
    "$SITE"
elif [ "$SITE" != "$REPO_ROOT" ]; then
  run git -C "$SITE" fetch --quiet origin
  run git -C "$SITE" merge --ff-only --quiet "origin/${BENCH_SITE_BRANCH:-main}"
else
  note "site checkout is this checkout; skipping clone/fast-forward"
fi

# 5. Configuration ------------------------------------------------------------
if [ ! -f "$BENCH_HOME/etc/host.env" ]; then
  run cp "$REPO_ROOT/scripts/bench-host/host.env.example" "$BENCH_HOME/etc/host.env"
  note "wrote $BENCH_HOME/etc/host.env from template — EDIT IT before first publish"
else
  note "host.env already present; left untouched"
fi

if [ ! -f "$BENCH_HOME/etc/bench-token" ] && [ -f "$HOME/.config/oxo/bench-token" ]; then
  run cp "$HOME/.config/oxo/bench-token" "$BENCH_HOME/etc/bench-token"
  run chmod 600 "$BENCH_HOME/etc/bench-token"
  note "copied token from ~/.config/oxo/bench-token (remove the old file at cutover)"
fi

# 5. Engine -------------------------------------------------------------------
ENGINE="$BENCH_HOME/engine/oxo-flow"
if [ ! -x "$ENGINE" ]; then
  note "WARNING: engine not found at $ENGINE — install it, then set BENCH_ENGINE_VERSION in etc/host.env"
elif [ "${BENCH_ENGINE_VERSION:-}" ] \
  && ! "$ENGINE" --version 2>/dev/null | grep -q "${BENCH_ENGINE_VERSION:-}"; then
  note "WARNING: engine --version does not match BENCH_ENGINE_VERSION=${BENCH_ENGINE_VERSION:-}"
else
  note "engine OK at $ENGINE"
fi

# 6. Crontab: replace only our tagged/legacy lines ----------------------------
CRON_BEGIN="# BEGIN oxo-bench — managed by scripts/bench-host/bootstrap.sh"
CRON_END="# END oxo-bench"
NEW_BLOCK="$CRON_BEGIN
*/5 * * * * BENCH_HOME=$BENCH_HOME /bin/bash $BENCH_HOME/site/scripts/bench-host/publish-bench.sh
*/5 * * * * BENCH_HOME=$BENCH_HOME /bin/bash $BENCH_HOME/site/scripts/live-test/lane-supervisor.sh
*/10 * * * * BENCH_HOME=$BENCH_HOME /bin/bash $BENCH_HOME/site/scripts/live-test/disk-watchdog.sh
*/5 * * * * BENCH_HOME=$BENCH_HOME /bin/bash $BENCH_HOME/site/scripts/bench-host/autolaunch.sh
*/15 * * * * BENCH_HOME=$BENCH_HOME /bin/bash $BENCH_HOME/site/scripts/bench-host/ff-site.sh
50 * * * * BENCH_HOME=$BENCH_HOME /bin/bash $BENCH_HOME/site/scripts/bench-host/sync-repos.sh
10 * * * * BENCH_HOME=$BENCH_HOME /bin/bash $BENCH_HOME/site/scripts/bench-host/env-prebuild.sh
*/15 * * * * BENCH_HOME=$BENCH_HOME /bin/bash $BENCH_HOME/site/scripts/bench-host/publish-evidence.sh
*/30 * * * * BENCH_HOME=$BENCH_HOME /bin/bash $BENCH_HOME/site/scripts/bench-host/dispatch-watch.sh
$CRON_END"

CURRENT_CRON="$(crontab -l 2>/dev/null || true)"
if [ "$DRY" = 0 ]; then
  CLEANED="$(printf '%s\n' "$CURRENT_CRON" \
    | awk -v b="$CRON_BEGIN" -v e="$CRON_END" \
        'index($0, b) { skip = 1; next } index($0, e) { skip = 0; next } skip { next } { print }' \
    | grep -v -e 'publish-bench\.sh' -e 'live-test/lane-supervisor\.sh' \
             -e 'live-test/disk-watchdog\.sh' -e 'bench-host/autolaunch\.sh' \
             -e 'bench-host/ff-site\.sh' \
             -e 'bench-host/sync-repos\.sh' -e 'bench-host/env-prebuild\.sh' \
             -e 'bench-host/publish-evidence\.sh' \
             -e 'bench-host/dispatch-watch\.sh' || true)"
  printf '%s\n%s\n' "$CLEANED" "$NEW_BLOCK" | crontab -
  note "crontab updated (tagged block installed; unrelated lines preserved)"
else
  note "+ crontab would be rewritten to:"
  printf '%s\n' "$NEW_BLOCK" | sed 's/^/    /'
  note "  (existing unrelated lines preserved)"
fi

note "done. Next: edit $BENCH_HOME/etc/host.env, then run one publish by hand to verify."
