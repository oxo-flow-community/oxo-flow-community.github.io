---
title: "Nanopore long-read: demultiplexing, QC and alignment"
description: "Nanopore long-read: demultiplexing, QC and alignment — a nextflow workflow in genomics, 55 rules, 31 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-nanoseq</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>Nanopore long-read: demultiplexing, QC and alignment</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-nanoseq">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span><span class=ox-tag-sep></span><span class="ox-tag">nanopore</span><span class="ox-tag">long-read</span><span class="ox-tag">demultiplexing</span><span class="ox-tag">alignment</span><span class="ox-tag">qcat</span><span class="ox-tag">minimap2</span><span class="ox-tag ox-more-item">multiqc</span><span class="ox-tag ox-more-item">nf-core</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+2</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-nanoseq" data-fleet-mode="full"></div>
<p class="ox-desc">A nanopore long-read pipeline: samplesheet check, qcat barcode demultiplexing, NanoPlot + FastQC QC, minimap2 (or graphmap2) alignment, samtools view/sort/index, samtools stats/flagstat/idxstats, BigWig/BigBed tracks, NanoLyse contamination filtering, medaka/DeepVariant/PEPPER-Margin-DeepVariant short variant calling, Sniffles/cuteSV structural variant calling, bambu/StringTie2+featureCounts quantification with DESeq2/DEXSeq differential analysis, Nanopolish+xPore/m6anet RNA modification analysis, JAFFA RNA fusion detection (cDNA/directRNA; reference bundle auto-downloaded from figshare or supplied via config.jaffal_ref_dir as a directory or tar.gz), pre-aligned-BAM input, and a MultiQC report. The default path is the DNA protocol with all gated branches off by default (matching upstream). Every rule runs from a pinned conda/pixi environment spec (conda-forge/bioconda builds, exact-version PyPI pins or commit-pinned git sources, or repo-local pinned-source installers); no container runtime is required.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-nanoseq" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-nanoseq</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-nanoseq" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">55</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 12 CPUs / 84 GB per rule (minimap2 index)">up to 12 CPUs / 84 GB per rule (minimap2 index)</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">genomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/nf-core/nanoseq">nf-core/nanoseq</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>3.1.0</code></span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2286.1"><code>10.48546/workflowhub.workflow.2286.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="python">python</span><span class="tchip" title="qcat">qcat</span><span class="tchip ox-more-item" title="nanoplot">nanoplot</span><span class="tchip ox-more-item" title="fastqc">fastqc</span><span class="tchip ox-more-item" title="samtools">samtools</span><span class="tchip ox-more-item" title="perl">perl</span><span class="tchip ox-more-item" title="minimap2">minimap2</span><span class="tchip ox-more-item" title="bedtools">bedtools</span><span class="tchip ox-more-item" title="ucsc-bedgraphtobigwig">ucsc-bedgraphtobigwig</span><span class="tchip ox-more-item" title="ucsc-bedtobigbed">ucsc-bedtobigbed</span><span class="tchip ox-more-item" title="multiqc">multiqc</span><span class="tchip ox-more-item" title="nanolyse">nanolyse</span><span class="tchip ox-more-item" title="graphmap">graphmap</span><span class="tchip ox-more-item" title="sed">sed</span><span class="tchip ox-more-item" title="medaka">medaka</span><span class="tchip ox-more-item" title="tabix">tabix</span><span class="tchip ox-more-item" title="deepvariant">deepvariant</span><span class="tchip ox-more-item" title="pepper-margin-deepvariant">pepper-margin-deepvariant</span><span class="tchip ox-more-item" title="sniffles">sniffles</span><span class="tchip ox-more-item" title="cutesv">cutesv</span><span class="tchip ox-more-item" title="bcftools">bcftools</span><span class="tchip ox-more-item" title="bambu">bambu</span><span class="tchip ox-more-item" title="stringtie">stringtie</span><span class="tchip ox-more-item" title="subread">subread</span><span class="tchip ox-more-item" title="deseq2">deseq2</span><span class="tchip ox-more-item" title="dexseq">dexseq</span><span class="tchip ox-more-item" title="nanopolish">nanopolish</span><span class="tchip ox-more-item" title="xpore">xpore</span><span class="tchip ox-more-item" title="m6anet">m6anet</span><span class="tchip ox-more-item" title="jaffa">jaffa</span><span class="tchip ox-more-item" title="curl">curl</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+29</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-nanoseq</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>Nanopore sequencing pipeline</strong> (nf-core/nanoseq port): given a raw Nanopore FASTQ and a reference genome, it demultiplexes, quality-checks, aligns, and aggregates a MultiQC report, with optional variant calling, transcript quantification, and RNA-modification analysis.</p>
<p><strong>1. Input preparation</strong> — <code>samplesheet_check</code> validates the samplesheet, then <code>qcat</code> demultiplexes the raw FASTQ; each detected barcode becomes the per-sample identity downstream.</p>
<p><strong>2. Reference prep</strong> — <code>samtools_faidx</code> indexes the reference, <code>get_chrom_sizes</code> derives chromosome sizes from it, and <code>gtf2bed</code> converts a GTF annotation to BED12 when supplied.</p>
<p><strong>3. Read QC</strong> — <code>nanoplot</code> and <code>fastqc</code> run in parallel on demultiplexed reads, each skippable.</p>
<p><strong>4. Alignment</strong> — <code>minimap2_index</code> → <code>minimap2_align</code> maps reads; with aligner = graphmap2, <code>graphmap2_index</code> → <code>graphmap2_align</code> runs instead — the two routes are mutually exclusive.</p>
<p><strong>5. BAM processing</strong> — both routes converge into <code>samtools_view</code>, then <code>samtools_sort</code> → <code>samtools_index</code> (or the combined <code>samtools_sort_index</code> under variant calling); <code>samtools_stats</code>, <code>samtools_flagstat</code>, <code>samtools_idxstats</code> run on the sorted BAM.</p>
<p><strong>6. Coverage tracks</strong> — <code>bedtools_genomecov</code> converts the BAM to BEDGraph, <code>ucsc_bedgraphtobigwig</code> to BigWig; on cDNA/directRNA protocols <code>bedtools_bamtobed</code> → <code>ucsc_bed12tobigbed</code> adds BigBed tracks.</p>
<p><strong>7. Variant calling (DNA, off by default)</strong> — short callers are mutually exclusive: <code>medaka_variant</code> → <code>medaka_bgzip_vcf</code> → <code>medaka_tabix_vcf</code>, <code>deepvariant</code> → <code>deepvariant_tabix_vcf</code> + <code>deepvariant_tabix_gvcf</code>, or <code>pepper_margin_deepvariant</code>; structural ones: <code>sniffles</code> → <code>sniffles_sort_vcf</code> → <code>sniffles_tabix_vcf</code> or <code>cutesv</code> → <code>cutesv_sort_vcf</code> → <code>cutesv_tabix_vcf</code>.</p>
<p><strong>8. Quantification (cDNA/directRNA)</strong> — <code>bambu</code> counts transcripts in one step, or <code>stringtie2</code> → <code>stringtie_merge</code> → <code>subread_featurecounts</code>; the routes are mutually exclusive, and counts feed <code>deseq2</code>/<code>dexseq</code> (bambu) or <code>deseq2_featurecounts</code>/<code>dexseq_featurecounts</code> (featureCounts).</p>
<p><strong>9. RNA modifications (directRNA)</strong> — <code>nanopolish_index_eventalign</code> event-aligns reads; <code>xpore_dataprep</code> → <code>xpore_diffmod</code> and <code>m6anet_dataprep</code> → <code>m6anet_inference</code> fan out in parallel.</p>
<p><strong>10. Reporting</strong> — <code>dumpsoftwareversions</code> merges tool versions; <code>multiqc</code> aggregates the FastQC and samtools results into one report.</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-nanoseq+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-nanoseq
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-nanoseq` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-nanoseq@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-nanoseq` clones the repo into `./oxo-flow-nanoseq`, then `oxo-flow dry-run oxo-flow-nanoseq/main.oxoflow` previews it. If `./oxo-flow-nanoseq` already exists, reuse it and run only the dry-run command.


