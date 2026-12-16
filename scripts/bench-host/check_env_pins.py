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
from itertools import zip_longest

# Lazy conda import: --env-name (called twice per spec by env-prebuild)
# must stay cheap; only verify() needs VersionSpec. None = not loaded yet,
# False = conda unavailable.
_CONDA_VERSION_SPEC_CLASS = None


def _conda_version_spec_class():
    global _CONDA_VERSION_SPEC_CLASS
    if _CONDA_VERSION_SPEC_CLASS is None:
        try:
            from conda.models.version import VersionSpec
            _CONDA_VERSION_SPEC_CLASS = VersionSpec
        except Exception:
            _CONDA_VERSION_SPEC_CLASS = False
    return _CONDA_VERSION_SPEC_CLASS or None


def _norm_version(v: str) -> str:
    # R packages record versions with underscores (r-ashr 2.2_63) while
    # specs pin dots (2.2.63); normalise both sides before the check.
    return v.replace("_", ".").lower()


_VERSION_CHECK_RE = re.compile(r"^[\*\.\+!_0-9a-z]+$")
_VERSION_SPLIT_RE = re.compile(r"([0-9]+|[*]+|[^0-9*]+)")


class _InvalidVersion(ValueError):
    pass


class _VOrder:
    """Minimal conda VersionOrder-compatible key for the conda-less
    fallback (component splitting, trailing-zero fill, dash->underscore
    normalization, startswith semantics; follows conda's BSD version
    ordering rules)."""

    def __init__(self, vstr: str):
        version = vstr.strip().lower()
        if not version:
            raise _InvalidVersion(vstr)
        if not _VERSION_CHECK_RE.match(version):
            if "-" in version and "_" not in version:
                version = version.replace("-", "_")
                if not _VERSION_CHECK_RE.match(version):
                    raise _InvalidVersion(vstr)
            else:
                raise _InvalidVersion(vstr)
        parts = version.split("!")
        if len(parts) == 1:
            epoch = ["0"]
        elif len(parts) == 2:
            if not parts[0].isdigit():
                raise _InvalidVersion(vstr)
            epoch = [parts[0]]
        else:
            raise _InvalidVersion(vstr)
        parts = parts[-1].split("+")
        if len(parts) == 1:
            self.local = []
        elif len(parts) == 2:
            self.local = parts[1].replace("_", ".").split(".")
        else:
            raise _InvalidVersion(vstr)
        if parts[0] == "":
            raise _InvalidVersion(vstr)
        if parts[0][-1] == "_":
            sv = parts[0][:-1].replace("_", ".").split(".")
            sv[-1] += "_"
        else:
            sv = parts[0].replace("_", ".").split(".")
        self.version = epoch + sv
        for v in (self.version, self.local):
            for k in range(len(v)):
                c = _VERSION_SPLIT_RE.findall(v[k])
                if not c:
                    raise _InvalidVersion(vstr)
                for j in range(len(c)):
                    if c[j].isdigit():
                        c[j] = int(c[j])
                    elif c[j] == "post":
                        c[j] = float("inf")
                    elif c[j] == "dev":
                        c[j] = "DEV"
                if v[k][0].isdigit():
                    v[k] = c
                else:
                    v[k] = [0] + c

    @staticmethod
    def _eq(t1, t2):
        for v1, v2 in zip_longest(t1, t2, fillvalue=[]):
            for c1, c2 in zip_longest(v1, v2, fillvalue=0):
                if c1 != c2:
                    return False
        return True

    def __eq__(self, other):
        return (isinstance(other, _VOrder)
                and self._eq(self.version, other.version)
                and self._eq(self.local, other.local))

    def startswith(self, other):
        if other.local:
            if not self._eq(self.version, other.version):
                return False
            t1, t2 = self.local, other.local
        else:
            t1, t2 = self.version, other.version
        nt = len(t2) - 1
        if not self._eq(t1[:nt], t2[:nt]):
            return False
        v1 = [] if len(t1) <= nt else t1[nt]
        v2 = t2[nt]
        nt = len(v2) - 1
        if not self._eq([v1[:nt]], [v2[:nt]]):
            return False
        c1 = 0 if len(v1) <= nt else v1[nt]
        c2 = v2[nt]
        if isinstance(c2, str):
            return isinstance(c1, str) and c1.startswith(c2)
        return c1 == c2


def _fallback_matches(pin: str, have: str) -> bool:
    """Conda VersionSpec-compatible matching when conda is not importable:
    exact == is VersionOrder equality; fuzzy/wildcard is
    VersionOrder(have).startswith(VersionOrder(pin)) (conda's operator_match
    direction), with invalid specs and malformed wildcards failing closed."""
    p = pin.strip().lower()
    h = have.strip().lower()
    exact = p.startswith("==")
    body = p[2:] if exact else p
    if not body:
        return True
    try:
        ho = _VOrder(h)
        if exact:
            return ho == _VOrder(body)
        if body == "*":
            return True
        if body.endswith("*"):
            if body.count("*") > 1:
                return False
            base = body[:-2] if body.endswith(".*") else body[:-1].rstrip(".")
            if not base:
                return False
            return ho.startswith(_VOrder(base))
        return ho.startswith(_VOrder(body))
    except _InvalidVersion:
        return False


def _version_matches(pin: str, have: str) -> bool:
    """Does conda-meta's version satisfy a parsed dependency pin?

    parse_pins stores '==<v>' for exact pins (conda `name==v`) and the
    bare version for single-'=' pins (`name=v`, fuzzy VersionSpec
    `<v>.*`; `name=v=b` audits the version part). conda's own VersionSpec
    decides when importable (host env-prebuild runs conda's python);
    otherwise the conservative fallback above is used. Invalid specs fail
    closed rather than falling through to the fallback.
    """
    p = pin.strip().lower()
    h = have.strip().lower()
    if not p:
        return True
    exact = p.startswith("==")
    body = p[2:] if exact else p
    if not body:
        return True
    cls = _conda_version_spec_class()
    if cls is not None:
        if body.endswith("*"):
            spec_text = body
        else:
            spec_text = body if exact else body + ".*"
        try:
            return bool(cls(spec_text).match(h))
        except Exception:
            return False
    return _fallback_matches(p, have)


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
            # `==` exact pins keep their operator; single `=` (including
            # name=version=build, where the build after the second '=' is
            # stripped) is fuzzy. Versions keep '-' verbatim: 1.4.4-0,
            # 1.0-rc1, 2020-01-01 are valid conda version strings.
            r"-\s*(?:[A-Za-z0-9_.-]+::)?([A-Za-z0-9_.-]+)\s*"
            r"(?:(==|=)\s*([0-9A-Za-z*][^= \t#]*))?",
            item,
        )
        if m and m.group(1) and m.group(1).lower() != "pip":
            op = m.group(2) or ""
            ver = (m.group(3) or "").lower()
            pins[m.group(1).lower()] = (
                ("==" + ver) if op == "==" and ver else ver)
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
    for name, ver in pins.items():
        if name not in have:
            return False
        if not _version_matches(ver, have[name]):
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
