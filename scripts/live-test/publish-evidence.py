#!/usr/bin/env python3
"""Write a surface-bound live-evidence pair and optionally open its PR."""
from __future__ import annotations

import argparse
import pathlib
import shutil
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
    parser.add_argument("--store", action="store_true",
                        help="publish the pair to the site repo's evidence "
                             "branch (fleet store) instead of committing "
                             "into the workflow repo — keeps upstream "
                             "repos pristine")
    parser.add_argument("--site-checkout",
                        help="site repo checkout used with --store (its "
                             "origin must allow the push)")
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
    if args.store:
        # Fleet-store mode: publish the pair to the site repo's evidence
        # branch. Upstream workflow repos stay pristine — the fleet's
        # verification reads the store, not the repos.
        if not args.site_checkout:
            print("--store requires --site-checkout", file=sys.stderr)
            return 2
        site = pathlib.Path(args.site_checkout)
        dest = site / "evidence" / repo_dir.name / "evidence" / "live"
        dest.mkdir(parents=True, exist_ok=True)
        for src in (repo_dir / "evidence" / "live").glob("*"):
            if src.is_file():
                shutil.copyfile(src, dest / src.name)
        def _git(*argv: str) -> None:
            subprocess.run(["git", "-C", str(site), *argv],
                           check=True, capture_output=True)
        _git("fetch", "--quiet", "origin", "evidence")
        head = subprocess.run(
            ["git", "-C", str(site), "rev-parse", "--verify", "--quiet",
             "origin/evidence"], capture_output=True)
        if head.returncode == 0:
            _git("checkout", "-B", "evidence", "origin/evidence")
        else:
            _git("checkout", "-B", "evidence")
        _git("add", "evidence")
        _git("-c", "user.name=oxo-flow-bench",
             "-c", "user.email=bench@oxo-flow-community.invalid",
             "commit", "-m",
             f"evidence: {repo_dir.name} for "
             f"{data['surface_hash'].split(':', 1)[-1][:19]}")
        _git("push", "-q", "origin", "evidence")
        print(f"evidence published to the fleet store: "
              f"evidence/{repo_dir.name}")
        return 0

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
