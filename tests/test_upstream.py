from __future__ import annotations

import pytest

from scripts.fleet.upstream import (check_upstream, digest_markdown, transitions,
                                    upsert_issue, upstream_state)


@pytest.mark.parametrize("pinned,latest,expected", [
    ("3.28.0", "3.28.1", "behind"),
    ("v3.28.1", "3.28.1", "current"),
    ("3.28.1", "3.28.0", "ahead"),
    ("not-a-version", "not-a-version2", "behind"),
    (None, "3.28.1", "untracked"),
])
def test_upstream_state_tags(pinned, latest, expected):
    assert upstream_state(pinned, None, latest, None) == expected


def test_upstream_state_commit_pin():
    assert upstream_state(None, "a" * 40, None, "a" * 40) == "current"
    assert upstream_state(None, "a" * 40, None, "b" * 40) == "behind"


@pytest.mark.parametrize("tag,sha,head,expected", [
    ("main", "a" * 40, "a" * 40, "current"),
    ("main", "a" * 40, "b" * 40, "behind"),
    ("main@06564ff1", "06564ff1" + "0" * 32, "06564ff1" + "0" * 32, "current"),
    ("582a9131", "582a9131" + "0" * 32, "582a9131" + "0" * 32, "current"),
])
def test_upstream_state_commit_shapes(tag, sha, head, expected):
    assert upstream_state(tag, sha, None, head) == expected


class FakeGH:
    def latest_release(self, repo):
        return {"tag_name": "v3.28.1"}

    def tags(self, repo):
        return ["3.28.0", "3.28.1"]

    def repo(self, repo):
        return {"archived": False, "pushed_at": "2026-11-20T00:00:00Z",
                "license": {"spdx_id": "MIT"}}

    def default_branch_head(self, repo):
        return "c" * 40


def test_check_upstream_reports_state_and_metadata():
    source = {"repo": "nf-core/rnaseq", "url": "https://github.com/nf-core/rnaseq",
              "tag": "3.28.0", "sha": "a" * 40}
    result = check_upstream(FakeGH(), source, "2026-12-11T05:00:00Z")
    assert result["state"] == "behind"
    assert result["latest_tag"] == "3.28.1"
    assert result["archived"] is False
    assert result["pushed_at"] == "2026-11-20T00:00:00Z"
    assert result["license"] == "MIT"
    assert result["license_drift"] is False


def test_self_sourced_original_is_untracked():
    class ExplodingGH:
        def __getattr__(self, name):
            raise AssertionError(f"no API call expected, got {name}")

    source = {"repo": "WangLabCSU/oxo-flow-circrna",
              "url": "https://github.com/WangLabCSU/oxo-flow-circrna",
              "tag": "main", "sha": "a" * 40}
    result = check_upstream(ExplodingGH(), source, "2026-12-11T05:00:00Z",
                            repo_url="https://github.com/WangLabCSU/oxo-flow-circrna")
    assert result["state"] == "untracked"


def test_digest_markdown_contains_all_entries_and_compare_links():
    md = digest_markdown({"entries": [{
        "name": "oxo-flow-rnaseq",
        "upstream": {"repo": "nf-core/rnaseq", "pinned_tag": "3.28.0",
                     "latest_tag": "3.28.1", "state": "behind"}}]})
    assert "oxo-flow-rnaseq" in md and "3.28.0" in md and "3.28.1" in md
    assert "compare/3.28.0...3.28.1" in md


def test_upsert_issue_updates_existing_and_comments_on_transition():
    class FakeGH:
        def __init__(self):
            self.calls = []
            self.comments = []

        def list_issues(self, repo, label):
            return [{"number": 7, "body": "old"}]

        def ensure_label(self, repo, label):
            pass

        def update_issue(self, repo, number, body):
            self.calls.append((number, body))
            return {"number": number}

        def comment_issue(self, repo, number, body):
            self.comments.append((number, body))

    gh = FakeGH()
    number = upsert_issue(gh, "o/r", "upstream-digest", "title", "new body",
                          ["a: current -> behind (2)"])
    assert number == 7
    assert gh.calls == [(7, "new body")]
    assert gh.comments == [(7, "a: current -> behind (2)")]


def test_upsert_issue_creates_with_label():
    class FakeGH:
        def __init__(self):
            self.created = None

        def list_issues(self, repo, label):
            return []

        def ensure_label(self, repo, label):
            pass

        def create_issue(self, repo, title, body, labels=None):
            self.created = labels
            return {"number": 9}

        def comment_issue(self, repo, number, body):
            pass

    gh = FakeGH()
    assert upsert_issue(gh, "o/r", "upstream-digest", "title", "body", []) == 9
    assert gh.created == ["upstream-digest"]


def test_digest_escapes_metadata_cells():
    md = digest_markdown({"entries": [{
        "name": "@org/team `x` [y](z)",
        "upstream": {"repo": "o/r", "pinned_tag": "1", "latest_tag": "2",
                     "state": "behind"}}]})
    assert "@org/team" not in md
    assert "`x`" not in md
    assert "[y](z)" not in md


def test_transitions_only_current_to_behind():
    prev = {"entries": [{"name": "a", "upstream": {"state": "current"}},
                        {"name": "b", "upstream": {"state": "behind"}}]}
    cur = {"entries": [{"name": "a", "upstream": {"state": "behind", "latest_tag": "2"}},
                       {"name": "b", "upstream": {"state": "behind", "latest_tag": "2"}}]}
    assert transitions(prev, cur) == ["a: current -> behind (2)"]
