"""Boundary validation for registry names and repository URLs."""
from __future__ import annotations

import re

NAME_RE = re.compile(r"^oxo-flow-[a-z0-9-]+$")
REPO_URL_RE = re.compile(r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def validate_name(name: str | None) -> bool:
    return bool(NAME_RE.fullmatch(name or ""))


def validate_repo_url(url: str | None) -> bool:
    return bool(REPO_URL_RE.fullmatch(url or ""))
