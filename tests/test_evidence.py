from __future__ import annotations

import json
import subprocess
import sys

from scripts.fleet.evidence import load_live
from scripts.fleet.surface import Surface, compute_surface
from tests.helpers import make_mini_repo, make_repo_with_evidence


def test_valid_evidence_requires_matching_surface_and_report(tmp_path):
    repo = make_repo_with_evidence(tmp_path)
    live = load_live(repo, compute_surface(repo), None)
    assert live["state"] == "valid"


def test_surface_mismatch_is_stale(tmp_path):
    repo = make_repo_with_evidence(tmp_path)
    other = Surface(1, "sha256:" + "0" * 64, ())
    assert load_live(repo, other, None)["state"] == "stale"


def test_legacy_marker_is_legacy(tmp_path):
    repo = make_mini_repo(tmp_path)
    surface = compute_surface(repo)
    attestation = {
        "surface_version": 1,
        "surface_hash": surface.hash,
        "legacy_live": {"date": "2026-08-27", "engine": "0.15.0",
                        "note": "pre-schema"},
    }
    assert load_live(repo, surface, attestation)["state"] == "legacy"


def test_tampered_report_hash_is_stale(tmp_path):
    repo = make_repo_with_evidence(tmp_path)
    report = next((repo / "evidence" / "live").glob("*.report.json"))
    report.write_text(report.read_text() + " ")
    assert load_live(repo, compute_surface(repo), None)["state"] == "stale"


def test_missing_engine_or_date_is_stale(tmp_path):
    repo = make_repo_with_evidence(tmp_path)
    evidence = next(path for path in (repo / "evidence" / "live").glob("*.json")
                    if not path.name.endswith(".report.json"))
    data = json.loads(evidence.read_text())
    data.pop("engine")
    data.pop("date")
    evidence.write_text(json.dumps(data))
    assert load_live(repo, compute_surface(repo), None)["state"] == "stale"


def test_missing_schema_version_is_stale(tmp_path):
    repo = make_repo_with_evidence(tmp_path)
    evidence = next(path for path in (repo / "evidence" / "live").glob("*.json")
                    if not path.name.endswith(".report.json"))
    data = json.loads(evidence.read_text())
    data.pop("schema_version")
    evidence.write_text(json.dumps(data))
    assert load_live(repo, compute_surface(repo), None)["state"] == "stale"


def test_publish_evidence_script_runs_directly():
    subprocess.run(
        [sys.executable, "scripts/live-test/publish-evidence.py", "--help"],
        check=True, capture_output=True,
    )
