---
title: "SRA-powered RNA-seq: .sra archives to differential expression"
description: "SRA-powered RNA-seq: .sra archives to differential expression — a oxo-flow workflow in transcriptomics, 13 rules, 9 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-auto-sra-rnaseq-pipeline</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>SRA-powered RNA-seq: .sra archives to differential expression</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-auto-sra-rnaseq-pipeline">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span><span class=ox-tag-sep></span><span class="ox-tag">bigwig</span><span class="ox-tag">deseq2</span><span class="ox-tag">differential-expression</span><span class="ox-tag">encode</span><span class="ox-tag">fasterq-dump</span><span class="ox-tag">fastp</span><span class="ox-tag ox-more-item">rna-seq</span><span class="ox-tag ox-more-item">sra</span><span class="ox-tag ox-more-item">star</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+3</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-auto-sra-rnaseq-pipeline" data-fleet-mode="full"></div>
<p class="ox-desc">Automated RNA-seq analysis from locally downloaded SRA archives to differential expression results: verify and symlink .sra files, fasterq-dump conversion to FASTQ, read merging across multiple SRR runs per sample, fastp trimming, STAR alignment with gene counts, BAM indexing, BPM-normalized bigWig signal tracks, a merged count matrix, and DESeq2 differential analysis with ashr shrinkage. Every tool is pinned to an exact conda version for reproducibility. Paired- and single-end samples are routed per sample via metadata (sample-group metadata + wildcard-scoped when predicates), and a second entry point (main_encode.oxoflow) covers the upstream ENCODE execution path.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-auto-sra-rnaseq-pipeline" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">13</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 20 threads / 10 GB per rule (align_and_count)">up to 20 threads / 10 GB per rule (align_and_count)</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">transcriptomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/xuzhougeng/auto_sra_rnaseq_pipeline">xuzhougeng/auto_sra_rnaseq_pipeline</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>main@923b9e9</code></span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2300.1"><code>10.48546/workflowhub.workflow.2300.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="sra-tools">sra-tools</span><span class="tchip" title="fastp">fastp</span><span class="tchip ox-more-item" title="star">star</span><span class="tchip ox-more-item" title="samtools">samtools</span><span class="tchip ox-more-item" title="deeptools">deeptools</span><span class="tchip ox-more-item" title="pandas">pandas</span><span class="tchip ox-more-item" title="bioconductor-deseq2">bioconductor-deseq2</span><span class="tchip ox-more-item" title="r-ashr">r-ashr</span><span class="tchip ox-more-item" title="r-data.table">r-data.table</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+7</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>SRA-powered RNA-seq pipeline</strong>: given locally downloaded .sra archives and a metadata sheet, it converts archives to FASTQ, trims with fastp, aligns with STAR while counting per-gene reads, builds normalized bigWig signal tracks, and runs DESeq2 differential expression with ashr shrinkage.</p>
<p><strong>1. Archive handoff</strong> — <code>get_sra</code> verifies the locally downloaded archives and symlinks each into sra/&lt;SRR&gt;/&lt;SRR&gt;.sra; <code>sra_dump</code> converts every sample's archives to FASTQ with fasterq-dump.</p>
<p><strong>2. Per-sample merge (PE vs SE route)</strong> — from the dumped FASTQs, <code>merge_R1_data</code> and <code>merge_R2_data</code> concatenate all SRR runs of a sample into one R1/R2 pair, while <code>merge_data</code> concatenates the single-end reads instead; each sample takes one route according to its paired metadata.</p>
<p><strong>3. Trim, align, count</strong> — paired reads pass through <code>data_clean_pair</code> (fastp) into <code>align_and_count</code> (STAR with GeneCounts quanting, yielding a sorted BAM and a per-gene ReadsPerGene table); single-end reads go through <code>data_clean_single</code> and <code>align_and_count_single</code>. Only one of these routes runs per sample.</p>
<p><strong>4. Index and signal tracks</strong> — both alignment routes converge here: <code>build_bam_index</code> indexes each BAM with samtools, and <code>bamtobw</code> uses bamCoverage to emit BPM-normalized bigWig tracks from the BAM plus its index.</p>
<p><strong>5. Count matrix and differential expression</strong> — <code>combine_count</code> merges all per-sample ReadsPerGene tables into one count matrix; <code>DGE_analysis</code> runs DESeq2 with ashr shrinkage to output the final R object, then cleans up the alignment directory and optionally emails results.</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-auto-sra-rnaseq-pipeline+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-auto-sra-rnaseq-pipeline` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline` clones the repo into `./oxo-flow-auto-sra-rnaseq-pipeline`, then `oxo-flow dry-run oxo-flow-auto-sra-rnaseq-pipeline/main.oxoflow` previews it. If `./oxo-flow-auto-sra-rnaseq-pipeline` already exists, reuse it and run only the dry-run command.


