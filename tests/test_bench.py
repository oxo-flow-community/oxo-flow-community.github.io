from __future__ import annotations

import json
import subprocess
import sys

from scripts.fleet.bench import (
    build_heartbeat,
    collect_state,
    collect_tests,
    lane_repo,
)


def test_build_heartbeat_shape():
    heartbeat = build_heartbeat(
        now="2026-12-11T06:04:00Z", host="bench-1", engine="0.31.0",
        state="online",
        lanes=[{"repo": "oxo-flow-rnaseq", "rule": "salmon_quant"}],
        queue=["oxo-flow-sarek"], disk_free_gb=42, load1=1.4,
    )
    assert heartbeat["schema_version"] == 2
    assert heartbeat["heartbeat_at"] == "2026-12-11T06:04:00Z"
    assert heartbeat["lanes"][0]["repo"] == "oxo-flow-rnaseq"


FAIL_LOG = (
    "=== 2026-12-11T05:40:00Z run start: main.oxoflow -j 4 ===\n"
    "2026-12-11T05:41:00Z INFO {\"event\":\"rule_failed\",\"rule\":\"quant\","
    "\"exit_code\":1}\n"
    "  \U0001f52d Root Cause: Process exited with code 1. Check logs. (Tool)\n"
    "=== 2026-12-11T05:42:00Z run end: exit=1 ===\n"
)
PASS_LOG = (
    "=== 2026-12-11T05:40:00Z run start: main.oxoflow -j 4 ===\n"
    "=== 2026-12-11T05:42:00Z run end: exit=0 ===\n"
)
RUNNING_LOG = (
    "=== 2026-12-11T05:40:00Z run start: main.oxoflow -j 4 ===\n"
    "Cluster: submitting up to 45 jobs to slurm\n"
)
# A required rule fails, then the engine cancels its dependants (SIGTERM).
# The cancelled rules log rule_failed last; the heartbeat must name the
# required rule, not a victim.
CANCEL_LOG = (
    "=== 2026-12-11T05:40:00Z run start: main.oxoflow -j 4 ===\n"
    "INFO {\"event\":\"rule_failed\",\"exit_code\":1,\"retries\":0,"
    "\"rule\":\"antismash_db_setup\",\"signal\":null}\n"
    "INFO {\"event\":\"rule_failed\",\"exit_code\":null,\"retries\":0,"
    "\"rule\":\"copy_custom_fasta_genomes_S1\",\"signal\":15}\n"
    "=== 2026-12-11T05:42:00Z run end: exit=1 ===\n"
)


def test_collect_tests_prefers_the_required_rule_over_cancelled_victims(tmp_path):
    runs = tmp_path / "runs"
    (runs / "repos" / "bgc").mkdir(parents=True)
    (runs / "logs").mkdir()
    (runs / "logs" / "bgc.log").write_text(CANCEL_LOG)
    tests = collect_tests(runs, parked=set())
    assert tests["bgc"]["failed_rule"] == "antismash_db_setup"


def test_collect_tests_reports_verdicts_and_causes(tmp_path):
    runs = tmp_path / "runs"
    (runs / "repos" / "passing").mkdir(parents=True)
    (runs / "repos" / "broken").mkdir(parents=True)
    (runs / "repos" / "parked_repo").mkdir(parents=True)
    (runs / "repos" / "fresh").mkdir(parents=True)
    (runs / "repos" / "active").mkdir(parents=True)
    (runs / "repos" / "active_nolog").mkdir(parents=True)
    (runs / "logs").mkdir()
    (runs / "logs" / "passing.log").write_text(PASS_LOG)
    (runs / "logs" / "broken.log").write_text(FAIL_LOG)
    (runs / "logs" / "active.log").write_text(RUNNING_LOG)
    tests = collect_tests(runs, parked={"parked_repo"},
                          running={"active", "passing", "broken",
                                   "active_nolog"})
    assert tests["passing"]["verdict"] == "pass"
    assert tests["passing"]["at"].startswith("2026-12-11T05:42:00Z")
    broken = tests["broken"]
    assert broken["verdict"] == "fail"
    assert broken["exit"] == 1
    assert broken["failed_rule"] == "quant"
    assert "Process exited with code 1" in broken["root_cause"]
    assert tests["parked_repo"]["verdict"] == "parked"
    assert tests["fresh"]["verdict"] == "never_run"
    assert tests["active"]["verdict"] == "running"
    assert tests["active"]["started_at"] == "2026-12-11T05:40:00Z"
    assert "exit" not in tests["active"]
    assert tests["active_nolog"]["verdict"] == "running"
    # A log whose run ended without a recorded verdict (killed/stalled) stays
    # fail when no live lane claims the repo.
    assert collect_tests(runs, parked=set())["active"]["verdict"] == "fail"
    heartbeat = build_heartbeat(
        now="2026-12-11T06:04:00Z", host="h", engine="0.35.0", state="online",
        lanes=[], queue=[], disk_free_gb=1, load1=0.0, tests=tests,
    )
    assert heartbeat["schema_version"] == 2
    assert heartbeat["tests"]["broken"]["verdict"] == "fail"


