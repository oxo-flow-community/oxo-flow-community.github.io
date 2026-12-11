"""Surface hash: the source-file fingerprint live evidence is bound to."""
from __future__ import annotations

import hashlib
import json
import pathlib
import tomllib
from dataclasses import dataclass

SURFACE_VERSION = 1
EXCLUDED_DIRS = {".git", ".github", "test", "assets", "evidence"}


@dataclass(frozen=True)
class Surface:
    version: int
    hash: str
    files: tuple[str, ...]


def _normalize_text(text: str) -> str:
    lines: list[str] = []
    blank = False
    for line in text.splitlines():
        line = line.rstrip()
        if line.lstrip().startswith("#"):
            continue
        if not line:
            if blank:
                continue
            blank = True
        else:
            blank = False
        lines.append(line)
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def _included(rel: pathlib.PurePath) -> bool:
    if any(part in EXCLUDED_DIRS for part in rel.parts[:-1]):
        return False
    if rel.suffix == ".oxoflow":
        return True
    if rel.parts and rel.parts[0] == "envs":
        return not (rel.name.startswith("README") or rel.suffix == ".md")
    return False


def _digest(path: pathlib.Path, rel: pathlib.PurePath) -> tuple[str, bool]:
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return hashlib.sha256(raw).hexdigest(), False
    if rel.suffix == ".oxoflow":
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            return hashlib.sha256(_normalize_text(text).encode()).hexdigest(), True
        canonical = json.dumps(data, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode()).hexdigest(), False
    return hashlib.sha256(_normalize_text(text).encode()).hexdigest(), False


def compute_surface(repo_dir: pathlib.Path) -> Surface:
    repo_dir = pathlib.Path(repo_dir)
    entries: list[dict] = []
    files: list[str] = []
    for path in sorted(repo_dir.rglob("*"), key=lambda p: p.as_posix()):
        if not path.is_file():
            continue
        rel = path.relative_to(repo_dir)
        if not _included(rel):
            continue
        digest, text_fallback = _digest(path, rel)
        entry = {"path": rel.as_posix(), "sha256": digest}
        if text_fallback:
            entry["text_fallback"] = True
        entries.append(entry)
        files.append(rel.as_posix())
    manifest = {"surface_version": SURFACE_VERSION, "files": entries}
    data = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    return Surface(
        SURFACE_VERSION,
        "sha256:" + hashlib.sha256(data).hexdigest(),
        tuple(files),
    )
