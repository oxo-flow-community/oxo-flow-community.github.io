---
description: "How to propose, port, or submit an oxo-flow workflow to the community catalog — entry requirements and the review path."
---

# Contributing

The catalog grows one workflow at a time — a port, an original design, or a
listing of a repository you already maintain.

## 1. Build the workflow

- **Porting an existing pipeline** (Nextflow or Snakemake): follow the
  [porting guide](porting.md) — mapping tables, version-pinning policy, repo
  layout, README, licensing.
- **Writing an original workflow**: same repo layout, plus your own design
  decisions. The layout is:

  ```
  main.oxoflow         entry point (or workflow/*.oxoflow; see the
                       resolution order in workflow-repo-spec.md)
  config/              optional configuration profiles
  test/fixtures/       minimal inputs that make dry-run meaningful
  test/run.sh          validate + lint + dry-run, exit 0 on success
  README.md            what it does, Installation, usage, scope
  LICENSE              Apache-2.0 (or your choice for your own repo)
  NOTICE.md            required for ports — upstream attribution
  .gitattributes        GitHub Linguist override (workflow-repo-spec.md#github-language-recognition)
  .github/workflows/   CI: install oxo-flow, run test/run.sh
  metadata.json        repository facts (schema in workflow-repo-spec.md)
  ```

### Registry entry requirements

The `metadata.json` entry carries repository facts; the site registry entry
(`data/pipelines.json`) carries curation. Together they must carry (besides the
fields the schema documents):

- **`quickstart`** — a single, literal `oxo-flow run <file>` command (or
  `oxo-flow dry-run <file>` for data-gated pipelines) that works against the
  repository as committed: it must start with `oxo-flow `, reference a
  `.oxoflow` file that exists at the repository root (`main.oxoflow` for
  ports), and must not use `--config` (oxo-flow has no such flag — values are
  set in the workflow's `[config]` section or as positional args). `$OXO`
  prefixes and trailing `# comments` belong in READMEs, not in the catalog.
  `scripts/generate.py` validates all of this and fails the build on any
  violation.
- **`quickstart_note`** *(optional)* — a short honest note rendered under the
  command: reference data required, fixtures included, network needed, etc.
- **`compute`** *(optional)* — peak compute per rule as a short string, e.g.
  `"up to 12 CPUs / 72 GB per rule (STAR align)"`. Shown on the catalog card
  and the run-notes page so run costs are visible before you start.

## 2. Get it listed

- **In the org:** if you want the community team to co-maintain it, open a
  repository under
  [oxo-flow-community](https://github.com/oxo-flow-community) and ask for a
  review in the site repository.
- **Your own repo:** add a registry entry to `data/pipelines.json` in the
  [site repository](https://github.com/oxo-flow-community/oxo-flow-community.github.io)
  and open a pull request. The catalog links to your repository — nothing
  moves.

See [Curation &amp; ratings](curation.md) for the classification scheme and
what ★ Verified requires, and [Operating the catalog](operations.md#add-a-workflow)
for the full listing checklist (registry entry, engine pin, attestation, first
fleet run).

## 3. Prove it runs (live testing)

`test/run.sh` (validate + lint + dry-run) is the entry bar. The
*verified* tiers additionally require a full CLI run against minimal
real data — the [live-testing practice](live-testing.md) documents the
whole loop (minimal fixtures, 2-lane queue harness, checkpoint-based
diagnosis, gated contracts for user-data steps), with a Claude Code
skill (`skills/live-test/`) and the accumulated failure catalog as the
AI-optional reference. The evidence pair (surface hash, report SHA-256,
engine, date) is published to the fleet store — the site repository's
`evidence` branch under `evidence/<repo>/evidence/live/` — automatically by
the bench host (or manually with `publish-evidence.py --store`); the fleet
accepts it only for the current surface. See
[Operating the catalog](operations.md#5-add-live-evidence-when-available).
