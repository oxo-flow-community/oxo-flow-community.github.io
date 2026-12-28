from __future__ import annotations

import json
import pathlib
import subprocess
import threading
import time

import pytest

from scripts.fleet.publish import auth_header, publish_status_tree
from scripts.fleet.publish import _git as publish_git
from scripts.fleet_status import build_plan, run_aggregate, run_verify
from tests.helpers import make_mini_repo, make_repo_with_evidence, write_json


def _registry(tmp_path: pathlib.Path, names: list[str]) -> pathlib.Path:
    entries = [{
        "name": name,
        "title": name,
        "repo_url": f"https://github.com/oxo-flow-community/{name}",
        "rating": "verified",
        "origin": "port",
        "domain": "test",
        "tags": [],
    } for name in names]
    path = tmp_path / "registry.json"
    write_json(path, entries)
    return path


def _verdict(name: str, health: str = "ok", sha: str = "a" * 40) -> dict:
    ok = {"state": "pass", "detail": "", "data": {}, "at": "2026-12-11T05:00:00Z"}
    fail = {"state": "fail", "detail": "bad", "data": {}, "at": "2026-12-11T05:00:00Z"}
    unknown = {"state": "unknown", "detail": "timeout", "data": {},
               "at": "2026-12-11T05:00:00Z"}
    if health == "ok":
        validate = ok
    elif health == "failing":
        validate = fail
    else:
        validate = unknown
    return {
        "schema_version": 1,
        "name": name,
        "repo_url": f"https://github.com/oxo-flow-community/{name}",
        "entry": "main.oxoflow",
        "entry_source": "metadata",
        "head": {"sha": sha, "ref": "main", "metadata_valid": True},
        "engine": {"version": "0.31.0"},
        "checks": {"health": health, "validate": validate, "lint": ok,
                   "dry_run": ok},
        "surface": {"version": 1, "hash": "sha256:" + "c" * 64,
                    "rule_count": 2},
        "info": {"rule_count": 2},
        "live": {"state": "missing", "evidence": None},
    }


def _write_verdicts(tmp_path: pathlib.Path, verdicts: list[dict]) -> pathlib.Path:
    out = tmp_path / "verdicts"
    for verdict in verdicts:
        write_json(out / f"{verdict['name']}.json", verdict)
    return out


def test_run_verify_ok(tmp_path, fake_engine):
    repo = make_mini_repo(tmp_path)
    verdict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                         head_sha="a" * 40)
    assert verdict["checks"]["health"] == "ok"
    assert verdict["surface"]["hash"].startswith("sha256:")
    assert verdict["entry"] == "main.oxoflow"
    assert verdict["entry_source"] == "convention"


def test_run_verify_resolves_metadata_entry(tmp_path, fake_engine):
    repo = make_mini_repo(tmp_path)
    (repo / "circrna.oxoflow").write_text('[workflow]\nname = "circrna"\n')
    meta = json.loads((repo / "metadata.json").read_text())
    meta["entry"] = "circrna.oxoflow"
    write_json(repo / "metadata.json", meta)
    verdict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                         head_sha="a" * 40)
    assert verdict["entry"] == "circrna.oxoflow"
    assert verdict["entry_source"] == "metadata"


def test_run_verify_budget_exhausted_is_unknown(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "timeout")
    repo = make_mini_repo(tmp_path)
    verdict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                         head_sha="a" * 40, budget_s=1)
    assert verdict["checks"]["health"] == "unknown"


def test_run_verify_reads_valid_live_evidence(tmp_path, fake_engine):
    repo = make_repo_with_evidence(tmp_path)
    verdict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                         head_sha="a" * 40)
    assert verdict["live"]["state"] == "valid"


