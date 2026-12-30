from __future__ import annotations

import json
import subprocess
import sys

import pytest

from scripts.fleet.evidence import (
    build_evidence,
    load_live,
    report_is_clean,
    report_problems,
)
from scripts.fleet.surface import Surface, compute_surface
from tests.helpers import (
    healthy_report,
    make_mini_repo,
    make_repo_with_evidence,
)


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


# --- report cleanliness -------------------------------------------------

def test_report_validator_accepts_healthy_and_skipped_rows(tmp_path):
    payload = healthy_report(skipped=True)
    assert report_problems(payload) == []
    assert report_is_clean(payload)
    path = tmp_path / "report.json"
    path.write_text(json.dumps(payload))
    assert report_problems(path) == []
    # Optional sections may be absent; only Execution Status is required.
    minimal = {
        "sections": [{
            "title": "Execution Status",
            "content": {
                "headers": ["Rule", "Status", "Wall Time", "Exit Code"],
                "rows": [["only::rule", "success", "0.1s", "0"]],
            },
        }]
    }
    assert report_is_clean(minimal)
    # Raw JSON text is accepted like a path/dict.
    assert report_is_clean(json.dumps(payload))
    # Explicit non-failure wording is tolerated.
    payload["sections"][0]["content"]["items"][0]["value"] = \
        "No failures recorded"
    assert report_is_clean(payload)
    payload["sections"][0]["content"]["items"][0]["value"] = \
        "0 failed, 3 succeeded"
    assert report_is_clean(payload)


@pytest.mark.parametrize("status", [
    "failed", "error", "cancelled", "canceled", "running", "pending",
])
def test_report_validator_rejects_non_success_task_status(status):
    payload = healthy_report()
    payload["sections"][1]["content"]["rows"].append(
        ["bad::rule", status, "-", "1"])
    problems = report_problems(payload)
    assert problems and not report_is_clean(payload)
    assert any(status in problem for problem in problems)


def test_report_validator_rejects_nonzero_exit_for_success_task():
    payload = healthy_report()
    payload["sections"][1]["content"]["rows"][0][3] = "2"
    problems = report_problems(payload)
    assert any("nonzero exit" in problem for problem in problems)


def test_report_validator_rejects_dashboard_pipeline_failures():
    payload = healthy_report()
    item = payload["sections"][0]["content"]["items"][0]
    item["value"] = "4 failed, 156 succeeded"  # keep status=info
    assert any("Pipeline Status" in p for p in report_problems(payload))
    item["value"] = "156 succeeded"
    item["status"] = "warn"
    assert any("failure status" in p for p in report_problems(payload))
    item["status"] = "info"
    item["description"] = "4 tasks failed"
    assert any("description" in p for p in report_problems(payload))


def test_report_validator_rejects_failure_diagnosis_subsections_and_text():
    payload = healthy_report()
    payload["sections"].append({
        "title": "Failure Diagnosis",
        "id": "failure-diagnosis",
        "content": {"type": "Text", "text": "1 rule failed."},
        "subsections": [{"title": "align::x", "content": {}}],
    })
    problems = report_problems(payload)
    assert any("subsection" in p for p in problems)
    assert any("reports failure" in p for p in problems)
    payload["sections"][-1]["subsections"] = []
    assert any("reports failure" in p for p in report_problems(payload))


def test_report_validator_rejects_nonempty_top_level_failed_rules():
    payload = healthy_report()
    payload["failed_rules"] = ["peaks::macs3_callpeak_C1_REP1"]
    assert any("failed_rules" in p for p in report_problems(payload))
    payload["failed_rules"] = []
    assert report_is_clean(payload)


@pytest.mark.parametrize("body", [
    "{not json",
    "[]",
    '{"rules": []}',
    '{"sections": {}}',
    json.dumps({"sections": [{"title": "Execution Status",
                              "content": {"headers": ["Rule"],
                                          "rows": []}}]}),
])
def test_report_validator_fails_closed_on_malformed_report(tmp_path, body):
    path = tmp_path / "bad.json"
    path.write_text(body)
    problems = report_problems(path)
    assert problems and not report_is_clean(path)
    # Direct non-object / missing values also fail closed.
    assert not report_is_clean([])  # type: ignore[arg-type]


