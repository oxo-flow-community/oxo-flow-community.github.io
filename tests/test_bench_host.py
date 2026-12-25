"""Bench-host portability: unified BENCH_HOME root, repo-shipped bootstrap.

Covers scripts/bench-host/* and the BENCH_HOME-derived defaults in the
live-test scripts. See docs/about/operations.md "Bench heartbeat".
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
BENCH_HOST = REPO / "scripts" / "bench-host"

SHELL_SCRIPTS = [
    BENCH_HOST / "bootstrap.sh",
    BENCH_HOST / "publish-bench.sh",
    BENCH_HOST / "oxo-node",
    BENCH_HOST / "autolaunch.sh",
    BENCH_HOST / "ff-site.sh",
    BENCH_HOST / "sync-repos.sh",
    BENCH_HOST / "env-prebuild.sh",
    BENCH_HOST / "publish-evidence.sh",
    BENCH_HOST / "dispatch-watch.sh",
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


def test_publisher_cleans_heartbeat_temp_dir(tmp_path, monkeypatch):
    """The heartbeat staging dir must be removed on success and on publish
    failure so five-minute cron ticks do not leak /tmp/oxo-bench-* dirs."""
    mod = _publisher_module()
    runs = tmp_path / "runs"
    (runs / "logs").mkdir(parents=True)
    temp_root = tmp_path / "temp"
    temp_root.mkdir()
    seen = []
    monkeypatch.setattr(mod, "_running_lanes", lambda _runs: [])
    monkeypatch.setattr(mod.tempfile, "tempdir", str(temp_root))
    args = ["--runs-root", str(runs), "--park-file",
            str(tmp_path / "parked.txt"), "--host", "h",
            "--engine", "0.38.1", "--token", "x"]

    def fake_publish(status_dir, branch, message, **kwargs):
        path = pathlib.Path(status_dir)
        seen.append(path)
        assert (path / "bench.json").is_file()
        assert json.loads((path / "bench.json").read_text())[
            "engine"] == "0.38.1"

    monkeypatch.setattr(mod, "publish_status_tree", fake_publish)
    assert mod.main(args) == 0
    assert len(seen) == 1
    assert not seen[0].exists()
    assert list(temp_root.iterdir()) == []

    def failing_publish(status_dir, branch, message, **kwargs):
        seen.append(pathlib.Path(status_dir))
        raise RuntimeError("push failed")

    monkeypatch.setattr(mod, "publish_status_tree", failing_publish)
    with pytest.raises(RuntimeError, match="push failed"):
        mod.main(args)
    assert len(seen) == 2
    assert not seen[1].exists()
    assert list(temp_root.iterdir()) == []


def test_publisher_running_lanes_counts_orphaned_flock(tmp_path, monkeypatch):
    mod = _publisher_module()
    runs = tmp_path / "runs"
    orphan = runs / "repos" / "oxo-flow-orphan"
    orphan.mkdir(parents=True)
    calls = []

    class Result:
        def __init__(self, stdout):
            self.stdout = stdout

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        if "flock" in " ".join(cmd):
            return Result("321 flock --close /x/oxo-run.lock bash -c x\n")
        return Result("")

    monkeypatch.setattr(mod.subprocess, "run", fake_run)

    def fake_readlink(path):
        if path == "/proc/321/cwd":
            return str(orphan)
        raise OSError(path)

    monkeypatch.setattr(mod.os, "readlink", fake_readlink)
    lanes = mod._running_lanes(runs)
    assert lanes == [{"repo": "oxo-flow-orphan", "pid": "321"}]
    assert any("flock" in " ".join(call) for call in calls)
    assert any("wf-run.sh" in " ".join(call) for call in calls)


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
                or '[ -d "$HOME/community-runs/logs" ]' in ln
                or "mv " in ln), ln


def test_bootstrap_real_run_migrates_legacy_community_runs(tmp_path):
    """Regression: the legacy migration must actually fire on a fresh host.

    The tree creation must not pre-create runs/repos before the migration
    guard (that made the branch dead code — reviewer-found bug).
    """
    home = tmp_path / "home"
    bench = tmp_path / "bench"
    legacy_repo = home / "community-runs" / "repos" / "oxo-flow-circrna"
    legacy_repo.mkdir(parents=True)
    (legacy_repo / "main.oxoflow").write_text("# placeholder\n")
    (home / "community-runs" / "logs").mkdir()
    token_src = home / ".config" / "oxo" / "bench-token"
    token_src.parent.mkdir(parents=True)
    token_src.write_text("tok-secret\n")

    # Local origin so the site clone needs no network.
    seed = tmp_path / "seed"
    subprocess.run(["git", "init", "-q", "-b", "main", str(seed)], check=True)
    (seed / "README.md").write_text("seed\n")
    subprocess.run(["git", "-C", str(seed), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(seed), "-c", "user.email=t@t",
                    "-c", "user.name=t", "commit", "-qm", "seed"], check=True)

    # crontab shim: records the installed crontab instead of touching the host.
    record = tmp_path / "crontab-record"
    record.write_text(
        "# my own research job\n0 3 * * * /bin/backup.sh\n"
        "*/30 * * * * /bin/bash /old/place/site/scripts/bench-host/dispatch-watch.sh\n")
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "crontab").write_text(
        '#!/bin/bash\n'
        'if [ "$1" = "-l" ]; then cat "$CRONTAB_RECORD" 2>/dev/null; '
        'else cat > "$CRONTAB_RECORD"; fi\n'
    )
    (shim / "crontab").chmod(0o755)

    env = dict(os.environ,
               HOME=str(home), BENCH_HOME=str(bench),
               BENCH_SITE_REPO=str(seed), BENCH_SITE_BRANCH="main",
               CRONTAB_RECORD=str(record),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    subprocess.run(["bash", str(BENCH_HOST / "bootstrap.sh")],
                   cwd=REPO, env=env, capture_output=True, text=True, check=True)

    # Migration really happened (the reviewer-found bug made this dead code).
    assert (bench / "runs" / "repos" / "oxo-flow-circrna").is_dir()
    assert (bench / "runs" / "logs").is_dir()
    assert not (home / "community-runs" / "repos").exists()
    assert not (home / "community-runs" / "logs").exists()

    # Config + token landed with correct permissions.
    assert (bench / "etc" / "host.env").is_file()
    token = bench / "etc" / "bench-token"
    assert token.read_text() == "tok-secret\n"
    assert (token.stat().st_mode & 0o777) == 0o600

    # Site cloned from the local origin.
    assert (bench / "site" / ".git").is_dir()

    # Installed crontab: our block present, unrelated user lines preserved.
    installed = record.read_text()
    assert "# BEGIN oxo-bench" in installed and "# END oxo-bench" in installed
    assert str(bench) in installed and "publish-bench.sh" in installed
    assert "0 3 * * * /bin/backup.sh" in installed
    assert installed.count("dispatch-watch.sh") == 1
    assert "/old/place/site/scripts/bench-host/dispatch-watch.sh" not in installed
    assert "community-runs" not in installed


def test_autolaunch_dry_run_plan(tmp_path):
    """Dry run must print a launch plan, prefer never-run > failed > green,
    and launch nothing."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    for name, wf, verdict in (
        ("oxo-flow-never-run", "never-run.oxoflow", None),
        ("oxo-flow-broken", "main.oxoflow", "run end: exit=1"),
        ("oxo-flow-green", "green.oxoflow", "run end: exit=0"),
        ("oxo-flow-parked", "main.oxoflow", None),
    ):
        d = repos / name
        d.mkdir(parents=True)
        if wf != "main.oxoflow":
            (d / wf).write_text("# wf\n")
        else:
            (d / "main.oxoflow").write_text("# wf\n")
        if verdict:
            (bench / "runs" / "logs").mkdir(parents=True, exist_ok=True)
            (bench / "runs" / "logs" / f"{name}.log").write_text(
                "=== 2026-12-12T10:00:00+08:00 run end: exit=0 ===\n"
                if "green" in name else
                "=== 2026-12-12T10:00:00+08:00 run end: exit=1 ===\n"
            )
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("oxo-flow-parked\n")

    env = dict(os.environ, BENCH_HOME=str(bench))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    out = proc.stdout
    assert "+ launch oxo-flow-never-run (never-run.oxoflow)" in out
    assert "oxo-flow-broken" in out
    assert "oxo-flow-parked" not in out       # parked repos are never launched
    # Never-run and failed outrank green; at most MAX_LANES launches planned
    # (the two chosen repos hash to distinct lanes: never-run lane0, broken
    # lane1).
    planned = [ln for ln in out.splitlines() if "+ launch" in ln]
    assert len(planned) == 2
    assert "oxo-flow-green" not in out


def test_autolaunch_respects_lane_occupancy(tmp_path):
    """Two running lanes -> the drainer must plan nothing."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    d = repos / "oxo-flow-thing"
    d.mkdir(parents=True)
    (d / "thing.oxoflow").write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")

    # Shim pgrep to report one wf-run process whose cwd is a repo dir.
    shim = tmp_path / "shim"
    shim.mkdir()
    fake_cwd = repos / "oxo-flow-other"   # a second repo "running"
    fake_cwd.mkdir(parents=True)
    (shim / "pgrep").write_text(
        "#!/bin/bash\nprintf '%s %s\\n' 123 'bash wf-run.sh thing'\n"
    )
    (shim / "pgrep").chmod(0o755)
    # readlink of /proc/123/cwd is Linux-only; shim it too.
    (shim / "readlink").write_text(
        "#!/bin/bash\nprintf '%s\\n' \"$fake_cwd\"\n"
    )
    (shim / "readlink").chmod(0o755)

    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}",
               fake_cwd=str(fake_cwd))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    # One wf-run counted -> only 1 launch slot, and the RUNNING repo itself
    # must never be re-launched.
    assert "oxo-flow-other" not in proc.stdout


def test_autolaunch_counts_orphaned_flock_lane(tmp_path):
    """A flock whose wf-run.sh parent died still occupies the lane.

    Operators do kill a stuck wf-run.sh; the engine child keeps the lane
    lock, and the flock's cwd is still the repo. Counting only wf-run.sh
    made the drainer see zero lanes and relaunch that repo on every tick
    (observed: five engines queued behind one repo's lane lock).
    """
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    orphan = repos / "oxo-flow-orphan"
    orphan.mkdir(parents=True)
    (orphan / "orphan.oxoflow").write_text("# wf\n")
    other = repos / "oxo-flow-other"
    other.mkdir(parents=True)
    (other / "other.oxoflow").write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")

    shim = tmp_path / "shim"
    shim.mkdir()
    # No wf-run.sh process; one orphaned flock whose cwd is `orphan`.
    (shim / "pgrep").write_text(
        "#!/bin/bash\n"
        "case \"$*\" in\n"
        "  *oxo-run*) printf '%s %s\\n' 321 'flock --close /x/oxo-run.lock bash -c x' ;;\n"
        "  *) exit 1 ;;\n"
        "esac\n"
    )
    (shim / "pgrep").chmod(0o755)
    (shim / "readlink").write_text(
        "#!/bin/bash\nprintf '%s\\n' \"$fake_cwd\"\n"
    )
    (shim / "readlink").chmod(0o755)

    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}",
               fake_cwd=str(orphan))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    assert "oxo-flow-orphan" not in proc.stdout
    # One lane occupied -> one free slot for the other repo.
    assert "+ launch oxo-flow-other" in proc.stdout


def test_ff_site_fast_forwards_clean_tree_only(tmp_path):
    """ff-site.sh advances a clean checkout and never touches a dirty one.

    The host's cron block installs once; this script is what makes merged
    site changes reach the host without re-running bootstrap. A dirty tree
    means an operator hot-patch — leave it for a human, do not discard.
    """
    def git(*args, cwd):
        return subprocess.run(["git", *args], cwd=cwd, check=True,
                              capture_output=True, text=True)

    def commit(cwd, name, text):
        (cwd / name).write_text(text)
        git("add", name, cwd=cwd)
        git("-c", "user.email=t@t", "-c", "user.name=t",
            "commit", "-qm", name, cwd=cwd)

    origin = tmp_path / "origin"
    origin.mkdir()
    git("init", "-q", "-b", "main", cwd=origin)
    commit(origin, "a.txt", "one\n")
    bench = tmp_path / "bench"
    bench.mkdir()
    git("clone", "-q", str(origin), str(bench / "site"), cwd=tmp_path)

    commit(origin, "b.txt", "two\n")
    env = dict(os.environ, BENCH_HOME=str(bench))
    run = lambda: subprocess.run(  # noqa: E731
        ["bash", str(BENCH_HOST / "ff-site.sh")],
        env=env, capture_output=True, text=True, check=True,
    )
    run()
    head = lambda: git("rev-parse", "HEAD", cwd=bench / "site").stdout.strip()
    assert head() == git("rev-parse", "HEAD", cwd=origin).stdout.strip()
    synced = head()

    # Dirty clone: a further upstream commit must not be applied, and the
    # local edit must survive byte-for-byte.
    commit(origin, "c.txt", "three\n")
    (bench / "site" / "a.txt").write_text("local edit\n")
    run()
    assert head() == synced
    assert (bench / "site" / "a.txt").read_text() == "local edit\n"


def test_autolaunch_ignores_matching_process_outside_repos(tmp_path):
    """A matching argv outside a catalog checkout is not a lane.

    An operator's diagnostic pgrep (its own argv names wf-run.sh) was once
    counted as a running repo, cutting the tick to one launch slot.
    """
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    for name, wf in (("oxo-flow-a", "a.oxoflow"),
                     ("oxo-flow-b", "main.oxoflow")):
        d = repos / name
        d.mkdir(parents=True)
        (d / wf).write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "pgrep").write_text(
        "#!/bin/bash\nprintf '%s %s\\n' 123 'bash wf-run.sh x'\n")
    (shim / "pgrep").chmod(0o755)
    # cwd outside $RUNS_ROOT/repos: must be ignored.
    (shim / "readlink").write_text(
        f"#!/bin/bash\nprintf '%s\\n' '{tmp_path}'\n")
    (shim / "readlink").chmod(0o755)
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO,
        env=dict(os.environ, BENCH_HOME=str(bench),
                 PATH=f"{shim}{os.pathsep}{os.environ['PATH']}"),
        capture_output=True, text=True, check=True,
    )
    planned = [ln for ln in proc.stdout.splitlines() if "+ launch" in ln]
    assert len(planned) == 2, proc.stdout  # two free lanes, not one


def test_sync_repos_dry_run_reads_registry(tmp_path):
    """Dry run must enumerate the catalog from data/pipelines.json (the
    registry is the source of truth for which workflows get live-tested)."""
    bench = tmp_path / "bench"
    site = bench / "site"
    (site / "data").mkdir(parents=True)
    (site / "data" / "pipelines.json").write_text(json.dumps([
        {"name": "oxo-flow-alpha", "repo_url": "https://example.com/a.git"},
        {"name": "oxo-flow-beta", "repo_url": ""},
        {"name": "oxo-flow-gamma", "repo_url": "https://example.com/g.git"},
    ]))
    # gamma is a real repo with a commit (ff branch), not empty debris.
    gamma = bench / "runs" / "repos" / "oxo-flow-gamma"
    subprocess.run(["git", "init", "-q", "-b", "main", str(gamma)], check=True)
    (gamma / "keep.txt").write_text("x\n")
    subprocess.run(["git", "-C", str(gamma), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(gamma), "-c", "user.email=t@t",
                    "-c", "user.name=t", "commit", "-qm", "seed"], check=True)

    env = dict(os.environ, BENCH_HOME=str(bench))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "sync-repos.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    out = proc.stdout
    assert "git clone https://example.com/a.git" in out  # missing -> clone
    assert "ff" in out                                    # present -> ff
    assert "skip oxo-flow-beta" in out                    # no repo_url -> skipped
    assert not (bench / "runs" / "repos" / "oxo-flow-beta").exists()


def test_sync_repos_never_deletes_pregit_dir(tmp_path):
    """Regression (reviewer-found): a pre-existing directory WITHOUT .git
    (e.g. a .git-corrupted repo carrying .oxo-flow run state) must be left
    untouched, never rm -rf'ed by a failed clone."""
    bench = tmp_path / "bench"
    site = bench / "site"
    (site / "data").mkdir(parents=True)
    (site / "data" / "pipelines.json").write_text(json.dumps([
        {"name": "oxo-flow-hurt", "repo_url": "https://example.com/h.git"},
    ]))
    dest = bench / "runs" / "repos" / "oxo-flow-hurt"
    (dest / ".oxo-flow").mkdir(parents=True)
    (dest / "notes.txt").write_text("precious\n")
    (dest / ".oxo-flow" / "checkpoint.json").write_text("{}\n")

    # git shim: clone refuses (dir not empty) — the exact legacy trigger.
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "git").write_text(
        "#!/bin/bash\n"
        'if [ "$1" = "clone" ]; then echo "fatal: destination path already exists" >&2; exit 128; fi\n'
        "exit 0\n"
    )
    (shim / "git").chmod(0o755)
    # pgrep shim: no wf-run running.
    (shim / "pgrep").write_text("#!/bin/bash\nexit 1\n")
    (shim / "pgrep").chmod(0o755)

    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    subprocess.run(["bash", str(BENCH_HOST / "sync-repos.sh")],
                   cwd=REPO, env=env, capture_output=True, text=True, check=True)

    assert (dest / "notes.txt").read_text() == "precious\n"
    assert (dest / ".oxo-flow" / "checkpoint.json").exists()


