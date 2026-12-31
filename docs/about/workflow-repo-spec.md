---
description: "The repository specification catalog workflows follow: layout, configuration, tests, and the CI evidence a workflow repo must carry to be listed."
---

# Workflow repository specification

Every catalog repository must follow the same structure so the catalog,
the website and the live-testing harness stay consistent. The site
generator checks the essentials at build time (see
[`check_sem_texts` in scripts/regen-configs.py](https://github.com/oxo-flow-community/oxo-flow-community.github.io/blob/main/scripts/regen-configs.py));
this page is the contract.

## Repository layout

```
oxo-flow-<name>/
├── main.oxoflow          # entry point: [workflow] + [config] (+ includes)
├── modules/              # module fragments, one per stage (optional)
│   └── <stage>.oxoflow   #   includes carry `namespace = "<stage>"`
├── test/
│   └── fixtures/         # tiny synthetic data + sample sheets
├── metadata.json         # catalog truth — see schema below
├── README.md             # required sections — see below
├── LICENSE               # Apache-2.0 unless upstream dictates otherwise
├── NOTICE.md             # upstream attribution (every port)
├── .gitattributes        # GitHub Linguist override — see below
└── .github/              # optional CI: validate + dry-run on PRs
```

### `main.oxoflow` rules

- Rule names are **snake_case**, no module prefix unless the rule lives in
  an included module file (then `namespace::rule` — the engine's namespaced
  form).
- Every rule carries a `description` — the *site Parameters table uses it
  verbatim*.
- **Parameters are documented in-place**: a `#` comment directly above
  `key = value` in `[config]` becomes that key's description on the site.
  No schema file to maintain.
- The default sample data ships as an **inline `[[sample_groups]]`** so a
  bare `oxo-flow run main.oxoflow` works out of the box (this is what the
  site's "Try it" panel relies on). Test files mirroring it live in
  `test/fixtures/`.

### Entry resolution

The fleet resolves a workflow's entry in this order:

1. the registry/metadata `entry` field, if present and safe;
2. `main.oxoflow` at the repository root;
3. the first root-level `*.oxoflow` other than `main.oxoflow`, sorted;
4. the first `workflow/*.oxoflow`, sorted.

A declared entry that is missing is an error, not a fallback. Document the chosen
entry in `metadata.json` when it is not `main.oxoflow`.

### `test/fixtures`

Tiny synthetic inputs (a few KB — never real datasets except small
probing stubs): `test/fixtures/samples.tsv`-style sample sheets, a
miniature reference, and the exact files the unit fixtures reference.
The path is what the site's "Try it" note points at.

## GitHub language recognition

GitHub's Linguist does not yet recognise `.oxoflow` natively: the upstream
proposals were closed while the format is below Linguist's usage thresholds.
Every catalog repository therefore carries a repository-root `.gitattributes`
so the files are rendered and counted as TOML:

```gitattributes
# Interim GitHub Linguist override: `.oxoflow` files are TOML-based.
# Highlight them as TOML and include them in language statistics until
# github-linguist/linguist supports the extension natively.
*.oxoflow linguist-language=TOML linguist-detectable
```

- `linguist-language=TOML` makes GitHub classify and highlight every
  `.oxoflow` file as TOML.
- `linguist-detectable` is required because TOML is a `data` language;
  without it Linguist leaves the files out of the repository language
  statistics even though they are displayed as TOML.
- Remove `.gitattributes` once Linguist ships native `.oxoflow` support;
  otherwise the override keeps masking the native language.

The mechanism is GitHub's documented per-repository override; see
[Linguist overrides](https://github.com/github-linguist/linguist/blob/main/docs/overrides.md).

## `metadata.json` schema

| Field | Required | Notes |
|---|---|---|
| `name` | ✅ | `oxo-flow-<name>`, must equal the repo name |
| `title` | ✅ | one-line human title |
| `description` | ✅ | 2–5 sentences: what it does, for which input |
| `origin` | ✅ | `port` \| `original` \| `curated` |
| `rating` | — | Ignored by the fleet. Do not declare an effective rating here; the fleet derives it from checks, attestations and live evidence. The registry may keep a historical value for audit. |
| `coverage` | — | `full-line` \| `default-path` (ports) |
| `engine` | optional | `nextflow` \| `snakemake` for ports; originals may use `oxo-flow` or omit it |
| `source` | ports only | `{repo, url, tag, sha, license}` |
| `created` | ✅ | catalog date `YYYY-MM-DD` |
| `domain` | ✅ | one primary domain (see catalog list) |
| `tags` | ✅ | free-form searchable tags, kebab-case, lowercase |
| `tools` | ✅ | pinned tools (the glance card shows 2 + an expandable “+N”; catalog cards show 2 + “+N” with the rest in the tooltip) |
| `rule_count` | ✅ | engine `graph` node count of the resolved entry file; verify after rule changes (CI does not recompute it) |
| `scope` / `excluded` | ✅ | ported-in vs genuinely blocked upstream items |
| `installation` | ✅ | `{engine: "oxo-flow >= X.Y.Z", toolchain, requirements[]}` |
| `repo_url` | ✅ | public GitHub URL; the repo may live outside the oxo-flow-community organization |
| `license` | ✅ | workflow license |
| `upstream_license` | — | source license (ports) |

**Consistency rules**

1. `title`/`description` are repository facts; `domain`, `tags`, `created`,
   `coverage`, `quickstart` and review notes are registry editorial fields and
   are **not** copied from `metadata.json`. Update the appropriate side, re-run
   `scripts/regen-configs.py` + `scripts/generate.py`, and commit the generated
   pages in the same PR. If the change touches the workflow surface, expect
   live evidence to be invalid until the fresh live run; the non-live Verified
   tier also needs the attestation surface fields refreshed after re-review.
2. `rule_count` must equal `oxo-flow graph`'s node count of the resolved entry
   file. The fleet records the verified count under `surface.rule_count`, and
   the daily sync applies it to the registry only when the fleet snapshot was
   computed at the current default-branch head (a stale snapshot never
   overrides fresh `metadata.json`); this is not a PR CI gate.
3. Semantic overviews (`scripts/semantic_maps/oxo-flow-<name>.md`)
   name only **real rules of the current workflow** — this is machine-gated
   (any unknown name fails regeneration). When rules change, update both the
   workflow and the overview in the same commit.

## `README.md` required sections

1. **What it does** (mirrors `metadata.json` description).
2. **Quick start** — `clone` → `oxo-flow validate` → `oxo-flow dry-run` →
   `oxo-flow run main.oxoflow`.
3. **Test data** — where `test/fixtures` sits; how to run the built-in
   sample group.
4. **Requirements** — engine version, toolchain (containers/conda/pixi),
   reference data, network, compute, disk.
5. **Fidelity** — the porting notes table (rule-by-rule mapping highlights,
   deviations, upstream version + sha).
6. **NOTICE** attribution to the upstream license holders.

## Adding or updating a workflow

1. Build or port the workflow in a fresh `oxo-flow-<name>` repository
   (start from an existing catalog repo — they are the reference layout).
2. Fill `metadata.json` completely; run the site's consistency checks
   locally (`scripts/regen-configs.py` against your staged copy).
3. Open the catalog PR: add the repo to `data/pipelines.json` and the
   pipeline list used by `scripts/regen-configs.py`, regenerate, commit.
   The exact registry fields are in the
   [operations runbook](operations.md#add-a-workflow).
4. Add the **Semantic overview** text (English, rule-name-verified) —
   see the paradigm files in `scripts/semantic_maps/`.
5. Pre-merge gate: run `test/run.sh` (`validate` + `lint` + `dry-run`) locally;
   PR CI checks the catalog schema, and the post-merge fleet runs the engine
   checks. For the live-tested rung, the passing run's evidence pair is
   published to the fleet store (the site repository's `evidence` branch);
   see [live-testing.md](live-testing.md).
6. **Updates**: bump `metadata.json` (tag/sha, created, scope) and the
   README fidelity notes together; the semantic overview must be updated
   when rules change — the site gate refuses staged rule-name drift.

## Status badges

Catalog workflows carry a fixed badge row whose URLs never change; the JSON
behind them is refreshed daily by the fleet. The preview below uses
`oxo-flow-rnaseq`; replace the name when you add the row to a repository.

<div class="ox-badge-preview">
  <div class="ox-badge-preview-row">
    <div class="ox-badge-preview-render"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/oxo-flow-rnaseq-rating.json&amp;cacheSeconds=300" alt="oxo-flow rating badge for oxo-flow-rnaseq"></div>
    <div class="ox-badge-preview-code">
      <code>[![oxo-flow](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/oxo-flow-rnaseq-rating.json&amp;cacheSeconds=300)](https://oxo-flow-community.github.io/status/)</code>
      <button type="button" class="ox-badge-copy" data-copy="[![oxo-flow](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/oxo-flow-rnaseq-rating.json&cacheSeconds=300)](https://oxo-flow-community.github.io/status/)">Copy</button>
    </div>
  </div>
  <div class="ox-badge-preview-row">
    <div class="ox-badge-preview-render"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/oxo-flow-rnaseq-live.json&amp;cacheSeconds=300" alt="live evidence badge for oxo-flow-rnaseq"></div>
    <div class="ox-badge-preview-code">
      <code>[![live](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/oxo-flow-rnaseq-live.json&amp;cacheSeconds=300)](https://oxo-flow-community.github.io/status/)</code>
      <button type="button" class="ox-badge-copy" data-copy="[![live](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/oxo-flow-rnaseq-live.json&cacheSeconds=300)](https://oxo-flow-community.github.io/status/)">Copy</button>
    </div>
  </div>
  <div class="ox-badge-preview-row">
    <div class="ox-badge-preview-render"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/oxo-flow-rnaseq-upstream.json&amp;cacheSeconds=300" alt="upstream drift badge for oxo-flow-rnaseq"></div>
    <div class="ox-badge-preview-code">
      <code>[![upstream](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/oxo-flow-rnaseq-upstream.json&amp;cacheSeconds=300)](https://oxo-flow-community.github.io/status/)</code>
      <button type="button" class="ox-badge-copy" data-copy="[![upstream](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/oxo-flow-rnaseq-upstream.json&cacheSeconds=300)](https://oxo-flow-community.github.io/status/)">Copy</button>
    </div>
  </div>
</div>

The full README block (ports; originals without an upstream omit the
`upstream` line and pass `--no-upstream` to the tool):

```markdown
<!-- oxo-flow-badges:start -->
[![oxo-flow](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/<name>-rating.json&cacheSeconds=300)](https://oxo-flow-community.github.io/status/)
[![live](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/<name>-live.json&cacheSeconds=300)](https://oxo-flow-community.github.io/status/)
[![upstream](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/badges/<name>-upstream.json&cacheSeconds=300)](https://oxo-flow-community.github.io/status/)
<!-- oxo-flow-badges:end -->
```

`python -m scripts.badge_row --repo-dir <clone> --name <name> --write` inserts or
updates the block; add `--strip-static-rating` to remove a hand-maintained
rating prefix from the README lead (the badge JSON is the dynamic authority).
Ports include the upstream badge; originals with no upstream pass
`--no-upstream` and carry only the rating and live badges.
Message text carries an evidence date or an explicit state (`stale`, `legacy`,
`—`); a failing check is red, never green.

## Metadata ownership

`metadata.json` owns repository facts (`title`, `description`, `origin`, `engine`,
`source`, `scope`, `excluded`, `tools`, `rule_count`, `installation`, `license`,
`upstream_license`, `repo_url`, optional `entry`). The site registry owns curation
(`domain`, `tags`, `created`, `coverage`, `quickstart`, `quickstart_note`,
`live_profile` — the pipeline page's **Live-test profile** — review notes).
A daily sync opens one bot PR when repo facts differ; it never deletes a
registry field, never copies `rating` from metadata, and preserves a field that is
missing from `metadata.json` with a warning. `rating` is derived by the fleet, not
declared by the repository.

## Live evidence

Evidence belongs in fleet infrastructure, not in the workflow repository: the
bench host publishes each passing run's surface-bound pair to the site
repository's `evidence` branch under `evidence/<repo>/evidence/live/` (see
[live testing](live-testing.md)):

```
evidence/<repo>/evidence/live/<surface-version>-<surface-hash>.json
evidence/<repo>/evidence/live/<surface-version>-<surface-hash>.report.json
```

The fleet validates the schema, surface hash, `exit`, engine/date fields, the report
SHA-256, and report cleanliness (no failed task rows, Dashboard failure status,
Failure Diagnosis entries, or non-empty `failed_rules`) before the evidence can back
the live-tested rung; the publisher additionally
binds each pair to the clone's checked-out commit and host engine version. A material
workflow change invalidates it; the status page then shows `stale <date>` until the
bench re-runs.
