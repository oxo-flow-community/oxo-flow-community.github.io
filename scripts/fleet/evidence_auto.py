"""Automated live-evidence publication for passing bench runs."""
from __future__ import annotations

import io
import json
import pathlib
import re
import shutil
import subprocess
import tarfile
import tempfile
from datetime import date, datetime, timezone

from scripts.fleet.bench import last_run_window, repo_test
from scripts.fleet.evidence import (
    build_evidence,
    report_problems,
    store_has_current,
)
from scripts.fleet.publish import GIT_TIMEOUT, publish_file_tree
from scripts.fleet.surface import compute_surface


def _git(args: list[str], cwd: pathlib.Path, *, check: bool = True,
         timeout: int = GIT_TIMEOUT) -> subprocess.CompletedProcess:
    cmd = ["git", *args]
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                              check=check, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        if check:
            raise
        raw_out = exc.stdout.decode("utf-8", "replace") \
            if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return subprocess.CompletedProcess(cmd, 124, raw_out, "git timed out")


_ISO_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}:\d{2})"
    r"(?:\.(\d+))?\s*(Z|[+-]\d{2}:?\d{2})?$"
)


def _parse_iso(value: str | None) -> datetime | None:
    """Parse ISO-8601 timestamps test/engine logs actually emit.

    Accepts `Z`, compact offsets (`+0800`), and nanosecond fractions (engine
    logs carry
    `2026-12-15T00:50:02.102483579+08:00`), all truncated safely to µs.
    """
    if not value:
        return None
    match = _ISO_RE.match(value.strip())
    if not match:
        return None
    day, clock, fraction, offset = match.groups()
    micro = int((fraction or "")[:6].ljust(6, "0"))
    if offset == "Z":
        offset = "+00:00"
    elif offset and ":" not in offset:
        offset = f"{offset[:3]}:{offset[3:]}"
    try:
        parsed = datetime.fromisoformat(
            f"{day}T{clock}.{micro:06d}{offset or ''}")
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def _window_stamp(line: str, marker: str) -> tuple[str, datetime] | None:
    match = re.search(re.escape(marker), line)
    before = line[:match.start()].strip() if match else ""
    tokens = before.split()
    if tokens and tokens[-1] == "===":
        tokens.pop()
    if not tokens:
        return None
    stamp = tokens[-1].rstrip("=")
    parsed = _parse_iso(stamp)
    return (stamp, parsed) if parsed else None


def _parse_run_start(window: str) -> tuple[str, datetime] | None:
    for line in window.splitlines():
        if "run start:" in line:
            parsed = _window_stamp(line, "run start:")
            if parsed:
                return parsed
    return None


def _parse_run_end(window: str) -> tuple[str, datetime] | None:
    found = None
    for line in window.splitlines():
        if "run end: exit=" in line:
            parsed = _window_stamp(line, "run end:")
            if parsed:
                found = parsed
    return found


def last_run_info(log_path: pathlib.Path) -> dict | None:
    """Verdict/exit plus start time of the last-run window.

    Verdict and exit come from bench.repo_test so the automation reads the
    log like the heartbeat; the heartbeat's collect_tests additionally
    overlays a live lane as `running` (both skip in-flight runs here). The
    timestamp is parsed from the window's `=== <ISO> run start:` line to
    anchor report selection.
    """
    log_path = pathlib.Path(log_path)
    entry = repo_test(log_path)
    if entry is None:
        return None
    window = last_run_window(log_path)
    parsed = _parse_run_start(window)
    ended = _parse_run_end(window)
    started_iso = parsed[0] if parsed else ""
    started_at = parsed[1].timestamp() if parsed else None
    started_date = parsed[1].date().isoformat() if parsed else ""
    return {
        "verdict": entry.get("verdict"),
        "exit": entry.get("exit"),
        "started_at": started_at,
        "started_iso": started_iso,
        "started_date": started_date,
        "ended_at": ended[1].timestamp() if ended else None,
        "ended_iso": ended[0] if ended else "",
    }