def test_convention_finds_root_non_main_entry(tmp_path, fake_engine):
    repo = make_mini_repo(tmp_path)
    (repo / "main.oxoflow").unlink()
    (repo / "circrna.oxoflow").write_text('[workflow]\nname = "circrna"\n')
    verdict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                         head_sha="a" * 40)
    assert verdict["entry"] == "circrna.oxoflow"
    assert verdict["entry_source"] == "convention"
    assert verdict["checks"]["health"] == "ok"


def test_run_verify_declared_entry_missing_is_unknown(tmp_path, fake_engine):
    repo = make_mini_repo(tmp_path)
    meta = json.loads((repo / "metadata.json").read_text())
    meta["entry"] = "missing.oxoflow"
    write_json(repo / "metadata.json", meta)
    verdict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                         head_sha="a" * 40)
    assert verdict["head"]["metadata_valid"] is False
    assert verdict["checks"]["health"] == "unknown"


def test_run_verify_missing_metadata_is_unknown(tmp_path, fake_engine):
    repo = make_mini_repo(tmp_path)
    (repo / "metadata.json").unlink()
    verdict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                         head_sha="a" * 40)
    assert verdict["head"]["metadata_valid"] is False
    assert verdict["checks"]["health"] == "unknown"


def test_run_verify_missing_identity_field_is_unknown(tmp_path, fake_engine):
    repo = make_mini_repo(tmp_path)
    meta = json.loads((repo / "metadata.json").read_text())
    meta.pop("description")
    write_json(repo / "metadata.json", meta)
    verdict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                         head_sha="a" * 40)
    assert verdict["head"]["metadata_valid"] is False
    assert verdict["checks"]["health"] == "unknown"


def test_run_verify_rejects_unsafe_name_or_url(tmp_path, fake_engine):
    repo = make_mini_repo(tmp_path)
    with pytest.raises(ValueError):
        run_verify("../evil", repo, engine_bin=fake_engine, head_sha="a" * 40)
    meta = json.loads((repo / "metadata.json").read_text())
    meta["repo_url"] = "javascript:alert(1)//github.com/o/r"
    write_json(repo / "metadata.json", meta)
    with pytest.raises(ValueError):
        run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                   head_sha="a" * 40)


def test_aggregate_writes_entries_and_badges(tmp_path):
    registry = _registry(tmp_path, ["oxo-flow-a", "oxo-flow-b"])
    verdicts = _write_verdicts(tmp_path, [_verdict("oxo-flow-a"),
                                          _verdict("oxo-flow-b")])
    out = tmp_path / "out"
    fleet = run_aggregate(registry, verdicts, out,
                          generated_at="2026-12-11T05:00:00Z",
                          engine_json={"version": "0.31.0",
                                       "asset_sha256": "b" * 64},
                          upstream_fixtures={"oxo-flow-a": {"state": "current"},
                                             "oxo-flow-b": {"state": "current"}})
    assert len(fleet["entries"]) == 2
    assert (out / "fleet.json").is_file()
    for name in ("oxo-flow-a", "oxo-flow-b"):
        assert (out / "status" / f"{name}.json").is_file()
        for badge in ("rating", "live", "upstream"):
            assert (out / "badges" / f"{name}-{badge}.json").is_file()


def test_aggregate_partial_fleet_and_missing_verdict(tmp_path):
    registry = _registry(tmp_path, ["oxo-flow-a", "oxo-flow-b", "oxo-flow-c"])
    verdicts = _write_verdicts(tmp_path, [
        _verdict("oxo-flow-a", health="ok"),
        _verdict("oxo-flow-b", health="failing"),
    ])
    out = tmp_path / "out"
    fleet = run_aggregate(registry, verdicts, out,
                          generated_at="2026-12-11T05:00:00Z",
                          engine_json={"version": "0.31.0"},
                          upstream_fixtures={n: {"state": "current"}
                                             for n in ("oxo-flow-a", "oxo-flow-b",
                                                       "oxo-flow-c")})
    by_name = {entry["name"]: entry for entry in fleet["entries"]}
    assert by_name["oxo-flow-b"]["health"] == "failing"
    assert by_name["oxo-flow-c"]["health"] == "unknown"
    assert by_name["oxo-flow-c"]["surface"] is None
    assert by_name["oxo-flow-c"]["rating"]["registry"] == "verified"


