from __future__ import annotations

from scripts.fleet_status import _checks_from_payload


def test_checks_from_payload_preserves_lint_counts():
    checks = _checks_from_payload({
        "validate": {"state": "pass", "detail": ""},
        "lint": {"state": "fail", "detail": "19 errors, 67 warnings",
                 "errors": 19, "warnings": 67},
        "dry_run": {"state": "pass", "detail": ""},
    })
    assert checks.health == "failing"
    assert checks.errors == 19
    assert checks.warnings == 67


def test_fetch_evidence_store_context_cleans_temp_dir(tmp_path, monkeypatch):
    import subprocess

    from scripts import fleet_status

    temp_root = tmp_path / "temp"
    temp_root.mkdir()
    monkeypatch.setattr(fleet_status.tempfile, "tempdir", str(temp_root))

    def ok_run(cmd, **kwargs):
        return subprocess.CompletedProcess(cmd, 0, b"", b"")

    monkeypatch.setattr(fleet_status.subprocess, "run", ok_run)
    with fleet_status._fetch_evidence_store() as store:
        assert store is not None and store.is_dir()
    assert not store.exists()
    assert list(temp_root.iterdir()) == []

    def fetch_fails(cmd, **kwargs):
        raise subprocess.CalledProcessError(1, cmd)

    monkeypatch.setattr(fleet_status.subprocess, "run", fetch_fails)
    with fleet_status._fetch_evidence_store() as store:
        assert store is None
    assert list(temp_root.iterdir()) == []

    def archive_fails(cmd, **kwargs):
        if "archive" in cmd:
            raise subprocess.CalledProcessError(1, cmd)
        return subprocess.CompletedProcess(cmd, 0, b"", b"")

    monkeypatch.setattr(fleet_status.subprocess, "run", archive_fails)
    with fleet_status._fetch_evidence_store() as store:
        assert store is None
    assert list(temp_root.iterdir()) == []
