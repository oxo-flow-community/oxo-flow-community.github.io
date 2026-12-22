"""Minimal GitHub REST client for cross-repo public reads and issue updates."""
from __future__ import annotations

import http.client
import json
import urllib.error
import urllib.request

API = "https://api.github.com"
USER_AGENT = "oxo-flow-community-fleet"


class GitHubError(RuntimeError):
    pass


class GitHubHTTPError(GitHubError):
    def __init__(self, code: int, path: str, detail: str = ""):
        self.code = code
        self.path = path
        self.detail = detail
        message = f"GitHub API {code} for {path}"
        if detail:
            message += f": {detail}"
        super().__init__(message)


class GitHub:
    def __init__(self, token: str | None = None, timeout: int = 30,
                 api: str = API):
        self.token = token
        self.timeout = timeout
        self.api = api.rstrip("/")

    def _headers(self) -> dict:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def request(self, method: str, path: str, data: dict | None = None):
        body = json.dumps(data).encode() if data is not None else None
        headers = self._headers()
        if body is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(self.api + path, data=body, method=method,
                                     headers=headers)
        attempts = (2 if method.upper() in ("GET", "HEAD", "PUT", "DELETE")
                    else 1)
        for attempt in range(attempts):
            retry_left = attempt + 1 < attempts
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read()
                return json.loads(raw) if raw else {}
            except urllib.error.HTTPError as exc:
                if exc.code >= 500 and retry_left:
                    continue
                try:
                    detail = exc.read().decode("utf-8", "replace")[:500]
                except Exception:
                    detail = ""
                raise GitHubHTTPError(exc.code, path, detail) from exc
            except urllib.error.URLError as exc:
                if retry_left:
                    continue
                raise GitHubError(str(exc)) from exc
            except (TimeoutError, OSError, http.client.HTTPException,
                    json.JSONDecodeError, UnicodeDecodeError) as exc:
                if retry_left:
                    continue
                raise GitHubError(
                    f"{type(exc).__name__}: {exc}") from exc
        raise GitHubError("request failed after retry")

    def get(self, path: str):
        return self.request("GET", path)

    def get_optional(self, path: str):
        try:
            return self.get(path)
        except GitHubHTTPError as exc:
            if exc.code == 404:
                return None
            raise

    def latest_release(self, repo: str):
        return self.get_optional(f"/repos/{repo}/releases/latest")

    def release(self, repo: str, tag: str):
        return self.get_optional(f"/repos/{repo}/releases/tags/{tag}")

    def tags(self, repo: str) -> list[str]:
        data = self.get_optional(f"/repos/{repo}/tags?per_page=100") or []
        return [item["name"] for item in data]

    def repo(self, repo: str):
        return self.get_optional(f"/repos/{repo}")

    def default_branch_head(self, repo: str) -> str | None:
        commits = self.get_optional(f"/repos/{repo}/commits?per_page=1") or []
        return commits[0]["sha"] if commits else None

    def check_runs(self, repo: str, sha: str):
        return self.get_optional(f"/repos/{repo}/commits/{sha}/check-runs")

    def list_issues(self, repo: str, label: str) -> list[dict]:
        return self.get(f"/repos/{repo}/issues?labels={label}&state=open")

    def ensure_label(self, repo: str, label: str) -> None:
        try:
            self.request("POST", f"/repos/{repo}/labels",
                         {"name": label, "color": "ededed"})
        except GitHubHTTPError as exc:
            if exc.code != 422:
                raise

    def create_issue(self, repo: str, title: str, body: str,
                     labels: list[str] | None = None) -> dict:
        payload = {"title": title, "body": body}
        if labels:
            payload["labels"] = labels
        return self.request("POST", f"/repos/{repo}/issues", payload)

    def update_issue(self, repo: str, number: int, body: str) -> dict:
        return self.request("PATCH", f"/repos/{repo}/issues/{number}", {"body": body})

    def comment_issue(self, repo: str, number: int, body: str) -> dict:
        return self.request("POST", f"/repos/{repo}/issues/{number}/comments",
                            {"body": body})

    def close_issue(self, repo: str, number: int,
                    state_reason: str = "completed") -> dict:
        return self.request("PATCH", f"/repos/{repo}/issues/{number}",
                            {"state": "closed", "state_reason": state_reason})
