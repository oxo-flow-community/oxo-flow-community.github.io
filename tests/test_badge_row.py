from __future__ import annotations

from scripts.badge_row import render_block, update_readme


def test_insert_after_h1_when_markers_absent():
    text = "# oxo-flow-x\n\nBody\n"
    out = update_readme(text, render_block("oxo-flow-x"))
    assert out.startswith("# oxo-flow-x\n\n<!-- oxo-flow-badges:start -->")
    assert "Body" in out


def test_update_is_idempotent():
    once = update_readme("# t\n\nBody\n", render_block("oxo-flow-x"))
    assert update_readme(once, render_block("oxo-flow-x")) == once


def test_replaces_existing_block():
    old = ("# t\n\n<!-- oxo-flow-badges:start -->\nold\n"
           "<!-- oxo-flow-badges:end -->\n\nBody\n")
    out = update_readme(old, render_block("oxo-flow-x"))
    assert "old" not in out
    assert "Body" in out


def test_strip_static_rating_prefix():
    from scripts.badge_row import strip_static_rating
    assert strip_static_rating("> ★ Verified · ⇄ Official port\n") == "> ⇄ Official port\n"
    assert strip_static_rating("> ☆ Community · Listed\n") == "> Listed\n"
    assert strip_static_rating("> No rating here\n") == "> No rating here\n"
    assert "badges above" in strip_static_rating("> ★ Verified · ✦ Original — live-tested end-to-end\n")
