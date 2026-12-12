---
description: "How the oxo-flow catalog turns repository facts, fleet checks, surface-bound attestations and live evidence into the ratings and status shown on the site."
---

# Architecture

The catalog is an **evidence system**, not a hand-maintained badge list. A
workflow page answers three separate questions:

1. What does the workflow contain and how do I run it? — derived from the
   repository by the site generator.
2. What can the project currently prove about it? — derived by the daily fleet
   from checks, attestations, live evidence and upstream state.
3. Is the evidence still valid for *this* version of the workflow? — checked by
   a canonical **surface hash**, so a material change invalidates old claims.

The same snapshot feeds the pipeline pages, catalog cards, home summary,
`/status/`, and the shields.io badge JSON. There is no second, hand-edited copy
of a rating in the site.

## One-screen data flow

```
upstream source repos                         oxo-flow engine releases
        │                                              │
        │ FLEET_TOKEN (public read)                    │
        ▼                                              ▼
┌──────────────────────────────────────────────────────────────┐
│ .github/workflows/fleet.yml                                  │
│                                                              │
│ plan ──► verify × N ──► aggregate ──► publish ──► digest    │
│           │                    │          │          │       │
│           │ clone HEAD       │          │          │       │
│           │ validate/lint/    │          │          │       │
│           │ dry-run           │          │          │       │
│           └─ surface hash     └─ rating  └─ status  └─ issue │
└──────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
                              status branch
                     fleet.json · status/<name>.json
                     badges/<name>-{rating,live,upstream}.json
                                      │ raw.githubusercontent.com
                                      ▼
┌──────────────────────────────────────────────────────────────┐
│ MkDocs site                                                  │
│ generate.py → static pipeline pages + data hooks             │
│ fleet-status.js → paints derived ratings, health, live,      │
│                   upstream; replaces static registry claims  │
│ status.js      → /status/ table and freshness banner         │
└──────────────────────────────────────────────────────────────┘
        ▲                                      ▲
        │ daily 06:30 UTC                      │ five-minute heartbeat
   sync-registry.yml                      bench server ──► bench branch
   (FLEET_TOKEN + SYNC_TOKEN)             (BENCH_TOKEN)
```

## Truth layers

| Layer | Lives in | Owns | Is it authoritative? |
|---|---|---|---|
| Repository facts | each workflow repo's `metadata.json` | title, description, origin, source pin, scope, tools, rule count, installation, license | Facts only; synced into the registry under an allowlist |
| Curation | `data/pipelines.json` | domain, tags, created date, quickstart, coverage, review notes | Human-maintained; the registry is the catalog's editorial surface |
| Attestation | `data/attestations.json` | maintainer/author role, review type, approved rating, reviewed commit, **surface hash** | Human evidence, valid only for the surface it reviewed |
| Engine pin | `data/engine-compat.json` | the deterministic engine version a workflow is verified against | Ops override; the fleet uses the latest release otherwise |
| Live evidence | each workflow repo's `evidence/live/` | end-to-end run result, engine, date, report SHA-256 | Machine evidence, valid only for the matching surface |
| Fleet snapshot | `status` branch | checks, health, derived rating, engine, upstream, live state | **Effective truth** shown to users |
| Bench heartbeat | `bench` branch | host, lanes, queue, disk, load, timestamp | Operational state only, not evidence |

The registry's `rating` is retained for audit and for the pre-fleet fallback.
The **effective** rating is `rating.derived`; the site always prefers it once
the snapshot loads. The attestation policy (`data/attestations.json`) controls
the badge JSON and whether sync may align the registry value; with `active`,
all three surfaces agree. When they differ, `/status/` shows both.

## What the fleet checks

**plan** resolves the latest engine release and its platform assets, reads the
engine pins, reads the registry, and emits one matrix entry per workflow. Matrix
values are validated and passed to shells through `env`, never interpolated
directly into a command.

**verify** (one job per workflow) clones the workflow repository at its
current default-branch HEAD, records the resolved SHA in the status entry, then
runs:

- `oxo-flow validate` — structural and semantic validation;
- `oxo-flow lint` — warnings are acceptable, errors are not;
- `oxo-flow dry-run` — with `--samples first:1` only when the workflow declares
  sample groups;
