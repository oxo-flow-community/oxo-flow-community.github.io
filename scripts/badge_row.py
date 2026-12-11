#!/usr/bin/env python3
"""Insert or update the oxo-flow badge row in a workflow repository README."""
from __future__ import annotations

import argparse
import pathlib

START = "<!-- oxo-flow-badges:start -->"
END = "<!-- oxo-flow-badges:end -->"
BASE = ("https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/"
        "oxo-flow-community/oxo-flow-community.github.io/status/badges/")
SITE = "https://oxo-flow-community.github.io/status/"


def render_block(name: str) -> str:
    return "\n".join([
        START,
        f"[![oxo-flow]({BASE}{name}-rating.json&cacheSeconds=300)]({SITE})",
        f"[![live]({BASE}{name}-live.json&cacheSeconds=300)]({SITE})",
        f"[![upstream]({BASE}{name}-upstream.json&cacheSeconds=300)]({SITE})",
        END,
    ])


def update_readme(text: str, block: str) -> str:
    if START in text and END in text:
        before = text.split(START, 1)[0]
        after = text.split(END, 1)[1]
        return before + block + after
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("# "):
            rest = "\n".join(lines[index + 1:]).lstrip("\n")
            head = "\n".join(lines[: index + 1])
            return f"{head}\n\n{block}\n\n{rest}\n"
    return f"{block}\n\n{text}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="badge_row")
    parser.add_argument("--repo-dir", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)

    readme = pathlib.Path(args.repo_dir) / "README.md"
    block = render_block(args.name)
    updated = update_readme(readme.read_text(), block)
    if args.write:
        readme.write_text(updated)
        print(f"updated {readme}")
    else:
        print(updated)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
