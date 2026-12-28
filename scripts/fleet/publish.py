"""Publish a status tree to a single-commit orphan branch via git worktree."""
from __future__ import annotations

import base64
import contextlib
import pathlib
import shutil
import subprocess
import tempfile

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX host: no lock, no race
    fcntl = None


def auth_header(token: str) -> str:
    encoded = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    return f"AUTHORIZATION: basic {encoded}"


# GitHub egress from a bench host is intermittent and a `git push` can block on
# a half-open TCP connection indefinitely. `publish-bench.py` runs from cron, so
# one stalled push would hold the publish lock and starve every later tick; every
# git call therefore carries a wall-clock bound.
GIT_TIMEOUT = 120


def _decode(raw):
    # `TimeoutExpired.stdout`/`.stderr` stay *bytes* even when the call ran with
    # text=True: CPython builds them in Popen._check_timeout before the decode
    # that only happens on the normal return path. Handing bytes to callers that
    # expect str would crash _release_stale_worktrees (split/partition) and
    # corrupt _remote_sha's --force-with-lease argument.
    if isinstance(raw, bytes):
        return raw.decode("utf-8", "replace")
    return raw


def _git(args: list[str], cwd: pathlib.Path, check: bool = True,
         timeout: int = GIT_TIMEOUT):
    # A timeout is a *failure of the git call*, so it must obey `check` like any
    # other nonzero exit. `subprocess.run` raises instead, which would let a
    # best-effort call (check=False: `fetch`, `rev-parse`, cleanup) abort the
    # whole publish — e.g. an intermittent `git fetch` taking the tick down
    # before it could self-heal. Report it as exit 124 (timeout's own code).
    cmd = ["git", *args]
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                              check=check, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        if check:
            raise
        return subprocess.CompletedProcess(cmd, 124, _decode(exc.stdout) or "",
                                           "git timed out")


def _release_stale_worktrees(repo_root: pathlib.Path, branch: str,
                             keep: pathlib.Path) -> None:
    # A publisher killed between `worktree add` and its cleanup leaves a temp
    # worktree with the target branch checked out. The next run's
    # `branch -D <branch>` then fails ("cannot force update the branch used by
    # worktree ...") and `checkout --orphan` exits 128 on every tick until an
    # operator clears it by hand. Reclaim those leftovers first: a worktree is
    # stale when it is not the one we just made and either its directory is gone
    # or it sits in the system temp dir, where our own worktrees are created.
    proc = _git(["worktree", "list", "--porcelain"], repo_root, check=False)
    temp_root = pathlib.Path(tempfile.gettempdir()).resolve()
    block: dict[str, str] = {}

    def stale(item: dict[str, str]) -> bool:
        target = item.get("worktree")
        if not target or target == str(keep):
            return False
        if not pathlib.Path(target).exists():
            return True
        in_temp = temp_root in pathlib.Path(target).resolve().parents
        return in_temp and item.get("branch") == f"refs/heads/{branch}"

    for line in [*proc.stdout.splitlines(), ""]:
        if not line.strip():
            if block and stale(block):
                _git(["worktree", "remove", "--force", block["worktree"]],
                     repo_root, check=False, timeout=30)
            block = {}
            continue
        key, _, value = line.partition(" ")
        block[key.strip()] = value.strip()
    _git(["worktree", "prune"], repo_root, check=False, timeout=30)


def _remote_sha(repo_root: pathlib.Path, branch: str) -> str | None:
    proc = _git(["rev-parse", "--verify", "--quiet", f"origin/{branch}"],
                repo_root, check=False)
    return proc.stdout.strip() or None


@contextlib.contextmanager
def _locked(path: pathlib.Path):
    # POSIX advisory lock so concurrent publishers serialize rather than race.
    if fcntl is None:  # pragma: no cover - non-POSIX host
        yield
        return
    with open(path, "a+") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def _publish_lock(repo_root: pathlib.Path, branch: str) -> pathlib.Path:
    # Two publishers rewriting the same orphan branch must not interleave: each
    # reclaims "stale" worktrees and would `worktree remove --force` the other's
    # live one, which still has the branch checked out. The lock sits beside the
    # git dir, so it also serializes publishers on different login nodes when
    # the checkout lives on shared storage.
    git_dir = repo_root / ".git"
    where = git_dir if git_dir.is_dir() else pathlib.Path(tempfile.gettempdir())
    return where / f"oxo-publish-{branch.replace('/', '-')}.lock"


def publish_status_tree(status_dir: pathlib.Path, branch: str, message: str,
                        token: str | None = None, force: bool = True,
                        cwd: pathlib.Path | None = None) -> None:
    repo_root = pathlib.Path(cwd or pathlib.Path.cwd())
    with _locked(_publish_lock(repo_root, branch)):
        _publish_locked(status_dir, branch, message, token=token, force=force,
                        repo_root=repo_root)