def test_collect_state_reads_logs_and_parked(tmp_path):
    runs = tmp_path / "runs"
    (runs / "logs").mkdir(parents=True)
    for name in ("r1", "r2", "r3"):
        (runs / "repos" / name).mkdir(parents=True)
    (runs / "logs" / "r1.log").write_text(
        "=== 2026-12-11T06:00:00Z run start ===\n"
        "Running: quantification::salmon_quant\n")
    state = collect_state(runs, running=[{"repo": "r1", "pid": 1}],
                          parked={"r2"})
    assert state["lanes"][0]["repo"] == "r1"
    assert state["lanes"][0]["rule"] == "quantification::salmon_quant"
    assert state["lanes"][0]["started_at"] == "2026-12-11T06:00:00Z"
    assert state["queue"] == ["r3"]
    assert state["disk_free_gb"] >= 0
    assert state["tests"]["r1"]["verdict"] == "running"


def test_lane_repo_selects_only_repo_dirs(tmp_path):
    runs = tmp_path / "runs"
    (runs / "repos" / "r1").mkdir(parents=True)
    assert lane_repo(str(runs / "repos" / "r1"), runs) == "r1"
    # A shell that merely mentions wf-run.sh keeps the home directory as its
    # cwd; it must not be published as a lane.
    assert lane_repo(str(tmp_path), runs) is None
    assert lane_repo(str(runs), runs) is None
    assert lane_repo(str(runs / "repos" / "r1" / "sub"), runs) is None


def test_publish_bench_script_runs_directly():
    subprocess.run(
        [sys.executable, "scripts/live-test/publish-bench.py", "--help"],
        check=True, capture_output=True,
    )


def test_running_started_at_parses_real_and_legacy_formats(tmp_path):
    runs = tmp_path / "runs"
    (runs / "logs").mkdir(parents=True)
    cases = {
        "tz": ("=== 2026-12-22T18:25:02+08:00 run start: main ===\n",
               "2026-12-22T18:25:02+08:00"),
        "space": ("=== 2026-12-22 12:00:00+08:00 run start: main ===\n",
                  "2026-12-22T12:00:00+08:00"),
        "z": ("=== 2026-12-22T10:00:00Z run start: main ===\n",
              "2026-12-22T10:00:00Z"),
        "multi": ("=== 2026-12-22T10:00:00Z run start: main ===\n"
                  "=== 2026-12-22T11:30:00Z run start: main ===\n",
                  "2026-12-22T11:30:00Z"),
    }
    for name in list(cases) + ["notime"]:
        (runs / "repos" / name).mkdir(parents=True)
    for name, (log, _expected) in cases.items():
        (runs / "logs" / f"{name}.log").write_text(log)
    (runs / "logs" / "notime.log").write_text(
        "=== run start: main ===\n")
    tests = collect_tests(runs, parked=set(), running=set(cases) | {"notime"})
    for name, (_log, expected) in cases.items():
        assert tests[name]["verdict"] == "running"
        assert tests[name]["started_at"] == expected, name
    assert "started_at" not in tests["notime"]


def test_rule_stdout_containing_run_start_not_treated_as_new_run(tmp_path):
    runs = tmp_path / "runs"
    (runs / "repos" / "failed").mkdir(parents=True)
    (runs / "repos" / "active").mkdir(parents=True)
    (runs / "logs").mkdir()
    (runs / "logs" / "failed.log").write_text(
        "=== 2026-12-22T18:25:02+08:00 run start: main ===\n"
        'INFO {"event":"rule_failed","rule":"quant","exit_code":1}\n'
        "Root Cause: Process exited with code 1\n"
        "pre-run start check passed\n"
        "=== 2026-12-22T18:30:00+08:00 run end: exit=1 ===\n")
    (runs / "logs" / "active.log").write_text(
        "=== 2026-12-22T18:25:02+08:00 run start: main ===\n"
        "pre-run start check passed\n")
    tests = collect_tests(runs, parked=set())
    assert tests["failed"]["verdict"] == "fail"
    assert tests["failed"]["at"] == "2026-12-22T18:30:00+08:00"
    assert tests["failed"]["failed_rule"] == "quant"
    assert "Process exited with code 1" in tests["failed"]["root_cause"]
    running = collect_tests(runs, parked=set(), running={"active"})
    assert running["active"]["verdict"] == "running"
    assert running["active"]["started_at"] == "2026-12-22T18:25:02+08:00"
