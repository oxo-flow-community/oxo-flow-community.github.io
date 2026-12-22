from __future__ import annotations

import datetime
import json
import pathlib

from scripts.fleet import automation_watch as watch


NOW = datetime.datetime(2026, 12, 22, 12, 0, tzinfo=datetime.timezone.utc)


def _bench(**overrides):
    data = {
        "schema_version": 2,
        "heartbeat_at": "2026-12-22T11:55:00+00:00",
        "host": "bench-host",
        "engine": "0.38.0",
        "state": "online",
        "lanes": [],
        "disk_free_gb": 100,
        "load1": 0.5,
        "tests": {
            "oxo-flow-a": {"verdict": "pass", "exit": 0,
                           "at": "2026-12-22T10:00:00+08:00"},
            "oxo-flow-b": {"verdict": "pass", "exit": 0,
                           "at": "2026-12-22T10:00:00+08:00"},
        },
    }
    data.update(overrides)
    return data


def _fleet(**overrides):
    entry = {
        "name": "oxo-flow-a",
        "health": "ok",
        "live": {"state": "valid", "evidence": {}},
        "checks": {"validate": {"state": "pass"},
                   "lint": {"state": "pass"},
                   "dry_run": {"state": "pass"}},
    }
    data = {
        "schema_version": 1,
        "generated_at": "2026-12-22T08:00:00Z",
        "engine": {"version": "0.38.0"},
        "entries": [
            entry,
            dict(entry, name="oxo-flow-b"),
        ],
    }
    data.update(overrides)
    return data


def _evaluate(bench=None, fleet=None, latest="v0.38.0", **kw):
    return watch.evaluate(
        registry_names=["oxo-flow-a", "oxo-flow-b"],
        bench=_bench() if bench is None else bench,
        fleet=_fleet() if fleet is None else fleet,
        latest_engine_tag=latest, now=NOW, **kw)


def _keys(report):
    return {alert["key"] for alert in report["alerts"]}


def test_healthy_snapshot_has_no_alerts():
    report = _evaluate()
    assert report["ok"] is True
    assert report["alerts"] == []
    assert report["entry_count"] == 2
    body = watch.render_issue_body(report, mention="ShixiangWang")
    assert "All automated bench/watchdog checks are passing" in body
    assert "Attention: @ShixiangWang" in body
    assert watch.parse_issue_keys(body) == []


def test_bench_missing_stale_offline_and_bad_timestamp():
    assert "bench-missing" in _keys(_evaluate(bench={}))
    stale = _bench(heartbeat_at="2026-12-22T11:00:00+00:00")
    assert "bench-heartbeat-stale" in _keys(_evaluate(bench=stale))
    offline = _bench(state="offline")
    assert "bench-offline" in _keys(_evaluate(bench=offline))
    unreadable = _bench(heartbeat_at="not-a-time")
    assert "bench-heartbeat-unreadable" in _keys(_evaluate(bench=unreadable))


def test_bench_running_missing_or_stale_start_alerts():
    report = _evaluate(bench=_bench(tests={
        "oxo-flow-a": {"verdict": "running", "exit": None, "at": "x"},
        "oxo-flow-b": {"verdict": "running", "exit": None, "at": "x",
                       "started_at": "2026-12-22T09:00:00+00:00"},
    }))
    assert _keys(report) == {
        "bench-test-running-time:oxo-flow-a",
        "bench-test-running-stale:oxo-flow-b",
    }


def test_bench_running_unreadable_future_and_custom_threshold():
    report = _evaluate(bench=_bench(tests={
        "oxo-flow-a": {"verdict": "running", "started_at": "not-a-time"},
        "oxo-flow-b": {"verdict": "running",
                       "started_at": "2026-12-22T13:00:00+00:00"},
    }))
    assert _keys(report) == {
        "bench-test-running-time:oxo-flow-a",
        "bench-test-running-stale:oxo-flow-b",
    }
    report = _evaluate(
        bench=_bench(tests={
            "oxo-flow-a": {"verdict": "running",
                           "started_at": "2026-12-22T11:00:00+00:00"},
            "oxo-flow-b": {"verdict": "running",
                           "started_at": "2026-12-22T11:50:00+00:00"},
        }),
        bench_running_stale_minutes=30)
    assert _keys(report) == {"bench-test-running-stale:oxo-flow-a"}


