"""Executable rating policy: evidence in, one ladder rung out."""
from __future__ import annotations

from dataclasses import dataclass

RATINGS = ("live-verified", "verified", "dry-run-verified", "community")


@dataclass(frozen=True)
class RatingInputs:
    health: str
    registry_rating: str
    origin: str
    maintainer: str | None
    review: str | None
    attested_surface_ok: bool
    live_valid: bool


@dataclass(frozen=True)
class Rating:
    value: str
    reason: str


def derive_rating(inputs: RatingInputs) -> Rating:
    if inputs.health == "failing":
        return Rating("community", "a fleet check failed")
    if inputs.health == "unknown":
        return Rating(inputs.registry_rating, "checks unknown; last committed rating")

    review_ok = (
        inputs.review == "fidelity"
        if inputs.origin == "port"
        else inputs.review in ("fidelity", "maintainer")
    )
    attested = inputs.attested_surface_ok and review_ok
    role_ok = inputs.maintainer == "community-team" and review_ok
    # Live evidence is itself bound to the current surface (and is published
    # automatically by the bench). A repository-level maintainer/review
    # record is enough provenance for the live-tested tier; a stale surface
    # only blocks the non-live Verified tier until the attestation is
    # refreshed after review.
    if inputs.live_valid and role_ok:
        return Rating("live-verified", "live evidence matches the current surface")
    if attested and inputs.maintainer == "community-team":
        return Rating("verified", "attested review matches the current surface")
    if inputs.maintainer == "community-team":
        return Rating("dry-run-verified", "community-team maintained; checks pass")
    return Rating("community", "author-maintained or unattested")
