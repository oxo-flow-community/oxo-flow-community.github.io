from __future__ import annotations

import pathlib

import yaml


def test_fleet_workflow_shape():
    wf = yaml.safe_load(pathlib.Path(".github/workflows/fleet.yml").read_text())
    # PyYAML (YAML 1.1) parses the unquoted key `on` as boolean True.
    triggers = wf.get("on") or wf.get(True)
    assert "schedule" in triggers and "workflow_dispatch" in triggers
    assert {"plan", "verify", "aggregate"} <= set(wf["jobs"])
    assert wf["permissions"]["contents"] == "read"
    assert wf["jobs"]["aggregate"]["permissions"]["contents"] == "write"
    assert wf["jobs"]["aggregate"]["permissions"]["issues"] == "write"
