#!/usr/bin/env python3
"""Insert or update the oxo-flow badge row in a workflow repository README."""
from __future__ import annotations

import argparse
import pathlib
import re

START = "<!-- oxo-flow-badges:start -->"
END = "<!-- oxo-flow-badges:end -->"
BASE = ("https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/"
        "oxo-flow-community/oxo-flow-community.github.io/status/badges/")
SITE = "https://oxo-flow-community.github.io/status/"
STATIC_RATING = re.compile(
    r"(?m)^(\s*)> (?:✔ Live-tested|★ Verified|◆ Dry-run verified|☆ Community)(?: · )?")


def render_block(name: str, upstream: bool = True) -> str:
    lines = [
        START,
        f"[![oxo-flow]({BASE}{name}-rating.json&cacheSeconds=300)]({SITE})",
        f"[![live]({BASE}{name}-live.json&cacheSeconds=300)]({SITE})",
    ]
    if upstream:
        lines.append(
            f"[![upstream]({BASE}{name}-upstream.json&cacheSeconds=300)]({SITE})")
    lines.append(END)
    return "\n".join(lines)


def strip_static_rating(text: str) -> str:
    """Remove a hand-maintained rating prefix from the README lead.

    The badge block is the dynamic claim. Leaving the old static prefix next
    to it creates two authorities for the same fact.
    """
    text = STATIC_RATING.sub(r"\1> ", text, count=1)
    return text.replace("✦ Original — live-tested end-to-end",
                        "✦ Original — current evidence is in the badges above")


def _h1_index(lines: list[str]) -> int | None:
    fence = False
    for index, line in enumerate(lines):
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            fence = not fence
            continue
        if not fence and line.startswith("# "):
            return index
    return None


def update_readme(text: str, block: str) -> str:
    start = text.find(START)
    end = text.find(END)
    if start != -1 or end != -1:
        if start == -1 or end == -1 or end < start:
            raise ValueError("malformed oxo-flow badge markers")
        before = text[:start]
        after = text[end + len(END):]
        return before + block + after
    lines = text.splitlines()
    index = _h1_index(lines)
    if index is not None:
        rest = "\n".join(lines[index + 1:]).lstrip("\n")
        head = "\n".join(lines[: index + 1])
        return f"{head}\n\n{block}\n\n{rest}\n"
    return f"{block}\n\n{text}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="badge_row")
    parser.add_argument("--repo-dir", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--strip-static-rating", action="store_true")
    parser.add_argument("--no-upstream", action="store_true",
                        help="omit the upstream badge (originals with no upstream)")
    args = parser.parse_args(argv)

    readme = pathlib.Path(args.repo_dir) / "README.md"
    block = render_block(args.name, upstream=not args.no_upstream)
    text = readme.read_text()
    if args.strip_static_rating:
        text = strip_static_rating(text)
    updated = update_readme(text, block)
    if args.write:
        readme.write_text(updated)
        print(f"updated {readme}")
    else:
        print(updated)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