class FakeGH:
    def __init__(self, payload=None, error=None):
        self.payload = payload
        self.error = error

    def check_runs(self, repo, sha):
        if self.error:
            raise self.error
        return self.payload


@pytest.mark.parametrize("payload,error,expected", [
    ({"check_runs": [{"status": "completed", "conclusion": "success"}]}, None, "pass"),
    ({"check_runs": [{"status": "queued", "conclusion": None}]}, None, "pending"),
    (None, RuntimeError("boom"), "unknown"),
])
def test_aggregate_repo_ci_states(tmp_path, payload, error, expected):
    registry = _registry(tmp_path, ["oxo-flow-a"])
    verdicts = _write_verdicts(tmp_path, [_verdict("oxo-flow-a")])
    out = tmp_path / "out"
    fleet = run_aggregate(registry, verdicts, out,
                          generated_at="2026-12-11T05:00:00Z",
                          engine_json={"version": "0.31.0"},
                          upstream_fixtures={"oxo-flow-a": {"state": "current"}},
                          gh=FakeGH(payload, error))
    assert fleet["entries"][0]["checks"]["repo_ci"]["state"] == expected


def test_legacy_live_evidence_and_derived_rating(tmp_path):
    registry = _registry(tmp_path, ["oxo-flow-a"])
    verdicts = _write_verdicts(tmp_path, [_verdict("oxo-flow-a")])
    attestations = tmp_path / "attestations.json"
    write_json(attestations, {
        "schema_version": 1,
        "policy": "shadow",
        "entries": {
            "oxo-flow-a": {
                "maintainer": "community-team",
                "review": "fidelity",
                "surface_version": 1,
                "surface_hash": "sha256:" + "c" * 64,
                "approved_rating": "verified",
                "legacy_live": {"date": None, "engine": None,
                                "note": "pre-schema"},
            }
        },
    })
    out = tmp_path / "out"
    fleet = run_aggregate(registry, verdicts, out,
                          attestations_path=attestations,
                          generated_at="2026-12-11T05:00:00Z",
                          engine_json={"version": "0.31.0"},
                          upstream_fixtures={"oxo-flow-a": {"state": "current"}})
    entry = fleet["entries"][0]
    assert entry["live"]["state"] == "legacy"
    assert entry["rating"]["derived"] == "verified"
    badge = json.loads((out / "badges" / "oxo-flow-a-rating.json").read_text())
    assert "verified" in badge["message"]


def test_valid_evidence_and_attestation_reach_live_verified(tmp_path):
    registry = _registry(tmp_path, ["oxo-flow-a"])
    verdict = _verdict("oxo-flow-a")
    verdict["live"] = {"state": "valid",
                       "evidence": {"date": "2026-12-10", "engine": "0.31.0",
                                    "surface_hash": "sha256:" + "c" * 64,
                                    "operator": "tester"}}
    verdicts = _write_verdicts(tmp_path, [verdict])
    attestations = tmp_path / "attestations.json"
    write_json(attestations, {
        "schema_version": 1,
        "policy": "shadow",
        "entries": {"oxo-flow-a": {
            "maintainer": "community-team", "review": "fidelity",
            "surface_version": 1, "surface_hash": "sha256:" + "c" * 64,
            "approved_rating": "live-verified"}},
    })
    fleet = run_aggregate(registry, verdicts, tmp_path / "out",
                          attestations_path=attestations,
                          generated_at="2026-12-11T05:00:00Z",
                          engine_json={"version": "0.31.0"},
                          upstream_fixtures={"oxo-flow-a": {"state": "current"}})
    assert fleet["entries"][0]["rating"]["derived"] == "live-verified"


