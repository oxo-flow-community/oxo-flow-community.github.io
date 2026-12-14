#!/usr/bin/env python3
"""Publish live evidence for passing bench runs (cron entrypoint).

Invoked by scripts/bench-host/publish-evidence.sh. For each non-parked clone
under runs/repos whose last-run window ended exit=0, publish the surface-bound
evidence pair to the fleet store (the site repo's `evidence` branch) unless
the store already holds a current pair for the clone's HEAD and engine.
"""
from __future__ import annotations

import argparse
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from scripts.fleet.evidence_auto import run_auto_evidence  # noqa: E402


def _bench_home() -> pathlib.Path:
    env = os.environ.get("BENCH_HOME")
    if env:
        return pathlib.Path(env)
    return pathlib.Path.home() / "oxo-bench"


def _default_runs_root() -> str:
    return str(_bench_home() / "runs")


def _default_park_file() -> str:
    return str(_bench_home() / "etc" / "parked.txt")


def default_site_checkout() -> str:
    return str(_bench_home() / "site")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="publish-evidence")
    parser.add_argument("--runs-root", default=_default_runs_root())
    parser.add_argument("--park-file", default=_default_park_file())
    parser.add_argument("--site-checkout", default=default_site_checkout())
    parser.add_argument("--engine",
                        default=os.environ.get("BENCH_ENGINE_VERSION", ""))
    parser.add_argument("--branch", default="evidence")
    parser.add_argument("--operator", default="oxo-bench-fleet")
    parser.add_argument("--token")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    token = args.token or os.environ.get("BENCH_TOKEN")
    counts = run_auto_evidence(
        runs_root=pathlib.Path(args.runs_root),
        park_file=pathlib.Path(args.park_file),
        site_checkout=pathlib.Path(args.site_checkout),
        engine=args.engine,
        branch=args.branch,
        operator=args.operator,
        token=token,
        dry_run=args.dry_run,
    )
    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
