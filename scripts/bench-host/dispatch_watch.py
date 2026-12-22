#!/usr/bin/env python3
"""Dispatch the automation-watch workflow from bench-host cron.

GitHub Actions `schedule` events were observed arriving many hours late on
this repository.  The host cron block calls this script every 30 minutes as
a reliable trigger while the host is online; the workflow's own `schedule`
remains the fallback for detecting a dead host.

The token needs `Actions: write` on this repository.  Prefer a dedicated
0600 file `$BENCH_HOME/etc/actions-token`, or grant that permission to the
existing `$BENCH_HOME/etc/bench-token`.  Tokens are never printed.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

DEFAULT_REPO = "oxo-flow-community/oxo-flow-community.github.io"
DEFAULT_WORKFLOW = "automation-watch.yml"
_TOKEN_RE = re.compile(r"^[A-Za-z0-9._-]+$")


def _redact(text: str, token: str) -> str:
    """Never surface a token (or credential-like strings) in logs."""
    cleaned = text.replace(token, "[redacted]") if token else text
    cleaned = re.sub(r"gh[pousr]_[A-Za-z0-9_]+", "[redacted]", cleaned)
    cleaned = re.sub(r"github_pat_[A-Za-z0-9_]+", "[redacted]", cleaned)
    return cleaned


def _token_file(bench_home: pathlib.Path, explicit: str | None) -> pathlib.Path | None:
    if explicit:
        path = pathlib.Path(explicit)
        return path if path.is_file() else None
    for name in ("actions-token", "bench-token"):
        path = bench_home / "etc" / name
        if path.is_file():
            return path
    return None


def dispatch(*, repo: str, workflow: str, ref: str, token: str,
             api_url: str, timeout: int = 30) -> tuple[int | None, str]:
    url = (f"{api_url.rstrip('/')}/repos/{repo}/actions/workflows/"
           f"{workflow}/dispatches")
    request = urllib.request.Request(
        url,
        data=json.dumps({"ref": ref}).encode(),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "oxo-bench-dispatch-watch",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, ""
    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read(65536).decode("utf-8", "replace")
        except Exception:
            raw = ""
        detail = _redact(raw, token).replace("\n", " ").strip()[:200]
        return exc.code, detail
    except Exception as exc:
        # Do not interpolate exception text: malformed header/token errors
        # may echo the Authorization value.
        return None, type(exc).__name__


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dispatch-watch")
    parser.add_argument("--bench-home",
                        default=os.environ.get("BENCH_HOME")
                        or str(pathlib.Path.home() / "oxo-bench"))
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--workflow", default=DEFAULT_WORKFLOW)
    parser.add_argument("--ref", default="main")
    parser.add_argument("--token-file")
    parser.add_argument("--api-url",
                        default=os.environ.get("GITHUB_API_URL",
                                               "https://api.github.com"))
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args(argv)

    home = pathlib.Path(args.bench_home)
    if args.token_file:
        token_path = pathlib.Path(args.token_file)
        if not token_path.is_file():
            print(f"dispatch-watch: ERROR token file not found: "
                  f"{args.token_file}")
            return 1
    else:
        token_path = _token_file(home, None)
        if token_path is None:
            print(f"dispatch-watch: no token file under {home}/etc/"
                  "(actions-token or bench-token); skipping")
            return 0
    try:
        token = token_path.read_bytes().decode("utf-8").strip()
    except OSError as exc:
        print(f"dispatch-watch: cannot read token file {token_path.name}: "
              f"{type(exc).__name__}")
        return 1
    except UnicodeDecodeError:
        print(f"dispatch-watch: ERROR token file {token_path.name} is not "
              "valid UTF-8/ASCII; refusing")
        return 1
    if not token:
        print(f"dispatch-watch: empty token file {token_path.name}; skipping")
        return 0
    if len(token) > 512 or not _TOKEN_RE.match(token):
        print(f"dispatch-watch: ERROR token file {token_path.name} contains "
              "invalid characters or length (whitespace/control/non-ASCII); "
              "refusing")
        return 1
    status, detail = dispatch(
        repo=args.repo, workflow=args.workflow, ref=args.ref,
        token=token, api_url=args.api_url, timeout=args.timeout)
    if status in (200, 201, 202, 204):
        print(f"dispatch-watch: dispatched {args.repo} {args.workflow} "
              f"ref={args.ref} status={status} token={token_path.name}")
        return 0
    print(f"dispatch-watch: ERROR dispatch failed status={status} "
          f"token={token_path.name} detail={detail[:200]}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