def test_stale_attestation_live_evidence_still_reaches_live_verified(tmp_path):
    registry = _registry(tmp_path, ["oxo-flow-a"])
    verdict = _verdict("oxo-flow-a")
    verdict["live"] = {"state": "valid",
                       "evidence": {"date": "2026-12-20", "engine": "0.38.0",
                                    "surface_hash": "sha256:" + "c" * 64,
                                    "operator": "tester"}}
    verdicts = _write_verdicts(tmp_path, [verdict])
    attestations = tmp_path / "attestations.json"
    write_json(attestations, {
        "schema_version": 1,
        "policy": "active",
        "entries": {"oxo-flow-a": {
            "maintainer": "community-team", "review": "fidelity",
            "surface_version": 1, "surface_hash": "sha256:" + "0" * 64,
            "approved_rating": "live-verified"}},
    })
    fleet = run_aggregate(registry, verdicts, tmp_path / "out",
                          attestations_path=attestations,
                          generated_at="2026-12-21T00:00:00Z",
                          engine_json={"version": "0.38.0"},
                          upstream_fixtures={"oxo-flow-a": {"state": "current"}})
    assert fleet["entries"][0]["rating"]["derived"] == "live-verified"

    # Without current-surface live evidence the stale attestation falls back
    # to the non-live tier rather than claiming Verified.
    verdict["live"] = {"state": "stale", "evidence": None}
    verdicts = _write_verdicts(tmp_path, [verdict])
    fleet = run_aggregate(registry, verdicts, tmp_path / "out2",
                          attestations_path=attestations,
                          generated_at="2026-12-21T00:00:00Z",
                          engine_json={"version": "0.38.0"},
                          upstream_fixtures={"oxo-flow-a": {"state": "current"}})
    assert fleet["entries"][0]["rating"]["derived"] == "dry-run-verified"


def test_fleet_json_stays_compact(tmp_path):
    registry = _registry(tmp_path, ["oxo-flow-a"])
    verdict = _verdict("oxo-flow-a")
    verdict["checks"]["dry_run"]["data"] = {"plan": ["x" * 1000] * 200}
    verdicts = _write_verdicts(tmp_path, [verdict])
    out = tmp_path / "out"
    run_aggregate(registry, verdicts, out,
                  generated_at="2026-12-11T05:00:00Z",
                  engine_json={"version": "0.31.0"},
                  upstream_fixtures={"oxo-flow-a": {"state": "current"}})
    payload = (out / "fleet.json").read_text()
    assert len(payload) < 100_000
    assert "plan" not in payload


def test_aggregate_deadline_marks_api_results_unknown(tmp_path):
    registry = _registry(tmp_path, ["oxo-flow-a"])
    verdicts = _write_verdicts(tmp_path, [_verdict("oxo-flow-a")])
    out = tmp_path / "out"
    fleet = run_aggregate(registry, verdicts, out,
                          generated_at="2026-12-11T05:00:00Z",
                          engine_json={"version": "0.31.0"},
                          gh=object(), deadline_s=-1)
    entry = fleet["entries"][0]
    assert entry["upstream"]["state"] == "error"
    assert entry["checks"]["repo_ci"]["state"] == "unknown"


def test_unknown_verdict_keeps_registry_rating(tmp_path):
    registry = _registry(tmp_path, ["oxo-flow-a"])
    verdicts = _write_verdicts(tmp_path, [_verdict("oxo-flow-a", health="unknown")])
    out = tmp_path / "out"
    fleet = run_aggregate(registry, verdicts, out,
                          generated_at="2026-12-11T05:00:00Z",
                          engine_json={"version": "0.31.0"},
                          upstream_fixtures={"oxo-flow-a": {"state": "current"}})
    assert fleet["entries"][0]["rating"]["derived"] == "verified"


def _git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout


