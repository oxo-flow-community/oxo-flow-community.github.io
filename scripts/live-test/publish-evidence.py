#!/usr/bin/env python3
"""Write a surface-bound live-evidence pair and optionally open its PR."""
from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys
from datetime import date

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from scripts.fleet.evidence import build_evidence  # noqa: E402
from scripts.fleet.surface import compute_surface  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="publish-evidence")
    parser.add_argument("--repo-dir", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--engine-version", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--date", default=date.today().isoformat())
    parser.add_argument("--fixture", default="test/fixtures")
    parser.add_argument("--operator", required=True)
    parser.add_argument("--push", action="store_true")
    args = parser.parse_args(argv)

    repo_dir = pathlib.Path(args.repo_dir)
    surface = compute_surface(repo_dir)
    data, _ = build_evidence(
        repo_dir=repo_dir,
        surface=surface,
        commit=args.commit,
        engine=args.engine_version,
        date=args.date,
        fixture=args.fixture,
        report_path=pathlib.Path(args.report),
        operator=args.operator,
    )
    branch = f"evidence/{data['surface_hash'].split(':', 1)[-1][:8]}"
    subprocess.run(["git", "-C", str(repo_dir), "checkout", "-B", branch],
                   check=True)
    subprocess.run(["git", "-C", str(repo_dir), "add", "evidence"], check=True)
    subprocess.run([
        "git", "-C", str(repo_dir),
        "-c", "user.name=oxo-flow-bench",
        "-c", "user.email=bench@oxo-flow-community.invalid",
        "commit", "-m", f"test(live): evidence for {data['surface_hash'][:19]}",
    ], check=True)
    if args.push:
        subprocess.run(["git", "-C", str(repo_dir), "push", "-u", "origin",
                        branch], check=True)
        subprocess.run(["gh", "pr", "create", "--fill"], cwd=repo_dir,
                       check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
