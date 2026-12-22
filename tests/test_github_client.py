from __future__ import annotations

import io
import urllib.error

import pytest

from scripts.fleet.github import GitHub, GitHubError, GitHubHTTPError


def test_http_error_includes_api_detail(monkeypatch):
    def fail(*_args, **_kwargs):
        raise urllib.error.HTTPError(
            "https://api.github.com/repos/x/y", 403, "Forbidden", {},
            io.BytesIO(b'{"message":"Resource not accessible by token"}'))

    monkeypatch.setattr("urllib.request.urlopen", fail)
    with pytest.raises(GitHubHTTPError) as err:
        GitHub("token").request("GET", "/repos/x/y")
    assert err.value.code == 403
    assert "Resource not accessible by token" in str(err.value)


class _Response:
    def __init__(self, body: bytes):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def read(self):
        return self.body


def test_read_timeout_becomes_retryable_github_error(monkeypatch):
    calls = {"n": 0}

    class _TimeoutResponse(_Response):
        def read(self):
            calls["n"] += 1
            raise TimeoutError("timed out")

    monkeypatch.setattr("urllib.request.urlopen",
                        lambda *_a, **_k: _TimeoutResponse(b""))
    with pytest.raises(GitHubError, match="TimeoutError"):
        GitHub("token").request("GET", "/repos/x/y")
    assert calls["n"] == 2


def test_non_json_success_becomes_github_error(monkeypatch):
    calls = {"n": 0}

    def fake_urlopen(*_a, **_k):
        calls["n"] += 1
        return _Response(b"<html>proxy error</html>")

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    with pytest.raises(GitHubError, match="JSONDecodeError"):
        GitHub("token").request("GET", "/repos/x/y")
    assert calls["n"] == 2


def test_post_does_not_retry_after_timeout(monkeypatch):
    calls = {"n": 0}

    class _TimeoutResponse(_Response):
        def read(self):
            calls["n"] += 1
            raise TimeoutError("timed out")

    monkeypatch.setattr("urllib.request.urlopen",
                        lambda *_a, **_k: _TimeoutResponse(b""))
    with pytest.raises(GitHubError, match="TimeoutError"):
        GitHub("token").request("POST", "/repos/x/y/issues",
                                {"title": "x"})
    assert calls["n"] == 1


def test_post_does_not_retry_http_500(monkeypatch):
    calls = {"n": 0}

    def fail(*_a, **_k):
        calls["n"] += 1
        raise urllib.error.HTTPError(
            "https://api.github.com/repos/x/y/issues", 500, "err", {},
            io.BytesIO(b'{"message":"boom"}'))

    monkeypatch.setattr("urllib.request.urlopen", fail)
    with pytest.raises(GitHubHTTPError) as err:
        GitHub("token").request("POST", "/repos/x/y/issues",
                                {"title": "x"})
    assert err.value.code == 500
    assert calls["n"] == 1
