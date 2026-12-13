"""Fleet-store evidence: verification without touching workflow repos."""
from __future__ import annotations

import hashlib
import json
import pathlib

from scripts.fleet.evidence import load_live_store
from scripts.fleet.surface import compute_surface

PAIR = {
    "schema_version": 1,
    "surface_version": 1,
    "exit": 0,
    "engine": "0.35.0",
    "date": "2026-12-13",
    "operator": "oxo-bench-fleet",
}


def _stage(store: pathlib.Path, repo: str, repo_tree: pathlib.Path,
           surface_hash: str, *, report_body: bytes = b"report-v1") -> None:
    dest = store / repo / "evidence" / "live"
    dest.mkdir(parents=True, exist_ok=True)
    report = dest / "1-abc.report.json"
    report.write_bytes(report_body)
    pair = dict(PAIR, surface_hash=surface_hash,
                report_path="evidence/live/1-abc.report.json",
                report_sha256=hashlib.sha256(report_body).hexdigest())
    (dest / "1-abc.json").write_text(json.dumps(pair, indent=2) + "\n")


def test_store_pair_verifies_without_repo_tree(tmp_path):
    repo_tree = tmp_path / "checkout"  # deliberately absent/empty
    store = tmp_path / "store"
    _stage(store, "oxo-flow-x", repo_tree, "sha256:cc4c3d9b")
    surface = compute_surface(repo_tree)  # same content → same hash? no:
    # compute_surface needs the tree; construct the expected surface directly.
    from scripts.fleet.surface import Surface
    s = Surface(version=1, hash="sha256:cc4c3d9b", files=())
    live = load_live_store(store, "oxo-flow-x", s)
    assert live["state"] == "valid"
    assert live["evidence"]["engine"] == "0.35.0"


def test_store_reports_stale_for_wrong_surface(tmp_path):
    store = tmp_path / "store"
    _stage(store, "oxo-flow-x", tmp_path, "sha256:cc4c3d9b")
    from scripts.fleet.surface import Surface
    s = Surface(version=1, hash="sha256:other", files=())
    live = load_live_store(store, "oxo-flow-x", s)
    assert live["state"] == "stale"


def test_store_report_hash_mismatch_is_not_valid(tmp_path):
    store = tmp_path / "store"
    _stage(store, "oxo-flow-x", tmp_path, "sha256:cc4c3d9b")
    # Tamper the REPORT COPY after publication: the pair's recorded sha no
    # longer matches, so the pair must not verify as valid.
    report = store / "oxo-flow-x" / "evidence" / "live" / "1-abc.report.json"
    report.write_bytes(b"tampered")
    from scripts.fleet.surface import Surface
    s = Surface(version=1, hash="sha256:cc4c3d9b", files=())
    live = load_live_store(store, "oxo-flow-x", s)
    assert live["state"] == "stale"


def test_store_missing_repo_is_missing(tmp_path):
    store = tmp_path / "store"
    store.mkdir()
    from scripts.fleet.surface import Surface
    s = Surface(version=1, hash="sha256:x", files=())
    live = load_live_store(store, "oxo-flow-none", s)
    assert live["state"] == "missing"
