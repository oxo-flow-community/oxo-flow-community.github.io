# Catalog Governance Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the evidence-derived fleet governance layer: a daily verification job, machine-readable status and badges, upstream drift detection, registry sync, bench heartbeat, and live-evidence binding, phased so the Phase 1 vertical slice works alone.

**Architecture:** The site repository becomes the control plane. A scheduled fleet workflow verifies every catalog workflow repo with the released engine (validate/lint/dry-run/info only), computes a source-file surface hash, reads live evidence, and publishes a `status` branch. Badges are shields.io endpoint views of that branch; the site's `/status/` page fetches it client-side. A separate daily job syncs `metadata.json` into the registry via a bot PR. The bench server publishes heartbeat JSON to a separate `bench` branch. No workflow repo CI is modified.

**Tech Stack:** Python 3.12 (stdlib + `packaging`), pytest, GitHub Actions, GitHub Pages (MkDocs Material), shields.io endpoint badges, vanilla JavaScript, git orphan branches.

**Spec:** `docs/superpowers/specs/2026-12-11-catalog-governance-design.md` — read it before starting; this plan implements it and does not repeat its rationale.

## Global Constraints

- Python 3.12; fleet scripts use only the standard library plus `packaging>=24`.
- Zero recurring cost: public-repo GitHub Actions, GitHub Pages, shields.io, existing bench server. No new paid service.
- The fleet **never** runs `oxo-flow run` and **never** executes repo-supplied scripts (`test/run.sh` included). Only `validate`, `lint`, `dry-run`, `info`.
- A check that cannot run is `unknown`, never `fail`; only a workflow's own failure reddens a badge.
- Every badge message carries an evidence date or explicit state (`stale`, `legacy`, `—`); no bare green.
- Status branch writes are single-writer; the bench uses a separate `bench` branch.
- `mkdocs build` must pass; the existing generated-page drift gate must stay green.
- Commit messages are conventional (`feat:`, `fix:`, `chore:`, `docs:`, `test:`). Attribution is disabled by the user's global git settings: do not add `Co-Authored-By` or generated-with lines.
- Do not commit secrets; they live only in GitHub secrets/local env. Required:
  `FLEET_TOKEN` (fine-grained PAT, public-repo read — cross-repo API reads),
  `SYNC_TOKEN` (this repo, contents + pull requests write), `BENCH_TOKEN` (this repo,
  contents write). The Actions `GITHUB_TOKEN` cannot read other repositories; never use
  it for engine/upstream/check-runs calls.

## Review Focus

These are the failure modes the spec implies but no single test may make obvious; each gets a test in the owning task.

1. **No metadata / non-conventional entry**: a repo without `metadata.json` or with `circrna.oxoflow` instead of `main.oxoflow` must become `unknown` or resolve correctly — never validate the wrong file or turn healthy workflows red. (Tasks 2, 6, 16)
2. **Infrastructure outage**: engine download, clone, or GitHub API failure must yield `unknown` and must not demote ratings. (Tasks 2, 5, 6)
3. **Surface false positives**: README, metadata, comment-only, and formatting edits must not invalidate live evidence; a rule command/config default/env pin edit must. (Task 1)
4. **Badge honesty**: stale/legacy/failing states must never render as a green pass; a pending CI run is not a pass. (Task 4)
5. **Partial fleet failure**: one workflow failing its checks must not fail the workflow run or erase other entries' status. (Tasks 6, 7, 16)

---

## File Structure

```
scripts/fleet/__init__.py            package marker
scripts/fleet/surface.py             source-file surface hash (§7)
scripts/fleet/checks.py              engine command runner + health (§6, §9)
scripts/fleet/rating.py              executable rating policy (§8)
scripts/fleet/status.py              status/fleet JSON assembly (§6)
scripts/fleet/badges.py              shields endpoint payloads (§11)
scripts/fleet/github.py              minimal GitHub API client
scripts/fleet/engine.py              release resolution/download/extract
scripts/fleet/upstream.py            upstream state machine + digest markdown
scripts/fleet/registry.py            registry load/merge/allowlist (§5)
scripts/fleet/attestations.py        attestation load/validity/seed (§8)
scripts/fleet/evidence.py            live-evidence validation (§13)
scripts/fleet/bench.py               heartbeat payload builder (§13)
scripts/fleet_status.py              CLI: plan | verify | aggregate | publish | seed-attestations | digest
scripts/sync_registry.py             metadata → registry bot PR (§5)
scripts/badge_row.py                 README badge block insert/update (§11)
scripts/live-test/publish-bench.py   5-minute heartbeat publisher (§13)
scripts/live-test/publish-evidence.py  live evidence PR builder (§13)

docs/status.md                       /status/ page mount
docs/javascripts/status.js           client-side fleet/bench renderer
docs/stylesheets/extra.css           status table styles (append)
mkdocs.yml                           Status nav, status.js, exclude_docs

tests/conftest.py                    fixtures/helpers
tests/test_surface.py
tests/test_checks.py
tests/test_rating.py
tests/test_status.py
tests/test_badges.py
tests/test_upstream.py
tests/test_engine.py
tests/test_cli.py
tests/test_registry_sync.py
tests/test_attestations.py
tests/test_evidence.py
tests/test_bench.py
tests/test_badge_row.py
tests/test_docs.py

data/attestations.json               migration seed (generated, committed)
data/engine-compat.json              per-entry engine pins
requirements-fleet.txt               packaging>=24
requirements-dev.txt                 -r requirements-fleet.txt, pytest>=8, PyYAML>=6
.github/workflows/fleet.yml          plan/verify/aggregate/publish/digest
.github/workflows/pr.yml             add pytest job
```

---

## Phase 1 — Vertical slice

### Task 0: Branch, spec, and test harness scaffolding

**Files:**
- Modify: `.github/workflows/pr.yml` (add a `tests` job)
- Create: `requirements-fleet.txt`, `requirements-dev.txt`, `scripts/__init__.py`, `tests/conftest.py`, `tests/test_harness.py`
- Commit: the approved spec and this plan

**Interfaces:**
- Produces: a green `pytest` job that later tasks extend; `scripts/__init__.py` makes `python -m scripts.fleet_status` work from the repo root.
- `conftest.py` fixtures used by later tasks: `write_json`, `make_mini_repo`, `fake_engine` / `fake_engine_pass` / `fake_engine_fail` (an executable that records `argv` to `$FAKE_ARGV_LOG` and supports `FAKE_MODE`), `sample_status_entry`, `_entry_kwargs`, `surface`, `make_repo_with_evidence`.

- [ ] **Step 1: Create the feature branch/worktree**

Run: `git switch -c feat/catalog-governance` (or use `superpowers:using-git-worktrees` if isolation is desired).

- [ ] **Step 2: Add dependency manifests**

`requirements-fleet.txt`:
```
packaging>=24
```
`requirements-dev.txt`:
```
-r requirements-fleet.txt
pytest>=8
PyYAML>=6
```

- [ ] **Step 3: Add the tests job to `.github/workflows/pr.yml`**

```yaml
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements-dev.txt
      - run: python -m pytest -q
```

- [ ] **Step 4: Add `tests/conftest.py`**

It must expose:
```python
def write_json(path: pathlib.Path, data) -> pathlib.Path
def make_mini_repo(tmp_path: pathlib.Path) -> pathlib.Path
    # Create main.oxoflow, modules/qc.oxoflow, envs/conda.yaml,
    # README.md, metadata.json, test/fixtures/reads.fq, assets/ref.fa.
def fake_engine(tmp_path) -> pathlib.Path
    # Executable Python script; appends shlex-joined sys.argv to $FAKE_ARGV_LOG,
    # honors FAKE_MODE (pass|timeout|lint-error|<cmd>-fail), and emits the JSON
    # for validate/lint/dry-run/info. `fake_engine_pass`/`fake_engine_fail` are
    # fixtures with FAKE_MODE fixed.
def sample_status_entry() -> dict
def _entry_kwargs(entry: dict, **overrides) -> dict
def surface(tmp_path) -> Surface          # compute_surface(make_mini_repo(...))
def make_repo_with_evidence(tmp_path) -> pathlib.Path
```
Use this fixture content:
```ini
# main.oxoflow
[workflow]
name = "mini"

[config]
threads = 2
out_dir = "results"

[[rules]]
name = "align"
shell = "bwa mem -t {config.threads} assets/ref.fa test/fixtures/reads.fq > {config.out_dir}/out.sam"
```
```ini
# modules/qc.oxoflow
[[rules]]
name = "qc"
shell = "samtools flagstat {config.out_dir}/out.sam > {config.out_dir}/qc.txt"
```
```yaml
# envs/conda.yaml
name: mini
channels: [bioconda]
dependencies: [samtools=1.20]
```

- [ ] **Step 5: Add a placeholder test, run the suite, commit**

`tests/test_harness.py`:
```python
def test_harness_is_wired():
    assert True
```

Run: `python -m pytest -q`
Expected: 1 passed. (An empty suite exits 5 and would turn the new PR job red.)

```bash
git add docs/superpowers requirements-fleet.txt requirements-dev.txt scripts/__init__.py tests .github/workflows/pr.yml
git commit -m "chore(governance): scaffold fleet plan, spec, and test harness"
```

---

### Task 1: Surface hash

**Files:**
- Create: `scripts/fleet/__init__.py`, `scripts/fleet/surface.py`
- Test: `tests/test_surface.py`

**Interfaces:**
- Produces: `Surface(version: int, hash: str, files: tuple[str, ...])` (frozen dataclass) and `compute_surface(repo_dir: pathlib.Path) -> Surface`; `SURFACE_VERSION = 1`.

- [ ] **Step 1: Write the failing tests**

```python
import pathlib
from scripts.fleet.surface import compute_surface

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

def test_real_staging_workflows_parse_as_toml():
    import pathlib, tomllib
    import pytest
    paths = list(pathlib.Path("../staging").glob("*/**/*.oxoflow"))
    if not paths:
        pytest.skip("staging clones not present (CI)")
    for path in paths:
        tomllib.loads(path.read_text())
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_surface.py -q`
Expected: FAIL — `ModuleNotFoundError: scripts.fleet`.

- [ ] **Step 3: Implement `scripts/fleet/surface.py`**