def test_bench_never_run_unknown_and_inconsistent_verdicts():
    report = _evaluate(bench=_bench(tests={
        "oxo-flow-a": {"verdict": "never_run"},
        "oxo-flow-b": {},
    }))
    assert _keys(report) == {
        "bench-test-never-run:oxo-flow-a",
        "bench-test-unknown:oxo-flow-b",
    }
    report = _evaluate(bench=_bench(tests={
        "oxo-flow-a": {"verdict": "pass", "exit": 1},
        "oxo-flow-b": {"verdict": "pass", "exit": 0},
    }))
    assert _keys(report) == {"bench-test-fail:oxo-flow-a"}


def test_empty_or_malformed_registry_alerts():
    report = watch.evaluate(
        registry_names=[], bench=_bench(), fleet=_fleet(),
        latest_engine_tag="v0.38.0", now=NOW, registry_total=0)
    assert _keys(report) == {"registry-empty"}
    assert report["ok"] is False

    report = watch.evaluate(
        registry_names=["oxo-flow-a"], bench=_bench(), fleet=_fleet(),
        latest_engine_tag="v0.38.0", now=NOW, registry_total=3)
    assert "registry-malformed" in _keys(report)


def test_extreme_timestamp_and_unhashable_names_do_not_crash():
    assert watch._parse_ts("0001-01-01T00:00:00+05:00") is None
    assert watch._parse_ts("9999-12-31T23:59:59-05:00") is None
    report = _evaluate(
        bench=_bench(heartbeat_at="0001-01-01T00:00:00+05:00"),
        fleet=_fleet(generated_at="9999-12-31T23:59:59-05:00"))
    assert {"bench-heartbeat-unreadable",
            "status-timestamp-unreadable"} <= _keys(report)

    fleet = _fleet(entries=[
        {"name": ["not", "hashable"], "health": "ok"},
        {"name": {"nested": True}, "health": "ok"},
        {"name": "oxo-flow-a", "health": "ok",
         "live": {"state": "valid"}, "checks": None},
    ])
    report = watch.evaluate(
        registry_names=["oxo-flow-a", "oxo-flow-b", ["bad"], None],
        bench=_bench(), fleet=fleet, latest_engine_tag="v0.38.0", now=NOW)
    assert "status-entry-missing:oxo-flow-b" in _keys(report)
    assert report["entry_count"] == 2


def test_bench_tests_fail_missing_and_running():
    tests = {
        "oxo-flow-a": {"verdict": "fail", "exit": 1, "at": "x"},
        "oxo-flow-b": {"verdict": "running", "exit": None, "at": "x",
                       "started_at": "2026-12-22T11:50:00+00:00"},
    }
    report = _evaluate(bench=_bench(tests=tests))
    assert _keys(report) == {"bench-test-fail:oxo-flow-a"}
    report = _evaluate(bench=_bench(tests={
        "oxo-flow-a": {"verdict": "pass", "exit": 0, "at": "x"}}))
    assert _keys(report) == {"bench-test-missing:oxo-flow-b"}


def test_bench_parked_entries_are_alerted():
    report = _evaluate(bench=_bench(tests={
        "oxo-flow-a": {"verdict": "parked", "parked": True,
                       "exit": None, "at": "2026-12-22T10:00:00+08:00"},
        "oxo-flow-b": {"verdict": "pass", "exit": 0, "at": "x"},
    }))
    assert _keys(report) == {"bench-test-parked:oxo-flow-a"}
    assert "parked" in report["alerts"][0]["title"].lower()


