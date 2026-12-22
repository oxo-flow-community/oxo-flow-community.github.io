---
title: "RNA-seq: STAR alignment, DESeq2 differential expression and QC"
description: "RNA-seq: STAR alignment, DESeq2 differential expression and QC — a snakemake workflow in transcriptomics, 29 rules, 16 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-rnaseq-star-deseq2</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>RNA-seq: STAR alignment, DESeq2 differential expression and QC</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-rnaseq-star-deseq2" data-rating-coverage="default-path">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--sn"><span class="dot" aria-hidden="true"></span>snakemake port</span><span class=ox-tag-sep></span><span class="ox-tag">rna-seq</span><span class="ox-tag">differential-expression</span><span class="ox-tag">deseq2</span><span class="ox-tag">star</span><span class="ox-tag">fastp</span><span class="ox-tag">rseqc</span><span class="ox-tag ox-more-item">multiqc</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+1</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-rnaseq-star-deseq2" data-fleet-mode="full"></div>
<p class="ox-desc">End-to-end RNA-seq differential-expression analysis with STAR and DESeq2: Ensembl reference download over HTTPS (URLs derived from ref_species/ref_release/ref_build), fastp trimming, STAR alignment with gene counts, RSeQC QC + MultiQC, count matrix with technical-replicate collapse, Ensembl biomaRt gene-symbol annotation, and DESeq2 (normalized counts, PCA plots, per-contrast results with ashr shrinkage and MA plots). Every tool is pinned to an exact conda version for reproducibility (curl included). Per-unit upstream semantics are ported via the engine metadata binding: the units sheet doubles as the metadata table, so per-unit fastp_adapters/fastp_extra overrides and per-unit SRA accessions (the get_sra auto-feed) resolve per unit with the global config as fallback. Config keys are wired end-to-end: samples_file and diffexp_model feed deseq2_init (validated, fail-closed), pca_variables drives the PCA scatter rule, and the multi-contrast contrast_variables/contrast_levels lists are indexed per contrast id. Non-default upstream branches are config-gated and off by default: SRA download (get_sra), single-end mode (fastp_se + star_align_se), raw-read alignment (trimming_activate = false), bwa index and samtools faidx.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-rnaseq-star-deseq2" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-rnaseq-star-deseq2</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-rnaseq-star-deseq2" data-rating-style="text" data-rating-coverage="default-path">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">29</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 24 CPUs per rule (star_align)">up to 24 CPUs per rule (star_align)</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--sn"><span class="dot" aria-hidden="true"></span>snakemake port</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">transcriptomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/snakemake-workflows/rna-seq-star-deseq2">snakemake-workflows/rna-seq-star-deseq2</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>v3.1.2</code></span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2290.1"><code>10.48546/workflowhub.workflow.2290.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="star">star</span><span class="tchip" title="fastp">fastp</span><span class="tchip ox-more-item" title="rseqc">rseqc</span><span class="tchip ox-more-item" title="gffutils">gffutils</span><span class="tchip ox-more-item" title="pandas">pandas</span><span class="tchip ox-more-item" title="multiqc">multiqc</span><span class="tchip ox-more-item" title="bioconductor-deseq2">bioconductor-deseq2</span><span class="tchip ox-more-item" title="r-stringr">r-stringr</span><span class="tchip ox-more-item" title="r-ashr">r-ashr</span><span class="tchip ox-more-item" title="bioconductor-biomart">bioconductor-biomart</span><span class="tchip ox-more-item" title="r-tidyverse">r-tidyverse</span><span class="tchip ox-more-item" title="r-dbplyr">r-dbplyr</span><span class="tchip ox-more-item" title="sra-tools">sra-tools</span><span class="tchip ox-more-item" title="bwa">bwa</span><span class="tchip ox-more-item" title="samtools">samtools</span><span class="tchip ox-more-item" title="curl">curl</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+14</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-rnaseq-star-deseq2</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>RNA-seq differential-expression pipeline</strong> (STAR alignment + DESeq2): given a reference genome and sequencing reads, it aligns, counts, and delivers per-gene expression, differential expression and PCA plots, with quality checks along the way.</p>
<p><strong>1. Inputs and reference prep</strong> — <code>get_genome</code> fetches the reference genome and <code>get_annotation</code> the gene annotation (GTF), while <code>get_sra</code> fetches the sequencing reads. The genome also produces two auxiliary indexes: <code>bwa_index</code> (BWA index) and <code>genome_faidx</code> (FASTA index).</p>
<p><strong>2. STAR index</strong> — <code>star_index</code> builds the alignment index from the genome + annotation; every alignment step below depends on it.</p>
<p><strong>3. Read QC + alignment (four parallel routes)</strong> — paired-end (PE) reads are quality-trimmed by <code>fastp_pe</code> then aligned by <code>star_align</code>; single-end (SE) reads go through <code>fastp_se</code> and <code>star_align_se</code>. Two further routes align <strong>raw, untrimmed</strong> reads directly: <code>star_align_raw</code> (PE) and <code>star_align_se_raw</code> (SE). The run picks PE or SINGLE based on the sample configuration, so 1–2 of the 4 routes actually execute per run.</p>
<p><strong>4. Converged alignment outputs</strong> — the four routes' BAMs converge into the analysis entry (a hidden junction in the engine), feeding counting and quality simultaneously.</p>
<p><strong>5. Counting and differential analysis</strong> — <code>count_matrix</code> builds the per-gene expression matrix; it directly produces <code>gene_2_symbol_counts</code> (gene-symbol counts) and enters <code>deseq2_init</code>. The init step fans out to <code>deseq2</code> (the DESeq2 analysis, exported as <code>gene_2_symbol_diffexp</code> differential-expression table), <code>gene_2_symbol_normcounts</code> (normalised counts), and three PCA rules (<code>pca_treatment_1</code>, <code>pca_treatment_2</code>, <code>pca_jointly_handled</code>).</p>
<p><strong>6. Quality and aggregate reporting</strong> — <code>rseqc_gtf2bed</code> converts the annotation to a BED the 8 RSeQC checks can read (<code>rseqc_junction_annotation</code>, <code>rseqc_junction_saturation</code>, <code>rseqc_stat</code>, <code>rseqc_infer</code>, <code>rseqc_innerdis</code>, <code>rseqc_readdis</code>, <code>rseqc_readdup</code>, <code>rseqc_readgc</code>); <code>multiqc</code> finally aggregates alignment and QC results into one report.</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described product relationships follow the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-rnaseq-star-deseq2+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-rnaseq-star-deseq2
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-rnaseq-star-deseq2` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-rnaseq-star-deseq2@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-rnaseq-star-deseq2` clones the repo into `./oxo-flow-rnaseq-star-deseq2`, then `oxo-flow dry-run oxo-flow-rnaseq-star-deseq2/main.oxoflow` previews it. If `./oxo-flow-rnaseq-star-deseq2` already exists, reuse it and run only the dry-run command.