Rules:
- Include every `*.oxoflow` file outside `.git/`, `.github/`, `test/`, `assets/`, `evidence/`.
- For `.oxoflow`, try `tomllib.loads(text)` first. On success, hash
  `json.dumps(data, sort_keys=True, separators=(",", ":")).encode()` — this normalizes
  comments, indentation, and key spacing while preserving multi-line string content.
  On `tomllib.TOMLDecodeError`, hash normalized text and mark the file entry
  `"text_fallback": true`: strip trailing whitespace; drop comment-only lines
  (`lstrip().startswith("#")`); collapse blank-line runs; strip trailing blank lines.
- Include every file under `envs/` **except** `README*` and `*.md` (documentation);
  binary files are hashed raw, text files normalized as above.
- Manifest: `{"surface_version": 1, "files": [{"path": <posix>, "sha256": <hex>, ["text_fallback": true]}, ...]}` sorted by path, JSON with `sort_keys=True, separators=(",", ":")`.
- Return `Surface(1, "sha256:" + sha256(manifest), tuple(paths))`.
- Run this once over `../staging/*/` during development; every real `.oxoflow` should
  parse as TOML, so `text_fallback` should be rare (and visible in the manifest).

- [ ] **Step 4: Run to verify pass**

Run: `python -m pytest tests/test_surface.py -q`
Expected: 9 passed (the staging test skips in CI if `../staging` is absent).

- [ ] **Step 5: Commit**

```bash
git add scripts/fleet/__init__.py scripts/fleet/surface.py tests/test_surface.py tests/conftest.py
git commit -m "feat(fleet): source-file surface hash with stability invariants"
```

---

### Task 2: Checks runner and health

**Files:**
- Create: `scripts/fleet/checks.py`
- Test: `tests/test_checks.py`

**Interfaces:**
- Produces: `CheckResult(state: str, detail: str, data: dict, at: str)`, `Checks(validate, lint, dry_run, info, warnings, errors)` with a `health` property (`ok|failing|unknown`), and `run_checks(repo_dir: pathlib.Path, entry: str, engine: pathlib.Path, timeout_s: int = 300) -> Checks`.
- `state` is one of `pass`, `fail`, `unknown`; `at` is an ISO-8601 UTC timestamp.

- [ ] **Step 1: Write the failing tests**

Use the `fake_engine` fixture from `conftest.py` (it appends each argv to
`$FAKE_ARGV_LOG` and honors `FAKE_MODE`), so the tests can assert the exact flags.
```python
def test_pass_health_and_plan_lines(tmp_path, fake_engine):
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "ok"
    assert checks.dry_run.data["plan_lines"] == 2

def test_lint_error_is_failing_and_counted(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "lint-error")
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "failing"
    assert checks.errors == 1

def test_validate_failure_is_failing(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "validate-fail")
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "failing"
    assert checks.validate.state == "fail"

def test_timeout_is_unknown(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_MODE", "timeout")
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine, timeout_s=1)
    assert checks.health == "unknown"

def test_missing_engine_is_unknown(tmp_path):
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", tmp_path / "nope")
    assert checks.health == "unknown"

def test_no_samples_flag_when_workflow_has_no_sample_groups(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_SAMPLE_GROUPS", "[]")
    monkeypatch.setenv("FAKE_ARGV_LOG", str(tmp_path / "argv.log"))
    checks = run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    assert checks.health == "ok"
    dry = [line for line in (tmp_path / "argv.log").read_text().splitlines() if "dry-run" in line]
    assert dry and "--samples" not in dry[0]

def test_samples_flag_uses_first_group(tmp_path, fake_engine, monkeypatch):
    monkeypatch.setenv("FAKE_SAMPLE_GROUPS", '[{"name": "samples"}]')
    monkeypatch.setenv("FAKE_ARGV_LOG", str(tmp_path / "argv.log"))
    run_checks(make_mini_repo(tmp_path), "main.oxoflow", fake_engine)
    dry = [line for line in (tmp_path / "argv.log").read_text().splitlines() if "dry-run" in line]
    assert dry and "--samples samples:1" in dry[0]
```
The fixture's `info` JSON must include `"sample_groups"` from `$FAKE_SAMPLE_GROUPS`
(default `[{"name": "samples"}]`); `fake_engine` otherwise ignores argv, so these two
tests are the regression guard for the real-engine behavior.

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_checks.py -q`
Expected: FAIL — module missing.

- [ ] **Step 3: Implement `checks.py`**

Commands (argv arrays, `cwd=repo_dir`, `capture_output=True`, `text=True`, per-command
timeout 300 s). Run `info` **first**; use its `sample_groups` to decide the dry-run flag:
```
info:     [engine, "info", entry, "--json"]
validate: [engine, "validate", entry, "--json"]
lint:     [engine, "lint", entry, "--json"]
dry-run:  [engine, "dry-run", entry, "--json"]        # when sample_groups is empty
dry-run:  [engine, "dry-run", entry, "--json",
           "--samples", "<first-group-name>:1"]       # when sample_groups is non-empty
```
A hardcoded `--samples first:1` fails on valid workflows without `[[sample_groups]]`
(verified: `oxo-flow-circrna`, `oxo-flow-enrichment` exit 1 with
`--samples matched no samples in this workflow`), which would be a false `failing`.

Parsing:
- JSON from stdout when possible; fall back to exit code and the last stderr line as `detail`.
- `validate`: pass iff exit 0.
- `lint`: `errors = len([d for d in diagnostics if d.get("severity") == "error"])`; pass iff exit 0 and errors == 0; warnings counted separately; `data["policy"] = "warnings-accepted"`.
- `dry-run`: `plan_lines = len(checkpoint_preview.plan)`; pass iff exit 0.
- `info`: parsed dict or `None`; never affects health.
- Every `CheckResult.at` is set to `datetime.now(timezone.utc).isoformat()`.
- Infrastructure exceptions (`FileNotFoundError`, `TimeoutExpired`, `OSError`, JSON decode failure of *all* output) → `unknown` with detail.
- `health`: `failing` if any of validate/lint/dry_run is `fail`; else `unknown` if any is `unknown`; else `ok`.

- [ ] **Step 4: Run to verify pass**

Run: `python -m pytest tests/test_checks.py -q`
Expected: 7 passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/fleet/checks.py tests/test_checks.py
git commit -m "feat(fleet): engine check runner with fail/unknown semantics"
```

---

### Task 3: Rating policy

**Files:**
- Create: `scripts/fleet/rating.py`
- Test: `tests/test_rating.py`

**Interfaces:**
- Produces: `RatingInputs(health, registry_rating, origin, maintainer, review, attested_surface_ok, live_valid)`, `Rating(value: str, reason: str)`, `derive_rating(inputs: RatingInputs) -> Rating`, `RATINGS = ("live-verified", "verified", "dry-run-verified", "community")`.

- [ ] **Step 1: Write the failing table tests**

```python
@pytest.mark.parametrize("inputs,expected", [
    (RatingInputs("failing", "verified", "port", "community-team",
                  "fidelity", True, True), "community"),
    (RatingInputs("unknown", "verified", "port", "community-team",
                  "fidelity", True, True), "verified"),
    (RatingInputs("ok", "verified", "port", "community-team",
                  "fidelity", True, True), "live-verified"),
    (RatingInputs("ok", "verified", "port", "community-team",
                  "fidelity", True, False), "verified"),
    (RatingInputs("ok", "verified", "port", "community-team",
                  None, False, False), "dry-run-verified"),
    (RatingInputs("ok", "community", "original", "author",
                  None, False, False), "community"),
    # a port with only a maintainer review is not verified
    (RatingInputs("ok", "verified", "port", "community-team",
                  "maintainer", True, False), "dry-run-verified"),
    # an original may use maintainer review
    (RatingInputs("ok", "verified", "original", "community-team",
                  "maintainer", True, False), "verified"),
    # attestation surface mismatch never counts
    (RatingInputs("ok", "verified", "port", "community-team",
                  "fidelity", False, True), "dry-run-verified"),
])
def test_derive_rating(inputs, expected):
    assert derive_rating(inputs).value == expected

def test_reason_is_never_empty():
    r = derive_rating(RatingInputs("ok", "community", "original", "author",
                                   None, False, False))
    assert r.reason
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_rating.py -q`
Expected: FAIL — module missing.

- [ ] **Step 3: Implement the policy**

```python
if inputs.health == "failing":
    return Rating("community", "a fleet check failed")
if inputs.health == "unknown":
    return Rating(inputs.registry_rating, "checks unknown; last committed rating")
attested = inputs.attested_surface_ok and (
    inputs.review == "fidelity" if inputs.origin == "port"
    else inputs.review in ("fidelity", "maintainer")
)
if inputs.live_valid and attested and inputs.maintainer == "community-team":
    return Rating("live-verified", "live evidence matches the current surface")
if attested and inputs.maintainer == "community-team":
    return Rating("verified", "attested review matches the current surface")
if inputs.maintainer == "community-team":
    return Rating("dry-run-verified", "community-team maintained; checks pass")
return Rating("community", "author-maintained or unattested")
```

- [ ] **Step 4: Run to verify pass**

Run: `python -m pytest tests/test_rating.py -q`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/fleet/rating.py tests/test_rating.py
git commit -m "feat(fleet): executable rating policy with surface-bound attestations"
```

---

### Task 4: Status assembly and badge payloads

**Files:**
- Create: `scripts/fleet/status.py`, `scripts/fleet/badges.py`
- Test: `tests/test_status.py`, `tests/test_badges.py`

**Interfaces:**
- Produces: `STATUS_SCHEMA_VERSION = 1`, `build_entry_status(...) -> dict` accepting `checks: Checks`, `surface: Surface | None`, `info: dict | None` (for `surface.rule_count`), and `build_fleet(entries, generated_at, engine) -> dict`; a `None` surface serializes as `"surface": null`. The `engine` payload carries `version` and `asset_sha256`.
- Produces: `badge_json(label: str, message: str, color: str) -> dict`, `rating_badge(entry: dict, policy: str = "shadow") -> dict`, `live_badge(entry: dict) -> dict`, `upstream_badge(entry: dict) -> dict`.
- `rating_badge` uses `rating.registry` when `policy == "shadow"`, `rating.derived` when `policy == "active"`; `health: failing` overrides with red.
- Every badge dict is `{"schemaVersion": 1, "label": ..., "message": ..., "color": ...}`.

- [ ] **Step 1: Write failing tests**

```python
def test_entry_status_has_schema_and_rating_pair(sample_status_entry):
    e = sample_status_entry
    assert e["schema_version"] == 1
    assert e["rating"]["registry"] == "verified"
    assert e["rating"]["derived"] in ("verified", "live-verified")
    assert e["health"] == "ok"
    assert e["engine"]["asset_sha256"]
    assert e["surface"]["rule_count"] == 2
    assert e["checks"]["validate"]["at"]

