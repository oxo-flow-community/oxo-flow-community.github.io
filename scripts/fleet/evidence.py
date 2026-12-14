"""Surface-bound live evidence: validation and construction."""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil

from scripts.fleet.surface import Surface


def _hash_hex(surface: Surface) -> str:
    return surface.hash.split(":", 1)[-1]


def evidence_relpath(surface: Surface) -> pathlib.Path:
    return pathlib.Path("evidence/live") / f"{surface.version}-{_hash_hex(surface)}.json"


def _read(path: pathlib.Path) -> dict | None:
    try:
        value = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _verified(data: dict, repo_dir: pathlib.Path, surface: Surface) -> bool:
    if data.get("surface_version") != surface.version:
        return False
    if data.get("surface_hash") != surface.hash:
        return False
    if data.get("exit") != 0:
        return False
    if not data.get("engine") or not data.get("date"):
        return False
    report_path = data.get("report_path")
    if not report_path:
        return False
    report = repo_dir / report_path
    if not report.is_file():
        return False
    return hashlib.sha256(report.read_bytes()).hexdigest() == data.get(
        "report_sha256")


def load_live_store(store_dir: pathlib.Path, repo: str,
                    surface: Surface) -> dict:
    """Verify a fleet-store evidence pair for one repo.

    The store mirrors the in-repo evidence/live layout under
    <store_dir>/<repo>/ — the pair and its report copy are self-contained
    (surface fields match, exit 0, the report copy's sha256 matches), so
    verification never needs the workflow repo tree. Keeps upstream repos
    pristine: evidence lives in fleet infrastructure, not in the repos.
    """
    repo_dir = pathlib.Path(store_dir) / repo
    live_dir = repo_dir / "evidence" / "live"
    files = sorted(path for path in live_dir.glob("*.json")
                   if not path.name.endswith(".report.json"))
    stale: list[dict] = []
    for file in files:
        data = _read(file)
        if not data:
            continue
        report = file.with_name(file.stem + ".report.json")
        ok = (data.get("schema_version") == 1
              and data.get("surface_version") == surface.version
              and data.get("surface_hash") == surface.hash
              and data.get("exit") == 0
              and bool(data.get("engine")) and bool(data.get("date"))
              and report.is_file()
              and hashlib.sha256(report.read_bytes()).hexdigest()
              == data.get("report_sha256"))
        if ok:
            return {"state": "valid", "evidence": _summary(data)}
        stale.append(data)
    if stale:
        latest = max(stale, key=lambda item: str(item.get("date") or ""),
                     default=None)
        return {"state": "stale",
                "evidence": _summary(latest) if latest else None}
    return {"state": "missing", "evidence": None}


def store_has_current(store_root: pathlib.Path, repo: str, surface: Surface,
                      commit: str, engine: str) -> bool:
    """True when the fleet store already holds a current pair for `repo`.

    Mirrors every acceptance criterion of load_live_store (schema, surface
    version/hash, exit 0, non-empty engine and date, report copy hash), and
    additionally requires the pair to be bound to the bench clone's
    checked-out commit and the host's current engine version.
    """
    if not commit or not engine:
        return False
    repo_root = pathlib.Path(store_root)
    live_dir = repo_root / "evidence" / repo / "evidence" / "live"
    evidence_path = live_dir / evidence_relpath(surface).name
    data = _read(evidence_path)
    if not data:
        return False
    if data.get("schema_version") != 1:
        return False
    if data.get("surface_version") != surface.version:
        return False
    if data.get("surface_hash") != surface.hash:
        return False
    if data.get("exit") != 0:
        return False
    if not data.get("engine") or not data.get("date"):
        return False
    if data.get("commit") != commit or data.get("engine") != engine:
        return False
    report = live_dir / (evidence_path.stem + ".report.json")
    if not report.is_file():
        return False
    return (hashlib.sha256(report.read_bytes()).hexdigest()
            == data.get("report_sha256"))


def _summary(data: dict) -> dict:
    return {key: data.get(key) for key in
            ("date", "engine", "commit", "surface_hash", "operator",
             "report_path", "report_sha256")}


def load_live(repo_dir: pathlib.Path, surface: Surface,
              attestation: dict | None) -> dict:
    repo_dir = pathlib.Path(repo_dir)
    live_dir = repo_dir / "evidence" / "live"
    files = sorted(
        path for path in live_dir.glob("*.json")
        if not path.name.endswith(".report.json")
    ) if live_dir.is_dir() else []
    stale = []
    for file in files:
        data = _read(file)
        if not data:
            continue
        if (data.get("schema_version") == 1
                and data.get("surface_version") == surface.version
                and data.get("surface_hash") == surface.hash
                and _verified(data, repo_dir, surface)):
            return {"state": "valid", "evidence": _summary(data)}
        stale.append(data)
    if files:
        latest = max(stale, key=lambda item: str(item.get("date") or ""),
                     default=None)
        return {"state": "stale",
                "evidence": _summary(latest) if latest else None}
    if (attestation and attestation.get("legacy_live")
            and attestation.get("surface_hash") == surface.hash):
        return {"state": "legacy", "evidence": attestation["legacy_live"]}
    return {"state": "missing", "evidence": None}


def build_evidence(*, repo_dir: pathlib.Path, surface: Surface, commit: str,
                   engine: str, date: str, fixture: str,
                   report_path: pathlib.Path, operator: str):
    repo_dir = pathlib.Path(repo_dir)
    report = pathlib.Path(report_path)
    if not report.is_absolute():
        report = repo_dir / report
    if not report.is_file():
        raise FileNotFoundError(report)
    dest = (repo_dir / "evidence" / "live"
            / f"{surface.version}-{_hash_hex(surface)}.report.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(report, dest)
    data = {
        "schema_version": 1,
        "surface_version": surface.version,
        "surface_hash": surface.hash,
        "commit": commit,
        "engine": engine,
        "date": date,
        "fixture": fixture,
        "exit": 0,
        "report_path": dest.relative_to(repo_dir).as_posix(),
        "report_sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
        "operator": operator,
    }
    evidence_path = repo_dir / evidence_relpath(surface)
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_path.write_text(json.dumps(data, indent=2) + "\n")
    return data, dest
