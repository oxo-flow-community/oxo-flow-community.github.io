"""Shared test helpers. Plain functions live here; fixtures wrap them in conftest."""
from __future__ import annotations

import hashlib
import json
import pathlib
import stat


def write_json(path: pathlib.Path, data) -> pathlib.Path:
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    return path


MAIN_OXOFLOW = """\
[workflow]
name = "mini"

[config]
threads = 2
out_dir = "results"

[[rules]]
name = "align"
shell = "bwa mem -t {config.threads} assets/ref.fa test/fixtures/reads.fq > {config.out_dir}/out.sam"
"""

QC_OXOFLOW = """\
[[rules]]
name = "qc"
shell = "samtools flagstat {config.out_dir}/out.sam > {config.out_dir}/qc.txt"
"""


def make_mini_repo(tmp_path: pathlib.Path) -> pathlib.Path:
    """Create a tiny workflow repo exercising every surface-hash input class."""
    repo = pathlib.Path(tmp_path) / "repo"
    (repo / "modules").mkdir(parents=True)
    (repo / "envs").mkdir()
    (repo / "test" / "fixtures").mkdir(parents=True)
    (repo / "assets").mkdir()
    (repo / "main.oxoflow").write_text(MAIN_OXOFLOW)
    (repo / "modules" / "qc.oxoflow").write_text(QC_OXOFLOW)
    (repo / "envs" / "conda.yaml").write_text(
        "name: mini\nchannels: [bioconda]\ndependencies: [samtools=1.20]\n"
    )
    (repo / "README.md").write_text("# mini\n")
    write_json(repo / "metadata.json", {
        "name": "oxo-flow-mini",
        "title": "Mini workflow",
        "description": "A tiny workflow used by the test suite.",
        "origin": "original",
        "repo_url": "https://github.com/oxo-flow-community/oxo-flow-mini",
        "tags": [],
    })
    (repo / "test" / "fixtures" / "reads.fq").write_text("@r1\nACGT\n+\nIIII\n")
    (repo / "assets" / "ref.fa").write_text(">chr1\nACGT\n")
    return repo


_ENGINE_TEMPLATE = """\
#!/usr/bin/env python3
import json, os, shlex, sys, time

DEFAULT_MODE = "__DEFAULT_MODE__"
cmd = sys.argv[1]
mode = os.environ.get("FAKE_MODE", DEFAULT_MODE)
log = os.environ.get("FAKE_ARGV_LOG")
if log:
    with open(log, "a") as fh:
        fh.write(shlex.join(sys.argv[1:]) + "\\n")
if mode == "timeout":
    time.sleep(5)
if mode == f"{cmd}-fail":
    print("simulated failure", file=sys.stderr)
    sys.exit(2)
if cmd == "dry-run" and mode in ("missing-source", "missing-source-mixed"):
    blocked = [{"code": "MISSING_SOURCE", "kind": "missing_source",
                "rule": "a", "input": "raw/x.fq",
                "message": "rule 'a': input 'raw/x.fq' does not exist and no rule produces it"}]
    if mode == "missing-source-mixed":
        blocked.append({"code": "E011", "kind": "shell_safety",
                        "rule": "b", "message": "blocked"})
    print(json.dumps({"command": "dry-run", "runnable": False,
                      "blocked": blocked,
                      "checkpoint_preview": {"plan": [{"name": "a"}, {"name": "b"}]}}))
    sys.exit(1)
if cmd == "validate":
    print(json.dumps({"command": "validate", "ok": True}))
elif cmd == "lint":
    diags = [] if mode != "lint-error" else [
        {"severity": "error", "code": "E1", "message": "bad"}]
    print(json.dumps({"command": "lint", "diagnostics": diags}))
elif cmd == "dry-run":
    print(json.dumps({"command": "dry-run", "checkpoint_preview": {
        "plan": [{"name": "a"}, {"name": "b"}]}}))
elif cmd == "info":
    groups = json.loads(os.environ.get(
        "FAKE_SAMPLE_GROUPS", '[{"name": "samples"}]'))
    print(json.dumps({"command": "info", "rule_count": 2,
                      "tools": ["x"], "sample_groups": groups}))
else:
    sys.exit(3)
"""