def test_autolaunch_green_tiebreak_prefers_older(tmp_path):
    """Regression (reviewer-found): within the green tier the OLDER green
    verdict launches first — the timestamp key must be the ISO field, not
    the leading '===' decoration."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    logs = bench / "runs" / "logs"
    logs.mkdir(parents=True)
    for name, ts in (("oxo-flow-newer-b", "2026-12-12T11:00:00+08:00"),
                     ("oxo-flow-older", "2026-12-12T09:00:00+08:00")):
        d = repos / name
        d.mkdir(parents=True)
        (d / "main.oxoflow").write_text("# wf\n")
        (logs / f"{name}.log").write_text(
            f"=== {ts} run end: exit=0 ===\n"
        )
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")

    env = dict(os.environ, BENCH_HOME=str(bench))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    planned = [ln for ln in proc.stdout.splitlines() if "+ launch" in ln]
    assert len(planned) == 2                      # two free lanes (lanes 0/1)
    assert "oxo-flow-older" in planned[0]         # older green outranks newer
    assert "oxo-flow-newer-b" in planned[1]


def test_autolaunch_skips_occupied_lane_and_picks_other(tmp_path):
    """Two repos mapping to one lane must not fill both slots while the other
    lane is free (echo-based cksum lanes: broken 1, failed 1, newer 0)."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    logs = bench / "runs" / "logs"
    logs.mkdir(parents=True)
    for name, ts in (("oxo-flow-broken", "2026-12-12T09:00:00+08:00"),
                     ("oxo-flow-failed", "2026-12-12T09:05:00+08:00"),
                     ("oxo-flow-newer", "2026-12-12T09:10:00+08:00")):
        d = repos / name
        d.mkdir(parents=True)
        (d / "main.oxoflow").write_text("# wf\n")
        (logs / f"{name}.log").write_text(
            f"=== {ts} run end: exit=0 ===\n"
        )
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")

    env = dict(os.environ, BENCH_HOME=str(bench))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    planned = [ln for ln in proc.stdout.splitlines() if "+ launch" in ln]
    assert len(planned) == 2
    assert "oxo-flow-broken" in planned[0]      # oldest green, lane 1
    assert "oxo-flow-newer" in planned[1]       # other lane 0
    assert "oxo-flow-failed" not in proc.stdout  # same lane 1 skipped


def test_autolaunch_scales_with_bench_max_lanes(tmp_path):
    """BENCH_MAX_LANES raises the concurrency bound and the lane planner
    spreads launches across distinct lanes (oxo-flow-a/b/c/d hash to lanes
    2/3/0/1 under BENCH_MAX_LANES=4)."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    for name in ("oxo-flow-a", "oxo-flow-b", "oxo-flow-c", "oxo-flow-d"):
        d = repos / name
        d.mkdir(parents=True)
        (d / "main.oxoflow").write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")

    env = dict(os.environ, BENCH_HOME=str(bench), BENCH_MAX_LANES="4")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    planned = [ln for ln in proc.stdout.splitlines() if "+ launch" in ln]
    assert len(planned) == 4, proc.stdout
    for repo in ("oxo-flow-a", "oxo-flow-b", "oxo-flow-c", "oxo-flow-d"):
        assert any(repo in ln for ln in planned), proc.stdout


def test_autolaunch_invalid_bench_max_lanes_falls_back_to_two(tmp_path):
    """A non-numeric, zero, or out-of-range lane count falls back to 2."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    for name in ("oxo-flow-a", "oxo-flow-b", "oxo-flow-c", "oxo-flow-d"):
        d = repos / name
        d.mkdir(parents=True)
        (d / "main.oxoflow").write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")

    for raw in ("bogus", "0", "65", "-1", "9" * 20):
        env = dict(os.environ, BENCH_HOME=str(bench),
                   BENCH_MAX_LANES=raw)
        proc = subprocess.run(
            ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
            cwd=REPO, env=env, capture_output=True, text=True, check=True,
        )
        planned = [ln for ln in proc.stdout.splitlines() if "+ launch" in ln]
        assert len(planned) == 2, (raw, proc.stdout)