def test_failing_rating_badge_is_red():
    b = rating_badge({"rating": {"derived": "verified", "registry": "verified"},
                      "health": "failing", "checked_at": "2026-12-11T05:00:00Z"})
    assert b["color"] == "red"
    assert b["message"].startswith("✘")

def test_live_badge_legacy_and_stale_are_not_blue():
    assert live_badge({"live": {"state": "legacy",
                                "evidence": {"date": "2026-08-27"}}})["message"].startswith("legacy")
    assert live_badge({"live": {"state": "stale",
                                "evidence": {"date": "2026-08-27"}}})["color"] == "lightgrey"

def test_upstream_badge_mapping():
    assert upstream_badge({"upstream": {"state": "behind", "latest_tag": "3.28.1"}})["color"] == "yellow"
    assert upstream_badge({"upstream": {"state": "current"}})["color"] == "brightgreen"
    assert upstream_badge({"upstream": {"state": "untracked"}})["message"] == "untracked"
    assert upstream_badge({"upstream": {"state": "ahead",
                                        "pinned_tag": "3.29.0"}})["message"].startswith("3.29.0")

def test_shadow_uses_registry_and_active_uses_derived():
    entry = {"rating": {"registry": "verified", "derived": "community"},
             "health": "ok", "checked_at": "2026-12-11T05:00:00Z"}
    assert "verified" in rating_badge(entry, policy="shadow")["message"]
    assert "community" in rating_badge(entry, policy="active")["message"]

def test_fleet_shape():
    fleet = build_fleet([], generated_at="2026-12-11T05:00:00Z",
                        engine={"version": "0.31.0"})
    assert fleet["schema_version"] == 1
    assert fleet["entries"] == []

def test_entry_status_without_surface_serializes_null(sample_status_entry):
    e = build_entry_status(**_entry_kwargs(sample_status_entry, surface=None))
    assert e["surface"] is None
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_status.py tests/test_badges.py -q`
Expected: FAIL — modules missing.

- [ ] **Step 3: Implement**

`build_entry_status` parameters (all keyword-only):
```python
name, repo_url, entry, entry_source, head: dict, engine: dict,
checks: Checks, surface: Surface, upstream: dict, live: dict,
rating: Rating, registry_rating: str, repo_ci: dict,
engine_compat: dict | None, checked_at: str
```
It returns the §6 JSON exactly, including
`"rating": {"registry": ..., "derived": ..., "reason": ..., "derived_at": checked_at}`
and `"health": checks.health`.

Badge mapping (exact):
- rating: live-verified → `✔ live-tested · <date>`, brightgreen; verified → `★ verified · <date>`, green; dry-run-verified → `◆ dry-run · <date>`, blue; community → `☆ community`, lightgrey; health failing → `✘ <first failing check>`, red; health unknown → `? check pending`, lightgrey.
- `<date>` is `checked_at[:10]`.
- live: valid → `<date>`, blue; stale → `stale <date>`, lightgrey; legacy → `legacy <date>`, lightgrey; missing → `—`, lightgrey.
- upstream: behind → `<latest_tag> ↑`, yellow; current → `current`, brightgreen; untracked → `untracked`, lightgrey; error → `error`, lightgrey.

- [ ] **Step 4: Run to verify pass**

Run: `python -m pytest tests/test_status.py tests/test_badges.py -q`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/fleet/status.py scripts/fleet/badges.py tests/test_status.py tests/test_badges.py
git commit -m "feat(fleet): status schema and honest badge payloads"
```

---

### Task 5: GitHub client, engine resolution, upstream state

**Files:**
- Create: `scripts/fleet/github.py`, `scripts/fleet/engine.py`, `scripts/fleet/upstream.py`
- Test: `tests/test_upstream.py`, `tests/test_engine.py`

**Interfaces:**
- Produces: `GitHub(token=None)` with `get(path)`, `get_optional(path)`, `latest_release(repo)`, `release(repo, tag)`, `tags(repo)`, `repo(repo)`, `default_branch_head(repo)`, `check_runs(repo, sha)`.
- Produces: `select_asset(release: dict, version: str | None = None) -> dict` — for a pinned version, the exact `oxo-flow-v{version}-x86_64-unknown-linux-gnu.tar.gz`; for latest, the exact `oxo-flow-latest-x86_64-unknown-linux-gnu.tar.gz`; reject names containing `-web-` or not starting `oxo-flow-`.
- Produces: `resolve(gh, tag: str | None) -> dict` (version, asset URL, digest), `download(url, dest: Path, token=None, expected_sha256=None) -> Path` (verifies the digest when supplied), `extract_engine(tar_path, dest) -> Path`, `parse_engine_version(output: str) -> str`; the caller checks `--version` equals the requested version.
- Produces: `upstream_state(pinned_tag, pinned_sha, latest_tag, head_sha) -> str` returning `current|behind|ahead|untracked|error`, handling semver tags, `main@<sha>`, bare hex, and branch names by comparing `pinned_sha` with `head_sha`.
- Produces: `check_upstream(gh: GitHub, source: dict, checked_at: str) -> dict` including `pushed_at` and `license`, with `license_drift` computed against the registry's `upstream_license` when available; self-sourced originals (`source.url == repo_url`) return `untracked`.

- [ ] **Step 1: Write the failing tests**

```python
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

def test_select_asset_rejects_web_and_picks_exact():
    release = {"tag_name": "v0.31.0", "assets": [
        {"name": "oxo-flow-web-v0.31.0-x86_64-unknown-linux-gnu.tar.gz"},
        {"name": "oxo-flow-latest-x86_64-unknown-linux-gnu.tar.gz"},
        {"name": "oxo-flow-v0.31.0-x86_64-unknown-linux-gnu.tar.gz"}]}
    asset = select_asset(release, "0.31.0")
    assert asset["name"] == "oxo-flow-v0.31.0-x86_64-unknown-linux-gnu.tar.gz"

def test_extract_engine(tmp_path):
    import tarfile
    binary = tmp_path / "oxo-flow"
    binary.write_text("#!/bin/sh\necho 'oxo-flow 0.31.0'\n")
    binary.chmod(0o755)
    tar = tmp_path / "engine.tar.gz"
    with tarfile.open(tar, "w:gz") as tf:
        tf.add(binary, arcname="oxo-flow")
    out = extract_engine(tar, tmp_path / "out")
    assert out.name == "oxo-flow"
    assert out.stat().st_mode & 0o111
```

`check_upstream` tests use a fake object with the same methods (no network):
```python
class FakeGH:
    def latest_release(self, repo): return {"tag_name": "v3.28.1"}
    def tags(self, repo): return ["3.28.0", "3.28.1"]
    def repo(self, repo): return {"archived": False, "license": {"spdx_id": "MIT"}}
    def default_branch_head(self, repo): return "c" * 40
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_upstream.py tests/test_engine.py -q`
Expected: FAIL — modules missing.

- [ ] **Step 3: Implement**

`github.py`: `urllib.request` with headers `Accept: application/vnd.github+json`, `User-Agent: oxo-flow-community-fleet`, `Authorization: Bearer <token>` when present; 30 s timeout; one retry on HTTP 5xx. The caller passes `FLEET_TOKEN` for cross-repo reads; never `GITHUB_TOKEN` for other repositories. Map 404 to `None` in `get_optional`. `default_branch_head` uses `/repos/{repo}/commits?per_page=1`.

`engine.py`: `resolve(gh, tag=None)` uses `latest_release` or `release(repo, tag)`; `select_asset` applies the exact-name rule; `download` verifies `expected_sha256` (GitHub's asset `digest` when present, else the caller's recorded sha); extract with `tarfile`, find the file named `oxo-flow` (or `oxo-flow/oxo-flow`), `chmod 0o755`; assert `--version` equals the requested version.

`upstream.py`: semver tags strip a leading `v` and compare `packaging.version.Version`. Non-semver tags (`main`, `main@<sha>`, bare hex, branch names) compare `pinned_sha` with `head_sha`; `untracked` when neither a tag nor a SHA comparison is possible. `check_upstream` also returns `pushed_at` and the upstream license, and sets `license_drift` when the registry's `upstream_license` differs. Self-sourced originals short-circuit to `untracked`. `check_upstream` returns:
```python
{"repo": source["repo"], "pinned_tag": ..., "pinned_sha": ...,
 "latest_tag": ..., "state": ..., "archived": ..., "pushed_at": ...,
 "license": ..., "license_drift": false, "checked_at": checked_at}
```
Catch exceptions and return `state: "error"` with `detail`.

- [ ] **Step 4: Run to verify pass**

