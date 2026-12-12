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


def test_cli_writes_readme(tmp_path, capsys):
    from scripts.badge_row import main
    readme = tmp_path / "README.md"
    readme.write_text("# t\n\n> ★ Verified · port\n\nBody\n")
    assert main(["--repo-dir", str(tmp_path), "--name", "oxo-flow-x",
                 "--strip-static-rating", "--write"]) == 0
    text = readme.read_text()
    assert "<!-- oxo-flow-badges:start -->" in text
    assert "> port" in text
    assert "updated" in capsys.readouterr().out


def test_cli_prints_without_write(tmp_path, capsys):
    from scripts.badge_row import main
    readme = tmp_path / "README.md"
    readme.write_text("# t\n\nBody\n")
    assert main(["--repo-dir", str(tmp_path), "--name", "oxo-flow-x"]) == 0
    assert "<!-- oxo-flow-badges:start -->" in capsys.readouterr().out
    assert "<!-- oxo-flow-badges:start -->" not in readme.read_text()


def test_h1_inside_fenced_code_is_ignored():
    text = "```markdown\n# not the title\n```\n\n# real title\n\nBody\n"
    out = update_readme(text, render_block("oxo-flow-x"))
    assert "```markdown\n# not the title\n```" in out
    assert out.index("<!-- oxo-flow-badges:start -->") > out.index("# real title")


def test_missing_h1_inserts_at_top():
    out = update_readme("Body only\n", render_block("oxo-flow-x"))
    assert out.startswith("<!-- oxo-flow-badges:start -->")


def test_malformed_markers_raise():
    import pytest
    for text in ("# t\n\n<!-- oxo-flow-badges:start -->\nBody\n",
                 "# t\n\n<!-- oxo-flow-badges:end -->\nBody\n",
                 "# t\n\n<!-- oxo-flow-badges:end -->\n<!-- oxo-flow-badges:start -->\n"):
        with pytest.raises(ValueError):
            update_readme(text, render_block("oxo-flow-x"))


def test_strip_static_rating_keeps_indent():
    from scripts.badge_row import strip_static_rating
    assert strip_static_rating("  > ★ Verified · port\n") == "  > port\n"


def test_render_block_without_upstream():
    block = render_block("oxo-flow-x", upstream=False)
    assert "-rating.json" in block and "-live.json" in block
    assert "-upstream.json" not in block
