#!/usr/bin/env python3
"""Fleet status CLI: verify one repo, aggregate a fleet, publish the status branch.

Run as a module from the repository root:

    python -m scripts.fleet_status verify ...
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
from datetime import date, datetime, timezone

from scripts.fleet.attestations import (
    attestation_record,
    load_attestations,
    refresh_attestations,
    valid_attestation,
)
from scripts.fleet.badges import live_badge, rating_badge, upstream_badge
from scripts.fleet.checks import CheckResult, Checks, check_payload, run_checks
import scripts.fleet.engine as engine_mod
from scripts.fleet.engine import EngineError, parse_engine_version
from scripts.fleet.evidence import load_live, load_live_store
from scripts.fleet.github import GitHub
from scripts.fleet.publish import publish_status_tree
from scripts.fleet.rating import RatingInputs, derive_rating
from scripts.fleet.registry import load_registry, repo_slug
from scripts.fleet.security import (
    validate_engine_version,
    validate_entry_path,
    validate_name,
    validate_repo_url,
)
from scripts.fleet.status import build_entry_status, build_fleet
from scripts.fleet.surface import Surface, compute_surface
from scripts.fleet.upstream import (check_upstream, digest_markdown, transitions,
                                    upsert_issue)

IDENTITY_FIELDS = ("name", "title", "description", "origin", "repo_url")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _unknown_result(detail: str = "not checked") -> CheckResult:
    return CheckResult("unknown", detail, {}, "")


def _unknown_checks() -> Checks:
    result = _unknown_result()
    return Checks(result, result, result, None, 0, 0)


def _read_metadata(repo_dir: pathlib.Path) -> dict | None:
    path = repo_dir / "metadata.json"
    if not path.is_file():
        return None
    try:
        value = json.loads(path.read_text())
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def _resolve_entry(repo_dir: pathlib.Path, entry: str | None,
                   metadata: dict | None) -> tuple[str | None, str]:
    if entry:
        if not validate_entry_path(entry):
            raise ValueError(f"unsafe entry path: {entry!r}")
        if (repo_dir / entry).is_file():
            return entry, "cli"
    meta_entry = (metadata or {}).get("entry")
    if meta_entry:
        if not validate_entry_path(meta_entry):
            return None, "metadata"
        if (repo_dir / meta_entry).is_file():
            return meta_entry, "metadata"
        # A declared entry that has moved is authoritative: unknown, not a
        # silent validation of some other workflow file.
        return None, "metadata"
    if (repo_dir / "main.oxoflow").is_file():
        return "main.oxoflow", "convention"
    root = sorted(p for p in repo_dir.glob("*.oxoflow") if p.name != "main.oxoflow")
    if root:
        return root[0].name, "convention"
    workflow = sorted(repo_dir.glob("workflow/*.oxoflow"))
    if workflow:
        return workflow[0].relative_to(repo_dir).as_posix(), "convention"
    return None, "convention"


def _identity_valid(metadata: dict | None, name: str) -> bool:
    if not metadata:
        return False
    if metadata.get("name") != name:
        return False
    for field in IDENTITY_FIELDS:
        if not str(metadata.get(field) or "").strip():
            return False
    return validate_repo_url(metadata.get("repo_url"))


def _engine_version(engine_bin: pathlib.Path) -> str | None:
    try:
        proc = subprocess.run([str(engine_bin), "--version"],
                              capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    try:
        return parse_engine_version(proc.stdout)
    except ValueError:
        return None


def _is_data_gated(entry: dict) -> bool:
    """Registry convention: a dry-run quickstart marks a data-gated pipeline."""
    return str(entry.get("quickstart", "")).strip().startswith("oxo-flow dry-run")


def build_plan(registry: list[dict], *, names: list[str] | None = None,
               engine_bin: str | None = None, engine_dir: str | None = None,
               compat: dict | None = None, latest: str | None = None,
               pinned_bins: dict | None = None) -> dict:
    selected = set(names or [])
    compat = compat or {}
    pinned_bins = pinned_bins or {}
    include = []
    engine_versions = [latest] if latest else []
    for entry in registry:
        if selected and entry["name"] not in selected:
            continue
        if not validate_name(entry.get("name")):
            raise ValueError(f"unsafe workflow name: {entry.get('name')!r}")
        if not validate_repo_url(entry.get("repo_url")):
            raise ValueError(f"unsafe repository URL: {entry.get('repo_url')!r}")
        declared = entry.get("entry") or ""
        if declared and not validate_entry_path(declared):
            raise ValueError(f"unsafe entry path: {declared!r}")
        pin = (compat.get(entry["name"]) or {}).get("engine")
        if pin and not validate_engine_version(pin):
            raise ValueError(f"unsafe engine pin: {pin!r}")
        version = pin or latest
        item = {
            "name": entry["name"],
            "repo_url": entry.get("repo_url", ""),
            "entry": entry.get("entry", ""),
            "engine_bin": pinned_bins.get(version) or engine_bin,
            "engine_version": version,
            "engine_compat_bin": "",
            "data_gated": _is_data_gated(entry),
        }
        if pin:
            item["engine_compat_version"] = latest
            item["engine_compat_bin"] = (pinned_bins.get(latest) or engine_bin
                                         or "")
            if pin not in engine_versions:
                engine_versions.append(pin)
        include.append(item)
    return {"matrix": {"include": include}, "engine_versions": engine_versions}


def _read_compat(path: str | pathlib.Path) -> dict:
    file = pathlib.Path(path)
    if not file.is_file():
        return {}
    return json.loads(file.read_text())


def _ensure_engine(gh, version: str, engine_dir: str | pathlib.Path):
    try:
        release = engine_mod.resolve(gh, f"v{version}")
    except EngineError:
        release = engine_mod.resolve(gh, version)
    archive = engine_mod.download(
        release["url"], pathlib.Path(engine_dir) / f"{version}.tar.gz",
        token=getattr(gh, "token", None),
        expected_sha256=release.get("sha256"),
    )
    binary = engine_mod.extract_engine(
        archive, pathlib.Path(engine_dir) / version,
    )
    actual = _engine_version(binary)
    if actual and actual != version:
        raise RuntimeError(f"engine {version} reports {actual}")
    return binary, release


def seed_attestations(registry: list[dict], download_root: pathlib.Path,
                      out: pathlib.Path, verify_head: bool = False,
                      reviewed_at: str | None = None,
                      policy: str = "shadow") -> dict:
    from scripts.fleet.attestations import seed_attestation

    root = pathlib.Path(download_root)
    root.mkdir(parents=True, exist_ok=True)
    reviewed_at = reviewed_at or date.today().isoformat()
    entries = {}
    for entry in registry:
        name = entry["name"]
        dest = root / name
        if dest.is_dir():
            subprocess.run(["git", "-C", str(dest), "fetch", "--depth", "1",
                            "origin"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(dest), "reset", "--hard",
                            "FETCH_HEAD"], check=True, capture_output=True)
        else:
            subprocess.run(["git", "clone", "--quiet", "--depth", "1",
                            entry["repo_url"], str(dest)], check=True,
                           capture_output=True)
        head = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"],
                              check=True, capture_output=True,
                              text=True).stdout.strip()
        if verify_head:
            remote = subprocess.run(["git", "-C", str(dest), "ls-remote",
                                     "origin", "HEAD"], check=True,
                                    capture_output=True,
                                    text=True).stdout.split()[0]
            if remote != head:
                raise SystemExit(f"{name}: clone HEAD {head} != remote {remote}")
        surface = compute_surface(dest)
        entries[name] = seed_attestation(
            name, entry.get("origin", ""), entry.get("rating", "community"),
            surface, reviewed_at, head, entry.get("source"),
        )
    data = {"schema_version": 1, "policy": policy, "entries": entries}
    _dump(pathlib.Path(out), data)
    return data


@contextlib.contextmanager
def _fetch_evidence_store():
    """Fetch the site repo's evidence branch into a temp dir (once per
    verify invocation) and remove it when the context exits. Yields None
    when the branch does not exist yet or the fetch fails — callers then
    fall back to legacy in-repo evidence."""
    try:
        subprocess.run(["git", "fetch", "--quiet", "origin", "evidence"],
                       check=True, capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        yield None
        return
    with tempfile.TemporaryDirectory(prefix="evidence-store-") as tmp:
        try:
            archive = subprocess.run(["git", "archive", "origin/evidence"],
                                     check=True, capture_output=True,
                                     timeout=120)
            subprocess.run(["tar", "-x", "-C", tmp],
                           input=archive.stdout, check=True, timeout=120)
        except (OSError, subprocess.SubprocessError):
            yield None
            return
        yield pathlib.Path(tmp)


def run_verify(name: str, repo_dir: pathlib.Path, engine_bin: pathlib.Path,
               head_sha: str, entry: str | None = None,
               head_ref: str = "main", repo_url: str | None = None,
               compat_engine_bin: pathlib.Path | None = None,
               evidence_store: pathlib.Path | None = None,
               budget_s: int = 1200,
               allow_missing_sources: bool = False) -> dict:
    if not validate_name(name):
        raise ValueError(f"unsafe workflow name: {name!r}")
    repo_dir = pathlib.Path(repo_dir)
    metadata = _read_metadata(repo_dir)
    resolved, entry_source = _resolve_entry(repo_dir, entry, metadata)
    metadata_valid = _identity_valid(metadata, name) and resolved is not None
    if metadata and metadata.get("repo_url"):
        repo_url = metadata["repo_url"]
    if repo_url is not None and not validate_repo_url(repo_url):
        raise ValueError(f"unsafe repository URL: {repo_url!r}")

    deadline = time.monotonic() + budget_s

    def command_timeout() -> int:
        left = deadline - time.monotonic()
        if left <= 1:
            return 0
        return max(1, min(300, int(left // 4)))

    if metadata_valid and command_timeout() > 0:
        checks = run_checks(repo_dir, resolved, engine_bin,
                            timeout_s=command_timeout(),
                            allow_missing_sources=allow_missing_sources)
        surface = compute_surface(repo_dir)
        # Evidence store first (upstream repos stay pristine — the pairs
        # live on the site repo's evidence branch, not in the workflows).
        live = {"state": "missing", "evidence": None}
        if evidence_store is not None:
            # The publisher lays the store out as
            # <branch>/evidence/<repo>/evidence/live/...; verify under that
            # subtree (the archive root holds the branch tree).
            live = load_live_store(evidence_store / "evidence", name, surface)
        if live["state"] != "valid":
            # Transition: fall back to legacy in-repo evidence pairs and
            # attestations until repos migrate to the store.
            live = load_live(repo_dir, surface, None)
    elif metadata_valid:
        checks = _unknown_checks()
        surface = compute_surface(repo_dir)
        live = {"state": "missing", "evidence": None}
    else:
        checks = _unknown_checks()
        surface = None
        live = {"state": "missing", "evidence": None}

    engine_version = _engine_version(engine_bin)
    engine_compat = None
    if (compat_engine_bin is not None and resolved
            and deadline - time.monotonic() > 60):
        latest = run_checks(repo_dir, resolved, compat_engine_bin,
                            timeout_s=max(1, min(300, int(
                                (deadline - time.monotonic()) // 4))),
                            allow_missing_sources=allow_missing_sources)
        engine_compat = {
            "pinned": engine_version,
            "latest_state": {"ok": "pass", "failing": "fail",
                             "unknown": "unknown"}[latest.health],
            "checked_at": _now(),
        }

    return {
        "schema_version": 1,
        "name": name,
        "repo_url": repo_url or "",
        "entry": resolved or "",
        "entry_source": entry_source,
        "head": {"sha": head_sha, "ref": head_ref,
                 "metadata_valid": metadata_valid},
        "engine": {"version": engine_version},
        "engine_compat": engine_compat,
        "checks": {
            "health": checks.health,
            "validate": check_payload(checks.validate),
            "lint": check_payload(checks.lint, errors=checks.errors,
                                  warnings=checks.warnings),
            "dry_run": check_payload(checks.dry_run),
        },
        "surface": None if surface is None else {
            "version": surface.version, "hash": surface.hash},
        "info": checks.info,
        "live": live,
    }


def _check_from_payload(payload: dict | None, default: str = "unknown") -> CheckResult:
    payload = payload or {}
    return CheckResult(payload.get("state", default), payload.get("detail", ""),
                       payload.get("data", {}), payload.get("at", ""))


def _checks_from_payload(payload: dict | None) -> Checks:
    payload = payload or {}
    lint_payload = payload.get("lint") or {}
    checks = Checks(
        _check_from_payload(payload.get("validate")),
        _check_from_payload(lint_payload),
        _check_from_payload(payload.get("dry_run")),
        None,
        int(lint_payload.get("warnings") or 0),
        int(lint_payload.get("errors") or 0),
    )
    return checks


def _surface_from(payload: dict | None) -> Surface | None:
    if not payload:
        return None
    return Surface(payload.get("version", 1), payload.get("hash", ""), ())


def _synthetic_verdict(entry: dict) -> dict:
    unknown = {"state": "unknown", "detail": "no verdict", "data": {}, "at": ""}
    return {
        "schema_version": 1,
        "name": entry["name"],
        "repo_url": entry.get("repo_url", ""),
        "entry": "",
        "entry_source": "registry",
        "head": {"sha": None, "ref": None, "metadata_valid": None},
        "engine": {},
        "engine_compat": None,
        "checks": {"health": "unknown", "validate": unknown,
                   "lint": unknown, "dry_run": unknown},
        "surface": None,
        "info": None,
        "live": {"state": "missing", "evidence": None},
    }


def _repo_ci(gh, entry: dict, verdict: dict) -> dict:
    existing = (verdict.get("checks") or {}).get("repo_ci")
    if existing:
        return existing
    sha = (verdict.get("head") or {}).get("sha")
    if gh is None or not sha:
        return {"state": "unknown"}
    try:
        data = gh.check_runs(repo_slug(entry["repo_url"]), sha) or {}
    except Exception:
        return {"state": "unknown"}
    runs = data.get("check_runs") or []
    if not runs:
        return {"state": "unknown", "sha": sha}
    url = next((run.get("html_url") for run in runs if run.get("html_url")),
               None)
    if any(run.get("status") in ("queued", "in_progress") for run in runs):
        return {"state": "pending", "url": url, "sha": sha}
    if any(run.get("conclusion") in ("failure", "timed_out", "cancelled")
           for run in runs):
        return {"state": "fail", "url": url, "sha": sha}
    if all(run.get("conclusion") == "success" for run in runs):
        return {"state": "pass", "url": url, "sha": sha}
    return {"state": "unknown", "url": url, "sha": sha}


def _dump(path: pathlib.Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def run_aggregate(registry_path, verdicts_dir, out_dir,
                  attestations_path=None, generated_at: str | None = None,
                  engine_json: dict | None = None,
                  upstream_fixtures: dict | None = None,
                  policy: str | None = None, gh=None,
                  deadline_s: int = 1200) -> dict:
    generated_at = generated_at or _now()
    started = time.monotonic()
    registry = load_registry(registry_path)
    attestations = load_attestations(attestations_path)
    policy = policy or attestations.get("policy", "shadow")
    engine = engine_json or {"version": None}
    if isinstance(engine, dict) and "engine" in engine:
        engine = engine["engine"]

    verdicts = {}
    for path in pathlib.Path(verdicts_dir).glob("*.json"):
        verdicts[path.stem] = json.loads(path.read_text())

    out = pathlib.Path(out_dir)
    entries = []
    for registry_entry in registry:
        name = registry_entry["name"]
        if not validate_name(name):
            raise ValueError(f"unsafe workflow name: {name!r}")
        if not validate_repo_url(registry_entry.get("repo_url", "")):
            raise ValueError(
                f"unsafe repository URL for {name}: "
                f"{registry_entry.get('repo_url')!r}")
        verdict = verdicts.get(name) or _synthetic_verdict(registry_entry)
        checks = _checks_from_payload(verdict.get("checks"))
        surface = _surface_from(verdict.get("surface"))
        info = verdict.get("info")
        over_budget = (time.monotonic() - started) > deadline_s
        upstream = (upstream_fixtures or {}).get(name)
        if upstream is None:
            source = registry_entry.get("source")
            if gh is not None and source and not over_budget:
                upstream = check_upstream(
                    gh, source, generated_at,
                    repo_url=registry_entry.get("repo_url"),
                    expected_license=registry_entry.get("upstream_license"),
                )
            elif over_budget:
                upstream = {"state": "error", "detail": "aggregate deadline",
                            "checked_at": generated_at}
            else:
                upstream = {"state": "untracked", "checked_at": generated_at}
        live = verdict.get("live") or {"state": "missing", "evidence": None}
        attestation = valid_attestation(attestations, name, surface)
        record = attestation or attestation_record(attestations, name, surface)
        if (live.get("state") == "missing" and attestation
                and attestation.get("legacy_live")):
            legacy = attestation["legacy_live"]
            live = {
                "state": "legacy",
                "evidence": {"date": legacy.get("date"),
                             "engine": legacy.get("engine")},
            }
        rating = derive_rating(RatingInputs(
            health=checks.health,
            registry_rating=registry_entry.get("rating", "community"),
            origin=registry_entry.get("origin", ""),
            maintainer=(record or {}).get("maintainer"),
            review=(record or {}).get("review"),
            attested_surface_ok=attestation is not None,
            live_valid=live.get("state") == "valid",
        ))
        merged_engine = {**engine, **{
            key: value for key, value in (verdict.get("engine") or {}).items()
            if value is not None}}
        entry_status = build_entry_status(
            name=name,
            repo_url=registry_entry.get("repo_url", ""),
            entry=verdict.get("entry", ""),
            entry_source=verdict.get("entry_source", "registry"),
            head=verdict.get("head") or {},
            engine=merged_engine,
            checks=checks,
            surface=surface,
            info=info,
            upstream=upstream,
            live=live,
            rating=rating,
            registry_rating=registry_entry.get("rating", "community"),
            repo_ci=_repo_ci(None if over_budget else gh, registry_entry,
                             verdict),
            engine_compat=verdict.get("engine_compat"),
            checked_at=generated_at,
        )
        entries.append(entry_status)
        _dump(out / "status" / f"{name}.json", entry_status)
        _dump(out / "badges" / f"{name}-rating.json",
              rating_badge(entry_status, policy=policy))
        _dump(out / "badges" / f"{name}-live.json", live_badge(entry_status))
        _dump(out / "badges" / f"{name}-upstream.json",
              upstream_badge(entry_status))

    fleet = build_fleet(entries, generated_at=generated_at, engine=engine)
    _dump(out / "fleet.json", fleet)
    return fleet


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fleet_status")
    sub = parser.add_subparsers(dest="command", required=True)

    verify = sub.add_parser("verify")
    verify.add_argument("--name", required=True)
    verify.add_argument("--repo-dir", required=True)
    verify.add_argument("--engine-bin", required=True)
    verify.add_argument("--head-sha", required=True)
    verify.add_argument("--head-ref", default="main")
    verify.add_argument("--entry")
    verify.add_argument("--repo-url")
    verify.add_argument("--compat-engine-bin")
    verify.add_argument("--data-gated", action="store_true",
                        help="accept dry-run blockers that are ALL missing-source "
                             "findings (registry quickstart 'oxo-flow dry-run ...')")
    verify.add_argument("--out", required=True)

    aggregate = sub.add_parser("aggregate")
    aggregate.add_argument("--registry", required=True)
    aggregate.add_argument("--verdicts", required=True)
    aggregate.add_argument("--out", required=True)
    aggregate.add_argument("--attestations")
    aggregate.add_argument("--generated-at")
    aggregate.add_argument("--engine-json")
    aggregate.add_argument("--upstream-fixtures")
    aggregate.add_argument("--policy", choices=("shadow", "active"))
    aggregate.add_argument("--token")

    publish = sub.add_parser("publish")
    publish.add_argument("--status-dir", required=True)
    publish.add_argument("--branch", default="status")
    publish.add_argument("--message", required=True)
    publish.add_argument("--token")

    digest = sub.add_parser("digest")
    digest.add_argument("--fleet", required=True)
    digest.add_argument("--repo", required=True)
    digest.add_argument("--previous")
    digest.add_argument("--dry-run", action="store_true")
    digest.add_argument("--token")

    seed = sub.add_parser("seed-attestations")
    seed.add_argument("--registry", required=True)
    seed.add_argument("--download-root", required=True)
    seed.add_argument("--out", required=True)
    seed.add_argument("--verify-head", action="store_true")
    seed.add_argument("--reviewed-at")
    seed.add_argument("--policy", choices=("shadow", "active"))

    refresh = sub.add_parser("refresh-attestations")
    refresh.add_argument("--attestations", required=True)
    refresh.add_argument("--fleet", required=True,
                         help="fleet snapshot (for example status-out/fleet.json)")
    refresh.add_argument("--names", default="",
                         help="comma-separated names; empty = every entry")
    refresh.add_argument("--reviewed-at", required=True)
    refresh.add_argument("--out", required=True)

    surface = sub.add_parser("surface")
    surface.add_argument("--repo-dir", required=True)
    surface.add_argument("--out")

    plan = sub.add_parser("plan")
    plan.add_argument("--registry", required=True)
    plan.add_argument("--out", required=True)
    plan.add_argument("--names", default="")
    plan.add_argument("--engine-dir", default="engine")
    plan.add_argument("--engine-bin")
    plan.add_argument("--compat", default="data/engine-compat.json")

    args = parser.parse_args(argv)
    if args.command == "digest":
        fleet = json.loads(pathlib.Path(args.fleet).read_text())
        previous = (json.loads(pathlib.Path(args.previous).read_text())
                    if args.previous and pathlib.Path(args.previous).is_file()
                    else None)
        body = digest_markdown(fleet)
        moved = transitions(previous, fleet) if previous else []
        if args.dry_run:
            print(body)
            print("\n".join(moved))
            return 0
        token = (args.token or os.environ.get("GITHUB_TOKEN")
                 or os.environ.get("FLEET_TOKEN"))
        number = upsert_issue(GitHub(token), args.repo, "upstream-digest",
                              "Upstream drift digest", body, moved)
        print(f"updated upstream digest issue #{number}")
        return 0
    if args.command == "surface":
        surface = compute_surface(pathlib.Path(args.repo_dir))
        data = {"version": surface.version, "hash": surface.hash,
                "files": list(surface.files)}
        if args.out:
            _dump(pathlib.Path(args.out), data)
            print(f"wrote surface to {args.out}")
        else:
            print(json.dumps(data, indent=2))
        return 0
    if args.command == "seed-attestations":
        out_path = pathlib.Path(args.out)
        policy = args.policy
        if policy is None:
            policy = "shadow"
            if out_path.is_file():
                try:
                    policy = json.loads(out_path.read_text()).get(
                        "policy", "shadow")
                except json.JSONDecodeError:
                    pass
        data = seed_attestations(
            load_registry(args.registry), pathlib.Path(args.download_root),
            out_path, verify_head=args.verify_head,
            reviewed_at=args.reviewed_at, policy=policy,
        )
        print(f"seeded {len(data['entries'])} attestations into {args.out} "
              f"(policy {policy})")
        return 0
    if args.command == "refresh-attestations":
        path = pathlib.Path(args.attestations)
        data = load_attestations(path)
        fleet = json.loads(pathlib.Path(args.fleet).read_text())
        names = [name for name in args.names.split(",") if name]
        refreshed, names_updated = refresh_attestations(
            data, fleet, names=names or None, reviewed_at=args.reviewed_at)
        _dump(pathlib.Path(args.out), refreshed)
        print(f"refreshed {len(names_updated)} attestations into {args.out}")
        for name in names_updated:
            print(f"  {name}")
        return 0
    if args.command == "plan":
        registry = load_registry(args.registry)
        selected = [name for name in args.names.split(",") if name]
        compat = _read_compat(args.compat)
        engine_dir = pathlib.Path(args.engine_dir)
        pinned_bins: dict[str, str] = {}
        if args.engine_bin:
            binary = pathlib.Path(args.engine_bin)
            latest = _engine_version(binary)
            engine_payload = {"version": latest, "asset_sha256": None}
        else:
            gh = GitHub(os.environ.get("FLEET_TOKEN"))
            release = engine_mod.resolve(gh, None)
            latest = release["version"]
            binary, _ = _ensure_engine(gh, latest, engine_dir)
            for entry in registry:
                pin = (compat.get(entry["name"]) or {}).get("engine")
                if pin and pin not in pinned_bins:
                    pinned_bins[pin] = str(_ensure_engine(gh, pin, engine_dir)[0])
            engine_payload = {"version": latest,
                              "asset_sha256": release.get("sha256")}
        result = build_plan(registry, names=selected, engine_bin=str(binary),
                            engine_dir=str(engine_dir), compat=compat,
                            latest=latest, pinned_bins=pinned_bins)
        result["engine"] = engine_payload
        _dump(pathlib.Path(args.out), result)
        print(f"planned {len(result['matrix']['include'])} entries")
        return 0
    if args.command == "verify":
        with _fetch_evidence_store() as evidence_store:
            verdict = run_verify(
                args.name, pathlib.Path(args.repo_dir),
                pathlib.Path(args.engine_bin), args.head_sha,
                entry=args.entry, head_ref=args.head_ref,
                repo_url=args.repo_url,
                compat_engine_bin=(pathlib.Path(args.compat_engine_bin)
                                   if args.compat_engine_bin else None),
                evidence_store=evidence_store,
                allow_missing_sources=args.data_gated,
            )
        _dump(pathlib.Path(args.out), verdict)
        print(f"verified {args.name}: health={verdict['checks']['health']}")
        return 0
    if args.command == "aggregate":
        engine_json = (json.loads(pathlib.Path(args.engine_json).read_text())
                       if args.engine_json else None)
        fixtures = (json.loads(pathlib.Path(args.upstream_fixtures).read_text())
                    if args.upstream_fixtures else None)
        token = args.token or os.environ.get("FLEET_TOKEN")
        gh = GitHub(token) if (token and not fixtures) else None
        fleet = run_aggregate(
            args.registry, args.verdicts, args.out,
            attestations_path=args.attestations,
            generated_at=args.generated_at,
            engine_json=engine_json,
            upstream_fixtures=fixtures,
            policy=args.policy,
            gh=gh,
        )
        print(f"aggregated {len(fleet['entries'])} entries into {args.out}")
        return 0
    publish_status_tree(pathlib.Path(args.status_dir), args.branch,
                        args.message, token=args.token)
    print(f"published {args.status_dir} -> {args.branch}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