def fake_engine_script(path: pathlib.Path, default_mode: str = "pass") -> pathlib.Path:
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_ENGINE_TEMPLATE.replace("__DEFAULT_MODE__", default_mode))
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


def healthy_report(*, skipped: bool = False) -> dict:
    """A minimal failure-free engine report (Dashboard + Execution Status)."""
    rows = [["align::sample", "success", "1.0s", "0"]]
    if skipped:
        rows.append(["qc::optional", "skipped (when false)", "-", "-"])
    return {
        "schema_version": 1,
        "command": "report",
        "sections": [
            {
                "title": "Dashboard",
                "id": "dashboard",
                "content": {
                    "type": "QcIndicatorGroup",
                    "items": [{
                        "label": "Pipeline Status",
                        "value": "1 task succeeded",
                        "status": "info",
                        "description": "No failures recorded",
                    }],
                },
            },
            {
                "title": "Execution Status",
                "id": "execution-status",
                "content": {
                    "type": "Table",
                    "headers": ["Rule", "Status", "Wall Time", "Exit Code"],
                    "rows": rows,
                },
            },
        ],
    }


def make_repo_with_evidence(tmp_path: pathlib.Path) -> pathlib.Path:
    """A mini repo with one valid live-evidence pair bound to its surface."""
    from scripts.fleet.surface import compute_surface

    repo = make_mini_repo(tmp_path)
    surface = compute_surface(repo)
    hex_hash = surface.hash.split(":", 1)[1]
    live = repo / "evidence" / "live"
    live.mkdir(parents=True)
    report = live / f"{surface.version}-{hex_hash}.report.json"
    report.write_text(json.dumps(healthy_report()) + "\n")
    write_json(
        live / f"{surface.version}-{hex_hash}.json",
        {
            "schema_version": 1,
            "surface_version": surface.version,
            "surface_hash": surface.hash,
            "commit": "a" * 40,
            "engine": "0.31.0",
            "date": "2026-12-10",
            "fixture": "test/fixtures",
            "exit": 0,
            "report_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
            "report_path": str(report.relative_to(repo)),
            "run_host": "bench-1",
            "operator": "tester",
        },
    )
    return repo


def sample_status_entry() -> dict:
    from scripts.fleet.status import build_entry_status

    return build_entry_status(**_entry_kwargs({}))


def _entry_kwargs(entry: dict, **overrides) -> dict:
    from scripts.fleet.checks import CheckResult, Checks
    from scripts.fleet.rating import Rating
    from scripts.fleet.surface import Surface

    ok = CheckResult("pass", "", {}, "2026-12-11T05:00:00+00:00")
    checks = Checks(ok, ok, ok, {"rule_count": 2}, 0, 0)
    kwargs = {
        "name": "oxo-flow-mini",
        "repo_url": "https://github.com/oxo-flow-community/oxo-flow-mini",
        "entry": "main.oxoflow",
        "entry_source": "metadata",
        "head": {"sha": "a" * 40, "ref": "main", "metadata_valid": True},
        "engine": {"version": "0.31.0", "asset_sha256": "b" * 64},
        "checks": checks,
        "surface": Surface(1, "sha256:" + "c" * 64, ("main.oxoflow",)),
        "info": {"rule_count": 2},
        "upstream": {"state": "current"},
        "live": {"state": "missing", "evidence": None},
        "rating": Rating("verified", "attested"),
        "registry_rating": "verified",
        "repo_ci": {"state": "pass"},
        "engine_compat": None,
        "checked_at": "2026-12-11T05:00:00+00:00",
    }
    kwargs.update(entry)
    kwargs.update(overrides)
    return kwargs
