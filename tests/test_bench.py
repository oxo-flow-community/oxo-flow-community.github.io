from __future__ import annotations

import json
import subprocess
import sys

from scripts.fleet.bench import build_heartbeat, collect_state, lane_repo


def test_build_heartbeat_shape():
    heartbeat = build_heartbeat(
        now="2026-12-11T06:04:00Z", host="bench-1", engine="0.31.0",
        state="online",
        lanes=[{"repo": "oxo-flow-rnaseq", "rule": "salmon_quant"}],
        queue=["oxo-flow-sarek"], disk_free_gb=42, load1=1.4,
    )
    assert heartbeat["schema_version"] == 1
    assert heartbeat["heartbeat_at"] == "2026-12-11T06:04:00Z"
    assert heartbeat["lanes"][0]["repo"] == "oxo-flow-rnaseq"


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
    assert state["queue"] == ["r3"]
    assert state["disk_free_gb"] >= 0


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
