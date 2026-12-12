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