Downloads public data by accessions (network required); `--resume-failed` retries rules after transient download errors.

## Installation

**Engine.** oxo-flow >= 0.38.0 (tested with 0.38.0; CI-pinned release asset with SHA-256; single-end routing needs >= 0.15.0; the upstream failure-email hook is not declared pending engine support for cluster lifecycle hooks, Traitome/oxo-flow#1599)

**Toolchain.** conda envs — pinned

**Requirements.**

- Reference data: STAR index dir and matching GTF (config index / GTF, e.g. GRCh38), and effective_genome_size in bp for bamCoverage BPM normalization (default human GRCh38 2913022398); DGE expects Ensembl ENSG gene IDs
- Pre-downloaded .sra files at <sra_data_path>/<SRR>/<SRR>.sra and one metadata TSV row per sample (GSM); columns: Dataset GSE GSM gene method celline group group_name type platform SRR paired; SRR joins multiple runs with srr_separator; paired must be PAIRED or SINGLE; group must contain treat and control
- Sample list in [[sample_groups]] (cohort for PAIRED, single for SINGLE) and config db_id must match the metadata file (see README Usage)
- ENCODE path (main_encode.oxoflow): pre-downloaded FASTQs in 00_raw_data/ and metadata with sample / R1_file_accession / R2_file_accession / runtype columns
- Compute: up to 20 threads / 10 GB per rule (align_and_count); 8 (data_clean_pair); 10 (bamtobw); 4 (build_bam_index); at most 2 concurrent STAR alignments, merges and dumps; align 24h and dump 1h time limits
- Disk: FASTQ, BAM and bigWig intermediates — several tens of GB for a typical cohort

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy GTF = value" aria-label="Copy GTF = /data/reference/genome/GRCh38/Homo_sapiens.GRCh38.95.sort.gtf to clipboard" data-copy="GTF = /data/reference/genome/GRCh38/Homo_sapiens.GRCh38.95.sort.gtf">GTF</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>/data/reference/genome/GRCh38/Homo_sapiens.GRCh38.95.sort.gtf</code></td>
<td class="ox-p-desc">STAR index dir and GTF (upstream keys index / GTF).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bark = value" aria-label="Copy bark = false to clipboard" data-copy="bark = false">bark</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Bark / feishu push notifications (upstream config.yaml keys). Consumed by<br>the batch runner scripts/run_batch.py after each metadata file finishes<br>(upstream run.py). Keep off unless the endpoints are configured.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bark_api = value" aria-label="Copy bark_api =  to clipboard" data-copy="bark_api = ">bark_api</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Bark / feishu push notifications (upstream config.yaml keys). Consumed by<br>the batch runner scripts/run_batch.py after each metadata file finishes<br>(upstream run.py). Keep off unless the endpoints are configured.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy db_id = value" aria-label="Copy db_id = D21122 to clipboard" data-copy="db_id = D21122">db_id</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>D21122</code></td>
<td class="ox-p-desc">DB_ID — upstream: basename(metadata).replace(&quot;.txt&quot;, &quot;&quot;).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy feishu = value" aria-label="Copy feishu = false to clipboard" data-copy="feishu = false">feishu</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Bark / feishu push notifications (upstream config.yaml keys). Consumed by<br>the batch runner scripts/run_batch.py after each metadata file finishes<br>(upstream run.py). Keep off unless the endpoints are configured.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy feishu_api = value" aria-label="Copy feishu_api =  to clipboard" data-copy="feishu_api = ">feishu_api</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Bark / feishu push notifications (upstream config.yaml keys). Consumed by<br>the batch runner scripts/run_batch.py after each metadata file finishes<br>(upstream run.py). Keep off unless the endpoints are configured.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy index = value" aria-label="Copy index = /data/reference/genome/GRCh38/STAR to clipboard" data-copy="index = /data/reference/genome/GRCh38/STAR">index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>/data/reference/genome/GRCh38/STAR</code></td>
<td class="ox-p-desc">STAR index dir and GTF (upstream keys index / GTF).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mail = value" aria-label="Copy mail = false to clipboard" data-copy="mail = false">mail</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Email notification (upstream onsuccess + onerror). Keep off unless SMTP<br>is configured — the [workflow] on_error hook reuses these same keys.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mail_to = value" aria-label="Copy mail_to =  to clipboard" data-copy="mail_to = ">mail_to</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Email notification (upstream onsuccess + onerror). Keep off unless SMTP<br>is configured — the [workflow] on_error hook reuses these same keys.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy metadata = value" aria-label="Copy metadata = test/fixtures/metadata/D21122_6sample.txt to clipboard" data-copy="metadata = test/fixtures/metadata/D21122_6sample.txt">metadata</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/metadata/D21122_6sample.txt</code></td>
<td class="ox-p-desc">Metadata TSV (upstream key metadata). Columns:<br>Dataset GSE GSM gene method celline group group_name type platform SRR paired<br>The repo default points at the bundled example dataset (upstream doc/D21122.txt).<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sender = value" aria-label="Copy sender =  to clipboard" data-copy="sender = ">sender</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Email notification (upstream onsuccess + onerror). Keep off unless SMTP<br>is configured — the [workflow] on_error hook reuses these same keys.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sender_password = value" aria-label="Copy sender_password =  to clipboard" data-copy="sender_password = ">sender_password</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Email notification (upstream onsuccess + onerror). Keep off unless SMTP<br>is configured — the [workflow] on_error hook reuses these same keys.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sra_data_path = value" aria-label="Copy sra_data_path = sra to clipboard" data-copy="sra_data_path = sra">sra_data_path</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>sra</code></td>
<td class="ox-p-desc">Directory holding pre-downloaded .sra files, layout &lt;dir&gt;/&lt;SRR&gt;/&lt;SRR&gt;.sra<br>(upstream key sra_data_path).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy srr_separator = value" aria-label="Copy srr_separator = , to clipboard" data-copy="srr_separator = ,">srr_separator</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>,</code></td>
<td class="ox-p-desc">Separator joining multiple SRR runs per sample in the metadata SRR column.<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card" markdown="1">

<a href="/assets/dag/oxo-flow-auto-sra-rnaseq-pipeline.svg?v=76223b9572" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-auto-sra-rnaseq-pipeline.svg?v=76223b9572" alt="oxo-flow-auto-sra-rnaseq-pipeline pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-auto-sra-rnaseq-pipeline — Automated RNA-seq analysis from locally downloaded SRA archives to differential expression results: verify and symlink .sra files, fasterq-dump conversion to FASTQ, read merging across multiple SRR runs per sample, fastp trimming, STAR alignment with gene counts, BAM indexing, BPM-normalized bigWig signal tracks, a merged count matrix, and DESeq2 differential analysis with ashr shrinkage.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- get_sra
- data_conversion_pair
- data_conversion_single — shared sra_dump rule (fasterq-dump derives output naming from the archive)
- merge_R1_data
- merge_R2_data
- merge_data — single-end merge (scripts/merge_reads.py --read 0)
- data_clean_pair
- data_clean_single — single-end fastp
- align_and_count
- align_and_count_single — single-end STAR
- build_bam_index
- bamtobw
- combine_count
- DGE_analysis
- Snakefile_ENCODE — main_encode.oxoflow entry point (8 rules: data_clean_pair/single, align_and_count/single, build_bam_index, bamtobw, combine_count, DGE_analysis; DESeq2_diff_encode.R verbatim)
- run.py — scripts/run_batch.py (metadata validation, SRA checks, --restart-times 3, finished/failed dirs, notifications)
- slurm/config.yaml — profiles/slurm.toml (oxo-flow [cluster], opt-in via --profile slurm)
- config.yaml bark/feishu flags — scripts/notify.py (feishu verbatim; bark fixed from upstream no-op)
- scripts/update_json.py — copied byte-identical (external-orchestration tracker)

**Excluded**

- none

## Live-test profile

Live verification on the bench covered the paired default path and the single-end branch end-to-end through DESeq2 (single-end with a real-SRR 2v2 run). The ENCODE entry point (main_encode.oxoflow) is validate + dry-run verified only; a live run needs pre-downloaded ENCODE FASTQs. Real runs need a STAR index and GTF matching the metadata organism.

**Not exercised by the live run**

- main_encode.oxoflow (validate + dry-run only; live run requires pre-downloaded ENCODE FASTQs)

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline/blob/d58fb9059c069cdc1046a86ce917bded0b7e705f/README.md#test).

## Fidelity

Scope: the **default-parameters main execution path** (upstream `rule all`) plus the ENCODE entry point and the batch/slurm tooling. Rows cover every upstream rule; "not ported" rows carry a reason.

| Upstream rule | oxo-flow rule | Tool (version) | Notes |
|---|---|---|---|
| get_sra | `get_sra` | python 3.11 + pandas 3.0.5 | run: block ported to `scripts/get_sra.py` (identical symlink logic). Single-instance script rule (oxo-flow fans out over `{sample}`/`{pair_id}` only); iterates the same metadata SRR values. Splits multi-SRR values on `srr_separator` like the upstream merge input functions and run.py `check_sra_files` (upstream get_sra itself does not split — latent bug for multi-SRR rows). No declared outputs (per-SRR paths are dynamic). |
| data_conversion_pair | `sra_dump` | sra-tools 3.1.1 | `fasterq-dump sra/<SRR> -O sra` identical per SRR, one rule instance per sample; `limit_dump` cap preserved: `[resource_groups] limit_dump = { max = 2 }` (upstream run.py `--resources limit_dump=2`). The `when = "wildcard.paired == 'PAIRED'"` gate routes it to paired samples. Script deps (python/pandas) join the download env — oxo-flow runs one environment per rule, upstream split input function (base env) and command (download env). |
| data_conversion_single | `sra_dump` (same rule) | sra-tools 3.1.1 | Ported: fasterq-dump derives the output naming from the archive itself, so the two upstream rules collapse into one script rule (single-end archives produce `sra/{SRR}.fastq`; `scripts/dump_sra.py` verifies either output shape). Upstream needed two rules only because its DAG declared the output names statically. Per-sample routing via sample-group metadata (`paired = "PAIRED"/"SINGLE"`) + `when` gates. |
| merge_R1_data | `merge_R1_data` | coreutils `cat` (via python script) | Input function `get_merged_input_data_R1` ported to `scripts/merge_reads.py --read 1`; identical `cat … > 00_raw_data/{sample}_R1.fq`. Gated to PAIRED samples. `limit_merge` cap preserved: 1 unit per rule + `[resource_groups] limit_merge = { max = 2 }` (upstream run.py `--resources limit_merge=2`). |
| merge_R2_data | `merge_R2_data` | coreutils `cat` (via python script) | Same as above, `--read 2`. |
| merge_data | `merge_data` | coreutils `cat` (via python script) | Ported single-end branch: `scripts/merge_reads.py --read 0` consumes `sra/{SRR}.fastq` and `cat`s to `00_raw_data/{sample}.fq`; gated to SINGLE samples; same `limit_merge` cap. `--read 0` fails fast on a PAIRED sample (metadata `paired` column), matching upstream run.py's validation. |
| data_clean_pair | `data_clean_pair` | fastp 1.3.6 | Command byte-identical (`-w`, `-i/-I`, `-o/-O`, `-j log/{sample}.json`, `-h log/{sample}.html`, `&> log/{sample}_fastp.log`). Gated to PAIRED samples. Upstream does not pin fastp; resolved from bioconda on 2026-08-15. Threads 8 (upstream `fastp_threads` baked into `[rules.resources]`). |
| data_clean_single | `data_clean_single` | fastp 1.3.6 | Ported single-end branch: same fastp flags minus `-I/-O` (`-i 00_raw_data/{sample}.fq -o 01_clean_data/{sample}.fq`), threads 8; gated to SINGLE samples. |
| align_and_count | `align_and_count` | star 2.7.11b | Command byte-identical (flags, `--outFileNamePrefix`, `--limitBAMsortRAM $((10000 * 1000000))`, `--quantMode GeneCounts`, `--outTmpKeep None`, `mv …_Log.final.out` to log). Threads 20 (upstream `star_threads` baked in); gated to PAIRED samples. The attempt-based memory escalation lambda (`10000` first attempt, `60000*(attempt-1)` after) is not expressible — the port pins the first-attempt value (`resources.memory = "10G"`). star bumped 2.7.1a → 2.7.11b: the 2019-era binary stalls on modern hosts (live: 20h spin, zero progress). Single-end STAR is the separate `align_and_count_single` rule (same command, one `--readFilesIn` file, gated to SINGLE). |
| build_bam_index | `build_bam_index` | samtools 1.22 | `samtools index -@ 4 {input}` identical. samtools 1.22 pinned (1.24's htslib conflicts with star 2.7.11b; combo live-verified). |
| bamtobw | `bamtobw` | deeptools 3.5.6 | Command byte-identical (`-p 10 --binSize 50 --effectiveGenomeSize 2913022398 --normalizeUsing BPM -b … -o 04_bigwig/{sample}.bw`). Upstream does not pin deeptools; resolved from bioconda on 2026-08-15. |
| combine_count | `combine_count` | python 3.11 + pandas 3.0.5 | run: block ported verbatim to `scripts/combine_count.py` (same merge order and column renaming); per-sample counts gathered via `expand_inputs` over the sample list. Adds a fail-fast check that `[config] db_id` matches the metadata file name (upstream derives DB_ID at load time). Upstream runs in the snakemake base env (`snakemake==8.16 pandas`); snakemake itself is not needed — oxo-flow is the orchestrator. |
| DGE_analysis | `DGE_analysis` | R 4.3.2, DESeq2 1.42.0, ashr 2.2.63, data.table 1.17.8 | `scripts/DESeq2_diff.R` ported verbatim (design `~group`, contrast `treat`/`control`, `lfcShrink(type="ashr")`, saves exprSet + metadata + diffResults to the .Rds path). Env pins from the upstream Dockerfile (r432 env); r-data.table 1.17.8 pinned (1.18.4 requires r-base >= 4.4 and cannot solve with the pinned r-base 4.3.2); python added for the on_success mail hook. |
| onsuccess | `on_success` (DGE_analysis) | shell + smtplib | Upstream workflow-level `onsuccess` becomes the final rule's hook: `rm -rf 02_read_align` + conditional email via `scripts/send_mail.py` (port of `send_mail()`; the upstream `client.quit()` NameError on SMTP connection failure is fixed and notification failures exit 0 so they never fail a finished workflow). `mail` defaults to false, as upstream. |
| onerror | `[workflow] on_error` | shell + smtplib | Ported: the upstream workflow-level `onerror` email becomes the engine's workflow-level failure hook — shell run once in the workflow root when the run reaches a terminal state with at least one failed rule, guarded by `mail` (default false = no-op, behavior unchanged). It sends subject "snakemake run failed" via the same `scripts/send_mail.py` as on_success, with the run counters (`{succeeded}`/`{failed}`/`{skipped}`), `{config.db_id}` and `{workdir}` in the body (the upstream body is the snakemake log; the engine log lives under `.oxo-flow/logs/`). Best-effort: a failed hook is a warning, never a run-status change, and notification failures exit 0. Fires on engine >= 0.17.0; older engines ignore the unknown `[workflow]` key. |
| Snakefile_ENCODE | `main_encode.oxoflow` (8 rules) | fastp 1.3.6, star 2.7.11b, samtools 1.22, deeptools 3.5.6, R 4.3.2 | Ported entry point: ENCODE metadata columns (`R1_file_accession`/`R2_file_accession`/`runtype`), `scripts/DESeq2_diff_encode.R` copied verbatim, pre-downloaded FASTQ inputs. `get_raw_data` input function → `scripts/clean_encode.py` (byte-identical fastp command; pandas added to envs/preprocess.yaml for it). Two upstream latent bugs fixed (documented deviations): `data_clean_pair` IndexErrors on single-ended samples, and `align_and_count` declares fixed r1/r2 inputs — both split into paired/single rules gated by `runtype`. Upstream `use_download`/`download_path` is dead code (computed, never read) — dropped. |
| run.py | `scripts/run_batch.py` | python 3.11 + pandas 3.0.5 | Batch runner ported: metadata validation and SRA checks verbatim; drives `oxo-flow run … metadata=… db_id=… -j N -r 3` per metadata file (upstream `--restart-times 3`); moves files to `finished/`/`failed/`; bark/feishu via notify.py; summary stats. `--cores` default 79 like upstream; `--profile` maps to upstream `--executor_profile_path`; `--unlock`/`--rerun-incomplete`/`--latency-wait` are native oxo-flow checkpoint semantics — nothing to do. |
| slurm/config.yaml | `profiles/slurm.toml` ([cluster]) | — | Ported: `executor: slurm` → `backend = "slurm"`, `jobs: 100` → `max_submitted = 100`, `runtime=120` → `walltime = "2h"`. Upstream set-threads/set-resources live in the workflow's per-rule resources; the cluster-only align mem bump (64000) is not expressible in a profile, so the pinned 10G applies on the cluster too. Opt-in: `oxo-flow run gh:oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline --profile slurm`. |
| config.yaml bark/feishu | `scripts/notify.py` | python 3.11 | Notification helpers ported: `feishu_notification` verbatim from upstream `scripts/utilize.py`; `bark_notification` fixed — the upstream function is a silent no-op (assigns `base_url`, never sends), the port implements the intended GET `{api}/oxo-flow/{contents}`. Notification failures exit 1 but never change a run's outcome (run_batch.py). |
| scripts/update_json.py | `scripts/update_json.py` (verbatim) | python 3.11 | Copied byte-identical — external-orchestration `file_dict.json` tracker; no caller in either workflow, same as upstream. |
| pigz_threads config key | dropped | — | The upstream pigz pipe is commented out (merge rules use plain `cat`) — no behavior lost. |

**Port-level conventions** (config-shape deviations, commands unchanged):
upstream derives the sample list (GSM column), the per-sample SRR lists and
DB_ID from the metadata TSV at load time; the port declares the samples in
`[[sample_groups]]` (cohort = PAIRED, single = SINGLE), reads SRR lists in
the ported scripts, and takes DB_ID from `[config] db_id` — all three must
match the metadata file (see the repo README Usage). Upstream
`fastp_threads`/`star_threads` config keys are baked into
`[rules.resources] threads` (oxo-flow resource numbers are literals).
Upstream example metadata `doc/D21122.txt` (16 GSM samples, all PAIRED)
ships as the default fixture at test/fixtures/metadata/D21122.txt.

<details class="ox-evidence" markdown="1"><summary>Verification evidence</summary>

full-line: paired default path + single-end branch — both live-verified on bioinfo-wsx (engine 0.15.0 with the wildcard-when fix #199): single-end 2v2 real-SRR run through DESeq2 PASS; ENCODE entry (main_encode.oxoflow) validate + dry-run verified — a live run needs pre-downloaded ENCODE FASTQs

</details>

## Links

- Repository: [oxo-flow-auto-sra-rnaseq-pipeline](https://github.com/oxo-flow-community/oxo-flow-auto-sra-rnaseq-pipeline)
- Upstream: [xuzhougeng/auto_sra_rnaseq_pipeline](https://github.com/xuzhougeng/auto_sra_rnaseq_pipeline) @ `main`
- License: Apache-2.0 (this workflow) · none (upstream)

Created on 2026-08-15 — this entry may lag behind upstream releases. See the repository's NOTICE for full attribution.
