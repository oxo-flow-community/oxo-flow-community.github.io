"""QA gate for the committed DAG figures (scripts/qa-metro.py).

Regression for the methylseq dense-spine false failure: the committed
138-station spine SVG is 4808x6973 (aspect 0.69), while data/configs.json
had drifted to 0.71 in a docs-only commit. qa-metro's aspect band starts
at 0.75 and the dense fallback started at 0.70, so the catalog's largest
workflow failed with no real layout defect. The fix restores the aspect
metadata and adds a narrow, tier-aware dense-spine floor.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
QA_METRO_PATH = REPO_ROOT / "scripts" / "qa-metro.py"

_spec = importlib.util.spec_from_file_location("qa_metro", QA_METRO_PATH)
qa_metro = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(qa_metro)


def test_committed_dag_artifacts_all_pass():
    proc = subprocess.run(
        [sys.executable, str(QA_METRO_PATH)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "27/27 pipelines PASS" in proc.stdout
    assert "FAIL" not in proc.stdout
    methylseq = [
        line for line in proc.stdout.splitlines()
        if line.startswith("oxo-flow-methylseq ")
    ]
    assert len(methylseq) == 1
    assert methylseq[0].split()[-1] == "PASS"


def test_methylseq_metadata_matches_committed_svg():
    configs = json.loads((REPO_ROOT / "data" / "configs.json").read_text())
    graph = configs["oxo-flow-methylseq"]["graph"]
    assert graph["tier"] == "spine"
    assert graph["stations"] == 138
    w, h = qa_metro.svg_viewbox(
        REPO_ROOT / "docs" / "assets" / "dag" / "oxo-flow-methylseq.svg"
    )
    assert round(w / h, 2) == graph["aspect"] == 0.69


def test_dense_spine_allowance_is_narrow():
    # The committed methylseq spine is accepted...
    assert qa_metro.aspect_allowed(4808 / 6973, 138, "spine")
    # ...but extreme portrait maps still fail.
    for aspect in (0.64, 0.5, 0.33, 0.2):
        assert not qa_metro.aspect_allowed(aspect, 138, "spine")
    # The allowance is spine-tier only and requires a dense map.
    assert not qa_metro.aspect_allowed(0.69, 138, "module-stage")
    assert not qa_metro.aspect_allowed(0.69, 39, "spine")
    # Dense fallback keeps its 0.70 floor; wide maps still fail.
    assert qa_metro.aspect_allowed(0.70, 40, "module-stage")
    assert not qa_metro.aspect_allowed(0.69, 40, "module-stage")
    assert not qa_metro.aspect_allowed(6.01, 138, "spine")
    # Landscape band and small-map exemption are unchanged.
    assert qa_metro.aspect_allowed(1.5, 10, "module-stage")
    assert not qa_metro.aspect_allowed(0.74, 10, "module-stage")
    assert qa_metro.aspect_allowed(0.2, 3, "spine")