def select_run_report(repo_dir: pathlib.Path,
                      started_at: float | None,
                      ended_at: float | None = None
                      ) -> tuple[pathlib.Path | None, str]:
    """Pick the single report JSON produced by the last run, or explain why
    we cannot (absent, ambiguous, invalid JSON, or contaminated by failed
    tasks). Bounded to the run window so a report from an earlier run cannot
    be reused."""
    if started_at is None:
        return None, "no run start timestamp"
    reports_dir = pathlib.Path(repo_dir) / ".oxo-flow" / "reports"
    try:
        candidates = [
            (path.stat().st_mtime, path)
            for path in reports_dir.glob("report-*.json")
            if path.is_file()
            and path.stat().st_mtime >= started_at
            and (ended_at is None
                 or path.stat().st_mtime <= ended_at + 5.0)
        ]
    except OSError:
        return None, "no report from last run"
    if not candidates:
        return None, "no report from last run"
    candidates.sort(key=lambda item: (item[0], item[1].name), reverse=True)
    if len(candidates) > 1 and candidates[0][0] - candidates[1][0] < 1.0:
        return None, "ambiguous reports for last run"
    report = candidates[0][1]
    try:
        payload = json.loads(report.read_text())
    except (OSError, json.JSONDecodeError):
        return None, "report is not valid JSON"
    if not isinstance(payload, dict):
        return None, "report is not a JSON object"
    problems = report_problems(payload)
    if problems:
        detail = "; ".join(problems[:3])
        if len(problems) > 3:
            detail += f"; ... ({len(problems)} problems)"
        return None, f"report is not failure-free: {detail}"
    return report, "ok"


def _engine_log_files(repo_dir: pathlib.Path) -> list[pathlib.Path]:
    logs_dir = pathlib.Path(repo_dir) / ".oxo-flow" / "logs"
    if not logs_dir.is_dir():
        return []
    found: list[tuple[int, pathlib.Path]] = []
    for path in logs_dir.iterdir():
        if not path.is_file():
            continue
        name = path.name
        if name == "oxo-flow.log":
            rotation = 0
        elif name.startswith("oxo-flow.log."):
            suffix = name.rsplit(".", 1)[1]
            if not suffix.isdigit():
                continue
            rotation = int(suffix)
        else:
            continue
        found.append((rotation, path))
    found.sort(key=lambda item: item[0])
    return [path for _, path in found]


def _engine_log_header(path: pathlib.Path) -> dict | None:
    try:
        with path.open(errors="replace") as handle:
            text = handle.read(8192)
    except OSError:
        return None
    fields: dict[str, str] = {}
    for line in text.splitlines()[:80]:
        key, sep, value = line.partition(":")
        if not sep:
            continue
        key = key.strip().lower()
        if key in ("started_at", "git_sha", "oxo-flow",
                   "workflow_git_dirty"):
            fields[key] = value.strip()
    if not fields:
        return None
    fields["path"] = str(path)  # type: ignore[assignment]
    return fields


def find_engine_run(repo_dir: pathlib.Path, *, run_start: float,
                    run_end: float | None, head: str, engine: str
                    ) -> tuple[dict | None, str]:
    """Bind the last-run window's pass to the checkout commit.

    The engine log header records `started_at` and `git_sha`; rotations
    (`oxo-flow.log.1`, `.2`, ...) are included so a newer log or a rollover
    does not hide the run. The matching run must have started inside the
    last-run window and run at the clone's current HEAD and engine version.
    """
    if run_end is None:
        return None, "no run end timestamp"
    candidates: list[dict] = []
    for path in _engine_log_files(repo_dir):
        header = _engine_log_header(path)
        if not header:
            continue
        started = _parse_iso(header.get("started_at"))
        if not started:
            continue
        started_ts = started.timestamp()
        if not (run_start - 1.0 <= started_ts <= run_end + 2.0):
            continue
        header["_started_ts"] = started_ts
        candidates.append(header)
    if not candidates:
        return None, "no engine log from last run"
    if len(candidates) > 1:
        return None, "multiple engine logs in last run"
    header = candidates[0]
    git_sha = (header.get("git_sha") or "").strip()
    if not git_sha:
        return None, "engine log missing git_sha"
    if git_sha != head:
        return None, (f"engine log git_sha {git_sha[:12]} != clone HEAD "
                      f"{head[:12]} (HEAD changed after run)")
    dirty = (header.get("workflow_git_dirty") or "").lower()
    if dirty in ("true", "1", "yes"):
        return None, "engine ran with a dirty workflow tree"
    engine_line = (header.get("oxo-flow") or "").strip()
    logged = engine_line[1:] if engine_line.startswith("v") else engine_line
    if logged and engine and logged != engine:
        return None, (f"engine log version {logged} != "
                      f"BENCH_ENGINE_VERSION {engine}")
    return header, "ok"


