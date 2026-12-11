from __future__ import annotations

import io
import urllib.error

import pytest

from scripts.fleet.github import GitHub, GitHubHTTPError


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
