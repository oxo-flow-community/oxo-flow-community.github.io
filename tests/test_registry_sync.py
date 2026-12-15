from __future__ import annotations

from scripts.fleet.security import validate_name, validate_repo_url
from scripts.sync_registry import (EDITORIAL_FIELDS, apply_fleet_rating,
                                  merge_metadata, sync_registry)
from tests.helpers import write_json


def test_merge_updates_derived_and_preserves_editorial():
    entry = {"name": "x", "title": "old", "domain": "d", "tags": ["a"],
             "created": "2026-08-15", "rating": "verified"}
    meta = {"name": "x", "title": "new", "description": "d", "origin": "port",
            "domain": "other", "tags": ["b"], "created": "1999-01-01",
            "rule_count": 5, "tools": ["t"]}
    merged, warnings = merge_metadata(entry, meta)
    assert merged["title"] == "new"
    assert merged["rule_count"] == 5
    assert merged["domain"] == "d"
    assert merged["tags"] == ["a"]
    assert merged["created"] == "2026-08-15"
    assert warnings == []


def test_merge_preserves_missing_field():
    entry = {"name": "x", "tools": ["old"]}
    merged, warnings = merge_metadata(entry, {"name": "x"})
    assert merged["tools"] == ["old"]
    assert "tools: missing from metadata.json" in warnings


def test_merge_is_idempotent():
    entry = {"name": "x", "title": "old", "domain": "d"}
    meta = {"name": "x", "title": "new", "description": "d"}
    once, _ = merge_metadata(entry, meta)
    twice, warnings = merge_metadata(once, meta)
    assert twice == once
    assert warnings == []


def test_rating_is_not_copied_from_metadata():
    entry = {"name": "x", "rating": "verified"}
    merged, _ = merge_metadata(entry, {"name": "x", "rating": "community"})
    assert merged["rating"] == "verified"


def test_live_profile_is_editorial_and_preserved():
    assert "live_profile" in EDITORIAL_FIELDS
    entry = {"name": "x", "live_profile": {"summary": "live run used fixture args"}}
    merged, warnings = merge_metadata(
        entry, {"name": "x", "live_profile": {"summary": "metadata value"}})
    assert merged["live_profile"] == {"summary": "live run used fixture args"}
    assert warnings == []


def test_security_validators_reject_injection():
    assert validate_name("oxo-flow-rnaseq")
    assert not validate_name("../evil")
    assert validate_repo_url("https://github.com/o/r")
    assert not validate_repo_url("javascript:alert(1)//github.com/o/r")
    assert not validate_repo_url("ext::sh -c 'id' github.com/o/r")


def test_sync_is_idempotent_and_skips_invalid_identity(tmp_path):
    entry = {
        "name": "oxo-flow-mini",
        "title": "old",
        "description": "d",
        "origin": "original",
        "repo_url": "https://github.com/oxo-flow-community/oxo-flow-mini",
        "rating": "verified",
        "domain": "d",
    }
    meta_dir = tmp_path / "meta" / "oxo-flow-mini"
    write_json(meta_dir / "metadata.json", {
        "name": "oxo-flow-mini",
        "title": "new",
        "description": "d",
        "origin": "original",
        "repo_url": "https://github.com/oxo-flow-community/oxo-flow-mini",
    })
    once, changes = sync_registry([entry], metadata_root=tmp_path / "meta")
    assert once[0]["title"] == "new"
    assert changes

    twice, changes2 = sync_registry(once, metadata_root=tmp_path / "meta")
    assert twice == once
    assert changes2 == []

    write_json(meta_dir / "metadata.json", {"name": "oxo-flow-mini",
                                           "title": "new"})
    skipped, changes3 = sync_registry([entry], metadata_root=tmp_path / "meta")
    assert skipped[0] == entry
    assert "not synced" in " ".join(changes3)


def test_fleet_rating_only_on_approved_match():
    assert apply_fleet_rating("verified", "community", "verified", "active") == "verified"
    assert apply_fleet_rating("verified", "community", "community", "active") == "community"
    assert apply_fleet_rating("verified", "community", "community", "shadow") == "verified"


def test_fleet_surface_rule_count_overrides_stale_metadata(tmp_path):
    entry = {
        "name": "oxo-flow-mini",
        "title": "Mini",
        "description": "d",
        "origin": "original",
        "repo_url": "https://github.com/oxo-flow-community/oxo-flow-mini",
        "rating": "verified",
        "domain": "d",
        "rule_count": 10,
    }
    meta_dir = tmp_path / "meta" / "oxo-flow-mini"
    write_json(meta_dir / "metadata.json", {
        "name": "oxo-flow-mini",
        "title": "Mini",
        "description": "d",
        "origin": "original",
        "repo_url": "https://github.com/oxo-flow-community/oxo-flow-mini",
        "rule_count": 10,
    })
    fleet = {"entries": [{
        "name": "oxo-flow-mini",
        "surface": {"rule_count": 12},
        "rating": {"derived": "verified"},
    }]}
    attestations = {
        "policy": "active",
        "entries": {"oxo-flow-mini": {"approved_rating": "verified"}},
    }
    synced, _ = sync_registry(
        [entry], metadata_root=tmp_path / "meta", fleet=fleet,
        attestations=attestations, policy="active")
    assert synced[0]["rule_count"] == 12
