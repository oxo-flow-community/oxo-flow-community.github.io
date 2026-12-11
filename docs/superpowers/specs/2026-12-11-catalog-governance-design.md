---
title: Catalog governance and fleet status — design
date: 2026-12-11
status: historical design record (implemented 2026-12-11) — current docs: ../../about/architecture.md
---

# Catalog governance and fleet status

> **Historical design record.** This document captures the 2026-12-11 design
> and its pre-launch assumptions. For current behavior see
> [Architecture](../../about/architecture.md) and
> [Operating the catalog](../../about/operations.md). The implementation plan
> has been removed; git history preserves it.

## 1. Intent

The catalog today is honest but manual: ratings are hand-edited, live evidence is
collected in campaigns, upstream pins advance through hand-run "sync waves", and the
CI results of the 27 workflow repositories never reach the catalog. This design builds
a governance layer in which **every claim is evidence-derived, every badge expires
when its evidence stops applying, and the whole fleet's state is visible from one page
— at zero recurring cost.**

The target reader can answer four questions from one page and one badge row:

1. Does this workflow still validate against the released engine?
2. Is it behind its upstream source, and by how much?
3. When was it last live-tested, and which workflow surface did that evidence cover?
4. Why does it carry this rating?

The target maintainer is told about drift (upstream release, failing check, stale live
evidence, metadata mismatch) before a user notices it.

### Success criteria

- A workflow's badge changes only when the evidence behind it changes; no human edits
  a badge or a rating by hand.
- A material workflow change (rule command, config default, environment pin) invalidates
  live evidence automatically; a README or metadata edit does not.
- The fleet state (27 entries) is published at least daily, and the live-test bench
  heartbeat is at most 15 minutes old while the bench is online.
- A new community workflow can enter the catalog through a form and automated PR, not
  by learning the registry schema.
- Recurring cost stays at zero: GitHub-hosted Actions for public repositories, GitHub
  Pages, shields.io, and the existing community bench server.

## 2. Baseline

What exists in this repository today:

| Piece | Where | Behaviour |
|---|---|---|
| Registry | `data/pipelines.json` | 27 entries; hand-edited; duplicates each workflow repo's `metadata.json` |
| Derived page data | `data/configs.json`, `docs/assets/dag/*.svg` | Regenerated locally from staged clones (`scripts/regen-configs.py`), committed |
| Page generator | `scripts/generate.py` | Deterministic; CI fails on generated-file drift |
| PR gate | `.github/workflows/pr.yml` | `generate.py` + drift check + `mkdocs build` |
| Deploy gate | `.github/workflows/deploy.yml` | Drift check + engine spot-check on 3 repos + page-presence + live-200 poll |
| Workflow repo CI | each repo `.github/workflows/ci.yml` → `test/run.sh` | validate + lint + dry-run; result stays in that repo |
| WorkflowHub | `.github/workflows/workflowhub.yml` | Idempotent registration + commit-back mapping |
| Live evidence | `scripts/live-test/`, `skills/live-test/` | Manual campaign on the community bench server; verdicts land in prose, then in ratings by hand |
| Badges | `scripts/generate.py` `rating_badge()` | HTML badges on site pages only; no README badges, no machine-readable status |

Structural gap: `metadata.json` (per workflow repo) and `pipelines.json` (site) are two
hand-synced copies of the same facts. Ratings are a third hand-maintained truth.
Upstream `source.tag` / `source.sha` are a fourth.

## 3. Approaches considered

### Route 1 — central fleet control plane (chosen)

The site repository runs a scheduled fleet job that pulls every workflow repo at its
default-branch head, verifies it with the released engine, reads its live evidence and
its CI state, compares its upstream pin with the upstream's latest release, and writes
a machine-readable status branch. Badges and the status page are views of that branch;
registry drift is proposed as a bot PR.

- **Pros:** one place to audit; no changes to 27 CI files; cross-repo comparability;
  the catalog can show facts the per-repo view cannot (upstream lag, evidence age,
  fleet health); a reconciliation run makes missed events invisible-proof.
- **Cons:** freshness is bounded by the run cadence (daily) except for the bench
  heartbeat; the site repo is a single point of failure (mitigated by freshness
  banners and `workflow_dispatch`).

### Route 2 — federated self-publishing

Each workflow repo publishes its own status JSON and badges from its own CI, using a
shared reusable workflow; the site only aggregates.