Default path is the DNA protocol with all gated branches off (matching upstream); `protocol=cDNA skip_bigwig=true` switches to the transcriptome path (see README).

## Installation

**Engine.** oxo-flow >= 0.12.0

**Toolchain.** conda/pixi envs — conda-forge + bioconda pinned builds, with repo-local pinned-source installers for the three branch-gated callers: envs/medaka.yaml (medaka 1.4.4 PyPI wheel + TensorFlow 2.2.2 with pinned 2.2-era Python stack, including packaging/importlib-metadata/zipp closure, + era-matched bioconda deps), envs/deepvariant.yaml (DeepVariant 1.4.0 official prebuilt binaries + WGS model from GCS, pinned generation+md5; TF 2.7.0; commit-pinned tf-slim + exact requests closure + pinned conda crcmod; GLIBC_2.29 -> 2.2.5 libm verneed patch in launcher; zipapps run under env sys.executable via a runpy bootstrap that filters script dir from sys.path on Python 3.8), envs/pepper.yaml (PEPPER a796f0d + Margin 69f6fff built from size+SHA-256-pinned source archives including CMake-fetched htslib 1.9/pybind11 2.6.2; DeepVariant 1.3.0 binaries + ONT R9 PEPPER/DeepVariant models from pinned layers; conda TF 2.7.0, torch 1.10.0/torchvision 0.11.2, PyYAML 5.4.1, onnx/onnxruntime 1.10.0; commit-pinned tf-slim + exact requests/ipython closures; CPU-only, ONT R9 models only; ~2 GB model download at env build; same GLIBC patch; strict argv-based run_pepper_margin_deepvariant wrapper with fail-closed output checks and rerun cleanup). DeepVariant/pepper specs embed a helper-bundle SHA-256 so _tools edits invalidate the bench env key.

**Requirements.**

