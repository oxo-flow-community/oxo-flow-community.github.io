#!/usr/bin/env python3
"""Publish the bench heartbeat to the `bench` branch (run from cron every 5 min)."""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from scripts.fleet.bench import (  # noqa: E402
    build_heartbeat,
    collect_state,
    lane_repo,
)
from scripts.fleet.publish import publish_status_tree  # noqa: E402


def _running_lanes(runs_root: pathlib.Path) -> list[dict]:
    # Count both the lane launcher and the lock holder: a killed wf-run.sh
    # leaves its flock child running the engine in the repo (same rule as
    # autolaunch.sh running_repos). Dedupe by repo so a normal lane with both
    # processes appears once.
    patterns = ("bash .*wf-run.sh", "flock --close .*oxo-run")
    lanes = []
    seen: set[str] = set()
    for pattern in patterns:
        proc = subprocess.run(["pgrep", "-af", pattern],
                              capture_output=True, text=True)
        for line in proc.stdout.splitlines():
            pid, _, _ = line.partition(" ")
            try:
                cwd = os.readlink(f"/proc/{pid}/cwd")
            except OSError:
                continue
            repo = lane_repo(cwd, runs_root)
            if repo is None or repo in seen:
                continue
            lanes.append({"repo": repo, "pid": pid})
            seen.add(repo)
    return lanes


def _parked(path: pathlib.Path) -> set[str]:
    if not path.is_file():
        return set()
    return {line.strip() for line in path.read_text().splitlines()
            if line.strip()}


def _bench_home() -> pathlib.Path:
    """Unified bench root: $BENCH_HOME or ~/oxo-bench (see scripts/bench-host/)."""
    env = os.environ.get("BENCH_HOME")
    if env:
        return pathlib.Path(env)
    return pathlib.Path.home() / "oxo-bench"


def default_runs_root() -> str:
    return str(_bench_home() / "runs")


def default_park_file() -> str:
    return str(_bench_home() / "etc" / "parked.txt")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="publish-bench")
    parser.add_argument("--runs-root", default=default_runs_root())
    parser.add_argument("--park-file", default=default_park_file())
    parser.add_argument("--host", default="bench")
    parser.add_argument("--engine", default=os.environ.get("OXO_ENGINE_VERSION"))
    parser.add_argument("--state", default="online")
    parser.add_argument("--branch", default="bench")
    parser.add_argument("--token")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    runs_root = pathlib.Path(args.runs_root)
    state = collect_state(runs_root, _running_lanes(runs_root),
                          _parked(pathlib.Path(args.park_file)))
    heartbeat = build_heartbeat(
        now=datetime.now(timezone.utc).isoformat(),
        host=args.host,
        engine=args.engine,
        state=args.state,
        **state,
    )
    if args.dry_run:
        print(json.dumps(heartbeat, indent=2))
        return 0

    with tempfile.TemporaryDirectory(prefix="oxo-bench-") as tmp:
        temp = pathlib.Path(tmp)
        (temp / "bench.json").write_text(
            json.dumps(heartbeat, indent=2) + "\n")
        token = args.token or os.environ.get("BENCH_TOKEN")
        publish_status_tree(temp, args.branch, "chore(bench): heartbeat",
                            token=token, force=True,
                            cwd=pathlib.Path(__file__).resolve().parents[2])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
