"""Automated live-evidence publication: decisions, store merge, idempotency."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import shutil
import subprocess
from datetime import datetime, timedelta, timezone

from scripts.fleet.evidence import store_has_current
from scripts.fleet.evidence_auto import (
    decide_repo,
    run_auto_evidence,
    select_run_report,
    surface_at_head,
)
from scripts.fleet.publish import publish_file_tree
from scripts.fleet.surface import compute_surface
from tests.helpers import healthy_report, make_mini_repo


def _git(repo, *args, check=True):
    return subprocess.run(["git", "-C", str(repo), *args],
                          capture_output=True, text=True, check=check)


def _git_repo(tmp_path, name="oxo-flow-mini", runs=None):
    seed = make_mini_repo(tmp_path / "seeds" / name)
    parent = (pathlib.Path(runs) / "repos") if runs else tmp_path
    target = parent / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(seed, target)
    _git(target, "init", "-q", "-b", "main")
    _git(target, "add", "-A")
    _git(target, "-c", "user.name=t", "-c", "user.email=t@t",
         "commit", "-qm", "seed")
    head = _git(target, "rev-parse", "HEAD").stdout.strip()
    return target, head


def _stage_engine_log(repo_dir, head, *, started_at, engine="0.35.1",
                      name="oxo-flow.log", dirty=False):
    log = pathlib.Path(repo_dir) / ".oxo-flow" / "logs" / name
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(
        "oxo-flow run log\n"
        f"started_at: {started_at.isoformat()}\n"
        f"oxo-flow: v{engine}\n"
        f"workflow_name: {pathlib.Path(repo_dir).name}\n"
        f"git_sha: {head}\n"
        f"workflow_git_dirty: {'true' if dirty else 'false'}\n"
    )
    return log


def _stage_pass_log(runs, name, *, exit_code=0, when=None, head=None,
                    engine="0.35.1"):
    when = when or datetime.now(timezone.utc)
    start = when - timedelta(seconds=30)
    log = pathlib.Path(runs) / "logs" / f"{name}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(
        f"=== {start.isoformat()} run start: main.oxoflow ===\n"
        "progress\n"
        f"=== {when.isoformat()} run end: exit={exit_code} ===\n"
    )
    repo_dir = pathlib.Path(runs) / "repos" / name
    if head is None:
        head = _git(repo_dir, "rev-parse", "HEAD").stdout.strip()
    _stage_engine_log(repo_dir, head,
                      started_at=start + timedelta(seconds=1),
                      engine=engine)
    reports = repo_dir / ".oxo-flow" / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    report = reports / "report-1.json"
    report.write_text(json.dumps(healthy_report()) + "\n")
    os.utime(report, (when.timestamp(), when.timestamp()))
    return report, start, when


def _write_store_pair(store_root, name, surface, head, report,
                      *, engine="0.35.1", commit=None, exit_code=0):
    live = pathlib.Path(store_root) / "evidence" / name / "evidence" / "live"
    live.mkdir(parents=True, exist_ok=True)
    hex_hash = surface.hash.split(":", 1)[1]
    report_dest = live / f"{surface.version}-{hex_hash}.report.json"
    shutil.copyfile(report, report_dest)
    data = {
        "schema_version": 1,
        "surface_version": surface.version,
        "surface_hash": surface.hash,
        "commit": commit or head,
        "engine": engine,
        "date": "2026-12-15",
        "fixture": "test/fixtures",
        "exit": exit_code,
        "report_path": f"evidence/live/{report_dest.name}",
        "report_sha256": hashlib.sha256(report_dest.read_bytes()).hexdigest(),
        "operator": "test",
    }
    (live / f"{surface.version}-{hex_hash}.json").write_text(
        json.dumps(data, indent=2) + "\n")
    return live / f"{surface.version}-{hex_hash}.json"


def _bare_and_site(tmp_path):
    bare = tmp_path / "remote.git"
    subprocess.run(["git", "init", "--quiet", "--bare", str(bare)],
                   check=True)
    site = tmp_path / "site"
    subprocess.run(["git", "init", "--quiet", "-b", "main", str(site)],
                   check=True)
    (site / "README.md").write_text("site\n")
    _git(site, "add", "-A")
    _git(site, "-c", "user.name=t", "-c", "user.email=t@t",
         "commit", "-qm", "site")
    _git(site, "remote", "add", "origin", str(bare))
    return bare, site


def test_decide_skips_when_store_current(tmp_path):
    runs = tmp_path / "runs"
    repo, head = _git_repo(tmp_path, runs=runs)
    report, _, _ = _stage_pass_log(runs, repo.name)
    surface = compute_surface(repo)
    assert surface == surface_at_head(repo, head)
    store = tmp_path / "store"
    _write_store_pair(store, repo.name, surface, head, report)
    decision = decide_repo(
        repo=repo.name, repo_dir=repo,
        log_path=runs / "logs" / f"{repo.name}.log",
        store_root=store, engine="0.35.1")
    assert decision["action"] == "skip"
    assert "current" in decision["reason"]


def test_decide_publishes_when_store_missing_or_stale(tmp_path):
    runs = tmp_path / "runs"
    repo, head = _git_repo(tmp_path, runs=runs)
    report, _, _ = _stage_pass_log(runs, repo.name)
    surface = compute_surface(repo)
    kwargs = dict(repo=repo.name, repo_dir=repo,
                  log_path=runs / "logs" / f"{repo.name}.log",
                  engine="0.35.1")
    missing = decide_repo(store_root=None, **kwargs)
    assert missing["action"] == "publish"
    store = tmp_path / "store"
    # Same surface, different engine → stale for this host.
    _write_store_pair(store, repo.name, surface, head, report,
                      engine="0.34.0")
    assert decide_repo(store_root=store, **kwargs)["action"] == "publish"
    # Wrong commit on a pair published for another HEAD.
    pair = _write_store_pair(store, repo.name, surface, head, report,
                             commit="f" * 40)
    assert decide_repo(store_root=store, **kwargs)["action"] == "publish"
    assert store_has_current(store, repo.name, surface, head, "0.35.1") is False
    assert pair.is_file()


def test_decide_skips_missing_or_ambiguous_report(tmp_path):
    runs = tmp_path / "runs"
    repo, head = _git_repo(tmp_path, runs=runs)
    when = datetime.now(timezone.utc)
    start = when - timedelta(seconds=30)
    log = runs / "logs" / f"{repo.name}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(
        f"=== {start.isoformat()} run start: main.oxoflow ===\n"
        f"=== {when.isoformat()} run end: exit=0 ===\n")
    head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    _stage_engine_log(repo, head,
                      started_at=start + timedelta(seconds=1))
    kwargs = dict(repo=repo.name, repo_dir=repo, log_path=log,
                  store_root=None, engine="0.35.1")
    missing = decide_repo(**kwargs)
    assert missing["action"] == "skip"
    assert "no report" in missing["reason"] and missing["warn"]
    reports = repo / ".oxo-flow" / "reports"
    reports.mkdir(parents=True)
    old = reports / "report-old.json"
    old.write_text("{}\n")
    old_ts = start.timestamp() - 10
    os.utime(old, (old_ts, old_ts))
    assert decide_repo(**kwargs)["action"] == "skip"  # old report ignored
    for name in ("report-a.json", "report-b.json"):
        path = reports / name
        path.write_text("{}\n")
        os.utime(path, (when.timestamp(), when.timestamp()))
    ambiguous = decide_repo(**kwargs)
    assert ambiguous["action"] == "skip"
    assert "ambiguous" in ambiguous["reason"]
    report, reason = select_run_report(repo, start.timestamp())
    assert report is None and reason == "ambiguous reports for last run"


def test_decide_skips_parked_and_failed(tmp_path):
    runs = tmp_path / "runs"
    repo, head = _git_repo(tmp_path, runs=runs)
    _stage_pass_log(runs, repo.name)
    kwargs = dict(repo=repo.name, repo_dir=repo,
                  log_path=runs / "logs" / f"{repo.name}.log",
                  store_root=None, engine="0.35.1")
    parked = decide_repo(parked=True, **kwargs)
    assert parked["action"] == "skip" and parked["reason"] == "parked"
    failed_repo, _ = _git_repo(tmp_path, name="oxo-flow-failed", runs=runs)
    _stage_pass_log(runs, failed_repo.name, exit_code=1)
    failed = decide_repo(
        repo=failed_repo.name, repo_dir=failed_repo,
        log_path=runs / "logs" / f"{failed_repo.name}.log",
        store_root=None, engine="0.35.1")
    assert failed["action"] == "skip"
    assert "did not pass" in failed["reason"]


def test_publish_file_tree_cleans_temp_dir_when_worktree_add_fails(
        tmp_path, monkeypatch):
    import pytest
    from scripts.fleet import publish as publish_mod
    bare, site = _bare_and_site(tmp_path)
    stage = tmp_path / "stage"
    stage.mkdir()
    (stage / "1-abc.json").write_text("{}\n")
    temp_root = tmp_path / "temp"
    temp_root.mkdir()
    monkeypatch.setattr(publish_mod.tempfile, "tempdir", str(temp_root))
    real_git = publish_mod._git

    def failing_git(args, cwd, check=True, timeout=publish_mod.GIT_TIMEOUT):
        if list(args[:2]) == ["worktree", "add"]:
            raise RuntimeError("worktree add failed")
        return real_git(args, cwd, check=check, timeout=timeout)

    monkeypatch.setattr(publish_mod, "_git", failing_git)
    with pytest.raises(RuntimeError, match="worktree add failed"):
        publish_file_tree(stage, "evidence/wf/evidence/live", "evidence",
                          "msg", cwd=site)
    assert list(temp_root.iterdir()) == []


def test_publish_file_tree_merges_and_is_idempotent(tmp_path):
    bare, site = _bare_and_site(tmp_path)
    seed = tmp_path / "seed"
    subprocess.run(["git", "init", "--quiet", "-b", "evidence", str(seed)],
                   check=True)
    (seed / "evidence" / "other").mkdir(parents=True)
    (seed / "evidence" / "other" / "keep.json").write_text("{}\n")
    _git(seed, "add", "-A")
    _git(seed, "-c", "user.name=t", "-c", "user.email=t@t",
         "commit", "-qm", "seed evidence")
    _git(seed, "push", "-q", str(bare), "HEAD:refs/heads/evidence")

    stage = tmp_path / "stage"
    stage.mkdir()
    (stage / "1-abc.json").write_text("{}\n")
    (stage / "1-abc.report.json").write_text("report\n")
    assert publish_file_tree(stage, "evidence/wf/evidence/live", "evidence",
                             "msg", cwd=site) is True
    listed = subprocess.run(
        ["git", "-C", str(bare), "ls-tree", "-r", "--name-only", "evidence"],
        capture_output=True, text=True, check=True).stdout
    assert "evidence/other/keep.json" in listed
    assert "evidence/wf/evidence/live/1-abc.json" in listed
    assert "evidence/wf/evidence/live/1-abc.report.json" in listed
    assert publish_file_tree(stage, "evidence/wf/evidence/live", "evidence",
                             "msg", cwd=site) is False
    revs = subprocess.run(
        ["git", "-C", str(bare), "rev-list", "--count", "evidence"],
        capture_output=True, text=True, check=True).stdout.strip()
    assert revs == "2"


def test_run_auto_evidence_publishes_pristine_and_skips_current(tmp_path):
    bench = tmp_path / "bench"
    runs = bench / "runs"
    bare, site = _bare_and_site(tmp_path)
    repo, head = _git_repo(tmp_path, runs=runs)
    report, _, _ = _stage_pass_log(runs, repo.name)
    park = bench / "etc" / "parked.txt"
    park.parent.mkdir(parents=True)
    park.write_text("")
    logs: list[str] = []
    counts = run_auto_evidence(
        runs_root=runs, park_file=park, site_checkout=site,
        engine="0.35.1", token="dummy-token", dry_run=False,
        log=logs.append)
    assert counts["published"] == 1 and counts["failed"] == 0, logs
    surface = compute_surface(repo)
    hex_hash = surface.hash.split(":", 1)[1]
    pair_path = f"evidence/{repo.name}/evidence/live/1-{hex_hash}.json"
    listed = subprocess.run(
        ["git", "-C", str(bare), "ls-tree", "-r", "--name-only", "evidence"],
        capture_output=True, text=True, check=True).stdout
    assert pair_path in listed
    assert f"evidence/{repo.name}/evidence/live/1-{hex_hash}.report.json" \
        in listed
    pair = json.loads(subprocess.run(
        ["git", "-C", str(bare), "show", f"evidence:{pair_path}"],
        capture_output=True, text=True, check=True).stdout)
    assert pair["commit"] == head
    assert pair["engine"] == "0.35.1"
    assert pair["exit"] == 0
    assert pair["surface_hash"] == surface.hash
    assert pair["report_sha256"] == hashlib.sha256(
        report.read_bytes()).hexdigest()
    # The host clone is left pristine (no evidence dir, tracked tree clean).
    assert not (repo / "evidence").exists()
    assert _git(repo, "status", "--porcelain", "--untracked-files=no"
                ).stdout == ""
    # Second tick: the store now holds the current pair → skip, no new commit.
    logs2: list[str] = []
    counts2 = run_auto_evidence(
        runs_root=runs, park_file=park, site_checkout=site,
        engine="0.35.1", token="dummy-token", dry_run=False,
        log=logs2.append)
    assert counts2["skipped"] == 1 and counts2["published"] == 0, logs2
    assert any("current in store" in line for line in logs2)
    revs = subprocess.run(
        ["git", "-C", str(bare), "rev-list", "--count", "evidence"],
        capture_output=True, text=True, check=True).stdout.strip()
    assert revs == "1"


def test_decide_skips_stale_run_when_head_advanced_after_pass(tmp_path):
    """Regression (review #172): sync-repos fast-forwarding HEAD after a
    passing run must not label the old report as evidence for the new HEAD."""
    runs = tmp_path / "runs"
    repo, old_head = _git_repo(tmp_path, runs=runs)
    report, start, when = _stage_pass_log(runs, repo.name, head=old_head)
    (repo / "main.oxoflow").write_text(
        '[workflow]\nname = "advanced"\n')
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t",
         "commit", "-qm", "advance HEAD after pass")
    new_head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    assert new_head != old_head
    decision = decide_repo(
        repo=repo.name, repo_dir=repo,
        log_path=runs / "logs" / f"{repo.name}.log",
        store_root=None, engine="0.35.1")
    assert decision["action"] == "skip"
    assert decision["warn"]
    assert "git_sha" in decision["reason"] or "HEAD changed" in decision["reason"]


def test_decide_accepts_rotated_engine_log_and_requires_matching_binding(tmp_path):
    runs = tmp_path / "runs"
    repo, head = _git_repo(tmp_path, runs=runs)
    _, start, when = _stage_pass_log(runs, repo.name, head=head)
    kwargs = dict(repo=repo.name, repo_dir=repo,
                  log_path=runs / "logs" / f"{repo.name}.log",
                  store_root=None, engine="0.35.1")
    logs = repo / ".oxo-flow" / "logs"
    current = logs / "oxo-flow.log"
    current.rename(logs / "oxo-flow.log.2")  # rotation still finds the run
    assert decide_repo(**kwargs)["action"] == "publish"
    # A newer current log from an unrelated point must not hide the run.
    (logs / "oxo-flow.log").write_text(
        "oxo-flow run log\nstarted_at: 2020-01-01T00:00:00+00:00\n"
        f"git_sha: {head}\n")
    assert decide_repo(**kwargs)["action"] == "publish"
    # Engine ran dirty: never bind a report to the HEAD surface.
    for path in logs.glob("oxo-flow.log*"):
        path.unlink()
    _stage_engine_log(repo, head, started_at=start + timedelta(seconds=1),
                      dirty=True)
    dirty = decide_repo(**kwargs)
    assert dirty["action"] == "skip" and "dirty" in dirty["reason"]
    # Missing engine log → no proof of the commit, so skip with a warning.
    for path in logs.glob("oxo-flow.log*"):
        path.unlink()
    missing = decide_repo(**kwargs)
    assert missing["action"] == "skip"
    assert "no engine log" in missing["reason"] and missing["warn"]


def test_decide_skips_when_recorded_launch_state_mismatches(tmp_path):
    runs = tmp_path / "runs"
    repo, head = _git_repo(tmp_path, runs=runs)
    _stage_pass_log(runs, repo.name, head=head)
    state = tmp_path / "test-state.tsv"
    state.write_text(
        f"{repo.name}\t{'a' * 40}\t0.35.1\t2026-12-15T00:00:00+0800\n")
    decision = decide_repo(
        repo=repo.name, repo_dir=repo,
        log_path=runs / "logs" / f"{repo.name}.log",
        store_root=None, engine="0.35.1", state_file=state)
    assert decision["action"] == "skip"
    assert "recorded launch HEAD" in decision["reason"]


def test_store_has_current_rejects_pairs_the_fleet_reader_stales(tmp_path):
    from scripts.fleet.evidence import load_live_store

    runs = tmp_path / "runs"
    repo, head = _git_repo(tmp_path, runs=runs)
    report, _, _ = _stage_pass_log(runs, repo.name, head=head)
    surface = compute_surface(repo)
    store = tmp_path / "store"
    evidence_path = _write_store_pair(
        store, repo.name, surface, head, report)
    kwargs = dict(repo=repo.name, repo_dir=repo,
                  log_path=runs / "logs" / f"{repo.name}.log",
                  store_root=store, engine="0.35.1")
    assert store_has_current(store, repo.name, surface, head, "0.35.1")
    assert decide_repo(**kwargs)["action"] == "skip"
    data = json.loads(evidence_path.read_text())
    for field, value in (("date", ""), ("schema_version", None)):
        broken = dict(data)
        if value is None:
            broken.pop(field)
        else:
            broken[field] = value
        evidence_path.write_text(json.dumps(broken))
        assert load_live_store(store / "evidence", repo.name,
                               surface)["state"] == "stale"
        assert not store_has_current(store, repo.name, surface, head,
                                     "0.35.1")
        decision = decide_repo(**kwargs)
        assert decision["action"] == "publish"


def test_decide_and_select_reject_contaminated_current_run_report(tmp_path):
    runs = tmp_path / "runs"
    repo, head = _git_repo(tmp_path, runs=runs)
    report, start, when = _stage_pass_log(runs, repo.name, head=head)
    bad = healthy_report()
    bad["sections"][1]["content"]["rows"].append(
        ["peaks::macs3_callpeak_C1_REP1", "failed", "-", "1"])
    report.write_text(json.dumps(bad) + "\n")
    os.utime(report, (when.timestamp(), when.timestamp()))
    selected, reason = select_run_report(repo, start.timestamp(),
                                         when.timestamp())
    assert selected is None and "failure-free" in reason
    assert "failed" in reason
    decision = decide_repo(
        repo=repo.name, repo_dir=repo,
        log_path=runs / "logs" / f"{repo.name}.log",
        store_root=None, engine="0.35.1")
    assert decision["action"] == "skip" and decision["warn"]
    assert "failure-free" in decision["reason"]
    assert "failed" in decision["reason"]


def test_run_auto_evidence_skips_contaminated_report_with_warning(tmp_path):
    bench = tmp_path / "bench"
    runs = bench / "runs"
    bare, site = _bare_and_site(tmp_path)
    repo, head = _git_repo(tmp_path, runs=runs)
    report, start, when = _stage_pass_log(runs, repo.name, head=head)
    bad = healthy_report()
    bad["failed_rules"] = ["stale::rule"]
    report.write_text(json.dumps(bad) + "\n")
    os.utime(report, (when.timestamp(), when.timestamp()))
    park = bench / "etc" / "parked.txt"
    park.parent.mkdir(parents=True)
    park.write_text("")
    logs: list[str] = []
    counts = run_auto_evidence(
        runs_root=runs, park_file=park, site_checkout=site,
        engine="0.35.1", token="dummy-token", log=logs.append)
    assert counts["skipped"] == 1 and counts["published"] == 0, logs
    assert any(line.startswith("WARN ") and "failure-free" in line
               for line in logs), logs
    assert subprocess.run(
        ["git", "-C", str(bare), "rev-parse", "--verify", "--quiet",
         "evidence"], capture_output=True).returncode != 0


def test_store_has_current_rejects_unclean_store_report(tmp_path):
    from scripts.fleet.evidence import load_live_store

    runs = tmp_path / "runs"
    repo, head = _git_repo(tmp_path, runs=runs)
    report, _, _ = _stage_pass_log(runs, repo.name, head=head)
    surface = compute_surface(repo)
    store = tmp_path / "store"
    pair = _write_store_pair(store, repo.name, surface, head, report)
    report_copy = pair.with_name(pair.stem + ".report.json")
    bad = healthy_report()
    bad["sections"][1]["content"]["rows"].append(
        ["stale::failed", "failed", "-", "1"])
    report_copy.write_text(json.dumps(bad) + "\n")
    data = json.loads(pair.read_text())
    data["report_sha256"] = hashlib.sha256(
        report_copy.read_bytes()).hexdigest()
    pair.write_text(json.dumps(data, indent=2) + "\n")
    assert not store_has_current(store, repo.name, surface, head, "0.35.1")
    assert load_live_store(store / "evidence", repo.name,
                           surface)["state"] == "stale"
    decision = decide_repo(
        repo=repo.name, repo_dir=repo,
        log_path=runs / "logs" / f"{repo.name}.log",
        store_root=store, engine="0.35.1")
    assert decision["action"] == "publish"


def test_surface_at_head_archives_exact_sha_not_current_head(tmp_path):
    repo, old_head = _git_repo(tmp_path)
    old_surface = compute_surface(repo)
    (repo / "main.oxoflow").write_text('[workflow]\nname = "new"\n')
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t",
         "commit", "-qm", "advance")
    new_head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    assert new_head != old_head
    assert surface_at_head(repo, old_head) == old_surface
    assert surface_at_head(repo, new_head) != old_surface


def test_run_auto_evidence_aborts_when_head_moves_during_archive(
        tmp_path, monkeypatch):
    import scripts.fleet.evidence_auto as evidence_auto

    bench = tmp_path / "bench"
    runs = bench / "runs"
    bare, site = _bare_and_site(tmp_path)
    repo, old_head = _git_repo(tmp_path, runs=runs)
    _stage_pass_log(runs, repo.name, head=old_head)
    park = bench / "etc" / "parked.txt"
    park.parent.mkdir(parents=True)
    park.write_text("")
    real_export = evidence_auto.export_head
    moved = {"done": False}

    def racing_export(repo_dir, dest, rev="HEAD"):
        if not moved["done"]:
            moved["done"] = True
            (repo / "main.oxoflow").write_text(
                '[workflow]\nname = "raced"\n')
            _git(repo, "add", "-A")
            _git(repo, "-c", "user.name=t", "-c", "user.email=t@t",
                 "commit", "-qm", "race during archive")
        real_export(repo_dir, dest, rev)

    monkeypatch.setattr(evidence_auto, "export_head", racing_export)
    logs: list[str] = []
    counts = evidence_auto.run_auto_evidence(
        runs_root=runs, park_file=park, site_checkout=site,
        engine="0.35.1", token="dummy-token", log=logs.append)
    assert counts["published"] == 0 and counts["skipped"] == 1, logs
    assert any("HEAD changed" in line for line in logs), logs
    assert subprocess.run(
        ["git", "-C", str(bare), "rev-parse", "--verify", "--quiet",
         "evidence"], capture_output=True).returncode != 0


def test_run_auto_evidence_aborts_when_head_advances_after_decision(
        tmp_path, monkeypatch):
    import scripts.fleet.evidence_auto as evidence_auto

    bench = tmp_path / "bench"
    runs = bench / "runs"
    bare, site = _bare_and_site(tmp_path)
    repo, old_head = _git_repo(tmp_path, runs=runs)
    _stage_pass_log(runs, repo.name, head=old_head)
    park = bench / "etc" / "parked.txt"
    park.parent.mkdir(parents=True)
    park.write_text("")
    real_decide = evidence_auto.decide_repo

    def racing_decide(**kwargs):
        decision = real_decide(**kwargs)
        (repo / "main.oxoflow").write_text('[workflow]\nname = "moved"\n')
        _git(repo, "add", "-A")
        _git(repo, "-c", "user.name=t", "-c", "user.email=t@t",
             "commit", "-qm", "advance after decision")
        return decision

    monkeypatch.setattr(evidence_auto, "decide_repo", racing_decide)
    logs: list[str] = []
    counts = evidence_auto.run_auto_evidence(
        runs_root=runs, park_file=park, site_checkout=site,
        engine="0.35.1", token="dummy-token", log=logs.append)
    assert counts["published"] == 0 and counts["skipped"] == 1, logs
    assert any("HEAD changed after decision" in line for line in logs), logs
    assert subprocess.run(
        ["git", "-C", str(bare), "rev-parse", "--verify", "--quiet",
         "evidence"], capture_output=True).returncode != 0


def test_run_auto_evidence_publishes_only_current_pair_files(tmp_path):
    bench = tmp_path / "bench"
    runs = bench / "runs"
    bare, site = _bare_and_site(tmp_path)
    repo, _ = _git_repo(tmp_path, runs=runs)
    legacy = repo / "evidence" / "live"
    legacy.mkdir(parents=True)
    (legacy / "1-stale.json").write_text("{}\n")
    (legacy / "1-stale.report.json").write_text("old\n")
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t",
         "commit", "-qm", "commit legacy evidence")
    head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    _stage_pass_log(runs, repo.name, head=head)
    park = bench / "etc" / "parked.txt"
    park.parent.mkdir(parents=True)
    park.write_text("")
    counts = run_auto_evidence(
        runs_root=runs, park_file=park, site_checkout=site,
        engine="0.35.1", token="dummy-token", log=lambda _line: None)
    assert counts["published"] == 1
    listed = subprocess.run(
        ["git", "-C", str(bare), "ls-tree", "-r", "--name-only", "evidence"],
        capture_output=True, text=True, check=True).stdout.splitlines()
    prefix = f"evidence/{repo.name}/evidence/live/"
    assert not any("stale" in path for path in listed), listed
    assert len([path for path in listed if path.startswith(prefix)]) == 2, listed