def test_autolaunch_skips_lane_held_by_running_repo(tmp_path):
    """A running repo reserves its lane; the next candidate on that lane is
    skipped and a candidate on the free lane is planned instead."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    logs = bench / "runs" / "logs"
    logs.mkdir(parents=True)
    orphan = repos / "oxo-flow-orphan"        # lane 1 (running)
    orphan.mkdir(parents=True)
    (orphan / "main.oxoflow").write_text("# wf\n")
    for name, ts in (("oxo-flow-broken", "2026-12-12T09:00:00+08:00"),
                     ("oxo-flow-newer", "2026-12-12T09:10:00+08:00")):
        d = repos / name
        d.mkdir(parents=True)
        (d / "main.oxoflow").write_text("# wf\n")
        (logs / f"{name}.log").write_text(
            f"=== {ts} run end: exit=0 ===\n"
        )
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")

    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "pgrep").write_text(
        "#!/bin/bash\nprintf '%s %s\\n' 123 'bash wf-run.sh main.oxoflow'\n")
    (shim / "pgrep").chmod(0o755)
    (shim / "readlink").write_text(
        "#!/bin/bash\nprintf '%s\\n' \"$fake_cwd\"\n")
    (shim / "readlink").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}",
               fake_cwd=str(orphan))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    planned = [ln for ln in proc.stdout.splitlines() if "+ launch" in ln]
    assert len(planned) == 1
    assert "oxo-flow-newer" in planned[0]        # free lane 0
    assert "oxo-flow-broken" not in proc.stdout  # lane 1 held by orphan


def test_bootstrap_cron_block_has_all_lines():
    text = (BENCH_HOST / "bootstrap.sh").read_text()
    for marker in ("bench-host/publish-bench.sh",
                   "live-test/lane-supervisor.sh",
                   "live-test/disk-watchdog.sh",
                   "bench-host/autolaunch.sh",
                   "bench-host/ff-site.sh",
                   "bench-host/sync-repos.sh",
                   "bench-host/env-prebuild.sh",
                   "bench-host/publish-evidence.sh",
                   "bench-host/dispatch-watch.sh"):
        assert f"/bin/bash $BENCH_HOME/site/scripts/{marker}" in text


def test_sync_repos_recovers_hijacked_empty_clone(tmp_path):
    """Regression (fleet rollout finding): flaky egress can make a clone
    'succeed' with zero commits. The debris must be re-cloned, and the
    next tick must not wedge on an unborn-HEAD ff failure."""
    bench = tmp_path / "bench"
    site = bench / "site"
    (site / "data").mkdir(parents=True)
    (site / "data" / "pipelines.json").write_text(json.dumps([
        {"name": "oxo-flow-mag", "repo_url": "https://example.com/mag.git"},
    ]))
    dest = bench / "runs" / "repos" / "oxo-flow-mag"
    # Pre-stage the debris exactly as the hijacked tick left it: .git with
    # an unborn HEAD and nothing checked out.
    (dest / ".git").mkdir(parents=True)

    # git shim: pure passthrough (the hijack already happened last tick —
    # it is pre-staged as the empty .git debris above).
    seed = tmp_path / "seed"
    subprocess.run(["git", "init", "-q", "-b", "main", str(seed)], check=True)
    (seed / "main.oxoflow").write_text("# wf\n")
    subprocess.run(["git", "-C", str(seed), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(seed), "-c", "user.email=t@t",
                    "-c", "user.name=t", "commit", "-qm", "seed"], check=True)
    calls = tmp_path / "git-calls"
    shim = tmp_path / "shim"
    shim.mkdir()
    # Bake the real git's absolute path in: PATH inside the sandbox is
    # shimmed, and `command -v -p git` is not trustworthy on every bash.
    real_git = shutil.which("git")
    assert real_git, "git must exist to build the shim"
    (shim / "git").write_text(
        "#!/bin/bash\n"
        f'RGIT="{real_git}"   # resolved outside the shimmed PATH\n'
        'echo "$1" >> "$GIT_CALLS"\n'
        'exec "$RGIT" "$@"\n'
    )
    (shim / "git").chmod(0o755)
    (shim / "pgrep").write_text("#!/bin/bash\nexit 1\n")
    (shim / "pgrep").chmod(0o755)

    # The registry URL points at the local seed so every real clone is local.
    (site / "data" / "pipelines.json").write_text(json.dumps([
        {"name": "oxo-flow-mag", "repo_url": str(seed)},
    ]))
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}",
               GIT_CALLS=str(calls))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "sync-repos.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    # Real (non-dry) runs log to the file, not stdout.
    log_text = (bench / "var" / "log" / "sync-repos.log").read_text()
    assert "empty clone (no commits) — re-cloning" in log_text
    assert "re-cloned oxo-flow-mag" in log_text
    # The recovered repo has a real commit and the workflow file.
    head = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True)
    assert len(head.stdout.strip()) == 40
    assert (dest / "main.oxoflow").exists()
    # A second sync tick must ff cleanly, not wedge on unborn HEAD.
    subprocess.run(
        ["bash", str(BENCH_HOST / "sync-repos.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    log_text2 = (bench / "var" / "log" / "sync-repos.log").read_text()
    assert "ff failed" not in log_text2


def test_sync_repos_bounds_network_git_calls(tmp_path):
    """A hung egress fetch must not block every remaining repo: network git
    commands run under timeout -k 10 $SYNC_GIT_TIMEOUT_SECS."""
    bench = tmp_path / "bench"
    site = bench / "site"
    (site / "data").mkdir(parents=True)
    seed = tmp_path / "seed"
    subprocess.run(["git", "init", "-q", "-b", "main", str(seed)], check=True)
    (seed / "main.oxoflow").write_text("# wf\n")
    subprocess.run(["git", "-C", str(seed), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(seed), "-c", "user.email=t@t",
                    "-c", "user.name=t", "commit", "-qm", "seed"], check=True)
    (site / "data" / "pipelines.json").write_text(json.dumps([
        {"name": "oxo-flow-mag", "repo_url": str(seed)},
    ]))
    shim = tmp_path / "shim"
    shim.mkdir()
    calls = tmp_path / "timeout-calls"
    (shim / "timeout").write_text(
        "#!/bin/bash\n"
        'printf "%s\\n" "$*" >> "$TIMEOUT_CALLS"\n'
        "shift 3\n"
        'exec "$@"\n'
    )
    (shim / "timeout").chmod(0o755)
    (shim / "pgrep").write_text("#!/bin/bash\nexit 1\n")
    (shim / "pgrep").chmod(0o755)
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "host.env").write_text("SYNC_GIT_TIMEOUT_SECS=9\n")
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}",
               TIMEOUT_CALLS=str(calls))
    env.pop("SYNC_GIT_TIMEOUT_SECS", None)
    subprocess.run(["bash", str(BENCH_HOST / "sync-repos.sh")],
                   cwd=REPO, env=env, capture_output=True, text=True, check=True)
    recorded = calls.read_text()
    assert "-k 10 9 git clone --quiet" in recorded
    assert (bench / "runs" / "repos" / "oxo-flow-mag" / "main.oxoflow").exists()


def test_autolaunch_hands_engine_launcher_to_wf_run(tmp_path):
    """Regression (fleet rollout): launches failed exit=127 because the
    engine was not on PATH — autolaunch must hand wf-run an explicit
    OXO_BIN (default: the repo's bench-host/oxo-node) and BENCH_HOME."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    d = repos / "oxo-flow-thing"
    d.mkdir(parents=True)
    (d / "thing.oxoflow").write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    # A fake site checkout whose wf-run records its environment instead of
    # running an engine.
    fake_wf_run = bench / "site" / "scripts" / "live-test" / "wf-run.sh"
    fake_wf_run.parent.mkdir(parents=True)
    record = bench / "var" / "wf-run-env.txt"
    (bench / "var").mkdir(parents=True)
    # macOS has no setsid; shim it as a passthrough for the detached launch.
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    fake_wf_run.write_text(
        "#!/bin/bash\n"
        f'printf \'OXO_BIN=%s BENCH_HOME=%s LANES=%s\\n\' "$OXO_BIN" "$BENCH_HOME" '
        f'"$BENCH_MAX_LANES" >> "{record}"\n'
        "exit 0\n"
    )

    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    env.pop("BENCH_MAX_LANES", None)
    subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    time.sleep(2)  # the detached launch needs a moment
    assert record.exists(), "fake wf-run never ran"
    line = record.read_text().strip()
    oxo = line.split("OXO_BIN=")[1].split(" ")[0]
    assert oxo == str(bench / "site" / "scripts" / "bench-host" / "oxo-node")
    assert f"BENCH_HOME={bench}" in line
    assert line.endswith("LANES=2")
    # host.env lane configuration reaches wf-run on the next launch.
    (bench / "etc" / "host.env").write_text("BENCH_MAX_LANES=4\n")
    subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    time.sleep(2)
    assert record.read_text().splitlines()[-1].endswith("LANES=4")


def _launch_env_shims(tmp_path):
    """setsid passthrough for detached launches on macOS."""
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    return shim


def _launch_env_bench(tmp_path):
    """Bench with two repos on distinct lanes and a wf-run shim recording
    the environment each launch received."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    (bench / "etc" / "profiles").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    for name, wf in (("oxo-flow-alpha", "main.oxoflow"),
                     ("oxo-flow-thing", "thing.oxoflow")):
        d = repos / name
        d.mkdir(parents=True)
        (d / wf).write_text("# wf\n")
    fake_wf_run = bench / "site" / "scripts" / "live-test" / "wf-run.sh"
    fake_wf_run.parent.mkdir(parents=True)
    fake_wf_run.write_text(
        "#!/bin/bash\n"
        'repo=$(basename "$PWD")\n'
        f'out="{bench}/var/launch-env-$repo.txt"\n'
        'printf "TEST_BENCH_PROXY=%s\\n" "${TEST_BENCH_PROXY-}" > "$out"\n'
        'printf "OXO_FLOW_ENV_PASSTHROUGH=%s\\n" "${OXO_FLOW_ENV_PASSTHROUGH-}" >> "$out"\n'
        'printf "BENCH_HOME=%s\\n" "$BENCH_HOME" >> "$out"\n'
        'printf "OXO_BIN=%s\\n" "$OXO_BIN" >> "$out"\n'
        "exit 0\n"
    )
    return bench


def test_autolaunch_profiles_env_file_scopes_launch_environment(tmp_path):
    """An optional etc/profiles/<repo>.env is sourced (set -a) for that
    repo's launch only: its exports and appended OXO_FLOW_ENV_PASSTHROUGH
    reach wf-run, while another repo launched in the same tick sees none of
    it (the env file rides the FIRST-launched repo so a parent-shell leak
    would hit the later launch). Dry-run names the env file without sourcing
    it; launch plumbing cannot be overridden by the env file."""
    bench = _launch_env_bench(tmp_path)
    shim = _launch_env_shims(tmp_path)
    marker = bench / "var" / "env-sourced.log"
    (bench / "etc" / "profiles" / "oxo-flow-alpha.env").write_text(
        f"printf 'sourced\\n' >> '{marker}'\n"
        "export TEST_BENCH_PROXY=http://proxy.internal:3128\n"
        'export OXO_FLOW_ENV_PASSTHROUGH="${OXO_FLOW_ENV_PASSTHROUGH:+'
        '$OXO_FLOW_ENV_PASSTHROUGH,}TEST_BENCH_PROXY"\n'
        "export BENCH_HOME=/hijacked\n"
        "export OXO_BIN=/hijacked/oxo\n"
    )
    env = {
        "PATH": f"{shim}{os.pathsep}{os.environ['PATH']}",
        "HOME": str(tmp_path / "home"),
        "BENCH_HOME": str(bench),
        "OXO_FLOW_ENV_PASSTHROUGH": "BUSCO_CONFIG_FILE",
    }
    dry = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    assert "+ env oxo-flow-alpha" in dry.stdout
    assert "+ env oxo-flow-thing" not in dry.stdout
    assert not list((bench / "var").glob("launch-env-*.txt"))
    assert not marker.exists(), "dry-run must not source the launch env file"

    subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    records = [bench / "var" / f"launch-env-{r}.txt"
               for r in ("oxo-flow-alpha", "oxo-flow-thing")]
    for _ in range(100):
        if all(p.exists() for p in records):
            break
        time.sleep(0.05)
    alpha = records[0].read_text()
    thing = records[1].read_text()
    assert marker.read_text() == "sourced\n", "env file must be sourced once"
    assert "TEST_BENCH_PROXY=http://proxy.internal:3128" in alpha
    assert "TEST_BENCH_PROXY=\n" in thing
    assert "OXO_FLOW_ENV_PASSTHROUGH=BUSCO_CONFIG_FILE,TEST_BENCH_PROXY" in alpha
    assert "OXO_FLOW_ENV_PASSTHROUGH=BUSCO_CONFIG_FILE\n" in thing
    assert f"BENCH_HOME={bench}" in alpha
    assert f"BENCH_HOME={bench}" in thing
    assert f"OXO_BIN={bench / 'site' / 'scripts' / 'bench-host' / 'oxo-node'}" in alpha
    assert "/hijacked" not in alpha and "/hijacked" not in thing


def test_autolaunch_profiles_env_file_rejects_non_regular(tmp_path):
    """A symlink or directory under etc/profiles/<repo>.env fails closed
    with a skip log and no launch (never sourced or silently ignored)."""
    bench = _launch_env_bench(tmp_path)
    shim = _launch_env_shims(tmp_path)
    prof = bench / "etc" / "profiles"
    (prof / "oxo-flow-alpha.env").symlink_to(tmp_path / "missing.env")
    (prof / "oxo-flow-thing.env").mkdir()
    env = {
        "PATH": f"{shim}{os.pathsep}{os.environ['PATH']}",
        "HOME": str(tmp_path / "home"),
        "BENCH_HOME": str(bench),
    }
    subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    log_text = (bench / "var" / "log" / "autolaunch.log").read_text()
    for name in ("oxo-flow-alpha", "oxo-flow-thing"):
        assert f"skip {name}: launch env file is not a readable regular file" in log_text
    time.sleep(0.5)
    assert not list((bench / "var").glob("launch-env-*.txt"))


def test_autolaunch_env_branch_closes_lock_fd(tmp_path):
    """The <repo>.env launch subshell must keep fd 9 closed: a leaked lock
    description would hold the tick lock for the whole run. Uses a flock
    shim so the fd path is exercised on hosts without flock(1)."""
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-thing"
    d.mkdir(parents=True)
    (d / "thing.oxoflow").write_text("# wf\n")
    (bench / "etc" / "profiles").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    (bench / "etc" / "profiles" / "oxo-flow-thing.env").write_text(
        "export TEST_ENV_BRANCH=yes\n")
    record = bench / "var" / "fd-record.txt"
    wf = bench / "site" / "scripts" / "live-test" / "wf-run.sh"
    wf.parent.mkdir(parents=True)
    wf.write_text(
        "#!/bin/bash\n"
        f'if [ -e /dev/fd/9 ]; then echo leaked > "{record}"; '
        f'else echo closed > "{record}"; fi\n'
        f'printf "env=%s\\n" "${{TEST_ENV_BRANCH-}}" >> "{record}"\n'
    )
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    (shim / "flock").write_text("#!/bin/bash\nexit 0\n")
    (shim / "flock").chmod(0o755)
    env = {
        "PATH": f"{shim}{os.pathsep}{os.environ['PATH']}",
        "HOME": str(tmp_path / "home"),
        "BENCH_HOME": str(bench),
    }
    subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    for _ in range(100):
        if record.exists():
            break
        time.sleep(0.05)
    text = record.read_text()
    assert text.splitlines()[0] == "closed", text
    assert "env=yes" in text


def _prelaunch_shims(tmp_path, timeout_log):
    """setsid passthrough + timeout shim that records its argv and honours
    the optional -k <grace> prefix (macOS has no timeout(1))."""
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    (shim / "timeout").write_text(
        "#!/bin/bash\n"
        f"printf '%s\\n' \"$@\" >> '{timeout_log}'\n"
        'if [ "$1" = "-k" ]; then shift 3; else shift; fi\n'
        'exec "$@"\n'
    )
    (shim / "timeout").chmod(0o755)
    return shim


def test_autolaunch_prelaunch_hook_runs_before_launch(tmp_path):
    """An executable etc/profiles/<repo>.pre runs with its repo checkout as
    cwd, exported BENCH_HOME, closed lock fd and /dev/null stdin; it runs
    synchronously before each launch and its output is discarded."""
    home = tmp_path / "home"
    bench = home / "oxo-bench"
    repos = bench / "runs" / "repos"
    (bench / "etc" / "profiles").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    order = bench / "var" / "order.txt"
    timeout_log = bench / "var" / "timeout-args.txt"
    # Two repos on distinct lanes (alpha=1, thing=0) so both are eligible in
    # one tick; the second hook must still see its own checkout as cwd, and
    # draining stdin in the first hook must not eat the second plan entry.
    for name, wf in (("oxo-flow-alpha", "main.oxoflow"),
                     ("oxo-flow-thing", "thing.oxoflow")):
        d = repos / name
        d.mkdir(parents=True)
        (d / wf).write_text("# wf\n")
        (d / "local-marker").write_text("present\n")
        hook = bench / "etc" / "profiles" / f"{name}.pre"
        hook.write_text(
            "#!/bin/bash\n"
            "echo console-output-must-not-leak\n"
            "echo console-error-must-not-leak >&2\n"
            "[ -f local-marker ] || exit 9\n"
            f"[ \"${{BENCH_HOME:-}}\" = '{bench}' ] || exit 10\n"
            "if [ -e /dev/fd/9 ] || [ -e /proc/self/fd/9 ]; then exit 8; fi\n"
            "cat >/dev/null\n"
            f"printf 'pre %s %s\\n' \"$(basename \"$PWD\")\" \"$PWD\" >> '{order}'\n"
        )
        hook.chmod(0o755)
    fake_wf_run = bench / "site" / "scripts" / "live-test" / "wf-run.sh"
    fake_wf_run.parent.mkdir(parents=True)
    fake_wf_run.write_text(
        "#!/bin/bash\n"
        "cat >/dev/null\n"
        f"printf 'wf %s %s\\n' \"$(basename \"$PWD\")\" \"$PWD\" >> '{order}'\n"
        "exit 0\n"
    )
    shim = _prelaunch_shims(tmp_path, timeout_log)
    env = dict(os.environ, HOME=str(home),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    env.pop("BENCH_HOME", None)   # exercise the $HOME/oxo-bench default
    env.pop("RUNS_ROOT", None)

    dry = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    assert "+ prelaunch oxo-flow-alpha" in dry.stdout
    assert "+ prelaunch oxo-flow-thing" in dry.stdout
    assert not order.exists(), "dry-run must not execute prelaunch hooks"
    assert not timeout_log.exists()

    real = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    deadline = time.time() + 5
    while time.time() < deadline:
        lines = order.read_text().splitlines() if order.exists() else []
        if len(lines) >= 4:
            break
        time.sleep(0.05)
    lines = order.read_text().splitlines()
    assert len(lines) == 4
    # timeout is invoked -k 10 120 for both hooks (argv recorded by shim).
    targs = timeout_log.read_text().splitlines()
    assert len(targs) == 10
    assert targs[:3] == ["-k", "10", "120"]
    assert targs[5:8] == ["-k", "10", "120"]
    seen = {}
    for line in lines:
        kind, name, pwd = line.split()
        assert pathlib.Path(pwd).resolve() == (repos / name).resolve()
        seen.setdefault(name, []).append(kind)
    assert seen == {"oxo-flow-alpha": ["pre", "wf"],
                    "oxo-flow-thing": ["pre", "wf"]}
    log_text = (bench / "var" / "log" / "autolaunch.log").read_text()
    assert "prelaunch oxo-flow-alpha ok" in log_text
    assert "prelaunch oxo-flow-thing ok" in log_text
    for stream in (log_text, real.stdout, real.stderr):
        assert "console-output-must-not-leak" not in stream
        assert "console-error-must-not-leak" not in stream


def test_autolaunch_prelaunch_hook_failure_defers_launch(tmp_path):
    """A failing hook fails closed without reserving its lane: the next
    same-lane candidate still launches; the failed repo has no state record."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    (bench / "etc" / "profiles").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    timeout_log = bench / "var" / "timeout-args.txt"
    # alpha and beta both hash to lane 1; alpha sorts first and its hook fails.
    for name, wf in (("oxo-flow-alpha", "main.oxoflow"),
                     ("oxo-flow-beta", "main.oxoflow")):
        d = repos / name
        d.mkdir(parents=True)
        (d / wf).write_text("# wf\n")
    hook = bench / "etc" / "profiles" / "oxo-flow-alpha.pre"
    hook.write_text("#!/bin/bash\nexit 7\n")
    hook.chmod(0o755)
    launched = bench / "var" / "launched.txt"
    fake_wf_run = bench / "site" / "scripts" / "live-test" / "wf-run.sh"
    fake_wf_run.parent.mkdir(parents=True)
    fake_wf_run.write_text(
        "#!/bin/bash\n"
        f"basename \"$PWD\" >> '{launched}'\n"
        "exit 0\n"
    )
    shim = _prelaunch_shims(tmp_path, timeout_log)
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")

    subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    deadline = time.time() + 5
    while time.time() < deadline:
        if launched.exists() and launched.read_text().strip():
            break
        time.sleep(0.05)
    assert launched.read_text().strip() == "oxo-flow-beta"
    state = (bench / "var" / "test-state.tsv").read_text()
    assert "oxo-flow-alpha" not in state
    assert "oxo-flow-beta" in state
    log_text = (bench / "var" / "log" / "autolaunch.log").read_text()
    assert "skip oxo-flow-alpha: prelaunch hook failed (exit=7)" in log_text
    assert "launch oxo-flow-alpha (" not in log_text
    assert "launch oxo-flow-beta (main.oxoflow)" in log_text


def test_autolaunch_prelaunch_hook_rejects_non_regular_files(tmp_path):
    """A dangling symlink, a symlink to an executable regular file, and a
    directory under <repo>.pre all fail closed with a skip log (the hook
    contract is an executable regular non-symlink file)."""
    bench = tmp_path / "bench"
    repos = bench / "runs" / "repos"
    prof = bench / "etc" / "profiles"
    prof.mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    target = tmp_path / "real-hook.sh"
    target.write_text("#!/bin/bash\nexit 0\n")
    target.chmod(0o755)
    cases = ["oxo-flow-brokenlink", "oxo-flow-linkhook", "oxo-flow-dirhook"]
    for name in cases:
        d = repos / name
        d.mkdir(parents=True)
        (d / "main.oxoflow").write_text("# wf\n")
    (prof / "oxo-flow-brokenlink.pre").symlink_to(tmp_path / "nonexistent")
    (prof / "oxo-flow-linkhook.pre").symlink_to(target)
    (prof / "oxo-flow-dirhook.pre").mkdir()
    env = dict(os.environ, BENCH_HOME=str(bench))
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    for name in cases:
        assert (
            f"skip {name}: prelaunch hook is not an executable regular file"
            in proc.stdout
        )
        assert f"+ launch {name}" not in proc.stdout
        assert f"+ prelaunch {name}" not in proc.stdout


def test_autolaunch_non_executable_prelaunch_hook_skips(tmp_path):
    """A present but non-executable .pre fails closed in a real tick: no
    launch, no state record, and the skip is logged."""
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-thing"
    d.mkdir(parents=True)
    (d / "thing.oxoflow").write_text("# wf\n")
    (bench / "etc" / "profiles").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    hook = bench / "etc" / "profiles" / "oxo-flow-thing.pre"
    hook.write_text("#!/bin/bash\nexit 0\n")
    hook.chmod(0o644)
    launched_marker = bench / "var" / "wf-launched"
    fake_wf_run = bench / "site" / "scripts" / "live-test" / "wf-run.sh"
    fake_wf_run.parent.mkdir(parents=True)
    fake_wf_run.write_text(
        "#!/bin/bash\n"
        f"touch '{launched_marker}'\n"
        "exit 0\n"
    )
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")

    subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    assert not launched_marker.exists()
    state = bench / "var" / "test-state.tsv"
    assert not state.exists() or "oxo-flow-thing" not in state.read_text()
    log_text = (bench / "var" / "log" / "autolaunch.log").read_text()
    assert (
        "skip oxo-flow-thing: prelaunch hook is not an executable regular file"
        in log_text
    )
    assert "launch oxo-flow-thing (" not in log_text


def test_autolaunch_single_instance_lock(tmp_path):
    """A tick that cannot take the lock skips instead of double-planning.

    The env probe can outlive the five-minute period; two overlapping
    ticks would each plan from the same snapshot and launch the same repo,
    queueing duplicate engines behind one lane lock.
    """
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-thing"
    d.mkdir(parents=True)
    (d / "thing.oxoflow").write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    shim = tmp_path / "shim"
    shim.mkdir()
    # The lock is held by another tick: flock -n fails.
    (shim / "flock").write_text("#!/bin/bash\nexit 1\n")
    (shim / "flock").chmod(0o755)
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    log_text = (bench / "var" / "log" / "autolaunch.log").read_text()
    assert "skip: previous autolaunch still running" in log_text
    assert "launch oxo-flow-thing" not in log_text


@pytest.mark.skipif(shutil.which("flock") is None, reason="needs flock(1)")
@pytest.mark.parametrize("with_env", [False, True])
def test_autolaunch_does_not_leak_its_lock_into_launch(tmp_path, with_env):
    """The drained wf-run child must not inherit the tick's lock fd.

    flock follows the open file description, so an inherited fd 9 keeps
    the lock held for the whole run (hours in slurm mode) while every later
    tick skips and freed lanes idle. Parametrized over the <repo>.env
    launch branch so both exec paths close it.
    """
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-thing"
    d.mkdir(parents=True)
    (d / "thing.oxoflow").write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    if with_env:
        (bench / "etc" / "profiles").mkdir()
        (bench / "etc" / "profiles" / "oxo-flow-thing.env").write_text(
            "export TEST_ENV_BRANCH=yes\n")
    wf = bench / "site" / "scripts" / "live-test" / "wf-run.sh"
    wf.parent.mkdir(parents=True)
    # The fake run blocks until the test writes the sentinel, so it can be
    # reaped deterministically — a leftover wf-run (cwd basename
    # oxo-flow-thing) would make running_repos() suppress every later
    # test's launch on Linux, where /proc exists (CI red since #159).
    stop = tmp_path / "stop"
    # Bounded wait (30 s) so even a broken test cannot leave an immortal
    # run behind; the test releases it early via the sentinel.
    wf.write_text(
        "#!/bin/bash\n"
        f"for _ in $(seq 1 300); do [ -e '{stop}' ] && break; sleep 0.1; done\n"
    )
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    def alive() -> bool:
        # Scope to this fake's unique manifest path: a bare "wf-run.sh"
        # pattern would match unrelated processes mentioning the name.
        return subprocess.run(
            ["pgrep", "-f", str(wf)], capture_output=True, text=True,
        ).returncode == 0

    try:
        assert alive(), "fake wf-run did not launch"
        # The launched child is alive; the tick's lock must be free.
        probe = subprocess.run(
            ["flock", "-n", str(bench / "var" / "autolaunch.lock"), "true"],
            capture_output=True, text=True,
        )
        assert probe.returncode == 0, "lock still held by the launched child"
    finally:
        # Even when the probe assertion fails (the regression this test
        # guards), release and reap the fake so later tests never see a
        # phantom lane.
        stop.write_text("")
        for _ in range(100):
            if not alive():
                break
            time.sleep(0.05)


def _staged_bench(tmp_path, staged):
    """A bench with one eligible repo, one spec, and a call-recording engine.

    staged=True writes the content-keyed marker env-prebuild would write
    (ready, no probe); staged=False leaves it absent (building, cheap skip).
    """
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-thing"
    (d / "envs").mkdir(parents=True)
    (d / "thing.oxoflow").write_text("# wf\n")
    spec = d / "envs" / "a.yaml"
    spec.write_text("name: a\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    if staged:
        h = hashlib.sha256(spec.read_bytes()).hexdigest()[:8]
        (bench / "var" / "env-staged.txt").write_text(
            f"oxo-flow-thing/envs/a.yaml {h}\n")
    called = tmp_path / "engine-called"
    engine = bench / "engine" / "oxo-flow"
    engine.parent.mkdir(parents=True)
    engine.write_text(f"#!/bin/bash\ntouch '{called}'\nexit 1\n")
    engine.chmod(0o755)
    # macOS lacks timeout(1); the probe runs under it on the bench host.
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "timeout").write_text('#!/bin/bash\nshift\nexec "$@"\n')
    (shim / "timeout").chmod(0o755)
    return bench, called, shim


def test_autolaunch_skips_env_probe_when_all_specs_are_staged(tmp_path):
    """A content-keyed marker for every spec short-circuits the engine probe.

    Probing the engine for every catalog repo made one tick take 10+
    minutes; the lock then skipped later ticks and the drain stalled.
    """
    bench, called, shim = _staged_bench(tmp_path, staged=True)
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO,
        env=dict(os.environ, BENCH_HOME=str(bench),
                 PATH=f"{shim}{os.pathsep}{os.environ['PATH']}"),
        capture_output=True, text=True, check=True,
    )
    assert not called.exists(), "engine probe ran despite full staging"
    assert "+ launch oxo-flow-thing" in proc.stdout