- **Pros:** a repo can self-certify without the catalog.
- **Cons:** 27 repo surgeries; 27 status surfaces that can drift in wording and
  semantics; community repos outside the org are uncontrollable; no fleet audit.
  This converges on nf-core's current per-pipeline-check model, which is exactly what
  the catalog aims to surpass.

### Route 3 — pure event-driven

Workflow repos send `repository_dispatch` to the site on CI completion; no scheduled
reconciliation.

- **Pros:** push-level freshness.
- **Cons:** a lost event is invisible; still needs reconciliation; touches every repo.
  Worth adding later as an accelerator on top of Route 1, never as the foundation.

**Decision:** Route 1. Route 3 may be layered on later as an accelerator; the scheduled
run remains the source of truth.

## 4. Architecture

```
 workflow repos ── metadata.json ─────────────┐
      │        └─ evidence/live/*.json        │
      │                                       ├─ daily fleet job ──> status branch
 upstream repos ── GitHub API ────────────────┘         │                 │
                                                       │                 ├─> /status/ page (client fetch)
                                                       │                 └─> shields.io endpoint badges
                                                       │
                                                       └─ daily registry sync ──> bot PR ──> data/pipelines.json
                                                                                              └─> existing site CI

 bench server ── 5-minute heartbeat ──> bench branch ──> /status/ bench panel
```

Design invariants:

1. The fleet job never executes a workflow (`run`). It only clones, reads metadata,
   runs `validate` / `lint` / `dry-run`, and hashes the workflow surface. Live execution
   happens only on the community bench server.
2. The site build stays hermetic. Status data is fetched client-side from the status
   branch; no deploy is triggered by a status update.
3. Machine-derived facts flow one way: workflow repo → status → bot PR → registry →
   generated pages. Editorial facts (`domain`, `tags`, `created`, `quickstart_note`)
   are never overwritten by the sync.
4. A check that cannot run is `unknown`, never `fail`. Only a workflow's own failure
   reddens its badge.

## 5. Truth model and registry sync

Each workflow repo's `metadata.json` is authoritative for:
`name, title, description, origin, engine, source, coverage, scope, excluded, tools,
rule_count, installation, license, upstream_license, repo_url, entry` (entry defaults
to `main.oxoflow` when absent; see §9).

The site's `data/pipelines.json` remains the committed artifact the generator consumes
(hermetic builds), but its derived fields are machine-synced. Editorial fields remain
human-owned:

| Class | Fields | Owner |
|---|---|---|
| Derived | title, description, origin, engine, source, scope, excluded, tools, rule_count, installation, license, upstream_license, repo_url, entry | workflow repo `metadata.json` |
| Derived (fleet) | rating, `repo_head`, `synced_at` | fleet status |
| Editorial | name, domain, tags, created, coverage, quickstart, quickstart_note, fidelity_md, compute, flow_views, workflowhub, not_applicable | maintainers (PR review) |

`coverage` stays editorial: none of the staged `metadata.json` files carry it, and the
curated prose (`full-line` / `default-path`) is site content, not a repo fact.

`metadata.json` currently also carries `rating`, `domain`, `tags`, and `created`. For
catalog purposes those are **informational**: the sync never reads or writes them, and
the site registry's curation wins. `rating` in `metadata.json` is deprecated as catalog
truth; the catalog rating is derived (§8) and lives in `pipelines.json`. The repository
spec (`docs/about/workflow-repo-spec.md`) and `check_catalog_meta` are updated in the
same change that lands the sync.

Absent-field policy: the sync never deletes a registry field. When a derived field is
missing from `metadata.json`, the registry value is preserved and the entry carries a
`metadata_missing` warning in status. Required identity fields (`name`, `title`,
`description`, `repo_url`, `origin`, `entry`) missing or invalid set
`head.metadata_valid: false` and `health: unknown`; the entry is not synced.

`scripts/sync_registry.py`:

- fetches `metadata.json` at each repo's default-branch head (one clone or one API call
  per repo, reusing the fleet run's clones);
- compares the derived allowlist; writes a candidate registry and the generated pages
  (`scripts/generate.py` can regenerate pages without staging because configs/DAGs are
  unchanged);
- opens **one** bot PR when anything differs, titled
  `chore(registry): sync workflow metadata`, with a per-entry diff in the body;
