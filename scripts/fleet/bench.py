"""Bench heartbeat payload: what the live-test server is doing right now."""
from __future__ import annotations

import os
import pathlib
import shutil


def lane_repo(cwd: str, runs_root: pathlib.Path) -> str | None:
    # A lane is a wf-run.sh launcher whose cwd is the repo it runs, so the
    # directory must sit directly under <runs_root>/repos. Matching on the
    # command line alone also catches shells that merely mention wf-run.sh
    # (an ssh or cron `bash -c` payload that greps for it); those run in the
    # home directory and would publish a phantom lane named after it.
    repos_root = (pathlib.Path(runs_root) / "repos").resolve()
    path = pathlib.Path(cwd).resolve()
    return path.name if path.parent == repos_root else None


def build_heartbeat(*, now: str, host: str, engine: str | None, state: str,
                    lanes: list[dict], queue: list[str], disk_free_gb: int,
                    load1: float) -> dict:
    return {
        "schema_version": 1,
        "heartbeat_at": now,
        "host": host,
        "engine": engine,
        "state": state,
        "lanes": lanes,
        "queue": queue,
        "disk_free_gb": disk_free_gb,
        "load1": load1,
    }


def _last_rule(log_path: pathlib.Path) -> str:
    if not log_path.is_file():
        return ""
    rule = ""
    for line in log_path.read_text(errors="replace").splitlines():
        marker = "Running: "
        if marker in line:
            rule = line.split(marker, 1)[1].strip()
    return rule


def collect_state(runs_root: pathlib.Path, running: list[dict],
                  parked: set[str]) -> dict:
    runs_root = pathlib.Path(runs_root)
    lanes = []
    for item in running:
        repo = item["repo"]
        lanes.append({
            "repo": repo,
            "rule": _last_rule(runs_root / "logs" / f"{repo}.log"),
            "started_at": item.get("started_at"),
        })
    repos_dir = runs_root / "repos"
    names = sorted(p.name for p in repos_dir.iterdir() if p.is_dir()) \
        if repos_dir.is_dir() else []
    running_names = {lane["repo"] for lane in lanes}
    queue = [name for name in names
             if name not in running_names and name not in parked]
    env_mount = os.environ.get("BENCH_DISK_MOUNT")
    if env_mount:
        disk_root = pathlib.Path(env_mount)
    else:
        disk_root = pathlib.Path("/data") if pathlib.Path("/data").exists() \
            else pathlib.Path("/")
    disk_free = int(shutil.disk_usage(disk_root).free // (1024 ** 3))
    return {
        "lanes": lanes,
        "queue": queue,
        "disk_free_gb": disk_free,
        "load1": float(os.getloadavg()[0]),
    }