def test_autolaunch_requires_nested_pixi_manifest_marker(tmp_path):
    """Per-module manifests (envs/<module>/pixi.toml) are enumerated as specs.

    venus keeps its manifests nested; prebuild installs each via
    --manifest-path and readiness must gate on their content markers instead
    of falling through to an engine probe with no marker.
    """
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-nested"
    (d / "envs" / "mod").mkdir(parents=True)
    (d / "nested.oxoflow").write_text("# wf\n")
    spec = d / "envs" / "mod" / "pixi.toml"
    spec.write_text("[project]\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    called = tmp_path / "engine-called"
    engine = bench / "engine" / "oxo-flow"
    engine.parent.mkdir(parents=True)
    engine.write_text(f"#!/bin/bash\ntouch '{called}'\nexit 1\n")
    engine.chmod(0o755)
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "timeout").write_text('#!/bin/bash\nshift\nexec "$@"\n')
    (shim / "timeout").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    assert not called.exists(), "unmarked nested manifest should skip, not probe"
    assert "skip oxo-flow-nested: envs not staged" in proc.stdout
    h = hashlib.sha256(spec.read_bytes()).hexdigest()[:8]
    (bench / "var" / "env-staged.txt").write_text(
        f"oxo-flow-nested/envs/mod/pixi.toml {h}\n")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    assert not called.exists(), "marked nested manifest should skip the probe"
    assert "+ launch oxo-flow-nested" in proc.stdout


def test_autolaunch_nested_pixi_allowlist(tmp_path):
    """A nested manifest can be allowlisted explicitly."""
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-nested"
    (d / "envs" / "mod").mkdir(parents=True)
    (d / "nested.oxoflow").write_text("# wf\n")
    spec = d / "envs" / "mod" / "pixi.toml"
    spec.write_text("[project]\n")
    (d / "envs" / "other").mkdir()
    (d / "envs" / "other" / "pixi.toml").write_text("[project]\n")
    (bench / "etc" / "profiles").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    (bench / "var").mkdir(parents=True)
    (bench / "etc" / "profiles" / "oxo-flow-nested.envs").write_text(
        "envs/mod/pixi.toml\n")
    h = hashlib.sha256(spec.read_bytes()).hexdigest()[:8]
    (bench / "var" / "env-staged.txt").write_text(
        f"oxo-flow-nested/envs/mod/pixi.toml {h}\n")
    called = tmp_path / "engine-called"
    engine = bench / "engine" / "oxo-flow"
    engine.parent.mkdir(parents=True)
    engine.write_text(f"#!/bin/bash\ntouch '{called}'\nexit 1\n")
    engine.chmod(0o755)
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "timeout").write_text('#!/bin/bash\nshift\nexec "$@"\n')
    (shim / "timeout").chmod(0o755)
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO,
        env=dict(os.environ, BENCH_HOME=str(bench),
                 PATH=f"{shim}{os.pathsep}{os.environ['PATH']}"),
        capture_output=True, text=True, check=True,
    )
    assert not called.exists()
    assert "+ launch oxo-flow-nested" in proc.stdout


def test_autolaunch_skips_unstaged_specs_without_probing(tmp_path):
    """A missing marker means prebuild owns the build: skip, do not probe."""
    bench, called, shim = _staged_bench(tmp_path, staged=False)
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO,
        env=dict(os.environ, BENCH_HOME=str(bench),
                 PATH=f"{shim}{os.pathsep}{os.environ['PATH']}"),
        capture_output=True, text=True, check=True,
    )
    assert not called.exists(), "engine probed for a spec with no marker"
    assert "skip oxo-flow-thing: envs not staged" in proc.stdout


def test_autolaunch_env_allowlist_scopes_specs(tmp_path):
    """etc/profiles/<repo>.envs limits readiness to listed specs: an unlisted
    off-path spec without a marker must not block a ready listed spec."""
    bench, called, shim = _staged_bench(tmp_path, staged=True)
    d = bench / "runs" / "repos" / "oxo-flow-thing"
    (d / "envs" / "b.yaml").write_text("name: b\n")
    (bench / "etc" / "profiles").mkdir()
    (bench / "etc" / "profiles" / "oxo-flow-thing.envs").write_text(
        "# default-path specs only\nenvs/a.yaml\n")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO,
        env=dict(os.environ, BENCH_HOME=str(bench),
                 PATH=f"{shim}{os.pathsep}{os.environ['PATH']}"),
        capture_output=True, text=True, check=True,
    )
    assert not called.exists(), "engine probe ran despite allowlisted staging"
    assert "+ launch oxo-flow-thing" in proc.stdout


def test_autolaunch_env_allowlist_missing_marker_skips(tmp_path):
    """A listed spec without its marker still counts as building."""
    bench, called, shim = _staged_bench(tmp_path, staged=True)
    d = bench / "runs" / "repos" / "oxo-flow-thing"
    (d / "envs" / "b.yaml").write_text("name: b\n")
    (bench / "etc" / "profiles").mkdir()
    (bench / "etc" / "profiles" / "oxo-flow-thing.envs").write_text(
        "envs/a.yaml\nenvs/b.yaml\n")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO,
        env=dict(os.environ, BENCH_HOME=str(bench),
                 PATH=f"{shim}{os.pathsep}{os.environ['PATH']}"),
        capture_output=True, text=True, check=True,
    )
    assert not called.exists()
    assert "skip oxo-flow-thing: envs not staged" in proc.stdout


def test_autolaunch_env_allowlist_fails_closed(tmp_path):
    """Malformed or empty allowlists never widen to all specs or probe."""
    for i, content in enumerate(("envs/missing.yaml\n", "../thing.oxoflow\n",
                                 "/abs/envs/a.yaml\n", "# empty\n\n")):
        sub = tmp_path / f"case{i}"
        sub.mkdir()
        bench, called, shim = _staged_bench(sub, staged=True)
        (bench / "etc" / "profiles").mkdir()
        (bench / "etc" / "profiles" / "oxo-flow-thing.envs").write_text(
            content)
        proc = subprocess.run(
            ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
            cwd=REPO,
            env=dict(os.environ, BENCH_HOME=str(bench),
                     PATH=f"{shim}{os.pathsep}{os.environ['PATH']}"),
            capture_output=True, text=True, check=True,
        )
        assert not called.exists(), content
        assert "skip oxo-flow-thing: envs not staged" in proc.stdout, content


def test_env_prebuild_env_allowlist_skips_unlisted_specs(tmp_path):
    """env-prebuild builds only allowlisted specs and fails closed on a bad
    allowlist (no conda call, warning logged)."""
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-active"
    (d / "envs").mkdir(parents=True)
    (d / "active.oxoflow").write_text("# wf\n")
    for name in ("a", "b"):
        (d / "envs" / f"{name}.yaml").write_text(
            f"name: active-{name}\ndependencies:\n  - zlib=1.2.13\n")
    bad = bench / "runs" / "repos" / "oxo-flow-bad"
    (bad / "envs").mkdir(parents=True)
    (bad / "bad.oxoflow").write_text("# wf\n")
    (bad / "envs" / "a.yaml").write_text(
        "name: bad-a\ndependencies:\n  - zlib=1.2.13\n")
    (bench / "etc" / "profiles").mkdir(parents=True)
    (bench / "etc" / "profiles" / "oxo-flow-active.envs").write_text(
        "envs/a.yaml\n")
    (bench / "etc" / "profiles" / "oxo-flow-bad.envs").write_text(
        "envs/missing.yaml\n")
    site_scripts = bench / "site" / "scripts" / "bench-host"
    site_scripts.mkdir(parents=True)
    shutil.copy(BENCH_HOST / "check_env_pins.py",
                site_scripts / "check_env_pins.py")
    calls = tmp_path / "calls.txt"
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "flock").write_text("#!/bin/bash\nexit 0\n")
    (shim / "conda").write_text(
        "#!/bin/bash\n" f'echo "$*" >> "{calls}"\n' "exit 1\n")
    (shim / "timeout").write_text(
        "#!/bin/bash\n"
        "while :; do case \"$1\" in -k) shift 2;; [0-9]*) shift;; *) break;; esac; done\n"
        'exec "$@"\n')
    engine = bench / "engine" / "oxo-flow"
    engine.parent.mkdir(parents=True)
    engine.write_text("#!/bin/bash\nexit 0\n")
    for f in ("flock", "conda", "timeout", "oxo-flow"):
        pth = shim / f if f != "oxo-flow" else engine
        pth.chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               CONDA_ENVS=str(tmp_path / "conda-envs"),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "env-prebuild.sh")],
        cwd=REPO, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    calls_text = calls.read_text() if calls.exists() else ""
    assert "envs/a.yaml" in calls_text
    assert "envs/b.yaml" not in calls_text
    assert "oxo-flow-bad" not in calls_text
    log = (bench / "var" / "log" / "env-prebuild.log").read_text()
    assert "WARN invalid env allowlist: oxo-flow-bad" in log


