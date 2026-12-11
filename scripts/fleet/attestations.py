"""Surface-bound review attestations."""
from __future__ import annotations

import json
import pathlib

from scripts.fleet.surface import Surface


def load_attestations(path: pathlib.Path | str | None) -> dict:
    if not path:
        return {"schema_version": 1, "policy": "shadow", "entries": {}}
    file = pathlib.Path(path)
    if not file.is_file():
        return {"schema_version": 1, "policy": "shadow", "entries": {}}
    return json.loads(file.read_text())


def valid_attestation(attestations: dict, name: str,
                      surface: Surface | None) -> dict | None:
    if surface is None:
        return None
    entry = (attestations.get("entries") or {}).get(name)
    if not entry:
        return None
    if entry.get("surface_version") != surface.version:
        return None
    if entry.get("surface_hash") != surface.hash:
        return None
    return entry
