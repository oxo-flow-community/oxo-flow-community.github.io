from __future__ import annotations

from scripts.fleet.badges import live_badge, rating_badge, upstream_badge


def test_failing_rating_badge_is_red():
    badge = rating_badge({"rating": {"derived": "verified", "registry": "verified"},
                          "health": "failing", "checked_at": "2026-12-11T05:00:00Z",
                          "checks": {"validate": {"state": "fail",
                                                  "detail": "bad rule"}}})
    assert badge["color"] == "red"
    assert badge["message"].startswith("✘")


def test_live_badge_legacy_and_stale_are_not_blue():
    legacy = live_badge({"live": {"state": "legacy",
                                  "evidence": {"date": "2026-08-27"}}})
    stale = live_badge({"live": {"state": "stale",
                                 "evidence": {"date": "2026-08-27"}}})
    assert legacy["message"].startswith("legacy")
    assert stale["color"] == "lightgrey"
    assert stale["message"].startswith("stale")


def test_upstream_badge_mapping():
    assert upstream_badge({"upstream": {"state": "behind",
                                       "latest_tag": "3.28.1"}})["color"] == "yellow"
    assert upstream_badge({"upstream": {"state": "current"}})["color"] == "brightgreen"
    assert upstream_badge({"upstream": {"state": "untracked"}})["message"] == "untracked"
    ahead = upstream_badge({"upstream": {"state": "ahead", "pinned_tag": "3.29.0"}})
    assert ahead["message"].startswith("3.29.0")


def test_shadow_uses_registry_and_active_uses_derived():
    entry = {"rating": {"registry": "verified", "derived": "community"},
             "health": "ok", "checked_at": "2026-12-11T05:00:00Z"}
    assert "verified" in rating_badge(entry, policy="shadow")["message"]
    assert "community" in rating_badge(entry, policy="active")["message"]
