"""Bench heartbeat payload: what the live-test server is doing right now."""
from __future__ import annotations

import os
import pathlib
import re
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
                    load1: float, tests: dict | None = None) -> dict:
    payload = {
        "schema_version": 2,
        "heartbeat_at": now,
        "host": host,
        "engine": engine,
        "state": state,
        "lanes": lanes,
        "queue": queue,
        "disk_free_gb": disk_free_gb,
        "load1": load1,
    }
    if tests is not None:
        payload["tests"] = tests
    return payload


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
        log_path = runs_root / "logs" / f"{repo}.log"
        started_at = item.get("started_at") or _run_started_at(
            _last_run(log_path))
        lanes.append({
            "repo": repo,
            "rule": _last_rule(log_path),
            "started_at": started_at or None,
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
        "tests": collect_tests(runs_root, parked, running=running_names),
    }


def _last_run(log_path: pathlib.Path) -> str:
    """The last-run window: everything after the final 'run start' line."""
    if not log_path.is_file():
        return ""
    buf: list[str] = []
    for line in log_path.read_text(errors="replace").splitlines():
        if _is_run_start(line):
            buf = []
        buf.append(line)
    return "\n".join(buf)


_RUN_START_RE = re.compile(
    r"^\s*===\s+(?:\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}"
    r"(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?\s+)?run start(?::|\s|$)")
_RUN_ISO_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}:\d{2})"
    r"(?:\.(\d+))?\s*(Z|[+-]\d{2}:?\d{2})?$"
)


def _is_run_start(line: str) -> bool:
    return bool(_RUN_START_RE.search(line))


def _run_started_at(window: str) -> str:
    """Validated timestamp from the last "run start" line, or empty."""
    for line in window.splitlines():
        if not _is_run_start(line):
            continue
        before = line.split("run start", 1)[0].strip()
        tokens = [tok.strip("=") for tok in before.split()]
        tokens = [tok for tok in tokens if tok]
        if not tokens:
            continue
        candidate = tokens[-1]
        if (len(tokens) >= 2
                and re.fullmatch(r"\d{4}-\d{2}-\d{2}", tokens[-2])
                and candidate[:2].isdigit()):
            candidate = f"{tokens[-2]} {candidate}"
        match = _RUN_ISO_RE.match(candidate)
        if not match:
            continue
        day, clock, fraction, offset = match.groups()
        out = f"{day}T{clock}"
        if fraction:
            out += f".{fraction}"
        if offset:
            out += offset
        return out
    return ""


def _repo_test(log_path: pathlib.Path, running: bool = False) -> dict | None:
    window = _last_run(log_path)
    if not window:
        return None
    verdict, exit_code, at = ("running" if running else "fail"), None, ""
    for line in window.splitlines():
        if "run end: exit=" in line:
            parts = line.split()
            at = parts[1] if len(parts) > 1 else ""
            exit_code = int(line.rsplit("exit=", 1)[1].split()[0])
            verdict = "pass" if exit_code == 0 else "fail"
    entry: dict = {"verdict": verdict, "at": at}
    if verdict == "running":
        started_at = _run_started_at(window)
        if started_at:
            entry["started_at"] = started_at
    if exit_code is not None:
        entry["exit"] = exit_code
    failed_rule = ""
    cancelled_rule = ""
    root_cause = ""
    for line in window.splitlines():
        if '"event":"rule_failed"' in line and '"rule":"' in line:
            rule = line.split('"rule":"', 1)[1].split('"', 1)[0]
            # The root cause is the rule that failed on its own; the rules
            # a required-rule failure cancels log their own rule_failed
            # with a signal and arrive last. Reporting the last one names a
            # victim (bgcflow: copy_custom_* instead of antismash_db_setup).
            if '"signal":null' in line:
                failed_rule = rule
            else:
                cancelled_rule = rule
        if "Root Cause: " in line:
            root_cause = line.split("Root Cause: ", 1)[1].strip()
    if not failed_rule:
        failed_rule = cancelled_rule
    if failed_rule:
        entry["failed_rule"] = failed_rule[:120]
    if root_cause:
        entry["root_cause"] = root_cause[:160]
    return entry


def last_run_window(log_path: pathlib.Path) -> str:
    """Public alias for the last-run window used by the heartbeat."""
    return _last_run(log_path)


def repo_test(log_path: pathlib.Path) -> dict | None:
    """Public alias for the per-repo verdict parsed from the last-run window."""
    return _repo_test(log_path)


def collect_tests(runs_root: pathlib.Path, parked: set[str],
                  running: set[str] | None = None) -> dict:
    """Per-repo live-test status for the public heartbeat: verdict, when,
    and the engine's own root cause for the latest failure."""
    runs_root = pathlib.Path(runs_root)
    repos_root = runs_root / "repos"
    active = running or set()
    tests: dict = {}
    if not repos_root.is_dir():
        return tests
    for repo_dir in sorted(repos_root.iterdir()):
        if not repo_dir.is_dir():
            continue
        repo = repo_dir.name
        entry = _repo_test(runs_root / "logs" / f"{repo}.log",
                           running=repo in active)
        if entry is None:
            entry = {"verdict": "running" if repo in active else "never_run"}
        if repo in parked:
            entry["verdict"] = "parked"
            entry["parked"] = True
        tests[repo] = entry
    return tests
