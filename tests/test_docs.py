from __future__ import annotations

import pathlib

import yaml


def test_status_page_mount_and_nav():
    page = pathlib.Path("docs/status.md").read_text()
    assert 'id="ox-fleet"' in page
    mk = pathlib.Path("mkdocs.yml").read_text()
    assert "status.md" in mk
    assert "javascripts/status.js" in mk
    assert "javascripts/site.js" in mk
    assert "navigation.tabs" not in mk
    assert "ox-topnav" in pathlib.Path("docs/javascripts/site.js").read_text()
    assert "superpowers/" in mk
    assert "Legend" in page
    assert "ox-bench" in page
    js = pathlib.Path("docs/javascripts/status.js").read_text()
    assert "BENCH_URL" in js
    assert "ratingText" in js and "statusUrl" in js


def test_fleet_widgets_are_mounted_across_pages():
    page = pathlib.Path("docs/pipelines/oxo-flow-rnaseq.md").read_text()
    assert 'data-fleet-name="oxo-flow-rnaseq"' in page
    assert "data-fleet-name" in pathlib.Path(
        "docs/javascripts/catalog.js").read_text()
    assert 'data-fleet-mode="summary"' in pathlib.Path(
        "docs/index.md").read_text()
    assert 'data-fleet-mode="summary"' in pathlib.Path(
        "docs/pipelines/index.md").read_text()
    assert "javascripts/fleet-status.js" in pathlib.Path("mkdocs.yml").read_text()


def test_engine_compat_covers_ci_declared_pins():
    import json
    compat = json.loads(pathlib.Path("data/engine-compat.json").read_text())
    for name in ("oxo-flow-rnaseq", "oxo-flow-sarek", "oxo-flow-circrna",
                 "oxo-flow-ampliseq", "oxo-flow-fetchngs",
                 "oxo-flow-varlociraptor"):
        assert compat[name]["engine"]
        assert compat[name]["issue"]


def test_sync_workflow_writes_before_open_pr():
    wf = yaml.safe_load(pathlib.Path(
        ".github/workflows/sync-registry.yml").read_text())
    scripts = " ".join(step.get("run", "") for step in wf["jobs"]["sync"]["steps"])
    assert "--write" in scripts
    assert "--open-pr" in scripts
    assert "origin/status:fleet.json" in scripts
    checkout = wf["jobs"]["sync"]["steps"][0]
    assert "SYNC_TOKEN" in str(checkout.get("with", {}).get("token", ""))


def test_fleet_workflow_shape():
    wf = yaml.safe_load(pathlib.Path(".github/workflows/fleet.yml").read_text())
    # PyYAML (YAML 1.1) parses the unquoted key `on` as boolean True.
    triggers = wf.get("on") or wf.get(True)
    assert "schedule" in triggers and "workflow_dispatch" in triggers
    assert {"plan", "verify", "aggregate"} <= set(wf["jobs"])
    assert wf["permissions"]["contents"] == "read"
    assert wf["jobs"]["aggregate"]["permissions"]["contents"] == "write"
    assert wf["jobs"]["aggregate"]["permissions"]["issues"] == "write"
    aggregate_scripts = " ".join(
        step.get("run", "") for step in wf["jobs"]["aggregate"]["steps"])
    assert "--attestations data/attestations.json" in aggregate_scripts
    names = [step.get("name", "") for step in wf["jobs"]["aggregate"]["steps"]]
    assert names.index("Publish status branch") < names.index(
        "Update upstream digest")
    assert "origin/status:fleet.json" in " ".join(
        step.get("run", "") for step in wf["jobs"]["aggregate"]["steps"])


def test_pipeline_header_compaction_and_fleet_hooks():
    page = pathlib.Path("docs/pipelines/oxo-flow-rnaseq.md").read_text()
    assert '<a href="/pipelines/">Catalog</a>' in page
    assert 'class="ox-desc-toggle"' in page
    assert 'data-rating-badge="oxo-flow-rnaseq"' in page
    assert 'data-rating-style="text"' in page
    css = pathlib.Path("docs/stylesheets/extra.css").read_text()
    assert "ox-desc.is-clamped" in css
    assert "ox-status-sub" in css
    assert "ox-status-health" in css
    status_js = pathlib.Path("docs/javascripts/status.js").read_text()
    assert "ox-status-health" in status_js
    assert "ox-status-sub" in status_js