- closes its own stale PR when the diff disappears; idempotent.

The PR must be opened with a fine-grained PAT (`SYNC_TOKEN`) or a GitHub App, because
PRs opened with the workflow `GITHUB_TOKEN` do not trigger the `pull_request` checks.
If the token is unavailable, the job fails with a clear message rather than pushing
directly to `main`.

## 6. Status schema (v1)

Status lives on an orphan `status` branch of this repository:

```
fleet.json                         aggregate, one entry per workflow
status/<name>.json                 full evidence for one workflow
badges/<name>-rating.json          shields.io endpoint schema
badges/<name>-live.json
badges/<name>-upstream.json
```

`status/<name>.json`:

```json
{
  "schema_version": 1,
  "name": "oxo-flow-rnaseq",
  "repo_url": "https://github.com/oxo-flow-community/oxo-flow-rnaseq",
  "entry": "main.oxoflow",
  "entry_source": "metadata",          // cli | metadata | convention | registry
  "head": {"sha": "…", "ref": "main", "metadata_valid": true},
  "checked_at": "2026-12-11T05:21:00Z",
  "engine": {"version": "0.31.0", "source": "release-latest", "asset_sha256": "…"},
  "engine_compat": {"pinned": "0.21.1", "latest_state": "fail",
                    "issue": "Traitome/oxo-flow#…", "checked_at": "…"},
  "checks": {
    "validate": {"state": "pass", "at": "…"},
    "lint": {"state": "pass", "errors": 0, "warnings": 253, "policy": "warnings-accepted"},
    "dry_run": {"state": "pass", "plan_lines": 2771, "at": "…"},
    "repo_ci": {"state": "pass", "url": "…", "sha": "…"}
  },
  "surface": {"version": 1, "hash": "sha256:…", "rule_count": 161},
  "upstream": {
    "repo": "nf-core/rnaseq",
    "pinned_tag": "3.28.0",
    "pinned_sha": "…",
    "latest_tag": "3.28.1",
    "state": "behind",
    "archived": false,
    "checked_at": "…"
  },
  "live": {
    "state": "stale",
    "evidence": {
      "surface_hash": "sha256:…",
      "commit": "…",
      "engine": "0.15.0",
      "date": "2026-08-27",
      "report_sha256": "…",
      "report_path": "evidence/live/…report.json"
    }
  },
  "rating": {
    "registry": "verified",
    "derived": "verified",
    "reason": "live evidence surface mismatch (0.31.0 era)",
    "derived_at": "…"
  },
  "health": "ok"
}
```

`health` is `ok | failing | unknown`:

- `failing` — a check the workflow controls failed (validate/lint error/dry-run).
- `unknown` — the fleet could not run the check (clone, engine download, timeout,
  GitHub API outage). Never demotes a rating.

`repo_ci` is **informational in v1**. It reports the workflow repo's own CI at the
checked head (`pass`, `fail`, `pending`, `unknown`) and links to it, but it never drives
`health` or the rating: that CI may use a different engine, config overrides, or extra
assertions the fleet deliberately does not replicate. A `pending` run is recorded as
pending, never assumed green. A repo with a consistently red own-CI gets a digest line
and is visible on the status page; promoting that signal into the rating is a later
policy change, not part of this design.

## 7. Surface hash — the evidence binding

Live evidence is bound to the workflow's **surface**, not to a commit, so cosmetic
commits (README, metadata, comments, formatting) do not invalidate a live run while a
real change does.

- `surface_version = 1`.
- Inputs, canonicalized (paths sorted):
  1. every `.oxoflow` file under the repo (rule commands, config defaults, includes,
     environment references). When the file is valid TOML, canonicalize through a TOML
     parser and re-serialize as sorted-key JSON — this normalizes comments, indentation,
     and spacing while preserving multi-line string content. If a file is not valid
     TOML, fall back to text normalization (strip trailing whitespace, comment-only
     lines, and blank-line runs) and record `text_fallback: true` in the manifest;
  2. every file under `envs/` (container/conda pins), **except** `README*` and `*.md`
     documentation files.
- Excluded: `README.md`, `metadata.json`, `NOTICE`, `LICENSE`, `test/`, `assets/`,
  `evidence/`, `.github/`.
