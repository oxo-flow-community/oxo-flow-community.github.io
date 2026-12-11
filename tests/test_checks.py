from __future__ import annotations

from scripts.fleet.checks import run_checks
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


def test_no_samples_flag_when_workflow_has_no_sample_groups(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_SAMPLE_GROUPS", "[]")
    monkeypatch.setenv("FAKE_ARGV_LOG", str(tmp_path / "argv.log"))
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "ok"
    dry = [line for line in (tmp_path / "argv.log").read_text().splitlines()
           if "dry-run" in line]
    assert dry and "--samples" not in dry[0]


def test_samples_flag_uses_first_group(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_SAMPLE_GROUPS", '[{"name": "samples"}]')
    monkeypatch.setenv("FAKE_ARGV_LOG", str(tmp_path / "argv.log"))
    run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    dry = [line for line in (tmp_path / "argv.log").read_text().splitlines()
           if "dry-run" in line]
    assert dry and "--samples samples:1" in dry[0]
