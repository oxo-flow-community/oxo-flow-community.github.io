---
title: TCGA bulk RNA-seq TCR/BCR immune repertoire profiling (MiXCR + TRUST4)
description: TCGA bulk RNA-seq TCR/BCR immune repertoire profiling (MiXCR + TRUST4) — a oxo-flow workflow in immunology, 4 rules, 3 tools; run notes and fleet evidence included.
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-immune-repertoire</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>TCGA bulk RNA-seq TCR/BCR immune repertoire profiling (MiXCR + TRUST4)</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-immune-repertoire">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Original</span> <span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span><span class=ox-tag-sep></span><span class="ox-tag">immune-repertoire</span><span class="ox-tag">TCR</span><span class="ox-tag">BCR</span><span class="ox-tag">CDR3</span><span class="ox-tag">MiXCR</span><span class="ox-tag">TRUST4</span><span class="ox-tag ox-more-item">TCGA</span><span class="ox-tag ox-more-item">RNA-seq</span><span class="ox-tag ox-more-item">AIRR</span><span class="ox-tag ox-more-item">clonotypes</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+4</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-immune-repertoire" data-fleet-mode="full"></div>
<p class="ox-desc">Reproducible extraction of TCR/BCR clonotypes from bulk RNA-seq BAMs with MiXCR and TRUST4, normalized into per-sample AIRR/unified tables plus cohort repertoire metrics. Runs locally on a bundled fixture or on a Slurm cluster with per-shard manifests.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#preview-the-plan">▶ Preview the plan</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-immune-repertoire" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow pull gh:oxo-flow-community/oxo-flow-immune-repertoire &amp;&amp; oxo-flow dry-run oxo-flow-immune-repertoire/main.oxoflow</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-immune-repertoire" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">4</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="4 CPUs / 48 GB per mixcr rule, 4 CPUs / 24 GB per trust4 rule; production runs 5 rules per node (20 CPUs, &lt;=48 GB each)">4 CPUs / 48 GB per mixcr rule, 4 CPUs / 24 GB per trust4 rule…</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Original</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">immunology</span></div>
<div class="ox-kv"><span class="k">Added</span><span class="v">2026-11-16</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="mixcr">mixcr</span><span class="tchip" title="trust4">trust4</span><span class="tchip ox-more-item" title="samtools">samtools</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+1</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-immune-repertoire</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#preview-the-plan">Preview the plan</a><a href="#installation">Installation</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a></nav>


## Preview the plan

```bash
oxo-flow pull gh:oxo-flow-community/oxo-flow-immune-repertoire
oxo-flow dry-run oxo-flow-immune-repertoire/main.oxoflow
```

Install the engine first (see [Installation](#installation)); the pull step clones the workflow.

Previews from a local clone: `oxo-flow pull gh:oxo-flow-community/oxo-flow-immune-repertoire` clones the repo into `./oxo-flow-immune-repertoire`, then `oxo-flow dry-run oxo-flow-immune-repertoire/main.oxoflow` plans it without executing any rule. This entry has no full-run quickstart — running it needs the data and references under Requirements. If `./oxo-flow-immune-repertoire` already exists, skip the pull and re-run only the dry-run line.


Data-gated: MiXCR/TRUST4 need BAM inputs and the TRUST4 reference FASTAs (hg38_bcrtcr.fa, human_IMGT+C.fa, not committed). Dry-run works against the committed manifests; the shard variant demonstrates the production layout.

## Installation

**Engine.** oxo-flow >= 0.36.1 (tested with 0.36.1; min_version 0.36.1; CI-pinned release asset)

**Toolchain.** pixi — mixcr 4.7.0, trust4 1.1.5, samtools 1.25, python 3.12.16 (pinned in pixi.toml + pixi.lock)

**Requirements.**

- Linux x86_64 with pixi on PATH; pixi.toml/pixi.lock pin the linux-64 environment (mixcr 4.7.0, trust4 1.1.5, samtools 1.25, python 3.12.16)
- oxo-flow run setup.oxoflow provisions and verifies the tool environment (fail-closed if a tool is missing or broken)
- TRUST4 references: reference/trust4/hg38_bcrtcr.fa and human_IMGT+C.fa (public download URLs and md5 checksums in the README; override with trust4_bcrtcr_fa/trust4_imgt_fa)
- MiXCR academic licence via MI_LICENSE (or MI_LICENSE_FILE) and export MAX_MEMORY_OVERRIDE=12000 in ~/.config/tcga-mixcr/env (mode 0600; scripts/set_mixcr_mem_override.sh appends the override)
- Slurm (sbatch/squeue/scancel) only for the optional production shard layout

```bash
# 1. install oxo-flow (release binary, recommended)
curl -fL -o oxo-flow.tar.gz https://github.com/Traitome/oxo-flow/releases/latest/download/oxo-flow-latest-x86_64-unknown-linux-gnu.tar.gz
tar xzf oxo-flow.tar.gz && sudo mv oxo-flow /usr/local/bin/
#    or, via conda (bioconda's oxo-flow-cli tracks releases with a lag):
#    conda install -c bioconda oxo-flow-cli
#    Check `oxo-flow --version` against the Engine minimum above — if
#    bioconda trails it, use the release binary instead.

# 2. get this workflow (clones the repo, auto-discovers the workflow,
#    sanity-parses it with the engine)
oxo-flow pull gh:oxo-flow-community/oxo-flow-immune-repertoire
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-immune-repertoire
```

## Workflow graph

<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card" markdown="1">

<a href="/assets/dag/oxo-flow-immune-repertoire.svg?v=5b9948db8e" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-immune-repertoire.svg?v=5b9948db8e" alt="oxo-flow-immune-repertoire pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-immune-repertoire — Reproducible extraction of TCR/BCR clonotypes from bulk RNA-seq BAMs with MiXCR and TRUST4, normalized into per-sample AIRR/unified tables plus cohort repertoire metrics.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

Native oxo-flow design — no upstream port: steps implemented by this workflow are listed as in scope; alternate paths of the domain's conventional pipelines appear under excluded.

**In scope**

- mixcr
- trust4
- standardize
- cleanup

**Excluded**

- none

## Links

- Repository: [oxo-flow-immune-repertoire](https://github.com/oxo-flow-community/oxo-flow-immune-repertoire)
- License: Apache-2.0 (this workflow)

Created on 2026-11-16 — this entry may lag behind upstream releases. See the repository's NOTICE for full attribution.