- Engine output (`oxo-flow info --json`) is used for **display metadata** (rule count,
  tools, config table) only. It is deliberately **not** an input to the hash: an engine
  upgrade must never invalidate every workflow's live evidence, and `info` is not a
  stable cross-version contract (fields and tool listings have already changed between
  releases). The hash binds to the workflow source the maintainers wrote, not to what
  a particular engine derives from it.
- The result is `SHA-256` over a canonical manifest and is recorded as `surface.hash`
  with `surface.version`.

Invariants, enforced by tests:

- editing README/metadata/a comment, reindenting, or changing spacing around TOML keys
  does not change the hash (TOML-parseable files);
- changing a rule command, a config default, an include, or an environment pin does;
- the same inputs produce the same hash across machines and engine versions.

Bedrock: a live evidence file is valid only when its `surface_hash` and
`surface_version` equal the current ones **and** its report hash verifies. A change to
the surface definition bumps `surface_version` and forces re-verification.

## 8. Rating derivation

Ratings become an executable policy. Inputs are machine evidence plus explicit,
surface-bound attestations; no free-form rating edits.

`data/attestations.json` (in this repo, PR-reviewed):

```json
{
  "schema_version": 1,
  "policy": "shadow",
  "entries": {
    "oxo-flow-rnaseq": {
      "maintainer": "community-team",
      "review": "fidelity",
      "surface_version": 1,
      "surface_hash": "sha256:…",
      "reviewed_at": "2026-11-20",
      "reviewer": "…",
      "source": {"tag": "3.28.0", "sha": "…"},
      "approved_rating": "verified"
    }
  }
}
```

- `maintainer`: `community-team` | `author`. `community-team` means the
  oxo-flow-community maintainers — the people who review this catalog's PRs and run
  its CI/bench — take maintenance responsibility for the repository; it is **not** a
  GitHub team slug or an org role. Author-maintained workflows are community unless
  the community team explicitly attests them.
- `review`: `fidelity` (ports, rule-by-rule mapping reviewed) or `maintainer`
  (originals / community repos reviewed by the team). `verified` and above for a
  `port` **require** `review: fidelity`; `review: maintainer` is accepted only for
  originals. An attestation is valid only for the recorded surface hash.
- `approved_rating`: the machine-readable migration gate. The registry-sync bot may
  write a derived rating into `pipelines.json` only when the entry has an
  `approved_rating` equal to the derived value. A mismatch is surfaced on the status
  page and in the sync PR body, never silently applied: a new attestation must record
  the reviewed value (and a new `surface_hash` if the review was redone).
- `policy`: `shadow` keeps the registry rating untouched and only displays derived vs
  registry; `active` lets the sync consume `approved_rating`. Flipping the global flag
  is the deliberate end of the migration.
- `legacy_live` (optional): migration marker for a live-verified entry whose evidence
  predates the evidence schema: `{date, engine, note}`. It is invalidated by any
  surface change and replaced by a real evidence file on the next bench run; it is
  never displayed as fresh evidence.

### Migration seed (agreed 2026-12-11)

| Entries | maintainer | review | approved_rating |
|---|---|---|---|
| 23 ports currently ★ or ✔ | community-team | fidelity | current registry rating |
| `oxo-flow-erv` (◆) | community-team | — | dry-run-verified |
| `oxo-flow-circrna` (original, ✔) | community-team | maintainer | live-verified |
| `oxo-flow-venus`, `oxo-flow-immune-repertoire` (☆) | author | — | community |

Ports hosted under external organizations but produced by the community team
(`oxo-flow-clindet`, `oxo-flow-tcasia`, `oxo-flow-auto-sra-rnaseq-pipeline`) are
classified `community-team`; any exception is recorded explicitly rather than inferred.

Legacy live evidence: live-verified entries whose evidence predates the evidence schema
are seeded with `legacy_live` and keep their current rating during migration
(`approved_rating` equals the current registry value). The status page and the live
badge show `legacy <date>` and "re-test pending"; they are never shown as fresh
evidence. A material surface change invalidates a legacy claim immediately (the
attestation surface hash no longer matches), and the first bench re-run replaces the
legacy flag with a real evidence file.

Migration stays in `shadow` until every entry is seeded or intentionally classified;
the status page shows `derived` next to `registry` throughout. The flip to `active` is
a deliberate maintainer action.

Derivation, executed by the fleet aggregate:

