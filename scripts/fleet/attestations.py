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


def seed_attestation(name: str, origin: str, registry_rating: str,
                     surface: Surface, reviewed_at: str,
                     reviewed_commit: str,
                     source: dict | None = None) -> dict:
    if registry_rating == "community":
        maintainer, review, approved = "author", None, "community"
    elif registry_rating == "dry-run-verified":
        maintainer, review, approved = "community-team", None, "dry-run-verified"
    elif origin == "port":
        maintainer, review, approved = ("community-team", "fidelity",
                                        registry_rating)
    else:
        maintainer, review, approved = ("community-team", "maintainer",
                                        registry_rating)
    entry = {
        "maintainer": maintainer,
        "review": review,
        "surface_version": surface.version,
        "surface_hash": surface.hash,
        "reviewed_at": reviewed_at,
        "reviewed_commit": reviewed_commit,
        "approved_rating": approved,
    }
    if source:
        entry["source"] = source
    if registry_rating == "live-verified":
        entry["legacy_live"] = {
            "date": None,
            "engine": None,
            "note": "pre-evidence-schema campaign; re-test pending",
        }
    return entry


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
