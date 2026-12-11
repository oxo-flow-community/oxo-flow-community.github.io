from __future__ import annotations

from scripts.fleet.attestations import seed_attestation, valid_attestation
from scripts.fleet.surface import Surface


def _surface() -> Surface:
    return Surface(1, "sha256:" + "c" * 64, ("main.oxoflow",))


def test_seed_table_roles():
    surface = _surface()
    commit = "a" * 40
    assert seed_attestation("oxo-flow-rnaseq", "port", "verified", surface,
                            "2026-12-11", commit)["maintainer"] == "community-team"
    assert seed_attestation("oxo-flow-erv", "port", "dry-run-verified", surface,
                            "2026-12-11", commit)["review"] is None
    assert seed_attestation("oxo-flow-venus", "original", "community", surface,
                            "2026-12-11", commit)["maintainer"] == "author"
    assert seed_attestation("oxo-flow-circrna", "original", "live-verified",
                            surface, "2026-12-11", commit)["review"] == "maintainer"


def test_live_verified_seed_has_legacy_marker():
    seeded = seed_attestation("oxo-flow-mag", "port", "live-verified", _surface(),
                              "2026-12-11", "a" * 40)
    assert seeded["legacy_live"]["note"]
    assert seeded["reviewed_commit"] == "a" * 40


def test_approved_rating_equals_registry_in_shadow():
    seeded = seed_attestation("oxo-flow-venus", "original", "community",
                              _surface(), "2026-12-11", "a" * 40)
    assert seeded["approved_rating"] == "community"
    assert seeded["maintainer"] == "author"


def make_attestations(tmp_path, surface: Surface) -> dict:
    return {
        "schema_version": 1,
        "policy": "shadow",
        "entries": {
            "oxo-flow-mini": {
                "maintainer": "community-team",
                "review": "fidelity",
                "surface_version": surface.version,
                "surface_hash": surface.hash,
                "reviewed_at": "2026-12-11",
                "reviewer": "tester",
                "source": {"tag": "1.0", "sha": "a" * 40},
                "approved_rating": "verified",
            }
        },
    }


def test_valid_attestation_accepts_matching_surface(tmp_path, surface):
    att = make_attestations(tmp_path, surface)
    assert valid_attestation(att, "oxo-flow-mini", surface)["approved_rating"] == "verified"


def test_valid_attestation_rejects_surface_mismatch(tmp_path, surface):
    att = make_attestations(tmp_path, surface)
    other = Surface(1, "sha256:" + "0" * 64, ())
    assert valid_attestation(att, "oxo-flow-mini", other) is None


def test_valid_attestation_returns_none_for_unknown_entry(tmp_path, surface):
    att = make_attestations(tmp_path, surface)
    assert valid_attestation(att, "nope", surface) is None
