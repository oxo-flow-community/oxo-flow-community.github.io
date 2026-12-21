---
description: "How catalog entries are curated and rated: the ✔ live-tested / ★ verified / ◆ dry-run verified / ☆ community evidence ladder and what each rung actually guarantees."
---

# Curation &amp; ratings

The catalog is more than a list of repositories: every entry is classified,
rated, and documented against the same criteria, so "listed here" means
something you can rely on.

## Classification

**By domain.** Each workflow carries one primary domain (bulk RNA-seq,
single-cell, variant calling, metagenomics, epigenetics, …) plus free-form
tags. Domains and tags are searchable on the [catalog page](../pipelines/index.md).

**By origin.** Where a workflow came from, shown on every card:

| Origin | Meaning |
|---|---|
| ⇄ Official port | A migration of an established Nextflow or Snakemake pipeline, produced and maintained by the community team. Tool versions and commands are pinned to the source; a per-rule fidelity table documents the mapping. |
| ✦ Original | A workflow designed for oxo-flow from the start, by the community team or by its author. |
| ♺ Community listing | A workflow hosted in any public GitHub repository, included in the catalog via pull request. The catalog links to the repository — it never copies or forks it. |

## Ratings

| Rating | Badge | Requirements |
|---|---|---|
| **Live-tested** | ✔ | Community-team maintained with a recorded fidelity/maintainer review role, PLUS a real end-to-end execution on reference data with the released or pinned engine: exit 0, every scheduled rule completed, report snapshot written, and surface-bound live evidence accepted for the current surface. Live evidence is the strongest proof a workflow actually runs; the entry's **Live-test profile** on its page records the configuration exercised (fixture/profile overrides and branches not covered by that run). |
| **Verified** | ★ | Official or community-team maintained; every rule pinned to a tool version; `validate` and `dry-run` green in the daily fleet (released or pinned engine); ports additionally carry a complete fidelity table and have passed rule-by-rule review against the source. |
| **Dry-run verified** | ◆ | Maintained like Verified, `validate` and `dry-run` green in the daily fleet, but no full end-to-end run yet on reference data; the middle rung between ★ and ☆. |
| **Community** | ☆ | Public repository; the workflow validates with the fleet engine; installation and usage documented; maintained by its author. |

The badge is an **evidence ladder**, not a check-status indicator: `dry-run`
proves the graph and commands resolve, a live run proves the tools actually
work end-to-end. A passing dry-run does **not** by itself award ◆: the tier also
encodes who maintains/reviewed the repo. Author-maintained entries stay
**Community** even when their checks pass; ◆ requires community-team
maintenance and ★ additionally requires an attestation matching the current
surface. Check health and per-check results
are shown on `/status/` and the fleet line. Bench-test verdicts are published on
`/status/` as **operational** run results; the live-tested rating requires
surface-bound evidence in the fleet store (the site repository's `evidence`
branch) accepted for the current surface. The live-tested rating applies to the
configuration recorded in the page's **Live-test profile**; gated branches and
opt-in modes outside that configuration are not implied.

Attestations record the repository-level maintainer/review provenance
(`community-team`, `fidelity` or `maintainer` review) and the reviewed
surface. A material change invalidates live evidence immediately, so the
derived rating drops during the window before the next full run. Once the
bench host re-executes the changed workflow and publishes a current-surface
evidence pair, the daily fleet restores **Live-tested** automatically from
that evidence plus the recorded maintainer/review role — no manual site edit is
needed. Without current live evidence, a stale attestation cannot claim
**Verified**; refresh the attestation surface hash and reviewed commit after
the fresh review with `fleet_status refresh-attestations`. Verified status is
re-checked by the daily fleet after a material change: the surface hash
invalidates the old attestation/live evidence for the non-live tiers
immediately, and the next fleet run reports the current checks. A repository's
own CI is useful but is not the fleet's engine check.

## Getting a workflow listed