def test_pipeline_meta_does_not_hardcode_registry_rating():
    for path in pathlib.Path("docs/pipelines").glob("oxo-flow-*.md"):
        meta = path.read_text().split("---", 2)[1]
        for claim in ("live-tested", "verified (", "dry-run verified",
                      "community-listed"):
            assert claim not in meta, f"{claim} in {path} metadata"


def test_status_hint_follows_actual_overflow():
    page = pathlib.Path("docs/status.md").read_text()
    assert 'class="ox-status-hint" hidden' in page
    js = pathlib.Path("docs/javascripts/status.js").read_text()
    assert "scrollWidth <= scroll.clientWidth" in js
    css = pathlib.Path("docs/stylesheets/extra.css").read_text()
    assert "position: sticky" in css


def test_status_page_surfaces_skipped_work():
    page = pathlib.Path("docs/status.md").read_text()
    js = pathlib.Path("docs/javascripts/status.js").read_text()
    assert "Skipped" in page and "gated-off inputs appear as skipped" in page
    assert "does not by itself" in page and "Live-test profile" in page
    assert '<th scope="col">Skipped</th>' in js
    assert "skipped_inputs" in js and "skippedCell" in js
    assert "esc(title)" in js and "esc(text)" in js
    assert "skippedTotal" in js


def test_architecture_and_operations_are_current_docs():
    architecture = pathlib.Path("docs/about/architecture.md")
    operations = pathlib.Path("docs/about/operations.md")
    assert architecture.is_file() and operations.is_file()
    mk = pathlib.Path("mkdocs.yml").read_text()
    assert "about/architecture.md" in mk
    assert "about/operations.md" in mk
    nav = pathlib.Path("docs/javascripts/site.js").read_text()
    assert 'label: "Architecture", href: "/about/architecture/"' in nav
    assert 'label: "Operations", href: "/about/operations/"' in nav
    historical = pathlib.Path("docs/superpowers/README.md").read_text()
    assert "current operating documentation" in historical


def test_attestation_policy_is_active_and_enrichment_attested():
    import json
    data = json.loads(pathlib.Path("data/attestations.json").read_text())
    assert data["policy"] == "active"
    enrichment = data["entries"]["oxo-flow-enrichment"]
    assert enrichment["reviewed_commit"]
    assert enrichment["surface_hash"].startswith("sha256:")


def test_pipeline_static_rating_is_neutral_until_fleet():
    page = pathlib.Path("docs/pipelines/oxo-flow-rnaseq.md").read_text()
    assert "ox-badge--pending" in page
    assert "Fleet evidence …" in page
    assert "ox-rating-pending" in page
    js = pathlib.Path("docs/javascripts/fleet-status.js").read_text()
    assert 'classList.remove("ox-rating-pending")' in js


def test_attestation_sources_match_registry_sources():
    import json
    registry = {p["name"]: p for p in json.loads(
        pathlib.Path("data/pipelines.json").read_text())}
    entries = json.loads(
        pathlib.Path("data/attestations.json").read_text())["entries"]
    mismatches = []
    for name, entry in entries.items():
        source = entry.get("source") or {}
        registry_source = registry.get(name, {}).get("source") or {}
        for field in ("repo", "url", "tag", "sha"):
            if source.get(field) != registry_source.get(field):
                mismatches.append(f"{name}.{field}")
    assert mismatches == []


def test_fidelity_relative_anchors_point_at_source_repo():
    from scripts.generate import fidelity_links
    text = "see [Multi-lane merging](#multi-lane-merging) and [x](#known-divergences)"
    assert fidelity_links(text, "https://github.com/o/r") == (
        "see [Multi-lane merging](https://github.com/o/r#multi-lane-merging) "
        "and [x](https://github.com/o/r#known-divergences)")
    assert fidelity_links("no links", "https://github.com/o/r") == "no links"


