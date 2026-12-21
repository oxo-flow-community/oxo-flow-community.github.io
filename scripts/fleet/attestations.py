"""Surface-bound review attestations."""
from __future__ import annotations

import copy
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


def attestation_record(attestations: dict, name: str,
                       surface: Surface | None) -> dict | None:
    """Return the attestation entry for its maintainer/review role.

    The role is repository-level provenance (who maintains the workflow and
    how it was reviewed) and survives a surface change; only the surface hash
    is surface-specific. Callers must still use valid_attestation() for any
    claim that requires the reviewed surface itself.
    """
    if surface is None:
        return None
    entry = (attestations.get("entries") or {}).get(name)
    if not entry:
        return None
    if entry.get("surface_version") != surface.version:
        return None
    return entry


def refresh_attestations(attestations: dict, fleet: dict, *,
                         names: list[str] | None = None,
                         reviewed_at: str) -> tuple[dict, list[str]]:
    """Update surface hash/commit fields from a fleet snapshot.

    Intended to be run after a fresh review of the named workflows (or all
    entries when names is None). Role, approved rating and source provenance
    are preserved; an entry without a matching fleet surface is skipped.
    """
    data = copy.deepcopy(attestations)
    entries = data.setdefault("entries", {})
    selected = set(names) if names else None
    updated: list[str] = []
    for item in fleet.get("entries", []):
        name = item.get("name")
        if not name or (selected is not None and name not in selected):
            continue
        entry = entries.get(name)
        surface = item.get("surface") or {}
        head = item.get("head") or {}
        if not entry:
            continue
        hash_value = surface.get("hash")
        version = surface.get("version")
        sha = head.get("sha")
        if not (hash_value and version and sha):
            continue
        if (entry.get("surface_hash") == hash_value
                and entry.get("surface_version") == version
                and entry.get("reviewed_commit") == sha
                and entry.get("reviewed_at") == reviewed_at):
            continue
        entry["surface_version"] = version
        entry["surface_hash"] = hash_value
        entry["reviewed_commit"] = sha
        entry["reviewed_at"] = reviewed_at
        updated.append(name)
    return data, updated
