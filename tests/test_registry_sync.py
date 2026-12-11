from __future__ import annotations

from scripts.fleet.security import validate_name, validate_repo_url
from scripts.sync_registry import apply_fleet_rating, merge_metadata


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


def test_security_validators_reject_injection():
    assert validate_name("oxo-flow-rnaseq")
    assert not validate_name("../evil")
    assert validate_repo_url("https://github.com/o/r")
    assert not validate_repo_url("javascript:alert(1)//github.com/o/r")
    assert not validate_repo_url("ext::sh -c 'id' github.com/o/r")


def test_fleet_rating_only_on_approved_match():
    assert apply_fleet_rating("verified", "community", "verified", "active") == "verified"
    assert apply_fleet_rating("verified", "community", "community", "active") == "community"
    assert apply_fleet_rating("verified", "community", "community", "shadow") == "verified"