def _launch_record(state_file: pathlib.Path | None,
                   repo: str) -> dict | None:
    if state_file is None:
        return None
    path = pathlib.Path(state_file)
    if not path.is_file():
        return None
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return None
    for line in lines:
        fields = line.split("\t")
        if fields and fields[0] == repo:
            return {
                "head": fields[1].strip() if len(fields) > 1 else "",
                "engine": fields[2].strip() if len(fields) > 2 else "",
            }
    return None


def _extract_tar(data: bytes, dest: pathlib.Path) -> None:
    dest = pathlib.Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        for member in archive.getmembers():
            rel = pathlib.PurePosixPath(member.name)
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError(f"unsafe archive member: {member.name!r}")
            target = dest.joinpath(*rel.parts)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                source = archive.extractfile(member)
                if source is not None:
                    target.write_bytes(source.read())


def export_head(repo_dir: pathlib.Path, dest: pathlib.Path,
                rev: str = "HEAD") -> None:
    """Extract exactly `rev`'s tree into dest (a pristine surface).

    Callers pass an explicit commit sha so a concurrent HEAD fast-forward
    cannot swap the surface out from under a run bound to an older commit.
    """
    if not rev or rev.startswith("-"):
        raise ValueError(f"unsafe revision: {rev!r}")
    cmd = ["git", "archive", "--format=tar", rev]
    try:
        proc = subprocess.run(cmd, cwd=pathlib.Path(repo_dir),
                              capture_output=True, check=False,
                              timeout=GIT_TIMEOUT)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"git archive {rev} timed out") from exc
    if proc.returncode != 0:
        message = proc.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(message or f"git archive {rev} failed")
    _extract_tar(proc.stdout, dest)


def surface_at_head(repo_dir: pathlib.Path, rev: str):
    with tempfile.TemporaryDirectory(prefix="evidence-head-") as temp:
        stage = pathlib.Path(temp)
        export_head(repo_dir, stage, rev)
        return compute_surface(stage)


def _origin_url(site_checkout: pathlib.Path) -> str | None:
    proc = _git(["remote", "get-url", "origin"], pathlib.Path(site_checkout),
                check=False)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