def test_env_prebuild_nested_pixi_manifest_path(tmp_path):
    """env-prebuild materializes a per-module pixi manifest by manifest path
    (the engine's pixi backend contract) and writes the nested marker."""
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-venus"
    (d / "envs" / "mod").mkdir(parents=True)
    (d / "venus.oxoflow").write_text("# wf\n")
    spec = d / "envs" / "mod" / "pixi.toml"
    spec.write_text("[project]\nname = \"mod\"\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    calls = tmp_path / "pixi-calls.txt"
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "flock").write_text("#!/bin/bash\nexit 0\n")
    (shim / "conda").write_text("#!/bin/bash\nexit 1\n")
    (shim / "pixi").write_text(
        "#!/bin/bash\n"
        f'echo "$PWD|$*" >> "{calls}"\n'
        'man=""\n'
        'while [ $# -gt 0 ]; do case "$1" in --manifest-path) man="$2"; shift 2;; *) shift;; esac; done\n'
        '[ -n "$man" ] && mkdir -p "$(dirname "$man")/.pixi/envs/default"\n'
        "exit 0\n")
    (shim / "timeout").write_text(
        "#!/bin/bash\n"
        "while :; do case \"$1\" in -k) shift 2;; [0-9]*) shift;; *) break;; esac; done\n"
        'exec "$@"\n')
    engine = bench / "engine" / "oxo-flow"
    engine.parent.mkdir(parents=True)
    engine.write_text("#!/bin/bash\nexit 0\n")
    for f in ("flock", "conda", "pixi", "timeout", "oxo-flow"):
        pth = shim / f if f != "oxo-flow" else engine
        pth.chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               CONDA_ENVS=str(tmp_path / "conda-envs"),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "env-prebuild.sh")],
        cwd=REPO, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert calls.exists(), "pixi install did not run for nested manifest"
    call_lines = calls.read_text().splitlines()
    assert any(line.startswith(str(d) + "|install --manifest-path envs/mod/pixi.toml")
               for line in call_lines), call_lines
    h = hashlib.sha256(spec.read_bytes()).hexdigest()[:8]
    staged = (bench / "var" / "env-staged.txt").read_text()
    assert f"oxo-flow-venus/envs/mod/pixi.toml {h}" in staged


def test_env_prebuild_pixi_requires_materialized_env_dir(tmp_path):
    """A pixi marker is valid only while .pixi/envs/default exists beside
    the manifest; a stale marker is cleared when install cannot restore it."""
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-venus"
    (d / "envs" / "mod").mkdir(parents=True)
    (d / "venus.oxoflow").write_text("# wf\n")
    spec = d / "envs" / "mod" / "pixi.toml"
    spec.write_text("[project]\nname = \"mod\"\n")
    env_dir = d / "envs" / "mod" / ".pixi" / "envs" / "default"
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    calls = tmp_path / "pixi-calls.txt"
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "flock").write_text("#!/bin/bash\nexit 0\n")
    (shim / "conda").write_text("#!/bin/bash\nexit 1\n")
    mode = tmp_path / "pixi-mode"
    mode.write_text("skip")  # succeed without materializing the env dir
    (shim / "pixi").write_text(
        "#!/bin/bash\n"
        f'echo "$PWD|$*" >> "{calls}"\n'
        f'mode=$(cat "{mode}")\n'
        'if [ "$mode" = "create" ]; then\n'
        '  man=""\n'
        '  while [ $# -gt 0 ]; do case "$1" in --manifest-path) man="$2"; shift 2;; *) shift;; esac; done\n'
        '  [ -n "$man" ] && mkdir -p "$(dirname "$man")/.pixi/envs/default"\n'
        '  exit 0\n'
        'fi\n'
        '[ "$mode" = "fail" ] && exit 1\n'
        "exit 0\n")
    (shim / "timeout").write_text(
        "#!/bin/bash\n"
        "while :; do case \"$1\" in -k) shift 2;; [0-9]*) shift;; *) break;; esac; done\n"
        'exec "$@"\n')
    engine = bench / "engine" / "oxo-flow"
    engine.parent.mkdir(parents=True)
    engine.write_text("#!/bin/bash\nexit 0\n")
    for f in ("flock", "conda", "pixi", "timeout", "oxo-flow"):
        pth = shim / f if f != "oxo-flow" else engine
        pth.chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               CONDA_ENVS=str(tmp_path / "conda-envs"),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    h = hashlib.sha256(spec.read_bytes()).hexdigest()[:8]
    marker = f"oxo-flow-venus/envs/mod/pixi.toml {h}"
    (bench / "var").mkdir(parents=True, exist_ok=True)
    staged = bench / "var" / "env-staged.txt"
    # 1. Pre-existing marker without env dir: install must run; success
    #    without creating .pixi/envs/default must not leave readiness green.
    staged.write_text(marker + "\n")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "env-prebuild.sh")],
        cwd=REPO, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert calls.exists(), "missing env dir must trigger pixi install"
    assert marker not in staged.read_text(), "stale marker survived"
    log = (bench / "var" / "log" / "env-prebuild.log").read_text()
    assert "WARN pixi install failed: oxo-flow-venus envs/mod/pixi.toml" in log
    # 2. Successful install creating the env dir writes the marker; a
    #    marked+present env skips the next install.
    mode.write_text("create")
    calls.unlink()
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "env-prebuild.sh")],
        cwd=REPO, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert env_dir.is_dir()
    assert marker in staged.read_text()
    calls.unlink()
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "env-prebuild.sh")],
        cwd=REPO, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert not calls.exists(), "present marked pixi env was reinstalled"
    # 3. Deleting the env dir and failing install clears the stale marker.
    shutil.rmtree(d / "envs" / "mod" / ".pixi")
    mode.write_text("fail")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "env-prebuild.sh")],
        cwd=REPO, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert not env_dir.exists()
    assert marker not in staged.read_text()


def test_autolaunch_slurm_mode_wiring(tmp_path):
    """BENCH_LAUNCH_MODE=slurm must launch the engine as the driver with
    --profile <name> and no --skip-env-setup / budget flags, and materialize
    the [cluster] profile in the repo checkout."""
    bench = tmp_path / "bench"
    d = bench / "runs" / "repos" / "oxo-flow-thing"
    d.mkdir(parents=True)
    (d / "thing.oxoflow").write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    engine = bench / "engine" / "oxo-flow"
    engine.parent.mkdir(parents=True)
    engine.write_text("#!/bin/bash\nexit 0\n")
    engine.chmod(0o755)
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    (shim / "timeout").write_text('#!/bin/bash\nshift\nexec "$@"\n')
    (shim / "timeout").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               BENCH_LAUNCH_MODE="slurm",
               BENCH_LAUNCH_ARGS="--max-threads 24",
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )
    out = proc.stdout
    assert "--profile bench-slurm" in out
    assert "--skip-env-setup" not in out
    assert "--max-threads 24" not in out  # budget flags are inert in slurm mode


def test_ensure_slurm_profile_materialized():
    """The slurm profile block is operator-side and matches the engine's
    [cluster] schema shape (backend/partition/walltime/max_submitted/
    extra_args)."""
    text = (BENCH_HOST / "autolaunch.sh").read_text()
    for key in ("backend = \"slurm\"", "partition =",
                "walltime =", "max_submitted =", "extra_args = [\"--nodelist="):
        assert key in text


def test_ensure_slurm_profile_supports_default_memory():
    """host.env BENCH_SLURM_DEFAULT_MEM caps rules that declare no memory.

    Such rules emit no --mem line and Slurm then reserves the whole node,
    deadlocking co-scheduled polling rules (observed on cu02).
    """
    text = (BENCH_HOST / "autolaunch.sh").read_text()
    assert "BENCH_SLURM_DEFAULT_MEM" in text
    assert "--mem=" in text
    assert "slurm_time_spec" in text
    assert "--time=" in text


def test_slurm_time_spec_normalization():
    """slurm_time_spec normalizes walltime forms for sbatch --time without
    bash octal traps (08h/09h must not become 00:00:00)."""
    text = (BENCH_HOST / "autolaunch.sh").read_text()
    start = text.index("slurm_time_spec() {")
    end = text.index("\n}\n", start) + 3
    func = text[start:end]
    cases = (
        ("4h", "04:00:00"), ("12h", "12:00:00"),
        ("08h", "08:00:00"), ("09h", "09:00:00"),
        ("30m", "00:30:00"), ("90m", "01:30:00"), ("08m", "00:08:00"),
        ("90s", "00:01:30"), ("09s", "00:00:09"),
        ("04:00:00", "04:00:00"), ("1-12:00:00", "1-12:00:00"),
        ("weird", "weird"),
    )
    for raw, expected in cases:
        proc = subprocess.run(
            ["bash", "-c", func + '\nslurm_time_spec "$1"', "bash", raw],
            capture_output=True, text=True, check=True,
        )
        assert proc.stdout == expected, (raw, proc.stdout)