def _publish_locked(status_dir: pathlib.Path, branch: str, message: str, *,
                    token: str | None, force: bool, repo_root: pathlib.Path) -> None:
    status_dir = pathlib.Path(status_dir)
    temp = pathlib.Path(tempfile.mkdtemp(prefix="oxo-status-"))
    worktree = temp / "worktree"
    try:
        _git(["fetch", "origin", branch], repo_root, check=False)
        remote_sha = _remote_sha(repo_root, branch)
        _git(["worktree", "add", "--detach", str(worktree), "HEAD"],
             repo_root)
        if remote_sha and not force:
            _git(["checkout", "-B", branch, f"origin/{branch}"], worktree)
        else:
            # One root commit per publish when force=True: no history growth.
            _release_stale_worktrees(repo_root, branch, worktree)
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


def publish_file_tree(staging_dir: pathlib.Path, dest_prefix: str, branch: str,
                      message: str, token: str | None = None,
                      cwd: pathlib.Path | None = None) -> bool:
    """Merge staging_dir into dest_prefix on `branch`; return True if pushed.

    Unlike publish_status_tree (which replaces the whole orphan branch), the
    evidence branch accumulates per-repo pairs: existing files are kept and
    only dest_prefix is written. Idempotent (no commit when the resulting
    tree already matches origin) and serialized by the same per-branch flock
    discipline as the status publisher. Every git call is bounded by
    GIT_TIMEOUT, and the push is never forced.
    """
    repo_root = pathlib.Path(cwd or pathlib.Path.cwd())
    staging = pathlib.Path(staging_dir)
    if not staging.is_dir():
        raise FileNotFoundError(staging)
    prefix = pathlib.PurePosixPath(dest_prefix)
    if prefix.is_absolute() or ".." in prefix.parts or not prefix.parts:
        raise ValueError(f"unsafe dest_prefix: {dest_prefix!r}")
    with _locked(_publish_lock(repo_root, branch)):
        return _publish_file_tree_locked(
            staging, prefix, branch, message, token=token,
            repo_root=repo_root)


def _publish_file_tree_locked(staging: pathlib.Path,
                              prefix: pathlib.PurePosixPath, branch: str,
                              message: str, *, token: str | None,
                              repo_root: pathlib.Path) -> bool:
    temp = pathlib.Path(tempfile.mkdtemp(prefix="oxo-evidence-"))
    worktree = temp / "worktree"
    try:
        _git(["fetch", "origin", branch], repo_root, check=False)
        remote_sha = _remote_sha(repo_root, branch)
        _git(["worktree", "add", "--detach", str(worktree), "HEAD"],
             repo_root)
        _release_stale_worktrees(repo_root, branch, worktree)
        if remote_sha:
            _git(["checkout", "-B", branch, f"origin/{branch}"], worktree)
        else:
            _git(["branch", "-D", branch], worktree, check=False)
            _git(["checkout", "--orphan", branch], worktree)
            for child in worktree.iterdir():
                if child.name == ".git":
                    continue
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
        dest = worktree / prefix
        dest.mkdir(parents=True, exist_ok=True)
        for src in sorted(staging.rglob("*")):
            if not src.is_file():
                continue
            target = dest / src.relative_to(staging)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, target)
        if remote_sha:
            _git(["add", "-A", "--", prefix.as_posix()], worktree)
        else:
            _git(["add", "-A"], worktree)
        tree = _git(["write-tree"], worktree).stdout.strip()
        if remote_sha:
            remote_tree = _git(["rev-parse", f"origin/{branch}^{{tree}}"],
                               repo_root, check=False).stdout.strip()
            if remote_tree == tree:
                return False
        _git(["-c", "user.name=oxo-flow-bench",
              "-c", "user.email=bench@oxo-flow-community.invalid",
              "commit", "-q", "-m", message], worktree)
        push = (["-c",
                 f"http.https://github.com/.extraheader={auth_header(token)}"]
                if token else [])
        push += ["push", "origin", f"HEAD:{branch}"]
        for attempt in range(3):
            proc = _git(push, worktree, check=False)
            if proc.returncode == 0:
                return True
            if attempt == 2:
                raise RuntimeError(proc.stderr.strip() or "git push failed")
            _git(["fetch", "origin", branch], repo_root, check=False)
            if _remote_sha(repo_root, branch):
                rebase = _git(["-c", "user.name=oxo-flow-bench",
                               "-c", "user.email=bench@oxo-flow-community.invalid",
                               "rebase", f"origin/{branch}"], worktree,
                              check=False)
                if rebase.returncode != 0:
                    _git(["rebase", "--abort"], worktree, check=False)
                    raise RuntimeError(rebase.stderr.strip()
                                       or "git rebase failed")
    finally:
        _git(["worktree", "remove", "--force", str(worktree)], repo_root,
             check=False)
        shutil.rmtree(temp, ignore_errors=True)