def test_pipeline_hero_commands_are_runnable():
    import re
    for page in sorted(pathlib.Path("docs/pipelines").glob("*.md")):
        if page.name == "index.md":
            continue
        text = page.read_text()
        m = re.search(r'<code class="ox-hero-cmd">\$ ([^<]+)</code>', text)
        assert m, page
        cmd = m.group(1)
        assert cmd.startswith("oxo-flow run gh:") or (
            cmd.startswith("oxo-flow pull gh:") and "oxo-flow dry-run " in cmd
        ), f"{page.name}: {cmd}"
        assert "oxo-flow run main.oxoflow" not in cmd
        assert "oxo-flow dry-run main.oxoflow" not in cmd


def test_pipeline_run_sections_are_self_contained():
    import re
    for page in sorted(pathlib.Path("docs/pipelines").glob("*.md")):
        if page.name == "index.md":
            continue
        text = page.read_text()
        for heading in ("## Run it", "## Preview the plan"):
            if heading not in text:
                continue
            block = text.split(heading, 1)[1]
            m = re.search(r"```bash\n(.*?)\n```", block, re.S)
            assert m, page
            lines = m.group(1).splitlines()
            if heading == "## Run it":
                assert lines[0].startswith("oxo-flow run gh:"), page
            else:
                assert lines[0].startswith("oxo-flow pull gh:"), page
                assert lines[1].startswith("oxo-flow dry-run oxo-flow-"), page
        assert "oxo-flow run -e " not in text


def test_primary_nav_label_matches_contributing_page():
    js = pathlib.Path("docs/javascripts/site.js").read_text()
    mk = pathlib.Path("mkdocs.yml").read_text()
    assert 'label: "Contributing", href: "/about/contributing/"' in js
    assert 'label: "Get started"' not in js
    assert mk.count("- Contributing: about/contributing.md") == 1
    assert "- Get started:" not in mk
    page = pathlib.Path("docs/about/getting-started.md").read_text()
    assert "[Contributing](contributing.md)" in page


def test_pipeline_section_tabs_match_headings():
    for page in sorted(pathlib.Path("docs/pipelines").glob("*.md")):
        if page.name == "index.md":
            continue
        text = page.read_text()
        nav = text.split('<nav class="ox-tabs"', 1)[1].split("</nav>", 1)[0]
        assert ('<a href="#run-it">Run it</a>' in nav) or (
            '<a href="#preview-the-plan">Preview the plan</a>' in nav
        ), page
        assert '<a href="#installation">Installation</a>' in nav, page
        if "#parameters" in nav:
            assert nav.index("#installation") < nav.index("#parameters"), page
        if "#parameters" in nav and "#workflow-graph" in nav:
            assert nav.index("#parameters") < nav.index("#workflow-graph"), page


def test_port_entries_carry_a_fidelity_section():
    import json
    for entry in json.loads(pathlib.Path("data/pipelines.json").read_text()):
        if entry.get("origin") == "port":
            assert entry.get("fidelity_md"), entry["name"]


def test_scope_renders_for_sourceless_originals():
    page = pathlib.Path("docs/pipelines/oxo-flow-immune-repertoire.md").read_text()
    assert "## Scope" in page
    assert "**In scope**" in page
    assert "Created on" in page


def test_nav_exposes_bench_fleet_and_fleet_status():
    js = pathlib.Path("docs/javascripts/site.js").read_text()
    mk = pathlib.Path("mkdocs.yml").read_text()
    assert 'label: "Bench fleet", href: "/about/bench-fleet/"' in js
    assert "- Status: status.md" in mk
    assert "Porting guide (historical)" in js
    assert "- Porting guide (historical): about/porting.md" in mk


def test_live_rating_and_bench_verdicts_are_distinguished():
    status = pathlib.Path("docs/status.md").read_text()
    js = pathlib.Path("docs/javascripts/fleet-status.js").read_text()
    catalog = pathlib.Path("docs/javascripts/catalog.js").read_text()
    assert "## Bench test runs" in status
    assert "operational" in status
    assert "not the bench verdict" in status
    assert "BENCH_URL" in js
    assert "live-tested rating" in js
    assert "not the live-tested rating" in js
    assert 'id="ox-stat-bench"' in catalog
    assert "live evidence" in js
    assert "Catalog checks" in js
    assert "Fleet now" not in js
    assert "passing" in js
    status_js = pathlib.Path("docs/javascripts/status.js").read_text()
    assert "Fleet checked" not in status_js
    assert "Catalog checks · last checked" in status_js


