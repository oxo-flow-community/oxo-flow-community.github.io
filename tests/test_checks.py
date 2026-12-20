from __future__ import annotations

from scripts.fleet.checks import CheckResult, check_payload, run_checks
from tests.helpers import make_mini_repo


def test_pass_health_and_plan_lines(tmp_path, fake_engine):
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "ok"
    assert checks.dry_run.data["plan_lines"] == 2


def test_lint_error_is_failing_and_counted(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "lint-error")
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "failing"
    assert checks.errors == 1


def test_validate_failure_is_failing(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "validate-fail")
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "failing"
    assert checks.validate.state == "fail"


def test_timeout_is_unknown(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "timeout")
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine,
                        timeout_s=1)
    assert checks.health == "unknown"


def test_missing_engine_is_unknown(tmp_path):
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", tmp_path / "nope")
    assert checks.health == "unknown"


def test_non_executable_engine_is_chmodded(tmp_path, fake_engine):
    fake_engine.chmod(0o644)
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "ok"


def test_relative_engine_path_is_resolved_from_invocation_dir(tmp_path, monkeypatch):
    engine = tmp_path / "engine" / "oxo-flow"
    engine.parent.mkdir()
    engine.write_text(
        "#!/usr/bin/env python3\n"
        "import json, sys\n"
        "cmd = sys.argv[1]\n"
        "print(json.dumps({'command': cmd, 'diagnostics': [], "
        "'checkpoint_preview': {'plan': []}, 'sample_groups': []}))\n"
    )
    engine.chmod(0o755)
    repo = make_mini_repo(tmp_path / "repo-parent")
    monkeypatch.chdir(tmp_path)
    checks = run_checks(repo, "main.oxoflow", "engine/oxo-flow")
    assert checks.health == "ok"


def test_no_samples_flag_when_workflow_has_no_sample_groups(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_SAMPLE_GROUPS", "[]")
    monkeypatch.setenv("FAKE_ARGV_LOG", str(tmp_path / "argv.log"))
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "ok"
    dry = [line for line in (tmp_path / "argv.log").read_text().splitlines()
           if "dry-run" in line]
    assert dry and "--samples" not in dry[0]


def test_check_payload_omits_raw_output():
    result = CheckResult("pass", "", {"diagnostics": [{"message": "x" * 10000}],
                                      "plan_lines": 3,
                                      "policy": "warnings-accepted"}, "now")
    payload = check_payload(result, errors=0, warnings=1)
    assert "diagnostics" not in payload
    assert payload["plan_lines"] == 3
    assert payload["errors"] == 0
    assert payload["warnings"] == 1


def test_samples_flag_uses_first_group(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_SAMPLE_GROUPS", '[{"name": "samples"}]')
    monkeypatch.setenv("FAKE_ARGV_LOG", str(tmp_path / "argv.log"))
    run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    dry = [line for line in (tmp_path / "argv.log").read_text().splitlines()
           if "dry-run" in line]
    assert dry and "--samples first:1" in dry[0]


def test_data_gated_missing_sources_pass_when_allowed(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "missing-source")
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine,
                        allow_missing_sources=True)
    assert checks.health == "ok"
    assert checks.dry_run.state == "pass"
    assert checks.dry_run.data["gated"] is True
    assert checks.dry_run.data["plan_lines"] == 2
    assert "missing-source" in checks.dry_run.detail
    assert check_payload(checks.dry_run)["gated"] is True


def test_missing_sources_fail_without_data_gated_flag(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "missing-source")
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "failing"
    assert checks.dry_run.state == "fail"


def test_data_gated_rejects_mixed_blockers(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "missing-source-mixed")
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine,
                        allow_missing_sources=True)
    assert checks.health == "failing"
    assert checks.dry_run.state == "fail"