def test_malformed_snapshot_shapes_do_not_crash():
    fleet = _fleet()
    fleet["engine"] = ["not", "a", "dict"]
    entry = fleet["entries"][0]
    entry["health"] = "fail"
    entry["checks"] = ["not", "a", "dict"]
    entry["live"] = "not-a-dict"
    entry["head"] = {"sha": None}
    report = _evaluate(fleet=fleet)
    assert {"status-health:oxo-flow-a", "status-live:oxo-flow-a"} <= _keys(report)
    detail = next(a["detail"] for a in report["alerts"]
                  if a["key"] == "status-live:oxo-flow-a")
    assert "head=)." in detail

    fleet = _fleet()
    fleet["entries"][0]["live"] = {"state": "stale"}
    fleet["entries"][0]["head"] = None
    assert "status-live:oxo-flow-a" in _keys(_evaluate(fleet=fleet))

    assert "status-missing" in _keys(_evaluate(fleet=["bad"]))
    assert "bench-missing" in _keys(_evaluate(bench=["bad"]))
    assert _evaluate(fleet=dict(_fleet(), entries=[
        "bad", {"name": "oxo-flow-a", "health": "ok", "live": None,
                "checks": None},
    ]))["alerts"]


def test_load_json_rejects_invalid_utf8(tmp_path):
    path = tmp_path / "bad.json"
    path.write_bytes(b"\xff\xfe\x00")
    assert watch._load_json(str(path)) is None


def test_release_lookup_error_is_an_alert(tmp_path, monkeypatch, capsys):
    report = _evaluate(latest=None, latest_release_error="FLEET_TOKEN missing")
    assert _keys(report) == {"engine-release-check-failed"}
    assert "FLEET_TOKEN missing" in report["alerts"][0]["detail"]

    class Args:
        latest_release = None
    tag, source, error = watch._latest_engine_tag(Args(), None)
    assert tag is None and source == "error" and "FLEET_TOKEN" in error

    registry = tmp_path / "pipelines.json"
    registry.write_text(json.dumps([{"name": "oxo-flow-a"},
                                    {"name": "oxo-flow-b"}]))
    bench = tmp_path / "bench.json"
    bench.write_text(json.dumps(_bench()))
    fleet = tmp_path / "fleet.json"
    fleet.write_text(json.dumps(_fleet()))
    monkeypatch.delenv("FLEET_TOKEN", raising=False)
    monkeypatch.setenv("GITHUB_TOKEN", "gh-issue-only-token")
    monkeypatch.delenv("GH_TOKEN", raising=False)
    rc = watch.main([
        "--repo", "o/r", "--registry", str(registry),
        "--bench", str(bench), "--fleet", str(fleet),
        "--now", "2026-12-22T12:00:00Z", "--dry-run",
    ])
    out = capsys.readouterr().out
    assert rc == 0
    assert "engine-release-check-failed" in out
    assert "FLEET_TOKEN" in out

    class BoomGitHub:
        def __init__(self, _token):
            pass

        def latest_release(self, _repo):
            raise watch.GitHubError("read TimeoutError: timed out")

    monkeypatch.setattr(watch, "GitHub", BoomGitHub)
    tag, source, error = watch._latest_engine_tag(Args(), "fleet-token")
    assert tag is None and source == "error" and "timed out" in error


def test_status_missing_stale_health_live_and_entries():
    assert "status-missing" in _keys(_evaluate(fleet={}))
    slow = _fleet(generated_at="2026-12-20T00:00:00Z")
    assert "status-stale" in _keys(_evaluate(fleet=slow))

    fleet = _fleet()
    fleet["entries"][0]["health"] = "fail"
    fleet["entries"][0]["checks"]["dry_run"] = {"state": "fail"}
    fleet["entries"][1]["live"] = {"state": "stale"}
    report = _evaluate(fleet=fleet)
    assert _keys(report) == {"status-health:oxo-flow-a",
                             "status-live:oxo-flow-b"}
    detail = next(a["detail"] for a in report["alerts"]
                  if a["key"] == "status-health:oxo-flow-a")
    assert "dry_run=fail" in detail

    fleet = _fleet()
    fleet["entries"] = [fleet["entries"][0]]
    report = _evaluate(fleet=fleet)
    assert _keys(report) == {"status-entry-missing:oxo-flow-b"}


