from __future__ import annotations

from scripts.fleet.status import build_entry_status, build_fleet
from tests.helpers import _entry_kwargs


def test_entry_status_has_schema_and_rating_pair(sample_status_entry):
    entry = sample_status_entry
    assert entry["schema_version"] == 1
    assert entry["rating"]["registry"] == "verified"
    assert entry["rating"]["derived"] in ("verified", "live-verified")
    assert entry["health"] == "ok"
    assert entry["engine"]["asset_sha256"]
    assert entry["surface"]["rule_count"] == 2
    assert entry["checks"]["validate"]["at"]


def test_entry_status_without_surface_serializes_null():
    entry = build_entry_status(**_entry_kwargs({}, surface=None))
    assert entry["surface"] is None


def test_fleet_shape():
    fleet = build_fleet([], generated_at="2026-12-11T05:00:00Z",
                        engine={"version": "0.31.0"})
    assert fleet["schema_version"] == 1
    assert fleet["entries"] == []
    assert fleet["generated_at"] == "2026-12-11T05:00:00Z"