def test_contaminated_report_with_rehashed_pair_is_stale(tmp_path):
    """Mutation check: the old validator accepted this pair (schema, surface,
    exit 0, valid report SHA) — report content must now reject it."""
    repo = make_repo_with_evidence(tmp_path)
    live_dir = repo / "evidence" / "live"
    report = next(live_dir.glob("*.report.json"))
    bad = healthy_report()
    bad["sections"][1]["content"]["rows"].append(
        ["stale::failed", "failed", "-", "1"])
    report.write_text(json.dumps(bad))
    pair_path = next(path for path in live_dir.glob("*.json")
                     if not path.name.endswith(".report.json"))
    import hashlib
    pair = json.loads(pair_path.read_text())
    pair["report_sha256"] = hashlib.sha256(report.read_bytes()).hexdigest()
    pair_path.write_text(json.dumps(pair))
    assert load_live(repo, compute_surface(repo), None)["state"] == "stale"


def test_build_evidence_rejects_contaminated_report(tmp_path):
    repo = make_mini_repo(tmp_path)
    surface = compute_surface(repo)
    bad = healthy_report()
    bad["failed_rules"] = ["stale::rule"]
    report = tmp_path / "bad-report.json"
    report.write_text(json.dumps(bad))
    with pytest.raises(ValueError, match="failure-free"):
        build_evidence(
            repo_dir=repo, surface=surface, commit="a" * 40,
            engine="0.35.1", date="2026-12-22", fixture="test/fixtures",
            report_path=report, operator="tester")
    assert not (repo / "evidence").exists()


def test_build_evidence_accepts_healthy_report(tmp_path):
    repo = make_mini_repo(tmp_path)
    surface = compute_surface(repo)
    report = tmp_path / "good-report.json"
    report.write_text(json.dumps(healthy_report(skipped=True)))
    data, dest = build_evidence(
        repo_dir=repo, surface=surface, commit="a" * 40,
        engine="0.35.1", date="2026-12-22", fixture="test/fixtures",
        report_path=report, operator="tester")
    assert data["exit"] == 0 and dest.is_file()
    live = load_live(repo, surface, None)
    assert live["state"] == "valid"
    # Additive visibility metadata derived from the report's skipped rows.
    assert data["skipped"] == 1
    assert data["skipped_rules"] == ["qc::optional"]
    assert live["evidence"]["skipped"] == 1
    assert live["evidence"]["skipped_rules"] == ["qc::optional"]


def test_evidence_without_skip_metadata_stays_valid_and_summary_shaped(
        tmp_path):
    """Old evidence pairs predate the additive skip fields: they must stay
    valid and their summary must not grow null keys."""
    from scripts.fleet.evidence import _summary, report_skipped

    repo = make_repo_with_evidence(tmp_path)
    surface = compute_surface(repo)
    live = load_live(repo, surface, None)
    assert live["state"] == "valid"
    assert "skipped" not in live["evidence"]
    assert "skipped_rules" not in live["evidence"]
    # New healthy report without skipped rows also omits the fields.
    report = tmp_path / "plain.json"
    report.write_text(json.dumps(healthy_report()))
    data, _ = build_evidence(
        repo_dir=repo, surface=surface, commit="a" * 40,
        engine="0.35.1", date="2026-12-22", fixture="test/fixtures",
        report_path=report, operator="tester")
    assert "skipped" not in data and "skipped_rules" not in data
    # report_skipped fails open to count 0 on malformed input and counts
    # duplicate/extra skipped rows while capping unique rule labels.
    assert report_skipped("not json") == {"count": 0, "rules": []}
    payload = healthy_report(skipped=True)
    rows = payload["sections"][1]["content"]["rows"]
    for i in range(25):
        rows.append([f"opt::r{i}", "skipped (when false)", "-", "-"])
    rows.append(["qc::optional", "skipped (when false)", "-", "-"])
    counted = report_skipped(payload)
    assert counted["count"] == 27
    assert len(counted["rules"]) == 20
    assert counted["rules"][0] == "qc::optional"
    # _summary keeps legacy shape when skip keys are absent.
    legacy = {"schema_version": 1, "engine": "0.35.0"}
    assert set(_summary(legacy)) == {
        "date", "engine", "commit", "surface_hash", "operator",
        "report_path", "report_sha256"}