The canonical registry is `data/pipelines.json` in the
[website repository](https://github.com/oxo-flow-community/oxo-flow-community.github.io).
To list a workflow that lives **in your own repository**:

1. Make sure it validates and dry-runs with the released oxo-flow engine and
   documents installation and usage in its README.
2. Add one registry entry with the catalog metadata (see an existing entry
   for the schema — name, title, origin, domain, tags, tools, rule count,
   installation notes, repository URL, license).
3. Open a pull request to this repository. PR CI checks the registry schema
   and quickstart; run `test/run.sh` (and ideally the fleet's `validate` +
   `dry-run`) locally before merging. After merge the fleet adds the workflow
   to its matrix and publishes checks, status and badges. The full checklist
   is in [Operating the catalog](operations.md#add-a-workflow).

Workflows the community team maintains directly live in the
[oxo-flow-community organization](https://github.com/oxo-flow-community)
under the same layout and criteria.

## Machine-derived content

Several parts of every workflow page are not hand-written — they are derived
from the workflow file itself, so they cannot drift from the code:

- **Parameters table.** Every run-notes page lists the workflow's `[config]`
  section: parameter, default value, the rules that use it, and — when the
  workflow comments the key — its *Description* taken verbatim from the
  `[config]` section's `#` comments (contiguous comment block above the key,
  or a trailing comment on the key line). A `—` in the *Used by* column means
  the key is defined but not wired into any rule — a documented knob kept for
  fidelity with the source pipeline. No schema file to maintain.
- **Workflow graph.** Each page embeds a metro-map figure rendered by the
  adaptive ladder in `scripts/metro_tiers.py` (site issue #16): the ladder
  walks rule-level (sectioned → flat) to the overview tiers
  (module-stage → engine-native module), picking the finest tier that
  nf-metro renders **and** stays readable at site card width — a
  publication-grade map for every pipeline, no per-pipeline curation.
  Wildcard `{sample}` instances expand at run time when sample data is
  discovered, so the static graph shows the structural DAG (the runtime
  view is `oxo-flow graph --expanded`).
- **Multi-workflow repositories.** One repo = one card, driven by the
  workflow's *primary entry* (`main.oxoflow` convention): the entry is a
  single interface whose module includes carry every omics flow (live:
  clindet — somatic + germline calling, tumor-only, CNV, WGS and the
  conditional RNA sub-workflow are `[[include]]` modules of `main.oxoflow`,
  not separate entry files). Only a genuinely separate entry — an
  alternative CLI entry shipped as its own artifact — is listed under
  `extra_workflows` with a label naming the entry file; split entry files
  that have been merged back into the primary entry are removed from the
  catalog together with their old cards.
- **Metadata cross-checks.** `rule_count`, tools, resources, and environments
  are derived the same way and diffed against the hand-maintained registry
  entry when a workflow is listed or reviewed.

The derived data is committed (`data/configs.json` plus
`docs/assets/dag/<name>.svg`) and regenerated locally (never in CI) with:

```bash
scripts/regen-configs.py    # staged clones → data/configs.json + DAG SVGs
                            # (needs an oxo-flow binary and nf-metro 1.1.0)
scripts/generate.py         # regenerates the run-notes pages (CI checks for drift)
```

Run both whenever a staged workflow changes and commit the result — site CI
never regenerates these artifacts itself (the catalog stays hermetic): PR
checks run the drift gate and `mkdocs build --strict`, and the deploy
workflow additionally spot-checks three representative repositories against
the release engine before publishing.

### Reader levels and how the maps serve them

The catalog adopts one reading model per figure group (site-wide), so the
"one point = one rule on one page, one point = one module on the next"
confusion never appears:

- **Bioinformatics newcomer** reads the FIRST line of a station label —
  the *analysis stage* ("Read Trimming", "Variant Calling") — and the
  colored lines as stage tracks; the module set on the second line is
  detail they can ignore.
- **Expert** reads the second line (module set: "Somatic · Germline ·
  WGS Callers") and the off-track stations (conditional or auxiliary
  inputs/exports), then opens "Rule-level detail (exact DAG)" for the
  full rule graph.
- **UI/design** keeps the figure area contract: no station label wider
  than two wrapped lines, the legend pinned to the card surface, and the
  primary figure always at module/module-stage granularity with
  rule-level figures behind a collapsed card.

## Status and freshness

Every catalog entry also has a machine-readable status entry
(`status/<name>.json` on the repository's `status` branch), rendered on the
[status page](../status.md). The fleet re-checks each workflow daily with the released
engine and records the engine version, check results, surface hash, upstream pin
state, and the date of the last live evidence. Badges are views of that data: their
message carries the evidence date, and `stale`, `legacy`, and failing states are
visibly distinct from a fresh pass.

Ratings are derived from evidence by an executable policy: an attestation is
surface-bound for the non-live Verified tier, a material workflow change
invalidates live evidence, and a failed check demotes the derived rating
without hiding the last committed one. Current-surface live evidence plus a
recorded community-team maintainer/review role restores Live-tested
automatically once the bench publishes the fresh pair. The policy is **active**
(`data/attestations.json`): the badge JSON is also derived, and sync may align
the registry value; the site always uses the derived value regardless of
policy, while `/status/` keeps the registry value visible when the two differ.
The executable details are in
[Architecture](architecture.md); the maintainer checklist is in
[Operating the catalog](operations.md).
