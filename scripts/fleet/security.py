"""Boundary validation for registry names and repository URLs."""
from __future__ import annotations

import re

NAME_RE = re.compile(r"^oxo-flow-[a-z0-9-]+$")
REPO_URL_RE = re.compile(r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
ENTRY_RE = re.compile(
    r"^(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.(?:oxoflow|toml)$")
ENGINE_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


def validate_name(name: str | None) -> bool:
    return bool(NAME_RE.fullmatch(name or ""))


def validate_repo_url(url: str | None) -> bool:
    return bool(REPO_URL_RE.fullmatch(url or ""))


def validate_entry_path(path: str | None) -> bool:
    if not path or ".." in path.split("/"):
        return False
    return bool(ENTRY_RE.fullmatch(path))


def validate_engine_version(version: str | None) -> bool:
    return bool(ENGINE_VERSION_RE.fullmatch(version or ""))
