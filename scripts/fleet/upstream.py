"""Compare pinned sources with their upstreams and render the digest."""
from __future__ import annotations

from packaging.version import InvalidVersion, Version


def _strip(tag: str) -> str:
    return tag[1:] if tag.startswith("v") else tag


def _version(tag: str | None) -> Version | None:
    if not tag:
        return None
    try:
        return Version(_strip(tag))
    except InvalidVersion:
        return None


def upstream_state(pinned_tag, pinned_sha, latest_tag, head_sha) -> str:
    pinned_version = _version(pinned_tag)
    latest_version = _version(latest_tag)
    if pinned_version is not None and latest_version is not None:
        if pinned_version == latest_version:
            return "current"
        return "behind" if pinned_version < latest_version else "ahead"
    if pinned_sha and head_sha:
        return "current" if pinned_sha == head_sha else "behind"
    if pinned_tag and latest_tag:
        return "current" if pinned_tag == latest_tag else "behind"
    return "untracked"


def _latest_tag(gh, repo: str) -> str | None:
    release = gh.latest_release(repo)
    if release and release.get("tag_name"):
        return release["tag_name"]
    tags = gh.tags(repo)
    versions = [(Version(_strip(tag)), tag) for tag in tags if _version(tag)]
    if versions:
        return max(versions)[1]
    return tags[0] if tags else None


def check_upstream(gh, source: dict, checked_at: str, repo_url: str | None = None,
                   expected_license: str | None = None) -> dict:
    repo = source.get("repo")
    result = {
        "repo": repo,
        "pinned_tag": source.get("tag"),
        "pinned_sha": source.get("sha"),
        "latest_tag": None,
        "state": "untracked",
        "archived": None,
        "pushed_at": None,
        "license": None,
        "license_drift": False,
        "checked_at": checked_at,
    }
    if not repo:
        return result
    if repo_url and source.get("url") == repo_url:
        return result
    try:
        info = gh.repo(repo) or {}
        raw_latest = _latest_tag(gh, repo)
        latest_tag = _strip(raw_latest) if raw_latest else None
        head_sha = gh.default_branch_head(repo)
        license_id = (info.get("license") or {}).get("spdx_id")
        result.update({
            "latest_tag": latest_tag,
            "latest_tag_raw": raw_latest,
            "state": upstream_state(source.get("tag"), source.get("sha"),
                                    raw_latest, head_sha),
            "archived": info.get("archived"),
            "pushed_at": info.get("pushed_at"),
            "license": license_id,
            "license_drift": bool(
                expected_license and license_id
                and expected_license != license_id
            ),
        })
        return result
    except Exception as exc:  # API outage is data, not a fleet failure
        result["state"] = "error"
        result["detail"] = str(exc)
        return result


def escape_text(value) -> str:
    text = str(value if value is not None else "—")
    text = text.replace("\r", " ").replace("\n", " ")
    text = text.replace("|", "\\|").replace("`", "ˋ")
    text = text.replace("@", "@​")
    text = text.replace("[", "\\[").replace("]", "\\]")
    return text


def _cell(value) -> str:
    return escape_text(value)


def digest_markdown(fleet: dict) -> str:
    lines = [
        "| Workflow | Source | Pinned | Latest | State | Compare | Checked |",
        "|---|---|---|---|---|---|---|",
    ]
    for entry in fleet.get("entries", []):
        upstream = entry.get("upstream") or {}
        repo = upstream.get("repo") or ""
        pinned = upstream.get("pinned_tag") or upstream.get("pinned_sha") or "—"
        latest = upstream.get("latest_tag") or "—"
        compare = "—"
        if repo and upstream.get("pinned_tag") and upstream.get("latest_tag"):
            latest_raw = upstream.get("latest_tag_raw") or upstream["latest_tag"]
            compare = (f"https://github.com/{repo}/compare/"
                       f"{upstream['pinned_tag']}...{latest_raw}")
        lines.append(
            f"| {_cell(entry.get('name'))} | {_cell(repo)} | {_cell(pinned)} | "
            f"{_cell(latest)} | {_cell(upstream.get('state'))} | {_cell(compare)} | "
            f"{_cell(upstream.get('checked_at'))} |"
        )
    return "\n".join(lines) + "\n"


def upsert_issue(gh, repo: str, label: str, title: str, body: str,
                 transition_lines: list[str]) -> int:
    issues = gh.list_issues(repo, label)
    if issues:
        number = issues[0]["number"]
        gh.update_issue(repo, number, body)
    else:
        gh.ensure_label(repo, label)
        number = gh.create_issue(repo, title, body, labels=[label])["number"]
    for line in transition_lines:
        gh.comment_issue(repo, number, line)
    return number


def transitions(previous: dict | None, current: dict) -> list[str]:
    previous_states = {
        entry.get("name"): (entry.get("upstream") or {}).get("state")
        for entry in (previous or {}).get("entries", [])
    }
    lines = []
    for entry in current.get("entries", []):
        upstream = entry.get("upstream") or {}
        if upstream.get("state") != "behind":
            continue
        name = entry.get("name")
        before = previous_states.get(name)
        if before == "behind":
            continue
        latest = upstream.get("latest_tag") or "?"
        lines.append(f"{name}: {before or 'new'} -> behind ({latest})")
    return lines