def test_autolaunch_slurm_profile_overrides_rule_time(tmp_path):
    """The materialized profile passes a normalized --time override in
    extra_args: rule specs declare their own production-scale #SBATCH --time
    (e.g. 20h), and the last --time wins (this sbatch rejects the 4h suffix).
    The override uses the profile's default 12h when the env var is unset."""
    cases = (
        ({"BENCH_SLURM_WALLTIME": "4h", "BENCH_SLURM_DEFAULT_MEM": "12G"},
         'extra_args = ["--nodelist=cu02", "--mem=12G", "--time=04:00:00"]'),
        ({},
         'extra_args = ["--nodelist=cu02", "--time=12:00:00"]'),
    )
    for i, (extra_env, expected) in enumerate(cases):
        bench = tmp_path / f"bench{i}"
        d = bench / "runs" / "repos" / "oxo-flow-thing"
        d.mkdir(parents=True)
        (d / "thing.oxoflow").write_text("# wf\n")
        (bench / "etc").mkdir(parents=True)
        (bench / "etc" / "parked.txt").write_text("")
        engine = bench / "engine" / "oxo-flow"
        engine.parent.mkdir(parents=True)
        engine.write_text("#!/bin/bash\nexit 0\n")
        engine.chmod(0o755)
        fake = bench / "site" / "scripts" / "live-test" / "wf-run.sh"
        fake.parent.mkdir(parents=True)
        fake.write_text("#!/bin/bash\nexit 0\n")
        shim = tmp_path / f"shim{i}"
        shim.mkdir()
        (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
        (shim / "setsid").chmod(0o755)
        (shim / "timeout").write_text('#!/bin/bash\nshift\nexec "$@"\n')
        (shim / "timeout").chmod(0o755)
        env = {k: v for k, v in os.environ.items()
               if k not in ("BENCH_SLURM_WALLTIME", "BENCH_SLURM_DEFAULT_MEM")}
        env.update(BENCH_HOME=str(bench), BENCH_LAUNCH_MODE="slurm",
                   BENCH_SLURM_PARTITION="cu", BENCH_SLURM_NODELIST="cu02",
                   PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
        env.update(extra_env)
        subprocess.run(
            ["bash", str(BENCH_HOST / "autolaunch.sh")],
            cwd=REPO, env=env, capture_output=True, text=True, check=True,
        )
        prof = (d / "profiles" / "bench-slurm.toml").read_text()
        assert expected in prof, prof


def test_autolaunch_env_gate(tmp_path):
    """--skip-env-setup is appended only when the engine reports every
    environment ready; a not-ready repo is skipped this tick (the hourly
    env-prebuild pass builds it)."""
    for engine_rc in (0, 1):
        bench = tmp_path / f"bench{engine_rc}"
        repos = bench / "runs" / "repos"
        d = repos / "oxo-flow-thing"
        d.mkdir(parents=True)
        (d / "thing.oxoflow").write_text("# wf\n")
        (bench / "etc").mkdir(parents=True)
        (bench / "etc" / "parked.txt").write_text("")
        engine = bench / "engine" / "oxo-flow"
        engine.parent.mkdir(parents=True)
        engine.write_text(f"#!/bin/bash\nexit {engine_rc}\n")
        engine.chmod(0o755)
        shim = tmp_path / f"shim{engine_rc}"
        shim.mkdir()
        (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
        (shim / "setsid").chmod(0o755)
        # macOS lacks timeout(1); the gate probes under it on the bench.
        (shim / "timeout").write_text('#!/bin/bash\nshift\nexec "$@"\n')
        (shim / "timeout").chmod(0o755)
        env = dict(os.environ, BENCH_HOME=str(bench),
                   PATH=f"{shim}{os.pathsep}{os.environ['PATH']}",
                   BENCH_LAUNCH_ARGS="--max-threads 16")
        proc = subprocess.run(
            ["bash", str(BENCH_HOST / "autolaunch.sh"), "--dry-run"],
            cwd=REPO, env=env, capture_output=True, text=True, check=True,
        )
        if engine_rc == 0:
            assert "--skip-env-setup" in proc.stdout
            assert "--max-threads 16" in proc.stdout  # budget headroom travels
        else:
            assert "envs not ready" in proc.stdout
            assert "+ launch" not in proc.stdout


def test_cron_block_targets_repo_scripts(tmp_path):
    """The installed cron block must call scripts from the checkout, so a
    fast-forwarded site updates the deployed behaviour with no re-bootstrap."""
    text = (BENCH_HOST / "bootstrap.sh").read_text()
    for rel in (
        "site/scripts/bench-host/publish-bench.sh",
        "site/scripts/live-test/lane-supervisor.sh",
        "site/scripts/live-test/disk-watchdog.sh",
        "site/scripts/bench-host/dispatch-watch.sh",
    ):
        assert rel in text
    assert "BENCH_HOME=$BENCH_HOME" in text  # cron exports the resolved root


# --- cadence policy (charter directive 3) ---------------------------------

def _git_commit(repo, message):
    if not (repo / ".git").exists():
        subprocess.run(["git", "init", "-q", "-b", "main", str(repo)],
                       check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "-c", "user.email=t@t",
                    "-c", "user.name=t", "commit", "-qm", message], check=True)
    return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                          capture_output=True, text=True,
                          check=True).stdout.strip()


def _cadence_bench(tmp_path, name="oxo-flow-thing"):
    """A one-repo BENCH_HOME with a real git checkout; (bench, repo, head)."""
    bench = tmp_path / "bench"
    repo = bench / "runs" / "repos" / name
    repo.mkdir(parents=True)
    (repo / "main.oxoflow").write_text("# wf\n")
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    return bench, repo, _git_commit(repo, "seed")


def _verdict(bench, name, rc="exit=0", ts="2026-12-10T10:00:00+08:00"):
    logs = bench / "runs" / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    (logs / f"{name}.log").write_text(f"=== {ts} run end: {rc} ===\n")


def _write_state(bench, name, head, engine, ts):
    state = bench / "var" / "test-state.tsv"
    state.parent.mkdir(parents=True, exist_ok=True)
    state.write_text(f"{name}\t{head}\t{engine}\t{ts}\n")


def _iso_days_ago(days):
    stamp = datetime.now(timezone.utc) - timedelta(days=days)
    return stamp.strftime("%Y-%m-%dT%H:%M:%S+0000")


def _autolaunch(bench, *args, **env_extra):
    env = dict(os.environ)
    env["BENCH_HOME"] = str(bench)
    for var in ("BENCH_VERIFY_ALL", "BENCH_FULL_PASS_DAYS",
                "BENCH_ENGINE_VERSION"):
        env.pop(var, None)
    env.update(env_extra)
    return subprocess.run(
        ["bash", str(BENCH_HOST / "autolaunch.sh"), *args],
        cwd=REPO, env=env, capture_output=True, text=True, check=True,
    )


def _launched(proc):
    return [ln for ln in proc.stdout.splitlines() if "+ launch" in ln]


def test_autolaunch_skips_unchanged_recent_green(tmp_path):
    """Directive 3: matching HEAD/engine and a recent launch record -> skip."""
    bench, _repo, head = _cadence_bench(tmp_path)
    _verdict(bench, "oxo-flow-thing", ts=_iso_days_ago(4))
    _write_state(bench, "oxo-flow-thing", head, "unknown", _iso_days_ago(5))

    proc = _autolaunch(bench, "--dry-run")
    assert "skip oxo-flow-thing: verified 5d ago; unchanged" in proc.stdout
    assert _launched(proc) == []


def test_autolaunch_head_change_makes_repo_eligible(tmp_path):
    """3(c): a checkout whose HEAD moved since the launch record is eligible."""
    bench, repo, head = _cadence_bench(tmp_path)
    _verdict(bench, "oxo-flow-thing")
    _write_state(bench, "oxo-flow-thing", head, "unknown", _iso_days_ago(1))
    (repo / "change.txt").write_text("new checkout content\n")
    _git_commit(repo, "workflow change")

    proc = _autolaunch(bench, "--dry-run")
    assert len(_launched(proc)) == 1


def test_autolaunch_engine_change_makes_repo_eligible(tmp_path):
    """3(d): BENCH_ENGINE_VERSION (host.env) differing from the record runs."""
    bench, _repo, head = _cadence_bench(tmp_path)
    _verdict(bench, "oxo-flow-thing")
    _write_state(bench, "oxo-flow-thing", head, "1.0.0", _iso_days_ago(1))
    (bench / "etc" / "host.env").write_text("BENCH_ENGINE_VERSION=2.0.0\n")

    proc = _autolaunch(bench, "--dry-run")
    assert len(_launched(proc)) == 1


def test_autolaunch_never_launched_is_eligible(tmp_path):
    """3(a): no state entry means the repo has never launched -> eligible."""
    bench, _repo, _head = _cadence_bench(tmp_path)
    proc = _autolaunch(bench, "--dry-run")
    assert len(_launched(proc)) == 1


def test_autolaunch_aged_launch_is_eligible(tmp_path):
    """3(e): older than BENCH_FULL_PASS_DAYS (default 30) -> re-verify."""
    bench, _repo, head = _cadence_bench(tmp_path)
    _verdict(bench, "oxo-flow-thing", ts=_iso_days_ago(30))
    _write_state(bench, "oxo-flow-thing", head, "unknown", _iso_days_ago(31))

    assert len(_launched(_autolaunch(bench, "--dry-run"))) == 1
    # The window is configurable: 31d is fresh when the window is 60d.
    proc = _autolaunch(bench, "--dry-run", BENCH_FULL_PASS_DAYS="60")
    assert _launched(proc) == []


def test_autolaunch_verify_all_overrides_cadence(tmp_path):
    """BENCH_VERIFY_ALL=1 is the operator-forced full pass."""
    bench, _repo, head = _cadence_bench(tmp_path)
    _verdict(bench, "oxo-flow-thing", ts=_iso_days_ago(4))
    _write_state(bench, "oxo-flow-thing", head, "unknown", _iso_days_ago(5))

    assert _launched(_autolaunch(bench, "--dry-run")) == []
    proc = _autolaunch(bench, "--dry-run", BENCH_VERIFY_ALL="1")
    assert len(_launched(proc)) == 1


def test_autolaunch_state_written_at_launch_but_not_in_dry_run(tmp_path):
    """Launch state is written when the run starts, never by --dry-run."""
    bench, _repo, head = _cadence_bench(tmp_path)
    state = bench / "var" / "test-state.tsv"

    dry = _autolaunch(bench, "--dry-run")
    assert len(_launched(dry)) == 1
    assert not state.exists(), "dry run must not write launch state"

    # Real (non-dry) tick: a fake wf-run and a setsid passthrough for macOS.
    fake = bench / "site" / "scripts" / "live-test" / "wf-run.sh"
    fake.parent.mkdir(parents=True)
    fake.write_text("#!/bin/bash\nexit 0\n")
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    _autolaunch(bench, PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")

    lines = state.read_text().splitlines()
    assert len(lines) == 1
    repo_name, rec_head, engine, launched = lines[0].split("\t")
    assert (repo_name, rec_head, engine) == ("oxo-flow-thing", head, "unknown")
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{4}",
                        launched)


def test_autolaunch_failed_verdict_retries_even_when_recent(tmp_path):
    """3(b): a failed verdict outranks the age rule and retries at once."""
    bench, _repo, head = _cadence_bench(tmp_path)
    _verdict(bench, "oxo-flow-thing", rc="exit=1")
    _write_state(bench, "oxo-flow-thing", head, "unknown", _iso_days_ago(0))

    proc = _autolaunch(bench, "--dry-run")
    assert len(_launched(proc)) == 1


def test_autolaunch_launch_without_verdict_retries(tmp_path):
    """Regression (review-blocking): a launch recorded at launch time that
    produced NO verdict (OOM/SIGKILL/stall-kill/launcher failure) must not be
    treated as verified and suppressed until BENCH_FULL_PASS_DAYS."""
    bench, _repo, head = _cadence_bench(tmp_path)
    # The last verdict predates the recorded launch: that launch never
    # finished, so the state record alone proves nothing.
    _verdict(bench, "oxo-flow-thing", ts=_iso_days_ago(30))
    _write_state(bench, "oxo-flow-thing", head, "unknown", _iso_days_ago(0))
    assert len(_launched(_autolaunch(bench, "--dry-run"))) == 1

    # Same rule when there is no verdict log at all (state still exists).
    (bench / "runs" / "logs" / "oxo-flow-thing.log").unlink()
    assert len(_launched(_autolaunch(bench, "--dry-run"))) == 1


def test_autolaunch_full_pass_days_parsed_as_decimal(tmp_path):
    """Regression: 08/060 are decimal days, not bash octal."""
    bench, _repo, head = _cadence_bench(tmp_path)
    _verdict(bench, "oxo-flow-thing", ts=_iso_days_ago(0))
    _write_state(bench, "oxo-flow-thing", head, "unknown", _iso_days_ago(5))
    proc = _autolaunch(bench, "--dry-run", BENCH_FULL_PASS_DAYS="08")
    assert _launched(proc) == []                  # 5d < 8d
    assert "value too great" not in proc.stderr   # no octal arithmetic error

    # "060" means sixty: a 50-day-old launch is still inside the window,
    # while an octal reading (48) would have re-launched it.
    _verdict(bench, "oxo-flow-thing", ts=_iso_days_ago(49))
    _write_state(bench, "oxo-flow-thing", head, "unknown", _iso_days_ago(50))
    proc = _autolaunch(bench, "--dry-run", BENCH_FULL_PASS_DAYS="060")
    assert _launched(proc) == []


def test_autolaunch_cadence_skip_never_probes_engine(tmp_path):
    """The cadence gate runs BEFORE the env probe: a skipped repo must not
    invoke the engine, while an eligible repo is probed exactly once."""
    bench, _repo, head = _cadence_bench(tmp_path)
    fresh = bench / "runs" / "repos" / "oxo-flow-fresh"
    fresh.mkdir(parents=True)
    (fresh / "fresh.oxoflow").write_text("# wf\n")
    _verdict(bench, "oxo-flow-thing", ts=_iso_days_ago(4))
    _write_state(bench, "oxo-flow-thing", head, "unknown", _iso_days_ago(5))

    engine = bench / "engine" / "oxo-flow"
    engine.parent.mkdir(parents=True)
    calls = tmp_path / "engine-calls"
    engine.write_text(
        "#!/bin/bash\n"
        f'echo "$*" >> "{calls}"\n'
        "exit 0\n"
    )
    engine.chmod(0o755)
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "timeout").write_text('#!/bin/bash\nshift\nexec "$@"\n')
    (shim / "timeout").chmod(0o755)

    proc = _autolaunch(
        bench, "--dry-run",
        PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    planned = _launched(proc)
    assert len(planned) == 1 and "oxo-flow-fresh" in planned[0]
    calls_text = calls.read_text()
    assert calls_text.count("env check") == 1    # the skipped repo was not probed
    assert "fresh.oxoflow" in calls_text

@pytest.mark.skipif(shutil.which("flock") is None, reason="needs flock(1)")
def test_wf_run_forces_full_computation_with_rerun(tmp_path):
    """A live test is a complete run: wf-run.sh must pass --rerun so an
    engine upgrade or leftover partial outputs cannot turn the verdict into
    a cached 'everything is up to date' no-op (AGENTS.md directive 2)."""
    runs = tmp_path / "runs"
    repo = runs / "repos" / "oxo-flow-thing"
    repo.mkdir(parents=True)
    args_file = tmp_path / "argv.txt"
    fake = tmp_path / "fake-oxo"
    fake.write_text(
        "#!/bin/bash\n"
        f"printf '%s\\n' \"$@\" > '{args_file}'\n"
        "exit 0\n"
    )
    fake.chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(tmp_path), RUNS_ROOT=str(runs),
               OXO_BIN=str(fake), OXO_PATH_PREPEND="")
    proc = subprocess.run(
        ["bash", str(REPO / "scripts" / "live-test" / "wf-run.sh"),
         "main.oxoflow", "-j", "4", "--profile", "bench-slurm"],
        cwd=repo, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    argv = args_file.read_text().splitlines()
    assert argv[0] == "run" and argv[1] == "main.oxoflow"
    assert "--rerun" in argv
    assert argv[argv.index("--profile") + 1] == "bench-slurm"

@pytest.mark.skipif(shutil.which("flock") is None, reason="needs flock(1)")
def test_wf_run_lane_lock_follows_bench_max_lanes(tmp_path):
    """Lane locks scale with BENCH_MAX_LANES (from env or host.env): repo
    oxo-flow-a hashes to lane 2 of 4 (oxo-run3.lock) but lane 0 of 2
    (oxo-run.lock); explicit env wins over host.env; malformed/invalid
    values fall back to 2 lanes."""
    runs = tmp_path / "runs"
    repo = runs / "repos" / "oxo-flow-a"
    repo.mkdir(parents=True)
    fake = tmp_path / "fake-oxo"
    fake.write_text("#!/bin/bash\nexit 0\n")
    fake.chmod(0o755)
    log = tmp_path / "flock.log"
    shims = _wf_run_shims(tmp_path, flock_log=log)

    base_env = dict(os.environ, BENCH_HOME=str(tmp_path), RUNS_ROOT=str(runs),
                    OXO_BIN=str(fake), OXO_PATH_PREPEND="",
                    PATH=f"{shims}{os.pathsep}{os.environ['PATH']}")
    # Keep these tests hermetic when the invoking shell exports the knob.
    base_env.pop("BENCH_MAX_LANES", None)

    def lock_for(extra_env, host_env=None):
        if log.exists():
            log.unlink()
        homedir = tmp_path / "home"
        (homedir / "etc").mkdir(parents=True, exist_ok=True)
        host_env_file = homedir / "etc" / "host.env"
        if host_env is not None:
            host_env_file.write_text(host_env)
        elif host_env_file.exists():
            host_env_file.unlink()
        env = dict(base_env, BENCH_HOME=str(homedir), **extra_env)
        proc = subprocess.run(
            ["bash", str(REPO / "scripts" / "live-test" / "wf-run.sh"),
             "main.oxoflow"],
            cwd=repo, env=env, capture_output=True, text=True,
        )
        assert proc.returncode == 0, (proc.stdout, proc.stderr)
        return log.read_text().splitlines()[-1]

    assert lock_for({"BENCH_MAX_LANES": "4"}) == str(runs / "oxo-run3.lock")
    assert lock_for({"BENCH_MAX_LANES": "04"}) == str(runs / "oxo-run3.lock")
    assert lock_for({}) == str(runs / "oxo-run.lock")
    assert lock_for({"BENCH_MAX_LANES": "0"}) == str(runs / "oxo-run.lock")
    assert lock_for({"BENCH_MAX_LANES": "65"}) == str(runs / "oxo-run.lock")
    assert lock_for({"BENCH_MAX_LANES": "9" * 20}) == str(
        runs / "oxo-run.lock")
    assert lock_for({"BENCH_MAX_LANES": "4 2"}) == str(
        runs / "oxo-run.lock")
    # An exported value wins even when host.env names a different lane count.
    assert lock_for({"BENCH_MAX_LANES": "2"},
                    host_env="BENCH_MAX_LANES=4\n") == str(
        runs / "oxo-run.lock")
    assert lock_for({"BENCH_MAX_LANES": "4"},
                    host_env="BENCH_MAX_LANES=2\n") == str(
        runs / "oxo-run3.lock")
    assert lock_for({}, host_env="BENCH_MAX_LANES=4\n") == str(
        runs / "oxo-run3.lock")
    assert lock_for({}, host_env="  export BENCH_MAX_LANES=4  # lanes\n") == str(
        runs / "oxo-run3.lock")
    assert lock_for({}, host_env='export BENCH_MAX_LANES="4"  # lanes\n') == str(
        runs / "oxo-run3.lock")
    assert lock_for({}, host_env="export BENCH_MAX_LANES='4'\n") == str(
        runs / "oxo-run3.lock")
    assert lock_for({}, host_env="BENCH_MAX_LANES=\n") == str(
        runs / "oxo-run.lock")
    assert lock_for({}, host_env="BENCH_MAX_LANES=nope\n") == str(
        runs / "oxo-run.lock")
    assert lock_for({}, host_env="BENCH_MAX_LANES='4 2'\n") == str(
        runs / "oxo-run.lock")
    assert lock_for({}, host_env="BENCH_MAX_LANES=\"4 2\"\n") == str(
        runs / "oxo-run.lock")
    assert lock_for({}, host_env="BENCH_MAX_LANES=4#comment\n") == str(
        runs / "oxo-run.lock")


@pytest.mark.skipif(shutil.which("flock") is None, reason="needs flock(1)")
def test_wf_run_does_not_source_host_env(tmp_path):
    """wf-run must extract only BENCH_MAX_LANES from host.env; sourcing it
    would clobber per-repo launch env (OXO_FLOW_ENV_PASSTHROUGH, PATH,
    BUSCO_CONFIG_FILE, proxies) — regression: fetchngs lost its proxy vars
    and the PRIDE rule hit the compute node's no-egress timeout."""
    runs = tmp_path / "runs"
    repo = runs / "repos" / "oxo-flow-a"
    repo.mkdir(parents=True)
    home = tmp_path / "home"
    (home / "etc").mkdir(parents=True)
    (home / "etc" / "host.env").write_text(
        "export OXO_FLOW_ENV_PASSTHROUGH=BUSCO_CONFIG_FILE\n"
        "export PATH=/host/path:$PATH\n"
        "export BUSCO_CONFIG_FILE=/host/busco.ini\n"
        "BENCH_MAX_LANES=4\n"
    )
    seen = tmp_path / "engine-env.txt"
    fake = tmp_path / "fake-oxo"
    fake.write_text(
        "#!/bin/bash\n"
        f'env > "{seen}"\n'
        "exit 0\n"
    )
    fake.chmod(0o755)
    log = tmp_path / "flock.log"
    shims = _wf_run_shims(tmp_path, flock_log=log)
    env = dict(os.environ, BENCH_HOME=str(home), RUNS_ROOT=str(runs),
               OXO_BIN=str(fake), OXO_PATH_PREPEND="",
               OXO_FLOW_ENV_PASSTHROUGH="http_proxy,https_proxy,PYTHONPATH",
               LAUNCH_MARKER="kept",
               BUSCO_CONFIG_FILE="/launch/busco.ini",
               http_proxy="http://proxy.example:3128",
               https_proxy="http://proxy.example:3129",
               PATH=f"{shims}{os.pathsep}{os.environ['PATH']}")
    # Keep this test hermetic when the invoking shell exports the knob.
    env.pop("BENCH_MAX_LANES", None)
    proc = subprocess.run(
        ["bash", str(REPO / "scripts" / "live-test" / "wf-run.sh"),
         "main.oxoflow"],
        cwd=repo, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, (proc.stdout, proc.stderr)
    assert log.read_text().splitlines()[-1] == str(runs / "oxo-run3.lock")
    engine_env = dict(
        line.split("=", 1) for line in seen.read_text().splitlines()
        if "=" in line
    )
    assert engine_env["OXO_FLOW_ENV_PASSTHROUGH"] == (
        "http_proxy,https_proxy,PYTHONPATH")
    assert engine_env["LAUNCH_MARKER"] == "kept"
    assert engine_env["BUSCO_CONFIG_FILE"] == "/launch/busco.ini"
    assert engine_env["http_proxy"] == "http://proxy.example:3128"
    assert engine_env["https_proxy"] == "http://proxy.example:3129"
    engine_path = engine_env["PATH"].split(os.pathsep)
    assert str(shims) in engine_path
    assert "/host/path" not in engine_path


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_wf_run_clears_stale_checkpoint_and_reports_before_engine(tmp_path):
    """A historical failed checkpoint must not contaminate the new report:
    wf-run removes checkpoint files (and old reports) under the lane lock,
    preserving unrelated files and never deleting outside .oxo-flow."""
    repo = tmp_path / "repo"
    oxo = repo / ".oxo-flow"
    (oxo / "reports").mkdir(parents=True)
    (oxo / "logs").mkdir()
    stale = {"failed_rules": ["stale::failed"], "rule_runs": {}}
    (oxo / "checkpoint.json").write_text(json.dumps(stale))
    (oxo / "checkpoint.json.status").write_text("failed\n")
    (oxo / "reports" / "report-2026-old.json").write_text("{}\n")
    (oxo / "reports" / "notes.txt").write_text("keep-reports\n")
    (oxo / "workflow_hash").write_text("hash-1\n")
    (oxo / "logs" / "keep.log").write_text("keep-log\n")
    (repo / "keep.txt").write_text("tracked\n")
    (repo / "results").mkdir()
    (repo / "results" / "out.txt").write_text("result\n")
    outside = tmp_path / "outside.txt"
    outside.write_text("outside\n")
    (oxo / "reports" / "report-link.json").symlink_to(outside)

    observe = tmp_path / "observe"
    observe.mkdir()
    engine = tmp_path / "fake-oxo"
    engine.write_text("""#!/bin/bash
set -u
obs="${WF_OBSERVE_DIR:?}"
if [ -e .oxo-flow/checkpoint.json ]; then echo present > "$obs/checkpoint_seen"; else echo absent > "$obs/checkpoint_seen"; fi
if [ -e .oxo-flow/checkpoint.json.status ]; then echo present > "$obs/status_seen"; else echo absent > "$obs/status_seen"; fi
printf '%s\\n' "$@" > "$obs/argv.txt"
mkdir -p .oxo-flow/reports
if [ -f .oxo-flow/checkpoint.json ]; then
  cat > .oxo-flow/reports/report-new.json <<'JSON'
{"schema_version": 1, "sections": [
 {"title": "Dashboard", "id": "dashboard", "content": {"type": "QcIndicatorGroup", "items": [{"label": "Pipeline Status", "value": "1 failed, 0 succeeded", "status": "warn", "description": "1 tasks failed"}]}},
 {"title": "Execution Status", "id": "execution-status", "content": {"type": "Table", "headers": ["Rule", "Status", "Wall Time", "Exit Code"], "rows": [["stale::failed", "failed", "-", "1"]]}}
]}
JSON
else
  cat > .oxo-flow/reports/report-new.json <<'JSON'
{"schema_version": 1, "sections": [
 {"title": "Dashboard", "id": "dashboard", "content": {"type": "QcIndicatorGroup", "items": [{"label": "Pipeline Status", "value": "1 task succeeded", "status": "info", "description": "No failures recorded"}]}},
 {"title": "Execution Status", "id": "execution-status", "content": {"type": "Table", "headers": ["Rule", "Status", "Wall Time", "Exit Code"], "rows": [["align::s1", "success", "1.0s", "0"]]}}
]}
JSON
fi
printf '{"failed_rules": [], "current": true}\\n' > .oxo-flow/checkpoint.json
exit 0
""")
    engine.chmod(0o755)
    shims = _wf_run_shims(tmp_path)
    runs = tmp_path / "runs"
    env = dict(os.environ, BENCH_HOME=str(tmp_path), RUNS_ROOT=str(runs),
               OXO_BIN=str(engine), OXO_PATH_PREPEND="",
               WF_OBSERVE_DIR=str(observe),
               PATH=f"{shims}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(REPO / "scripts" / "live-test" / "wf-run.sh"),
         "main.oxoflow"],
        cwd=repo, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, (proc.stdout, proc.stderr)
    assert (observe / "checkpoint_seen").read_text().strip() == "absent"
    assert (observe / "status_seen").read_text().strip() == "absent"
    assert "--rerun" in (observe / "argv.txt").read_text().splitlines()
    from scripts.fleet.evidence import report_problems
    reports = list((oxo / "reports").glob("report-*.json"))
    assert [path.name for path in reports] == ["report-new.json"]
    assert report_problems(reports[0]) == []
    checkpoint = (oxo / "checkpoint.json").read_text()
    assert "stale::failed" not in checkpoint
    assert json.loads(checkpoint)["failed_rules"] == []
    # Unrelated files inside and outside .oxo-flow survive.
    assert (repo / "keep.txt").read_text() == "tracked\n"
    assert (repo / "results" / "out.txt").read_text() == "result\n"
    assert (oxo / "workflow_hash").read_text() == "hash-1\n"
    assert (oxo / "logs" / "keep.log").read_text() == "keep-log\n"
    assert (oxo / "reports" / "notes.txt").read_text() == "keep-reports\n"
    assert outside.read_text() == "outside\n"
    assert not (oxo / "checkpoint.json.status").exists()


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_wf_run_refuses_symlinked_oxo_flow_and_fails_closed(tmp_path):
    outside = tmp_path / "outside-oxo"
    outside.mkdir()
    (outside / "checkpoint.json").write_text('{"failed_rules": ["keep"]}\n')
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".oxo-flow").symlink_to(outside, target_is_directory=True)
    marker = tmp_path / "engine-ran"
    engine = tmp_path / "fake-oxo"
    engine.write_text(f"#!/bin/bash\necho ran > '{marker}'\nexit 0\n")
    engine.chmod(0o755)
    shims = _wf_run_shims(tmp_path)
    runs = tmp_path / "runs"
    env = dict(os.environ, BENCH_HOME=str(tmp_path), RUNS_ROOT=str(runs),
               OXO_BIN=str(engine), OXO_PATH_PREPEND="",
               PATH=f"{shims}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(REPO / "scripts" / "live-test" / "wf-run.sh"),
         "main.oxoflow"],
        cwd=repo, env=env, capture_output=True, text=True,
    )
    assert not marker.exists(), "engine must not run on unsafe cleanup"
    assert (outside / "checkpoint.json").read_text() == \
        '{"failed_rules": ["keep"]}\n'
    log = (runs / "logs" / "repo.log").read_text()
    assert "refusing to clean unsafe .oxo-flow" in log
    assert "run end: exit=125" in log


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_wf_run_cleanup_failure_fails_closed(tmp_path):
    repo = tmp_path / "repo"
    oxo = repo / ".oxo-flow"
    oxo.mkdir(parents=True)
    (oxo / "checkpoint.json").write_text('{"failed_rules": ["stale"]}\n')
    marker = tmp_path / "engine-ran"
    engine = tmp_path / "fake-oxo"
    engine.write_text(f"#!/bin/bash\necho ran > '{marker}'\nexit 0\n")
    engine.chmod(0o755)
    shims = _wf_run_shims(tmp_path, fail_rm_on="checkpoint.json")
    runs = tmp_path / "runs"
    env = dict(os.environ, BENCH_HOME=str(tmp_path), RUNS_ROOT=str(runs),
               OXO_BIN=str(engine), OXO_PATH_PREPEND="",
               PATH=f"{shims}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(REPO / "scripts" / "live-test" / "wf-run.sh"),
         "main.oxoflow"],
        cwd=repo, env=env, capture_output=True, text=True,
    )
    assert not marker.exists(), "engine must not run after cleanup failure"
    assert (oxo / "checkpoint.json").exists()
    log = (runs / "logs" / "repo.log").read_text()
    assert "failed to remove stale .oxo-flow/checkpoint.json" in log
    assert "run end: exit=125" in log


