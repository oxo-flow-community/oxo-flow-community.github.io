from __future__ import annotations

import json
import pathlib

from scripts.fleet_status import run_aggregate, run_verify
from tests.helpers import make_mini_repo, write_json

VOLATILE = {"checked_at", "derived_at", "generated_at", "at"}


def _normalize(value):
    if isinstance(value, dict):
        return {key: _normalize(item) for key, item in value.items()
                if key not in VOLATILE}
    if isinstance(value, list):
        return [_normalize(item) for item in value]
    return value


def _repo_with_identity(tmp_path: pathlib.Path, name: str) -> pathlib.Path:
    repo = make_mini_repo(tmp_path)
    write_json(repo / "metadata.json", {
        "name": name,
        "title": name,
        "description": "integration fixture",
        "origin": "original",
        "repo_url": f"https://github.com/oxo-flow-community/{name}",
        "tags": [],
    })
    return repo


def test_phase1_aggregate_matches_golden(tmp_path, fake_engine):
    names = ["oxo-flow-a", "oxo-flow-b"]
    verdicts = tmp_path / "verdicts"
    for name in names:
        repo = _repo_with_identity(tmp_path / name, name)
        verdict = run_verify(name, repo, engine_bin=fake_engine,
                             head_sha="a" * 40)
        write_json(verdicts / f"{name}.json", verdict)

    registry = tmp_path / "registry.json"
    write_json(registry, [{
        "name": name,
        "title": name,
        "repo_url": f"https://github.com/oxo-flow-community/{name}",
        "rating": "verified",
        "origin": "original",
        "domain": "test",
        "tags": [],
    } for name in names])

    fleet = run_aggregate(
        registry, verdicts, tmp_path / "out",
        generated_at="2026-12-11T05:00:00Z",
        engine_json={"version": "0.31.0", "asset_sha256": "b" * 64},
        upstream_fixtures={name: {"state": "current"} for name in names},
    )
    golden = json.loads(
        pathlib.Path("tests/fixtures/golden/fleet.json").read_text()
    )
    assert _normalize(fleet) == golden
