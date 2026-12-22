from __future__ import annotations

import importlib.util
import io
import json
import pathlib
import shutil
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
        seen["headers"] = {k.lower(): v for k, v in req.header_items()}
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
    assert seen["timeout"] == 30
    assert seen["headers"]["accept"] == "application/vnd.github+json"
    assert seen["headers"]["content-type"] == "application/json"
    assert "oxo-bench-dispatch-watch" in seen["headers"]["user-agent"]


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
            io.BytesIO(b'{"message":"Resource not accessible bench-token-value"}'))

    monkeypatch.setattr(mod.urllib.request, "urlopen", fake_urlopen)
    rc = mod.main(["--bench-home", str(home), "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 1
    assert "status=403" in out
    assert "bench-token-value" not in out
    assert "[redacted]" in out


def test_dispatch_watch_rejects_malformed_token_without_calling_api(
        tmp_path, monkeypatch, capsys):
    mod = _module()
    home = tmp_path / "bench"
    (home / "etc").mkdir(parents=True)
    (home / "etc" / "actions-token").write_text(
        "line1\nSUPERSECRET-TOKEN\n")
    monkeypatch.setattr(
        mod.urllib.request, "urlopen",
        lambda *_a, **_k: (_ for _ in ()).throw(AssertionError("called")))
    rc = mod.main(["--bench-home", str(home), "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 1
    assert "invalid characters" in out
    assert "SUPERSECRET" not in out and "line1" not in out


def test_dispatch_watch_generic_exception_hides_message(
        tmp_path, monkeypatch, capsys):
    mod = _module()
    home = tmp_path / "bench"
    (home / "etc").mkdir(parents=True)
    (home / "etc" / "actions-token").write_text("secret-token-value\n")

    def fail(*_a, **_k):
        raise TimeoutError("Bearer secret-token-value timed out")

    monkeypatch.setattr(mod.urllib.request, "urlopen", fail)
    rc = mod.main(["--bench-home", str(home), "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 1
    assert "TimeoutError" in out
    assert "secret-token-value" not in out


def test_dispatch_watch_redacts_http_body_before_truncation(
        tmp_path, monkeypatch, capsys):
    mod = _module()
    home = tmp_path / "bench"
    (home / "etc").mkdir(parents=True)
    token = "".join(f"seg{i:03d}_" for i in range(40))
    (home / "etc" / "actions-token").write_text(token + "\n")

    def fake_urlopen(req, timeout=0):
        body = ("x" * 50 + token + "y" * 300).encode()
        raise urllib.error.HTTPError(
            req.full_url, 403, "Forbidden", {}, io.BytesIO(body))

    monkeypatch.setattr(mod.urllib.request, "urlopen", fake_urlopen)
    rc = mod.main(["--bench-home", str(home), "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 1
    assert "status=403" in out
    assert token not in out
    assert "seg000_" not in out and "seg010_" not in out
    assert "[redacted]" in out


def test_dispatch_watch_explicit_token_file_length_and_body_read_error(
        tmp_path, monkeypatch, capsys):
    mod = _module()
    home = tmp_path / "bench"
    home.mkdir(parents=True)
    explicit = tmp_path / "my-token"
    explicit.write_text("explicit-token-value\n")
    seen = {}

    def ok_urlopen(req, timeout=0):
        seen["auth"] = req.get_header("Authorization")
        return _Response()

    monkeypatch.setattr(mod.urllib.request, "urlopen", ok_urlopen)
    rc = mod.main(["--bench-home", str(home), "--token-file", str(explicit),
                   "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 0 and "status=204" in out
    assert seen["auth"] == "Bearer explicit-token-value"

    long_token = "b" * 513
    explicit.write_text(long_token + "\n")
    rc = mod.main(["--bench-home", str(home), "--token-file", str(explicit),
                   "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 1 and "invalid characters or length" in out
    assert long_token not in out

    explicit.write_text("normal-token\n")

    class BadBody:
        def read(self, *_args):
            raise OSError("body read failed")

        def close(self):
            pass

    def bad_http(req, timeout=0):
        raise urllib.error.HTTPError(
            req.full_url, 403, "Forbidden", {}, BadBody())

    monkeypatch.setattr(mod.urllib.request, "urlopen", bad_http)
    rc = mod.main(["--bench-home", str(home), "--token-file", str(explicit),
                   "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 1 and "status=403" in out
    assert "normal-token" not in out
    assert "body read failed" not in out

    rc = mod.main(["--bench-home", str(home), "--repo", "o/r",
                   "--token-file", str(tmp_path / "missing-token")])
    out = capsys.readouterr().out
    assert rc == 1 and "token file not found" in out


def test_dispatch_watch_handles_non_utf8_empty_and_unreadable_tokens(
        tmp_path, monkeypatch, capsys):
    mod = _module()
    home = tmp_path / "bench"
    etc = home / "etc"
    etc.mkdir(parents=True)
    token_file = etc / "actions-token"
    token_file.write_bytes(b"\xff\xfeSECRET\n")
    rc = mod.main(["--bench-home", str(home), "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 1 and "not valid UTF-8" in out
    assert "SECRET" not in out

    token_file.write_text("")
    rc = mod.main(["--bench-home", str(home), "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 0 and "empty token file actions-token" in out

    token_file.write_text("TOKEN-CONTENT\n")
    monkeypatch.setattr(
        pathlib.Path, "read_bytes",
        lambda _self: (_ for _ in ()).throw(PermissionError("denied")))
    rc = mod.main(["--bench-home", str(home), "--repo", "o/r"])
    out = capsys.readouterr().out
    assert rc == 1 and "PermissionError" in out
    assert "TOKEN-CONTENT" not in out


def test_redact_known_credential_patterns_without_exact_token():
    mod = _module()
    assert mod._redact("ghp_abc123DEF", "other") == "[redacted]"
    assert mod._redact("github_pat_abc_123", "other") == "[redacted]"
    assert mod._redact("prefix secret suffix", "secret") == \
        "prefix [redacted] suffix"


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
    script.write_text(
        "import sys\n"
        "print('fake-dispatch status=204 ARGS ' + ' '.join(sys.argv[1:]))\n")
    env = dict(os.environ, BENCH_HOME=str(bench), BENCH_PYTHON="python3")
    proc = subprocess.run(
        ["bash", str(repo / "scripts" / "bench-host" / "dispatch-watch.sh")],
        env=env, capture_output=True, text=True, check=True,
        preexec_fn=lambda: os.umask(0o022))
    assert proc.returncode == 0
    log_path = bench / "var" / "log" / "dispatch-watch.log"
    assert (log_path.stat().st_mode & 0o777) == 0o600
    log = log_path.read_text()
    assert "fake-dispatch status=204" in log
    assert "--bench-home" in log and str(bench) in log
    assert "--repo" in log
    assert "exit=0" in log


def test_dispatch_watch_wrapper_logs_failure_and_missing_script(tmp_path):
    import os
    import subprocess
    repo = Path(__file__).resolve().parents[1]
    bench = tmp_path / "bench"
    env = dict(os.environ, BENCH_HOME=str(bench), BENCH_PYTHON="python3")
    wrapper = str(repo / "scripts" / "bench-host" / "dispatch-watch.sh")
    proc = subprocess.run(["bash", wrapper], env=env, capture_output=True,
                          text=True, check=True)
    assert proc.returncode == 0
    log = (bench / "var" / "log" / "dispatch-watch.log").read_text()
    assert "dispatch-watch.py missing" in log

    script = bench / "site" / "scripts" / "bench-host" / "dispatch_watch.py"
    script.parent.mkdir(parents=True)
    script.write_text("import sys\nprint('failed')\nsys.exit(7)\n")
    subprocess.run(["bash", wrapper], env=env, capture_output=True, text=True,
                   check=True)
    log = (bench / "var" / "log" / "dispatch-watch.log").read_text()
    assert "failed" in log and "(exit=7)" in log


def test_dispatch_watch_wrapper_never_logs_malformed_token(tmp_path):
    import os
    import subprocess
    repo = Path(__file__).resolve().parents[1]
    bench = tmp_path / "bench"
    script = bench / "site" / "scripts" / "bench-host" / "dispatch_watch.py"
    script.parent.mkdir(parents=True)
    shutil.copy2(Path(__file__).resolve().parents[1] / "scripts" /
                 "bench-host" / "dispatch_watch.py", script)
    (bench / "etc").mkdir(parents=True)
    (bench / "etc" / "actions-token").write_text("line1\nSUPERSECRET\n")
    env = dict(os.environ, BENCH_HOME=str(bench), BENCH_PYTHON="python3")
    subprocess.run(
        ["bash", str(repo / "scripts" / "bench-host" / "dispatch-watch.sh")],
        env=env, capture_output=True, text=True, check=True)
    log = (bench / "var" / "log" / "dispatch-watch.log").read_text()
    assert "invalid characters" in log
    assert "SUPERSECRET" not in log and "line1" not in log


def test_dispatch_watch_wrapper_redacts_403_and_non_utf8_logs(tmp_path):
    import http.server
    import os
    import subprocess
    import threading
    repo = Path(__file__).resolve().parents[1]
    bench = tmp_path / "bench"
    script = bench / "site" / "scripts" / "bench-host" / "dispatch_watch.py"
    script.parent.mkdir(parents=True)
    shutil.copy2(repo / "scripts" / "bench-host" / "dispatch_watch.py", script)
    (bench / "etc").mkdir(parents=True)
    token = "wrapper-secret-token-0123456789"
    (bench / "etc" / "actions-token").write_text(token + "\n")

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            self.rfile.read(length)
            body = json.dumps({"message": f"denied {token}"}).encode()
            self.send_response(403)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        (bench / "etc" / "host.env").write_text(
            f"GITHUB_API_URL=http://127.0.0.1:{server.server_port}\n")
        env = dict(os.environ, BENCH_HOME=str(bench), BENCH_PYTHON="python3")
        subprocess.run(
            ["bash", str(repo / "scripts" / "bench-host" /
                         "dispatch-watch.sh")],
            env=env, capture_output=True, text=True, check=True)
        log = (bench / "var" / "log" / "dispatch-watch.log").read_text()
        assert "status=403" in log
        assert "[redacted]" in log
        assert token not in log
    finally:
        server.shutdown()
        server.server_close()

    (bench / "etc" / "actions-token").write_bytes(b"\xff\xfeSECRET\n")
    subprocess.run(
        ["bash", str(repo / "scripts" / "bench-host" / "dispatch-watch.sh")],
        env=dict(os.environ, BENCH_HOME=str(bench), BENCH_PYTHON="python3"),
        capture_output=True, text=True, check=True)
    log = (bench / "var" / "log" / "dispatch-watch.log").read_text()
    assert "not valid UTF-8" in log
    assert "SECRET" not in log
