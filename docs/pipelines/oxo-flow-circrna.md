---
title: "circRNA detection: four callers with ensemble aggregation"
description: "circRNA detection: four callers with ensemble aggregation — a oxo-flow workflow in transcriptomics, 9 rules, 7 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-circrna</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>circRNA detection: four callers with ensemble aggregation</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-circrna" data-rating-coverage="full-line">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Original</span> <span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span><span class=ox-tag-sep></span><span class="ox-tag">circrna</span><span class="ox-tag">ciriquant</span><span class="ox-tag">circexplorer2</span><span class="ox-tag">find-circ</span><span class="ox-tag">circrna-finder</span><span class="ox-tag">ensemble</span></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-circrna" data-fleet-mode="full"></div>
<p class="ox-desc">Circular RNA detection with four independent callers (CIRIquant, CIRCexplorer2, find_circ, circRNA_finder) and ensemble aggregation of same-strand calls supported by at least two distinct methods. hg38-only reference (genome.fa, genes.gtf, hg38_ref.txt); indexes and conda environments are built automatically on first run; samples are auto-discovered from raw/ with no CSV.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/WangLabCSU/oxo-flow-circrna" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:WangLabCSU/oxo-flow-circrna -j 16</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-circrna" data-rating-style="text" data-rating-coverage="full-line">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">9</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 8 threads / 32 GB per rule">up to 8 threads / 32 GB per rule</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Original</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">transcriptomics</span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>main@e7d72bd</code></span></div>
<div class="ox-kv"><span class="k">Added</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2298.1"><code>10.48546/workflowhub.workflow.2298.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="fastp">fastp</span><span class="tchip" title="ciriquant">ciriquant</span><span class="tchip ox-more-item" title="circexplorer2">circexplorer2</span><span class="tchip ox-more-item" title="find_circ">find_circ</span><span class="tchip ox-more-item" title="circrna_finder">circrna_finder</span><span class="tchip ox-more-item" title="r-base">r-base</span><span class="tchip ox-more-item" title="multiqc">multiqc</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+5</button></div></div>
<p class="cmd">$ oxo-flow pull gh:WangLabCSU/oxo-flow-circrna</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>circRNA detection pipeline</strong>: given paired-end FASTQ reads and a reference genome, it trims and QC-checks the reads, detects circular RNAs with four complementary callers running in parallel, merges their calls, and delivers an across-sample circRNA table plus an HTML report.</p>
<p><strong>1. Read QC and trimming</strong> — <code>fastp</code> is the entry point: it trims adapters and low-quality tails from raw paired-end reads and emits trimmed FASTQ plus per-sample fastp JSON/HTML reports. <code>multiqc</code> consumes those JSONs and aggregates them into one MultiQC HTML report.</p>
<p><strong>2. Parallel detection (four complementary callers)</strong> — trimmed reads fan out to four independently running methods: <code>ciriquant</code> (CIRIquant, BWA/HISAT2 alignment-based), <code>circexplorer2</code> (CIRCexplorer2, BWA unmapped-junction based), <code>find_circ</code> (bowtie2 anchor based), and <code>circrna_finder</code> (circRNA_finder, STAR chimeric-read based). Each writes a per-sample BED of candidate circRNAs.</p>
<p><strong>3. Aggregation and reporting</strong> — <code>aggregate</code> merges the four BEDs per sample, tolerating a missing caller (at least 2 of the 4 methods are required) and writing results/{sample}.aggr.txt. From the same aggregate two steps diverge in parallel: <code>aggregate_dataset</code> pools all per-sample aggregates into one dataset table, while <code>report</code> renders the circRNA HTML report.</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-circrna+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:WangLabCSU/oxo-flow-circrna -j 16
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-circrna` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:WangLabCSU/oxo-flow-circrna@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:WangLabCSU/oxo-flow-circrna` clones the repo into `./oxo-flow-circrna`, then `oxo-flow dry-run oxo-flow-circrna/circrna.oxoflow` previews it. If `./oxo-flow-circrna` already exists, reuse it and run only the dry-run command.


