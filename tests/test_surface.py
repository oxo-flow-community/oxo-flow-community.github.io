from __future__ import annotations

import pathlib

import pytest

from scripts.fleet.surface import compute_surface
from tests.helpers import make_mini_repo


def test_surface_ignores_readme_metadata_comments_and_blank_lines(tmp_path):
    repo = make_mini_repo(tmp_path)
    before = compute_surface(repo)
    (repo / "README.md").write_text("changed\n")
    (repo / "metadata.json").write_text('{"title": "changed"}')
    main = repo / "main.oxoflow"
    main.write_text(main.read_text() + "\n# a new comment\n\n\n")
    assert compute_surface(repo) == before


def test_surface_changes_on_rule_command_edit(tmp_path):
    repo = make_mini_repo(tmp_path)
    before = compute_surface(repo)
    main = repo / "main.oxoflow"
    main.write_text(main.read_text().replace("bwa mem -t", "bwa mem -K 100 -t"))
    assert compute_surface(repo) != before


def test_surface_changes_on_config_default_edit(tmp_path):
    repo = make_mini_repo(tmp_path)
    before = compute_surface(repo)
    main = repo / "main.oxoflow"
    main.write_text(main.read_text().replace("threads = 2", "threads = 4"))
    assert compute_surface(repo) != before


def test_surface_changes_on_env_pin_edit(tmp_path):
    repo = make_mini_repo(tmp_path)
    before = compute_surface(repo)
    env = repo / "envs" / "conda.yaml"
    env.write_text(env.read_text().replace("samtools=1.20", "samtools=1.21"))
    assert compute_surface(repo) != before


def test_surface_ignores_test_and_assets(tmp_path):
    repo = make_mini_repo(tmp_path)
    before = compute_surface(repo)
    (repo / "test" / "fixtures" / "reads.fq").write_text("changed")
    (repo / "assets" / "ref.fa").write_text("changed")
    assert compute_surface(repo) == before


def test_surface_is_stable_across_runs(tmp_path):
    repo = make_mini_repo(tmp_path)
    assert compute_surface(repo).hash == compute_surface(repo).hash
    assert compute_surface(repo).hash.startswith("sha256:")


def test_surface_ignores_formatting_only_changes(tmp_path):
    repo = make_mini_repo(tmp_path)
    before = compute_surface(repo)
    main = repo / "main.oxoflow"
    main.write_text(main.read_text().replace("threads = 2", "threads=2")
                    .replace("[[rules]]", "  [[rules]]"))
    assert compute_surface(repo) == before


def test_surface_ignores_envs_documentation(tmp_path):
    repo = make_mini_repo(tmp_path)
    before = compute_surface(repo)
    (repo / "envs" / "README-envs.txt").write_text("docs")
    (repo / "envs" / "notes.md").write_text("docs")
    assert compute_surface(repo) == before


def test_real_staging_repos_hash_without_error():
    root = pathlib.Path("../staging")
    if not root.is_dir():
        pytest.skip("staging clones not present (CI)")
    repos = [p for p in root.iterdir() if p.is_dir()]
    if not repos:
        pytest.skip("staging clones not present (CI)")
    for repo in repos:
        surface = compute_surface(repo)
        assert surface.files, repo
        assert surface.hash.startswith("sha256:")
