"""Publish a status tree to a single-commit orphan branch via git worktree."""
from __future__ import annotations

import base64
import pathlib
import shutil
import subprocess
import tempfile


def auth_header(token: str) -> str:
    encoded = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    return f"AUTHORIZATION: basic {encoded}"


def _git(args: list[str], cwd: pathlib.Path, check: bool = True):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, check=check)


def _remote_sha(repo_root: pathlib.Path, branch: str) -> str | None:
    proc = _git(["rev-parse", "--verify", "--quiet", f"origin/{branch}"],
                repo_root, check=False)
    return proc.stdout.strip() or None


def publish_status_tree(status_dir: pathlib.Path, branch: str, message: str,
                        token: str | None = None, force: bool = True,
                        cwd: pathlib.Path | None = None) -> None:
    repo_root = pathlib.Path(cwd or pathlib.Path.cwd())
    status_dir = pathlib.Path(status_dir)
    temp = pathlib.Path(tempfile.mkdtemp(prefix="oxo-status-"))
    worktree = temp / "worktree"
    _git(["fetch", "origin", branch], repo_root, check=False)
    remote_sha = _remote_sha(repo_root, branch)
    _git(["worktree", "add", "--detach", str(worktree), "HEAD"], repo_root)
    try:
        if remote_sha and not force:
            _git(["checkout", "-B", branch, f"origin/{branch}"], worktree)
        else:
            # One root commit per publish when force=True: no history growth.
            _git(["branch", "-D", branch], worktree, check=False)
            _git(["checkout", "--orphan", branch], worktree)
        for child in worktree.iterdir():
            if child.name == ".git":
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
        shutil.copytree(status_dir, worktree, dirs_exist_ok=True)
        _git(["add", "-A"], worktree)
        tree = _git(["write-tree"], worktree).stdout.strip()
        if remote_sha:
            remote_tree = _git(["rev-parse", f"origin/{branch}^{{tree}}"],
                               repo_root, check=False).stdout.strip()
            if remote_tree == tree:
                return
        _git(["-c", "user.name=oxo-flow-bot",
              "-c", "user.email=bot@oxo-flow-community.invalid",
              "commit", "-q", "-m", message], worktree)

        push = (["-c", f"http.https://github.com/.extraheader={auth_header(token)}"]
                if token else [])
        push += ["push"]
        if force and remote_sha:
            push.append(f"--force-with-lease=refs/heads/{branch}:{remote_sha}")
        push += ["origin", f"HEAD:{branch}"]
        for attempt in range(3):
            proc = _git(push, worktree, check=False)
            if proc.returncode == 0:
                return
            if attempt == 2:
                raise RuntimeError(proc.stderr.strip() or "git push failed")
            _git(["fetch", "origin", branch], repo_root, check=False)
            remote_sha = _remote_sha(repo_root, branch)
            if force and remote_sha:
                lease = f"--force-with-lease=refs/heads/{branch}:{remote_sha}"
                push = [part for part in push if not part.startswith(
                    "--force-with-lease=")]
                push.insert(-2, lease)
    finally:
        _git(["worktree", "remove", "--force", str(worktree)], repo_root,
             check=False)
        shutil.rmtree(temp, ignore_errors=True)
