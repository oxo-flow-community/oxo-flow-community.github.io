"""Automated live-evidence publication for passing bench runs."""
from __future__ import annotations

import io
import json
import pathlib
import re
import subprocess
import tarfile
import tempfile
from datetime import date, datetime, timezone

from scripts.fleet.bench import last_run_window, repo_test
from scripts.fleet.evidence import build_evidence, store_has_current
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


def _parse_run_start(window: str) -> tuple[str, datetime] | None:
    for line in window.splitlines():
        if "run start:" not in line:
            continue
        match = re.search(r"run start:", line)
        before = line[:match.start()].strip() if match else ""
        tokens = before.split()
        if tokens and tokens[-1] == "===":
            tokens.pop()
        if not tokens:
            continue
        stamp = tokens[-1].rstrip("=")
        try:
            parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        except ValueError:
            continue
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return stamp, parsed
    return None


def last_run_info(log_path: pathlib.Path) -> dict | None:
    """Verdict/exit plus start time of the last-run window.

    Verdict and exit come from bench.repo_test so the automation reads the
    log exactly as the heartbeat does; the timestamp is parsed from the
    window's `=== <ISO> run start:` line to anchor report selection.
    """
    log_path = pathlib.Path(log_path)
    entry = repo_test(log_path)
    if entry is None:
        return None
    window = last_run_window(log_path)
    parsed = _parse_run_start(window)
    started_iso = parsed[0] if parsed else ""
    started_at = parsed[1].timestamp() if parsed else None
    started_date = parsed[1].date().isoformat() if parsed else ""
    return {
        "verdict": entry.get("verdict"),
        "exit": entry.get("exit"),
        "started_at": started_at,
        "started_iso": started_iso,
        "started_date": started_date,
    }


def select_run_report(repo_dir: pathlib.Path,
                      started_at: float | None) -> tuple[pathlib.Path | None, str]:
    """Pick the single report JSON produced by the last run, or explain why
    we cannot (absent, ambiguous, or not JSON)."""
    if started_at is None:
        return None, "no run start timestamp"
    reports_dir = pathlib.Path(repo_dir) / ".oxo-flow" / "reports"
    try:
        candidates = [
            (path.stat().st_mtime, path)
            for path in reports_dir.glob("report-*.json")
            if path.is_file() and path.stat().st_mtime >= started_at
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
    return report, "ok"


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


def export_head(repo_dir: pathlib.Path, dest: pathlib.Path) -> None:
    """Extract the checked-out commit's tree into dest (a pristine surface)."""
    cmd = ["git", "archive", "--format=tar", "HEAD"]
    try:
        proc = subprocess.run(cmd, cwd=pathlib.Path(repo_dir),
                              capture_output=True, check=False,
                              timeout=GIT_TIMEOUT)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("git archive HEAD timed out") from exc
    if proc.returncode != 0:
        message = proc.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(message or "git archive HEAD failed")
    _extract_tar(proc.stdout, dest)


def surface_at_head(repo_dir: pathlib.Path):
    with tempfile.TemporaryDirectory(prefix="evidence-head-") as temp:
        stage = pathlib.Path(temp)
        export_head(repo_dir, stage)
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
                engine: str, parked: bool = False) -> dict:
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
    report, reason = select_run_report(pathlib.Path(repo_dir),
                                      info["started_at"])
    if report is None:
        return skip(reason, warn=True)
    try:
        surface = surface_at_head(pathlib.Path(repo_dir))
    except (RuntimeError, OSError, ValueError) as exc:
        return skip(f"surface failed: {exc}", warn=True)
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
                parked=repo in parked)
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
            try:
                with tempfile.TemporaryDirectory(
                        prefix="evidence-stage-") as stage_tmp:
                    stage = pathlib.Path(stage_tmp)
                    export_head(repo_dir, stage)
                    build_evidence(
                        repo_dir=stage, surface=surface,
                        commit=decision["head"], engine=engine,
                        date=decision["date"], fixture="test/fixtures",
                        report_path=decision["report"], operator=operator)
                    changed = publish_file_tree(
                        stage / "evidence" / "live",
                        f"evidence/{repo}/evidence/live", branch,
                        f"evidence: {repo} for {hex_hash[:19]}",
                        token=token, cwd=site_checkout)
                if changed:
                    log(f"{repo}: published {surface.version}-{hex_hash[:19]}"
                        f" (commit {decision['head'][:12]})")
                    counts["published"] += 1
                else:
                    log(f"{repo}: already current in store (no change)")
                    counts["unchanged"] += 1
            except Exception as exc:  # noqa: BLE001 - one repo must not stop tick
                log(f"WARN {repo}: publish failed: "
                    f"{_redact(str(exc), token)}")
                counts["failed"] += 1
    log("publish-evidence done: "
        f"published={counts['published']} unchanged={counts['unchanged']} "
        f"would_publish={counts['would_publish']} "
        f"skipped={counts['skipped']} failed={counts['failed']}")
    return counts