- genome FASTA reference (config.reference; defaults to test fixtures — override for real data)
- samplesheet CSV (config.input) plus raw nanopore FASTQ for demultiplexing (config.input_path; with skip_demultiplexing=true provide pre-split reads in the samplesheet input_file column or pre_split_fastq_dir, staged by fastq_stage)
- optional GTF annotation (config.gtf + config.gtf_base) — only needed for the cDNA/directRNA junction-bed path
- compute: up to 12 CPUs / 84 GB RAM per rule (minimap2 index; most medium rules request 6 CPUs / 42 GB)
- conda or mamba at runtime to create the pinned envs/*.yaml environments; envs/deepvariant.yaml downloads pinned GCS binaries/model and a commit-pinned tf-slim (GitHub), and envs/pepper.yaml needs GitHub (codeload/release archives), GCS, and Docker Hub model layers at env-build time — all login-side egress; optional OXO_DV_ARTIFACT_CACHE and OXO_PEPPER_ARTIFACT_CACHE (verified downloads) help slow egress; envs/pepper.yaml is CPU-only and ONT R9-model-only; sdist-only pure-Python/optional-extension pins (wget, progressbar33, wrapt, intervaltree, termcolor) build via pip build isolation
- glibc >= 2.28 for the DeepVariant 1.4/1.3 prebuilt binaries (patched verneed; verified on Rocky 8 glibc 2.28)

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-nanoseq
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-nanoseq
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-nanoseq key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy aligner = value" aria-label="Copy aligner = minimap2 to clipboard" data-copy="aligner = minimap2">aligner</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>minimap2</code></td>
<td class="ox-p-desc">-- Alignment<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bam_suffix = value" aria-label="Copy bam_suffix = .sorted.bam to clipboard" data-copy="bam_suffix = .sorted.bam">bam_suffix</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>.sorted.bam</code></td>
<td class="ox-p-desc">-- Suffix appended to per-sample bam names wherever rules consume reads:<br>&quot;.sorted.bam&quot; (alignment branch) or &quot;.bam&quot; (skip_alignment branch,<br>user bams linked by bam_rename). Mirrors the upstream channel swap<br>between BAM_SORT_INDEX_SAMTOOLS.out.sortbam and BAM_RENAME.out.bam.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy barcode_kit = value" aria-label="Copy barcode_kit = RBK001 to clipboard" data-copy="barcode_kit = RBK001">barcode_kit</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>RBK001</code></td>
<td class="ox-p-desc">-- Demultiplexing (upstream defaults)<br>RBK001 matches the shipped barcoded fixture (qcat Auto-detection needs<br>at least two distinct barcodes to guess the kit; the explicit kit makes<br>the test path deterministic).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy call_variants = value" aria-label="Copy call_variants = false to clipboard" data-copy="call_variants = false">call_variants</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Variant calling (upstream default: off; also gated upstream on<br>protocol == DNA). The three short-variant callers are mutually<br>exclusive on variant_caller; structural callers on<br>structural_variant_caller (upstream defaults: medaka / sniffles).<br><span class="ox-param-usedby">used by <code>17</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy deepvariant_gpu = value" aria-label="Copy deepvariant_gpu = false to clipboard" data-copy="deepvariant_gpu = false">deepvariant_gpu</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Variant calling (upstream default: off; also gated upstream on<br>protocol == DNA). The three short-variant callers are mutually<br>exclusive on variant_caller; structural callers on<br>structural_variant_caller (upstream defaults: medaka / sniffles).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtf = value" aria-label="Copy gtf =  to clipboard" data-copy="gtf = ">gtf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">-- GTF annotation (upstream samplesheet gtf column; empty on the default path)<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtf_base = value" aria-label="Copy gtf_base =  to clipboard" data-copy="gtf_base = ">gtf_base</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">-- GTF annotation (upstream samplesheet gtf column; empty on the default path)<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy input = value" aria-label="Copy input = test/fixtures/samplesheet.csv to clipboard" data-copy="input = test/fixtures/samplesheet.csv">input</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/samplesheet.csv</code></td>
<td class="ox-p-desc">-- Samplesheet and demultiplexing input (upstream: --input / --input_path)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy input_path = value" aria-label="Copy input_path = test/fixtures/raw/sample.fastq.gz to clipboard" data-copy="input_path = test/fixtures/raw/sample.fastq.gz">input_path</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/raw/sample.fastq.gz</code></td>
<td class="ox-p-desc">-- Samplesheet and demultiplexing input (upstream: --input / --input_path)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy multiqc_config = value" aria-label="Copy multiqc_config =  to clipboard" data-copy="multiqc_config = ">multiqc_config</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">-- MultiQC options<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy multiqc_title = value" aria-label="Copy multiqc_title =  to clipboard" data-copy="multiqc_title = ">multiqc_title</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">-- MultiQC options<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy nanolyse_fasta = value" aria-label="Copy nanolyse_fasta = test/fixtures/refs/lambda.fasta.gz to clipboard" data-copy="nanolyse_fasta = test/fixtures/refs/lambda.fasta.gz">nanolyse_fasta</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/lambda.fasta.gz</code></td>
<td class="ox-p-desc">-- Raw read cleaning (upstream default: off). Upstream downloads the<br>lambda genome when --nanolyse_fasta is unset (GET_NANOLYSE_FASTA);<br>the port ships it as a checked-in fixture.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy nanopolish_fast5 = value" aria-label="Copy nanopolish_fast5 =  to clipboard" data-copy="nanopolish_fast5 = ">nanopolish_fast5</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">-- RNA modification analysis (upstream default: on, gated to protocol<br>directRNA; the fast5 dir comes from the upstream samplesheet<br>nanopolish_fast5 column — the port takes one dir for all samples)<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy out_dir = value" aria-label="Copy out_dir = results to clipboard" data-copy="out_dir = results">out_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>results</code></td>
<td class="ox-p-desc">-- Output directory (upstream: --outdir, default ./results)<br><span class="ox-param-usedby">used by <code>52</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy phase_vcf = value" aria-label="Copy phase_vcf = false to clipboard" data-copy="phase_vcf = false">phase_vcf</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Variant calling (upstream default: off; also gated upstream on<br>protocol == DNA). The three short-variant callers are mutually<br>exclusive on variant_caller; structural callers on<br>structural_variant_caller (upstream defaults: medaka / sniffles).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy protocol = value" aria-label="Copy protocol = DNA to clipboard" data-copy="protocol = DNA">protocol</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>DNA</code></td>
<td class="ox-p-desc">-- Protocol (upstream: --protocol; mandatory upstream, one of DNA/cDNA/directRNA)<br><span class="ox-param-usedby">used by <code>32</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy qcat_detect_middle = value" aria-label="Copy qcat_detect_middle = false to clipboard" data-copy="qcat_detect_middle = false">qcat_detect_middle</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Demultiplexing (upstream defaults)<br>RBK001 matches the shipped barcoded fixture (qcat Auto-detection needs<br>at least two distinct barcodes to guess the kit; the explicit kit makes<br>the test path deterministic).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy qcat_min_score = value" aria-label="Copy qcat_min_score = 60 to clipboard" data-copy="qcat_min_score = 60">qcat_min_score</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>60</code></td>
<td class="ox-p-desc">-- Demultiplexing (upstream defaults)<br>RBK001 matches the shipped barcoded fixture (qcat Auto-detection needs<br>at least two distinct barcodes to guess the kit; the explicit kit makes<br>the test path deterministic).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy quantification_method = value" aria-label="Copy quantification_method = bambu to clipboard" data-copy="quantification_method = bambu">quantification_method</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>bambu</code></td>
<td class="ox-p-desc">-- Quantification and differential analysis (upstream defaults: on, but<br>gated upstream to protocol cDNA/directRNA — never on the DNA path)<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy reference = value" aria-label="Copy reference = test/fixtures/refs/genome.fa to clipboard" data-copy="reference = test/fixtures/refs/genome.fa">reference</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/genome.fa</code></td>
<td class="ox-p-desc">-- Reference genome (collapses the samplesheet fasta column; the default<br>path uses a single reference for all samples, as in the upstream test data)<br><span class="ox-param-usedby">used by <code>14</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy reference_name = value" aria-label="Copy reference_name = genome.fa to clipboard" data-copy="reference_name = genome.fa">reference_name</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>genome.fa</code></td>
<td class="ox-p-desc">Basename of the reference; mirrors the upstream staged-file name so that<br>indexes keep the upstream naming (genome.fa.mmi / genome.fa.sizes / genome.fa.fai)<br><span class="ox-param-usedby">used by <code>10</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_nanolyse = value" aria-label="Copy run_nanolyse = false to clipboard" data-copy="run_nanolyse = false">run_nanolyse</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Raw read cleaning (upstream default: off). Upstream downloads the<br>lambda genome when --nanolyse_fasta is unset (GET_NANOLYSE_FASTA);<br>the port ships it as a checked-in fixture.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sample_bams = value" aria-label="Copy sample_bams =  to clipboard" data-copy="sample_bams = ">sample_bams</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">-- Pre-aligned BAM input (upstream: the samplesheet input_file column<br>carrying .bam files, used only when --skip_alignment; the port takes a<br>comma-separated list of bam paths, one per barcode in samples_list<br>order, linked by the bam_rename rule)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_alignment = value" aria-label="Copy skip_alignment = false to clipboard" data-copy="skip_alignment = false">skip_alignment</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Alignment<br><span class="ox-param-usedby">used by <code>18</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_bigbed = value" aria-label="Copy skip_bigbed = false to clipboard" data-copy="skip_bigbed = false">skip_bigbed</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Visualisation (upstream defaults: bigwig/bigbed ON; bigbed is<br>protocol-gated upstream to cDNA/directRNA and so never runs on the<br>default DNA path)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_bigwig = value" aria-label="Copy skip_bigwig = false to clipboard" data-copy="skip_bigwig = false">skip_bigwig</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Visualisation (upstream defaults: bigwig/bigbed ON; bigbed is<br>protocol-gated upstream to cDNA/directRNA and so never runs on the<br>default DNA path)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_demultiplexing = value" aria-label="Copy skip_demultiplexing = false to clipboard" data-copy="skip_demultiplexing = false">skip_demultiplexing</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Demultiplexing (upstream defaults)<br>RBK001 matches the shipped barcoded fixture (qcat Auto-detection needs<br>at least two distinct barcodes to guess the kit; the explicit kit makes<br>the test path deterministic).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_differential_analysis = value" aria-label="Copy skip_differential_analysis = false to clipboard" data-copy="skip_differential_analysis = false">skip_differential_analysis</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Quantification and differential analysis (upstream defaults: on, but<br>gated upstream to protocol cDNA/directRNA — never on the DNA path)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_fastqc = value" aria-label="Copy skip_fastqc = false to clipboard" data-copy="skip_fastqc = false">skip_fastqc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- QC (upstream defaults: all QC on)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_m6anet = value" aria-label="Copy skip_m6anet = false to clipboard" data-copy="skip_m6anet = false">skip_m6anet</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- RNA modification analysis (upstream default: on, gated to protocol<br>directRNA; the fast5 dir comes from the upstream samplesheet<br>nanopolish_fast5 column — the port takes one dir for all samples)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_modification_analysis = value" aria-label="Copy skip_modification_analysis = false to clipboard" data-copy="skip_modification_analysis = false">skip_modification_analysis</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- RNA modification analysis (upstream default: on, gated to protocol<br>directRNA; the fast5 dir comes from the upstream samplesheet<br>nanopolish_fast5 column — the port takes one dir for all samples)<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_multiqc = value" aria-label="Copy skip_multiqc = false to clipboard" data-copy="skip_multiqc = false">skip_multiqc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- QC (upstream defaults: all QC on)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_nanoplot = value" aria-label="Copy skip_nanoplot = false to clipboard" data-copy="skip_nanoplot = false">skip_nanoplot</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- QC (upstream defaults: all QC on)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_qc = value" aria-label="Copy skip_qc = false to clipboard" data-copy="skip_qc = false">skip_qc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- QC (upstream defaults: all QC on)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_quantification = value" aria-label="Copy skip_quantification = false to clipboard" data-copy="skip_quantification = false">skip_quantification</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Quantification and differential analysis (upstream defaults: on, but<br>gated upstream to protocol cDNA/directRNA — never on the DNA path)<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_sv = value" aria-label="Copy skip_sv = false to clipboard" data-copy="skip_sv = false">skip_sv</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Variant calling (upstream default: off; also gated upstream on<br>protocol == DNA). The three short-variant callers are mutually<br>exclusive on variant_caller; structural callers on<br>structural_variant_caller (upstream defaults: medaka / sniffles).<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_vc = value" aria-label="Copy skip_vc = false to clipboard" data-copy="skip_vc = false">skip_vc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Variant calling (upstream default: off; also gated upstream on<br>protocol == DNA). The three short-variant callers are mutually<br>exclusive on variant_caller; structural callers on<br>structural_variant_caller (upstream defaults: medaka / sniffles).<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_xpore = value" aria-label="Copy skip_xpore = false to clipboard" data-copy="skip_xpore = false">skip_xpore</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- RNA modification analysis (upstream default: on, gated to protocol<br>directRNA; the fast5 dir comes from the upstream samplesheet<br>nanopolish_fast5 column — the port takes one dir for all samples)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy split_mnps = value" aria-label="Copy split_mnps = false to clipboard" data-copy="split_mnps = false">split_mnps</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Variant calling (upstream default: off; also gated upstream on<br>protocol == DNA). The three short-variant callers are mutually<br>exclusive on variant_caller; structural callers on<br>structural_variant_caller (upstream defaults: medaka / sniffles).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy stranded = value" aria-label="Copy stranded = false to clipboard" data-copy="stranded = false">stranded</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">-- Alignment<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy structural_variant_caller = value" aria-label="Copy structural_variant_caller = sniffles to clipboard" data-copy="structural_variant_caller = sniffles">structural_variant_caller</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>sniffles</code></td>
<td class="ox-p-desc">-- Variant calling (upstream default: off; also gated upstream on<br>protocol == DNA). The three short-variant callers are mutually<br>exclusive on variant_caller; structural callers on<br>structural_variant_caller (upstream defaults: medaka / sniffles).<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy variant_caller = value" aria-label="Copy variant_caller = medaka to clipboard" data-copy="variant_caller = medaka">variant_caller</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>medaka</code></td>
<td class="ox-p-desc">-- Variant calling (upstream default: off; also gated upstream on<br>protocol == DNA). The three short-variant callers are mutually<br>exclusive on variant_caller; structural callers on<br>structural_variant_caller (upstream defaults: medaka / sniffles).<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view">
<summary>Exact rule DAG (multi-route truth — operational view)</summary>
<div class="ox-dag-card ox-dag-card--wide">
<a href="/assets/dag/oxo-flow-nanoseq-rules.svg?v=69ce2dc6aa" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-nanoseq-rules.svg?v=69ce2dc6aa" alt="oxo-flow-nanoseq rule-level detail" loading="lazy"></a>
</div>
</details>
<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card ox-dag-card--wide" markdown="1">

<a href="/assets/dag/oxo-flow-nanoseq.svg?v=ebe9009154" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-nanoseq.svg?v=ebe9009154" alt="oxo-flow-nanoseq pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-nanoseq — A nanopore long-read pipeline: samplesheet check, qcat barcode demultiplexing, NanoPlot + FastQC QC, minimap2 (or graphmap2) alignment, samtools view/sort/index, samtools stats/flagstat/idxstats, BigWig/BigBed tracks, NanoLyse contamination filtering, medaka/DeepVariant/PEPPER-Margin-DeepVariant short variant calling, Sniffles/cuteSV structural variant calling, bambu/StringTie2+featureCounts quantification with DESeq2/DEXSeq differential analysis, Nanopolish+xPore/m6anet RNA modification analysis, JAFFA RNA fusion detection (cDNA/directRNA; reference bundle auto-downloaded from figshare or supplied via config.jaffal_ref_dir as a directory or tar.gz), pre-aligned-BAM input, and a MultiQC report.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- samplesheet_check
- fastq_stage
- qcat
- nanoplot
- fastqc
- get_chrom_sizes
- samtools_faidx
- gtf2bed
- minimap2_index
- minimap2_align
- samtools_view
- samtools_sort
- samtools_index
- samtools_stats
- samtools_idxstats
- samtools_flagstat
- bedtools_genomecov
- ucsc_bedgraphtobigwig
- dumpsoftwareversions
- multiqc
- nanolyse
- graphmap2_index
- graphmap2_align
- samtools_sort_index
- bam_rename
- bedtools_bamtobed
- ucsc_bed12tobigbed
- medaka_variant
- medaka_bgzip_vcf
- medaka_tabix_vcf
- deepvariant
- deepvariant_tabix_vcf
- deepvariant_tabix_gvcf
- pepper_margin_deepvariant
- sniffles
- sniffles_sort_vcf
- sniffles_tabix_vcf
- cutesv
- cutesv_sort_vcf
- cutesv_tabix_vcf
- bambu
- stringtie2
- stringtie_merge
- subread_featurecounts
- deseq2
- deseq2_featurecounts
- dexseq
- dexseq_featurecounts
- nanopolish_index_eventalign
- xpore_dataprep
- xpore_diffmod
- m6anet_dataprep
- m6anet_inference
- get_jaffal_ref
- jaffal_ref

**Excluded**

- none

**Not applicable** (upstream-absent features, boilerplate, dead code, deliberate non-goals — see the excluded-key taxonomy in [Traitome/oxo-flow#267](https://github.com/Traitome/oxo-flow/issues/267))

- note: committee scope mentions Dorado demultiplex + pycoQC QC; nanoseq 3.1.0 actually uses qcat + NanoPlot/FastQC — port follows the real source

## Live-test profile

The live bench runs the default protocol=DNA path on the shipped 60-read barcoded fixture with fixture-profile overrides. The fusion branch (JAFFAL, cDNA/directRNA only) is gated off on the DNA path and not live-covered; the upstream-faithful qcat Auto + EPI2ME path is not exercised by the barcode-only fixture (no nanopore adapter). Earlier live evidence covered call_variants (medaka), SV callers and NanoLyse; cDNA/directRNA quantification is tool-execution verified only because the fixture reads lie off the annotated region.

**Profile overrides**

- --arg barcode_kit=RBK001
- --arg qcat_simple=true
- --arg skip_fusion_analysis=true

**Not exercised by the live run**

- fusion branch (JAFFAL; cDNA/directRNA path)
- upstream-faithful qcat Auto + EPI2ME adapter path
- cDNA/directRNA quantification (bambu/stringtie2) full pass; tool-execution verified only

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-nanoseq/blob/ad6029c806aedad5f01aec3dedd06396b54d338a/README.md#test).

## Fidelity

Port scope: the **default-parameters main execution path** (`protocol = DNA`, demultiplexing on, minimap2 aligner, all QC/bigwig/reporting on) plus **every gated branch** of the upstream workflow, ported as `when`-gated rules and all off by default (matching upstream). Commands mirror the upstream modules byte-for-byte under each branch's parameters; upstream Groovy `params.*` conditionals are reproduced as bash conditionals over the same config keys.

### Default path (DNA, minimap2, demultiplexing on)

| Upstream process/rule | oxo-flow rule | Tool (version) | Notes |
|---|---|---|---|
| SAMPLESHEET_CHECK | `samplesheet_check` | python 3.8.3 | identical command (`check_samplesheet.py`, `not_changed` path arg) |
| QCAT | `qcat` | qcat 1.1.0 | identical command (`-f`, `-b`, `--kit`, `--min-score`, zcat preamble, gzip); runs once on `input_path`. Declared outputs are the ported barcode set `barcode01/02` (upstream emits `fastq/*.fastq.gz` dynamically) |
| NANOPLOT | `nanoplot` | NanoPlot 1.41.0 | identical command (`-t N --fastq`); upstream publishes all samples' fixed-named `NanoPlot-report.html` into one dir (silently clobbering) — the port isolates each sample in `nanoplot/<barcode>/` |
| FASTQC | `fastqc` | fastqc 0.11.9 | identical command incl. the symlink-rename preamble; per-sample `<barcode>_fastqc.{html,zip}` |
| GET_CHROM_SIZES | `get_chrom_sizes` | samtools 1.13 | identical (`samtools faidx` + `cut -f 1,2`); upstream conda pin says samtools=1.10, container is 1.13 — port pins the container tag |
| SAMTOOLS_FAIDX | `samtools_faidx` | samtools 1.16.1 | identical (`samtools faidx`); runs on a local copy of the reference like the upstream workdir staging |
| GTF2BED | `gtf2bed` | perl 5.26.2 | identical (`gtf2bed <gtf> > <name>.bed`); **off on the default path** — upstream only runs it when the samplesheet carries a gtf column (`when = config.gtf != ""`) |
| MINIMAP2_INDEX | `minimap2_index` | minimap2 2.17 | identical flags for default params (`-ax map-ont -t 12 -d <fasta>.mmi`); protocol/stranded/junction conditionals preserved |
| MINIMAP2_ALIGN | `minimap2_align` | minimap2 2.17 | identical flags + `> <sample>.sam`; `--MD` conditional preserved (off by default) |
| SAMTOOLS_VIEW_BAM | `samtools_view` | samtools 1.15.1 | identical (`view -b -h -O BAM -@ N -o`) |
| SAMTOOLS_SORT | `samtools_sort` | samtools 1.16.1 | identical minus `-m 512M` capped per-thread sort buffer (added to prevent OOM on large BAMs) |
| SAMTOOLS_INDEX | `samtools_index` | samtools 1.16.1 | identical (`index -@ N-1`) |
| SAMTOOLS_STATS | `samtools_stats` | samtools 1.16.1 | identical (`stats --threads N --reference <fasta>`) |
| SAMTOOLS_IDXSTATS | `samtools_idxstats` | samtools 1.16.1 | identical (`idxstats --threads N-1`) |
| SAMTOOLS_FLAGSTAT | `samtools_flagstat` | samtools 1.16.1 | identical (`flagstat --threads N`) |
| BEDTOOLS_GENOMECOV | `bedtools_genomecov` | bedtools 2.29.2 | identical (`genomecov -split -ibam -bg \| bedtools sort`; upstream hardcodes `-split`) |
| UCSC_BEDGRAPHTOBIGWIG | `ucsc_bedgraphtobigwig` | ucsc-bedgraphtobigwig 377 | identical (`bedGraphToBigWig <bedgraph> <sizes>`) |
| CUSTOM_DUMPSOFTWAREVERSIONS | `dumpsoftwareversions` | python (multiqc 1.13 image) | upstream merges per-process `versions.yml` collected at run time; the port pins the same versions statically in `assets/versions.yml` (values = container tags) and runs the upstream merge script verbatim |
| MULTIQC | `multiqc` | multiqc 1.11 | identical (`multiqc -f .` on a dir with config + report inputs); `--title`/`--config` conditionals preserved; output at `results/multiqc/minimap2/` matching the upstream publishDir path |

Deviation (identity model, see also `main.oxoflow` header): upstream
demultiplexes the raw fastq into **barcode-named** files and then joins them
onto samplesheet rows by barcode, so downstream artifacts are named
`<group>_R<replicate>.bam` etc. oxo-flow has no channel join, so the port
keys all per-sample rules by the barcode itself — outputs are named
`barcode01.sam`, `barcode01.bam`, `barcode01.bigWig`, ... while keeping every
command and intermediate filename upstream-identical. The samplesheet
fixture maps barcodes `01`/`02` exactly like the upstream test data.

### Gated branches (all off by default, matching upstream defaults)

| Upstream process/rule | oxo-flow rule | Tool (version) | Gate / notes |
|---|---|---|---|
| NANOLYSE | `nanolyse` | NanoLyse 1.2.0 | `run_nanolyse`; reference = checked-in `test/fixtures/refs/lambda.fasta.gz` (upstream downloads it via GET_NANOLYSE_FASTA) |
| GRAPHMAP2_INDEX | `graphmap2_index` | graphmap 0.6.3 | `aligner == "graphmap2"`; `-x rnaseq`/`--gtf` conditionals preserved (non-DNA protocols) |
| GRAPHMAP2_ALIGN | `graphmap2_align` | graphmap 0.6.3 | same gate; `--extcigar` |
| SAMTOOLS_SORT_INDEX | `samtools_sort_index` | samtools 1.16.1 | `call_variants` — combined sort+index instead of the separate rules in the VC branch |
| MEDAKA_VARIANT | `medaka_variant` | medaka 1.4.4 | `call_variants && protocol == DNA && !skip_vc && variant_caller == "medaka"`; `-d -f -i -o -t` + `split_mnps`/`phase_vcf` flags |
| TABIX_BGZIP / TABIX_TABIX (as MEDAKA_BGZIP_VCF / MEDAKA_TABIX_VCF) | `medaka_bgzip_vcf` / `medaka_tabix_vcf` | tabix 1.11 | same gate |
| DEEPVARIANT | `deepvariant` | google/deepvariant 1.4.0 | `variant_caller == "deepvariant"`; docker-only upstream; `--model_type WGS --num_shards=N` |
| DEEPVARIANT_TABIX_VCF / DEEPVARIANT_TABIX_GVCF | `deepvariant_tabix_vcf` / `deepvariant_tabix_gvcf` | tabix 1.11 | same gate |
| PEPPER_MARGIN_DEEPVARIANT | `pepper_margin_deepvariant` | kishwars/pepper_deepvariant r0.8 | `variant_caller == "pepper_margin_deepvariant"`; `-g` honored via `deepvariant_gpu` (CPU image pinned, see Deviations) |
| SNIFFLES | `sniffles` | sniffles 1.0.12 | `call_variants && protocol == DNA && !skip_sv && structural_variant_caller == "sniffles"`; `-m -v -t` |
| BCFTOOLS_SORT / TABIX_TABIX (as SNIFFLES_SORT_VCF / SNIFFLES_TABIX_VCF) | `sniffles_sort_vcf` / `sniffles_tabix_vcf` | bcftools 1.16 / tabix 1.11 | same gate |
| CUTESV | `cutesv` | cutesv 1.0.12 | `structural_variant_caller == "cutesv"`; `cuteSV bam fasta vcf . --threads --sample --genotype` |
| BCFTOOLS_SORT / TABIX_TABIX (as CUTESV_SORT_VCF / CUTESV_TABIX_VCF) | `cutesv_sort_vcf` / `cutesv_tabix_vcf` | bcftools 1.16 / tabix 1.11 | same gate |
| BEDTOOLS_BAMBED | `bedtools_bamtobed` | bedtools 2.29.2 | `!skip_bigbed && protocol cDNA/directRNA` (upstream module `when` — never on the DNA path) |
| UCSC_BED12TOBIGBED | `ucsc_bed12tobigbed` | ucsc-bedtobigbed 377 | same gate |
| BAMBU | `bambu` | bioconductor-bambu 3.0.8 | `protocol != DNA && !skip_quantification && quantification_method == "bambu"`; gathers all sample BAMs via expand_inputs; upstream `bin/run_bambu.r` verbatim |
| STRINGTIE2 | `stringtie2` | stringtie 2.1.4 | `quantification_method == "stringtie2"`; `-L -G <gtf> -o <s>.stringtie.gtf` |
| STRINGTIE_MERGE | `stringtie_merge` | stringtie 2.2.1 | same gate; gathers per-sample assemblies, `-G` reference GTF conditional preserved |
| SUBREAD_FEATURECOUNTS | `subread_featurecounts` | subread 2.0.1 | same gate; gene counts + transcript counts, `-L -O --primary --fraction` |
| DESEQ2 | `deseq2` (bambu counts) / `deseq2_featurecounts` (featureCounts counts) | mulled-v2-8849acf3… (bioconductor-deseq2) | `!skip_differential_analysis`; mutually exclusive on `quantification_method`; upstream `bin/run_deseq2.r` verbatim; results under `results/bambu/deseq2/` (upstream publishDir quirk kept) |
| DEXSEQ | `dexseq` (bambu counts) / `dexseq_featurecounts` (featureCounts counts) | docker.io/yuukiiwa/nanoseq:dexseq | same gates; upstream `bin/run_dexseq.r` verbatim |
| NANOPOLISH_INDEX_EVENTALIGN | `nanopolish_index_eventalign` | nanopolish 0.13.2 | `protocol == directRNA && !skip_modification_analysis && nanopolish_fast5 != ""`; `nanopolish index -d <fast5>` + `eventalign --scale-events --signal-index` |
| XPORE_DATAPREP | `xpore_dataprep` | xpore 2.1 | `!skip_xpore` (same branch gate); `--genome --gtf_or_gff --transcript_fasta` |
| XPORE_DIFFMOD | `xpore_diffmod` | xpore 2.1 | same gate; upstream `bin/create_yml.py` verbatim |
| M6ANET_DATAPREP | `m6anet_dataprep` | docker.io/yuukiiwa/m6anet:1.0 | `!skip_m6anet` (same branch gate) |
| M6ANET_INFERENCE | `m6anet_inference` | docker.io/yuukiiwa/m6anet:1.0 | same gate; `--batch_size 512 --num_iterations 5 --device cpu` |
| BAM_RENAME | `bam_rename` | sed 4.7.0 (shell-only container) | `skip_alignment && sample_bams != ""`; comma-separated `sample_bams` split via expand_inputs and linked to the barcode names, `[ ! -f ] && ln -s` like upstream |

Not ported (remainder):

| Upstream step | Reason |
|---|---|
| JAFFAL / GET_JAFFAL_REF / UNTAR (RNA fusion, `protocol` cDNA/directRNA) | not portable: the JAFFA reference bundle (`https://ndownloader.figshare.com/files/28168755`) redirects to a signed S3 URL that returns **HTTP 403** (verified 2026-08), is multi-GB, and embeds the `JAFFA_stages.groovy` script the module executes via `bpipe run` — the process cannot run without the bundle |
| GET_TEST_DATA / GET_NANOLYSE_FASTA (upstream download processes) | GET_TEST_DATA is nf-core `-profile test` infrastructure (clones `nf-core/test-datasets`); GET_NANOLYSE_FASTA fetches the lambda genome whenever `run_nanolyse=true` without `--nanolyse_fasta` (any profile). Both are replaced by checked-in fixtures — the nanolyse reference ships as `test/fixtures/refs/lambda.fasta.gz` |
| `-profile test*` configs, cluster/container profiles, Tower reporting, completion email | nf-core infrastructure, out of port scope |

Deviations (see README): (1) NanoLyse cannot reassign the reads channel — filtered reads land in `results/nanolyse/`, the downstream chain keeps the demultiplexed reads; (2) graphmap2 outputs publish under `results/minimap2/` so the shared downstream chain needs no duplicate rules; (3) `bam_suffix` lets the quantification/modification rules target either naming scheme (alignment vs `skip_alignment`); (4) DESEQ2/DEXSEQ come as two rules per tool with the same output path, mutually exclusive on `quantification_method`; (5) `nanopolish_fast5` takes one directory, guarded by a `!= ""` gate; (6) pepper pins the CPU image (swap + `deepvariant_gpu = true` for GPU); (7) `-m 512M` caps the samtools sort buffer; (8) `assets/versions.yml` pins the default-path tool versions statically; (9) MultiQC cannot aggregate featureCounts `.summary` files (excluded from the report); (10) the samplesheet `is_transcripts` column is not ported (barcode-identity model; non-DNA default applies).

Live verification (tx-ubuntu, oxo-flow 0.15.0): default path, call_variants (medaka), structural_variant_caller (sniffles/cutesv) and the nanolyse branch PASS; cDNA/directRNA quantification tool-execution verified (mini-fixture reads lie off the annotated region — documented).

<details class="ox-evidence" markdown="1"><summary>Verification evidence</summary>

default DNA path + gated branches: NanoLyse, graphmap2, variant calling (medaka/deepvariant/pepper + sniffles/cutesv), BigBed, bambu/stringtie2 quantification + deseq2/dexseq, nanopolish/xpore/m6anet RNA modifications, pre-aligned BAM input. Live-verified on tx-ubuntu: default/call_variants/svcallers/nanolyse PASS; cDNA/directRNA quantification tool-execution verified (mini-fixture reads lie off the annotated region — documented).

</details>

## Links

- Repository: [oxo-flow-nanoseq](https://github.com/oxo-flow-community/oxo-flow-nanoseq)
- Upstream: [nf-core/nanoseq](https://github.com/nf-core/nanoseq) @ `3.1.0`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-08-15 — this entry may lag behind upstream releases. See the repository's NOTICE for full attribution.