def test_engine_release_and_version_drift():
    report = _evaluate(latest="v0.39.0")
    assert _keys(report) == {"engine-release:v0.39.0"}
    assert "0.38.0" in report["alerts"][0]["detail"]
    assert _evaluate(latest="v0.38.0")["ok"] is True
    assert _evaluate(latest="v0.37.9")["ok"] is True
    bad_release = _evaluate(latest="not-a-version")
    assert _keys(bad_release) == {"engine-release-unparseable"}
    assert bad_release["ok"] is False

    fleet = _fleet(engine={"version": "0.37.0"})
    report = _evaluate(fleet=fleet)
    assert _keys(report) == {"engine-version-drift"}

    bad = _evaluate(
        bench=_bench(engine="0.38.0-12-gabc"),
        fleet=_fleet(engine={"version": "release-2026"}))
    assert {"bench-engine-unparseable",
            "status-engine-unparseable"} <= _keys(bad)
    for malformed in ("", "   ", 0, 0.38, False, [], {}):
        report = _evaluate(fleet=_fleet(engine={"version": malformed}))
        assert "status-engine-missing" in _keys(report), malformed
        assert report["ok"] is False


def test_render_and_parse_markers_and_transitions():
    report = _evaluate(
        bench=_bench(heartbeat_at="2026-12-22T10:00:00+00:00"),
        latest="v0.39.0")
    body = watch.render_issue_body(report, mention="@ShixiangWang")
    assert "Attention: @ShixiangWang" in body
    keys = watch.parse_issue_keys(body)
    assert keys == sorted(_keys(report))
    assert watch.parse_issue_keys("no marker") is None
    assert watch.parse_issue_keys(
        "<!-- automation-watch-keys: [bad] -->") is None
    comment = watch.transition_comment(
        ["new-key"], ["old-key"],
        {"new-key": {"title": "New title"}}, "2026-12-22T12:00:00Z")
    assert "`new-key`: New title" in comment
    assert "`old-key`" in comment
    mention_comment = watch.transition_comment(
        ["new-key"], [], {"new-key": {"title": "New"}},
        "2026-12-22T12:00:00Z", mention="ShixiangWang")
    assert "Attention: @ShixiangWang" in mention_comment
    assert "Attention:" not in watch.transition_comment(
        [], ["old-key"], {}, "2026-12-22T12:00:00Z", mention="ShixiangWang")


class FakeGitHub:
    def __init__(self, issues=None):
        self.issues = list(issues or [])
        self.events = []
        self._next = max([int(i["number"]) for i in self.issues] or [0]) + 1

    def list_issues(self, repo, label):
        self.events.append(("list", repo, label))
        return [dict(i) for i in self.issues if i.get("state", "open") == "open"]

    def ensure_label(self, repo, label):
        self.events.append(("label", repo, label))

    def create_issue(self, repo, title, body, labels=None):
        self.events.append(("create", repo, title, labels))
        issue = {"number": self._next, "title": title, "body": body,
                 "state": "open", "labels": labels or []}
        self._next += 1
        self.issues.append(issue)
        return issue

    def update_issue(self, repo, number, body):
        self.events.append(("update", repo, number))
        for issue in self.issues:
            if int(issue["number"]) == int(number):
                issue["body"] = body
                return issue
        raise AssertionError(f"missing issue {number}")

    def comment_issue(self, repo, number, body):
        self.events.append(("comment", repo, number, body))

    def close_issue(self, repo, number):
        self.events.append(("close", repo, number))
        for issue in self.issues:
            if int(issue["number"]) == int(number):
                issue["state"] = "closed"


def test_sync_issue_create_update_transition_and_close():
    gh = FakeGitHub()
    alert_report = _evaluate(
        bench=_bench(heartbeat_at="2026-12-22T10:00:00+00:00"))
    result = watch.sync_issue(gh, "o/r", alert_report, mention="ShixiangWang")
    assert result.startswith("created issue #1")
    assert ("label", "o/r", "automation-alert") in gh.events
    create = [e for e in gh.events if e[0] == "create"][0]
    assert create[3] == ["automation-alert"]
    assert gh.issues[0]["body"].count("bench-heartbeat-stale") >= 1

    gh.events.clear()
    watch.sync_issue(gh, "o/r", alert_report)
    assert any(e[0] == "update" for e in gh.events)
    assert not any(e[0] == "comment" for e in gh.events)

    gh.events.clear()
    new_report = _evaluate(
        bench=_bench(heartbeat_at="2026-12-22T10:00:00+00:00"),
        latest="v0.39.0")
    watch.sync_issue(gh, "o/r", new_report)
    comments = [e for e in gh.events if e[0] == "comment"]
    assert comments and "engine-release:v0.39.0" in comments[0][3]

    gh.events.clear()
    result = watch.sync_issue(gh, "o/r", _evaluate())
    assert result.startswith("closed recovered issue(s): #1")
    assert gh.issues[0]["state"] == "closed"
    comments = [e for e in gh.events if e[0] == "comment"]
    assert "All automated bench watchdog checks are passing again" in comments[0][3]