Run: `python -m pytest tests/test_upstream.py tests/test_engine.py -q`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/fleet/github.py scripts/fleet/engine.py scripts/fleet/upstream.py tests/test_upstream.py tests/test_engine.py
git commit -m "feat(fleet): GitHub client, engine release resolution, upstream state"
```

---

### Task 6: `fleet_status.py` CLI — verify, aggregate, publish

**Files:**
- Create: `scripts/fleet_status.py`, `scripts/fleet/publish.py`, `scripts/fleet/registry.py`, `scripts/fleet/attestations.py`, `scripts/fleet/security.py`
- Test: `tests/test_cli.py`, `tests/test_attestations.py`, `tests/test_registry_sync.py` (registry load only in this task)

**Interfaces:**
- Produces CLI subcommands (invoked as `python -m scripts.fleet_status ...`):
  - `verify --name --repo-dir [--entry] --engine-bin --out --head-sha [--head-ref] [--repo-url] [--compat-engine-bin]`
  - `aggregate --registry --verdicts DIR --out DIR [--attestations FILE] [--generated-at ISO] [--engine-json FILE] [--upstream-fixtures FILE] [--policy shadow|active]`; cross-repo reads use `FLEET_TOKEN` from the environment.
  - `publish --status-dir DIR --branch status --message STR [--token TOKEN]`
- Produces `publish_status_tree(status_dir, branch, message, token=None, force=True)` and `auth_header(token) -> str` in `scripts/fleet/publish.py` (a `git worktree`-based helper reused by the bench publisher in Task 14).
- Produces `load_registry(path)`, `repo_slug(repo_url)`, `valid_attestation(att, name, surface)`, `validate_name(name)`, `validate_repo_url(url)`, and the testable functions `run_verify(...)` / `run_aggregate(...)` that the CLI wraps.
- `run_verify(name, repo_dir, entry=None, engine_bin, head_sha, head_ref="main", repo_url=None, compat_engine_bin=None) -> dict`.
- `run_aggregate(registry_path, verdicts_dir, out_dir, attestations_path=None, generated_at=None, engine_json=None, upstream_fixtures=None, policy="shadow", gh=None) -> dict`.
- Verdict JSON is the input to `aggregate`; `aggregate` writes `fleet.json`, `status/<name>.json`, `badges/<name>-{rating,live,upstream}.json`.

- [ ] **Step 1: Write failing tests**

- `verify` with the fake engine produces a verdict with `checks.health == "ok"` and a `surface.hash`.
- `verify` resolves `entry` from `metadata.json` or the convention when `--entry` is omitted and records the source; a `--entry` that does not exist falls through to the convention (circrna/venus shapes: root `circrna.oxoflow`, no metadata `entry`). Only a repo with no resolvable entry yields `checks.health == "unknown"` and `head.metadata_valid == false`.
- `verify` validates identity fields: a metadata missing `title`, `description`, `origin`, or `repo_url` yields `head.metadata_valid == false` and `health: "unknown"`; a `name` not matching `^oxo-flow-[a-z0-9-]+$` or a non-GitHub `repo_url` is rejected before any clone/page write.
- `aggregate` with two fixture verdicts produces two entries, three badge files per entry, and `fleet.json` with `entries` length 2.
- `aggregate` with one `failing` and one `ok` verdict still writes both entries (partial fleet).
- `aggregate` with a registry entry that has **no verdict file** still writes that entry with `health: "unknown"`, `surface: null`, and the registry rating preserved.
- `aggregate` records `repo_ci` from the injected fake GitHub client: `pass`, `fail`, `pending` (queued/in_progress), and `unknown` on API error.
- A verdict with `health: unknown` keeps the registry rating.
- `publish` in a temp git repo creates branch `status` with the tree, removes files deleted from the status tree on a second publish, and skips the commit when the tree is unchanged (no empty commit, exit 0).
- `publish` with `force=True` keeps the branch at exactly one commit after repeated publishes; `auth_header(token)` returns a Basic header suitable for git `http.extraheader`.
- `valid_attestation` rejects a surface mismatch.

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_cli.py -q`
Expected: FAIL — module missing.

- [ ] **Step 3: Implement**

`verify`:
1. Validate `name` and `repo_url` with `security.validate_name` /
   `security.validate_repo_url` before touching the repo; a failure is a hard error
   (never a status entry for an unsafe path).
2. Read `metadata.json` when present. Resolve the entry:
   - if `--entry` exists **and the file exists**, use it (`entry_source: cli`);
   - else `metadata.entry` if present and the file exists (`metadata`);
   - else `main.oxoflow` → first root `*.oxoflow` → first `workflow/*`
     (`convention`).
   A `--entry`/metadata entry that does not exist falls through to the convention
   instead of producing a false `unknown` (this is the circrna/venus case).
3. Validate identity: `name`, `title`, `description`, `origin`, `repo_url` (and
   `entry` when declared) must be present and non-empty; otherwise write a verdict with
   `head.metadata_valid: false`, `checks.health: "unknown"`, and stop.
4. `surface = compute_surface(repo_dir)`.
5. `checks = run_checks(repo_dir, entry, engine_bin)`; infrastructure exceptions stay
   `unknown` inside the runner (Task 2).
6. Live in Phase 1: `{"state": "missing", "evidence": None}`.
7. Write verdict:
```json
{"schema_version": 1, "name": ..., "repo_url": ..., "entry": ...,
 "entry_source": ..., "head": {"sha": ..., "ref": "<head_ref>", "metadata_valid": true},
 "engine": {"version": ...}, "checks": {...}, "surface": {...},
 "info": {"rule_count": ...}}
```
`repo_url` is read from `metadata.json` when present; otherwise `--repo-url` is
required. `head_ref` defaults to the current branch from
`git -C <repo> symbolic-ref --short HEAD`, falling back to `--head-ref`/`main`.

`aggregate`:
1. Load registry by name; load verdicts; load `--engine-json`
   (`{"version": ..., "asset_sha256": ...}`) for the fleet/entry engine payload.
2. For **every registry entry**: use the verdict when present; otherwise synthesize a
   verdict with `Checks(validate/lint/dry_run = unknown)`, `surface=None`, and
   `head.metadata_valid=None`. A missing verdict never drops the entry from the fleet.
3. Load upstream from `--upstream-fixtures` (a JSON map name→upstream dict) or default
   `{"state":"untracked"}` in Phase 1.
4. `repo_ci`: when a GitHub client is injected (`gh`, built from `FLEET_TOKEN`), call
   `gh.check_runs(repo_slug(entry["repo_url"]), verdict.head.sha)`; map
   `success→pass`, `failure/timed_out/cancelled→fail`, `queued/in_progress→pending`,
   API error→`unknown`. Without a client, `unknown`. The CLI constructs
   `GitHub(os.environ.get("FLEET_TOKEN"))` when the env var is set.
5. Rating: if no attestation/evidence, `derive_rating` with `maintainer=None` →
   `community`; `health: unknown` keeps the registry rating. In Phase 1, set
   `rating.registry` from the registry and `rating.derived` from the policy; badges use
   `registry` while policy is `shadow` (Phase 1 default), so the public claim does not
   change.
6. Write files, sorted names.

`publish` (`scripts/fleet/publish.py`): use `git worktree` in the current repository so
the caller's `origin` and credentials are preserved:
1. `git fetch origin <branch>` (ignore "couldn't find remote ref" when the branch is new).
2. `git worktree add --detach <tmp> HEAD`.
3. In `<tmp>`: if `origin/<branch>` exists, `git checkout -B <branch> origin/<branch>`;
   else `git checkout --orphan <branch>`.
4. **Clear the worktree before copying** (`git rm -rf .` / delete all tracked and
   untracked files except `.git`) so entries removed from the fleet do not leave stale
   status/badge files.
5. Copy the status tree. If `git status --porcelain` is empty, skip the commit and push
   and exit 0 (no empty commit).
6. Commit with
   `git -c user.name=oxo-flow-bot -c user.email=bot@oxo-flow-community.invalid commit -m <message>`.
7. Push `HEAD:<branch>`. When `force=True` and the remote branch existed at fetch time,
   push with `--force-with-lease=<branch>:<fetched-sha>`; when it is new, push plainly.
   Retry up to 3 times on non-fast-forward by re-fetching/rechecking-out. When `token`
   is supplied (bench server), add
   `-c http.https://github.com/.extraheader="AUTHORIZATION: basic <base64(x-access-token:TOKEN)>"`.
   Remove the worktree in a `finally`.
Tests initialize a bare repo as `origin`, a working repo with an initial commit, and run
`publish_status_tree`; assert the branch has exactly one commit, a removed file is gone
after republish, and an unchanged tree skips the commit.

- [ ] **Step 4: Run to verify pass**