def _wf_run_shims(tmp_path, *, fail_rm_on: str | None = None,
                  flock_log: pathlib.Path | None = None) -> pathlib.Path:
    """Portable flock/rm shims for wf-run cleanup tests."""
    shims = tmp_path / "wf-shims"
    shims.mkdir(exist_ok=True)
    flock = shims / "flock"
    record = ""
    if flock_log is not None:
        record = f'printf \'%s\\n\' "$lock" >> "{flock_log}"\n'
    flock.write_text(
        "#!/bin/bash\n"
        "while [ $# -gt 0 ]; do\n"
        '  case "$1" in\n'
        "    --close|--nonblock|-n) shift ;;\n"
        "    --) shift; break ;;\n"
        "    *) break ;;\n"
        "  esac\n"
        "done\n"
        'lock="$1"; shift\n'
        + record +
        'exec "$@"\n'
    )
    flock.chmod(0o755)
    if fail_rm_on is not None:
        real_rm = shutil.which("rm")
        assert real_rm
        rm = shims / "rm"
        rm.write_text(
            "#!/bin/bash\n"
            'for arg in "$@"; do\n'
            f'  case "$arg" in *{fail_rm_on}*) echo "simulated rm failure" >&2; exit 1 ;; esac\n'
            "done\n"
            f'exec "{real_rm}" "$@"\n'
        )
        rm.chmod(0o755)
    return shims


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_env_prebuild_skips_parked_repos(tmp_path):
    """Parked repos stop consuming compute (directive 8): env-prebuild must
    not attempt their specs (an unresolvable parked spec once held the
    prebuild lock for 90 minutes every pass)."""
    bench = tmp_path / "bench"
    for name, wf in (("oxo-flow-parked", "parked.oxoflow"),
                     ("oxo-flow-active", "active.oxoflow")):
        d = bench / "runs" / "repos" / name
        (d / "envs").mkdir(parents=True)
        (d / wf).write_text("# wf\n")
        (d / "envs" / "tool.yaml").write_text(
            f"name: {name.replace('oxo-flow-', '')}-tool\n"
            "dependencies:\n  - zlib=1.2.13\n"
        )
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("oxo-flow-parked\n")
    site_scripts = bench / "site" / "scripts" / "bench-host"
    site_scripts.mkdir(parents=True)
    shutil.copy(BENCH_HOST / "check_env_pins.py", site_scripts / "check_env_pins.py")
    calls = tmp_path / "calls.txt"
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "flock").write_text("#!/bin/bash\nexit 0\n")
    (shim / "conda").write_text(
        "#!/bin/bash\n" f'echo "$*" >> "{calls}"\n' "exit 1\n"
    )
    (shim / "timeout").write_text(
        "#!/bin/bash\n"
        "while :; do case \"$1\" in -k) shift 2;; [0-9]*) shift;; *) break;; esac; done\n"
        'exec "$@"\n'
    )
    engine = bench / "engine" / "oxo-flow"
    engine.parent.mkdir(parents=True)
    engine.write_text("#!/bin/bash\nexit 0\n")
    for f in ("flock", "conda", "timeout", "oxo-flow"):
        pth = shim / f if f != "oxo-flow" else engine
        pth.chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               CONDA_ENVS=str(tmp_path / "conda-envs"),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "env-prebuild.sh")],
        cwd=REPO, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    log = (bench / "var" / "log" / "env-prebuild.log").read_text()
    assert "skip oxo-flow-parked: parked" in log
    calls_text = calls.read_text() if calls.exists() else ""
    assert "oxo-flow-parked" not in calls_text
    assert "oxo-flow-active" in calls_text


def test_publish_evidence_wrapper_dry_run(tmp_path):
    """Dry-run writes nothing, needs no token, and passes the bench wiring."""
    bench = tmp_path / "bench"
    calls = tmp_path / "calls"
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "python3").write_text(
        "#!/bin/bash\n" f'printf "%s\\n" "$@" > "{calls}"\n' "exit 0\n")
    (shim / "python3").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               BENCH_ENGINE_VERSION="0.35.1",
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "publish-evidence.sh"), "--dry-run"],
        cwd=REPO, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    args = calls.read_text().splitlines()
    assert any(arg.endswith("bench-host/publish-evidence.py") for arg in args)
    assert "--dry-run" in args
    assert str(bench / "runs") in args
    assert "0.35.1" in args
    assert not (bench / "var").exists()  # no log/lock files on dry-run


def test_publish_evidence_wrapper_skips_when_lock_held(tmp_path):
    bench = tmp_path / "bench"
    (bench / "var").mkdir(parents=True)
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "bench-token").write_text("dummy\n")
    calls = tmp_path / "calls"
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "flock").write_text("#!/bin/bash\nexit 1\n")
    (shim / "flock").chmod(0o755)
    (shim / "python3").write_text(
        "#!/bin/bash\n" f'touch "{calls}"\n' "exit 0\n")
    (shim / "python3").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               BENCH_ENGINE_VERSION="0.35.1",
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "publish-evidence.sh")],
        cwd=REPO, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    log = (bench / "var" / "log" / "publish-evidence.log").read_text()
    assert "another evidence publisher holds the lock; skipping" in log
    assert not calls.exists()

