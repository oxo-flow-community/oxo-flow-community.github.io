"""Fleet-store evidence: verification without touching workflow repos."""
from __future__ import annotations

import hashlib
import json
import pathlib

from scripts.fleet.evidence import load_live_store
from scripts.fleet.surface import compute_surface
from tests.helpers import healthy_report

PAIR = {
    "schema_version": 1,
    "surface_version": 1,
    "exit": 0,
    "engine": "0.35.0",
    "date": "2026-12-13",
    "operator": "oxo-bench-fleet",
}


def _stage(store: pathlib.Path, repo: str, repo_tree: pathlib.Path,
           surface_hash: str, *, report_body: bytes | None = None) -> None:
    dest = store / repo / "evidence" / "live"
    if report_body is None:
        report_body = (json.dumps(healthy_report()) + "\n").encode("utf-8")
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


def test_reader_path_matches_publisher_layout(tmp_path):
    """The publisher writes <branch>/evidence/<repo>/evidence/live/…; the
    fleet reader must verify under exactly that subtree. Regression for the
    reviewer-found root mismatch (store evidence was never consumed)."""
    branch_root = tmp_path / "store"  # archive root of the evidence branch
    _stage(branch_root / "evidence", "oxo-flow-x", tmp_path, "sha256:cc4c3d9b")
    from scripts.fleet.surface import Surface
    s = Surface(version=1, hash="sha256:cc4c3d9b", files=())
    live = load_live_store(branch_root / "evidence", "oxo-flow-x", s)
    assert live["state"] == "valid"


def test_store_rejects_contaminated_report_even_with_matching_hash(tmp_path):
    store = tmp_path / "store"
    bad = healthy_report()
    bad["sections"][1]["content"]["rows"].append(
        ["stale::failed", "failed", "-", "1"])
    _stage(store, "oxo-flow-x", tmp_path, "sha256:cc4c3d9b",
           report_body=json.dumps(bad).encode("utf-8"))
    from scripts.fleet.surface import Surface
    s = Surface(version=1, hash="sha256:cc4c3d9b", files=())
    assert load_live_store(store, "oxo-flow-x", s)["state"] == "stale"


def test_store_rejects_malformed_report_json(tmp_path):
    store = tmp_path / "store"
    _stage(store, "oxo-flow-x", tmp_path, "sha256:cc4c3d9b",
           report_body=b"{not valid json")
    from scripts.fleet.surface import Surface
    s = Surface(version=1, hash="sha256:cc4c3d9b", files=())
    assert load_live_store(store, "oxo-flow-x", s)["state"] == "stale"


def _load_publisher():
    import importlib.util
    path = (pathlib.Path(__file__).resolve().parents[1]
            / "scripts/live-test/publish-evidence.py")
    spec = importlib.util.spec_from_file_location("publish_evidence", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_store_publish_first_time_and_idempotent(tmp_path, monkeypatch):
    """--store must work on a fresh remote (no evidence branch) and be
    idempotent on re-publish — the reviewer found both broken."""
    import subprocess

    bare = tmp_path / "remote.git"
    subprocess.run(["git", "init", "--quiet", "--bare", str(bare)],
                   check=True)
    site = tmp_path / "site"
    subprocess.run(["git", "init", "--quiet", str(site)], check=True)
    subprocess.run(["git", "-C", str(site), "remote", "add", "origin",
                    str(bare)], check=True)
    repo_dir = tmp_path / "wf"
    (repo_dir / "evidence" / "live").mkdir(parents=True)
    (repo_dir / "evidence" / "live" / "1-abc.json").write_text("{}\n")
    report = repo_dir / "report.json"
    report.write_text("report\n")

    mod = _load_publisher()
    from scripts.fleet.surface import Surface

    def fake_surface(_p):
        return Surface(version=1, hash="sha256:cc4c3d9b", files=())

    def fake_build(**_kwargs):
        return ({"surface_hash": "sha256:cc4c3d9b"}, report)

    monkeypatch.setattr(mod, "compute_surface", fake_surface)
    monkeypatch.setattr(mod, "build_evidence", fake_build)
    argv = ["--repo-dir", str(repo_dir), "--commit", "abc",
            "--engine-version", "0.35.0", "--report", str(report),
            "--operator", "test", "--store", "--site-checkout", str(site)]
    assert mod.main(argv) == 0
    listed = subprocess.run(
        ["git", "-C", str(bare), "ls-tree", "-r", "--name-only", "evidence"],
        capture_output=True, text=True, check=True).stdout
    assert "evidence/wf/evidence/live/1-abc.json" in listed
    assert mod.main(argv) == 0  # idempotent re-publish


def test_store_publish_cleans_temp_dir_on_all_paths(tmp_path, monkeypatch):
    """Every --store invocation must remove its evidence-pub-* checkout,
    including the idempotent early return and a failed push."""
    import subprocess

    temp_root = tmp_path / "temp"
    temp_root.mkdir()
    bare = tmp_path / "remote.git"
    subprocess.run(["git", "init", "--quiet", "--bare", str(bare)],
                   check=True)
    site = tmp_path / "site"
    subprocess.run(["git", "init", "--quiet", str(site)], check=True)
    subprocess.run(["git", "-C", str(site), "remote", "add", "origin",
                    str(bare)], check=True)
    repo_dir = tmp_path / "wf"
    (repo_dir / "evidence" / "live").mkdir(parents=True)
    (repo_dir / "evidence" / "live" / "1-abc.json").write_text("{}\n")
    report = repo_dir / "report.json"
    report.write_text("report\n")

    mod = _load_publisher()
    from scripts.fleet.surface import Surface
    monkeypatch.setattr(
        mod, "compute_surface",
        lambda _p: Surface(version=1, hash="sha256:cc4c3d9b", files=()))
    monkeypatch.setattr(
        mod, "build_evidence",
        lambda **_kwargs: ({"surface_hash": "sha256:cc4c3d9b"}, report))
    monkeypatch.setattr(mod.tempfile, "tempdir", str(temp_root))
    argv = ["--repo-dir", str(repo_dir), "--commit", "abc",
            "--engine-version", "0.35.0", "--report", str(report),
            "--operator", "test", "--store", "--site-checkout", str(site)]
    assert mod.main(argv) == 0
    assert list(temp_root.iterdir()) == []
    assert mod.main(argv) == 0  # idempotent early return
    assert list(temp_root.iterdir()) == []

    broken = tmp_path / "broken-site"
    subprocess.run(["git", "init", "--quiet", str(broken)], check=True)
    subprocess.run(["git", "-C", str(broken), "remote", "add", "origin",
                    str(tmp_path / "missing.git")], check=True)
    bad_argv = [str(broken) if arg == str(site) else arg for arg in argv]
    failed = False
    try:
        mod.main(bad_argv)
    except subprocess.CalledProcessError:
        failed = True
    assert failed, "expected the missing-remote push to fail"
    assert list(temp_root.iterdir()) == []