Run: `python -m pytest tests/test_cli.py tests/test_attestations.py -q`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/fleet_status.py scripts/fleet/publish.py scripts/fleet/registry.py scripts/fleet/attestations.py scripts/fleet/security.py tests/test_cli.py tests/test_attestations.py
git commit -m "feat(fleet): verify/aggregate/publish CLI and status tree"
```

---

### Task 7: Fleet workflow (single-entry dispatch, dry-run supported)

**Files:**
- Create: `.github/workflows/fleet.yml`
- Test: `tests/test_docs.py` (YAML parses; required keys present)

**Interfaces:**
- Inputs: `names` (comma-separated, empty = all), `dry_run` (boolean).
- Jobs: `plan`, `verify` (matrix), `aggregate`.
- Outputs: status branch (unless dry-run) and an uploaded `status-out` artifact.
- Produces `build_plan(registry, names, engine_bin, engine_dir) -> dict` in `scripts/fleet_status.py` (Task 16 adds `compat`, `latest`, `pinned_bins`).

- [ ] **Step 1: Write the failing YAML test**

```python
def test_fleet_workflow_shape():
    wf = yaml.safe_load(pathlib.Path(".github/workflows/fleet.yml").read_text())
    # PyYAML (YAML 1.1) parses the unquoted key `on` as boolean True.
    triggers = wf.get("on") or wf.get(True)
    assert "schedule" in triggers and "workflow_dispatch" in triggers
    assert {"plan", "verify", "aggregate"} <= set(wf["jobs"])
    assert wf["permissions"]["contents"] == "read"
    assert wf["jobs"]["aggregate"]["permissions"]["contents"] == "write"
    assert wf["jobs"]["aggregate"]["permissions"]["issues"] == "write"
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_docs.py -q`
Expected: FAIL — file missing.

- [ ] **Step 3: Implement the workflow**

- `on: schedule: [{cron: "17 5 * * *"}]`, `workflow_dispatch` with the two inputs; `concurrency: {group: fleet-status, cancel-in-progress: false}`.
- Top-level `permissions: {contents: read}`; only the aggregate job raises to
  `{contents: write, issues: write}`. Verify jobs hold no secrets.
- `plan` job: checkout, setup Python 3.12, `pip install -r requirements-fleet.txt`, run
  `python -m scripts.fleet_status plan --registry data/pipelines.json --out plan.json --names "${{ github.event.inputs.names }}"`
  (implement `plan` in this task), upload `plan.json` and engine artifact (the plan command downloads/extracts the latest engine into `engine/`), write `matrix` to `$GITHUB_OUTPUT` from `plan.json` with Python. Env: `FLEET_TOKEN: ${{ secrets.FLEET_TOKEN }}` (cross-repo reads; `GITHUB_TOKEN` cannot read other repos).
- `verify` job: `needs: plan`, `strategy.matrix: ${{ fromJson(needs.plan.outputs.matrix) }}`, `max-parallel: 4`, `continue-on-error: true`, `timeout-minutes: 30`, `permissions: {contents: read}`; download engine artifact; `git clone --depth 1` with `GIT_ALLOW_PROTOCOL=https` and `-c protocol.ext.allow=never`; run
  `python -m scripts.fleet_status verify --name ... --repo-dir "$RUNNER_TEMP/repo" --engine-bin engine/oxo-flow --head-sha "$(git -C "$RUNNER_TEMP/repo" rev-parse HEAD)" --out "verdicts/<name>.json"`; upload `verdict-<name>` artifact (path `verdicts/`).
- `aggregate` job: `needs: [plan, verify]`, `if: always()`, `permissions: {contents: write, issues: write}`, `timeout-minutes: 30`; download `verdict-*` with `merge-multiple: true` into `verdicts/`; download `plan.json`; run
  `python -m scripts.fleet_status aggregate --registry data/pipelines.json --verdicts verdicts --out status-out --engine-json plan.json --generated-at "$(date -u +%FT%TZ)"` with `FLEET_TOKEN` (`--engine-json` reads the `engine` object from the plan file); upload `status-out`; if not dry-run, run
  `python -m scripts.fleet_status publish --status-dir status-out --branch status --message "chore(status): fleet $(date -u +%F)"` with `GITHUB_TOKEN`. A failed verify job must not fail the workflow; the aggregate still runs.

`fleet_status.py plan`:
- Arguments: `--registry FILE --out FILE [--names a,b] [--engine-dir DIR] [--engine-bin PATH]`.
  `--engine-bin` is the offline/local rehearsal path; when absent, call
  `engine.resolve(gh, None)` (Task 5), download/extract into `--engine-dir`, run
  `--version`, verify the asset digest, and record it.
- Read registry; filter by `--names`; write `plan.json`:
```json
{"matrix": {"include": [{"name": ..., "repo_url": ..., "entry": ..., "engine_bin": "engine/oxo-flow"}]},
 "engine": {"version": "0.31.0", "asset": "...", "sha256": "..."}}
```
- **Do not synthesize `main.oxoflow`.** `entry` is the registry's `entry` when present,
  else an empty string; verify resolves from the cloned repo's `metadata.json` and the
  convention, and records the authoritative `entry_source`. This is what makes
  `circrna.oxoflow`/`venus.oxoflow` work.

- [ ] **Step 4: Run to verify pass**

Run: `python -m pytest tests/test_docs.py -q`
Expected: passed. Rehearse locally:
`python -m scripts.fleet_status plan --registry data/pipelines.json --out /tmp/plan.json --names oxo-flow-rnaseq --engine-dir /tmp/engine --engine-bin ~/.cargo/bin/oxo-flow`
(`--engine-bin` selects an offline engine and records its `--version`; without it the
command resolves and downloads the latest release).

- [ ] **Step 5: Commit**

```bash
git add .github/workflows/fleet.yml scripts/fleet_status.py tests/test_docs.py
git commit -m "feat(ci): fleet workflow with matrix verification and status publishing"
```

---

### Task 8: `/status/` page

**Files:**
- Create: `docs/status.md`, `docs/javascripts/status.js`
- Modify: `mkdocs.yml` (nav, `extra_javascript`, `exclude_docs`), `docs/stylesheets/extra.css`
- Test: `tests/test_docs.py`

**Interfaces:**
- Page mount: `<div id="ox-fleet" aria-live="polite">`.
- JS constants: `FLEET_URL` (raw `status/fleet.json`), `BENCH_URL` (phase 2).
- Renders: freshness banner (>26 h stale), table columns workflow/rating/checks/engine/upstream/live/checked.

- [ ] **Step 1: Write the failing doc tests**

```python
def test_status_page_mount_and_nav():
    page = pathlib.Path("docs/status.md").read_text()
    assert 'id="ox-fleet"' in page
    mk = pathlib.Path("mkdocs.yml").read_text()
    assert "status.md" in mk and "javascripts/status.js" in mk
    assert "superpowers/" in mk  # exclude_docs
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_docs.py -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

- `docs/status.md`: title `Status`, one paragraph explaining evidence freshness, the mount div, `<noscript>` fallback linking to the status branch.
- `status.js`: vanilla; `if (!document.getElementById("ox-fleet")) return;`; fetch `FLEET_URL` with `cache: "no-store"`; render a `<table>` with `textContent` (never `innerHTML` with data); stale banner when `Date.now() - Date.parse(generated_at) > 26h`; errors render "status unavailable — view the status branch".
- `mkdocs.yml`: add `- Status: status.md` under Project; add `javascripts/status.js` to `extra_javascript`; add
```yaml
exclude_docs: |
  superpowers/
```
- CSS: `.ox-status-table`, `.ox-status-stale`, `.ox-status-ok`, `.ox-status-bad`, responsive overflow.

- [ ] **Step 4: Verify**

Run: `node --check docs/javascripts/status.js && python -m pytest tests/test_docs.py -q && mkdocs build`
Expected: no output from `node --check`, tests pass, build succeeds.

- [ ] **Step 5: Commit**

```bash
git add docs/status.md docs/javascripts/status.js docs/stylesheets/extra.css mkdocs.yml tests/test_docs.py
git commit -m "feat(site): fleet status page with freshness banner"
```

---

### Task 9: Badge row tool (pilot)

**Files:**
- Create: `scripts/badge_row.py`
- Modify: `docs/about/workflow-repo-spec.md` (badge-row snippet), `scripts/README.md`
- Test: `tests/test_badge_row.py`

**Interfaces:**
- Produces: `render_block(name: str) -> str`, `update_readme(text: str, block: str) -> str`, CLI `--repo-dir --name [--write]`.
- Markers: `<!-- oxo-flow-badges:start -->` / `<!-- oxo-flow-badges:end -->`.

- [ ] **Step 1: Write failing tests**