Needs reference genome, annotation and reads — see Requirements.

## Installation

**Engine.** oxo-flow >= 0.17.0 (the scatter-script substitution used by pca, per-unit fastp_adapters/fastp_extra lookup, the SRA auto-feed {meta.*} binding, and the report = caption annotations all need >= 0.17.0; validated/CI-pinned on v0.38.0)

**Toolchain.** conda envs — pinned

**Requirements.**

- paired-end FASTQ reads per config/units.tsv (raw/<unit-key>_R1.fastq.gz / _R2.fastq.gz) and sample conditions in config/samples.tsv
- reference genome + annotation downloaded automatically over HTTPS from Ensembl (URLs derived from ref_species/ref_release/ref_build; default GRCh38, release 114) — network access required (also for biomaRt gene-symbol annotation)
- compute: up to 24 CPUs per rule (star_align); 8 (fastp_pe); 4 (fastp_se, star_index); no per-rule memory limits configured in the workflow
- disk: several tens of GB — ~30 GB GRCh38 STAR index, plus BAMs and trimmed reads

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-rnaseq-star-deseq2
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-rnaseq-star-deseq2
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-rnaseq-star-deseq2 key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy annotation_gtf = value" aria-label="Copy annotation_gtf =  to clipboard" data-copy="annotation_gtf = ">annotation_gtf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Local reference overrides: set to a local FASTA/GTF to skip the Ensembl<br>download entirely (offline machines, tiny test runs). Empty = download<br>(the upstream-faithful default). A tiny synthetic kit ships at<br>test/fixtures/reference/ with matching reads in raw-synthetic/.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy annotation_url = value" aria-label="Copy annotation_url = ftp://ftp.ensembl.org/pub/release-115/gtf/homo_sapiens/Homo_sapiens.GRCh38.115.gtf.gz to clipboard" data-copy="annotation_url = ftp://ftp.ensembl.org/pub/release-115/gtf/homo_sapiens/Homo_sapiens.GRCh38.115.gtf.gz">annotation_url</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>ftp://ftp.ensembl.org/pub/release-115/gtf/homo_sapiens/Homo_sapiens.GRCh38.115.gtf.gz</code></td>
<td class="ox-p-desc">Local reference overrides: set to a local FASTA/GTF to skip the Ensembl<br>download entirely (offline machines, tiny test runs). Empty = download<br>(the upstream-faithful default). A tiny synthetic kit ships at<br>test/fixtures/reference/ with matching reads in raw-synthetic/.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy biomart_species = value" aria-label="Copy biomart_species = hsapiens to clipboard" data-copy="biomart_species = hsapiens">biomart_species</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>hsapiens</code></td>
<td class="ox-p-desc">biomaRt species dataset suffix (upstream get_bioc_species_name()).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bwa_index_activate = value" aria-label="Copy bwa_index_activate = false to clipboard" data-copy="bwa_index_activate = false">bwa_index_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Activate the BWA index / samtools faidx rules. Upstream declares both but<br>its default path never requests them (snakemake lazy evaluation); oxo-flow<br>runs every rule in the file, so both are gated off unless activated.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy contrast_exprs = value" aria-label="Copy contrast_exprs =  to clipboard" data-copy="contrast_exprs = ">contrast_exprs</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">String-form DESeq2 contrasts (upstream diffexp.contrasts string entries,<br>e.g. &#x27;list(c(&quot;treatment_1_treated_vs_untreated&quot;, ...))&#x27;). Semicolon-joined<br>list parallel to <code>contrasts</code>; an empty entry = list-form for that<br>contrast. Entries are R expressions evaluated by DESeq2: use single<br>quotes for R strings (the value is double-quoted on the shell command<br>line) and no semicolons inside an entry.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy contrast_levels = value" aria-label="Copy contrast_levels = treated to clipboard" data-copy="contrast_levels = treated">contrast_levels</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>treated</code></td>
<td class="ox-p-desc">Contrasts (upstream: diffexp.contrasts). One comma-joined entry per<br>contrast: contrast id, its variable_of_interest, its level_of_interest.<br>The base level comes from diffexp_base_levels.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy contrast_variables = value" aria-label="Copy contrast_variables = treatment_1 to clipboard" data-copy="contrast_variables = treatment_1">contrast_variables</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>treatment_1</code></td>
<td class="ox-p-desc">Contrasts (upstream: diffexp.contrasts). One comma-joined entry per<br>contrast: contrast id, its variable_of_interest, its level_of_interest.<br>The base level comes from diffexp_base_levels.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy contrasts = value" aria-label="Copy contrasts = treatment_1 to clipboard" data-copy="contrasts = treatment_1">contrasts</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>treatment_1</code></td>
<td class="ox-p-desc">Contrasts (upstream: diffexp.contrasts). One comma-joined entry per<br>contrast: contrast id, its variable_of_interest, its level_of_interest.<br>The base level comes from diffexp_base_levels.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy diffexp_base_levels = value" aria-label="Copy diffexp_base_levels = untreated,untreated to clipboard" data-copy="diffexp_base_levels = untreated,untreated">diffexp_base_levels</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>untreated,untreated</code></td>
<td class="ox-p-desc">Differential expression (upstream: diffexp.*). Comma-joined lists mirror<br>the upstream nested tables; positions pair up (treatment_1 -&gt; untreated,<br>treatment_2 -&gt; untreated).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy diffexp_batch_effects = value" aria-label="Copy diffexp_batch_effects = jointly_handled to clipboard" data-copy="diffexp_batch_effects = jointly_handled">diffexp_batch_effects</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>jointly_handled</code></td>
<td class="ox-p-desc">Differential expression (upstream: diffexp.*). Comma-joined lists mirror<br>the upstream nested tables; positions pair up (treatment_1 -&gt; untreated,<br>treatment_2 -&gt; untreated).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy diffexp_model = value" aria-label="Copy diffexp_model =  to clipboard" data-copy="diffexp_model = ">diffexp_model</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Differential expression (upstream: diffexp.*). Comma-joined lists mirror<br>the upstream nested tables; positions pair up (treatment_1 -&gt; untreated,<br>treatment_2 -&gt; untreated).<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy diffexp_variables = value" aria-label="Copy diffexp_variables = treatment_1,treatment_2 to clipboard" data-copy="diffexp_variables = treatment_1,treatment_2">diffexp_variables</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>treatment_1,treatment_2</code></td>
<td class="ox-p-desc">Differential expression (upstream: diffexp.*). Comma-joined lists mirror<br>the upstream nested tables; positions pair up (treatment_1 -&gt; untreated,<br>treatment_2 -&gt; untreated).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fastp_adapters = value" aria-label="Copy fastp_adapters = --detect_adapter_for_pe to clipboard" data-copy="fastp_adapters = --detect_adapter_for_pe">fastp_adapters</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>--detect_adapter_for_pe</code></td>
<td class="ox-p-desc">fastp adapter args and extra args (upstream: per-unit columns<br>fastp_adapters / fastp_extra in config/units.tsv, looked up per unit via<br>the metadata binding — {meta.fastp_adapters} / {meta.fastp_extra} render<br>per unit and these global keys are the per-unit defaults when a unit&#x27;s<br>column is empty; equal the upstream defaults). fastp_adapters_se matches<br>the upstream single-end default (&quot;&quot;).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fastp_adapters_se = value" aria-label="Copy fastp_adapters_se =  to clipboard" data-copy="fastp_adapters_se = ">fastp_adapters_se</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">fastp adapter args and extra args (upstream: per-unit columns<br>fastp_adapters / fastp_extra in config/units.tsv, looked up per unit via<br>the metadata binding — {meta.fastp_adapters} / {meta.fastp_extra} render<br>per unit and these global keys are the per-unit defaults when a unit&#x27;s<br>column is empty; equal the upstream defaults). fastp_adapters_se matches<br>the upstream single-end default (&quot;&quot;).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fastp_extra = value" aria-label="Copy fastp_extra = --trim_poly_x --poly_x_min_len 7 --trim_poly_g --poly_g_min_len 7 to clipboard" data-copy="fastp_extra = --trim_poly_x --poly_x_min_len 7 --trim_poly_g --poly_g_min_len 7">fastp_extra</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>--trim_poly_x --poly_x_min_len 7 --trim_poly_g --poly_g_min_len 7</code></td>
<td class="ox-p-desc">fastp adapter args and extra args (upstream: per-unit columns<br>fastp_adapters / fastp_extra in config/units.tsv, looked up per unit via<br>the metadata binding — {meta.fastp_adapters} / {meta.fastp_extra} render<br>per unit and these global keys are the per-unit defaults when a unit&#x27;s<br>column is empty; equal the upstream defaults). fastp_adapters_se matches<br>the upstream single-end default (&quot;&quot;).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy genome_faidx_activate = value" aria-label="Copy genome_faidx_activate = false to clipboard" data-copy="genome_faidx_activate = false">genome_faidx_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Activate the BWA index / samtools faidx rules. Upstream declares both but<br>its default path never requests them (snakemake lazy evaluation); oxo-flow<br>runs every rule in the file, so both are gated off unless activated.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy genome_fasta = value" aria-label="Copy genome_fasta =  to clipboard" data-copy="genome_fasta = ">genome_fasta</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Local reference overrides: set to a local FASTA/GTF to skip the Ensembl<br>download entirely (offline machines, tiny test runs). Empty = download<br>(the upstream-faithful default). A tiny synthetic kit ships at<br>test/fixtures/reference/ with matching reads in raw-synthetic/.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy genome_url = value" aria-label="Copy genome_url = https://ftp.ensembl.org/pub/release-115/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.primary_assembly.fa.gz to clipboard" data-copy="genome_url = https://ftp.ensembl.org/pub/release-115/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.primary_assembly.fa.gz">genome_url</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>https://ftp.ensembl.org/pub/release-115/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.primary_assembly.fa.gz</code></td>
<td class="ox-p-desc">Local reference overrides: set to a local FASTA/GTF to skip the Ensembl<br>download entirely (offline machines, tiny test runs). Empty = download<br>(the upstream-faithful default). A tiny synthetic kit ships at<br>test/fixtures/reference/ with matching reads in raw-synthetic/.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy genome_url_toplevel = value" aria-label="Copy genome_url_toplevel = https://ftp.ensembl.org/pub/release-115/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.toplevel.fa.gz to clipboard" data-copy="genome_url_toplevel = https://ftp.ensembl.org/pub/release-115/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.toplevel.fa.gz">genome_url_toplevel</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>https://ftp.ensembl.org/pub/release-115/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.toplevel.fa.gz</code></td>
<td class="ox-p-desc">Local reference overrides: set to a local FASTA/GTF to skip the Ensembl<br>download entirely (offline machines, tiny test runs). Empty = download<br>(the upstream-faithful default). A tiny synthetic kit ships at<br>test/fixtures/reference/ with matching reads in raw-synthetic/.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy pca_activate = value" aria-label="Copy pca_activate = true to clipboard" data-copy="pca_activate = true">pca_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">PCA (upstream: pca.activate / pca.labels). pca_variables is the derived<br>upstream list (variables_of_interest + batch_effects + labels), kept<br>explicit here — keep it in sync with the diffexp keys below.<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy pca_labels = value" aria-label="Copy pca_labels =  to clipboard" data-copy="pca_labels = ">pca_labels</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">PCA (upstream: pca.activate / pca.labels). pca_variables is the derived<br>upstream list (variables_of_interest + batch_effects + labels), kept<br>explicit here — keep it in sync with the diffexp keys below.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy pca_variables = value" aria-label="Copy pca_variables = treatment_1,treatment_2,jointly_handled to clipboard" data-copy="pca_variables = treatment_1,treatment_2,jointly_handled">pca_variables</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>treatment_1,treatment_2,jointly_handled</code></td>
<td class="ox-p-desc">PCA (upstream: pca.activate / pca.labels). pca_variables is the derived<br>upstream list (variables_of_interest + batch_effects + labels), kept<br>explicit here — keep it in sync with the diffexp keys below.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy raw_dir = value" aria-label="Copy raw_dir = test/fixtures/raw to clipboard" data-copy="raw_dir = test/fixtures/raw">raw_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/raw</code></td>
<td class="ox-p-desc">Directory holding &lt;unit-key&gt;_R1.fastq.gz / _R2.fastq.gz per config/units.tsv.<br>The repo default ships the tiny test fixtures; point this at your data<br>(e.g. &quot;raw&quot;).<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ref_build = value" aria-label="Copy ref_build = GRCh38 to clipboard" data-copy="ref_build = GRCh38">ref_build</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>GRCh38</code></td>
<td class="ox-p-desc">Reference (upstream: ref.species / ref.release / ref.build). The download<br>URLs below are the Ensembl URLs the wrappers resolve for these values.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ref_release = value" aria-label="Copy ref_release = 115 to clipboard" data-copy="ref_release = 115">ref_release</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>115</code></td>
<td class="ox-p-desc">Reference (upstream: ref.species / ref.release / ref.build). The download<br>URLs below are the Ensembl URLs the wrappers resolve for these values.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ref_species = value" aria-label="Copy ref_species = homo_sapiens to clipboard" data-copy="ref_species = homo_sapiens">ref_species</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>homo_sapiens</code></td>
<td class="ox-p-desc">Reference (upstream: ref.species / ref.release / ref.build). The download<br>URLs below are the Ensembl URLs the wrappers resolve for these values.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy single_end = value" aria-label="Copy single_end = false to clipboard" data-copy="single_end = false">single_end</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Single-end mode (upstream decides per sample from the units.tsv fq2/sra<br>columns; the port applies it globally — engine rules have fixed input<br>arities). Single-end units provide only &lt;unit-key&gt;_R1.fastq.gz. Default<br>false = the paired-end path.<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sra_accessions = value" aria-label="Copy sra_accessions =  to clipboard" data-copy="sra_accessions = ">sra_accessions</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">SRA auto-feed master switch (upstream get_sra branch: units whose fq1/fq2<br>are empty carry an sra accession in config/units.tsv). Any non-empty value<br>enables the per-unit download; each unit&#x27;s accession comes from its units<br>sheet sra column (the {meta.sra} lookup), and reads land at<br>&lt;raw_dir&gt;/&lt;unit-key&gt;_R{1,2}.fastq.gz (the raw_dir convention) so the<br>trimming/alignment rules consume them automatically (upstream<br>get_units_fastqs). Default empty = no SRA download. Requires oxo-flow &gt;=<br>0.17.0 — on older engines keep this empty (the per-unit sra column is not<br>read, and the gate then stays closed).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy star_align_extra = value" aria-label="Copy star_align_extra =  to clipboard" data-copy="star_align_extra = ">star_align_extra</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">STAR extra params (upstream: params.star.index / params.star.align).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy star_index_extra = value" aria-label="Copy star_index_extra =  to clipboard" data-copy="star_index_extra = ">star_index_extra</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">STAR extra params (upstream: params.star.index / params.star.align).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trimming_activate = value" aria-label="Copy trimming_activate = true to clipboard" data-copy="trimming_activate = true">trimming_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">Trimming (upstream: trimming.activate). With trimming off, the port&#x27;s<br>star_align_raw / star_align_se_raw variants feed the raw reads to STAR,<br>mirroring the upstream rewiring (get_fq with trimming.activate = False).<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy units_file = value" aria-label="Copy units_file = config/units.tsv to clipboard" data-copy="units_file = config/units.tsv">units_file</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>config/units.tsv</code></td>
<td class="ox-p-desc">Sample sheet (TSV: sample_name, condition, ...) and unit sheet<br>(TSV: sample_name, unit_name, fq1, fq2, sra, fastp_adapters, fastp_extra,<br>strandedness). Upstream: config[&quot;samples&quot;] / config[&quot;units&quot;]. The unit<br>sheet&#x27;s first column is the composite unit key (&lt;sample&gt;-&lt;unit&gt;, the<br>{sample} wildcard) and doubles as the [workflow] metadata_file table<br>above; scripts/count-matrix.py reads the sample/unit/strandedness columns.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view">
<summary>Exact rule DAG (multi-route truth — operational view)</summary>
<div class="ox-dag-card ox-dag-card--wide">
<a href="/assets/dag/oxo-flow-rnaseq-star-deseq2-rules.svg?v=9f376aa803" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-rnaseq-star-deseq2-rules.svg?v=9f376aa803" alt="oxo-flow-rnaseq-star-deseq2 rule-level detail" loading="lazy"></a>
</div>
</details>
<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card ox-dag-card--wide" markdown="1">

<a href="/assets/dag/oxo-flow-rnaseq-star-deseq2.svg?v=5347fe2c76" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-rnaseq-star-deseq2.svg?v=5347fe2c76" alt="oxo-flow-rnaseq-star-deseq2 pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-rnaseq-star-deseq2 — End-to-end RNA-seq differential-expression analysis with STAR and DESeq2: Ensembl reference download over HTTPS (URLs derived from ref_species/ref_release/ref_build), fastp trimming, STAR alignment with gene counts, RSeQC QC + MultiQC, count matrix with technical-replicate collapse, Ensembl biomaRt gene-symbol annotation, and DESeq2 (normalized counts, PCA plots, per-contrast results with ashr shrinkage and MA plots).</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- bwa_index
- count_matrix
- deseq2
- deseq2_init
- fastp_pe
- fastp_se
- gene_2_symbol_counts
- gene_2_symbol_diffexp
- gene_2_symbol_normcounts
- genome_faidx
- get_annotation
- get_genome
- get_sra
- multiqc
- pca_jointly_handled
- pca_treatment_1
- pca_treatment_2
- rseqc_gtf2bed
- rseqc_infer
- rseqc_innerdis
- rseqc_junction_annotation
- rseqc_junction_saturation
- rseqc_readdis
- rseqc_readdup
- rseqc_readgc
- rseqc_stat
- star_align
- star_align_raw
- star_align_se
- star_align_se_raw
- star_index

**Excluded**

- none

**Not applicable** (upstream-absent features, boilerplate, dead code, deliberate non-goals — see the excluded-key taxonomy in [Traitome/oxo-flow#267](https://github.com/Traitome/oxo-flow/issues/267))

- Snakemake report artifacts — the per-rule caption half IS ported: fastp_pe/fastp_se/pca_*/deseq2 carry `report = "…"` annotations (engine 0.17.0+, rendered by the engine's rule-captions report section), translating the StaticText content of upstream workflow/report/fastp.rst, pca.rst, diffexp.rst. The remaining machinery (workflow-level `report:` directive, snakemake --report sphinx HTML book with figures embedded) is Snakemake-specific reporting infrastructure, not analysis logic — covered by the engine-native report (`oxo-flow report`, html/md/pdf) which renders execution state and rule captions natively.

## Live-test profile

The live run executes the default path on the synthetic fixture kit with operator profile overrides for the fixture genome, annotation, raw reads and offline gene-symbol map, instead of the default Ensembl GRCh38 download and biomaRt annotation. The fixture symbol map is synthetic test data (g1-g400 to SYN1-SYN400), not real gene symbols.

**Profile overrides**

- genome_fasta=test/fixtures/reference/genome.fa
- annotation_gtf=test/fixtures/reference/genes.gtf
- raw_dir=test/fixtures/raw (shipped default)
- gene_symbol_map=test/fixtures/reference/gene_symbol_map.tsv

**Not exercised by the live run**

- default Ensembl GRCh38 genome/annotation download (get_genome, get_annotation)
- online biomaRt gene-symbol annotation (gene_symbol_map empty by default)
- gated branches off by default: bwa_index, genome_faidx, fastp_se, get_sra

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-rnaseq-star-deseq2/blob/2fdb74c51fca9971c58f8c91e4f621a96152dad7/README.md#fidelity).

## Fidelity

Scope: the **default-parameters main execution path** (upstream `rule all`).
Rows cover every upstream rule; "not ported" rows carry a reason. Upstream
rules use snakemake wrappers v7.2.0 (`bio/fastp`, `bio/star/*`,
`bio/multiqc`, `bio/reference/ensembl-*`, `bio/samtools/faidx`,
`bio/bwa/index`, `bio/sra-tools/fasterq-dump`) whose conda pins were carried
over verbatim. Rules that upstream declares but never runs in the default
path (get_sra, fastp_se, bwa_index, genome_faidx) and the alternate
trimming/SE wiring are ported as config-gated rules (see the `when`/flag
notes per row); they appear as `skip` in the default dry-run plan.

| Upstream rule | oxo-flow rule | Tool (version) | Notes |
|---|---|---|---|
| get_genome | `get_genome` | curl (system) + Ensembl FTP/HTTPS | ensembl-sequence wrapper: primary_assembly URL with toplevel fallback; probe/fallback restructured into shell, HTTPS branch only (upstream also probes FTP) |
| get_annotation | `get_annotation` | curl (system) + Ensembl FTP/HTTPS | ensembl-annotation wrapper, identical URL + `gzip -d` logic |
| star_index | `star_index` | STAR 2.7.11b | star/index wrapper verbatim; tmpdir moved to `.oxo-flow/tmp/star_index` |
| fastp_pe | `fastp_pe` | fastp 1.0.1 | fastp wrapper verbatim (extra + adapters + reads + trimmed + json + html ordering); upstream per-unit `fastp_adapters`/`fastp_extra` lookup() columns → per-unit `{meta.fastp_adapters}`/`{meta.fastp_extra}` from the units sheet (`config/units.tsv`), with the global `[config] fastp_adapters`/`fastp_extra` as per-unit defaults (empty column → global value, both equal upstream defaults) |
| star_align | `star_align` (+ `star_align_raw`, `star_align_se`, `star_align_se_raw`) | STAR 2.7.11b | star/align wrapper verbatim: `--outSAMtype BAM SortedByCoordinate --quantMode GeneCounts --sjdbGTFfile "<gtf>"` in the upstream extra-string order, `--readFilesCommand gunzip -c`, `--outStd BAM_SortedByCoordinate` to the BAM, `cat` of ReadsPerGene/SJ/Logs out of the tmp prefix. Upstream's one rule takes trimmed or raw, one or two reads per sample (get_fq + units.tsv); engine rules have fixed input patterns, so the port makes the 2×2 matrix explicit: PE-trimmed (default), PE-raw (`trimming_activate = false`), SE-trimmed, SE-raw — each gated so exactly one variant is active |
| get_sra | `get_sra` | sra-tools 3.2.1 | fasterq-dump wrapper verbatim (`-x`, tmpdir via `mktemp -d`, log `logs/get-sra/{sample}.log`); per-unit auto-feed ported via the units sheet `sra` column: `{meta.sra}` routes each unit to its own accession, gated on `config.sra_accessions != ''` as the master switch (default empty → skip; upstream triggers per unit from the same column). Deviation: upstream writes uncompressed `sra/{accession}_1.fastq` and get_units_fastqs binds them as inputs; the port gzips into `<raw_dir>/<unit-key>_R{1,2}.fastq.gz` (the raw_dir naming convention) so the trimming/alignment rules consume the reads without per-unit input binding. On engines < 0.17.0 keep the default empty `sra_accessions` — the per-unit auto-feed requires the `{meta.*}` binding (oxo-flow >= 0.17.0) |
| fastp_se | `fastp_se` | fastp 1.0.1 | fastp wrapper verbatim (single-end arg set: `--in1 --out1 --failed_out --json --html`); gated on `single_end && trimming_activate` (default off). Deviation: upstream writes the shared `{sample}-{unit}.json` for both SE and PE; the port names the SE report `{sample}_single.json` because two rules must not share an output file here |
| rseqc_gtf2bed | `rseqc_gtf2bed` | gffutils 0.13 | gtf2bed.py ported to CLI args; `annotation.db` is `temp_output` (= upstream `temp()`) |
| rseqc_junction_annotation | `rseqc_junction_annotation` | RSeQC 5.0.4 | `junction_annotation.py -q 255 -i <bam> -r <bed> -o <prefix>` verbatim |
| rseqc_junction_saturation | `rseqc_junction_saturation` | RSeQC 5.0.4 | `junction_saturation.py -q 255 ...` verbatim |
| rseqc_stat | `rseqc_stat` | RSeQC 5.0.4 | `bam_stat.py -i <bam> > <out> 2> <log>` verbatim |
| rseqc_infer | `rseqc_infer` | RSeQC 5.0.4 | `infer_experiment.py -r <bed> -i <bam> > <out> 2> <log>` verbatim |
| rseqc_innerdis | `rseqc_innerdis` | RSeQC 5.0.4 | `inner_distance.py -r <bed> -i <bam> -o <prefix>` verbatim |
| rseqc_readdis | `rseqc_readdis` | RSeQC 5.0.4 | `read_distribution.py -r <bed> -i <bam>` verbatim |
| rseqc_readdup | `rseqc_readdup` | RSeQC 5.0.4 | `read_duplication.py -i <bam> -o <prefix>` verbatim |
| rseqc_readgc | `rseqc_readgc` | RSeQC 5.0.4 | `read_GC.py -i <bam> -o <prefix>` verbatim |
| multiqc | `multiqc` | MultiQC 1.29 | multiqc wrapper verbatim: parent dirs of all inputs (incl. the junction-annotation log dir), `--no-data-dir --outdir results/qc --filename multiqc_report`. (In upstream's `rule all` — ported, not excluded.) |
| count_matrix | `count_matrix` | pandas 2.3.2 | count-matrix.py logic identical (strandedness column pick 1/2/3, sample naming, `groupby(...).sum()` collapse of technical replicates); unit→(sample, strandedness) mapping read from `config/units.tsv` instead of snakemake params |
| gene_2_symbol | `gene_2_symbol_counts` / `gene_2_symbol_normcounts` / `gene_2_symbol_diffexp` | biomaRt 2.62.0, r-tidyverse 2.0.0 | upstream is one wildcard-generic rule over `{prefix}`; the port makes the three call sites explicit (oxo-flow has no arbitrary `{prefix}` wildcard). `{contrast}` variant scatters per contrast |
| deseq2_init | `deseq2_init` | DESeq2 1.46.0 | deseq2-init.R logic identical (relevel base levels, batch-effect factors, default interaction model, `rowSums>1` filter, normalized counts); config values passed as CLI args |
| pca | `pca_treatment_1` / `pca_treatment_2` / `pca_jointly_handled` | DESeq2 1.46.0 | plot-pca.R verbatim (`rlog(blind=FALSE)`, `plotPCA(intgroup=variable)`); one explicit rule per `pca_variables` entry (the engine's scatter does not substitute `{variable}` inside the script field), gated by `pca_activate` |
| deseq2 | `deseq2` | DESeq2 1.46.0, r-ashr 2.2_63 | deseq2.R logic identical (list-form contrast = vof + level + base_level, ashr `lfcShrink`, `order(padj)`, MA plot); string-form contrasts ported via `contrast_exprs` (semicolon-joined R expressions parallel to `contrasts`, e.g. `list(c('a_vs_b', ...))`, evaluated `eval(parse(text = ...))` verbatim like upstream; entries must use single-quoted R strings and no semicolons); one instance per `contrasts` entry |
| bwa_index | `bwa_index` | bwa 0.7.19 | bwa/index wrapper verbatim: `-b <size/10 MB, clamped to [10, 51200]>M -p resources/genome.fasta` (the wrapper's block-size formula, replicated with `wc -c` + shell arithmetic), outputs `resources/genome.fasta.{amb,ann,bwt,pac,sa}`; gated on `bwa_index_activate` (default off — upstream `rule all` never requests it; snakemake lazy evaluation vs oxo-flow runs every rule) |
| genome_faidx | `genome_faidx` | samtools 1.22 | `samtools faidx` wrapper verbatim → `resources/genome.fasta.fai`; gated on `genome_faidx_activate` (same reasoning as bwa_index) |
| report/ (`report/*.rst`) | not ported | — | Snakemake report artifacts: the `.rst` captions are jinja templates rendered by the sphinx-based `snakemake --report` machinery (`report:` directive + `report()` output annotations); no oxo-flow equivalent |
| trimming.activate = False rewiring | `star_align_raw` / `star_align_se_raw` | STAR 2.7.11b | upstream then feeds raw reads to star_align; ported as explicit variants gated on `!trimming_activate` |
| edger / kallisto / trimgalore | n/a | — | not present in upstream v3.1.1 (fastp is the trimmer, DESeq2 the DE tool) |

**Port-level conventions** (config-shape deviations, commands unchanged):
upstream wildcards are `(sample, unit)`; the port fans out over one composite
`{sample}` = `<sample>-<unit>` (e.g. `A-lane1`), so output paths are
byte-identical to upstream (`results/trimmed/A-lane1/A-lane1_R1.fastq.gz`,
`results/star/A-lane1/...`). Nested upstream config (`diffexp.*`, `ref.*`,
`trimming.activate`, `pca.*`) is flattened into flat `[config]` keys with the
same defaults (see `main.oxoflow` header). The upstream `config/samples.tsv`
demo sheet ships with the port, extended with replicate units F/G/H so every
treatment combination has ≥2 samples (a DESeq2 run requirement): 8 samples
(A–H), 9 units (A-lane1, A-lane2, B–H lane1). Raw reads live at
`<raw_dir>/<unit-key>_R1.fastq.gz` / `_R2.fastq.gz` (`[config] raw_dir`
defaults to `test/fixtures/raw/`, which contains tiny real reads so the
dry-run resolves every input; point it at your data, e.g. `raw_dir = "raw"`).
Upstream demo-data FASTQ paths (`A.1.fq.gz` etc.) were renamed to this
convention — data-path substitution only. `config/units.tsv` keeps the
upstream columns (`sample_name`, `unit_name`, `fq1`, `fq2`, `sra`,
`strandedness`, `fastp_adapters`, `fastp_extra`) and adds a leading
`unit_key` column holding the composite `{sample}` wildcard values
(`A-lane1`, …) — the sheet doubles as the workflow's metadata table
(`[workflow] metadata_file`): `{meta.sra}`, `{meta.fastp_adapters}` and
`{meta.fastp_extra}` resolve per unit, and an empty per-unit cell falls back
to the global config defaults (upstream `lookup()` semantics).


## Links

- Repository: [oxo-flow-rnaseq-star-deseq2](https://github.com/oxo-flow-community/oxo-flow-rnaseq-star-deseq2)
- Upstream: [snakemake-workflows/rna-seq-star-deseq2](https://github.com/snakemake-workflows/rna-seq-star-deseq2) @ `v3.1.2`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-08-15 — this entry may lag behind upstream releases. See the repository's NOTICE for full attribution.
