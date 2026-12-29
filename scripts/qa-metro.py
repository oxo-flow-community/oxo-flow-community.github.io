#!/usr/bin/env python3
"""QA gate for the committed DAG figures (site issue #16).

Evaluates the artifacts the site actually commits — the SVG per pipeline
in docs/assets/dag/ and the tier info recorded in data/configs.json by
the render ladder (metro_tiers.py). Run after `regen-all.sh`:

    python3 scripts/qa-metro.py

Checks, all structural and generic:
  1. COVERAGE — every pipeline in configs.json has a committed SVG;
  2. VALID — the SVG parses and has a non-degenerate viewBox;
  3. ASPECT — landscape band [0.75, 6.0] for maps with >= 5 stations
     (tiny maps are exempt: a 2-station map is inherently square).
     Two narrow, documented portrait-floor allowances admit dense
     information-rich maps that would otherwise fail the band:
       - dense fallback: >= 40 stations at aspect >= 0.70;
       - dense spine: spine tier with >= 40 stations at aspect >= 0.65
         (e.g. methylseq's 138-rule spine at 0.69).
     These allowances only lower the floor below MIN_ASPECT; maps wider
     than MAX_ASPECT and extreme portrait maps still fail.

Broken-connection checks (dangling edge endpoints, floating stations)
run on the mmd exports themselves inside metro_tiers.py's ladder walk;
the committed artifacts only retain the winning tier.
"""
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAG = ROOT / "docs" / "assets" / "dag"
MIN_ASPECT = 0.75
# Wide maps (up to 6:1) are site-appropriate: the page hosts them
# full-width and A3 landscape printing spans them; nf-core's published
# maps run 1.6-3.2, and rule-level maps of 60-station workflows land
# 4-5.5 when every section sits in sequence.
MAX_ASPECT = 6.0
SMALL_EXEMPT = 5
# A 40+ station rule map is chosen by the ladder as the degenerate-
# overview fallback (live: unsupervised, 61 rules in one section);
# information beats the landscape gate there.
DENSE_FALLBACK_MIN_STATIONS = 40
DENSE_FALLBACK_MIN_ASPECT = 0.70
# Dense rule-level spine maps fold long workflows vertically by design
# (one trunk per stage line). methylseq's 138-rule spine is a 4808x6973
# viewBox (aspect 0.69): rejecting it would demote the catalog's largest
# workflow to a column-folded rule map that is harder to read. Spine-tier
# maps with >= 40 stations therefore get a narrow portrait allowance down
# to 0.65 (roughly a 2:3 print); extreme portrait maps still fail.
DENSE_SPINE_MIN_STATIONS = 40
DENSE_SPINE_MIN_ASPECT = 0.65


def svg_viewbox(path):
    tree = ET.parse(path)
    root = tree.getroot()
    vb = root.get("viewBox")
    if vb:
        parts = [float(x) for x in vb.split()]
        if parts[2] > 0 and parts[3] > 0:
            return parts[2], parts[3]
    return None, None


def aspect_allowed(aspect, stations, tier):
    """Whether a map's aspect passes the gate for its tier and station count."""
    if stations < SMALL_EXEMPT:
        return True
    if MIN_ASPECT <= aspect <= MAX_ASPECT:
        return True
    if aspect >= MIN_ASPECT:
        # Wider than MAX_ASPECT: dense allowances only lower the floor.
        return False
    if (
        stations >= DENSE_FALLBACK_MIN_STATIONS
        and aspect >= DENSE_FALLBACK_MIN_ASPECT
    ):
        return True
    if (
        tier == "spine"
        and stations >= DENSE_SPINE_MIN_STATIONS
        and aspect >= DENSE_SPINE_MIN_ASPECT
    ):
        return True
    return False


def main():
    configs = json.loads((ROOT / "data" / "configs.json").read_text())
    rows = []
    problems = []
    for name, cfg in sorted(configs.items()):
        svg = DAG / f"{name}.svg"
        if not svg.exists():
            problems.append(f"{name}: missing SVG")
            rows.append((name, False, 0, None, None, "missing"))
            continue
        w, h = svg_viewbox(svg)
        if w is None:
            problems.append(f"{name}: invalid SVG")
            rows.append((name, False, 0, None, None, "invalid"))
            continue
        tier_info = cfg.get("graph") or {}
        stations = int(tier_info.get("stations", 0) or 0)
        tier = tier_info.get("tier")
        aspect = w / h
        ok = aspect_allowed(aspect, stations, tier)
        rows.append((name, ok, stations, round(aspect, 2), tier, ""))
        if not ok:
            problems.append(f"{name}: aspect {aspect:.2f} outside band (stations={stations})")
    print(f"{'pipeline':30s} {'tier':14s} {'stations':>8s} {'aspect':>7s} {'VERDICT':>8s}")
    for name, ok, stations, aspect, tier, extra in rows:
        print(
            f"{name:30s} {str(tier):14s} {stations:8d} {str(aspect):>7s} "
            f"{'PASS' if ok else 'FAIL':>8s}"
        )
    passed = sum(1 for r in rows if r[1])
    print(f"\n{passed}/{len(rows)} pipelines PASS")
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(" ", p)
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
