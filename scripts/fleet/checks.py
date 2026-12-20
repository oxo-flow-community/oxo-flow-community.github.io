"""Run the fixed validate/lint/dry-run/info checks with fail/unknown semantics."""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class CheckResult:
    state: str
    detail: str = ""
    data: dict = field(default_factory=dict)
    at: str = ""


def check_payload(result: CheckResult, *, errors: int | None = None,
                  warnings: int | None = None) -> dict:
    """Compact status payload: counts, never the raw lint/plan dump."""
    payload = {"state": result.state, "detail": result.detail, "at": result.at}
    for key in ("plan_lines", "policy", "gated"):
        if key in result.data:
            payload[key] = result.data[key]
    if errors is not None:
        payload["errors"] = errors
    if warnings is not None:
        payload["warnings"] = warnings
    return payload


@dataclass(frozen=True)
class Checks:
    validate: CheckResult
    lint: CheckResult
    dry_run: CheckResult
    info: dict | None
    warnings: int
    errors: int

    @property
    def health(self) -> str:
        states = (self.validate.state, self.lint.state, self.dry_run.state)
        if "fail" in states:
            return "failing"
        if "unknown" in states:
            return "unknown"
        return "ok"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _run(cmd: list[str], cwd: pathlib.Path, timeout_s: int):
    try:
        return subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout_s
        ), ""
    except FileNotFoundError as exc:
        return None, f"engine not found: {exc}"
    except subprocess.TimeoutExpired:
        return None, f"timed out after {timeout_s}s"
    except OSError as exc:
        return None, f"could not run engine: {exc}"


def _parse(stdout: str) -> dict | None:
    try:
        value = json.loads(stdout)
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def _result(proc, error: str, *, parse: bool = True) -> tuple[CheckResult, dict | None]:
    at = _now()
    if proc is None:
        return CheckResult("unknown", error, {}, at), None
    data = _parse(proc.stdout) if parse else None
    state = "pass" if proc.returncode == 0 else "fail"
    detail = "" if proc.returncode == 0 else (proc.stderr.strip().splitlines() or [""])[-1]
    return CheckResult(state, detail, data or {}, at), data


def _ensure_executable(engine: pathlib.Path) -> None:
    """Artifact upload/download strips the execute bit; restore it before running."""
    if engine.is_file() and not os.access(engine, os.X_OK):
        engine.chmod(engine.stat().st_mode | 0o111)


def _missing_source_only_blocked(data: dict | None) -> int | None:
    """Count blocked findings when dry-run failed ONLY on absent inputs.

    Engine >= 0.37 refuses non-runnable plans (issue #1646). Data-gated
    workflows (registry quickstart `oxo-flow dry-run ...`) intentionally ship
    no sample/reference data, so on a clean checkout every blocker is a
    `missing_source` finding. Any shell-safety, command-prep, wildcard or
    cluster-gate blocker still fails the check.
    """
    if not isinstance(data, dict) or data.get("runnable") is not False:
        return None
    blocked = data.get("blocked")
    if not isinstance(blocked, list) or not blocked:
        return None
    if not all(isinstance(item, dict) and item.get("kind") == "missing_source"
               for item in blocked):
        return None
    return len(blocked)


def run_checks(
    repo_dir: pathlib.Path,
    entry: str,
    engine: pathlib.Path,
    timeout_s: int = 300,
    allow_missing_sources: bool = False,
) -> Checks:
    repo_dir = pathlib.Path(repo_dir)
    engine = pathlib.Path(engine)
    # The engine path is relative to the invocation directory (the CI workspace),
    # not to the workflow clone used as subprocess cwd.
    if not engine.is_absolute():
        engine = (pathlib.Path.cwd() / engine).resolve()
    _ensure_executable(engine)
    engine = str(engine)

    info_proc, info_error = _run([engine, "info", entry, "--json"], repo_dir, timeout_s)
    info = None
    if info_proc is not None and info_proc.returncode == 0:
        info = _parse(info_proc.stdout)

    validate, _ = _result(*_run([engine, "validate", entry, "--json"], repo_dir, timeout_s))

    lint, lint_data = _result(*_run([engine, "lint", entry, "--json"], repo_dir, timeout_s))
    diagnostics = (lint_data or {}).get("diagnostics", [])
    errors = len([d for d in diagnostics if d.get("severity") == "error"])
    warnings = len([d for d in diagnostics if d.get("severity") == "warning"])
    if lint.state == "pass" and errors:
        lint = CheckResult("fail", f"{errors} lint error(s)", lint.data, lint.at)
    lint = CheckResult(
        lint.state,
        lint.detail,
        {**lint.data, "policy": "warnings-accepted"},
        lint.at,
    )

    dry_cmd = [engine, "dry-run", entry, "--json"]
    groups = (info or {}).get("sample_groups") or []
    if groups:
        # Engine syntax: names, `first:N` (pilot), or `ready`.
        dry_cmd += ["--samples", "first:1"]
    dry_run, dry_data = _result(*_run(dry_cmd, repo_dir, timeout_s))
    plan = ((dry_data or {}).get("checkpoint_preview") or {}).get("plan") or []
    if dry_run.state == "fail" and allow_missing_sources:
        missing_count = _missing_source_only_blocked(dry_data)
        if missing_count is not None:
            dry_run = CheckResult(
                "pass",
                f"data-gated: {missing_count} missing-source input(s) on clean checkout",
                {**dry_run.data, "gated": True},
                dry_run.at,
            )
    dry_run = CheckResult(
        dry_run.state,
        dry_run.detail,
        {**dry_run.data, "plan_lines": len(plan)},
        dry_run.at,
    )

    return Checks(validate, lint, dry_run, info, warnings, errors)