```
if health == "failing":        rating = community, health overlay shown, reason = first failing check
elif health == "unknown":      rating = registry rating (last committed), health overlay shown
elif live valid:               rating = live-verified        # requires community-team + attested
elif attested and maintainer == "community-team": rating = verified
elif maintainer == "community-team": rating = dry-run-verified
else:                          rating = community
```

Live validity requires: checks pass, evidence surface hash matches, report hash
verifies, engine and date recorded. Evidence age is displayed but does not by itself
expire a rating; a surface change does.

## 9. Fleet verification workflow

`.github/workflows/fleet.yml` — daily at 05:17 UTC, plus `workflow_dispatch` (optional
`names` input for a single entry) and later `repository_dispatch` as an accelerator.

Credentials: the Actions `GITHUB_TOKEN` is scoped to this repository and cannot read
`Traitome/oxo-flow`, upstream repos, or the workflow repos. A fine-grained
`FLEET_TOKEN` with read-only public-repository access is used for every cross-repo API
read (engine release, upstream releases/tags, check-runs); it exists only in the
plan/aggregate jobs. Verify jobs hold no secrets and clone public repos with git.

Engine assets: select the exact `oxo-flow-v<tag>-x86_64-unknown-linux-gnu.tar.gz` (the
`latest` asset only when resolving latest), reject `-web-`/desktop assets, verify the
downloaded digest, and require the extracted binary's `--version` to equal the requested
version.

Jobs:

1. **plan** — read the registry; resolve the engine release once
   (`GET /repos/Traitome/oxo-flow/releases/latest`) and record tag, asset URL and
   digest; download the tarball once and upload it as an artifact; emit the matrix
   (`name`, `repo_url`, `entry`, pinned engine override).
2. **verify** (matrix, `max-parallel: 4`, `continue-on-error` at the job level):
   - shallow-clone the workflow repo at its default-branch head, read-only, with no
     secrets and a read-only `GITHUB_TOKEN`;
   - resolve the entry: `metadata.json.entry` if present, else the existing
     `workflow_file()` convention (`main.oxoflow` → first root `*.oxoflow` →
     `workflow/*`); record `entry_source` so a guess is visible;
   - read `metadata.json`; if absent/invalid → `health: unknown` with
     `metadata_valid: false`;
   - run **only the fixed triple** on the entry with the resolved engine:
     `validate`, `lint` (errors fail, warnings accepted), `dry-run` with the repo's
     declared sample group. The fleet never executes `test/run.sh` or any other
     repo-supplied shell: it is arbitrary code, the external repositories are not
     controlled by the team, and uniform checks are what make the fleet comparable.
     The repo's own CI remains its internal gate and is read via the API instead;
   - run `oxo-flow info --json` for display metadata, and compute the surface hash
     from the source files (§7);
   - record `repo_ci` state from the GitHub API (`commits/<sha>/check-runs`);
   - write `verdict.json` artifact; the job exits 0 unless the fleet infrastructure
     itself crashed.
3. **aggregate** — download verdict artifacts; collect each workflow repo's own CI
   check-runs at its verdict head SHA with `FLEET_TOKEN` (the `repo_ci` field);
   compute upstream state and derived ratings; write the status branch in one commit;
   update the upstream digest issue. Push with a concurrency group, retry on a
   non-fast-forward, and clear the worktree before copying so removed entries do not
   leave stale files.