def _make_remote(tmp_path):
    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "--bare", "-q", str(origin)], check=True)
    work = tmp_path / "work"
    subprocess.run(["git", "init", "-q", str(work)], check=True)
    _git("config", "user.name", "Tester", cwd=work)
    _git("config", "user.email", "tester@example.invalid", cwd=work)
    (work / "a.txt").write_text("a\n")
    _git("add", "a.txt", cwd=work)
    _git("commit", "-q", "-m", "init", cwd=work)
    _git("remote", "add", "origin", str(origin), cwd=work)
    _git("push", "-q", "-u", "origin", "HEAD:main", cwd=work)
    return origin, work


def test_publish_force_single_commit_and_removal(tmp_path):
    origin, work = _make_remote(tmp_path)
    tree = tmp_path / "tree"
    write_json(tree / "fleet.json", {"schema_version": 1})
    write_json(tree / "status" / "a.json", {"name": "a"})
    publish_status_tree(tree, "status", "first", cwd=work)
    count = _git("--git-dir", str(origin), "rev-list", "--count", "status", cwd=work)
    assert count.strip() == "1"
    assert _git("--git-dir", str(origin), "show", "status:status/a.json",
                cwd=work)

    write_json(tree / "fleet.json", {"schema_version": 2})
    (tree / "status" / "a.json").unlink()
    publish_status_tree(tree, "status", "second", cwd=work)
    assert int(_git("--git-dir", str(origin), "rev-list", "--count", "status",
                    cwd=work).strip()) == 1
    files = _git("--git-dir", str(origin), "ls-tree", "-r", "--name-only",
                 "status", cwd=work)
    assert "status/a.json" not in files

    before = _git("--git-dir", str(origin), "rev-parse", "status", cwd=work)
    publish_status_tree(tree, "status", "third", cwd=work)
    after = _git("--git-dir", str(origin), "rev-parse", "status", cwd=work)
    assert before == after


def test_publish_cleans_temp_dir_when_worktree_add_fails(tmp_path, monkeypatch):
    from scripts.fleet import publish as publish_mod
    origin, work = _make_remote(tmp_path)
    tree = tmp_path / "tree"
    write_json(tree / "fleet.json", {"schema_version": 1})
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
        publish_mod.publish_status_tree(tree, "status", "first", cwd=work)
    assert list(temp_root.iterdir()) == []


def test_publish_recovers_from_stale_worktree(tmp_path):
    origin, work = _make_remote(tmp_path)
    tree = tmp_path / "tree"
    write_json(tree / "fleet.json", {"schema_version": 1})
    publish_status_tree(tree, "status", "first", cwd=work)
    # A publisher killed between `worktree add` and its cleanup leaves a temp
    # worktree holding the target branch, so `branch -D` fails from the next
    # run's worktree and every later publish aborts. Reclaim it instead.
    # Keep the fake stale worktree under pytest's tmp_path (inside the system
    # temp dir, so stale detection still applies) instead of leaking an
    # oxo-status-* parent in TMPDIR after every run.
    stale_parent = tmp_path / "oxo-status-stale"
    stale_parent.mkdir()
    stale = stale_parent / "worktree"
    _git("worktree", "add", str(stale), "status", cwd=work)
    # The leftover must genuinely hold the branch: created with `--detach` it
    # would not, `branch -D` would then succeed on its own, and the final
    # assertion would pass even with the self-heal removed.
    assert "branch refs/heads/status" in _git(
        "worktree", "list", "--porcelain", cwd=work)
    blocked = subprocess.run(["git", "branch", "-D", "status"], cwd=work,
                             capture_output=True, text=True)
    assert blocked.returncode != 0
    assert "used by worktree" in blocked.stderr
    write_json(tree / "fleet.json", {"schema_version": 2})
    publish_status_tree(tree, "status", "second", cwd=work)
    published = _git("--git-dir", str(origin), "show", "status:fleet.json",
                     cwd=work)
    assert json.loads(published) == {"schema_version": 2}
    assert str(stale) not in _git("worktree", "list", cwd=work)


