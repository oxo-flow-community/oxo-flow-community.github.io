#!/usr/bin/env python3
"""Sync workflow-repository metadata.json into data/pipelines.json.

The repo owns repo facts; the registry owns curation. Nothing is deleted: a missing
derived field is preserved with a warning, and editorial fields are never touched.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import urllib.request
from datetime import date

from scripts.fleet.github import USER_AGENT, GitHub
from scripts.fleet.registry import load_registry, repo_slug
from scripts.fleet.security import validate_name, validate_repo_url
from scripts.fleet.upstream import escape_text

DERIVED_FIELDS = (
    "name", "title", "description", "origin", "engine", "source", "scope",
    "excluded", "tools", "rule_count", "installation", "license",
    "upstream_license", "repo_url", "entry",
)
EDITORIAL_FIELDS = (
    "domain", "tags", "created", "coverage", "quickstart", "quickstart_note",
    "live_profile", "fidelity_md", "compute", "flow_views", "workflowhub",
    "not_applicable",
)
IDENTITY_FIELDS = ("name", "title", "description", "origin", "repo_url")


def merge_metadata(entry: dict, metadata: dict) -> tuple[dict, list[str]]:
    merged = dict(entry)
    warnings: list[str] = []
    if not metadata:
        return merged, ["metadata.json: missing"]
    if metadata.get("name") != entry.get("name"):
        return merged, [f"name: metadata.json says {metadata.get('name')!r}"]
    for field in DERIVED_FIELDS:
        if field in metadata:
            merged[field] = metadata[field]
        elif field in entry:
            warnings.append(f"{field}: missing from metadata.json")
    return merged, warnings


def apply_fleet_rating(registry_rating: str, derived: str,
                       approved_rating: str | None, policy: str) -> str:
    if policy == "active" and approved_rating == derived:
        return derived
    return registry_rating


def _fleet_matches_head(fleet_entry: dict, head: str | None) -> bool:
    """Return True only when the fleet snapshot was computed at the synced head.

    Fleet entries record the repository head they were checked at. A snapshot
    from a different head (for example the previous commit before a rule-count
    change) is stale for the freshly synced metadata and must not override it;
    entries without head provenance are treated the same way.
    """
    if not isinstance(head, str) or not head:
        return False
    fleet_head = (fleet_entry.get("head") or {}).get("sha")
    return isinstance(fleet_head, str) and fleet_head == head


def _metadata_offline(root: pathlib.Path, name: str) -> tuple[dict | None, str | None, str | None]:
    file = root / name / "metadata.json"
    if not file.is_file():
        return None, None, None
    head = None
    try:
        head = subprocess.run(
            ["git", "-C", str(root / name), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        ref = subprocess.run(
            ["git", "-C", str(root / name), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        ref = "HEAD"
    return json.loads(file.read_text()), head, ref


def _metadata_online(gh: GitHub, repo_url: str) -> tuple[dict | None, str | None, str | None]:
    slug = repo_slug(repo_url)
    info = gh.repo(slug) or {}
    ref = info.get("default_branch") or "main"
    head = gh.default_branch_head(slug)
    if not head:
        return None, None, ref
    url = f"https://raw.githubusercontent.com/{slug}/{head}/metadata.json"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read()), head, ref
    except Exception:
        return None, head, ref


def sync_registry(registry: list[dict], metadata_root: pathlib.Path | None = None,
                  gh: GitHub | None = None, fleet: dict | None = None,
                  attestations: dict | None = None,
                  policy: str = "shadow") -> tuple[list[dict], list[str]]:
    fleet_entries = {entry.get("name"): entry
                     for entry in (fleet or {}).get("entries", [])}
    approved = {
        name: entry.get("approved_rating")
        for name, entry in ((attestations or {}).get("entries") or {}).items()
    }
    output = []
    changes: list[str] = []
    for entry in registry:
        name = entry.get("name", "")
        if not validate_name(name):
            changes.append(f"{name}: invalid name; not synced")
            output.append(entry)
            continue
        repo_url = entry.get("repo_url", "")
        if not validate_repo_url(repo_url):
            changes.append(f"{name}: invalid repo_url; not synced")
            output.append(entry)
            continue
        if metadata_root is not None:
            metadata, head, ref = _metadata_offline(metadata_root, name)
        elif gh is not None:
            metadata, head, ref = _metadata_online(gh, repo_url)
        else:
            metadata, head, ref = None, None, None
        identity_ok = bool(metadata) and metadata.get("name") == name and all(
            str(metadata.get(field) or "").strip() for field in IDENTITY_FIELDS)
        if identity_ok:
            identity_ok = validate_repo_url(metadata.get("repo_url"))
        if not identity_ok:
            changes.append(f"{name}: metadata identity invalid; not synced")
            output.append(entry)
            continue
        merged, warnings = merge_metadata(entry, metadata)
        for warning in warnings:
            changes.append(f"{name}: {warning}")
        head_changed = (entry.get("repo_head") or {}).get("sha") != head
        if head_changed or merged != entry:
            merged["repo_head"] = {"sha": head, "ref": ref}
            merged["synced_at"] = date.today().isoformat()
        else:
            merged = dict(entry)
        if name in fleet_entries:
            fleet_entry = fleet_entries[name]
            # Both fields are derived from the fleet snapshot's checked head:
            # applying them when the snapshot lags the fresh metadata would
            # clobber newer rule counts and ratings with stale values.
            if _fleet_matches_head(fleet_entry, head):
                surface_count = (fleet_entry.get("surface") or {}).get("rule_count")
                if isinstance(surface_count, int) and surface_count > 0:
                    merged["rule_count"] = surface_count
                merged["rating"] = apply_fleet_rating(
                    entry.get("rating", "community"),
                    (fleet_entry.get("rating") or {}).get("derived", ""),
                    approved.get(name), policy,
                )
        if merged != entry:
            changes.append(f"{name}: registry fields updated")
        output.append(merged)
    return output, changes


def _git(*args: str) -> None:
    subprocess.run(["git", *args], check=True)


def _close_stale_pr() -> None:
    subprocess.run(["gh", "pr", "close", "bot/registry-sync", "--delete-branch"],
                   check=False, capture_output=True)


def open_pr(changes: list[str]) -> int:
    _git("checkout", "-B", "bot/registry-sync")
    _git("add", "data/pipelines.json", "docs/pipelines",
         "docs/javascripts/pipelines-data.js")
    diff = subprocess.run(["git", "status", "--porcelain"],
                          capture_output=True, text=True).stdout.strip()
    if not diff:
        _close_stale_pr()
        return 0
    _git("-c", "user.name=oxo-flow-bot",
         "-c", "user.email=bot@oxo-flow-community.invalid",
         "commit", "-m", "chore(registry): sync workflow metadata")
    _git("push", "--force", "-u", "origin", "bot/registry-sync")
    env = dict(os.environ)
    title = "chore(registry): sync workflow metadata"
    body = "Automated metadata sync from the workflow repositories.\n\n" + "\n".join(
        f"- {escape_text(line)}" for line in changes)
    listed = subprocess.run(
        ["gh", "pr", "list", "--head", "bot/registry-sync", "--json", "number",
         "--jq", ".[0].number"],
        capture_output=True, text=True, env=env,
    ).stdout.strip()
    if listed:
        _git_env(["gh", "pr", "edit", listed, "--title", title,
                  "--body", body], env)
    else:
        _git_env(["gh", "pr", "create", "--title", title, "--body", body,
                  "--head", "bot/registry-sync", "--base", "main"], env)
    return 0


def _git_env(cmd: list[str], env: dict) -> None:
    subprocess.run(cmd, check=True, env=env)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sync_registry")
    parser.add_argument("--registry", default="data/pipelines.json")
    parser.add_argument("--metadata-root")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--open-pr", action="store_true")
    parser.add_argument("--fleet-file")
    parser.add_argument("--attestations", default="data/attestations.json")
    parser.add_argument("--token")
    args = parser.parse_args(argv)

    registry = load_registry(args.registry)
    fleet = (json.loads(pathlib.Path(args.fleet_file).read_text())
             if args.fleet_file else None)
    attestations = {}
    if pathlib.Path(args.attestations).is_file():
        attestations = json.loads(pathlib.Path(args.attestations).read_text())
    policy = attestations.get("policy", "shadow")
    gh = None if args.metadata_root else GitHub(
        args.token or os.environ.get("FLEET_TOKEN"))
    synced, changes = sync_registry(
        registry,
        metadata_root=(pathlib.Path(args.metadata_root) if args.metadata_root else None),
        gh=gh, fleet=fleet, attestations=attestations, policy=policy,
    )
    for line in changes:
        print(line)
    if not changes:
        print("no drift")
        if args.open_pr:
            _close_stale_pr()
        return 0
    if args.write:
        pathlib.Path(args.registry).write_text(
            json.dumps(synced, indent=1, ensure_ascii=False) + "\n")
        subprocess.run([sys.executable, "scripts/generate.py"], check=True)
    if args.open_pr:
        return open_pr(changes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
