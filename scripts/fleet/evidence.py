"""Surface-bound live evidence: validation and construction."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import shutil

from scripts.fleet.surface import Surface

_FAILURE_VALUE_RE = re.compile(
    r"\b(?:fail(?:ed|ures?)?|errors?|cancelled|canceled)\b", re.IGNORECASE)
_NEGATED_FAILURE_RE = re.compile(
    r"\b(?:no|zero|without)\s+(?:failures?|failed|errors?)\b", re.IGNORECASE)
_ZERO_FAILED_RE = re.compile(
    r"^\s*0\s+(?:tasks?\s+)?failed"
    r"(?:\s*,\s*\d+\s+(?:tasks?\s+)?succeeded)?\s*$", re.IGNORECASE)
_FAILURE_COUNT_RE = re.compile(
    r"\b[1-9]\d*\s+(?:tasks?\s+)?failed\b", re.IGNORECASE)
_FAILURE_DIAG_RE = re.compile(
    r"\bfailed\b|\b[1-9]\d*\s+failures?\b", re.IGNORECASE)


def _parse_report_text(text: str) -> tuple[dict | None, str | None]:
    try:
        payload = json.loads(text)
    except (json.JSONDecodeError, ValueError) as exc:
        return None, f"report is not valid JSON: {exc}"
    if not isinstance(payload, dict):
        return None, "report is not a JSON object"
    return payload, None


def _report_payload(report: dict | pathlib.Path | str
                    ) -> tuple[dict | None, str | None]:
    """Load a report object, path, or raw JSON text; fail closed."""
    if isinstance(report, dict):
        return report, None
    if isinstance(report, pathlib.Path):
        try:
            text = report.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            return None, f"report is unreadable: {exc}"
        return _parse_report_text(text)
    if isinstance(report, str):
        stripped = report.lstrip()
        if stripped.startswith(("{", "[")):
            return _parse_report_text(report)
        try:
            text = pathlib.Path(report).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            return None, f"report is unreadable: {exc}"
        return _parse_report_text(text)
    return None, "report is not a JSON object"


def _section_matches(section: dict, title: str, ident: str) -> bool:
    if str(section.get("title") or "").strip().lower() == title:
        return True
    return str(section.get("id") or "").strip().lower() == ident


def _norm_key(value: object) -> str:
    text = str(value or "").strip().lower().replace("_", " ").replace("-", " ")
    return re.sub(r"\s+", " ", text)


def _header_index(headers: list, names: set[str]) -> int | None:
    for index, header in enumerate(headers):
        if _norm_key(header) in names:
            return index
    return None


def _row_cell(row: object, headers: list, index: int) -> object:
    if isinstance(row, dict):
        header = headers[index] if index < len(headers) else None
        if header in row:
            return row[header]
        wanted = _norm_key(header)
        for key, value in row.items():
            if _norm_key(key) == wanted:
                return value
        return None
    if isinstance(row, (list, tuple)) and index < len(row):
        return row[index]
    return None


def _row_label(row: object, headers: list, row_no: int) -> str:
    rule_idx = _header_index(headers, {"rule", "task", "name"})
    if rule_idx is None:
        rule_idx = 0
    value = _row_cell(row, headers, rule_idx)
    return str(value) if value not in (None, "") else f"row {row_no}"


def _execution_problems(section: dict) -> list[str]:
    content = section.get("content")
    if not isinstance(content, dict):
        return ["Execution Status section has no table content"]
    headers = content.get("headers")
    rows = content.get("rows")
    if not isinstance(headers, list) or not isinstance(rows, list):
        return ["Execution Status table is malformed (headers/rows missing)"]
    status_idx = _header_index(headers, {"status"})
    exit_idx = _header_index(headers, {"exit code", "exit"})
    problems: list[str] = []
    if status_idx is None:
        problems.append("Execution Status table has no Status column")
    if exit_idx is None:
        problems.append("Execution Status table has no Exit Code column")
    if problems:
        return problems
    for row_no, row in enumerate(rows, 1):
        if not isinstance(row, (list, tuple, dict)):
            problems.append(f"Execution Status row {row_no} is malformed")
            continue
        status = _row_cell(row, headers, status_idx)
        exit_code = _row_cell(row, headers, exit_idx)
        label = _row_label(row, headers, row_no)
        status_text = "" if status is None else str(status).strip()
        status_norm = status_text.lower()
        if not status_norm:
            problems.append(f"Execution Status row {label!r} has no status")
            continue
        if status_norm.startswith("skipped"):
            continue
        if status_norm != "success":
            problems.append(
                f"Execution Status row {label!r} has non-success status "
                f"{status_text!r}")
            continue
        exit_text = "" if exit_code is None else str(exit_code).strip()
        if exit_text != "0":
            problems.append(
                f"Execution Status row {label!r} has nonzero exit code "
                f"{exit_text or '<missing>'!r}")
    return problems


def _dashboard_problems(section: dict) -> list[str]:
    content = section.get("content")
    if content is None:
        return []
    if not isinstance(content, dict):
        return ["Dashboard section is malformed"]
    items = content.get("items")
    if items is None:
        return []
    if not isinstance(items, list):
        return ["Dashboard items are malformed"]
    problems: list[str] = []
    for item in items:
        if not isinstance(item, dict):
            problems.append("Dashboard item is not an object")
            continue
        label = str(item.get("label") or "").strip()
        if label.lower() != "pipeline status":
            continue
        value = str(item.get("value") if item.get("value") is not None else "")
        if (_FAILURE_VALUE_RE.search(value)
                and not _NEGATED_FAILURE_RE.search(value)
                and not _ZERO_FAILED_RE.match(value)):
            problems.append(
                f"Dashboard Pipeline Status reports failure: {value!r}")
        description = str(item.get("description") or "")
        if _FAILURE_COUNT_RE.search(description):
            problems.append(
                "Dashboard Pipeline Status description reports failure: "
                f"{description!r}")
        status = str(item.get("status") or "").strip().lower()
        if status in {"warn", "warning", "error", "failed", "fail",
                      "cancelled", "canceled"}:
            problems.append(
                f"Dashboard Pipeline Status has failure status {status!r}")
    return problems


def _collect_texts(value: object, out: list[str]) -> None:
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for item in value.values():
            _collect_texts(item, out)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _collect_texts(item, out)


def _failure_diagnosis_problems(section: dict) -> list[str]:
    problems: list[str] = []
    subsections = section.get("subsections")
    if isinstance(subsections, list):
        if subsections:
            problems.append(
                f"Failure Diagnosis has {len(subsections)} subsection(s)")
    elif subsections is not None:
        problems.append("Failure Diagnosis subsections are malformed")
    texts: list[str] = []
    _collect_texts(section.get("content"), texts)
    for text in texts:
        if _FAILURE_DIAG_RE.search(text):
            problems.append(
                f"Failure Diagnosis reports failure: {text.strip()[:160]!r}")
            break
    return problems


def report_problems(report: dict | pathlib.Path | str) -> list[str]:
    """Return every reason a live-run report is not failure-free.

    A live verdict requires a clean report: Execution Status may contain
    only `success` rows with exit 0 and `skipped (when false)` rows with
    exit `-`; the Dashboard Pipeline Status must not report failures; a
    Failure Diagnosis section must be absent or empty; top-level
    `failed_rules` must be empty. Malformed or unparseable JSON fails closed.
    """
    payload, error = _report_payload(report)
    if error:
        return [error]
    assert payload is not None
    problems: list[str] = []
    failed_rules = payload.get("failed_rules")
    if failed_rules not in (None, [], {}, ""):
        problems.append(
            f"top-level failed_rules is non-empty: {str(failed_rules)[:200]}")
    sections = payload.get("sections")
    if not isinstance(sections, list):
        problems.append("report has no sections list")
        return problems
    execution_sections = 0
    for index, section in enumerate(sections):
        if not isinstance(section, dict):
            problems.append(f"section {index} is not an object")
            continue
        if _section_matches(section, "execution status", "execution-status"):
            execution_sections += 1
            problems.extend(_execution_problems(section))
        if _section_matches(section, "dashboard", "dashboard"):
            problems.extend(_dashboard_problems(section))
        if _section_matches(section, "failure diagnosis",
                            "failure-diagnosis"):
            problems.extend(_failure_diagnosis_problems(section))
    if execution_sections == 0:
        problems.append("report has no Execution Status section")
    return problems


def report_is_clean(report: dict | pathlib.Path | str) -> bool:
    return not report_problems(report)


def report_skipped(report: dict | pathlib.Path | str) -> dict:
    """Skipped Execution Status rows from a report (visibility metadata).

    Returns {"count": row count, "rules": unique rule labels capped at 20}.
    Malformed or unparseable reports yield count 0 rather than crashing;
    report_problems() remains the fail-closed validator.
    """
    payload, error = _report_payload(report)
    if error or not isinstance(payload, dict):
        return {"count": 0, "rules": []}
    labels: list[str] = []
    sections = payload.get("sections")
    if not isinstance(sections, list):
        return {"count": 0, "rules": []}
    for section in sections:
        if (not isinstance(section, dict)
                or not _section_matches(section, "execution status",
                                        "execution-status")):
            continue
        content = section.get("content")
        if not isinstance(content, dict):
            continue
        headers = content.get("headers")
        rows = content.get("rows")
        if not isinstance(headers, list) or not isinstance(rows, list):
            continue
        status_idx = _header_index(headers, {"status"})
        if status_idx is None:
            continue
        for row_no, row in enumerate(rows, 1):
            if not isinstance(row, (list, tuple, dict)):
                continue
            status = _row_cell(row, headers, status_idx)
            status_text = "" if status is None else str(status).strip()
            if status_text.lower().startswith("skipped"):
                labels.append(_row_label(row, headers, row_no))
    unique: list[str] = []
    for label in labels:
        if label not in unique:
            unique.append(label)
    return {"count": len(labels), "rules": unique[:20]}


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
    if hashlib.sha256(report.read_bytes()).hexdigest() != data.get(
            "report_sha256"):
        return False
    return report_is_clean(report)


def load_live_store(store_dir: pathlib.Path, repo: str,
                    surface: Surface) -> dict:
    """Verify a fleet-store evidence pair for one repo.

    The store mirrors the in-repo evidence/live layout under
    <store_dir>/<repo>/ — the pair and its report copy are self-contained
    (surface fields match, exit 0, the report copy's sha256 matches and the
    report is failure-free), so verification never needs the workflow repo
    tree. Keeps upstream repos pristine: evidence lives in fleet
    infrastructure, not in the repos.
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
              == data.get("report_sha256")
              and report_is_clean(report))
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
    version/hash, exit 0, non-empty engine and date, report copy hash and
    failure-free report content), and additionally requires the pair to be
    bound to the bench clone's checked-out commit and the host's current
    engine version.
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
    if (hashlib.sha256(report.read_bytes()).hexdigest()
            != data.get("report_sha256")):
        return False
    return report_is_clean(report)


def _summary(data: dict) -> dict:
    summary = {key: data.get(key) for key in
               ("date", "engine", "commit", "surface_hash", "operator",
                "report_path", "report_sha256")}
    # Additive: older evidence pairs predate skip metadata; omit the keys
    # rather than emitting nulls so legacy summaries keep their shape.
    for key in ("skipped", "skipped_rules"):
        if key in data:
            summary[key] = data[key]
    return summary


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
    problems = report_problems(report)
    if problems:
        raise ValueError("evidence report is not failure-free: "
                         + "; ".join(problems))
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
    # Additive visibility metadata: skipped rows are already allowed by
    # report_problems; existing pairs without these keys stay valid and
    # store_has_current does not require them, so no re-publish is needed.
    skipped = report_skipped(dest)
    if skipped["count"]:
        data["skipped"] = skipped["count"]
        data["skipped_rules"] = skipped["rules"]
    evidence_path = repo_dir / evidence_relpath(surface)
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_path.write_text(json.dumps(data, indent=2) + "\n")
    return data, dest
