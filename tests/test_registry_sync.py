from __future__ import annotations

import pathlib
import types

import pytest

import scripts.sync_registry as sync_mod
from scripts.fleet.security import validate_name, validate_repo_url
from scripts.sync_registry import (EDITORIAL_FIELDS, apply_fleet_rating,
                                  merge_metadata, sync_registry)
from tests.helpers import write_json

HEAD = "a" * 40
STALE_HEAD = "b" * 40


def _mini_entry(**extra):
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
    entry.update(extra)
    return entry


def _mini_metadata(**extra):
    metadata = {
        "name": "oxo-flow-mini",
        "title": "Mini",
        "description": "d",
        "origin": "original",
        "repo_url": "https://github.com/oxo-flow-community/oxo-flow-mini",
        "rule_count": 10,
    }
    metadata.update(extra)
    return metadata


def _patch_metadata(monkeypatch, metadata, head):
    monkeypatch.setattr(sync_mod, "_metadata_offline",
                        lambda root, name: (metadata, head, "main"))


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


def test_fleet_surface_rule_count_overrides_stale_metadata(tmp_path, monkeypatch):
    entry = _mini_entry()
    metadata = _mini_metadata()
    _patch_metadata(monkeypatch, metadata, HEAD)
    fleet = {"entries": [{
        "name": "oxo-flow-mini",
        "head": {"sha": HEAD},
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


def test_stale_fleet_snapshot_does_not_override_fresh_metadata(tmp_path, monkeypatch):
    # Regression for #216: a fleet snapshot at a previous eager head
    # (rule_count 90) clobbered fresh metadata at the new head (93 rules,
    # 93 scope entries).
    scope = [f"rule_{i}" for i in range(93)]
    entry = _mini_entry(rule_count=90, scope=scope[:90])
    metadata = _mini_metadata(rule_count=93, scope=scope)
    _patch_metadata(monkeypatch, metadata, HEAD)
    fleet = {"entries": [{
        "name": "oxo-flow-mini",
        "head": {"sha": STALE_HEAD},
        "surface": {"version": 1, "hash": "sha256:old", "rule_count": 90},
        "rating": {"derived": "community"},
    }]}
    attestations = {
        "policy": "active",
        "entries": {"oxo-flow-mini": {"approved_rating": "community"}},
    }
    synced, _ = sync_registry(
        [entry], metadata_root=tmp_path / "meta", fleet=fleet,
        attestations=attestations, policy="active")
    assert synced[0]["rule_count"] == 93
    assert len(synced[0]["scope"]) == 93
    assert synced[0]["repo_head"] == {"sha": HEAD, "ref": "main"}
    # The stale snapshot's derived rating must not apply either.
    assert synced[0]["rating"] == "verified"


@pytest.mark.parametrize("fleet_extra, fresh_head", [
    ({}, HEAD),                          # fleet entry has no head field
    ({"head": {"sha": None}}, HEAD),     # fleet head unknown
    ({"head": {"sha": HEAD}}, None),     # synced repo head unavailable
])
def test_fleet_without_matching_head_keeps_fresh_metadata(
        tmp_path, monkeypatch, fleet_extra, fresh_head):
    entry = _mini_entry(rule_count=90)
    metadata = _mini_metadata(rule_count=93)
    _patch_metadata(monkeypatch, metadata, fresh_head)
    fleet_entry = {
        "name": "oxo-flow-mini",
        "surface": {"rule_count": 90},
        "rating": {"derived": "community"},
        **fleet_extra,
    }
    attestations = {
        "policy": "active",
        "entries": {"oxo-flow-mini": {"approved_rating": "community"}},
    }
    synced, _ = sync_registry(
        [entry], metadata_root=tmp_path / "meta",
        fleet={"entries": [fleet_entry]}, attestations=attestations,
        policy="active")
    assert synced[0]["rule_count"] == 93
    assert synced[0]["rating"] == "verified"


def test_matching_fleet_head_applies_rating(tmp_path, monkeypatch):
    entry = _mini_entry(rating="verified")
    metadata = _mini_metadata()
    _patch_metadata(monkeypatch, metadata, HEAD)
    fleet = {"entries": [{
        "name": "oxo-flow-mini",
        "head": {"sha": HEAD},
        "surface": {"rule_count": 10},
        "rating": {"derived": "dry-run-verified"},
    }]}
    attestations = {
        "policy": "active",
        "entries": {"oxo-flow-mini": {"approved_rating": "dry-run-verified"}},
    }
    synced, _ = sync_registry(
        [entry], metadata_root=tmp_path / "meta", fleet=fleet,
        attestations=attestations, policy="active")
    assert synced[0]["rating"] == "dry-run-verified"


def test_removing_fleet_head_gate_reintroduces_stale_override(tmp_path):
    """Mutation self-test: dropping the head gate makes the stale case fail."""
    source = pathlib.Path(sync_mod.__file__).read_text()
    mutated_source = source.replace("_fleet_matches_head(fleet_entry, head)",
                                    "True")
    assert mutated_source != source, "fleet head gate call missing from sync_registry"
    module = types.ModuleType("sync_registry_mutated")
    module.__file__ = sync_mod.__file__
    exec(compile(mutated_source, sync_mod.__file__, "exec"), module.__dict__)
    entry = _mini_entry(rule_count=90)
    metadata = _mini_metadata(rule_count=93)
    module._metadata_offline = lambda root, name: (metadata, HEAD, "main")
    fleet = {"entries": [{
        "name": "oxo-flow-mini",
        "head": {"sha": STALE_HEAD},
        "surface": {"rule_count": 90},
        "rating": {"derived": "verified"},
    }]}
    mutated, _ = module.sync_registry(
        [entry], metadata_root=tmp_path / "meta", fleet=fleet)
    assert mutated[0]["rule_count"] == 90
    assert mutated[0]["rule_count"] != 93