def test_git_timeout_obeys_check_flag(monkeypatch):
    # An intermittent network can make a bounded git call exceed GIT_TIMEOUT.
    # `check=False` means "best effort": the timeout must surface as a failed
    # result (exit 124), not an exception that aborts the whole publish.
    def boom(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="git fetch", timeout=1)

    monkeypatch.setattr("scripts.fleet.publish.subprocess.run", boom)
    failed = publish_git(["fetch", "origin", "bench"], pathlib.Path("."),
                         check=False)
    assert failed.returncode == 124
    with pytest.raises(subprocess.TimeoutExpired):
        publish_git(["fetch", "origin", "bench"], pathlib.Path("."), check=True)


def test_timed_out_git_output_is_text(monkeypatch):
    # CPython leaves TimeoutExpired.stdout as *bytes* even under text=True,
    # because it is captured before the normal-path decode. A best-effort call
    # that times out after partial output must still hand str to callers:
    # bytes here crash _release_stale_worktrees (splitlines/partition) and
    # corrupt _remote_sha's --force-with-lease argument.
    def boom(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="git worktree list", timeout=1,
                                        output=b"worktree /tmp/x\n")

    monkeypatch.setattr("scripts.fleet.publish.subprocess.run", boom)
    failed = publish_git(["worktree", "list", "--porcelain"], pathlib.Path("."),
                         check=False)
    assert failed.returncode == 124
    assert failed.stdout == "worktree /tmp/x\n"


def test_publish_survives_a_timed_out_fetch(tmp_path, monkeypatch):
    # Live defect: `git fetch origin bench` timed out at 120s, the
    # TimeoutExpired escaped `_git(check=False)`, and the tick died before it
    # could self-heal — so the heartbeat went stale. A best-effort fetch that
    # times out must leave the publish able to continue.
    origin, work = _make_remote(tmp_path)
    tree = tmp_path / "tree"
    write_json(tree / "fleet.json", {"schema_version": 1})
    real_run = subprocess.run

    def slow_fetch(cmd, *args, **kwargs):
        if "fetch" in cmd:
            raise subprocess.TimeoutExpired(cmd=cmd, timeout=1)
        return real_run(cmd, *args, **kwargs)

    monkeypatch.setattr("scripts.fleet.publish.subprocess.run", slow_fetch)
    publish_status_tree(tree, "status", "first", cwd=work)
    published = real_run(
        ["git", "--git-dir", str(origin), "show", "status:fleet.json"],
        cwd=work, capture_output=True, text=True, check=True)
    assert json.loads(published.stdout) == {"schema_version": 1}


def test_publish_lock_serializes_concurrent_publishers(tmp_path):
    # Two publishers rewriting the same orphan branch must not interleave: each
    # reclaims what looks like a stale worktree and would force-remove the
    # other's live one, which still has the branch checked out.
    from scripts.fleet.publish import _locked, _publish_lock

    (tmp_path / ".git").mkdir()
    lock = _publish_lock(tmp_path, "bench")
    assert lock.parent == tmp_path / ".git"
    events = []
    started = threading.Barrier(2)

    def worker(tag):
        started.wait()
        with _locked(lock):
            events.append(f"in-{tag}")
            time.sleep(0.2)
            events.append(f"out-{tag}")

    threads = [threading.Thread(target=worker, args=(tag,))
               for tag in ("a", "b")]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert events in (["in-a", "out-a", "in-b", "out-b"],
                      ["in-b", "out-b", "in-a", "out-a"])


def test_auth_header_shape():
    assert auth_header("abc").startswith("AUTHORIZATION: basic ")


def test_publish_cli_does_not_inject_ambient_github_token(tmp_path, monkeypatch):
    from scripts import fleet_status

    calls = {}

    def fake_publish(*args, **kwargs):
        calls.update(kwargs)

    monkeypatch.setattr(fleet_status, "publish_status_tree", fake_publish)
    monkeypatch.setenv("GITHUB_TOKEN", "ambient-secret")
    assert fleet_status.main([
        "publish", "--status-dir", str(tmp_path),
        "--branch", "status", "--message", "m",
    ]) == 0
    assert calls["token"] is None


