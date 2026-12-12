"""Bench-host portability: unified BENCH_HOME root, repo-shipped bootstrap.

Covers scripts/bench-host/* and the BENCH_HOME-derived defaults in the
live-test scripts. See docs/about/operations.md "Bench heartbeat".
"""
from __future__ import annotations

import importlib.util
import os
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
BENCH_HOST = REPO / "scripts" / "bench-host"

SHELL_SCRIPTS = [
    BENCH_HOST / "bootstrap.sh",
    BENCH_HOST / "publish-bench.sh",
    BENCH_HOST / "oxo-node",
    REPO / "scripts" / "live-test" / "wf-run.sh",
    REPO / "scripts" / "live-test" / "lane-supervisor.sh",
    REPO / "scripts" / "live-test" / "queue-report.sh",
    REPO / "scripts" / "live-test" / "requeue-one.sh",
    REPO / "scripts" / "live-test" / "disk-watchdog.sh",
]


def test_shell_scripts_parse():
    for script in SHELL_SCRIPTS:
        subprocess.run(["bash", "-n", str(script)], check=True)


def _publisher_module():
    spec = importlib.util.spec_from_file_location(
        "publish_bench_under_test",
        REPO / "scripts" / "live-test" / "publish-bench.py",
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_publisher_defaults_derive_from_bench_home(monkeypatch, tmp_path):
    monkeypatch.setenv("BENCH_HOME", str(tmp_path))
    mod = _publisher_module()
    assert mod.default_runs_root() == str(tmp_path / "runs")
    assert mod.default_park_file() == str(tmp_path / "etc" / "parked.txt")


def test_publisher_defaults_without_bench_home(monkeypatch):
    monkeypatch.delenv("BENCH_HOME", raising=False)
    mod = _publisher_module()
    assert mod.default_runs_root().endswith(os.sep + "oxo-bench" + os.sep + "runs")


def test_bootstrap_dry_run_writes_nothing(tmp_path):
    bench_home = tmp_path / "bench"
    env = dict(os.environ, BENCH_HOME=str(bench_home))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "bootstrap.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    out = proc.stdout
    # The plan names the unified tree and the tagged cron block.
    assert str(bench_home) in out
    assert "# BEGIN oxo-bench" in out and "# END oxo-bench" in out
    assert "bench-host/publish-bench.sh" in out
    assert "live-test/lane-supervisor.sh" in out
    assert "live-test/disk-watchdog.sh" in out
    assert "EDIT IT" in out  # host.env template copied in the real run
    # Dry run must not create the tree.
    assert not bench_home.exists()


def test_bootstrap_dry_run_is_idempotent_shape(tmp_path):
    """A second dry run on a converged tree must not plan destructive moves."""
    bench_home = tmp_path / "bench"
    (bench_home / "runs" / "repos").mkdir(parents=True)
    env = dict(os.environ, BENCH_HOME=str(bench_home))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "bootstrap.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    assert "community-runs" not in proc.stdout  # nothing left to migrate


def test_legacy_paths_are_gone_from_scripts():
    """Defaults must derive from BENCH_HOME; the old roots only survive in
    the bootstrap's migration path (which moves, never writes, them)."""
    legacy = ("$HOME/community-runs", "/tmp/parked.txt", "/tmp/disk-watchdog.log")
    offenders = []
    for script in SHELL_SCRIPTS + [REPO / "scripts" / "live-test" / "publish-bench.py"]:
        if script.name == "bootstrap.sh":
            continue  # the migration path is asserted separately below
        text = script.read_text()
        for token in legacy:
            if token in text:
                offenders.append(f"{script.name}: {token}")
    assert offenders == []


def test_bootstrap_references_legacy_root_only_to_migrate_it():
    lines = (BENCH_HOST / "bootstrap.sh").read_text().splitlines()
    hits = [ln for ln in lines if "community-runs" in ln]
    assert hits, "migration path went missing"
    for ln in hits:
        # Comments, the existence guard, and the `mv` lines may name it; no
        # executable default may point at it.
        assert (ln.lstrip().startswith("#")
                or "note " in ln
                or '[ -d "$HOME/community-runs/repos" ]' in ln
                or "mv " in ln), ln


def test_cron_block_targets_repo_scripts(tmp_path):
    """The installed cron block must call scripts from the checkout, so a
    fast-forwarded site updates the deployed behaviour with no re-bootstrap."""
    text = (BENCH_HOST / "bootstrap.sh").read_text()
    for rel in (
        "site/scripts/bench-host/publish-bench.sh",
        "site/scripts/live-test/lane-supervisor.sh",
        "site/scripts/live-test/disk-watchdog.sh",
    ):
        assert rel in text
    assert "BENCH_HOME=$BENCH_HOME" in text  # cron exports the resolved root
