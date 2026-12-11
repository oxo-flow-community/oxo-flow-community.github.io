"""Assemble the machine-readable status entries and fleet aggregate."""
from __future__ import annotations

from scripts.fleet.checks import Checks, check_payload
from scripts.fleet.rating import Rating
from scripts.fleet.surface import Surface

STATUS_SCHEMA_VERSION = 1


def build_entry_status(
    *,
    name: str,
    repo_url: str,
    entry: str,
    entry_source: str,
    head: dict,
    engine: dict,
    checks: Checks,
    surface: Surface | None,
    info: dict | None,
    upstream: dict,
    live: dict,
    rating: Rating,
    registry_rating: str,
    repo_ci: dict,
    engine_compat: dict | None,
    checked_at: str,
) -> dict:
    surface_payload = None
    if surface is not None:
        surface_payload = {
            "version": surface.version,
            "hash": surface.hash,
            "rule_count": (info or {}).get("rule_count"),
        }
    return {
        "schema_version": STATUS_SCHEMA_VERSION,
        "name": name,
        "repo_url": repo_url,
        "entry": entry,
        "entry_source": entry_source,
        "head": head,
        "checked_at": checked_at,
        "engine": engine,
        "engine_compat": engine_compat,
        "checks": {
            "validate": check_payload(checks.validate),
            "lint": check_payload(checks.lint, errors=checks.errors,
                                  warnings=checks.warnings),
            "dry_run": check_payload(checks.dry_run),
            "repo_ci": repo_ci,
        },
        "surface": surface_payload,
        "upstream": upstream,
        "live": live,
        "rating": {
            "registry": registry_rating,
            "derived": rating.value,
            "reason": rating.reason,
            "derived_at": checked_at,
        },
        "health": checks.health,
    }


def build_fleet(entries: list[dict], *, generated_at: str, engine: dict) -> dict:
    return {
        "schema_version": STATUS_SCHEMA_VERSION,
        "generated_at": generated_at,
        "engine": engine,
        "entries": entries,
    }