def fetch_store(remote: str, base: pathlib.Path,
                branch: str = "evidence",
                timeout: int = GIT_TIMEOUT) -> pathlib.Path | None:
    """Read-only fetch of the evidence branch into a temp tree.

    Returns the extracted branch root (or None when the branch does not
    exist yet / the fetch fails). Never writes to the site checkout.
    """
    if not remote:
        return None
    repo = pathlib.Path(base) / "git"
    repo.mkdir(parents=True, exist_ok=True)
    if _git(["init", "--quiet"], repo, check=False).returncode != 0:
        return None
    if _git(["remote", "add", "origin", remote], repo,
            check=False).returncode != 0:
        return None
    if _git(["fetch", "--quiet", "origin", branch], repo,
            check=False, timeout=timeout).returncode != 0:
        return None
    cmd = ["git", "archive", "--format=tar", "FETCH_HEAD"]
    try:
        archive = subprocess.run(cmd, cwd=repo, capture_output=True,
                                 check=False, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None
    if archive.returncode != 0 or not archive.stdout:
        return None
    tree = pathlib.Path(base) / "tree"
    try:
        _extract_tar(archive.stdout, tree)
    except (tarfile.TarError, OSError, ValueError):
        return None
    return tree


def _head_sha(repo_dir: pathlib.Path) -> str | None:
    proc = _git(["rev-parse", "--verify", "HEAD"], repo_dir, check=False)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


def _dirty_tracked(repo_dir: pathlib.Path) -> bool:
    proc = _git(["status", "--porcelain", "--untracked-files=no"], repo_dir,
                check=False)
    if proc.returncode != 0:
        return True
    return bool(proc.stdout.strip())


def decide_repo(*, repo: str, repo_dir: pathlib.Path,
                log_path: pathlib.Path, store_root: pathlib.Path | None,
                engine: str, parked: bool = False,
                state_file: pathlib.Path | None = None) -> dict:
    """Decision for one bench clone. Pure filesystem/git; no network, no
    mutation of the clone."""
    base = {"repo": repo, "warn": False, "head": None, "surface": None,
            "report": None, "date": ""}

    def skip(reason: str, *, warn: bool = False) -> dict:
        return dict(base, action="skip", reason=reason, warn=warn)

    if parked:
        return skip("parked")
    if not engine:
        return skip("engine version unknown", warn=True)
    if not (pathlib.Path(repo_dir) / ".git").exists():
        return skip("not a git clone", warn=True)
    info = last_run_info(pathlib.Path(log_path))
    if info is None:
        return skip("never run")
    if info["verdict"] != "pass" or info["exit"] != 0:
        code = info.get("exit")
        return skip(f"last run did not pass (exit={code})")
    if info["started_at"] is None:
        return skip("no run start timestamp", warn=True)
    head = _head_sha(pathlib.Path(repo_dir))
    if not head:
        return skip("no checked-out HEAD", warn=True)
    # The run must correspond to HEAD: refuse modified tracked files rather
    # than bind evidence to a surface the run might not have executed. Engine
    # outputs under .oxo-flow/ are untracked and therefore ignored here.
    if _dirty_tracked(pathlib.Path(repo_dir)):
        return skip("dirty tracked working tree", warn=True)
    engine_run, engine_reason = find_engine_run(
        pathlib.Path(repo_dir), run_start=info["started_at"],
        run_end=info["ended_at"], head=head, engine=engine)
    if engine_run is None:
        return skip(engine_reason, warn=True)
    record = _launch_record(state_file, repo)
    if record is not None:
        rec_head = record.get("head", "")
        if rec_head and rec_head != "-" and rec_head != head:
            return skip(f"recorded launch HEAD {rec_head[:12]} != clone HEAD "
                        f"{head[:12]} (HEAD changed after launch)", warn=True)
        rec_engine = record.get("engine", "")
        if rec_engine and rec_engine != "unknown" and rec_engine != engine:
            return skip(f"recorded launch engine {rec_engine} != "
                        f"BENCH_ENGINE_VERSION {engine}", warn=True)
    report, reason = select_run_report(
        pathlib.Path(repo_dir), engine_run["_started_ts"], info["ended_at"])
    if report is None:
        return skip(reason, warn=True)
    try:
        surface = surface_at_head(pathlib.Path(repo_dir), head)
    except (RuntimeError, OSError, ValueError) as exc:
        return skip(f"surface failed: {exc}", warn=True)
    if _head_sha(pathlib.Path(repo_dir)) != head:
        return skip("HEAD changed during decision", warn=True)
    if store_root is not None and store_has_current(
            store_root, repo, surface, head, engine):
        return dict(base, action="skip", reason="evidence current in store",
                    head=head, surface=surface, report=report,
                    date=info["started_date"] or date.today().isoformat())
    return dict(base, action="publish",
                reason="no current evidence in store", head=head,
                surface=surface, report=report,
                date=info["started_date"] or date.today().isoformat())


def _parked(path: pathlib.Path) -> set[str]:
    if not path.is_file():
        return set()
    return {line.strip() for line in path.read_text().splitlines()
            if line.strip()}


def _redact(text: str, secret: str | None) -> str:
    return text.replace(secret, "***") if secret else text


def run_auto_evidence(*, runs_root: pathlib.Path, park_file: pathlib.Path,
                      site_checkout: pathlib.Path, engine: str,
                      branch: str = "evidence",
                      operator: str = "oxo-bench-fleet",
                      token: str | None = None, dry_run: bool = False,
                      log=print) -> dict:
    runs_root = pathlib.Path(runs_root)
    site_checkout = pathlib.Path(site_checkout)
    parked = _parked(pathlib.Path(park_file))
    state_file = runs_root.parent / "var" / "test-state.tsv"
    repos_root = runs_root / "repos"
    repos = sorted(p.name for p in repos_root.iterdir() if p.is_dir()) \
        if repos_root.is_dir() else []
    counts = {"published": 0, "unchanged": 0, "would_publish": 0,
              "skipped": 0, "failed": 0}
    with tempfile.TemporaryDirectory(prefix="evidence-store-") as store_tmp:
        store_root = None
        remote = _origin_url(site_checkout) if site_checkout.exists() else None
        if remote:
            store_root = fetch_store(remote, pathlib.Path(store_tmp), branch)
        elif not dry_run:
            log(f"WARN site checkout missing or has no origin: {site_checkout}")
        for repo in repos:
            repo_dir = repos_root / repo
            decision = decide_repo(
                repo=repo, repo_dir=repo_dir,
                log_path=runs_root / "logs" / f"{repo}.log",
                store_root=store_root, engine=engine,
                parked=repo in parked, state_file=state_file)
            if decision["action"] == "skip":
                prefix = "WARN " if decision["warn"] else ""
                log(f"{prefix}{repo}: skip: {decision['reason']}")
                counts["skipped"] += 1
                continue
            surface = decision["surface"]
            hex_hash = surface.hash.split(":", 1)[-1]
            if dry_run:
                log(f"{repo}: would publish {surface.version}-{hex_hash[:19]}"
                    f" from {decision['report'].name}")
                counts["would_publish"] += 1
                continue
            head = decision["head"]
            if _head_sha(repo_dir) != head:
                log(f"WARN {repo}: skip: HEAD changed after decision")
                counts["skipped"] += 1
                continue
            try:
                with tempfile.TemporaryDirectory(
                        prefix="evidence-stage-") as stage_tmp:
                    stage = pathlib.Path(stage_tmp) / "repo"
                    stage.mkdir(parents=True)
                    export_head(repo_dir, stage, head)
                    data, _ = build_evidence(
                        repo_dir=stage, surface=surface,
                        commit=head, engine=engine,
                        date=decision["date"], fixture="test/fixtures",
                        report_path=decision["report"], operator=operator)
                    if _head_sha(repo_dir) != head:
                        log(f"WARN {repo}: skip: HEAD changed before publish "
                            f"(expected {head[:12]})")
                        counts["skipped"] += 1
                        continue
                    pair_dir = stage / "evidence" / "live"
                    expected = {
                        f"{surface.version}-{hex_hash}.json",
                        pathlib.Path(data["report_path"]).name,
                    }
                    for entry in pair_dir.iterdir():
                        if entry.name in expected:
                            continue
                        if entry.is_dir():
                            shutil.rmtree(entry)
                        else:
                            entry.unlink()
                    changed = publish_file_tree(
                        pair_dir,
                        f"evidence/{repo}/evidence/live", branch,
                        f"evidence: {repo} for {hex_hash[:19]}",
                        token=token, cwd=site_checkout)
                if changed:
                    log(f"{repo}: published {surface.version}-{hex_hash[:19]}"
                        f" (commit {head[:12]})")
                    counts["published"] += 1
                else:
                    log(f"{repo}: already current in store (no change)")
                    counts["unchanged"] += 1
                if _head_sha(repo_dir) != head:
                    log(f"WARN {repo}: HEAD changed after publish; evidence "
                        f"remains bound to {head[:12]}")
            except Exception as exc:  # noqa: BLE001 - one repo must not stop tick
                log(f"WARN {repo}: publish failed: "
                    f"{_redact(str(exc), token)}")
                counts["failed"] += 1
    log("publish-evidence done: "
        f"published={counts['published']} unchanged={counts['unchanged']} "
        f"would_publish={counts['would_publish']} "
        f"skipped={counts['skipped']} failed={counts['failed']}")
    return counts