- a canonical **surface hash** over the `.oxoflow` files and `envs/` (README,
  tests, assets and evidence files excluded; TOML is parsed and canonicalized,
  text fragments are normalized). The hash and version are stored in the
  verdict.

**aggregate** combines the verdicts, validates attestations and live evidence
against the surface, checks the repository's own CI check-runs, compares the
pinned upstream tag/SHA with the latest upstream release, and derives:

| Concept | Meaning |
|---|---|
| `health` | `ok`, `failing` or `unknown` — did today's `validate`/`lint`/`dry-run` pass? |
| `rating.derived` | Evidence ladder: `live-verified` > `verified` > `dry-run-verified` > `community` |
| `rating.registry` | The catalog's historical claim, kept for audit |
| `live` | `valid`, `stale`, `legacy`, `missing` — is there surface-bound end-to-end evidence? |
| `upstream` | `current`, `behind`, `ahead`, `untracked`, `error` — upstream drift |
| `repo_ci` | The workflow repository's own CI conclusion for its checked commit |
| `checked_at` | When this fleet run produced the entry |

A failed check demotes the derived rating. Missing or mismatched live evidence
does **not** get a green badge; it becomes `stale`, `legacy`, or `—`. The fleet
does not claim that a workflow runs because a README says so.

## Status, freshness and badges

`status/fleet.json` is a compact snapshot; `status/status/<name>.json` is the
full per-workflow record. The site fetches fleet.json from the `status` branch
with `cache: no-store`. The banner turns stale after 26 hours. The bench panel
turns offline after 15 minutes and hides entirely when the `bench` branch does
not exist.

The `badges/*.json` files are shields.io endpoint payloads. Their URLs never
change, so README badges stay stable while the message tracks evidence and
dates. A failing check is red; `stale`/`legacy`/`untracked` are neutral, not
green.

## Site behavior

- `scripts/generate.py` builds static pipeline pages from the registry and the
  staged workflow artifacts (parameters, DAG figures, semantic overviews).
- Generated pages carry `data-rating-badge` hooks on the hero, the At-a-glance
  card and every catalog card. `fleet-status.js` replaces the registry claim
  with the derived tier once the snapshot is available, and paints health,
  live and upstream state in the fleet line.
- `/status/` is the complete table; `/pipelines/` is the browse surface; the
  home page shows the same fleet summary. All three read the same snapshot.
- The site never holds a token. It reads only public branches and static files.

## Branches and ownership

| Branch | Writer | Purpose |
|---|---|---|
| `main` | maintainers / squash-merged PRs | site source, registry, generated pages, docs |
| `status` | fleet `publish` step (`GITHUB_TOKEN`) | one-commit snapshot of fleet evidence; no history growth |
| `bench` | bench server (`BENCH_TOKEN`) | one-commit operational heartbeat |
| `evidence/<hash>` | live-test operator | evidence PR in the workflow repository, not the site repo |

Daily jobs:

| Workflow | Schedule | What it does |
|---|---|---|
| `fleet.yml` | 05:17 UTC | plan → verify → aggregate → publish status → update upstream digest |
| `sync-registry.yml` | 06:30 UTC | sync repository metadata into the registry; open one PR only when facts/routing changed |
| `deploy.yml` | push to `main` | drift gate, engine spot-check, build, deploy Pages, smoke-check live pages |
| bench cron (server) | every 5 min | publish `bench.json`; not a GitHub-hosted job |

## Invariants

1. **Derived beats declared.** A registry rating is never the final word once a
   fleet snapshot exists.
2. **Evidence is surface-bound.** A workflow change invalidates attestations
   and live evidence until the new surface is reviewed or re-run.
3. **Staleness is visible.** A missing/failed run is shown as stale, unknown or
   failing — never silently green.
4. **One snapshot, many views.** Pipeline pages, cards, home and `/status/` use
   the same status branch.
5. **No credentials in the site.** Cross-repo reads and branch writes happen
   only inside GitHub Actions or on the bench host.
6. **Generated content is committed.** Pages and catalog data are checked for
   drift in CI. Parameters (`data/configs.json`) and DAG SVGs are committed
   artifacts regenerated locally; CI does not re-run that engine/nf-metro step.

For the maintainer runbook — adding a workflow, rotating tokens, running the
bench probe and troubleshooting failures — see [Operating the catalog](operations.md).
