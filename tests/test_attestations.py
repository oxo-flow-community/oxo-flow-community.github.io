from __future__ import annotations

from scripts.fleet.attestations import valid_attestation
from scripts.fleet.surface import Surface
from tests.helpers import write_json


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