def test_sync_issue_all_clear_no_issue_and_duplicates_closed():
    gh = FakeGitHub()
    assert watch.sync_issue(gh, "o/r", _evaluate()) == "all clear (no open issue)"
    assert gh.events == [("list", "o/r", "automation-alert")]

    gh = FakeGitHub([
        {"number": 3, "body": "old", "state": "open"},
        {"number": 4, "body": "dup", "state": "open"},
    ])
    alert_report = _evaluate(bench={})
    watch.sync_issue(gh, "o/r", alert_report)
    assert gh.issues[1]["state"] == "closed"
    assert any(e[0] == "close" and e[2] == 4 for e in gh.events)


def test_cli_dry_run(tmp_path, capsys):
    registry = tmp_path / "pipelines.json"
    registry.write_text(json.dumps([{"name": "oxo-flow-a"},
                                    {"name": "oxo-flow-b"}]))
    bench = tmp_path / "bench.json"
    bench.write_text(json.dumps(_bench()))
    fleet = tmp_path / "fleet.json"
    fleet.write_text(json.dumps(_fleet()))
    release = tmp_path / "release.json"
    release.write_text(json.dumps({"tag_name": "v0.38.0"}))
    rc = watch.main([
        "--repo", "o/r", "--registry", str(registry),
        "--bench", str(bench), "--fleet", str(fleet),
        "--latest-release", str(release),
        "--now", "2026-12-22T12:00:00Z", "--dry-run",
        "--mention", "ShixiangWang",
    ])
    out = capsys.readouterr().out
    assert rc == 0
    assert "alerts=0" in out
    assert "All automated bench/watchdog checks are passing" in out
    assert "Attention: @ShixiangWang" in out


def test_cli_bad_registry_returns_2(tmp_path, capsys):
    rc = watch.main(["--repo", "o/r", "--registry", str(tmp_path / "nope"),
                     "--dry-run"])
    assert rc == 2
    assert "cannot read registry" in capsys.readouterr().err


def test_cli_empty_registry_is_not_all_clear(tmp_path, capsys):
    registry = tmp_path / "pipelines.json"
    registry.write_text("[]")
    bench = tmp_path / "bench.json"
    bench.write_text(json.dumps(_bench()))
    fleet = tmp_path / "fleet.json"
    fleet.write_text(json.dumps(_fleet()))
    release = tmp_path / "release.json"
    release.write_text(json.dumps({"tag_name": "v0.38.0"}))
    rc = watch.main([
        "--repo", "o/r", "--registry", str(registry),
        "--bench", str(bench), "--fleet", str(fleet),
        "--latest-release", str(release),
        "--now", "2026-12-22T12:00:00Z", "--dry-run",
    ])
    out = capsys.readouterr().out
    assert rc == 0
    assert "registry-empty" in out
    assert "All automated bench/watchdog checks are passing" not in out


def test_automation_watch_workflow_shape():
    import yaml
    wf = yaml.safe_load(pathlib.Path(
        ".github/workflows/automation-watch.yml").read_text())
    triggers = wf.get("on") or wf.get(True)
    assert "schedule" in triggers and "workflow_dispatch" in triggers
    assert wf["permissions"]["issues"] == "write"
    assert wf["permissions"]["contents"] == "read"
    job = wf["jobs"]["watch"]
    text = " ".join(step.get("run", "") for step in job["steps"])
    assert "contents/bench.json?ref=bench" in text
    assert "contents/fleet.json?ref=status" in text
    assert "set -uo pipefail" in text
    assert "python -m scripts.fleet.automation_watch" in text
    env = job["steps"][-1].get("env", {})
    assert "GITHUB_TOKEN" in env and "FLEET_TOKEN" in env
    assert "WATCHDOG_MENTION" in env
    assert "WATCHDOG_RUNNING_STALE_MINUTES" in env
    assert "--bench-running-stale-minutes" in text