@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs /proc")
def test_supervisor_parks_repeated_same_signature_failures(tmp_path):
    """Three exited failures with the same signature must park the repo even
    though no wf-run process is live (failed runs have already exited)."""
    bench = tmp_path / "bench"
    repo = bench / "runs" / "repos" / "oxo-flow-thing"
    repo.mkdir(parents=True)
    (bench / "runs" / "logs").mkdir(parents=True)
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    failure = (
        f"=== {now} run start: main.oxoflow ===\n"
        "WARN job left the queue but no terminal state is available — "
        "settling as FAILED with exit code unknown; blind_rounds=36\n"
        "Cluster: 0 succeeded, 4 failed, 15 skipped\n"
        "Error: workflow execution failed\n"
        f"=== {now} run end: exit=1 ===\n"
    )
    (bench / "runs" / "logs" / "oxo-flow-thing.log").write_text(failure * 3)
    # Older differing signatures precede the latest one; comparison must use
    # the latest line only (PREV with all lines never matched).
    (bench / "runs" / "parked-sig.txt").write_text("oxo-flow-thing stale_sig\n")
    env = dict(os.environ, BENCH_HOME=str(bench), TZ="UTC")
    for _ in range(2):
        subprocess.run(
            ["bash", str(REPO / "scripts" / "live-test" / "lane-supervisor.sh")],
            env=env, capture_output=True, text=True, check=True,
        )
    parked = (bench / "etc" / "parked.txt").read_text().splitlines()
    assert "oxo-flow-thing" in parked
    assert "PARK oxo-flow-thing — 3 consecutive failures, same signature: blind_rounds=36|" in (
        bench / "runs" / "supervisor.log").read_text()


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs /proc")
def test_supervisor_parks_generic_error_fallback(tmp_path):
    """A generic 'Error: ...' line more than six lines before run end is
    still picked up (grep -B12) and used as the fallback signature."""
    bench = tmp_path / "bench"
    repo = bench / "runs" / "repos" / "oxo-flow-thing"
    repo.mkdir(parents=True)
    (bench / "runs" / "logs").mkdir(parents=True)
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    filler = "".join(f"output line {i}\n" for i in range(8))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    failure = (
        f"=== {now} run start: main.oxoflow ===\n"
        "Error: workflow execution failed\n"
        + filler +
        f"=== {now} run end: exit=1 ===\n"
    )
    (bench / "runs" / "logs" / "oxo-flow-thing.log").write_text(failure * 3)
    env = dict(os.environ, BENCH_HOME=str(bench), TZ="UTC")
    for _ in range(2):
        subprocess.run(
            ["bash", str(REPO / "scripts" / "live-test" / "lane-supervisor.sh")],
            env=env, capture_output=True, text=True, check=True,
        )
    parked = (bench / "etc" / "parked.txt").read_text().splitlines()
    assert "oxo-flow-thing" in parked
    sigs = (bench / "runs" / "parked-sig.txt").read_text()
    assert "Error: workflow execution failed" in sigs


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs /proc")
def test_supervisor_does_not_park_stale_failures(tmp_path):
    """Old failures must not re-park a just-unparked repo: even with a
    matching signature and no live run, a failure older than 6h is stale."""
    bench = tmp_path / "bench"
    repo = bench / "runs" / "repos" / "oxo-flow-thing"
    repo.mkdir(parents=True)
    (bench / "runs" / "logs").mkdir(parents=True)
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    old = (datetime.now(timezone.utc)
           - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    failure = (
        f"=== {old} run start: main.oxoflow ===\n"
        "WARN job left the queue but no terminal state is available — "
        "settling as FAILED with exit code unknown; blind_rounds=36\n"
        f"=== {old} run end: exit=1 ===\n"
    )
    (bench / "runs" / "logs" / "oxo-flow-thing.log").write_text(failure * 3)
    (bench / "runs" / "parked-sig.txt").write_text(
        "oxo-flow-thing blind_rounds=36|\n")
    env = dict(os.environ, BENCH_HOME=str(bench), TZ="UTC")
    subprocess.run(
        ["bash", str(REPO / "scripts" / "live-test" / "lane-supervisor.sh")],
        env=env, capture_output=True, text=True, check=True,
    )
    assert "oxo-flow-thing" not in (
        bench / "etc" / "parked.txt").read_text().splitlines()


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs /proc")
def test_supervisor_does_not_park_running_retry(tmp_path):
    """A live retry (wf-run present) must not be parked/killed even when the
    last three verdicts failed with a matching signature."""
    bench = tmp_path / "bench"
    repo = bench / "runs" / "repos" / "oxo-flow-thing"
    repo.mkdir(parents=True)
    (bench / "runs" / "logs").mkdir(parents=True)
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    failure = (
        f"=== {now} run start: main.oxoflow ===\n"
        "WARN job left the queue but no terminal state is available — "
        "settling as FAILED with exit code unknown; blind_rounds=36\n"
        f"=== {now} run end: exit=1 ===\n"
    )
    (bench / "runs" / "logs" / "oxo-flow-thing.log").write_text(failure * 3)
    (bench / "runs" / "parked-sig.txt").write_text(
        "oxo-flow-thing blind_rounds=36|\n")
    stop = tmp_path / "stop"
    wf = tmp_path / "wf-run.sh"
    wf.write_text(
        "#!/bin/bash\n"
        f"for _ in $(seq 1 200); do [ -e '{stop}' ] && break; sleep 0.1; done\n"
    )
    child = subprocess.Popen(["bash", str(wf)], cwd=repo)
    try:
        time.sleep(0.3)
        env = dict(os.environ, BENCH_HOME=str(bench), TZ="UTC")
        subprocess.run(
            ["bash", str(REPO / "scripts" / "live-test" / "lane-supervisor.sh")],
            env=env, capture_output=True, text=True, check=True,
        )
        assert "oxo-flow-thing" not in (
            bench / "etc" / "parked.txt").read_text().splitlines()
        assert child.poll() is None  # live retry not killed
    finally:
        stop.write_text("")
        child.wait(timeout=30)


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs /proc")
def test_supervisor_does_not_count_non_exit1_prefix_codes(tmp_path):
    """Exit codes like 130/137/143 must not match exit=1 as a substring."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for codes in ([1, 1, 130], [1, 137, 143], [137, 137, 137]):
        bench = tmp_path / f"bench-{'-'.join(map(str, codes))}"
        repo = bench / "runs" / "repos" / "oxo-flow-thing"
        repo.mkdir(parents=True)
        (bench / "runs" / "logs").mkdir(parents=True)
        (bench / "etc").mkdir(parents=True)
        (bench / "etc" / "parked.txt").write_text("")
        blocks = "".join(
            f"=== {now} run start: main.oxoflow ===\n"
            "WARN blind_rounds=36\n"
            f"=== {now} run end: exit={code} ===\n"
            for code in codes
        )
        (bench / "runs" / "logs" / "oxo-flow-thing.log").write_text(blocks)
        env = dict(os.environ, BENCH_HOME=str(bench), TZ="UTC")
        for _ in range(2):
            subprocess.run(
                ["bash", str(REPO / "scripts" / "live-test" / "lane-supervisor.sh")],
                env=env, capture_output=True, text=True, check=True,
            )
        parked = (bench / "etc" / "parked.txt").read_text().splitlines()
        assert "oxo-flow-thing" not in parked, codes


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs /proc")
def test_requeue_one_clears_parking_and_signature(tmp_path):
    """requeue-one is the documented way to clear a fix's parking: it must
    drop the repo from parked.txt and parked-sig.txt, leaving other entries."""
    bench = tmp_path / "bench"
    repo = bench / "runs" / "repos" / "oxo-flow-thing"
    lt = repo / "scripts" / "live-test"
    lt.mkdir(parents=True)
    (repo / "main.oxoflow").write_text("# wf\n")
    (bench / "runs" / "logs").mkdir(parents=True)
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text(
        "oxo-flow-thing\noxo-flow-other\n")
    (bench / "runs" / "parked-sig.txt").write_text(
        "oxo-flow-thing sigA\noxo-flow-other sigB\n")
    shutil.copy(REPO / "scripts" / "live-test" / "requeue-one.sh",
                lt / "requeue-one.sh")
    marker = tmp_path / "started"
    (lt / "wf-run.sh").write_text(
        "#!/bin/bash\n"
        f'printf "%s\\n" "$@" > "{marker}"\n'
    )
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "setsid").write_text('#!/bin/bash\nexec "$@"\n')
    (shim / "setsid").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    subprocess.run(
        ["bash", str(lt / "requeue-one.sh"), "oxo-flow-thing"],
        env=env, capture_output=True, text=True, check=True,
    )
    time.sleep(1)
    assert marker.exists()
    assert (bench / "etc" / "parked.txt").read_text().splitlines() == [
        "oxo-flow-other"]
    assert (bench / "runs" / "parked-sig.txt").read_text().splitlines() == [
        "oxo-flow-other sigB"]


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs /proc")
def test_supervisor_stall_ignores_activity_before_last_run(tmp_path):
    """Stall detection must judge activity from the last-run window only.

    The log accumulates history: an old activity line (here from the
    previous run) made the age arithmetic land in the stall range and
    killed a healthy slurm run whose ref jobs were still in flight.
    """
    gnu = subprocess.run(["date", "-d", "2020-01-01", "+%s"],
                         capture_output=True)
    if gnu.returncode != 0:
        pytest.skip("needs GNU date -d")
    bench = tmp_path / "bench"
    repo = bench / "runs" / "repos" / "oxo-flow-thing"
    repo.mkdir(parents=True)
    (bench / "runs" / "logs").mkdir(parents=True)
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "parked.txt").write_text("")
    old = (datetime.now(timezone.utc)
           - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    (bench / "runs" / "logs" / "oxo-flow-thing.log").write_text(
        "=== 2026-12-14T01:00:00Z run start: main.oxoflow ===\n"
        f"  Running: old_rule {old}\n"
        "=== 2026-12-14T02:00:00Z run end: exit=0 ===\n"
        "=== 2026-12-15T03:00:00Z run start: main.oxoflow ===\n"
        "Cluster: submitting 2 jobs\n"
    )
    stop = tmp_path / "stop"
    wf = tmp_path / "wf-run.sh"
    wf.write_text(
        "#!/bin/bash\n"
        f"for _ in $(seq 1 200); do [ -e '{stop}' ] && break; sleep 0.1; done\n"
    )
    child = subprocess.Popen(["bash", str(wf)], cwd=repo)
    try:
        time.sleep(0.3)
        env = dict(os.environ, BENCH_HOME=str(bench), TZ="UTC")
        subprocess.run(
            ["bash", str(REPO / "scripts" / "live-test" / "lane-supervisor.sh")],
            env=env, capture_output=True, text=True, check=True,
        )
        assert "oxo-flow-thing" not in (bench / "etc" / "parked.txt").read_text()
        sup = bench / "runs" / "supervisor.log"
        assert not (sup.exists()
                    and "PARK oxo-flow-thing" in sup.read_text())
    finally:
        stop.write_text("")
        child.wait(timeout=30)


def test_sync_repos_does_not_share_stdin_with_git(tmp_path):
    """Network git commands must not consume the inventory heredoc."""
    bench = tmp_path / "bench"
    site = bench / "site"
    (site / "data").mkdir(parents=True)
    names = [f"oxo-flow-r{i}" for i in range(1, 4)]
    (site / "data" / "pipelines.json").write_text(json.dumps([
        {"name": name, "repo_url": f"https://example.com/{name}.git"}
        for name in names
    ]))
    for name in names:
        dest = bench / "runs" / "repos" / name
        (dest / ".git").mkdir(parents=True)
        (dest / "keep.txt").write_text("keep\n")
    shim = tmp_path / "shim"
    shim.mkdir()
    calls = tmp_path / "git-calls"
    (shim / "git").write_text(
        "#!/bin/bash\n"
        'printf "%s\\n" "$*" >> "$GIT_CALLS"\n'
        "read -r _line || true\n"
        "exit 0\n"
    )
    (shim / "git").chmod(0o755)
    (shim / "timeout").write_text(
        "#!/bin/bash\nshift 3\nexec \"$@\"\n"
    )
    (shim / "timeout").chmod(0o755)
    (shim / "pgrep").write_text("#!/bin/bash\nexit 1\n")
    (shim / "pgrep").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}",
               GIT_CALLS=str(calls))
    subprocess.run(["bash", str(BENCH_HOST / "sync-repos.sh")],
                   cwd=REPO, env=env, capture_output=True, text=True, check=True)
    log = (bench / "var" / "log" / "sync-repos.log").read_text()
    assert "updated=3" in log
    recorded = calls.read_text().splitlines()
    for name in names:
        assert any(name in line and "fetch --quiet origin" in line
                   for line in recorded), name


def test_sync_repos_flock_skip_branch(tmp_path):
    bench = tmp_path / "bench"
    site = bench / "site"
    (site / "data").mkdir(parents=True)
    (site / "data" / "pipelines.json").write_text(json.dumps([
        {"name": "oxo-flow-a", "repo_url": "https://example.com/a.git"},
    ]))
    shim = tmp_path / "shim"
    shim.mkdir()
    (shim / "flock").write_text("#!/bin/bash\nexit 1\n")
    (shim / "flock").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               BENCH_PYTHON=sys.executable,
               PATH=f"{shim}{os.pathsep}{os.environ['PATH']}")
    proc = subprocess.run(
        ["bash", str(BENCH_HOST / "sync-repos.sh")],
        cwd=REPO, env=env, capture_output=True, text=True, check=True)
    assert proc.returncode == 0
    log = (bench / "var" / "log" / "sync-repos.log").read_text()
    assert "another sync-repos holds the lock; skipping" in log


def test_sync_repos_python_fallback_bounds_hanging_git(tmp_path):
    """Without timeout/gtimeout the Python watchdog still bounds git."""
    bench = tmp_path / "bench"
    site = bench / "site"
    (site / "data").mkdir(parents=True)
    (site / "data" / "pipelines.json").write_text(json.dumps([
        {"name": "oxo-flow-hang", "repo_url": "https://example.com/h.git"},
    ]))
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "host.env").write_text("SYNC_GIT_TIMEOUT_SECS=0.5\n")
    shim = tmp_path / "shim"
    shim.mkdir()
    for tool in ("mkdir", "rm", "ls", "grep", "date", "hostname", "readlink"):
        real = shutil.which(tool)
        assert real, tool
        (shim / tool).symlink_to(real)
    (shim / "sleep").write_text("#!/bin/bash\nexit 0\n")
    (shim / "sleep").chmod(0o755)
    (shim / "pgrep").write_text("#!/bin/bash\nexit 1\n")
    (shim / "pgrep").chmod(0o755)
    calls = tmp_path / "git-calls"
    (shim / "git").write_text(
        "#!/bin/bash\n"
        'printf "%s\\n" "$*" >> "$GIT_CALLS"\n'
        'exec "$BENCH_PYTHON" -c "import time; time.sleep(30)"\n'
    )
    (shim / "git").chmod(0o755)
    env = dict(os.environ, BENCH_HOME=str(bench),
               BENCH_PYTHON=sys.executable,
               GIT_CALLS=str(calls),
               PATH=str(shim))
    started = time.monotonic()
    bash_bin = shutil.which("bash") or "/bin/bash"
    subprocess.run([bash_bin, str(BENCH_HOST / "sync-repos.sh")],
                   cwd=REPO, env=env, capture_output=True, text=True, check=True)
    elapsed = time.monotonic() - started
    assert elapsed < 8, elapsed
    assert len(calls.read_text().splitlines()) == 3
    log = (bench / "var" / "log" / "sync-repos.log").read_text()
    assert "clone failed after 3 tries" in log
