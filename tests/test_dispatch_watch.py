from __future__ import annotations

import importlib.util
import io
import json
import urllib.error
from pathlib import Path


def _module():
    path = (Path(__file__).resolve().parents[1] / "scripts" / "bench-host"
            / "dispatch_watch.py")
    spec = importlib.util.spec_from_file_location("dispatch_watch", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Response:
    status = 204

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False


def test_dispatch_watch_posts_workflow_dispatch_without_printing_token(
        tmp_path, monkeypatch, capsys):
    mod = _module()
    home = tmp_path / "bench"
    (home / "etc").mkdir(parents=True)
    (home / "etc" / "actions-token").write_text("super-secret-token\n")
    seen = {}

    def fake_urlopen(req, timeout=0):
        seen["url"] = req.full_url
        seen["method"] = req.get_method()
        seen["auth"] = req.get_header("Authorization")
        seen["data"] = json.loads(req.data)
        seen["timeout"] = timeout
        return _Response()

    monkeypatch.setattr(mod.urllib.request, "urlopen", fake_urlopen)
    rc = mod.main(["--bench-home", str(home), "--repo", "o/r",
                   "--workflow", "automation-watch.yml", "--ref", "main"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "status=204" in out
    assert "super-secret-token" not in out
    assert seen["url"].endswith(
        "/repos/o/r/actions/workflows/automation-watch.yml/dispatches")
    assert seen["method"] == "POST"
    assert seen["auth"] == "Bearer super-secret-token"
    assert seen["data"] == {"ref": "main"}


def test_dispatch_watch_falls_back_to_bench_token_and_reports_403(
        tmp_path, monkeypatch, capsys):
    mod = _module()
    home = tmp_path / "bench"
    (home / "etc").mkdir(parents=True)
    (home / "etc" / "bench-token").write_text("bench-token-value\n")

    def fake_urlopen(req, timeout=0):
        assert req.get_header("Authorization") == "Bearer bench-token-value"
        raise urllib.error.HTTPError(
            req.full_url, 403, "Forbidden", {},
            io.BytesIO(b'{"message":"Resource not accessible"}'))

    monkeypatch.setattr(mod.urllib.request, "urlopen", fake_urlopen)
    rc = mod.main(["--bench-home", str(home), "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 1
    assert "status=403" in out
    assert "bench-token-value" not in out


def test_dispatch_watch_skips_without_token(tmp_path, capsys):
    mod = _module()
    rc = mod.main(["--bench-home", str(tmp_path), "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "no token file" in out


def test_dispatch_watch_shell_wrapper_logs_result(tmp_path):
    import os
    import subprocess
    repo = Path(__file__).resolve().parents[1]
    bench = tmp_path / "bench"
    script = bench / "site" / "scripts" / "bench-host" / "dispatch_watch.py"
    script.parent.mkdir(parents=True)
    script.write_text("print('fake-dispatch status=204')\n")
    env = dict(os.environ, BENCH_HOME=str(bench), BENCH_PYTHON="python3")
    proc = subprocess.run(
        ["bash", str(repo / "scripts" / "bench-host" / "dispatch-watch.sh")],
        env=env, capture_output=True, text=True, check=True)
    assert proc.returncode == 0
    log = (bench / "var" / "log" / "dispatch-watch.log").read_text()
    assert "fake-dispatch status=204" in log
    assert "exit=0" in log
