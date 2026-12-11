"""shields.io endpoint payloads. Every message carries a date or an explicit state."""
from __future__ import annotations

RATING_META = {
    "live-verified": ("✔ live-tested", "brightgreen"),
    "verified": ("★ verified", "green"),
    "dry-run-verified": ("◆ dry-run", "blue"),
    "community": ("☆ community", "lightgrey"),
}
CHECK_KEYS = ("validate", "lint", "dry_run")
UPSTREAM_META = {
    "current": ("current", "brightgreen"),
    "untracked": ("untracked", "lightgrey"),
    "error": ("error", "lightgrey"),
}


def badge_json(label: str, message: str, color: str) -> dict:
    return {
        "schemaVersion": 1,
        "label": label,
        "message": message,
        "color": color,
    }


def _date(entry: dict) -> str:
    return str(entry.get("checked_at") or "")[:10]


def rating_badge(entry: dict, policy: str = "shadow") -> dict:
    if entry.get("health") == "failing":
        checks = entry.get("checks") or {}
        detail = "check failed"
        for key in CHECK_KEYS:
            check = checks.get(key) or {}
            if check.get("state") == "fail":
                detail = check.get("detail") or f"{key} failed"
                break
        return badge_json("oxo-flow", f"✘ {detail}", "red")
    if entry.get("health") == "unknown":
        return badge_json("oxo-flow", "? check pending", "lightgrey")

    rating = entry.get("rating") or {}
    effective = rating.get("derived" if policy == "active" else "registry", "community")
    prefix, color = RATING_META.get(effective, RATING_META["community"])
    date = _date(entry)
    message = f"{prefix} · {date}" if date and effective != "community" else prefix
    return badge_json("oxo-flow", message, color)


def live_badge(entry: dict) -> dict:
    live = entry.get("live") or {}
    state = live.get("state")
    evidence = live.get("evidence") or {}
    date = str(evidence.get("date") or "")
    if state == "valid":
        return badge_json("live", date or "valid", "blue")
    if state == "stale":
        return badge_json("live", f"stale {date}".strip(), "lightgrey")
    if state == "legacy":
        return badge_json("live", f"legacy {date}".strip(), "lightgrey")
    return badge_json("live", "—", "lightgrey")


def upstream_badge(entry: dict) -> dict:
    upstream = entry.get("upstream") or {}
    state = upstream.get("state")
    if state == "behind":
        latest = upstream.get("latest_tag") or "behind"
        return badge_json("upstream", f"{latest} ↑", "yellow")
    if state == "ahead":
        pinned = upstream.get("pinned_tag") or "ahead"
        return badge_json("upstream", f"{pinned} (ahead)", "lightgrey")
    message, color = UPSTREAM_META.get(state, UPSTREAM_META["error"])
    return badge_json("upstream", message, color)
