---
title: "ChIP-seq: peak calling, QC and differential analysis"
description: "ChIP-seq: peak calling, QC and differential analysis — a nextflow workflow in genomics, 93 rules, 22 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-chipseq</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>ChIP-seq: peak calling, QC and differential analysis</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-chipseq" data-rating-coverage="default-path">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span><span class=ox-tag-sep></span><span class="ox-tag">chip-seq</span><span class="ox-tag">peaks</span><span class="ox-tag">epigenomics</span><span class="ox-tag">nf-core</span><span class="ox-tag">broad-peak</span><span class="ox-tag">narrow-peak</span><span class="ox-tag ox-more-item">consensus-peaks</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+1</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-chipseq" data-fleet-mode="full"></div>
<p class="ox-desc">ChIP-seq peak calling, QC and differential analysis for paired-end reads: FastQC and Trim Galore read QC, BWA-MEM (default), Bowtie2, Chromap or STAR alignment, library merge and Picard mark-duplicates, BAMTools blacklist/orphan filtering, preseq and phantompeakqualtools complexity QC, bigWig tracks, deepTools QC plots, MACS3 broad/narrow peak calling with input controls, HOMER annotation, FRiP scoring, consensus peaks with featureCounts/DESeq2 QC, an IGV session and MultiQC. Per-library inputs, optional multi-antibody consensus and gated reference/index builders are configurable. Equivalent analysis steps with pinned conda environments, invoked through oxo-flow; see README Fidelity and Known divergences for pinned version differences from upstream (e.g. bwa 0.7.17 vs 0.7.18, samtools 1.17 vs upstream 1.20/1.15.1 chains, preseq 3.2.0 vs 3.1.2).</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-chipseq" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-chipseq</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-chipseq" data-rating-style="text" data-rating-coverage="default-path">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">93</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 12 CPUs / 72 GB per rule (bwa_mem, bowtie2_align, star_align, trimgalore, star_genomegenerate); bowtie2_index_build 12 CPUs / 36 GB; most rules request 6 CPUs / 36 GB (chromap_align, chromap_index_build included)">up to 12 CPUs / 72 GB per rule (bwa_mem, bowtie2_align, star_…</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">genomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/nf-core/chipseq">nf-core/chipseq</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>2.1.0</code></span></div>
<div class="ox-kv"><span class="k">Last verified</span><span class="v">2026-09-05</span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2283.1"><code>10.48546/workflowhub.workflow.2283.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="fastqc">fastqc</span><span class="tchip" title="trim-galore">trim-galore</span><span class="tchip ox-more-item" title="bwa">bwa</span><span class="tchip ox-more-item" title="bowtie2">bowtie2</span><span class="tchip ox-more-item" title="chromap">chromap</span><span class="tchip ox-more-item" title="star">star</span><span class="tchip ox-more-item" title="samtools">samtools</span><span class="tchip ox-more-item" title="picard">picard</span><span class="tchip ox-more-item" title="bamtools">bamtools</span><span class="tchip ox-more-item" title="preseq">preseq</span><span class="tchip ox-more-item" title="r-base">r-base</span><span class="tchip ox-more-item" title="phantompeakqualtools">phantompeakqualtools</span><span class="tchip ox-more-item" title="bedtools">bedtools</span><span class="tchip ox-more-item" title="ucsc-bedgraphtobigwig">ucsc-bedgraphtobigwig</span><span class="tchip ox-more-item" title="deeptools">deeptools</span><span class="tchip ox-more-item" title="khmer">khmer</span><span class="tchip ox-more-item" title="macs3">macs3</span><span class="tchip ox-more-item" title="homer">homer</span><span class="tchip ox-more-item" title="subread">subread</span><span class="tchip ox-more-item" title="multiqc">multiqc</span><span class="tchip ox-more-item" title="perl">perl</span><span class="tchip ox-more-item" title="python">python</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+20</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-chipseq</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>ChIP-seq peak calling and differential analysis pipeline</strong> (nf-core/chipseq port): given reads and a reference genome, it aligns, filters, deduplicates, calls broad or narrow peaks, quantifies the per-antibody consensus, and reports via MultiQC and IGV.</p>
<p><strong>1. Read QC and reference prep</strong> — <code>fastqc</code> reports raw-read quality; <code>trimgalore</code> trims adapters, feeding every aligner. Gated steps <code>gtf2bed</code>, <code>blacklist_regions</code>, <code>getchromsizes</code> prepare reference files; builders <code>bwa_index_build</code>, <code>bowtie2_index_build</code>, <code>chromap_index_build</code>, <code>star_genomegenerate</code> feed their own aligner.</p>
<p><strong>2. Alignment</strong> — one of <code>bwa_mem</code>, <code>star_align</code>, <code>bowtie2_align</code>, <code>chromap_align</code> runs per sample; all converge into <code>sort_align</code>, fanning out to the <code>index_align</code>/<code>stats_align</code>/<code>flagstat_align</code>/<code>idxstats_align</code> quartet and <code>mergesamfiles</code>; Picard <code>markduplicates</code> follows.</p>
<p><strong>3. Filtering and library QC</strong> — <code>bamtools_filter</code> → <code>sort_name</code> → <code>bam_remove_orphans</code> → <code>sort_filter</code> → <code>index_filter</code>/<code>stats_filter</code>/<code>flagstat_filter</code>/<code>idxstats_filter</code>, while <code>preseq</code>, <code>picard_collectmultiplemetrics</code>, <code>phantompeakqualtools</code> → <code>multiqc_custom_phantompeakqualtools</code> run in parallel.</p>
<p><strong>4. Tracks and peak calling</strong> — <code>bedtools_genomecov</code> scales coverage, <code>ucsc_bedgraphtobigwig</code> makes bigWigs, <code>deeptools_computematrix</code> feeds <code>deeptools_plotprofile</code>/<code>deeptools_plotheatmap</code>, <code>deeptools_plotfingerprint</code> contrasts IP/control, <code>khmer</code> estimates genome size; <code>macs3_callpeak</code>/<code>macs3_callpeak_narrow</code> call peaks, with <code>frip_score</code>, <code>multiqc_custom_peaks</code>, <code>homer_annotatepeaks</code>, <code>plot_macs3_qc</code>, <code>plot_homer_annotatepeaks</code>.</p>
<p><strong>5. Consensus, quantification and reporting</strong> — <code>macs3_consensus</code> merges IP peaks into a per-antibody consensus feeding <code>homer_annotate_consensus</code> → <code>annotate_boolean_peaks</code> and <code>subread_featurecounts</code> → <code>deseq2_qc</code>; per-antibody siblings <code>macs3_consensus_multi</code>/<code>deseq2_qc_multi</code> run in multi-antibody mode. Finally <code>multiqc</code> aggregates QC and consensus into a report, and <code>igv</code> builds an IGV session over bigWigs and peaks.</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-chipseq+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-chipseq
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-chipseq` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-chipseq@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-chipseq` clones the repo into `./oxo-flow-chipseq`, then `oxo-flow dry-run oxo-flow-chipseq/main.oxoflow` previews it. If `./oxo-flow-chipseq` already exists, reuse it and run only the dry-run command.


Runs the default path on the shipped fixtures — about 153 instances (212-rule DAG; 59 rules gated off). Multi-antibody runs: `oxo-flow run gh:oxo-flow-community/oxo-flow-chipseq --profile multi_antibody` (consensus chain once per antibody). Preview with `oxo-flow dry-run oxo-flow-chipseq/main.oxoflow`.

## Installation

**Engine.** oxo-flow >= 0.38.1

**Toolchain.** conda environments (envs/*.yaml, direct dependencies version-pinned; see README Fidelity and Known divergences); conda or mamba required; oxo-flow auto-creates content-addressed envs on first use; no containers required

**Requirements.**

- genome FASTA (fasta) and its FASTA index (fai; required on the default path as a hard input of the non-optional tracks::khmer and report::multiqc_workflow_summary rules; also declared by the optional Picard rules align::markduplicates and filter::picard_collectmultiplemetrics and used by make_star_index; derive with make_chrom_sizes=true)
- annotation GTF (gtf)
- gene-body regions BED, derived upstream via GTF2BED (gene_bed, or derive with make_gene_bed=true)
- chromosome sizes file (chrom_sizes, or derive with make_chrom_sizes=true)
- blacklist regions BED (blacklist; blacklist_mode="exclude" default for a true blacklist BED, or blacklist_mode="include" for include-regions such as the make_blacklist_regions output)
- aligner index — BWA index directory (bwa_index: *.amb, *.ann, *.bwt, *.pac, *.sa); for aligner='bowtie2' a Bowtie2 index directory (bowtie2_index), for aligner='chromap' a Chromap index file (chromap_index), and for aligner='star' a STAR index directory (star_index). Each can be built from the FASTA with the matching make_bwa_index / make_bowtie2_index / make_chromap_index / make_star_index gated rule
- raw paired-end FASTQ reads per library: <raw_dir>/{pair_id}.{library}_R{1,2}.fastq.gz (legacy <raw_dir>/{pair_id}_R{1,2}.fastq.gz only when library_ids has one entry), plus [[pairs]]/ip_ids/pair_ids metadata edited in main.oxoflow (see README)
- sample metadata_file table (TSV/CSV first-column sample ids + antibody column, or JSON list of objects with sample/antibody keys; extension dispatch is case-sensitive; TSV/CSV ignore empty lines and # lines and accept a UTF-8 BOM; JSON is strict UTF-8 without BOM; helper JSON parsing is a conservative fail-closed subset of the engine loader that rejects null values, duplicate keys, non-standard constants, lone UTF-16 surrogates, non-finite numbers, integers outside signed 64-bit range, nesting deeper than 64 levels, and non-scalar or floating-point antibody values (arrays/objects/floats, including raw -0 that the engine treats as -0.0; booleans format lowercase true/false and signed 64-bit integers as decimal; engine is canonical for float antibodies)), required for every run including multi_antibody=false and declared in both [workflow] and [config]; each [[pairs]] entry requires pair_id and experiment fields (experiment may be empty; control optional) and must be covered by its pair_id row or its experiment+control rows when pair_id is absent, with no ids outside pair_id/experiment/control; engine missing/extra rows only warn META-009/META-011 (missing rows can drop samples from multi-antibody grouping), a missing table or missing antibody/sample key fails planning, and zero-row/empty tables are rejected by the engine at antibody-column validation and fail-closed by scripts/check_metadata_sync.py (pass --profile NAME when a profile enables multi_antibody; helper profile/workflow preflight parses an intentionally conservative TOML 1.0 subset at engine-style profiles/NAME.toml or NAME.oxoflow with fill/override and engine bool-coercion semantics, rejects int64 overflow, non-finite floats, nesting depth >64/recursion, and engine-accepted TOML 1.1/permissive forms, and the engine is the canonical validator)
- compute: up to 12 CPUs / 72 GB per rule (bwa_mem, bowtie2_align, star_align, trimgalore, star_genomegenerate); most rules request 6 CPUs / 36 GB
- disk: several GB of pinned conda environments provisioned from envs/*.yaml (pixi/conda), no containers required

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-chipseq
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-chipseq
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-chipseq key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy aligner = value" aria-label="Copy aligner = bwa to clipboard" data-copy="aligner = bwa">aligner</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>bwa</code></td>
<td class="ox-p-desc">Alignment / filtering. aligner selects the read aligner: &#x27;bwa&#x27; (the nf-core<br>default), &#x27;bowtie2&#x27;, &#x27;chromap&#x27; or &#x27;star&#x27;. Each mode takes a pre-built index<br>(bwa_index directory / bowtie2_index directory / chromap_index file /<br>star_index directory, e.g. from the upstream iGenomes bundle) — or derives<br>it from the reference FASTA with the gated builders below, mirroring the<br>upstream PREPARE_GENOME index branches (make_bwa_index / make_bowtie2_index<br>/ make_chromap_index / make_star_index; point the corresponding index<br>config at the generated results/... path in that case).<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy antibody = value" aria-label="Copy antibody = H3K4me3 to clipboard" data-copy="antibody = H3K4me3">antibody</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>H3K4me3</code></td>
<td class="ox-p-desc">Sample metadata. pair_ids MUST be kept in sync with [[pairs]] (the oxo-flow<br>analogue of the nf-core samplesheet meta.id column). ip_ids lists the samples<br>that get peak calling — upstream only runs MACS3 for samples that have a<br>control; the port mirrors this with per-pair rules whose {control} input is<br>empty for control-only samples and skipped via <code>optional = true</code>.<br><span class="ox-param-usedby">used by <code>14</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy blacklist = value" aria-label="Copy blacklist = test/fixtures/references/blacklist.bed to clipboard" data-copy="blacklist = test/fixtures/references/blacklist.bed">blacklist</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/references/blacklist.bed</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bowtie2_index = value" aria-label="Copy bowtie2_index =  to clipboard" data-copy="bowtie2_index = ">bowtie2_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Alignment / filtering. aligner selects the read aligner: &#x27;bwa&#x27; (the nf-core<br>default), &#x27;bowtie2&#x27;, &#x27;chromap&#x27; or &#x27;star&#x27;. Each mode takes a pre-built index<br>(bwa_index directory / bowtie2_index directory / chromap_index file /<br>star_index directory, e.g. from the upstream iGenomes bundle) — or derives<br>it from the reference FASTA with the gated builders below, mirroring the<br>upstream PREPARE_GENOME index branches (make_bwa_index / make_bowtie2_index<br>/ make_chromap_index / make_star_index; point the corresponding index<br>config at the generated results/... path in that case).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy broad_cutoff = value" aria-label="Copy broad_cutoff = 0.1 to clipboard" data-copy="broad_cutoff = 0.1">broad_cutoff</button></td>
<td class="ox-p-t"><code>float</code></td>
<td class="ox-p-d"><code>0.1</code></td>
<td class="ox-p-desc">Peaks — broad mode is the nf-core default (narrow_peak = false); setting<br>narrow_peak = true switches the whole peak chain (MACS3 narrowPeak calling,<br>FRiP/annotation/QC, consensus, IGV and MultiQC) to the upstream narrow_peak<br>layout.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bwa_index = value" aria-label="Copy bwa_index = test/fixtures/references/bwa_index to clipboard" data-copy="bwa_index = test/fixtures/references/bwa_index">bwa_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/references/bwa_index</code></td>
<td class="ox-p-desc">Path to the prebuilt bwa index (built when empty) <span class="ox-param-inferred">inferred</span><br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bwa_min_score = value" aria-label="Copy bwa_min_score = 0 to clipboard" data-copy="bwa_min_score = 0">bwa_min_score</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Alignment / filtering. aligner selects the read aligner: &#x27;bwa&#x27; (the nf-core<br>default), &#x27;bowtie2&#x27;, &#x27;chromap&#x27; or &#x27;star&#x27;. Each mode takes a pre-built index<br>(bwa_index directory / bowtie2_index directory / chromap_index file /<br>star_index directory, e.g. from the upstream iGenomes bundle) — or derives<br>it from the reference FASTA with the gated builders below, mirroring the<br>upstream PREPARE_GENOME index branches (make_bwa_index / make_bowtie2_index<br>/ make_chromap_index / make_star_index; point the corresponding index<br>config at the generated results/... path in that case).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy chrom_sizes = value" aria-label="Copy chrom_sizes = test/fixtures/references/chrom.sizes to clipboard" data-copy="chrom_sizes = test/fixtures/references/chrom.sizes">chrom_sizes</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/references/chrom.sizes</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy chromap_index = value" aria-label="Copy chromap_index =  to clipboard" data-copy="chromap_index = ">chromap_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Alignment / filtering. aligner selects the read aligner: &#x27;bwa&#x27; (the nf-core<br>default), &#x27;bowtie2&#x27;, &#x27;chromap&#x27; or &#x27;star&#x27;. Each mode takes a pre-built index<br>(bwa_index directory / bowtie2_index directory / chromap_index file /<br>star_index directory, e.g. from the upstream iGenomes bundle) — or derives<br>it from the reference FASTA with the gated builders below, mirroring the<br>upstream PREPARE_GENOME index branches (make_bwa_index / make_bowtie2_index<br>/ make_chromap_index / make_star_index; point the corresponding index<br>config at the generated results/... path in that case).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy clip_r1 = value" aria-label="Copy clip_r1 = 0 to clipboard" data-copy="clip_r1 = 0">clip_r1</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Read group / trimming<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy clip_r2 = value" aria-label="Copy clip_r2 = 0 to clipboard" data-copy="clip_r2 = 0">clip_r2</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Read group / trimming<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fai = value" aria-label="Copy fai = test/fixtures/references/genome.fa.fai to clipboard" data-copy="fai = test/fixtures/references/genome.fa.fai">fai</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/references/genome.fa.fai</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fasta = value" aria-label="Copy fasta = test/fixtures/references/genome.fa to clipboard" data-copy="fasta = test/fixtures/references/genome.fa">fasta</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/references/genome.fa</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>31</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fingerprint_bins = value" aria-label="Copy fingerprint_bins = 500000 to clipboard" data-copy="fingerprint_bins = 500000">fingerprint_bins</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>500000</code></td>
<td class="ox-p-desc">Peaks — broad mode is the nf-core default (narrow_peak = false); setting<br>narrow_peak = true switches the whole peak chain (MACS3 narrowPeak calling,<br>FRiP/annotation/QC, consensus, IGV and MultiQC) to the upstream narrow_peak<br>layout.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fragment_size = value" aria-label="Copy fragment_size = 0 to clipboard" data-copy="fragment_size = 0">fragment_size</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Peaks — broad mode is the nf-core default (narrow_peak = false); setting<br>narrow_peak = true switches the whole peak chain (MACS3 narrowPeak calling,<br>FRiP/annotation/QC, consensus, IGV and MultiQC) to the upstream narrow_peak<br>layout.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gene_bed = value" aria-label="Copy gene_bed = test/fixtures/references/gene.bed to clipboard" data-copy="gene_bed = test/fixtures/references/gene.bed">gene_bed</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/references/gene.bed</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtf = value" aria-label="Copy gtf = test/fixtures/references/genome.gtf to clipboard" data-copy="gtf = test/fixtures/references/genome.gtf">gtf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/references/genome.gtf</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ip_ids = value" aria-label="Copy ip_ids = S1_REP1, S1_REP2 to clipboard" data-copy="ip_ids = S1_REP1, S1_REP2">ip_ids</button></td>
<td class="ox-p-t"><code>array</code></td>
<td class="ox-p-d"><code>S1_REP1, S1_REP2</code></td>
<td class="ox-p-desc">Sample metadata. pair_ids MUST be kept in sync with [[pairs]] (the oxo-flow<br>analogue of the nf-core samplesheet meta.id column). ip_ids lists the samples<br>that get peak calling — upstream only runs MACS3 for samples that have a<br>control; the port mirrors this with per-pair rules whose {control} input is<br>empty for control-only samples and skipped via <code>optional = true</code>.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy keep_dups = value" aria-label="Copy keep_dups = false to clipboard" data-copy="keep_dups = false">keep_dups</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Alignment / filtering. aligner selects the read aligner: &#x27;bwa&#x27; (the nf-core<br>default), &#x27;bowtie2&#x27;, &#x27;chromap&#x27; or &#x27;star&#x27;. Each mode takes a pre-built index<br>(bwa_index directory / bowtie2_index directory / chromap_index file /<br>star_index directory, e.g. from the upstream iGenomes bundle) — or derives<br>it from the reference FASTA with the gated builders below, mirroring the<br>upstream PREPARE_GENOME index branches (make_bwa_index / make_bowtie2_index<br>/ make_chromap_index / make_star_index; point the corresponding index<br>config at the generated results/... path in that case).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy keep_multi_map = value" aria-label="Copy keep_multi_map = false to clipboard" data-copy="keep_multi_map = false">keep_multi_map</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Alignment / filtering. aligner selects the read aligner: &#x27;bwa&#x27; (the nf-core<br>default), &#x27;bowtie2&#x27;, &#x27;chromap&#x27; or &#x27;star&#x27;. Each mode takes a pre-built index<br>(bwa_index directory / bowtie2_index directory / chromap_index file /<br>star_index directory, e.g. from the upstream iGenomes bundle) — or derives<br>it from the reference FASTA with the gated builders below, mirroring the<br>upstream PREPARE_GENOME index branches (make_bwa_index / make_bowtie2_index<br>/ make_chromap_index / make_star_index; point the corresponding index<br>config at the generated results/... path in that case).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy macs_fdr = value" aria-label="Copy macs_fdr = 0 to clipboard" data-copy="macs_fdr = 0">macs_fdr</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Peaks — broad mode is the nf-core default (narrow_peak = false); setting<br>narrow_peak = true switches the whole peak chain (MACS3 narrowPeak calling,<br>FRiP/annotation/QC, consensus, IGV and MultiQC) to the upstream narrow_peak<br>layout.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy macs_gsize = value" aria-label="Copy macs_gsize =  to clipboard" data-copy="macs_gsize = ">macs_gsize</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">MACS3 genome size. Empty string = derive from read length via khmer<br>(faithful to the upstream default).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy macs_pvalue = value" aria-label="Copy macs_pvalue = 0 to clipboard" data-copy="macs_pvalue = 0">macs_pvalue</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Peaks — broad mode is the nf-core default (narrow_peak = false); setting<br>narrow_peak = true switches the whole peak chain (MACS3 narrowPeak calling,<br>FRiP/annotation/QC, consensus, IGV and MultiQC) to the upstream narrow_peak<br>layout.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy make_blacklist_regions = value" aria-label="Copy make_blacklist_regions = false to clipboard" data-copy="make_blacklist_regions = false">make_blacklist_regions</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Reference preparation — ports of the upstream PREPARE_GENOME steps that can<br>run on the port&#x27;s plain reference files (all off by default). When enabled,<br>point the corresponding input above at the generated file, e.g.<br>gene_bed = &quot;results/genome/gene.bed&quot; with make_gene_bed = true;<br>chrom_sizes = &quot;results/genome/chrom.sizes&quot; and<br>fai = &quot;results/genome/genome.fa.fai&quot; with make_chrom_sizes = true;<br>bwa_index = &quot;results/bwa/index&quot; with make_bwa_index = true;<br>bowtie2_index = &quot;results/bowtie2/index&quot; with make_bowtie2_index = true;<br>chromap_index = &quot;results/chromap/index/genome.index&quot; with<br>make_chromap_index = true.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy make_bowtie2_index = value" aria-label="Copy make_bowtie2_index = false to clipboard" data-copy="make_bowtie2_index = false">make_bowtie2_index</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Reference preparation — ports of the upstream PREPARE_GENOME steps that can<br>run on the port&#x27;s plain reference files (all off by default). When enabled,<br>point the corresponding input above at the generated file, e.g.<br>gene_bed = &quot;results/genome/gene.bed&quot; with make_gene_bed = true;<br>chrom_sizes = &quot;results/genome/chrom.sizes&quot; and<br>fai = &quot;results/genome/genome.fa.fai&quot; with make_chrom_sizes = true;<br>bwa_index = &quot;results/bwa/index&quot; with make_bwa_index = true;<br>bowtie2_index = &quot;results/bowtie2/index&quot; with make_bowtie2_index = true;<br>chromap_index = &quot;results/chromap/index/genome.index&quot; with<br>make_chromap_index = true.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy make_bwa_index = value" aria-label="Copy make_bwa_index = false to clipboard" data-copy="make_bwa_index = false">make_bwa_index</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Reference preparation — ports of the upstream PREPARE_GENOME steps that can<br>run on the port&#x27;s plain reference files (all off by default). When enabled,<br>point the corresponding input above at the generated file, e.g.<br>gene_bed = &quot;results/genome/gene.bed&quot; with make_gene_bed = true;<br>chrom_sizes = &quot;results/genome/chrom.sizes&quot; and<br>fai = &quot;results/genome/genome.fa.fai&quot; with make_chrom_sizes = true;<br>bwa_index = &quot;results/bwa/index&quot; with make_bwa_index = true;<br>bowtie2_index = &quot;results/bowtie2/index&quot; with make_bowtie2_index = true;<br>chromap_index = &quot;results/chromap/index/genome.index&quot; with<br>make_chromap_index = true.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy make_chrom_sizes = value" aria-label="Copy make_chrom_sizes = false to clipboard" data-copy="make_chrom_sizes = false">make_chrom_sizes</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Reference preparation — ports of the upstream PREPARE_GENOME steps that can<br>run on the port&#x27;s plain reference files (all off by default). When enabled,<br>point the corresponding input above at the generated file, e.g.<br>gene_bed = &quot;results/genome/gene.bed&quot; with make_gene_bed = true;<br>chrom_sizes = &quot;results/genome/chrom.sizes&quot; and<br>fai = &quot;results/genome/genome.fa.fai&quot; with make_chrom_sizes = true;<br>bwa_index = &quot;results/bwa/index&quot; with make_bwa_index = true;<br>bowtie2_index = &quot;results/bowtie2/index&quot; with make_bowtie2_index = true;<br>chromap_index = &quot;results/chromap/index/genome.index&quot; with<br>make_chromap_index = true.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy make_chromap_index = value" aria-label="Copy make_chromap_index = false to clipboard" data-copy="make_chromap_index = false">make_chromap_index</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Reference preparation — ports of the upstream PREPARE_GENOME steps that can<br>run on the port&#x27;s plain reference files (all off by default). When enabled,<br>point the corresponding input above at the generated file, e.g.<br>gene_bed = &quot;results/genome/gene.bed&quot; with make_gene_bed = true;<br>chrom_sizes = &quot;results/genome/chrom.sizes&quot; and<br>fai = &quot;results/genome/genome.fa.fai&quot; with make_chrom_sizes = true;<br>bwa_index = &quot;results/bwa/index&quot; with make_bwa_index = true;<br>bowtie2_index = &quot;results/bowtie2/index&quot; with make_bowtie2_index = true;<br>chromap_index = &quot;results/chromap/index/genome.index&quot; with<br>make_chromap_index = true.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy make_gene_bed = value" aria-label="Copy make_gene_bed = false to clipboard" data-copy="make_gene_bed = false">make_gene_bed</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Reference preparation — ports of the upstream PREPARE_GENOME steps that can<br>run on the port&#x27;s plain reference files (all off by default). When enabled,<br>point the corresponding input above at the generated file, e.g.<br>gene_bed = &quot;results/genome/gene.bed&quot; with make_gene_bed = true;<br>chrom_sizes = &quot;results/genome/chrom.sizes&quot; and<br>fai = &quot;results/genome/genome.fa.fai&quot; with make_chrom_sizes = true;<br>bwa_index = &quot;results/bwa/index&quot; with make_bwa_index = true;<br>bowtie2_index = &quot;results/bowtie2/index&quot; with make_bowtie2_index = true;<br>chromap_index = &quot;results/chromap/index/genome.index&quot; with<br>make_chromap_index = true.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy make_star_index = value" aria-label="Copy make_star_index = false to clipboard" data-copy="make_star_index = false">make_star_index</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Alignment / filtering. aligner selects the read aligner: &#x27;bwa&#x27; (the nf-core<br>default), &#x27;bowtie2&#x27;, &#x27;chromap&#x27; or &#x27;star&#x27;. Each mode takes a pre-built index<br>(bwa_index directory / bowtie2_index directory / chromap_index file /<br>star_index directory, e.g. from the upstream iGenomes bundle) — or derives<br>it from the reference FASTA with the gated builders below, mirroring the<br>upstream PREPARE_GENOME index branches (make_bwa_index / make_bowtie2_index<br>/ make_chromap_index / make_star_index; point the corresponding index<br>config at the generated results/... path in that case).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy min_reps_consensus = value" aria-label="Copy min_reps_consensus = 1 to clipboard" data-copy="min_reps_consensus = 1">min_reps_consensus</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>1</code></td>
<td class="ox-p-desc">Sample metadata. pair_ids MUST be kept in sync with [[pairs]] (the oxo-flow<br>analogue of the nf-core samplesheet meta.id column). ip_ids lists the samples<br>that get peak calling — upstream only runs MACS3 for samples that have a<br>control; the port mirrors this with per-pair rules whose {control} input is<br>empty for control-only samples and skipped via <code>optional = true</code>.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy multi_antibody = value" aria-label="Copy multi_antibody = false to clipboard" data-copy="multi_antibody = false">multi_antibody</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Multi-antibody consensus: when true, the consensus chain (MACS3<br>consensus, HOMER annotation, boolean annotation, featureCounts,<br>DESeq2 QC) runs ONCE PER DISTINCT ANTIBODY over that antibody&#x27;s IP<br>samples, mirroring the upstream groupTuple(by: antibody) grouping —<br>the antibody values come from the metadata_file&#x27;s <code>antibody</code> column<br>(empty cells = control/input samples, excluded from consensus).<br>Requires metadata_file to be set; pair_ids/ip_ids must list ALL<br>samples (all antibodies&#x27; replicates + their controls). The<br>multi_antibody = true profile (profiles/multi_antibody.toml) switches<br>the shipped test data to the two-antibody fixture set.<br><span class="ox-param-usedby">used by <code>28</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy multiple_groups = value" aria-label="Copy multiple_groups = false to clipboard" data-copy="multiple_groups = false">multiple_groups</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Sample metadata. pair_ids MUST be kept in sync with [[pairs]] (the oxo-flow<br>analogue of the nf-core samplesheet meta.id column). ip_ids lists the samples<br>that get peak calling — upstream only runs MACS3 for samples that have a<br>control; the port mirrors this with per-pair rules whose {control} input is<br>empty for control-only samples and skipped via <code>optional = true</code>.<br><span class="ox-param-usedby">used by <code>20</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy multiqc_title = value" aria-label="Copy multiqc_title =  to clipboard" data-copy="multiqc_title = ">multiqc_title</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Peaks — broad mode is the nf-core default (narrow_peak = false); setting<br>narrow_peak = true switches the whole peak chain (MACS3 narrowPeak calling,<br>FRiP/annotation/QC, consensus, IGV and MultiQC) to the upstream narrow_peak<br>layout.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy narrow_peak = value" aria-label="Copy narrow_peak = false to clipboard" data-copy="narrow_peak = false">narrow_peak</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Peaks — broad mode is the nf-core default (narrow_peak = false); setting<br>narrow_peak = true switches the whole peak chain (MACS3 narrowPeak calling,<br>FRiP/annotation/QC, consensus, IGV and MultiQC) to the upstream narrow_peak<br>layout.<br><span class="ox-param-usedby">used by <code>40</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy pair_ids = value" aria-label="Copy pair_ids = S1_REP1, S1_REP2, C1_REP1, C1_REP2 to clipboard" data-copy="pair_ids = S1_REP1, S1_REP2, C1_REP1, C1_REP2">pair_ids</button></td>
<td class="ox-p-t"><code>array</code></td>
<td class="ox-p-d"><code>S1_REP1, S1_REP2, C1_REP1, C1_REP2</code></td>
<td class="ox-p-desc">Sample metadata. pair_ids MUST be kept in sync with [[pairs]] (the oxo-flow<br>analogue of the nf-core samplesheet meta.id column). ip_ids lists the samples<br>that get peak calling — upstream only runs MACS3 for samples that have a<br>control; the port mirrors this with per-pair rules whose {control} input is<br>empty for control-only samples and skipped via <code>optional = true</code>.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy raw_dir = value" aria-label="Copy raw_dir = test/fixtures/raw to clipboard" data-copy="raw_dir = test/fixtures/raw">raw_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/raw</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy read_length = value" aria-label="Copy read_length = 75 to clipboard" data-copy="read_length = 75">read_length</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>75</code></td>
<td class="ox-p-desc">MACS3 genome size. Empty string = derive from read length via khmer<br>(faithful to the upstream default).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy replicates_exist = value" aria-label="Copy replicates_exist = true to clipboard" data-copy="replicates_exist = true">replicates_exist</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">Sample metadata. pair_ids MUST be kept in sync with [[pairs]] (the oxo-flow<br>analogue of the nf-core samplesheet meta.id column). ip_ids lists the samples<br>that get peak calling — upstream only runs MACS3 for samples that have a<br>control; the port mirrors this with per-pair rules whose {control} input is<br>empty for control-only samples and skipped via <code>optional = true</code>.<br><span class="ox-param-usedby">used by <code>20</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy save_macs_pileup = value" aria-label="Copy save_macs_pileup = false to clipboard" data-copy="save_macs_pileup = false">save_macs_pileup</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Peaks — broad mode is the nf-core default (narrow_peak = false); setting<br>narrow_peak = true switches the whole peak chain (MACS3 narrowPeak calling,<br>FRiP/annotation/QC, consensus, IGV and MultiQC) to the upstream narrow_peak<br>layout.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy seq_center = value" aria-label="Copy seq_center =  to clipboard" data-copy="seq_center = ">seq_center</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Read group / trimming<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_consensus_peaks = value" aria-label="Copy skip_consensus_peaks = false to clipboard" data-copy="skip_consensus_peaks = false">skip_consensus_peaks</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>20</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_deseq2_qc = value" aria-label="Copy skip_deseq2_qc = false to clipboard" data-copy="skip_deseq2_qc = false">skip_deseq2_qc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_fastqc = value" aria-label="Copy skip_fastqc = false to clipboard" data-copy="skip_fastqc = false">skip_fastqc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_igv = value" aria-label="Copy skip_igv = false to clipboard" data-copy="skip_igv = false">skip_igv</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_multiqc = value" aria-label="Copy skip_multiqc = false to clipboard" data-copy="skip_multiqc = false">skip_multiqc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_peak_annotation = value" aria-label="Copy skip_peak_annotation = false to clipboard" data-copy="skip_peak_annotation = false">skip_peak_annotation</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>14</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_peak_qc = value" aria-label="Copy skip_peak_qc = false to clipboard" data-copy="skip_peak_qc = false">skip_peak_qc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_picard_metrics = value" aria-label="Copy skip_picard_metrics = false to clipboard" data-copy="skip_picard_metrics = false">skip_picard_metrics</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_plot_fingerprint = value" aria-label="Copy skip_plot_fingerprint = false to clipboard" data-copy="skip_plot_fingerprint = false">skip_plot_fingerprint</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_plot_profile = value" aria-label="Copy skip_plot_profile = false to clipboard" data-copy="skip_plot_profile = false">skip_plot_profile</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_preseq = value" aria-label="Copy skip_preseq = false to clipboard" data-copy="skip_preseq = false">skip_preseq</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_qc = value" aria-label="Copy skip_qc = false to clipboard" data-copy="skip_qc = false">skip_qc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_spp = value" aria-label="Copy skip_spp = false to clipboard" data-copy="skip_spp = false">skip_spp</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_trimming = value" aria-label="Copy skip_trimming = false to clipboard" data-copy="skip_trimming = false">skip_trimming</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Step toggles (mirror the nf-core/chipseq params.skip_* / when gates)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy star_index = value" aria-label="Copy star_index =  to clipboard" data-copy="star_index = ">star_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Alignment / filtering. aligner selects the read aligner: &#x27;bwa&#x27; (the nf-core<br>default), &#x27;bowtie2&#x27;, &#x27;chromap&#x27; or &#x27;star&#x27;. Each mode takes a pre-built index<br>(bwa_index directory / bowtie2_index directory / chromap_index file /<br>star_index directory, e.g. from the upstream iGenomes bundle) — or derives<br>it from the reference FASTA with the gated builders below, mirroring the<br>upstream PREPARE_GENOME index branches (make_bwa_index / make_bowtie2_index<br>/ make_chromap_index / make_star_index; point the corresponding index<br>config at the generated results/... path in that case).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy three_prime_clip_r1 = value" aria-label="Copy three_prime_clip_r1 = 0 to clipboard" data-copy="three_prime_clip_r1 = 0">three_prime_clip_r1</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Read group / trimming<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy three_prime_clip_r2 = value" aria-label="Copy three_prime_clip_r2 = 0 to clipboard" data-copy="three_prime_clip_r2 = 0">three_prime_clip_r2</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Read group / trimming<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trim_nextseq = value" aria-label="Copy trim_nextseq = 0 to clipboard" data-copy="trim_nextseq = 0">trim_nextseq</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Read group / trimming<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view">
<summary>Exact rule DAG (multi-route truth — operational view)</summary>
<div class="ox-dag-card ox-dag-card--wide">
<a href="/assets/dag/oxo-flow-chipseq-rules.svg?v=d39f0319dd" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-chipseq-rules.svg?v=d39f0319dd" alt="oxo-flow-chipseq rule-level detail" loading="lazy"></a>
</div>
</details>
<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card" markdown="1">

<a href="/assets/dag/oxo-flow-chipseq.svg?v=ea33d3c1a7" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-chipseq.svg?v=ea33d3c1a7" alt="oxo-flow-chipseq pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-chipseq — ChIP-seq peak calling, QC and differential analysis for paired-end reads: FastQC and Trim Galore read QC, BWA-MEM (default), Bowtie2, Chromap or STAR alignment, library merge and Picard mark-duplicates, BAMTools blacklist/orphan filtering, preseq and phantompeakqualtools complexity QC, bigWig tracks, deepTools QC plots, MACS3 broad/narrow peak calling with input controls, HOMER annotation, FRiP scoring, consensus peaks with featureCounts/DESeq2 QC, an IGV session and MultiQC.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- annotate_boolean_peaks
- annotate_boolean_peaks_multi
- annotate_boolean_peaks_narrow
- annotate_boolean_peaks_narrow_multi
- bam_remove_orphans
- bamtools_filter
- bedtools_genomecov
- blacklist_regions
- bowtie2_align
- bowtie2_index_build
- bwa_index_build
- bwa_mem
- chromap_align
- chromap_index_build
- deeptools_computematrix
- deeptools_plotfingerprint
- deeptools_plotheatmap
- deeptools_plotprofile
- deseq2_qc
- deseq2_qc_multi
- deseq2_qc_narrow
- deseq2_qc_narrow_multi
- fastqc
- flagstat_align
- flagstat_filter
- flagstat_markdup
- frip_score
- frip_score_narrow
- getchromsizes
- gtf2bed
- homer_annotate_consensus
- homer_annotate_consensus_multi
- homer_annotate_consensus_narrow
- homer_annotate_consensus_narrow_multi
- homer_annotatepeaks
- homer_annotatepeaks_narrow
- idxstats_align
- idxstats_filter
- idxstats_markdup
- igv
- igv_multi
- igv_narrow
- igv_narrow_multi
- index_align
- index_filter
- index_markdup
- ip_cleanup
- ip_cleanup_narrow
- khmer
- macs3_callpeak
- macs3_callpeak_narrow
- macs3_consensus
- macs3_consensus_multi
- macs3_consensus_narrow
- macs3_consensus_narrow_multi
- markduplicates
- mergesamfiles
- multiqc
- multiqc_custom_peaks
- multiqc_custom_peaks_narrow
- multiqc_custom_phantompeakqualtools
- multiqc_multi
- multiqc_narrow
- multiqc_narrow_multi
- multiqc_workflow_summary
- pair_cleanup
- peak_aggregate_gate
- peak_aggregate_gate_narrow
- peak_consensus_gate_multi
- peak_consensus_gate_multi_narrow
- peak_input_gate
- phantompeakqualtools
- picard_collectmultiplemetrics
- plot_homer_annotatepeaks
- plot_homer_annotatepeaks_narrow
- plot_macs3_qc
- plot_macs3_qc_narrow
- preseq
- sort_align
- sort_filter
- sort_name
- star_align
- star_genomegenerate
- stats_align
- stats_filter
- stats_markdup
- subread_featurecounts
- subread_featurecounts_multi
- subread_featurecounts_narrow
- subread_featurecounts_narrow_multi
- trim_filter
- trimgalore
- ucsc_bedgraphtobigwig

**Excluded**

- none

**Not applicable** (upstream-absent features, boilerplate, dead code, deliberate non-goals — see the excluded-key taxonomy in [Traitome/oxo-flow#267](https://github.com/Traitome/oxo-flow/issues/267))

- UMITOOLS_EXTRACT / umi_extract — with_umi is hardcoded to false in chipseq.nf (dead branch at 2.1.0; the parameter does not exist in nextflow.config)
- prepare_genome / samplesheet_check — compressed-reference GUNZIP + UNTAR/UNTARFILES convenience (bwa/bowtie2/star index tarballs + chromap index tarball), GFFREAD (GFF3 -> GTF) and samplesheet validation/staging (Nextflow plumbing; the port consumes pre-built plain reference files). The index/chrom-sizes generation steps are ported as gated rules: GTF2BED (make_gene_bed), GENOME_BLACKLIST_REGIONS (make_blacklist_regions), CUSTOM_GETCHROMSIZES (make_chrom_sizes), BWA_INDEX (make_bwa_index), BOWTIE2_BUILD (make_bowtie2_index), CHROMAP_INDEX (make_chromap_index) and STAR_GENOMEGENERATE (make_star_index)
- save_reference / save_trimmed / save_unaligned publish branches — the port always keeps intermediates (behaves as save_align_intermeds=true); upstream 2.1.0 has no save_mapped / save_tracks params. save_macs_pileup is ported (conditional pileup .bdg publication in both macs3 rules)

## Live-test profile

Published live bench evidence (2026-12-30, oxo-flow 0.38.1, exit 0) covers the shipped-fixture default path: 144 tasks succeeded across 84 rules with aligner=bwa, paired-end, narrow_peak=false (broad peaks), single-antibody (H3K4me3), single library (Lb), multiple_groups=false and multi_antibody=false. Executed paths include per-library FastQC, Trim Galore, BWA-MEM, sort/index/stats/flagstat/idxstats, MergeSamFiles, MarkDuplicates, BAM filtering and orphan removal, phantompeakqualtools, preseq, Picard CollectMultipleMetrics, MACS3 broad peak calling with HOMER annotation/FRiP/QC plots, consensus peaks with HOMER/boolean annotation and featureCounts, deepTools/bedGraph/bigWig tracks, khmer, IGV, MultiQC and the workflow summary. DESeq2 QC is gated on multiple_groups=true (shipped default false) and did not execute.

**Not exercised by the live run**

- alternative aligners (aligner=bowtie2|chromap|star; bowtie2_align, chromap_index_build/chromap_align, star_align)
- narrow_peak=true branch (*_narrow rules for peak calling, consensus, annotation, IGV, MultiQC and DESeq2)
- multi-antibody mode (profiles/multi_antibody.toml; *_multi and *_narrow_multi rules)
- multiple_groups=true (DESeq2 QC; shipped default multiple_groups=false)
- multi-library runs (library_ids with more than one library; the live run used the default single library Lb)
- gated reference builders (make_bwa_index, make_bowtie2_index, make_chromap_index, make_star_index, make_gene_bed, make_blacklist_regions, make_chrom_sizes)
- skip_* flags set to true (all skip flags default false; the live run exercised the default producers)

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-chipseq/blob/b4a5fae21b16df768c39d29d9d623675ec661e12/README.md#fidelity).

## Fidelity

| Upstream process | oxo-flow rule | Tool (version) | Notes |
|---|---|---|---|
| FASTQ_FASTQC_UMITOOLS_TRIMGALORE → FASTQC | `fastqc` | fastqc 0.12.1 | identical command (`--quiet --threads --memory`, 10GB cap); UMITOOLS_EXTRACT branch not ported (`with_umi=false` by default) |
| FASTQ_FASTQC_UMITOOLS_TRIMGALORE → TRIMGALORE | `trimgalore` | trim-galore 0.6.7 | identical (`--fastqc --cores n-4 --paired --gzip`, conditional `--nextseq/--clip_r1/--clip_r2/--three_prime_clip_*`) |
| BWA_MEM | `bwa_mem` | bwa 0.7.17, samtools 1.17 | identical (`-M -R '@RG...'`, secondary filter `-F 0x0100`, `-t` cores, `sort -T`); index lookup via `find` over `config.bwa_index`, same as upstream; gated on `aligner='bwa'` |
| STAR_GENOMEGENERATE (local) | `star_genomegenerate` | star 2.6.1d | gated (`aligner='star' && make_star_index`); identical command (`--genomeSAindexNbases` awk over the `.fai`); index written to `results/star/index/` |
| STAR_ALIGN (local) | `star_align` | star 2.6.1d | gated (`aligner='star'`); identical command (defaults + `--outSAMtype BAM Unsorted`, RG line with ID/SM + conditional CN); `Aligned.out.bam` renamed to `.Lb.bam` so the shared downstream chain is reused; logs published to `results/bwa/library/log/` for MultiQC auto-discovery |
| BOWTIE2_ALIGN | `bowtie2_align` | bowtie2 2.5.2, samtools 1.18 | gated (`aligner='bowtie2'`); identical command (`find`-located index with `.bt2l` fallback, paired-end `-1/-2`, `--threads`, RG flags `--rg-id/--rg` with `SM` minus `_T\d+` + conditional `CN`, `sort_bam=false`/`save_unaligned=false` so `samtools view` emits the BAM directly); stderr teed to `{pair_id}.Lb.bowtie2.log`, published under `results/bwa/library/log/` for MultiQC auto-discovery (upstream drops the log — no MultiQC bowtie2 section there) |
| CHROMAP_CHROMAP | `chromap_align` | chromap 0.2.6, samtools 1.20 | gated (`aligner='chromap'`); identical command (`-l 2000 --low-mem --SAM -t -x -r -1/-2`, then `samtools addreplacerg -r '@RG...'` + `samtools view -bh`); barcodes/whitelist/chr-order inputs are empty upstream (`[]`), so no such flags |
| BAM_SORT_STATS_SAMTOOLS (library, SAMTOOLS_SORT + SAMTOOLS_INDEX + BAM_STATS_SAMTOOLS) | `sort_align` + `index_align` + `stats_align`/`flagstat_align`/`idxstats_align` | samtools 1.17 | identical commands (`samtools cat \| samtools sort` pipeline, `samtools index -@`, stats/flagstat/idxstats) |
| PICARD_MERGESAMFILES_LIBRARY | `mergesamfiles` | picard 3.2.0 | per-library chain via the `library` [[values]] table (`values_from = "config.library_ids"`, default `Lb` = single-library byte-identical); `--arg library_ids=Lb,Lb2` fans aligner/sort/index/QC per library and MergeSamFiles gathers into the per-pair mLb BAM (upstream multi-library branch); the single-library symlink fast-path is subsumed — MergeSamFiles over one input produces the same mLb output |
| BAM_MARKDUPLICATES_PICARD (PICARD_MARKDUPLICATES + SAMTOOLS_INDEX + BAM_STATS_SAMTOOLS) | `markduplicates` + `index_markdup` + `stats_markdup`/`flagstat_markdup`/`idxstats_markdup` | picard 3.2.0, samtools 1.17 | identical (`--ASSUME_SORTED true --REMOVE_DUPLICATES false --VALIDATION_STRINGENCY LENIENT --TMP_DIR tmp`, `XMX = memory*1024*8/10` heap) |
| BAM_FILTER_BAMTOOLS → BAMTOOLS_FILTER | `bamtools_filter` | samtools 1.17, bamtools 2.5.2 | identical (`-F 0x004 -F 0x0008 -f 0x001`, conditional `-F 0x0400`/`-q 1` on `keep_dups`/`keep_multi_map`, `-L blacklist`, `assets/bamtools_filter_pe.json`) |
| BAM_FILTER_BAMTOOLS → SAMTOOLS_SORT (name sort) | `sort_name` | samtools 1.17 | identical (`samtools cat \| samtools sort -n`, prefix `.mLb.flT.name_sorted`) |
| BAM_REMOVE_ORPHANS | `bam_remove_orphans` | python 3.8 | identical (`bampe_rm_orphan.py ... --only_fr_pairs`) |
| BAM_FILTER_BAMTOOLS → BAM_SORT_STATS_SAMTOOLS | `sort_filter` + `index_filter` + `stats_filter`/`flagstat_filter`/`idxstats_filter` | samtools 1.17 | identical commands, prefix `.mLb.clN.sorted` |
| PRESEQ_LCEXTRAP | `preseq` | preseq 3.2.0 | identical (`lc_extrap -verbose -bam -seed 1 -pe`, command log to stderr) |
| PICARD_COLLECTMULTIPLEMETRICS | `picard_collectmultiplemetrics` | picard 3.2.0 | identical (`-Xmx` heap, `--VALIDATION_STRINGENCY LENIENT --TMP_DIR tmp`, reference, `mv *.CollectMultipleMetrics.*`) |
| PHANTOM_PEAK_QUALTOOLS | `phantompeakqualtools` | r-base 3.5.1, phantompeakqualtools 1.2.2 | identical (`RUN_SPP=which run_spp.R`, `Rscript --max-ppsize=500000 -e "library(caTools); source(..)" -c= -savp= -savd= -out= -p=threads`) |
| MULTIQC_CUSTOM_PHANTOM_PEAK_QUALTOOLS | `multiqc_custom_phantompeakqualtools` | r-base 3.5.1 | identical (cross.correlation RData table, `$9`/`$10` NSC/RSC awk, header concat) |
| BEDTOOLS_GENOMECOV | `bedtools_genomecov` | bedtools 2.30.0 | identical (`-bg -scale 1e6/mapped -pc`, sort, scale-factor file) |
| UCSC_BEDGRAPHTOBIGWIG | `ucsc_bedgraphtobigwig` | ucsc-bedgraphtobigwig 445 | identical |
| DEEPTOOLS_COMPUTEMATRIX (scale-regions) | `deeptools_computematrix` | deeptools 3.5.5 | identical (regionBodyLength 1000, ±3000, `--missingDataAsZero --skipZeros --smartLabels`) |
| DEEPTOOLS_PLOTPROFILE / DEEPTOOLS_PLOTHEATMAP | `deeptools_plotprofile` / `deeptools_plotheatmap` | deeptools 3.5.5 | identical |
| DEEPTOOLS_PLOTFINGERPRINT | `deeptools_plotfingerprint` | deeptools 3.5.5 | identical (`--skipZeros --numberOfSamples 500000 --labels ip control`, paired bamfiles); control-only samples skipped like upstream |
| KHMER_UNIQUEKMERS | `khmer` | khmer 3.0.0a3 | identical (`unique-kmers.py -k read_length -R report`, `grep ^number`); gated on `macs_gsize` being empty, same as upstream |
| MACS2_CALLPEAK (nf-core) | `macs3_callpeak` | macs3 3.0.1 | identical flags (`--keep-dup all --broad --broad-cutoff 0.1`, conditional `--bdg --SPMR` on `save_macs_pileup`, gsize from khmer or config); treatment/control pairs map the upstream `ch_ip`/`ch_ip_control_bam` join — control-only samples are skipped via `optional = true`; gated on `narrow_peak=false`; pileup `.bdg` files moved to the macs3 dir when `save_macs_pileup=true` |
| FRIP_SCORE | `frip_score` | bedtools 2.30.0, samtools 1.17 | identical (intersectBed `-c -f 0.20`, flagstat `mapped (` non-primary fraction); gated on `narrow_peak=false` |
| MULTIQC_CUSTOM_PEAKS | `multiqc_custom_peaks` | bash, awk | identical (`wc -l` peak count, FRiP header concat); peak-count for control-only samples skipped like upstream; gated on `narrow_peak=false` |
| HOMER_ANNOTATEPEAKS | `homer_annotatepeaks` | homer 4.11 | identical (`-gid -gtf -cpu`); gated on `narrow_peak=false` |
| PLOT_MACS3_QC | `plot_macs3_qc` | r-base 3.5.1, macs3 3.0.1 | identical (`-i` comma paths, `-s` paths minus `_peaks.broadPeak`, `-o qc -p macs3_peak`); gated on `narrow_peak=false` |
| PLOT_HOMER_ANNOTATEPEAKS | `plot_homer_annotatepeaks` | r-base 3.5.1, homer 4.11 | identical (comma paths, summary + MQC header concat); gated on `narrow_peak=false` |
| BED_CONSENSUS_QUANTIFY_QC_BEDTOOLS_FEATURECOUNTS_DESEQ2 → MACS3_CONSENSUS (local) | `macs3_consensus` | bedtools 2.30.0, macs3 3.0.1 | identical (mergeBed collapse, `macs3_merged_expand.py --min_replicates`, awk BED/SAF conversion, `plot_peak_intersect.r`, antibody.txt); gated on `narrow_peak=false` |
| BED_CONSENSUS_QUANTIFY_QC_BEDTOOLS_FEATURECOUNTS_DESEQ2 → HOMER_ANNOTATEPEAKS (consensus) | `homer_annotate_consensus` | homer 4.11 | identical; gated on `narrow_peak=false` |
| ANNOTATE_BOOLEAN_PEAKS (local) | `annotate_boolean_peaks` | ubuntu 20.04 | identical (`cut -f2-`, sorted paste); gated on `narrow_peak=false` |
| SUBREAD_FEATURECOUNTS | `subread_featurecounts` | subread 2.0.1 | identical (`-F SAF -O --fracOverlap 0.2 -p -s 0`, counts IP-sample BAMs only); gated on `narrow_peak=false` |
| DESEQ2_QC (local) | `deseq2_qc` | mulled DESeq2 1.38.0 | identical (`--id_col 1 --sample_suffix .mLb.clN.sorted.bam --count_col 7 --vst TRUE`, header sed `_1` suffixes, mv to deseq2/); gated on `narrow_peak=false` |
| IGV (local) | `igv` | python 3.8.3 | identical (bigWig/Peak/bed find, consensus guard, antibody.txt, `igv_files_to_session.py ... --path_prefix '../../'`, genome.fa publish); gated on `narrow_peak=false` |
| MULTIQC (local) | `multiqc` | multiqc 1.23 | upstream mechanism replicated: `multiqc_config.yml` staged in cwd, `multiqc -f .`; config `path_filters`/`report_section_order` adapted to this port's `results/` layout; report, `multiqc_data/` and `multiqc_plots/` moved into `results/multiqc/broad_peak/`; gated on `narrow_peak=false` |
| MACS2_CALLPEAK / FRIP_SCORE / MULTIQC_CUSTOM_PEAKS / HOMER_ANNOTATEPEAKS / PLOT_MACS3_QC / PLOT_HOMER_ANNOTATEPEAKS / MACS3_CONSENSUS / HOMER_ANNOTATEPEAKS (consensus) / ANNOTATE_BOOLEAN_PEAKS / SUBREAD_FEATURECOUNTS / DESEQ2_QC / IGV / MULTIQC — narrow_peak mode | `*_narrow` rules (13) | same tools | identical commands with the upstream narrow_peak layout: MACS3 without `--broad/--broad-cutoff` (plus `*_summits.bed`), `narrowPeak` suffixes everywhere, `narrow_peak/` dirs (macs3, consensus, igv, multiqc), consensus merge of columns 2-10 (`collapse` x9) and `--is_narrow_peak`; all gated on `narrow_peak=true` |
| GTF2BED | `gtf2bed` | perl 5.26.2 | gated (`make_gene_bed`); runs the upstream `bin/gtf2bed` script verbatim; output fixed at `results/genome/gene.bed` (upstream names it after the GTF basename) |
| GENOME_BLACKLIST_REGIONS | `blacklist_regions` | bedtools 2.30.0 | gated (`make_blacklist_regions`); identical `sortBed \| complementBed` pipeline producing `chrom.sizes.include_regions.bed` |
| CUSTOM_GETCHROMSIZES | `getchromsizes` | samtools 1.20 | gated (`make_chrom_sizes`); identical script (`samtools faidx` + `cut -f 1,2`); the fasta is symlinked into `results/genome/` so the user's reference files are never touched; outputs fixed at `results/genome/chrom.sizes` + `results/genome/genome.fa.fai` (upstream names them `{fasta}.sizes` / `{fasta}.fai`) |
| BWA_INDEX | `bwa_index_build` | bwa 0.7.18 | gated (`aligner='bwa' && make_bwa_index`); identical command (`bwa index -p {prefix} {fasta}`); prefix fixed at `results/bwa/index/genome` (upstream names the files after the fasta basename — `bwa_mem` locates the index by `find`, so the prefix is transparent) |
| BOWTIE2_BUILD | `bowtie2_index_build` | bowtie2 2.5.2 | gated (`aligner='bowtie2' && make_bowtie2_index`); identical command (`bowtie2-build --threads`); index base fixed at `results/bowtie2/index/genome` (upstream names the files after the fasta basename — `bowtie2_align` locates the index by `find`, so the base is transparent) |
| CHROMAP_INDEX | `chromap_index_build` | chromap 0.2.6 | gated (`aligner='chromap' && make_chromap_index`); identical command (`chromap -i -t -r -o`); output fixed at `results/chromap/index/genome.index` (upstream names it `{fasta.baseName}.index`) |
| prepare_genome (gunzip/untar, GFFREAD) / samplesheet_check | — | — | **not ported** — compressed-reference gunzip/untar convenience, GFFREAD (GFF3 -> GTF) and samplesheet validation/staging (the port consumes pre-built plain reference files; the samplesheet analogue is `[[pairs]]`). The reference-derivation steps that make sense on plain files ARE ported as gated rules — getchromsizes and the BWA/Bowtie2/Chromap/STAR index builders (rows above) |
| UMI handling (UMITOOLS_EXTRACT, umi_extract) | — | — | **not ported** — `with_umi=false` is hardcoded in chipseq.nf at 2.1.0 (dead branch; the parameter does not exist) |
| save_reference / save_trimmed / save_unaligned outputs | — | — | publish branches that are `false` by default upstream; the port always behaves as `save_align_intermeds=true` (intermediates are kept). Upstream 2.1.0 has no `save_mapped` / `save_tracks` params. `save_macs_pileup` IS ported (conditional pileup publication in both macs3 rules) |
| DUMP_SOFTWARE_VERSIONS | engine-native export: `oxo-flow report --versions-yml <file> main.oxoflow` | — | oxo-flow ≥ 0.17.0 exports an nf-core-style `versions.yml` derived statically from the workflow declarations: one entry per rule (83 rules) with the pinned container image (registry + tag). Deviation: it is a standalone CI-diff artifact, not a per-process runtime capture — upstream records each tool's runtime version at execution time; the export reflects the pinned versions in the definition (resolved runtime package versions depend on the execution environment). Per-rule `versions.yml` emission inside every command is deliberately not replicated (it would change every rule's command while the default plan stays byte-identical). |
| pipeline summary + software versions sections of MultiQC | — | — | **not ported** — nf-core template paramsSummaryMap section from Nextflow metadata; `multiqc_data/` and `multiqc_plots/` ARE published. (The software-versions half — DUMP_SOFTWARE_VERSIONS — is covered by the engine-native export above.) |
| Multi-antibody consensus (`consensus_cluster` grouping) | `macs3_consensus_multi` / `homer_annotate_consensus_multi` / `annotate_boolean_peaks_multi` / `subread_featurecounts_multi` / `deseq2_qc_multi` / `igv_multi` / `multiqc_multi` (+ `*_narrow_multi` variants) | same tools | upstream groups the consensus chain by `meta.antibody` (groupTuple `by: antibody`); the port does the same with the engine's metadata binding — `[workflow] metadata_file` (TSV: sample + antibody columns) + `input_groups` `group_by = "meta.antibody"` runs the consensus chain once per distinct antibody with per-antibody inputs, and the IGV/MultiQC rules collect every antibody. Gated on `config.multi_antibody` (default `false` — the single-antibody `config.antibody` path is byte-identical); see [Multi-antibody runs](https://github.com/oxo-flow-community/oxo-flow-chipseq#known-divergences) |

### Known divergences

- **Sample metadata**: nf-core reads a samplesheet (`--input`); oxo-flow uses
  `[[pairs]]` in `main.oxoflow` (pair_id, experiment, control). `ip_ids`
  (samples that receive peak calling) must be kept in sync with `[[pairs]]`.
  Upstream runs MACS3/FRiP/plotFingerprint only for samples that have a
  control; the port mirrors this exactly: per-pair rules whose `{control}`
  input is empty for control-only samples are skipped at run time
  (`optional = true`).
- **Reference inputs**: upstream derives references from `--genome`/iGenomes
  (GTF2BED for gene body regions, blacklist check); this port consumes
  pre-built files (`fasta`, `gtf`, `gene_bed`, `chrom_sizes`, `blacklist`,
  index prefixes). The derivation steps that make sense on plain reference
  files are ported as gated rules — `make_gene_bed`, `make_blacklist_regions`,
  `make_chrom_sizes`, `make_bwa_index`, `make_bowtie2_index`,
  `make_chromap_index`, `make_star_index` (see the Fidelity table).
- **Fixed output names for derived references**: the gated reference rules
  write fixed names — `results/genome/gene.bed`,
  `results/genome/chrom.sizes`, `results/genome/genome.fa.fai`,
  `results/bwa/index/genome.*`, `results/bowtie2/index/genome.*.bt2`,
  `results/chromap/index/genome.index`, `results/star/index/` — where
  upstream names outputs after the FASTA/GTF basename. The consuming rules
  locate indexes by `find`, so the prefix is transparent; point the config
  keys at the generated paths when the rules are enabled.
- **Multi-library merge not ported**: upstream groups libraries by
  `meta.id` minus `_T\d+` and merges variable-size library sets before
  markduplicates. The merge itself is expressible in oxo-flow
  (`expand_inputs` glob over the libraries), but every downstream rule keys
  on `pair_id`; a second per-sample grouping dimension would restructure the
  whole pipeline, so only the single-library default path (the upstream
  symlink shortcut, replicated exactly) is ported.
- **MultiQC config**: `path_filters` and `report_section_order` were adapted
  to the port's `results/` layout and the `antibody.txt` convention; the
  `multiqc_multi` variant scans the per-antibody `consensus/{antibody}/`
  trees instead of relying on antibody-specific inputs. Module order and
  custom-content sections are otherwise identical.
- **Aligner output tree**: every aligner's results stay under `results/bwa/`
  (bwa_mem/star_align/bowtie2_align/chromap_align all produce
  `results/bwa/library/{pair_id}.Lb.bam`, so the whole downstream chain is
  shared — upstream writes `results/{aligner}/library/` instead). Upstream
  also routes STAR BAMs through the same `results/bwa/` subworkflows — the
  difference is only that upstream STAR alignment writes
  `{id}.Aligned.out.bam`; the port renames it to `.Lb.bam`. STAR logs are
  published to `results/bwa/library/log/` (upstream feeds them to MultiQC
  only, from the workdir); the bowtie2 log (`{pair_id}.Lb.bowtie2.log`) is
  published to the same directory for MultiQC auto-discovery (upstream does
  not feed it to MultiQC at all).
- **STAR index generation**: `star_genomegenerate` computes
  `--genomeSAindexNbases` from the provided `.fai` (upstream re-derives the
  index with `samtools faidx` inside its workdir); this port consumes the
  supplied index so the reference files are never touched. Index outputs go
  to a fixed `results/star/index/` directory — set
  `star_index = "results/star/index"` with `make_star_index = true`.
- **GTF2BED output name**: `gtf2bed` writes `results/genome/gene.bed`
  (upstream names it `{gtf.baseName}.bed`); point `gene_bed` at the generated
  file when using `make_gene_bed = true`.
- **No `--narrow-cutoff` at 2.1.0**: the upstream `narrow_peak` parameter has
  no cutoff argument in this release (it only switches file names, MACS3
  broad args and the consensus merge columns) — the port matches that
  behaviour exactly.
- **known limitation**: with `skip_consensus_peaks = true` the IGV/MultiQC
  consensus inputs (`consensus_peaks.bed`, featureCounts summary) are absent;
  keep the default (`false`) or set `skip_igv`/`skip_multiqc` together.

## Links

- Repository: [oxo-flow-chipseq](https://github.com/oxo-flow-community/oxo-flow-chipseq)
- Upstream: [nf-core/chipseq](https://github.com/nf-core/chipseq) @ `2.1.0`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-08-15 · last catalog sync 2026-09-05. See the repository's NOTICE for full attribution.