Set `reference_dir` in `circrna.oxoflow` and place FASTQ pairs in `raw/`; indexes and environments build on first run.

## Installation

**Engine.** oxo-flow >= 0.36.1 (tested with 0.36.1 and 0.37.0; CI matrix pins both; the README install command pins the v0.36.1 asset with SHA-256)

**Toolchain.** conda envs — one per tool (envs/*.yaml, tool versions pinned)

**Requirements.**

- hg38-only reference_dir with required genome.fa, genes.gtf and hg38_ref.txt (CIRCexplorer2 UCSC genePred; genome.fa.fai optional); missing bwa/bowtie2/hisat2/star indexes are auto-built
- paired FASTQ per sample in raw/ (<sample>_1.fastq.gz / <sample>_2.fastq.gz)
- compute: up to 8 threads per rule; default memory 16 GB per rule, with ciriquant and circrna_finder pinning 32 GB each
- conda or mamba to create the pinned per-rule environments on first run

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
oxo-flow pull gh:WangLabCSU/oxo-flow-circrna
#    (alternative: plain git clone)
#    git clone https://github.com/WangLabCSU/oxo-flow-circrna
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:WangLabCSU/oxo-flow-circrna key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy reference_dir = value" aria-label="Copy reference_dir = ./reference to clipboard" data-copy="reference_dir = ./reference">reference_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>./reference</code></td>
<td class="ox-p-desc">=== The only path you need to set ===<br>reference_dir/ layout: genome.fa, genes.gtf, hg38_ref.txt,<br>bwa/genome.fa.{bwt,pac,ann,amb,sa}, hisat2/genome.fa.{1-8}.ht2,<br>bowtie2/genome.fa.*.bt2, star/<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view">
<summary>Exact rule DAG (multi-route truth — operational view)</summary>
<div class="ox-dag-card">
<a href="/assets/dag/oxo-flow-circrna-rules.svg?v=43363e99b7" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-circrna-rules.svg?v=43363e99b7" alt="oxo-flow-circrna rule-level detail" loading="lazy"></a>
</div>
</details>
<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card" markdown="1">

<a href="/assets/dag/oxo-flow-circrna.svg?v=f2a8884590" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-circrna.svg?v=f2a8884590" alt="oxo-flow-circrna pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-circrna — Circular RNA detection with four independent callers (CIRIquant, CIRCexplorer2, find_circ, circRNA_finder) and ensemble aggregation of same-strand calls supported by at least two distinct methods.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

Native oxo-flow design — no upstream port: steps implemented by this workflow are listed as in scope; alternate paths of the domain's conventional pipelines appear under excluded.

**In scope**

- aggregate
- aggregate_dataset
- circexplorer2
- circrna_finder
- ciriquant
- fastp
- find_circ
- multiqc
- report

**Excluded**

- none

## Live-test profile

Live evidence covers the default-parameters path on the shipped synthetic fixtures. On this minimal kit CIRIquant's CIRI2 statistical filters report zero junctions (completed step, empty BED) and find_circ detects the synthetic circle while the other callers report zero; the 2-method ensemble therefore writes an empty dataset matrix rather than failing, mirroring upstream channel semantics. A crashed caller still fails its rule.

**Not exercised by the live run**

- full-scale RNA-seq caller behaviour (CIRIquant statistical filters are designed for full-scale data)

Source: [workflow repository README](https://github.com/WangLabCSU/oxo-flow-circrna/blob/eea45d65e0a002c41569011c8800df60f97e2ee1/README.md#test).

## Links

- Repository: [oxo-flow-circrna](https://github.com/WangLabCSU/oxo-flow-circrna)
- Upstream: [WangLabCSU/oxo-flow-circrna](https://github.com/WangLabCSU/oxo-flow-circrna) @ `main`
- License: Apache-2.0 (this workflow) · Apache-2.0 (upstream)

Created on 2026-08-15 — this entry may lag behind upstream releases. See the repository's NOTICE for full attribution.
