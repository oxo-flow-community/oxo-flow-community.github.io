"""Registry loading and repository identity helpers."""
from __future__ import annotations

import json
import pathlib
from urllib.parse import urlparse

from scripts.fleet.security import validate_repo_url


def load_registry(path: pathlib.Path | str) -> list[dict]:
    return json.loads(pathlib.Path(path).read_text())


def registry_by_name(entries: list[dict]) -> dict[str, dict]:
    return {entry["name"]: entry for entry in entries}


def repo_slug(repo_url: str) -> str:
    if not validate_repo_url(repo_url):
        raise ValueError(f"unsafe repository URL: {repo_url!r}")
    parts = [part for part in urlparse(repo_url).path.split("/") if part]
    if len(parts) < 2:
        raise ValueError(f"repository URL has no owner/name: {repo_url!r}")
    return f"{parts[0]}/{parts[1]}"