def test_build_plan_rejects_unsafe_values():
    with pytest.raises(ValueError):
        build_plan([{"name": "../evil",
                     "repo_url": "https://github.com/o/r"}],
                   engine_bin="engine/oxo-flow", latest="0.31.0")
    with pytest.raises(ValueError):
        build_plan([{"name": "oxo-flow-x",
                     "repo_url": "javascript:alert(1)//github.com/o/r"}],
                   engine_bin="engine/oxo-flow", latest="0.31.0")
    with pytest.raises(ValueError):
        build_plan([{"name": "oxo-flow-x",
                     "repo_url": "https://github.com/o/r",
                     "entry": "../x.oxoflow"}],
                   engine_bin="engine/oxo-flow", latest="0.31.0")


def test_plan_includes_pin_and_latest():
    registry = [{"name": "oxo-flow-x", "repo_url": "https://github.com/o/oxo-flow-x"}]
    compat = {"oxo-flow-x": {"engine": "0.21.1", "reason": "r", "issue": "i"}}
    plan = build_plan(registry, names=[], compat=compat, latest="0.31.0",
                      engine_bin="engine/oxo-flow",
                      pinned_bins={"0.21.1": "engine/0.21.1/oxo-flow"})
    include = plan["matrix"]["include"][0]
    assert include["engine_version"] == "0.21.1"
    assert include["engine_compat_version"] == "0.31.0"
    assert plan["engine_versions"] == ["0.31.0", "0.21.1"]


def test_plan_filters_names():
    registry = [{"name": "oxo-flow-a", "repo_url": "https://github.com/o/oxo-flow-a"},
                {"name": "oxo-flow-b", "repo_url": "https://github.com/o/oxo-flow-b"}]
    plan = build_plan(registry, names=["oxo-flow-b"], compat={}, latest="0.31.0",
                      engine_bin="engine/oxo-flow", pinned_bins={})
    assert [entry["name"] for entry in plan["matrix"]["include"]] == ["oxo-flow-b"]


def test_plan_marks_data_gated_from_dry_run_quickstart():
    registry = [
        {"name": "oxo-flow-a", "repo_url": "https://github.com/o/oxo-flow-a",
         "quickstart": "oxo-flow dry-run main.oxoflow"},
        {"name": "oxo-flow-b", "repo_url": "https://github.com/o/oxo-flow-b",
         "quickstart": "oxo-flow run main.oxoflow"},
    ]
    plan = build_plan(registry, names=[], compat={}, latest="0.37.0",
                      engine_bin="engine/oxo-flow", pinned_bins={})
    flags = {e["name"]: e["data_gated"] for e in plan["matrix"]["include"]}
    assert flags == {"oxo-flow-a": True, "oxo-flow-b": False}


def test_run_verify_data_gated_accepts_missing_source_only(tmp_path, fake_engine,
                                                          monkeypatch):
    repo = make_mini_repo(tmp_path)
    monkeypatch.setenv("FAKE_MODE", "missing-source")
    gated = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                       head_sha="a" * 40, allow_missing_sources=True)
    assert gated["checks"]["health"] == "ok"
    assert gated["checks"]["dry_run"]["gated"] is True
    assert gated["checks"]["dry_run"]["plan_lines"] == 2
    strict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine,
                        head_sha="a" * 40)
    assert strict["checks"]["health"] == "failing"


def test_pinned_engine_controls_health(tmp_path, fake_engine_pass, fake_engine_fail):
    repo = make_mini_repo(tmp_path)
    verdict = run_verify("oxo-flow-mini", repo, engine_bin=fake_engine_pass,
                         head_sha="a" * 40,
                         compat_engine_bin=fake_engine_fail)
    assert verdict["checks"]["health"] == "ok"
    assert verdict["engine_compat"]["latest_state"] == "fail"