def test_pipeline_pages_have_no_removed_sample_flag():
    import re
    for page in sorted(pathlib.Path("docs/pipelines").glob("*.md")):
        if page.name == "index.md":
            continue
        text = page.read_text()
        assert not re.search(r"oxo-flow[^\n]*--sample(?!s|_)", text), page


def test_embedded_gh_slugs_match_each_page_registry_repo():
    import json
    import re
    registry = {entry["name"]: entry for entry in json.loads(
        pathlib.Path("data/pipelines.json").read_text())}
    for page in sorted(pathlib.Path("docs/pipelines").glob("oxo-flow-*.md")):
        text = page.read_text()
        expected = registry[page.stem]["repo_url"].rstrip("/").split(
            "github.com/")[-1]
        for slug in set(re.findall(
                r"gh:([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)", text)):
            assert slug == expected, (page.name, slug, expected)


def test_bench_accessibility_and_noscript_copy():
    status = pathlib.Path("docs/status.md").read_text()
    js = pathlib.Path("docs/javascripts/status.js").read_text()
    assert 'aria-label="Bench test results table"' in js
    assert "Live test results table" not in js
    assert "catalog status table needs JavaScript" in status
    assert "bench/bench.json" in status


def test_live_profile_discloses_verified_configuration():
    import json
    registry = {entry["name"]: entry for entry in json.loads(
        pathlib.Path("data/pipelines.json").read_text())}
    affected = {
        "oxo-flow-ampliseq", "oxo-flow-atacseq", "oxo-flow-clindet",
        "oxo-flow-sarek", "oxo-flow-nanoseq", "oxo-flow-tcasia",
        "oxo-flow-varlociraptor", "oxo-flow-viralrecon", "oxo-flow-rnaseq",
        "oxo-flow-rnaseq-star-deseq2", "oxo-flow-genome-tracks",
        "oxo-flow-snparcher", "oxo-flow-erv",
    }
    assert affected <= set(registry)
    for name in sorted(affected):
        lp = registry[name].get("live_profile")
        assert isinstance(lp, dict), name
        assert lp.get("summary"), name
        page = pathlib.Path(f"docs/pipelines/{name}.md").read_text()
        assert "## Live-test profile" in page, name
        assert '<a href="#live-test-profile">Live profile</a>' in page, name
        assert ("**Profile overrides**" in page
                or "**Not exercised by the live run**" in page), name
        assert "workflow repository README" in page, name
    # Pages without a profile must not advertise the tab.
    plain = pathlib.Path("docs/pipelines/oxo-flow-immune-repertoire.md").read_text()
    assert "## Live-test profile" not in plain
    assert "#live-test-profile" not in plain


def test_live_profile_validator_rejects_bad_shapes():
    from scripts.generate import _validate_live_profile
    bad = [
        "text",
        {},
        {"summary": ""},
        {"summary": "ok", "overrides": "not-a-list"},
        {"summary": "ok", "not_verified": [""]},
        {"summary": "ok", "source": ""},
        {"summary": "ok", "unknown": []},
    ]
    for value in bad:
        try:
            _validate_live_profile({"name": "x", "live_profile": value})
        except SystemExit:
            pass
        else:
            raise AssertionError(f"accepted bad live_profile: {value!r}")
    _validate_live_profile({"name": "x", "live_profile": {
        "summary": "ok", "overrides": ["a"], "not_verified": ["b"],
        "source": "README.md#test"}})


def test_live_profile_is_documented_with_the_rating():
    live = pathlib.Path("docs/about/live-testing.md").read_text()
    assert "What a live verdict covers" in live
    assert "Live-test profile" in live and "live_profile" in live
    for path in ("docs/about/curation.md", "docs/about/bench-fleet.md",
                 "docs/about/workflow-repo-spec.md", "docs/about/architecture.md",
                 "docs/status.md"):
        assert "Live-test profile" in pathlib.Path(path).read_text(), path