Engine compatibility pins: `data/engine-compat.json` allows an entry to pin a specific
engine version with a reason and tracking issue (the existing docs show real cases:

```json
{"oxo-flow-rnaseq": {"engine": "0.21.1", "reason": "MultiQC chain regression", "issue": "Traitome/oxo-flow#…"}}
```

). Pinned entries are verified **twice**: the pin determines `health` and the rating
(the repo's declared compatibility), while a second `validate/lint/dry-run` against the
current release is recorded as `engine_compat.latest_state`. That second result is what
tells maintainers a pin is still needed or can be removed; it never demotes a rating by
itself. The initial `engine-compat.json` seed is derived from the pins already recorded
in each repo's CI/README (e.g. rnaseq 0.21.1, sarek 0.31.0) and confirmed by the
maintainer; every pin carries an upstream issue.

Failure semantics: per-entry failures are data, not CI failures. The workflow fails
only when the plan/aggregate infrastructure fails, so a broken pipeline cannot mask a
broken fleet. Each engine command has a 300 s timeout and the verify job a 20-minute
total budget under a 30-minute job timeout, so a hung check produces an `unknown`
verdict instead of a killed job with no verdict.

## 10. Upstream watch

`scripts/upstream_status.py`, run in the aggregate job:

- For each `source.repo`: `GET releases/latest`; fall back to tags (semver-sorted);
  fall back to the default-branch head commit.
- Compare with `source.tag` / `source.sha` using PEP 440 after stripping a leading
  `v`. States: `current`, `behind`, `ahead`, `untracked`, `error`.
- Record `archived`, `pushed_at`, and the upstream license; flag license drift against
  the registry.
- For commit-pinned sources, compare the pinned SHA with the default-branch head.
- Publish state in `status/<name>.json` and in `fleet.json`.

Notification: **one** rolling issue labelled `upstream-digest`, created if absent and
updated in place. Its body is a table of all entries: workflow, source, pinned,
latest, state, compare link, checked date. No per-repo issue spam. A state change from
`current` to `behind` posts exactly one comment (body edits do not notify watchers);
the body remains the daily record. Upstream bumps are never automatic — porting is
human work.

## 11. Badges

Each workflow repository README carries one delimited badge row:

```
<!-- oxo-flow-badges:start -->
[![oxo-flow](shields-url-rating)](site-status-url)
[![live](shields-url-live)](site-status-url)
[![upstream](shields-url-upstream)](upstream-compare-url)
<!-- oxo-flow-badges:end -->
```

The URLs are static; only the JSON behind them changes. Badge messages use the
**effective rating**: `rating.registry` while `policy: shadow`, `rating.derived` when
`policy: active`; `health: failing` overrides either with a red failure message. The
status entry carries both values.

| Badge | Label | Message / colour | Honesty rule |
|---|---|---|---|
| rating | `oxo-flow` | `★ verified · 2026-12-10` green; `✔ live-tested · 2026-08-27` brightgreen; `◆ dry-run` blue; `☆ community` lightgrey; `✘ validate failed` red | The date is the check date; a failure is red, never a stale green |
| live | `live` | `2026-08-27` blue; `stale 2026-08-27` lightgrey; `legacy 2026-08-27` lightgrey; `—` lightgrey | Stale and legacy evidence are visibly distinguishable from fresh evidence |
| upstream | `upstream` | `3.28.1 ↑` yellow; `current` brightgreen; `untracked` lightgrey | Never says "up to date" when no upstream comparison exists |

Badge JSON is shields' endpoint schema:

```json
{"schemaVersion": 1, "label": "oxo-flow", "message": "★ verified · 2026-12-10", "color": "green"}
```

URL shape:

```
https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/<name>-rating.json&cacheSeconds=300
```

Rollout (decided 2026-12-11): `scripts/badge_row.py` inserts or updates the delimited
block using the maintainer's local `gh` auth — one PR per repository in the org, opened
in a single batch. No long-lived org-wide token is created for this. For external
community repos, the snippet and URL template are documented in
`docs/about/workflow-repo-spec.md`; the site cannot push to them. Site pages keep their
existing HTML badges; the status page is the dynamic view.

## 12. Status page

`docs/status.md` plus `docs/javascripts/status.js` (vanilla, matching `catalog.js`),
added to `mkdocs.yml` navigation.

- Fetches `fleet.json` and `bench.json` from the raw branch URLs (CORS-enabled, CDN
  cached), renders the table client-side; no deploy on status change.
- Columns: workflow, rating (with reason tooltip), checks, engine, upstream, live
  evidence, last checked.
- Freshness banner: `generated_at` older than 26 hours → "fleet status is stale — last
  checked …"; bench heartbeat older than 15 minutes → "bench offline".
- Bench panel: state, heartbeat age, running lanes (repo + rule + progress), queue
  length, disk free.
- Link each row to its pipeline page and its `status/<name>.json`.
- `aria-live="polite"` for the freshness banner; status is conveyed by text, not colour
  alone. `<noscript>` fallback links to the raw status branch.
- Optional refresh every 5 minutes, paused when the tab is hidden.

## 13. Bench heartbeat and live evidence

### Heartbeat

The bench server pushes `bench.json` to an orphan `bench` branch every 5 minutes
(`scripts/live-test/publish-bench.py`, stdlib + `BENCH_TOKEN`):

```json
{
  "schema_version": 1,
  "heartbeat_at": "2026-12-11T06:04:00Z",
  "host": "bench-1",
  "engine": "0.31.0",
  "state": "online",
  "lanes": [{"repo": "oxo-flow-rnaseq", "rule": "quantification::salmon_quant", "started_at": "…"}],
  "queue": ["oxo-flow-sarek"],
  "disk_free_gb": 42,
  "load1": 1.4
}
```

Separate branch from `status` to avoid concurrent-writer races. The branch is
republished as a single commit (`git push --force-with-lease`) so 5-minute heartbeats do
not grow history. `BENCH_TOKEN` is a fine-grained PAT with `contents:write` on this
repository; the publisher injects it as a git HTTP auth header (the bench server has no
Actions checkout credentials). The heartbeat is operational state, not evidence; a
stale heartbeat is displayed as offline, never inferred as success.

### Live evidence

Evidence lives **in the workflow repository**, next to the workflow it describes:

```
evidence/live/<surface-hash>.json
evidence/live/<surface-hash>.report.json
```

Evidence JSON:

```json
{
  "schema_version": 1,
  "surface_version": 1,
  "surface_hash": "sha256:…",
  "commit": "…",
  "engine": "0.31.0",
  "date": "2026-12-10",
  "fixture": "test/fixtures",
  "exit": 0,
  "report_sha256": "…",
  "operator": "…"
}
```

The report is the engine's `.oxo-flow/reports/report-*.json` snapshot. The fleet
verifies the report hash and `exit == 0`; a missing or mismatched report means the
evidence does not count. The bench operator runs
`scripts/live-test/publish-evidence.sh` (local `gh` auth) to open the evidence PR; no
long-lived org-wide token is created in v1. Trust model: repository write access plus
PR review — no cryptographic signing in v1; signed evidence is a possible later
addition.

## 14. Self-service onboarding (phase 3)

- `.github/ISSUE_TEMPLATE/new-workflow.yml` (issue form): repo URL, maintainer handle,
  entry file, origin, domain, tags, license, confirmation that validate/dry-run pass.
- `.github/workflows/onboard.yml`, triggered only after a maintainer applies the
  `onboarding` label (so arbitrary issue text cannot trigger a run):
  - clone the public repo over HTTPS at its default-branch head;
  - read `metadata.json`; run `validate` + `dry-run` (parse only — never `run`);
  - generate the registry entry, an attestation stub with `maintainer: author`, and a
    PR; comment the verdict on the issue;
  - on merge, the existing WorkflowHub registration job runs; badge endpoints light up
    on the first fleet pass.
- For external repos, the PR includes the badge-row snippet; the fleet verifies them
  the same way.

## 15. Security

- `SYNC_TOKEN`: fine-grained PAT, this repository only, contents + pull requests write
  (registry-sync bot PR).
- `BENCH_TOKEN`: this repository only, contents write (bench heartbeat branch).
- `FLEET_TOKEN`: fine-grained PAT with read-only public-repository access, used for
  cross-repo API reads in plan/aggregate; the Actions `GITHUB_TOKEN` cannot read other
  repositories. It is never exposed to verify jobs.
- Workflow-repo writes (badge rows, live evidence PRs) use the maintainer's local `gh`
  auth through the two scripts in §11/§13; **no long-lived token spans the org in v1**.
  A GitHub App installed on the org is the documented upgrade path if live-testing
  becomes high-frequency enough to justify it.
- No workflow executes untrusted workflow code: `run` is never invoked in CI, and
  repo-supplied scripts (`test/run.sh` included) are never executed by the fleet —
  only the fixed validate/lint/dry-run/info commands. The bench executes workflows
  only on the community server under maintainer control.
- Verify matrix jobs hold no secrets and a read-only token; write credentials live only
  in the aggregate/publish jobs.
- Onboarding is label-gated; fork PRs never receive secrets; `pull_request_target` is
  not used.
- Status JSON contains public data only; the bench host is a label, never credentials
  or addresses.
- All subprocess calls use argument arrays (no shell interpolation of repo names/URLs).
  `name` must match `^oxo-flow-[a-z0-9-]+$` and equal the repository name; `repo_url`
  must match `^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$`. Validation runs
  in verify, sync, and onboarding before any clone or page write. Clones run with
  `GIT_ALLOW_PROTOCOL=https` and `-c protocol.ext.allow=never`; digest/PR table cells
  are escaped so metadata cannot inject links or mentions.

## 16. Costs and limits

| Item | Cost |
|---|---|
| Actions (public repo) | $0; daily fleet ≈ 20–30 job-minutes, free for public repos |
| GitHub Pages | $0 |
| shields.io endpoint badges | $0 |
| GitHub API | $0; ≈ 100–200 calls/day against 5,000/h authenticated |
| Status storage | one commit per branch, force-updated (no history growth) |
| Bench server | existing community hardware; no new cost |

Known limits and mitigations:

- Scheduled workflows are disabled after 60 days without repository activity. The
  fleet's own daily status-branch push counts as activity; the status page's freshness
  banner makes a stopped fleet visible, and `workflow_dispatch` is the manual fallback.
- shields.io and raw.githubusercontent.com cache (≈5 min); badges are daily-fresh by
  design and always say when they were checked.
- GitHub API/engine download outages produce `unknown`, not false failures.
- Status branch writes are single-writer (concurrency group + retry); the bench uses a
  separate branch.

## 17. Delivery phases and acceptance

### Phase 1 — vertical slice (one workflow)

- `scripts/fleet_status.py` (status schema, surface hash, checks) runnable locally and
  via `workflow_dispatch` for `oxo-flow-rnaseq`.
- `fleet.yml` plan/verify/aggregate writing the status branch.
- `status.md` + `status.js` + CSS; raw `fleet.json` renders.
- Badge JSON generation and the pilot README badge row for `oxo-flow-rnaseq`.
- Acceptance: a dispatch run publishes rnaseq status; the shields badge renders and
  links to `/status/`; the page shows the row and a stale banner when fed an old file;
  unit tests for schema, surface invariants and rating derivation pass.

### Phase 2 — full fleet

- All 27 entries in the matrix; upstream watch and digest issue; `attestations.json`
  migration in shadow mode; registry-sync bot PR; bench heartbeat; evidence schema and
  bench publisher; live evidence for at least one workflow end-to-end.
- Acceptance: `fleet.json` has 27 entries; a known-behind upstream is `behind`; a
  simulated surface change demotes a live rating and a matching evidence file restores
  it; registry drift opens exactly one idempotent PR; bench panel shows heartbeat age.

### Phase 3 — openness

- Onboarding issue form + workflow; org-wide badge rollout; optional
  `repository_dispatch` accelerator.
- Acceptance: a test issue with the label produces a valid PR; every team repo shows
  the badge row; an event-triggered run updates status faster than the daily cadence.

## 18. Testing and documentation

- `pytest` suite under `tests/` (new CI job in `pr.yml`): rating-policy table tests,
  surface-hash invariants, semver/upstream state machine, badge JSON schema,
  sync allowlist and idempotency, status schema validation. Network-free; fixtures
  from small local clones.
- Golden-file integration smoke: aggregate two local fixture repos with a fake engine
  and compare the normalized `fleet.json`/badge output against a committed golden file.
- Integration smoke: run `fleet_status.py` against two staging clones with a pinned
  engine; golden-file the status JSON.
- E2E (manual/scripted): dispatch the fleet workflow on a branch, `curl` the raw
  status, fetch the shields endpoint, verify the status page renders.
- Docs: update `docs/about/curation.md` (evidence-derived ratings), `docs/about/live-testing.md`
  (evidence protocol), `docs/about/workflow-repo-spec.md` (badge row, `evidence/`),
  `scripts/README.md` (fleet commands), `mkdocs.yml` (Status nav; exclude this design
  document from the published site).
- **Independent completion review (maintainer requirement, 2026-12-11):** after the
  implementation is complete, a fresh reviewer — not the implementer — audits the
  diff against this design before merge: invariants, failure semantics, security,
  badge honesty, and test evidence. Findings are reported before any "done" claim.

## 19. Decisions left to the builder

- The canonicalization code for the surface hash, which must satisfy §7's invariants
  (the input set and exclusions are fixed: source + `envs/` only).
- Final badge wording/order after seeing them rendered.
- Whether the status page fetches only `fleet.json` or per-entry files on demand.
- Heartbeat writer mechanics (`git` orphan clone vs contents API with retry; v1: orphan
  clone with rebase, because it handles concurrent pushes predictably).
