from __future__ import annotations

import pathlib
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests.helpers import (  # noqa: E402
    fake_engine_script,
    make_mini_repo,
    make_repo_with_evidence,
    sample_status_entry as _sample_status_entry,
    write_json,
)

__all__ = [
    "write_json",
    "make_mini_repo",
    "fake_engine",
    "fake_engine_pass",
    "fake_engine_fail",
    "sample_status_entry",
    "surface",
    "make_repo_with_evidence",
]


@pytest.fixture
def fake_engine(tmp_path, monkeypatch):
    path = fake_engine_script(tmp_path / "engine" / "oxo-flow", "pass")
    monkeypatch.setenv("FAKE_ARGV_LOG", str(tmp_path / "argv.log"))
    return path


@pytest.fixture
def fake_engine_pass(tmp_path):
    return fake_engine_script(tmp_path / "engine-pass" / "oxo-flow", "pass")


@pytest.fixture
def fake_engine_fail(tmp_path):
    return fake_engine_script(tmp_path / "engine-fail" / "oxo-flow", "validate-fail")


@pytest.fixture
def surface(tmp_path):
    from scripts.fleet.surface import compute_surface

    return compute_surface(make_mini_repo(tmp_path))


@pytest.fixture
def sample_status_entry():
    return _sample_status_entry()
