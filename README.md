# oxo-flow-community.github.io

The source of the [oxo-flow catalog](https://oxo-flow-community.github.io/) —
a MkDocs site plus the daily fleet that verifies every catalog workflow.

## Start here

- [Architecture](docs/about/architecture.md) — evidence model, fleet pipeline,
  status branch and site rendering.
- [Operating the catalog](docs/about/operations.md) — adding a workflow,
  tokens, bench heartbeat, local checks and failure triage.
- [Workflow repository specification](docs/about/workflow-repo-spec.md) —
  repository layout and registry/metadata contract.
- [Live testing](docs/about/live-testing.md) — end-to-end evidence and the
  bench queue.
- [**Live status**](https://oxo-flow-community.github.io/status/) — the current
  fleet snapshot.

## Repository map

| Path | Purpose |
|---|---|
| `data/pipelines.json` | catalog registry |
| `data/attestations.json` | surface-bound human evidence |
| `data/engine-compat.json` | per-workflow engine pins |
| `scripts/generate.py` | static pipeline pages and catalog data |
| `scripts/fleet/` | fleet checks, rating, status, badges, publish helpers |
| `scripts/fleet_status.py` | fleet CLI (`plan`, `verify`, `aggregate`, `publish`, `digest`) |
| `scripts/sync_registry.py` | metadata → registry sync (bot PR) |
| `.github/workflows/fleet.yml` | daily verification and status publishing |
| `.github/workflows/sync-registry.yml` | daily metadata sync |
| `.github/workflows/deploy.yml` | Pages build/deploy and drift gate |
| `.github/workflows/bench-check.yml` | manual BENCH_TOKEN probe |
| `docs/` | the MkDocs site |
| `tests/` | pytest suite for registry, fleet, generation and docs contracts |

## Local checks

```bash
python -m pytest -q
python scripts/generate.py
python -m mkdocs build --strict
```

Generated pipeline pages and `docs/javascripts/pipelines-data.js` are committed;
CI fails if they drift. The site never runs the fleet at build time.

## Branches

- `main` — source, registry, generated pages, docs.
- `status` — machine-readable fleet snapshot, force-published as one commit.
- `bench` — operational bench heartbeat, written by the community bench host.

The site reads `status` and `bench` as public raw files; no secrets live in this
repository.