```python
def test_insert_after_h1_when_markers_absent():
    text = "# oxo-flow-x\n\nBody\n"
    out = update_readme(text, render_block("oxo-flow-x"))
    assert out.startswith("# oxo-flow-x\n\n<!-- oxo-flow-badges:start -->")
    assert "Body" in out

def test_update_is_idempotent():
    once = update_readme("# t\n\nBody\n", render_block("n"))
    assert update_readme(once, render_block("n")) == once

def test_replaces_existing_block():
    old = "# t\n\n<!-- oxo-flow-badges:start -->\nold\n<!-- oxo-flow-badges:end -->\n\nBody\n"
    assert "old" not in update_readme(old, render_block("n"))
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_badge_row.py -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

Block content (exact URL base `https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/`):
```
<!-- oxo-flow-badges:start -->
[![oxo-flow](.../badges/<name>-rating.json&cacheSeconds=300)](https://oxo-flow-community.github.io/status/)
[![live](.../badges/<name>-live.json&cacheSeconds=300)](https://oxo-flow-community.github.io/status/)
[![upstream](.../badges/<name>-upstream.json&cacheSeconds=300)](https://oxo-flow-community.github.io/status/)
<!-- oxo-flow-badges:end -->
```
CLI `--write` updates `<repo-dir>/README.md`. No network, no PR creation in this task; the pilot PR is a manual maintainer action after the first status publish.

- [ ] **Step 4: Verify**

Run: `python -m pytest tests/test_badge_row.py -q`
Expected: 3 passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/badge_row.py docs/about/workflow-repo-spec.md scripts/README.md tests/test_badge_row.py
git commit -m "feat(fleet): README badge block tool and spec snippet"
```

- [ ] **Step 6: Pilot row (maintainer action, after the first status publish)**

```bash
git clone https://github.com/oxo-flow-community/oxo-flow-rnaseq /tmp/rnaseq-badge
python -m scripts.badge_row --repo-dir /tmp/rnaseq-badge --name oxo-flow-rnaseq --write
git -C /tmp/rnaseq-badge switch -c docs/oxo-flow-badges
git -C /tmp/rnaseq-badge add README.md
git -C /tmp/rnaseq-badge commit -m "docs: add oxo-flow status badges"
git -C /tmp/rnaseq-badge push -u origin docs/oxo-flow-badges
gh pr create --repo oxo-flow-community/oxo-flow-rnaseq --fill
```
This uses the maintainer's local `gh` auth (decision A); it is not run in CI. The
org-wide batch rollout is Phase 3 and is not part of this plan.

---

### Task 10: Phase 1 acceptance

**Files:**
- Create: `tests/test_integration.py`, `tests/fixtures/golden/fleet.json`
- Modify: `docs/about/curation.md` (status/freshness paragraph), `scripts/README.md` (fleet commands)
- Test: full suite + build + drift

- [ ] **Step 1: Update docs**

`curation.md`: add a short "Status and freshness" subsection linking `/status/` and stating that badges carry evidence dates; derived ratings are shown next to registry ratings during migration.

`scripts/README.md`: document `python -m scripts.fleet_status plan|verify|aggregate|publish`, the surface hash, and the `status` branch.

- [ ] **Step 2: Add the golden-file integration smoke**

`tests/test_integration.py` builds two mini repos in `tmp_path`, writes two verdicts
with fixed `checked_at`/`head.sha`, runs `run_aggregate` twice with a fixed
`generated_at`, and compares the normalized output tree against
`tests/fixtures/golden/fleet.json` (and the six badge files). Normalize only volatile
fields (`checked_at`, `derived_at`, `generated_at`) before comparing.

- [ ] **Step 3: Run all gates**

```bash
python -m pytest -q
python scripts/generate.py
git diff --exit-code -- docs/ data/ scripts/ ':!docs/assets/dag'
mkdocs build
node --check docs/javascripts/status.js
```
Expected: tests pass, no drift, build succeeds, JS parses.

- [ ] **Step 4: Local end-to-end rehearsal**

Run against the staged rnaseq clone with the local engine:
```bash
python -m scripts.fleet_status verify \
  --name oxo-flow-rnaseq --repo-dir ../staging/oxo-flow-rnaseq \
  --engine-bin ~/.cargo/bin/oxo-flow \
  --head-sha "$(git -C ../staging/oxo-flow-rnaseq rev-parse HEAD)" \
  --out /tmp/verdicts/oxo-flow-rnaseq.json
python -c 'import json; print(json.dumps({"version": "0.18.0", "asset_sha256": "local"}, indent=0))' > /tmp/engine.json
python -m scripts.fleet_status aggregate \
  --registry data/pipelines.json --verdicts /tmp/verdicts --out /tmp/status-out \
  --engine-json /tmp/engine.json --generated-at "$(date -u +%FT%TZ)"
python -m json.tool /tmp/status-out/fleet.json > /dev/null
```
Expected: one entry, three badge files, valid JSON. (`--entry` is intentionally omitted
to exercise metadata/convention resolution.)

- [ ] **Step 5: Commit**

```bash
git add docs/about/curation.md scripts/README.md
git commit -m "docs(governance): document fleet status and evidence freshness"
```

---

## Phase 2 — Full fleet

### Task 11: Registry metadata sync

**Files:**
- Create: `scripts/sync_registry.py`, `.github/workflows/sync-registry.yml`
- Modify: `scripts/regen-configs.py` (`COMMON_META` drops `rating`), `docs/about/workflow-repo-spec.md`
- Test: `tests/test_registry_sync.py`

**Interfaces:**
- Produces: `DERIVED_FIELDS`, `EDITORIAL_FIELDS`, `merge_metadata(entry: dict, metadata: dict) -> tuple[dict, list[str]]` (merged entry, warnings), CLI `--check`, `--write`, `--open-pr`, `--metadata-root DIR` (offline fixtures), `--registry`, `--repos` (JSON map name→dir), `--fleet-file FILE` (a `status/fleet.json` snapshot for active-mode ratings).
- Sync never deletes a field; missing derived fields produce `<field>: missing from metadata.json` warnings and preserve the registry value. Identity fields (`name`, `title`, `description`, `origin`, `repo_url`) missing or invalid mark the entry unsynced.
- The sync writes `repo_head: {"sha": ..., "ref": ...}` and `synced_at`; with `--fleet-file` and `policy: active`, it writes `rating` only when the fleet's `rating.derived` equals the entry's `approved_rating`.
- `validate_name`/`validate_repo_url` run before fetch/write; digest and PR-body cells are escaped.
- `apply_fleet_rating(registry_rating, derived, approved_rating, policy) -> str`: returns `derived` only when `policy == "active"` and `derived == approved_rating`; otherwise returns `registry_rating`.

- [ ] **Step 1: Write failing tests**

```python
def test_merge_updates_derived_and_preserves_editorial():
    entry = {"name": "x", "title": "old", "domain": "d", "tags": ["a"],
             "created": "2026-08-15", "rating": "verified"}
    meta = {"name": "x", "title": "new", "description": "d", "origin": "port",
            "domain": "other", "tags": ["b"], "created": "1999-01-01",
            "rule_count": 5, "tools": ["t"]}
    merged, warnings = merge_metadata(entry, meta)
    assert merged["title"] == "new" and merged["rule_count"] == 5
    assert merged["domain"] == "d" and merged["tags"] == ["a"]
    assert merged["created"] == "2026-08-15"
    assert warnings == []

def test_merge_preserves_missing_field():
    entry = {"name": "x", "tools": ["old"]}
    merged, warnings = merge_metadata(entry, {"name": "x"})
    assert merged["tools"] == ["old"]
    assert "tools: missing from metadata.json" in warnings

def test_merge_is_idempotent():
    entry = {"name": "x", "title": "old", "domain": "d"}
    meta = {"name": "x", "title": "new", "description": "d"}
    once, _ = merge_metadata(entry, meta)
    twice, warnings = merge_metadata(once, meta)
    assert twice == once
    assert warnings == []

def test_security_validators_reject_injection():
    assert validate_name("oxo-flow-rnaseq")
    assert not validate_name("../evil")
    assert validate_repo_url("https://github.com/o/r")
    assert not validate_repo_url("javascript:alert(1)//github.com/o/r")
    assert not validate_repo_url("ext::sh -c 'id' github.com/o/r")

def test_fleet_rating_only_on_approved_match():
    assert apply_fleet_rating("verified", "community", "verified", "active") == "verified"
    assert apply_fleet_rating("verified", "community", "community", "active") == "community"
    assert apply_fleet_rating("verified", "community", "community", "shadow") == "verified"
```
Also assert `rating` is not copied from metadata.

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_registry_sync.py -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

`DERIVED_FIELDS = ("name","title","description","origin","engine","source","scope","excluded","tools","rule_count","installation","license","upstream_license","repo_url","entry")` — note it does **not** include `coverage`.
`EDITORIAL_FIELDS = ("domain","tags","created","coverage","quickstart","quickstart_note","fidelity_md","compute","flow_views","workflowhub","not_applicable")`.

Metadata fetch: raw URL `https://raw.githubusercontent.com/{owner}/{repo}/{sha}/metadata.json`; SHA and default branch from `GitHub.default_branch_head` / `repo`. Validate `name` and `repo_url` with `scripts.fleet.security` before fetching, writing, or generating pages. Offline `--metadata-root` reads `<root>/<name>/metadata.json`.

Each synced entry records `repo_head: {"sha": <head>, "ref": <default-branch>}` and
`synced_at: <UTC date>`. When `--fleet-file` is provided and the attestations policy is
`active`, write `rating` only when the fleet's `rating.derived` equals the entry's
`approved_rating`; otherwise leave the registry rating and list the mismatch in the PR
body.

When changed and `--write`: write `data/pipelines.json`, run `python scripts/generate.py`, keep both in the PR. `--open-pr` is idempotent: it force-updates branch `bot/registry-sync`; if an open PR exists for that head, it updates the title/body (escaped cells); if there is no diff, it closes its own PR. Use `GH_TOKEN=$SYNC_TOKEN` with `gh pr create/edit/list`; never push directly to `main`.

Workflow `sync-registry.yml`: daily 06:30 UTC + dispatch; `permissions: contents: write, pull-requests: write`; checkout; setup Python; `pip install -r requirements-fleet.txt`; fetch the latest status snapshot with `git fetch origin status && git show origin/status/fleet.json > /tmp/fleet.json || echo '{}' > /tmp/fleet.json`; run
`python -m scripts.sync_registry --registry data/pipelines.json --fleet-file /tmp/fleet.json --open-pr`; env `SYNC_TOKEN`, `FLEET_TOKEN`, `GITHUB_TOKEN`.

Modify `COMMON_META` to remove `rating` (keep `created`, `domain`, `tags`; they remain repo self-description). Update the spec page to state the ownership split.

- [ ] **Step 4: Verify**

Run: `python -m pytest tests/test_registry_sync.py -q`
Expected: all passed. Offline smoke:
`python -m scripts.sync_registry --registry data/pipelines.json --metadata-root ../staging --check`
Expected: lists drift or "no drift"; no network.

- [ ] **Step 5: Commit**

```bash
git add scripts/sync_registry.py scripts/regen-configs.py .github/workflows/sync-registry.yml docs/about/workflow-repo-spec.md tests/test_registry_sync.py
git commit -m "feat(governance): idempotent metadata-to-registry sync with bot PR"
```

---

### Task 12: Attestations, shadow mode, derived-rating consumption

**Files:**
- Create: `data/attestations.json` (generated seed), `scripts/fleet/attestations.py` (extend), `scripts/fleet_status.py` (`seed-attestations`, aggregate integration)
- Test: `tests/test_attestations.py`

**Interfaces:**
- `seed_attestation(name, origin, registry_rating, surface, reviewed_at, reviewed_commit) -> dict` implementing the migration table; `legacy_live` for live-verified entries; the attestation records `reviewed_commit`.
- CLI `seed-attestations --registry --download-root DIR --out FILE [--verify-head]`: clones every entry fresh at its default-branch head into `--download-root` (never reuses stale staging) and, with `--verify-head`, aborts if a clone's `HEAD` does not equal the remote default-branch head.
- Aggregate reads `policy` and `approved_rating`: badges use `derived` only when `policy == "active"`; otherwise `registry`.

- [ ] **Step 1: Write failing tests**

```python
def test_seed_table_roles():
    commit = "a" * 40
    assert seed_attestation("oxo-flow-rnaseq", "port", "verified", surface, "2026-12-11", commit)["maintainer"] == "community-team"
    assert seed_attestation("oxo-flow-erv", "port", "dry-run-verified", surface, "2026-12-11", commit)["review"] is None
    assert seed_attestation("oxo-flow-venus", "original", "community", surface, "2026-12-11", commit)["maintainer"] == "author"
    assert seed_attestation("oxo-flow-circrna", "original", "live-verified", surface, "2026-12-11", commit)["review"] == "maintainer"

def test_live_verified_seed_has_legacy_marker():
    seeded = seed_attestation("oxo-flow-mag", "port", "live-verified", surface, "2026-12-11", "a" * 40)
    assert seeded["legacy_live"]["note"]
    assert seeded["reviewed_commit"] == "a" * 40

def test_approved_rating_equals_registry_in_shadow():
    seeded = seed_attestation("oxo-flow-venus", "original", "community", surface, "2026-12-11", "a" * 40)
    assert seeded["approved_rating"] == "community"
    assert seeded["maintainer"] == "author"
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_attestations.py -q`
Expected: FAIL.

- [ ] **Step 3: Implement the seed and integration**

- Seed the agreed table (23 ★/✔ ports → community-team/fidelity; `erv` → community-team/no review/dry-run-verified; `circrna` → community-team/maintainer; `venus`/`immune-repertoire` → author; external-hosted ports team).
- **Do not seed from the stale `../staging` clones.** Run
  `python -m scripts.fleet_status seed-attestations --registry data/pipelines.json --download-root /tmp/seed-repos --out data/attestations.json --verify-head`
  once; it clones every entry at its current default-branch head, aborts if a clone HEAD
  differs from the remote head, and records `reviewed_commit`. The staging clones date
  from 2026-08 while live heads are 2026-10/11, so a staging-based seed would invalidate
  every attestation at fleet time.
- Inspect `data/attestations.json`: `policy: "shadow"`, 27 entries (or documented
  exceptions), every `surface_hash` equal to the current head surface. Commit it.
- Aggregate: compute `attested_surface_ok` from `valid_attestation`; `live_valid` from
  the evidence module (Task 15; before that, `False`); set `rating.registry`,
  `rating.derived`, `rating.reason`; badges use the `rating_badge(entry, policy)`
  effective rating (registry under shadow, derived under active).
- `sync_registry.py`: with `--fleet-file`, when `policy == "active"` and
  `approved_rating == derived`, write `rating`; otherwise leave it and surface the
  mismatch.

- [ ] **Step 4: Verify**

Run: `python -m pytest tests/test_attestations.py -q`
Expected: all passed. Inspect `data/attestations.json`: 27 entries or documented
exceptions, `policy: "shadow"`. Then verify binding for one entry:
```bash
python -m scripts.fleet_status verify --name oxo-flow-rnaseq --repo-dir /tmp/seed-repos/oxo-flow-rnaseq --engine-bin ~/.cargo/bin/oxo-flow --head-sha "$(git -C /tmp/seed-repos/oxo-flow-rnaseq rev-parse HEAD)" --out /tmp/seed-verdict.json
python - <<'EOF'
import json
v = json.load(open("/tmp/seed-verdict.json"))
a = json.load(open("data/attestations.json"))["entries"]["oxo-flow-rnaseq"]
assert v["surface"]["hash"] == a["surface_hash"], (v["surface"]["hash"], a["surface_hash"])
print("surface binding OK")
EOF
```

- [ ] **Step 5: Commit**

```bash
git add data/attestations.json scripts/fleet/attestations.py scripts/fleet_status.py scripts/sync_registry.py tests/test_attestations.py
git commit -m "feat(governance): surface-bound attestations and shadow rating migration"
```

---

### Task 13: Upstream digest

**Files:**
- Modify: `scripts/fleet/upstream.py` (digest markdown), `scripts/fleet_status.py` (`digest`), `.github/workflows/fleet.yml` (digest step), `scripts/fleet/github.py` (issue CRUD)
- Test: `tests/test_upstream.py`

**Interfaces:**
- `digest_markdown(fleet: dict) -> str`; `upsert_issue(gh, repo, label, title, body, transitions: list[str]) -> str`.
- `transitions(previous: dict | None, current: dict) -> list[str]` returns one line per entry whose upstream state moved to `behind` from `current` (or from absent).
- CLI `digest --fleet FILE --repo OWNER/REPO [--previous FILE] [--dry-run]`.

- [ ] **Step 1: Write failing tests**

```python
def test_digest_contains_all_entries_and_compare_links():
    md = digest_markdown({"entries": [{
        "name": "oxo-flow-rnaseq",
        "upstream": {"repo": "nf-core/rnaseq", "pinned_tag": "3.28.0",
                     "latest_tag": "3.28.1", "state": "behind"}}]})
    assert "oxo-flow-rnaseq" in md and "3.28.0" in md and "3.28.1" in md
    assert "compare/3.28.0...3.28.1" in md

def test_transitions_only_current_to_behind():
    prev = {"entries": [{"name": "a", "upstream": {"state": "current"}},
                        {"name": "b", "upstream": {"state": "behind"}}]}
    cur = {"entries": [{"name": "a", "upstream": {"state": "behind", "latest_tag": "2"}},
                       {"name": "b", "upstream": {"state": "behind", "latest_tag": "2"}}]}
    assert transitions(prev, cur) == ["a: current -> behind (2)"]

def test_upsert_issue_updates_existing_and_comments_on_transition():
    class FakeGH:
        def __init__(self):
            self.calls = []
            self.comments = []
        def list_issues(self, repo, label):
            return [{"number": 7, "body": "old"}]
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
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_upstream.py -q`
Expected: FAIL — `digest_markdown` missing.

- [ ] **Step 3: Implement**

Integrate upstream checking into `run_aggregate`: for every registry entry call
`check_upstream` (or read `--upstream-fixtures` for offline tests); a GitHub API error
becomes `state: "error"` in that entry, never a missing entry. Attach the result under
`upstream` in the status entry.

Digest table columns: workflow, source, pinned, latest, state, compare link, checked,
plus `pushed_at` and `license_drift` when present. Find the open issue with label
`upstream-digest` via `GET /repos/{repo}/issues?labels=upstream-digest&state=open`;
update if present, create otherwise. Body edits do not notify watchers, so post **one**
comment when `transitions()` reports a `current → behind` move (never per-entry issue
spam, never a comment for an unchanged state).

Add the digest step to `fleet.yml` aggregate (unless dry-run) with the job-level
permissions `{contents: write, issues: write}` and `FLEET_TOKEN` for reads; never rely
on a workflow-level `issues: write` because the aggregate job's permissions block
replaces it.

- [ ] **Step 4: Verify**

Run: `python -m pytest tests/test_upstream.py -q`
Expected: all passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/fleet/upstream.py scripts/fleet/github.py scripts/fleet_status.py .github/workflows/fleet.yml tests/test_upstream.py
git commit -m "feat(governance): upstream drift digest issue"
```

---

### Task 14: Bench heartbeat

**Files:**
- Create: `scripts/fleet/bench.py`, `scripts/live-test/publish-bench.py`
- Modify: `docs/status.md`, `docs/javascripts/status.js`, `docs/about/live-testing.md`
- Test: `tests/test_bench.py`

**Interfaces:**
- `build_heartbeat(*, now, host, engine, state, lanes, queue, disk_free_gb, load1) -> dict` (schema_version 1).
- `collect_state(runs_root: Path, running: list[dict], parked: set[str]) -> dict` with `lanes`, `queue` (names under `$RUNS_ROOT/repos/` minus running and parked — the harness's actual queue layout; there is no `queue.txt`), `disk_free_gb`, `load1`.
- `publish-bench.py --runs-root DIR --branch bench [--dry-run] [--host LABEL] [--engine VERSION]`; pushes `bench.json` at the branch root using `scripts/fleet/publish.py`.

- [ ] **Step 1: Write failing tests**

```python
def test_build_heartbeat_shape():
    h = build_heartbeat(now="2026-12-11T06:04:00Z", host="bench-1",
                        engine="0.31.0", state="online",
                        lanes=[{"repo": "oxo-flow-rnaseq", "rule": "salmon_quant"}],
                        queue=["oxo-flow-sarek"], disk_free_gb=42, load1=1.4)
    assert h["schema_version"] == 1
    assert h["heartbeat_at"] == "2026-12-11T06:04:00Z"
    assert h["lanes"][0]["repo"] == "oxo-flow-rnaseq"

def test_publish_bench_script_runs_directly():
    subprocess.run([sys.executable, "scripts/live-test/publish-bench.py", "--help"],
                   check=True, capture_output=True)

def test_collect_state_reads_logs_and_parked(tmp_path):
    runs = tmp_path / "runs"
    (runs / "logs").mkdir(parents=True)
    for name in ("r1", "r2", "r3"):
        (runs / "repos" / name).mkdir(parents=True)
    (runs / "logs" / "r1.log").write_text(
        "=== 2026-12-11T06:00:00Z run start ===\n"
        "Running: quantification::salmon_quant\n")
    state = collect_state(runs, running=[{"repo": "r1", "pid": 1}], parked={"r2"})
    assert state["lanes"][0]["repo"] == "r1"
    assert state["lanes"][0]["rule"] == "quantification::salmon_quant"
    assert state["queue"] == ["r3"]
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_bench.py -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

- `bench.py`: pure `build_heartbeat`; `collect_state(runs_root, running, parked)` reads `logs/<repo>.log` last `Running: ` line for the rule; `queue` is the names under `$RUNS_ROOT/repos/` minus running and parked (matching `queue-report.sh`/`lane-supervisor.sh`; no `queue.txt` exists); disk from `/data` if present else `/`; load from `os.getloadavg()[0]`.
- `publish-bench.py`: begins with `sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))` (it lives under `scripts/live-test/`, so a direct `python scripts/live-test/publish-bench.py` would not otherwise import `scripts.fleet`); discover running lanes via `pgrep -af 'wf-run.sh'` → `/proc/<pid>/cwd` basename; parked from `--park-file` (default `/tmp/parked.txt`); build JSON; read `BENCH_TOKEN` from the environment and call `publish_status_tree(..., token=BENCH_TOKEN, force=True)` (the bench server has no Actions checkout credentials).
- Status page: fetch `BENCH_URL` (raw `bench/bench.json`), render the bench panel; heartbeat older than 15 minutes → `bench offline`; missing file → `bench status unavailable`.
- `live-testing.md`: add the cron line
  `*/5 * * * * BENCH_TOKEN=... python3 /path/to/site/scripts/live-test/publish-bench.py --runs-root "$HOME/community-runs" --branch bench`
  and note the `BENCH_TOKEN` requirement. The script inserts the repo root into
  `sys.path` so its `scripts.fleet` imports work when run by cron (see Task 15).

- [ ] **Step 4: Verify**

Run: `python -m pytest tests/test_bench.py -q && node --check docs/javascripts/status.js && mkdocs build`
Expected: tests pass, JS parses, build succeeds. Dry-run:
`python scripts/live-test/publish-bench.py --runs-root /tmp/none --dry-run --host bench-test`
Expected: a valid JSON payload.

- [ ] **Step 5: Commit**

```bash
git add scripts/fleet/bench.py scripts/fleet/publish.py scripts/live-test/publish-bench.py docs/status.md docs/javascripts/status.js docs/about/live-testing.md tests/test_bench.py
git commit -m "feat(governance): bench heartbeat publisher and status panel"
```

---

### Task 15: Live evidence validation and publisher

**Files:**
- Create: `scripts/fleet/evidence.py`, `scripts/live-test/publish-evidence.py`
- Modify: `scripts/fleet_status.py` (aggregate uses evidence), `docs/about/live-testing.md`
- Test: `tests/test_evidence.py`

**Interfaces:**
- `evidence_relpath(surface: Surface) -> pathlib.Path` = `evidence/live/<version>-<hash-hex>.json`, where `<hash-hex>` is `surface.hash` without the `sha256:` prefix (no colon in file names).
- `load_live(repo_dir: Path, surface: Surface, attestation: dict | None) -> dict` returning `{"state": "valid|stale|legacy|missing", "evidence": ...}`.
- `build_evidence(*, surface, commit, engine, date, fixture, report_path, operator) -> tuple[dict, pathlib.Path]` writes the report copy (`...<hash-hex>.report.json`) and returns the evidence dict + report path.
- CLI `publish-evidence.py --repo-dir --commit --engine-version --report --date --operator [--push]`.

- [ ] **Step 1: Write failing tests**

```python
def test_valid_evidence_requires_matching_surface_and_report(tmp_path):
    repo = make_repo_with_evidence(tmp_path)  # writes evidence/live/<hash>.json + report
    live = load_live(repo, compute_surface(repo), None)
    assert live["state"] == "valid"

def test_surface_mismatch_is_stale(tmp_path):
    repo = make_repo_with_evidence(tmp_path)
    other = Surface(version=1, hash="sha256:" + "0" * 64, files=())
    assert load_live(repo, other, None)["state"] == "stale"

def test_legacy_marker_is_legacy(tmp_path):
    repo = make_mini_repo(tmp_path)
    surface = compute_surface(repo)
    att = {"surface_version": 1, "surface_hash": surface.hash,
           "legacy_live": {"date": "2026-08-27", "engine": "0.15.0",
                           "note": "pre-schema"}}
    assert load_live(repo, surface, att)["state"] == "legacy"

def test_tampered_report_hash_is_stale(tmp_path):
    repo = make_repo_with_evidence(tmp_path)
    report = next((repo / "evidence" / "live").glob("*.report.json"))
    report.write_text(report.read_text() + " ")
    assert load_live(repo, compute_surface(repo), None)["state"] == "stale"

def test_missing_engine_or_date_is_stale(tmp_path):
    repo = make_repo_with_evidence(tmp_path)
    evidence = next((repo / "evidence" / "live").glob("*.json"))
    data = json.loads(evidence.read_text())
    data.pop("engine")
    data.pop("date")
    evidence.write_text(json.dumps(data))
    assert load_live(repo, compute_surface(repo), None)["state"] == "stale"

def test_publish_evidence_script_runs_directly():
    subprocess.run([sys.executable, "scripts/live-test/publish-evidence.py", "--help"],
                   check=True, capture_output=True)
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_evidence.py -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

`load_live`:
1. Scan `evidence/live/*.json` (not only the current surface's path). If one matches
   `surface_version`/`surface_hash`, `exit == 0`, has non-empty `engine` and `date`, and
   its `report_sha256` matches the sibling report file → `valid`. Any evidence file whose
   surface does not match, or whose report/fields fail verification → `stale` (report
   the latest such evidence's date/engine). If no evidence file exists at all:
2. `legacy` when `attestation["legacy_live"]` and the attestation's surface matches.
3. Otherwise `missing`.
This makes a material surface change show `stale <date>`, not `—`.

`build_evidence`: copy the report to the sibling `.report.json` path, compute SHA-256,
write the evidence JSON (including `engine`, `date`, `commit`, `operator`), return both
paths. `publish-evidence.py` starts with a `sys.path.insert(0, ...parents[2])`
bootstrap (it lives under `scripts/live-test/`), writes the pair, creates branch
`evidence/<short-hash>`, commits, and with `--push` runs `git push -u origin <branch>`
and `gh pr create`. No push by default; the operator runs it explicitly.

Aggregate: pass the valid attestation; `live_valid = live["state"] == "valid"`. Status entry includes `live`.

- [ ] **Step 4: Verify**

Run: `python -m pytest tests/test_evidence.py -q`
Expected: all passed. Build a synthetic evidence pair in a temp clone and run `python -m pytest -q`; aggregate a verdict with it and assert `derived == "live-verified"` when the attestation is team/fidelity and checks pass.

- [ ] **Step 5: Commit**

```bash
git add scripts/fleet/evidence.py scripts/live-test/publish-evidence.py scripts/fleet_status.py docs/about/live-testing.md tests/test_evidence.py
git commit -m "feat(governance): surface-bound live evidence validation and publication"
```

---

### Task 16: Full fleet matrix and engine compatibility pins

**Files:**
- Create: `data/engine-compat.json`
- Modify: `scripts/fleet_status.py` (`plan` pins, `verify` second pass), `.github/workflows/fleet.yml` (all entries, timeouts), `tests/test_cli.py`, `tests/test_docs.py`
- Test: `tests/test_cli.py`, `tests/test_docs.py`

**Interfaces:**
- `engine-compat.json`:
```json
{"oxo-flow-rnaseq": {"engine": "0.21.1", "reason": "MultiQC chain regression", "issue": "Traitome/oxo-flow#..."}}
```
- `build_plan(registry, names, compat, latest, engine_bin, pinned_bins) -> dict` where `pinned_bins` maps version → binary path; matrix entries carry `engine_version` and `engine_compat_version`; `engine_versions` lists every version to download.
- `run_verify(..., compat_engine_bin: Path | None = None) -> dict`; the pinned engine controls `checks`, the latest engine adds `engine_compat.latest_state`.
- `plan` downloads each unique engine version into `engine/<version>/`.

- [ ] **Step 1: Write failing tests**

```python
def test_plan_includes_pin_and_latest(tmp_path):
    registry = [{"name": "x", "repo_url": "https://github.com/o/x"}]
    compat = {"x": {"engine": "0.21.1", "reason": "r", "issue": "i"}}
    plan = build_plan(registry, names=[], compat=compat, latest="0.31.0",
                      engine_bin="engine/oxo-flow",
                      pinned_bins={"0.21.1": "engine/0.21.1/oxo-flow"})
    include = plan["matrix"]["include"][0]
    assert include["engine_version"] == "0.21.1"
    assert include["engine_compat_version"] == "0.31.0"
    assert plan["engine_versions"] == ["0.31.0", "0.21.1"]

def test_pinned_engine_controls_health(tmp_path, fake_engine_pass, fake_engine_fail):
    verdict = run_verify("x", make_mini_repo(tmp_path), "main.oxoflow",
                         fake_engine_pass, "a" * 40,
                         compat_engine_bin=fake_engine_fail)
    assert verdict["checks"]["health"] == "ok"
    assert verdict["engine_compat"]["latest_state"] == "fail"

def test_plan_filters_names():
    registry = [{"name": "a", "repo_url": "https://github.com/o/a"},
                {"name": "b", "repo_url": "https://github.com/o/b"}]
    plan = build_plan(registry, names=["b"], compat={}, latest="0.31.0",
                      engine_bin="engine/oxo-flow", pinned_bins={})
    assert [e["name"] for e in plan["matrix"]["include"]] == ["b"]
```

- [ ] **Step 2: Run to verify failure**

Run: `python -m pytest tests/test_cli.py tests/test_docs.py -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

- Seed `engine-compat.json` from the pins recorded in the repo CI/README (rnaseq 0.21.1, sarek 0.31.0, others as documented); every pin has an issue.
- `plan`: unique versions = `latest` + all compat pins; resolve each with the exact asset
  rule (`select_asset(release, version)`), verify its digest and `--version`, and
  download/extract into `engine/<version>/oxo-flow`; upload the whole `engine/` directory
  as one artifact. Matrix entries carry `engine_bin: engine/<version>/oxo-flow` and
  `engine_compat_bin: engine/<latest>/oxo-flow` (empty when not pinned).
- `verify`: run checks with the pinned engine; if `engine_compat_bin` is provided, run
  validate/lint/dry-run again and record `latest_state` (`pass|fail|unknown`); `health`
  stays based on the pinned run. The per-command timeout is 300 s and the verify job has
  a 20-minute total budget under a 30-minute job timeout.
- Workflow: remove the single-name restriction; `max-parallel: 4`; `timeout-minutes: 30` on verify; aggregate always runs.
- Status page shows `engine_compat.latest_state` in the engine column (`0.21.1 (latest ✘)`), text only.

- [ ] **Step 4: Verify**

Run: `python -m pytest -q && mkdocs build`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add data/engine-compat.json scripts/fleet_status.py .github/workflows/fleet.yml tests/test_cli.py tests/test_docs.py docs/javascripts/status.js
git commit -m "feat(fleet): full matrix and engine compatibility pins"
```

---

## Final gate

### Task 17: Independent completion review

**Files:**
- No production files; fixes go into the files above.
- Evidence: test/build output, reviewer findings.

- [ ] **Step 1: Run the full verification suite**

```bash
python -m pytest -q
python scripts/generate.py
git diff --exit-code -- docs/ data/ scripts/ ':!docs/assets/dag'
mkdocs build
node --check docs/javascripts/status.js
python -c "import yaml; yaml.safe_load(open('.github/workflows/fleet.yml')); yaml.safe_load(open('.github/workflows/sync-registry.yml'))"
```
Expected: all pass, no drift.

- [ ] **Step 2: Dispatch a fresh independent reviewer**

Launch a new subagent (not the implementer) with the spec, this plan, and `git diff main...HEAD`. Brief:
- Audit against the spec's invariants (§4), failure semantics (§6/§9), security (§15), badge honesty (§11), and test coverage.
- Report findings by severity (CRITICAL/HIGH/MEDIUM/LOW), with file:line and a concrete failure scenario. No style nitpicks.

- [ ] **Step 3: Fix CRITICAL and HIGH findings, then re-run Step 1**

One commit per fix, body citing the finding. Re-dispatch only if a fix changes a public interface.

- [ ] **Step 4: Report to the maintainer**

Summarize: what shipped, the evidence (test/build commands and results), reviewer findings and dispositions, and any deferred items (Phase 3 onboarding, GitHub App upgrade, actual bench re-runs for `legacy_live` entries).

---

## Execution handoff

Phase 3 (self-service onboarding) is intentionally out of scope for this plan; the design's §14 is the input for a follow-up plan after Phase 2 has run for a week.

Each task commits independently. Phase 1 is expected to take the majority of the effort; Phase 2 tasks are additive and can be reviewed one by one.
