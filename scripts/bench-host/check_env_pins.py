#!/usr/bin/env python3
"""Pin audit for env-prebuild: spec `dependencies:` pins must resolve in
the env's conda-meta. Section-aware — `channels:` and `pip:` subsections
are not conda packages. Exits 0 when every pin resolves; 1 otherwise.

Usage: check_env_pins.py <env_dir> <spec_file>
"""
from __future__ import annotations

import json
import pathlib
import re
import sys


def parse_pins(spec_text: str) -> dict[str, str]:
    """Extract top-level dependencies pins; channels and pip subsections
    are excluded (pip-installed packages have no conda-meta entry)."""
    pins: dict[str, str] = {}
    section = None
    dep_indent = None
    for raw in spec_text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if not raw[0].isspace():
            section = raw.split(":", 1)[0].strip()
            dep_indent = None
            continue
        if section != "dependencies":
            continue
        indent = len(raw) - len(raw.lstrip())
        item = raw.strip()
        if item == "pip:":
            dep_indent = None
            continue
        if not item.startswith("- "):
            continue
        if dep_indent is None:
            dep_indent = indent
        elif indent != dep_indent:
            continue  # nested pip entry
        m = re.match(
            # Optional build string after a second '=' (conda's
            # name=version=build form) is stripped before the audit.
            r"-\s*(?:[A-Za-z0-9_.-]+::)?([A-Za-z0-9_.-]+)\s*"
            r"(?:=\s*([0-9][^= \t#]*))?",
            item,
        )
        if m and m.group(1) and m.group(1).lower() != "pip":
            ver = (m.group(2) or "").lower()
            # conda also accepts the single-'=' shorthand
            # name=version-build (e.g. metabinner=1.4.4-0); conda versions
            # never contain '-', so strip the build suffix before matching
            # against conda-meta's version field.
            if "-" in ver:
                ver = ver.split("-", 1)[0]
            pins[m.group(1).lower()] = ver
    return pins


def spec_env_name(spec: pathlib.Path) -> str:
    """The env-name stem the engine derives from a spec (mirrors
    conda_env_name_from_spec): the top-level `name:` field, trimmed,
    quotes stripped, `name :` accepted, indented keys ignored; fall back
    to the file stem when absent or not [A-Za-z0-9_-]."""
    name = ""
    for raw in spec.read_text().splitlines():
        if not raw or raw[0].isspace() or raw.lstrip().startswith("#"):
            continue
        m = re.match(r"name\s*:\s*(.*)$", raw.strip())
        if m:
            v = m.group(1).strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
                v = v[1:-1].strip()
            name = v
            break
    if not name or not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        return spec.stem
    return name


def verify(env_dir: pathlib.Path, spec: pathlib.Path) -> bool:
    meta = env_dir / "conda-meta"
    if not meta.is_dir():
        return False
    pins = parse_pins(spec.read_text())
    have: dict[str, str] = {}
    for f in meta.glob("*.json"):
        try:
            d = json.loads(f.read_text())
        except Exception:
            continue
        have[str(d.get("name", "")).lower()] = str(d.get("version") or "").lower()
    def norm(v: str) -> str:
        # R packages record versions with underscores (r-ashr 2.2_63) while
        # specs pin dots (2.2.63); normalise both sides before the check.
        return v.replace("_", ".")

    for name, ver in pins.items():
        if name not in have:
            return False
        if ver and norm(ver) not in norm(have[name]):
            return False
    return True


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] == "--env-name":
        print(spec_env_name(pathlib.Path(argv[2])))
        return 0
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    ok = verify(pathlib.Path(argv[1]), pathlib.Path(argv[2]))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
