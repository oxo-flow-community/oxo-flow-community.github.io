---
title: "Bisulfite methylation analysis: alignment, methylation calls and QC"
description: "Bisulfite methylation analysis: alignment, methylation calls and QC — a nextflow workflow in genomics, 139 rules, 26 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-methylseq</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>Bisulfite methylation analysis: alignment, methylation calls and QC</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-methylseq">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span><span class=ox-tag-sep></span><span class="ox-tag">bisulfite-seq</span><span class="ox-tag">wgbs</span><span class="ox-tag">dna-methylation</span><span class="ox-tag">bismark</span><span class="ox-tag">bwameth</span><span class="ox-tag">bwamem</span><span class="ox-tag ox-more-item">taps</span><span class="ox-tag ox-more-item">nf-core</span><span class="ox-tag ox-more-item">bwa-mem3</span><span class="ox-tag ox-more-item">rastair2</span><span class="ox-tag ox-more-item">illumina-5base</span><span class="ox-tag ox-more-item">umi</span><span class="ox-tag ox-more-item">fgumi</span><span class="ox-tag ox-more-item">methylsieve</span><span class="ox-tag ox-more-item">riker</span><span class="ox-tag ox-more-item">methurator</span><span class="ox-tag ox-more-item">targeted-sequencing</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+11</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-methylseq" data-fleet-mode="full"></div>
<p class="ox-desc">Run end-to-end bisulfite/TAPS methylation analysis (WGBS, RRBS-compatible, EM-seq, Illumina 5-Base and TAPS) of paired-end reads (default) and single-end reads (upstream single_end samplesheet column, via the engine metadata binding). Phase 3 completes the nf-core/methylseq 5.0.0 surface: riker 0.5.0 alignment/quality/insert-size/WGS/GC-bias/hybcap metrics, methurator 2.2.0 saturation estimates, methylsieve 0.3.0 whole-BAM and per-panel/control-contig conversion/M-bias metrics, the general methylation summary with --control_contigs/--control_fasta/--control_reads spike-in controls, UMI-aware duplicate marking with fgumi 0.9.0 (extract/fastq/runall/zipper/dedup/sort) or deduplicate_bismark --barcode, and multi-panel targeted sequencing through an explicit target_panels_manifest with per-panel filters, CollectHsMetrics and methylation summaries. Phase 2 remains: the bwa-mem3 0.18.0 aligner (dupblaster 0.3.1 + mako 0.1.8 or Picard dedup), Bismark 5-Base/TAPS mode, rastair 2.2.0 behind its non-commercial license gate, explicit --trim_OT/--trim_OB trims, and the 5.0.0 targeted CpG-boundary filters. Phase 1 remains: the default Bismark path with combined CT+GA index, Trim Galore 2.7.0 raw+trimmed FastQC, 5.0.0 R2 ignore defaults, split methylation calls, samtools/htslib 1.25, Picard 3.5.0/3.4.0, MultiQC 1.35 and the 5.0.0 output naming. --unmapped FASTQ publication, the rastair 0.8 single-end warning and the skip_deduplication/rrbs canonical staging gap are fixed. Independent-review hardening: UMI reads feed the aligners when trimming is skipped, the bwa-mem UMI BAM stays in input order for fgumi zipper, UMI + skip_deduplication stages the canonical BAM, riker tolerates absent optional hybcap tables, per-panel MethylDackel files keep their CHG/CHH context names, per-sample rules use isolated temp scratch directories outside the shared repo root, control FASTA validation is ported, and the panel-label/MultiQC/config edge cases are fixed. Live-audit hardening (2026-12-19): config_guard rejects panel/control labels colliding under the canonical MultiQC normalisation; unmapped staging/publication clears per-sample stale files and fails on incomplete pairs/move errors; every declared directory output is cleared before publishing; methylation_summary selects PE/SE/route explicitly and fails closed on missing/copy-failed calls and controls; Bismark extractor empty-context placeholders are created only for contexts the extractor log reports empty (valid gzip, verified, counted); declared symlink outputs were verified accepted by oxo-flow v0.36.1; masked shell failures (|| true, pipefail-less pipelines, redirected-failure files, bwameth_index/bwameth_align/dupblaster/riker/MethyDackel/Trim Galore skip_fastqc+with_umi) are fixed without dropping any branch. The upstream mouse test_taps dataset and the riker PDF/RNA/BigWig extras remain excluded, as does the upstream methurator error-ignore policy (see excluded); they are not silently implied. G4 audit hardening (2026-12-20): direct upstream pin sources live in envs/upstream/*.yaml and rules use exact linux-64 conda closure lockfiles (envs/*.lock.yml, each requiring exact equality to the committed conda-solve manifest envs/closure-manifest.json with source sha256; test/check_env_locks.py also offers exact live --solve); all shell config values pass through engine single-quoted [rules.envvars] exports, path configs reject shell metacharacters (spaces allowed), MultiQC titles are literal argv tokens, bare {input} splitting is removed in favor of quoted arrays, path-list variables are arrays, and cat_fastq filters to exact engine input-group membership so prefix-colliding sample names cannot mix lanes; bwa-mem3 index memory is derived from FASTA size with an opt-in 192G high-memory rule; methylsieve requires mbias.tsv; FastQC derives its memory flag; and the rastair2 targeted-summary gate matches the rastair caller route.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-methylseq" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-methylseq</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-methylseq" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">139</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 12 CPUs / 72 GB per rule (genome preparation, index builds, trimgalore, aligners, deduplicate, extractor)">up to 12 CPUs / 72 GB per rule (genome preparation, index bui…</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">genomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/nf-core/methylseq">nf-core/methylseq</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>5.0.0</code></span></div>
<div class="ox-kv"><span class="k">Last verified</span><span class="v">2026-12-14</span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2285.1"><code>10.48546/workflowhub.workflow.2285.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="bcftools">bcftools</span><span class="tchip" title="bedtools">bedtools</span><span class="tchip ox-more-item" title="bismark">bismark</span><span class="tchip ox-more-item" title="bismark_genomeprep">bismark_genomeprep</span><span class="tchip ox-more-item" title="bwa">bwa</span><span class="tchip ox-more-item" title="bwa-mem3">bwa-mem3</span><span class="tchip ox-more-item" title="bwameth">bwameth</span><span class="tchip ox-more-item" title="coreutils">coreutils</span><span class="tchip ox-more-item" title="dupblaster">dupblaster</span><span class="tchip ox-more-item" title="fastqc">fastqc</span><span class="tchip ox-more-item" title="fg-mako">fg-mako</span><span class="tchip ox-more-item" title="fgumi">fgumi</span><span class="tchip ox-more-item" title="gawk">gawk</span><span class="tchip ox-more-item" title="methurator">methurator</span><span class="tchip ox-more-item" title="methyldackel">methyldackel</span><span class="tchip ox-more-item" title="methylsieve">methylsieve</span><span class="tchip ox-more-item" title="multiqc">multiqc</span><span class="tchip ox-more-item" title="picard">picard</span><span class="tchip ox-more-item" title="preseq">preseq</span><span class="tchip ox-more-item" title="qualimap">qualimap</span><span class="tchip ox-more-item" title="rastair">rastair</span><span class="tchip ox-more-item" title="rastair2">rastair2</span><span class="tchip ox-more-item" title="riker">riker</span><span class="tchip ox-more-item" title="samtools">samtools</span><span class="tchip ox-more-item" title="samtools_faidx">samtools_faidx</span><span class="tchip ox-more-item" title="trimgalore">trimgalore</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+24</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-methylseq</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>Bisulfite-seq methylation pipeline</strong>: given a reference genome and raw reads, it aligns with Bismark, bwameth, or BWA-MEM, extracts per-context methylation calls, and reports conversion rates, targeted-region coverage, and a MultiQC summary.</p>
<p><strong>1. Reference and read prep</strong> — <code>bismark_genomepreparation</code> builds the Bismark bisulfite index (or <code>bismark_untar</code> unpacks a prebuilt one); <code>bwameth_index</code> and <code>bwa_index</code> build alternative indexes, <code>samtools_faidx</code> indexes the reference; <code>cat_fastq_r1</code> and <code>cat_fastq_r2</code> concatenate multi-pair fastqs, then <code>fastqc</code>/<code>fastqc_se</code> and <code>trimgalore</code>/<code>trimgalore_se</code> QC and trim.</p>
<p><strong>2. Alignment (parallel routes)</strong> — trimmed reads feed <code>bismark_align</code> (paired-end), <code>bismark_align_se</code>, <code>bwameth_align</code>, or <code>bwa_mem</code>, depending on the aligner and sample configuration.</p>
<p><strong>3. Deduplication</strong> — the Bismark routes deduplicate with <code>bismark_deduplicate</code>/<code>bismark_deduplicate_se</code> and sort and index (<code>samtools_sort</code> → <code>samtools_index</code>). The other branches sort with <code>samtools_sort_alignment</code> (feeding <code>samtools_index_alignment</code>, <code>samtools_flagstat</code>, <code>samtools_stats</code>, <code>samtools_idxstats</code>) and deduplicate with Picard: <code>picard_markduplicates</code> → <code>samtools_index_deduplicated</code>, or <code>picard_addorreplacereadgroups</code> → <code>picard_markduplicates_bwamem</code> → <code>samtools_index_deduplicated_bwamem</code>.</p>
<p><strong>4. Methylation extraction</strong> — <code>bismark_methylationextractor</code>/<code>bismark_methylationextractor_se</code> emit per-context calls and bedGraphs feeding <code>bismark_coverage2cytosine</code> and <code>bedtools_intersect</code>. The deduplicated bwameth alignment is extracted with MethylDackel (<code>methyldackel_extract</code>, <code>methyldackel_extract_allcontexts</code>, <code>methyldackel_extract_methylkit</code>, <code>methyldackel_mbias</code>) and filtered by <code>bedtools_intersect_bwameth</code>, <code>bedtools_intersect_bwameth_chg</code>, and <code>bedtools_intersect_bwameth_chh</code>; the rastair TAPS route chains <code>rastair_mbias_bwameth</code> or <code>rastair_mbias_bwamem</code> → <code>rastair_mbiasparser</code> → <code>rastair_call_bwameth</code>/<code>rastair_call_bwamem</code> → <code>rastair_methylkit</code>.</p>
<p><strong>5. Quality and reporting</strong> — <code>bismark_report</code>/<code>bismark_report_se</code> build per-sample reports and <code>bismark_summary</code> the project summary; <code>qualimap_bamqc</code> and <code>preseq_lcextrap</code> assess Bismark BAMs (<code>qualimap_bamqc_alt</code>/<code>preseq_lcextrap_alt</code> serve the other branches); <code>picard_createsequencedictionary</code> → <code>picard_bedtointervallist</code> feeds <code>picard_collecthsmetrics</code>/<code>picard_collecthsmetrics_alt</code>; finally <code>multiqc_versions</code>, FastQC/TrimGalore results, and branch reports converge into <code>multiqc</code>, <code>multiqc_bwameth</code>, or <code>multiqc_bwamem</code>.</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-methylseq+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-methylseq
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-methylseq` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-methylseq@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-methylseq` clones the repo into `./oxo-flow-methylseq`, then `oxo-flow dry-run oxo-flow-methylseq/main.oxoflow` previews it. If `./oxo-flow-methylseq` already exists, reuse it and run only the dry-run command.


Needs reference genome and reads — see Requirements.

## Installation

**Engine.** oxo-flow >= 0.35.0 (CI pins v0.36.1 with the versioned Linux asset and SHA-256; the 2026-12-19 live audit verified symlink-output acceptance and the test suite against v0.36.1; 0.17.0-era engines resolve the metadata binding but are not verified for this release)

**Toolchain.** conda envs — pinned versions (conda-forge/bioconda): bismark 3.6.0 (with bwa-mem3 0.18.0 for 5-Base/TAPS, gzip 1.13 for extractor gzip validation/placeholders), trim-galore 2.7.0, samtools/htslib 1.25 (BWA-MEM env keeps the upstream module's 1.22.1), picard 3.5.0 (MarkDuplicates/AddOrReplaceReadGroups) and picard 3.4.0 (targeted-sequencing rules), multiqc 1.35, bwameth 0.2.10, bwa 0.7.19, bwa-mem3 0.18.0, dupblaster 0.3.1, fg-mako 0.1.8, rastair 0.8.2, rastair 2.2.0 (htslib 1.24, r-base 4.4.3), bcftools 1.25, gawk 5.3.1, bedtools 2.31.1, riker 0.5.0, methurator 2.2.0, methylsieve 0.3.0, fgumi 0.9.0 (a separate bwa-mem3/fgumi/coreutils/findutils env for fgumi runall)

**Requirements.**

- reference genome FASTA (a .gz FASTA is decompressed automatically before indexing) — the Bismark bowtie2 index is built automatically on first run; a prebuilt index archive (--bismark_index) is also supported
- paired-end raw reads: <dir>/<sample>_R1.fastq.gz and <dir>/<sample>_R2.fastq.gz (samples with >1 pair: <dir>/<sample>_<unit>_R{1,2}.fastq.gz per unit — concatenated by cat_fastq); single-end samples: <dir>/<sample>_R1.fastq.gz only, listed as SE in metadata/samples.tsv with config.single_end_mode = true
- compute: up to 12 CPUs / 72 GB RAM per rule by default (bismark_genomepreparation, trimgalore, bismark_align, bismark_deduplicate, bismark_methylationextractor, bwameth_index, bwameth_align, bwa_mem, bwamem3_index); the opt-in bwamem3_index_high_memory rule requests 192 GB for human/mouse-scale bwa-mem3 indices
- conda or mamba to create the pinned per-rule environments
- UMI options: inline UMIs via --umi_read_structure (one structure per FASTQ, two for paired-end) or UMIs in the last colon-separated read-name field; fgumi handles the bwa routes, deduplicate_bismark --barcode the Bismark routes
- multi-panel targeted sequencing: a target_panels_manifest TSV (panel<TAB>bed header; panel,bed also accepted) with panel names restricted to [A-Za-z0-9._-] and unique after normalisation (lower case, non-alphanumeric -> '_', so A-B / A_B / A.B / PanelA / panela collide and are rejected) and existing non-empty BEDs; it replaces a comma-separated --target_regions_file list
- spike-in controls: --control_contigs names must be in the reference FASTA; --control_fasta is a separate (optionally gzipped) FASTA aligned with the first --control_reads reads per sample on the plain Bismark routes only
- disk: space in config.out_dir (default results/) for aligned BAMs, methylation calls and reports
- bwa-mem3 `--meth` indexing is memory-hungry (upstream sizes at ~560 MB per 10 Mb of FASTA): the port computes the required `--max-memory` budget from the staged FASTA, defaults to a 72G task (references up to ~1.3 Gb), and fails fast with an actionable message above that; set `bwamem3_index_high_memory = true` for the 192G human/mouse-scale rule or supply a prebuilt --bwamem3_index archive/directory/prefix
- rastair 2 is free for non-commercial research use only; commercial use requires a license from Oxford University Innovation and the workflow fails fast unless accept_rastair2_license = true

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-methylseq
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-methylseq
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-methylseq key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy accel = value" aria-label="Copy accel = false to clipboard" data-copy="accel = false">accel</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Library presets (upstream params with the same defaults). --slamseq was<br>removed in upstream 5.0.0 (Bismark 3.x has no SLAM-seq mode); the port<br>keeps a false tombstone key (validated by config_guard) so setting it<br>fails fast. Engine 0.35 otherwise ignores undeclared keys with a warning,<br>so remove old keys rather than relying on a rejection.<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy accept_rastair2_license = value" aria-label="Copy accept_rastair2_license = false to clipboard" data-copy="accept_rastair2_license = false">accept_rastair2_license</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Accept the rastair 2 non-commercial license terms (upstream:<br>--accept_rastair2_license, default false). Required when taps_caller is<br>rastair2; config_guard fails fast otherwise.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy aligner = value" aria-label="Copy aligner = bismark to clipboard" data-copy="aligner = bismark">aligner</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>bismark</code></td>
<td class="ox-p-desc">Aligner (upstream: --aligner, default &#x27;bismark&#x27;). One of:<br>&#x27;bismark&#x27;       - bowtie2, the default main path; with taps/illumina_5base<br>this is Bismark&#x27;s 5-Base/TAPS mode (bwa-mem3 alignment)<br>&#x27;bismark_hisat&#x27; - hisat2 (needs a --known_splices GTF for splice sites)<br>&#x27;bwameth&#x27;       - bwa-meth (needs a --use_mem2 flag to use the mem2 index)<br>&#x27;bwamem&#x27;        - BWA-MEM (TAPS-optimized)<br>&#x27;bwamem3&#x27;       - bwa-mem3 0.18.0 (<code>mem --meth</code> on bisulfite/EM-seq reads,<br><code>mem --meth=taps</code> with taps or illumina_5base)<br><span class="ox-param-usedby">used by <code>122</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy all_contexts = value" aria-label="Copy all_contexts = false to clipboard" data-copy="all_contexts = false">all_contexts</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Methyldackel options (upstream params with the same defaults, active on<br>the bwameth branch when TAPS is off)<br><span class="ox-param-usedby">used by <code>10</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bamqc_regions_file = value" aria-label="Copy bamqc_regions_file =  to clipboard" data-copy="bamqc_regions_file = ">bamqc_regions_file</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">QualiMap BamQC target regions (upstream: --bamqc_regions_file, default<br>empty): a GFF or BED file passed to QualiMap as --gff for coverage stats<br>over a region list (e.g. targeted methylation sequencing); requires<br>run_qualimap.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bismark_index = value" aria-label="Copy bismark_index =  to clipboard" data-copy="bismark_index = ">bismark_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Prebuilt Bismark index archive (.tar.gz/.tar.bz2, as produced by<br>bismark_genome_preparation). Empty string (default) = build the index from<br>config.fasta (upstream default). When set, the archive is untarred into<br>refs/BismarkIndex and the build is skipped, like the upstream UNTAR module.<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bwamem3_index = value" aria-label="Copy bwamem3_index =  to clipboard" data-copy="bwamem3_index = ">bwamem3_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Prebuilt bwa-mem3 <code>--meth</code> index (upstream: --bwamem3_index, default empty).<br>Accepts a .tar.gz archive, a directory, or an index prefix whose<br>&lt;prefix&gt;.{amb,ann,pac,meth.amb,meth.ann,meth.bwt.2bit.64,meth.pac} files<br>exist. Empty = build one from config.fasta (upstream default).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cat_fastq = value" aria-label="Copy cat_fastq = true to clipboard" data-copy="cat_fastq = true">cat_fastq</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">Concatenate multi-pair fastqs (upstream: CAT_FASTQ — always active for<br>samples with &gt;1 fastq pair; upstream has no param for it). Set to false<br>only when every sample has a single pair: multi-pair samples would then<br>lack the merged reads the downstream rules consume.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy clip_r1 = value" aria-label="Copy clip_r1 = 0 to clipboard" data-copy="clip_r1 = 0">clip_r1</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Trimming options (upstream params with the same defaults)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy clip_r2 = value" aria-label="Copy clip_r2 = 0 to clipboard" data-copy="clip_r2 = 0">clip_r2</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Trimming options (upstream params with the same defaults)<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy collecthsmetrics = value" aria-label="Copy collecthsmetrics = false to clipboard" data-copy="collecthsmetrics = false">collecthsmetrics</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Collect Picard HS metrics within the targeted-sequencing branch<br>(upstream: --collecthsmetrics, default false)<br><span class="ox-param-usedby">used by <code>12</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy combined_index = value" aria-label="Copy combined_index = auto to clipboard" data-copy="combined_index = auto">combined_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>auto</code></td>
<td class="ox-p-desc">Bismark combined CT+GA index (upstream 5.0.0 --combined_index, default<br>&quot;auto&quot;): &quot;auto&quot; builds the index with --combined_genome and aligns with<br>--combined_index when the index has the combined set; &quot;true&quot; requires the<br>combined set; &quot;false&quot; builds/aligns per strand (the 4.2.0 behavior).<br>local_alignment disables the combined index, exactly like upstream.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy comprehensive = value" aria-label="Copy comprehensive = false to clipboard" data-copy="comprehensive = false">comprehensive</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Merged (--comprehensive) methylation-call files instead of the per-strand<br>split files (upstream default false; both variants are ported as separate<br>gated rules because oxo-flow validates every declared output).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy control_contigs = value" aria-label="Copy control_contigs =  to clipboard" data-copy="control_contigs = ">control_contigs</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Spike-in controls (upstream: --control_contigs / --control_fasta /<br>--control_reads). control_contigs is a comma-separated list of contigs in<br>the reference; control_fasta is a separate (optionally gzipped) FASTA whose<br>first control_reads reads per sample are aligned with Bismark on the plain<br>bismark/bismark_hisat routes only (not NOMe, not 5-Base/TAPS).<br><span class="ox-param-usedby">used by <code>11</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy control_fasta = value" aria-label="Copy control_fasta =  to clipboard" data-copy="control_fasta = ">control_fasta</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Spike-in controls (upstream: --control_contigs / --control_fasta /<br>--control_reads). control_contigs is a comma-separated list of contigs in<br>the reference; control_fasta is a separate (optionally gzipped) FASTA whose<br>first control_reads reads per sample are aligned with Bismark on the plain<br>bismark/bismark_hisat routes only (not NOMe, not 5-Base/TAPS).<br><span class="ox-param-usedby">used by <code>9</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy control_reads = value" aria-label="Copy control_reads = 2000000 to clipboard" data-copy="control_reads = 2000000">control_reads</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>2000000</code></td>
<td class="ox-p-desc">Spike-in controls (upstream: --control_contigs / --control_fasta /<br>--control_reads). control_contigs is a comma-separated list of contigs in<br>the reference; control_fasta is a separate (optionally gzipped) FASTA whose<br>first control_reads reads per sample are aligned with Bismark on the plain<br>bismark/bismark_hisat routes only (not NOMe, not 5-Base/TAPS).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cytosine_report = value" aria-label="Copy cytosine_report = false to clipboard" data-copy="cytosine_report = false">cytosine_report</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Bismark options<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy dedup_tool = value" aria-label="Copy dedup_tool =  to clipboard" data-copy="dedup_tool = ">dedup_tool</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Duplicate marking tool on the bwa-mem3 non-UMI route (upstream:<br>--dedup_tool, default empty = dupblaster with bwa-mem3 and Picard<br>otherwise). Values: &quot;&quot; (auto), &quot;dupblaster&quot; or &quot;picard&quot;. dupblaster only<br>applies to aligner = &quot;bwamem3&quot;.<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy dupblaster_sequencing_duplicates = value" aria-label="Copy dupblaster_sequencing_duplicates = false to clipboard" data-copy="dupblaster_sequencing_duplicates = false">dupblaster_sequencing_duplicates</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">dupblaster sequencing-duplicate detection (upstream:<br>--dupblaster_sequencing_duplicates, default false). Off, dupblaster only<br>marks library duplicates; on, it also detects optical/sequencing duplicates.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy em_seq = value" aria-label="Copy em_seq = false to clipboard" data-copy="em_seq = false">em_seq</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Library presets (upstream params with the same defaults). --slamseq was<br>removed in upstream 5.0.0 (Bismark 3.x has no SLAM-seq mode); the port<br>keeps a false tombstone key (validated by config_guard) so setting it<br>fails fast. Engine 0.35 otherwise ignores undeclared keys with a warning,<br>so remove old keys rather than relying on a rejection.<br><span class="ox-param-usedby">used by <code>9</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fasta = value" aria-label="Copy fasta = test/fixtures/refs/genome.fa to clipboard" data-copy="fasta = test/fixtures/refs/genome.fa">fasta</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/genome.fa</code></td>
<td class="ox-p-desc">Reference genome (upstream: --fasta). Uncompressed FASTA (a .gz FASTA is<br>decompressed automatically before indexing, like the upstream GUNZIP<br>module). The Bismark index is built from it automatically (upstream default<br>when --bismark_index is not supplied). Point this at your genome; the repo<br>default ships the tiny test fixture.<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy five_base_baseq = value" aria-label="Copy five_base_baseq = 0 to clipboard" data-copy="five_base_baseq = 0">five_base_baseq</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Minimum base quality for Bismark&#x27;s 5-Base mode (upstream:<br>--five_base_baseq, default 0 = Bismark&#x27;s own default). Only applies to<br>Bismark&#x27;s 5-Base/TAPS mode.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ignore_3prime_r1 = value" aria-label="Copy ignore_3prime_r1 = 0 to clipboard" data-copy="ignore_3prime_r1 = 0">ignore_3prime_r1</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Ignore methylation in the last n bases of the 3&#x27; end of R1 (also used for<br>single-end reads; upstream --ignore_3prime_r1, default 0).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ignore_3prime_r2 = value" aria-label="Copy ignore_3prime_r2 =  to clipboard" data-copy="ignore_3prime_r2 = ">ignore_3prime_r2</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Ignore methylation in the last n bases of the 3&#x27; end of R2 (upstream<br>--ignore_3prime_r2). Empty means auto: 0 with a trimming preset,<br>three_prime_clip_r2 or --rrbs, else 2; set a number to override, 0 disables.<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ignore_flags = value" aria-label="Copy ignore_flags = false to clipboard" data-copy="ignore_flags = false">ignore_flags</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Methyldackel options (upstream params with the same defaults, active on<br>the bwameth branch when TAPS is off)<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ignore_r1 = value" aria-label="Copy ignore_r1 = 0 to clipboard" data-copy="ignore_r1 = 0">ignore_r1</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Ignore methylation in the first n bases of the 5&#x27; end of R1 (also used for<br>single-end reads; upstream --ignore_r1, default 0).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ignore_r2 = value" aria-label="Copy ignore_r2 =  to clipboard" data-copy="ignore_r2 = ">ignore_r2</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">R2 ignore defaults are estimated like upstream 5.0.0: empty means auto<br>(0 when Trim Galore already handles that R2 end — clip_r2 /<br>three_prime_clip_r2, a trimming preset or --rrbs — else 2). Set a number to<br>override; 0 disables the flag.<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy illumina_5base = value" aria-label="Copy illumina_5base = false to clipboard" data-copy="illumina_5base = false">illumina_5base</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Illumina 5-Base library (upstream: --illumina_5base, default false). Same<br>alignment as --taps; on the bismark aligner it selects Bismark&#x27;s<br>--illumina_5base mode, on the bwa aligners the rastair route.<br><span class="ox-param-usedby">used by <code>50</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy known_splices = value" aria-label="Copy known_splices =  to clipboard" data-copy="known_splices = ">known_splices</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">bismark_hisat splice-site GTF (upstream: --known_splices, default empty).<br>When set and aligner = &#x27;bismark_hisat&#x27;, bismark is given the splice sites<br>extracted from this file (upstream uses process substitution for the same<br>data).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy length_trim = value" aria-label="Copy length_trim = 0 to clipboard" data-copy="length_trim = 0">length_trim</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Trimming options (upstream params with the same defaults)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy local_alignment = value" aria-label="Copy local_alignment = false to clipboard" data-copy="local_alignment = false">local_alignment</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Allow soft-clipping with Bismark --local (upstream --local_alignment;<br>disables the combined index and cannot be combined with relax_mismatches<br>for the bismark aligner).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy maxins = value" aria-label="Copy maxins =  to clipboard" data-copy="maxins = ">maxins</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Maximum insert size for valid paired-end alignments (upstream --maxins,<br>paired-end only; empty = no flag, Bismark default 500; em_seq forces 1000).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy merge_context = value" aria-label="Copy merge_context = false to clipboard" data-copy="merge_context = false">merge_context</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Methyldackel options (upstream params with the same defaults, active on<br>the bwameth branch when TAPS is off)<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy meth_cutoff = value" aria-label="Copy meth_cutoff =  to clipboard" data-copy="meth_cutoff = ">meth_cutoff</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Minimum read coverage (in fold coverage) required to report a methylation<br>call in Bismark&#x27;s methylation extractor (upstream --meth_cutoff; empty =<br>no flag).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy methurator_compute_ci = value" aria-label="Copy methurator_compute_ci = false to clipboard" data-copy="methurator_compute_ci = false">methurator_compute_ci</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">methurator genome-wide methylation saturation estimate (upstream:<br>--run_methurator + the three options, default false). The upstream<br>gtestimator/plot processes are error-ignored (conf/base.config); the port&#x27;s<br>rules fail loudly instead (documented deviation).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy methurator_minimum_coverage = value" aria-label="Copy methurator_minimum_coverage = 1,10,15 to clipboard" data-copy="methurator_minimum_coverage = 1,10,15">methurator_minimum_coverage</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>1,10,15</code></td>
<td class="ox-p-desc">methurator genome-wide methylation saturation estimate (upstream:<br>--run_methurator + the three options, default false). The upstream<br>gtestimator/plot processes are error-ignored (conf/base.config); the port&#x27;s<br>rules fail loudly instead (documented deviation).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy methurator_t_max = value" aria-label="Copy methurator_t_max = 10 to clipboard" data-copy="methurator_t_max = 10">methurator_t_max</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>10</code></td>
<td class="ox-p-desc">methurator genome-wide methylation saturation estimate (upstream:<br>--run_methurator + the three options, default false). The upstream<br>gtestimator/plot processes are error-ignored (conf/base.config); the port&#x27;s<br>rules fail loudly instead (documented deviation).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy methyl_kit = value" aria-label="Copy methyl_kit = false to clipboard" data-copy="methyl_kit = false">methyl_kit</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Methyldackel options (upstream params with the same defaults, active on<br>the bwameth branch when TAPS is off)<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy min_depth = value" aria-label="Copy min_depth = 0 to clipboard" data-copy="min_depth = 0">min_depth</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Methyldackel options (upstream params with the same defaults, active on<br>the bwameth branch when TAPS is off)<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy minins = value" aria-label="Copy minins =  to clipboard" data-copy="minins = ">minins</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Minimum insert size for valid paired-end alignments (upstream --minins,<br>paired-end only; empty = no flag, Bismark default 0).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy multiqc_title = value" aria-label="Copy multiqc_title =  to clipboard" data-copy="multiqc_title = ">multiqc_title</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">MultiQC<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy nextseq_trim = value" aria-label="Copy nextseq_trim = 0 to clipboard" data-copy="nextseq_trim = 0">nextseq_trim</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Trimming options (upstream params with the same defaults)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy no_overlap = value" aria-label="Copy no_overlap = true to clipboard" data-copy="no_overlap = true">no_overlap</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">Ignore read-2 methylation where it overlaps read 1, so overlapping calls<br>are not scored twice (upstream --no_overlap, default true; paired-end only).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy nomeseq = value" aria-label="Copy nomeseq = false to clipboard" data-copy="nomeseq = false">nomeseq</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Bismark options<br><span class="ox-param-usedby">used by <code>13</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy non_directional = value" aria-label="Copy non_directional = false to clipboard" data-copy="non_directional = false">non_directional</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Align against all four possible strands (upstream --non_directional).<br>single_cell and zymo set it automatically; only rrbs + non_directional also<br>passes it to Trim Galore.<br><span class="ox-param-usedby">used by <code>12</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy num_mismatches = value" aria-label="Copy num_mismatches = 0.6 to clipboard" data-copy="num_mismatches = 0.6">num_mismatches</button></td>
<td class="ox-p-t"><code>float</code></td>
<td class="ox-p-d"><code>0.6</code></td>
<td class="ox-p-desc">Penalty used with relax_mismatches (upstream --num_mismatches, default 0.6;<br>0.6 allows about 0.6 x read length).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy out_dir = value" aria-label="Copy out_dir = results to clipboard" data-copy="out_dir = results">out_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>results</code></td>
<td class="ox-p-desc">Output directory where the results are saved (upstream: --outdir, default<br>&quot;results&quot;). Absolute paths are supported; relative paths resolve against<br>the project working directory.<br><span class="ox-param-usedby">used by <code>125</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy pbat = value" aria-label="Copy pbat = false to clipboard" data-copy="pbat = false">pbat</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Library presets (upstream params with the same defaults). --slamseq was<br>removed in upstream 5.0.0 (Bismark 3.x has no SLAM-seq mode); the port<br>keeps a false tombstone key (validated by config_guard) so setting it<br>fails fast. Engine 0.35 otherwise ignores undeclared keys with a warning,<br>so remove old keys rather than relying on a rejection.<br><span class="ox-param-usedby">used by <code>14</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rastair2_all_sites = value" aria-label="Copy rastair2_all_sites = false to clipboard" data-copy="rastair2_all_sites = false">rastair2_all_sites</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">rastair 2 calling options (upstream defaults: keep CpG-only calls, use the<br>ML model). --no-ml and --ml are mutually exclusive; an unset<br>rastair2_ml_threshold means no --ml flag.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rastair2_mbias_region = value" aria-label="Copy rastair2_mbias_region =  to clipboard" data-copy="rastair2_mbias_region = ">rastair2_mbias_region</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">rastair 2 M-bias region (upstream: --rastair2_mbias_region, default empty =<br>the first 10 Mb of the longest contig). Only with taps_caller = rastair2.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rastair2_ml_threshold = value" aria-label="Copy rastair2_ml_threshold =  to clipboard" data-copy="rastair2_ml_threshold = ">rastair2_ml_threshold</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">rastair 2 calling options (upstream defaults: keep CpG-only calls, use the<br>ML model). --no-ml and --ml are mutually exclusive; an unset<br>rastair2_ml_threshold means no --ml flag.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rastair2_no_ml = value" aria-label="Copy rastair2_no_ml = false to clipboard" data-copy="rastair2_no_ml = false">rastair2_no_ml</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">rastair 2 calling options (upstream defaults: keep CpG-only calls, use the<br>ML model). --no-ml and --ml are mutually exclusive; an unset<br>rastair2_ml_threshold means no --ml flag.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy raw_dir = value" aria-label="Copy raw_dir = test/fixtures/raw to clipboard" data-copy="raw_dir = test/fixtures/raw">raw_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/raw</code></td>
<td class="ox-p-desc">Input reads directory: raw/&lt;sample&gt;_R1.fastq.gz + _R2.fastq.gz (paired-end).<br>The repo default ships the tiny test fixtures; point this at your data.<br><span class="ox-param-usedby">used by <code>19</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy relax_mismatches = value" aria-label="Copy relax_mismatches = false to clipboard" data-copy="relax_mismatches = false">relax_mismatches</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Relax Bismark&#x27;s alignment stringency (upstream --relax_mismatches): adds<br>--score_min L,0,-&lt;num_mismatches&gt;; cannot be combined with local_alignment<br>for the bismark aligner.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rrbs = value" aria-label="Copy rrbs = false to clipboard" data-copy="rrbs = false">rrbs</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Library presets (upstream params with the same defaults). --slamseq was<br>removed in upstream 5.0.0 (Bismark 3.x has no SLAM-seq mode); the port<br>keeps a false tombstone key (validated by config_guard) so setting it<br>fails fast. Engine 0.35 otherwise ignores undeclared keys with a warning,<br>so remove old keys rather than relying on a rejection.<br><span class="ox-param-usedby">used by <code>28</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_methurator = value" aria-label="Copy run_methurator = false to clipboard" data-copy="run_methurator = false">run_methurator</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">methurator genome-wide methylation saturation estimate (upstream:<br>--run_methurator + the three options, default false). The upstream<br>gtestimator/plot processes are error-ignored (conf/base.config); the port&#x27;s<br>rules fail loudly instead (documented deviation).<br><span class="ox-param-usedby">used by <code>9</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_methylation_summary = value" aria-label="Copy run_methylation_summary = false to clipboard" data-copy="run_methylation_summary = false">run_methylation_summary</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Per-sample methylation summary for MultiQC from the MethylDackel bedGraphs,<br>Bismark coverage files or rastair 0.8 calls (upstream:<br>--run_methylation_summary, default false)<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_methylsieve = value" aria-label="Copy run_methylsieve = false to clipboard" data-copy="run_methylsieve = false">run_methylsieve</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">methylsieve conversion/M-bias metrics on the rastair TAPS/5-Base route<br>(upstream: --run_methylsieve, default false; upstream only invokes it inside<br>the isTaps() branch, the port rejects other routes at launch).<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_preseq = value" aria-label="Copy run_preseq = false to clipboard" data-copy="run_preseq = false">run_preseq</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Optional QC branches (upstream params, all off by default)<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_qualimap = value" aria-label="Copy run_qualimap = false to clipboard" data-copy="run_qualimap = false">run_qualimap</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Optional QC branches (upstream params, all off by default)<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_riker = value" aria-label="Copy run_riker = false to clipboard" data-copy="run_riker = false">run_riker</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">riker multi alignment/insert-size/coverage/GC-bias metrics on the final BAM<br>of every aligner (upstream: --run_riker, default false)<br><span class="ox-param-usedby">used by <code>9</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_targeted_sequencing = value" aria-label="Copy run_targeted_sequencing = false to clipboard" data-copy="run_targeted_sequencing = false">run_targeted_sequencing</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Run the targeted-sequencing branch (upstream --run_targeted_sequencing,<br>default false): filter calls to a target BED or panel manifest, with<br>optional CollectHsMetrics and per-panel methylation summaries.<br><span class="ox-param-usedby">used by <code>31</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy single_cell = value" aria-label="Copy single_cell = false to clipboard" data-copy="single_cell = false">single_cell</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Library presets (upstream params with the same defaults). --slamseq was<br>removed in upstream 5.0.0 (Bismark 3.x has no SLAM-seq mode); the port<br>keeps a false tombstone key (validated by config_guard) so setting it<br>fails fast. Engine 0.35 otherwise ignores undeclared keys with a warning,<br>so remove old keys rather than relying on a rejection.<br><span class="ox-param-usedby">used by <code>14</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy single_end_mode = value" aria-label="Copy single_end_mode = false to clipboard" data-copy="single_end_mode = false">single_end_mode</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Single-end reads (upstream: the samplesheet <code>single_end</code> column, absent<br>fastq_2 -&gt; single_end). Off by default (all samples paired-end, the<br>byte-identical default). Set to true AND uncomment [workflow]<br>metadata_file to route samples per-row: metadata/samples.tsv lists each<br>sample&#x27;s <code>endedness</code> (SE or PE); a sample without a row — or with no<br>metadata_file at all — stays paired-end. The SE branches are separate<br>gated rules mirroring the upstream per-sample routing (bismark chain:<br>fastqc_se -&gt; trimgalore_se -&gt; bismark_align_se -&gt; bismark_deduplicate_se<br>-&gt; bismark_methylationextractor_se -&gt; bismark_report_se; the bwameth/<br>bwamem aligners take the trimmed single read directly). Requires<br>oxo-flow &gt;= 0.17.0: on older engines <code>{meta.*}</code> is inert, so the SE rules<br>stay closed while this key is false.<br><span class="ox-param-usedby">used by <code>13</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_deduplication = value" aria-label="Copy skip_deduplication = false to clipboard" data-copy="skip_deduplication = false">skip_deduplication</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_trimming / --skip_deduplication /<br>--skip_multiqc). Same defaults as upstream.<br><span class="ox-param-usedby">used by <code>31</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_fastqc = value" aria-label="Copy skip_fastqc = false to clipboard" data-copy="skip_fastqc = false">skip_fastqc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_trimming / --skip_deduplication /<br>--skip_multiqc). Same defaults as upstream.<br><span class="ox-param-usedby">used by <code>10</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_multiqc = value" aria-label="Copy skip_multiqc = false to clipboard" data-copy="skip_multiqc = false">skip_multiqc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_trimming / --skip_deduplication /<br>--skip_multiqc). Same defaults as upstream.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_trimming = value" aria-label="Copy skip_trimming = false to clipboard" data-copy="skip_trimming = false">skip_trimming</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_trimming / --skip_deduplication /<br>--skip_multiqc). Same defaults as upstream.<br><span class="ox-param-usedby">used by <code>14</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_trimming_presets = value" aria-label="Copy skip_trimming_presets = false to clipboard" data-copy="skip_trimming_presets = false">skip_trimming_presets</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Trimming options (upstream params with the same defaults)<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy slamseq = value" aria-label="Copy slamseq = false to clipboard" data-copy="slamseq = false">slamseq</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Tombstone for the upstream-removed SLAM-seq preset. Declared only so<br>config_guard can fail fast when it is set true; engine 0.35 otherwise<br>ignores undeclared keys with a warning. Must stay false.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy taps = value" aria-label="Copy taps = false to clipboard" data-copy="taps = false">taps</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">TAPS protocol (upstream: --taps, default false). Methylated C reads as T.<br>Route depends on the aligner, exactly like upstream:<br>- &#x27;bwamem3&#x27; / &#x27;bwameth&#x27; / &#x27;bwamem&#x27;: rastair calls (taps_caller selects<br>rastair 0.8 or rastair 2); bwamem is always on the rastair route.<br>- &#x27;bismark&#x27;: Bismark&#x27;s 5-Base/TAPS mode, which aligns with bwa-mem3 and<br>makes the calls with Bismark (taps_caller is ignored).<br>Upstream 5.0.0 also makes --taps default the aligner to bwamem3; oxo-flow<br>config values are static, so set aligner = &quot;bwamem3&quot; explicitly for the<br>rastair route.<br><span class="ox-param-usedby">used by <code>52</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy taps_caller = value" aria-label="Copy taps_caller = rastair to clipboard" data-copy="taps_caller = rastair">taps_caller</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>rastair</code></td>
<td class="ox-p-desc">TAPS caller on the rastair route (upstream: --taps_caller, default<br>&quot;rastair&quot; = rastair 0.8). &quot;rastair2&quot; selects rastair version 2, which is<br>free for non-commercial research use only; accept_rastair2_license must<br>confirm the use complies.<br><span class="ox-param-usedby">used by <code>23</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy target_panels_manifest = value" aria-label="Copy target_panels_manifest =  to clipboard" data-copy="target_panels_manifest = ">target_panels_manifest</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Multi-panel targeted sequencing: a TSV manifest with a <code>panel&lt;TAB&gt;bed</code><br>header and one row per panel (Phase 3 replaces upstream&#x27;s comma-separated<br>--target_regions_file list, whose variable length oxo-flow&#x27;s static rule<br>outputs cannot express). Panel names are unique, use only letters, digits,<br>&#x27;.&#x27;, &#x27;_&#x27; and &#x27;-&#x27;, and become the per-panel file labels; each BED must exist<br>and be non-empty. Requires run_targeted_sequencing = true and excludes<br>target_regions_file. Per-panel files are published under<br>results/targeted/panels/&lt;stage&gt;/&lt;sample&gt;/ and aggregated into declared<br>directory/metrics outputs (see README deviations). Never silently dropped:<br>config_guard rejects a missing/empty BED or a duplicate/colliding name.<br><span class="ox-param-usedby">used by <code>26</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy target_regions_file = value" aria-label="Copy target_regions_file =  to clipboard" data-copy="target_regions_file = ">target_regions_file</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Targeted-sequencing inputs (upstream: --target_regions_file /<br>--bamqc_regions_file, default empty). target_regions_file stays the<br>single-panel BED, exactly like the upstream single-panel invocation.<br><span class="ox-param-usedby">used by <code>10</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy three_prime_clip_r1 = value" aria-label="Copy three_prime_clip_r1 = 0 to clipboard" data-copy="three_prime_clip_r1 = 0">three_prime_clip_r1</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Trimming options (upstream params with the same defaults)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy three_prime_clip_r2 = value" aria-label="Copy three_prime_clip_r2 = 0 to clipboard" data-copy="three_prime_clip_r2 = 0">three_prime_clip_r2</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Trimming options (upstream params with the same defaults)<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trim_OB = value" aria-label="Copy trim_OB =  to clipboard" data-copy="trim_OB = ">trim_OB</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Explicit TAPS read-end trims (upstream: --trim_OT / --trim_OB, default<br>empty = M-bias estimate). Format &quot;r1_start,r1_end,r2_start,r2_end&quot;; an<br>unset one with the other set means &quot;0,0,0,0&quot; (no trimming), exactly like<br>upstream. Both callers use them; the M-bias steps are skipped.<br><span class="ox-param-usedby">used by <code>12</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trim_OT = value" aria-label="Copy trim_OT =  to clipboard" data-copy="trim_OT = ">trim_OT</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Explicit TAPS read-end trims (upstream: --trim_OT / --trim_OB, default<br>empty = M-bias estimate). Format &quot;r1_start,r1_end,r2_start,r2_end&quot;; an<br>unset one with the other set means &quot;0,0,0,0&quot; (no trimming), exactly like<br>upstream. Both callers use them; the M-bias steps are skipped.<br><span class="ox-param-usedby">used by <code>12</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy umi_dedup_strategy = value" aria-label="Copy umi_dedup_strategy = adjacency to clipboard" data-copy="umi_dedup_strategy = adjacency">umi_dedup_strategy</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>adjacency</code></td>
<td class="ox-p-desc">UMI-aware duplicate marking (upstream: --with_umi, --umi_read_structure,<br>--umi_dedup_strategy). Inline UMIs use one read structure per FASTQ (two for<br>paired-end, the first one for single-end); empty means the UMI is the last<br>colon-separated field of the read names. fgumi dedup runs on the bwa routes;<br>Bismark deduplicates on the UMI in the read names (deduplicate_bismark<br>--barcode). With UMIs, --rrbs no longer skips deduplication, like upstream.<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy umi_read_structure = value" aria-label="Copy umi_read_structure =  to clipboard" data-copy="umi_read_structure = ">umi_read_structure</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">UMI-aware duplicate marking (upstream: --with_umi, --umi_read_structure,<br>--umi_dedup_strategy). Inline UMIs use one read structure per FASTQ (two for<br>paired-end, the first one for single-end); empty means the UMI is the last<br>colon-separated field of the read names. fgumi dedup runs on the bwa routes;<br>Bismark deduplicates on the UMI in the read names (deduplicate_bismark<br>--barcode). With UMIs, --rrbs no longer skips deduplication, like upstream.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy unmapped = value" aria-label="Copy unmapped = false to clipboard" data-copy="unmapped = false">unmapped</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Bismark only: pass --unmapped and publish unmapped reads as FASTQ under<br>results/bismark/alignments/unmapped/&lt;sample&gt;/ (upstream --unmapped; also<br>works in 5-Base/TAPS mode; see README deviation 34).<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy use_mem2 = value" aria-label="Copy use_mem2 = false to clipboard" data-copy="use_mem2 = false">use_mem2</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">bwameth index variant (upstream: --use_mem2, default false).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy with_umi = value" aria-label="Copy with_umi = false to clipboard" data-copy="with_umi = false">with_umi</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">UMI-aware duplicate marking (upstream: --with_umi, --umi_read_structure,<br>--umi_dedup_strategy). Inline UMIs use one read structure per FASTQ (two for<br>paired-end, the first one for single-end); empty means the UMI is the last<br>colon-separated field of the read names. fgumi dedup runs on the bwa routes;<br>Bismark deduplicates on the UMI in the read names (deduplicate_bismark<br>--barcode). With UMIs, --rrbs no longer skips deduplication, like upstream.<br><span class="ox-param-usedby">used by <code>45</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy zymo = value" aria-label="Copy zymo = false to clipboard" data-copy="zymo = false">zymo</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Library presets (upstream params with the same defaults). --slamseq was<br>removed in upstream 5.0.0 (Bismark 3.x has no SLAM-seq mode); the port<br>keeps a false tombstone key (validated by config_guard) so setting it<br>fails fast. Engine 0.35 otherwise ignores undeclared keys with a warning,<br>so remove old keys rather than relying on a rejection.<br><span class="ox-param-usedby">used by <code>14</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view">
<summary>Exact rule DAG (multi-route truth — operational view)</summary>
<div class="ox-dag-card ox-dag-card--wide">
<a href="/assets/dag/oxo-flow-methylseq-rules.svg?v=4d790a8ae6" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-methylseq-rules.svg?v=4d790a8ae6" alt="oxo-flow-methylseq rule-level detail" loading="lazy"></a>
</div>
</details>
<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card ox-dag-card--wide" markdown="1">

<a href="/assets/dag/oxo-flow-methylseq.svg?v=6c9d9516e5" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-methylseq.svg?v=6c9d9516e5" alt="oxo-flow-methylseq pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-methylseq — Run end-to-end bisulfite/TAPS methylation analysis (WGBS, RRBS-compatible, EM-seq, Illumina 5-Base and TAPS) of paired-end reads (default) and single-end reads (upstream single_end samplesheet column, via the engine metadata binding).</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- config_guard
- bismark_genomepreparation
- bismark_untar
- bwameth_index
- bwa_index
- bwamem3_index
- bwamem3_index_high_memory
- bwamem3_untar
- samtools_faidx
- cat_fastq_r1
- cat_fastq_r2
- fastqc
- fastqc_se
- trimgalore
- trimgalore_nofastqc
- trimgalore_se
- trimgalore_se_nofastqc
- bismark_align
- bismark_align_se
- bismark_align_5base
- bismark_5base_se_error
- bwameth_align
- bwa_mem
- bwamem3_align_unsorted
- bwamem3_align_sorted
- samtools_sort
- samtools_sort_alignment
- samtools_index
- samtools_index_alignment
- samtools_flagstat
- samtools_stats
- samtools_idxstats
- samtools_flagstat_bwamem3
- samtools_stats_bwamem3
- samtools_idxstats_bwamem3
- bismark_deduplicate
- bismark_deduplicate_se
- picard_markduplicates
- samtools_index_deduplicated
- picard_addorreplacereadgroups
- picard_markduplicates_bwamem
- samtools_index_deduplicated_bwamem
- dupblaster
- mako
- picard_markduplicates_bwamem3
- samtools_index_deduplicated_bwamem3
- bismark_methylationextractor
- bismark_methylationextractor_comprehensive
- bismark_methylationextractor_se
- bismark_methylationextractor_se_comprehensive
- methyldackel_extract
- methyldackel_extract_allcontexts
- methyldackel_extract_methylkit
- methyldackel_mbias
- methyldackel_extract_bwamem3
- methyldackel_extract_allcontexts_bwamem3
- methyldackel_extract_methylkit_bwamem3
- methyldackel_mbias_bwamem3
- rastair_mbias_bwameth
- rastair_mbias_bwamem
- rastair_mbias_bwamem3
- rastair_mbiasparser
- rastair_call_bwameth
- rastair_call_bwamem
- rastair_call_bwamem3
- rastair_methylkit
- rastair2_mbias_bwameth
- rastair2_mbias_bwamem
- rastair2_mbias_bwamem3
- rastair2_call
- bcftools_stats
- rastair2_summary
- bismark_coverage2cytosine
- bismark_coverage2cytosine_nomeseq
- bismark_coverage2cytosine_5base
- bismark_report
- bismark_report_se
- bismark_summary
- qualimap_bamqc
- qualimap_bamqc_alt
- preseq_lcextrap
- preseq_lcextrap_alt
- qualimap_bamqc_bwamem3
- preseq_lcextrap_bwamem3
- picard_createsequencedictionary
- picard_bedtointervallist
- widen_targets_cpg
- bedtools_intersect
- bedtools_intersect_bwameth
- bedtools_intersect_bwameth_chg
- bedtools_intersect_bwameth_chh
- filter_cov_targets
- bedtools_intersect_rastair
- bedtools_intersect_rastair2
- picard_collecthsmetrics
- picard_collecthsmetrics_alt
- picard_collecthsmetrics_bwamem3
- bismark_stage_skipdedup
- bismark_stage_skipdedup_se
- bwa_stage_skipdedup
- riker_multi
- riker_multi_se
- methurator_gtestimator
- methurator_plot
- control_contigs_check
- control_fasta_check
- control_bismark_genomepreparation
- control_bismark_calls
- methylation_summary
- methylsieve_collate
- methylsieve
- methylsieve_regions
- umi_check
- fgumi_extract
- fgumi_fastq
- fgumi_fastq_se
- samtools_dict
- fgumi_zipper
- fgumi_sort_template
- fgumi_dedup
- fgumi_sort_coordinate
- fgumi_runall
- fgumi_dedup_bwamem3
- fgumi_sort_bwamem3
- fgumi_sort_bwamem3_nodedup
- widen_targets_cpg_panels
- filter_bedgraph_panels
- filter_cov_panels
- picard_collecthsmetrics_panels
- target_panels_multiqc_config
- targeted_panels_methylation_summary
- targeted_methylation_summary_rastair2
- bismark_unmapped
- bismark_unmapped_se
- multiqc_versions
- multiqc
- multiqc_bwameth
- multiqc_bwamem
- multiqc_bwamem3

**Excluded**

- riker PDF/RNA/BigWig extras: the upstream optional emits (*.pdf, *.rna-*, *.wgs-per-base.bw) are not requested by the ext.args the port reproduces; the ten upstream txt tables are declared, and the hybcap txt tables are extra files in results/riker/
- the upstream -profile test_taps dataset (mouse chr19 TAPS reads + methylated lambda/unmodified 2 kb spike-ins): not committed (the reference is 19.5 MB and fetched from nf-core/test-datasets); the port ships its own deterministic synthetic TAPS fixture (test/fixtures/raw_taps, generated by test/fixtures/generate_taps.py: 300 read pairs with TAPS1_* names, non-CpG C->T conversion with CpG C preserved, R2 the reverse complement of the same converted fragment; byte-distinct from test/fixtures/raw) plus a control FASTA, uses it in the suite and live-tests taps + rastair2 + 5-Base on it, without claiming an upstream mouse-data comparison
- the upstream methurator errorStrategy=ignore policy: the port's methurator rules fail loudly instead of silently ignoring a failed saturation estimate

**Not applicable** (upstream-absent features, boilerplate, dead code, deliberate non-goals — see the excluded-key taxonomy in [Traitome/oxo-flow#267](https://github.com/Traitome/oxo-flow/issues/267))

- Parabricks fq2bammeth/fq2bam GPU alignment path (gpu profile; PARABRICKS_FQ2BAMMETH/PARABRICKS_FQ2BAM, updated to 4.8.0-1 upstream): not portable — NVIDIA Parabricks is a commercial GPU-licensed accelerator binary with no conda pin, outside the port's conda-portable tooling model; the conda-portable bwameth CPU path is ported and is the default

## Live-test profile

Live verification in the README records branch execution checks (oxo-flow 0.35.0, engine-managed conda envs, macOS arm64 development machine, bundled 2 kb fixture) rather than upstream-container byte comparisons: Phase 2 covered bwa-mem3, Bismark 5-Base/TAPS, targeted filters, rastair 2 and rastair 0.8; Phase 3 covered riker, methurator and methylsieve panels. Bismark is the only end-to-end single-end live-tested branch; the bwamem branch is exercised with the unconverted raw_emseq fixture; MultiQC can be skipped on ultra-small fixtures with skip_multiqc=true.

**Profile overrides**

- aligner=bwamem raw_dir=test/fixtures/raw_emseq
- skip_multiqc=true (recommended on ultra-small fixtures)
- rastair2 requires accept_rastair2_license=true

**Not exercised by the live run**

- upstream mouse test_taps dataset and riker PDF/RNA/BigWig extras (excluded)
- upstream-container byte-comparison runs (live checks are execution checks against the bundled fixture)

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-methylseq/blob/331e46870740e8df0e44ff5e7b342875b809f4ab/README.md#phase-2-live-verification).

## Fidelity

| Upstream process/rule | oxo-flow rule | Tool (version) | Notes |
|---|---|---|---|
| FASTQC | `fastqc` / `fastqc_se` | fastqc 0.12.1 | runs only with `skip_trimming` (upstream 5.0.0: Trim Galore owns FastQC otherwise); `--memory` derived from task resources (8G/2 CPUs → 4096 MB). The `_se` variant runs the single-end chain (reads named `{sample}.fastq.gz`, outputs `{sample}_fastqc.*`) when `single_end_mode` is on |
| TRIMGALORE | `trimgalore` / `trimgalore_se` (+ `_nofastqc` variants) | trim-galore 2.7.0 | identical 5.0.0 command incl. library-preset clipping and the `--cores` clamp; default `--fastqc_raw --fastqc --fastqc_args '-t cpus'`, raw `*_raw_fastqc.*` in `fastqc/`, trimmed FastQC in `trimgalore/fastqc/`, `.txt` + `.json` reports, `--rrbs --non_directional`. `skip_fastqc` selects the no-FastQC variants (complementary `when` gates; shared trimmed-read paths) |
| BISMARK_GENOMEPREPARATION | `bismark_genomepreparation` | bismark 3.6.0, gzip 1.13 | `--bowtie2` (or `--hisat2` for bismark_hisat), `--combined_genome` unless `combined_index = "false"` or `local_alignment`, `--parallel max(2, cpus/2)`; runs when no prebuilt index is supplied |
| GUNZIP | (merged into the index-preparation shells) | gzip 1.13 | a gzipped reference FASTA is decompressed before index building, as in the upstream fasta_index_methylseq subworkflow |
| UNTAR | `bismark_untar` | tar 1.34 | active only when a prebuilt `--bismark_index` archive is supplied; strips a single top-level directory, like upstream |
| BISMARK_ALIGN | `bismark_align` / `bismark_align_se` | bismark 3.6.0 | identical 5.0.0 flag order; one Bowtie 2 instance per strand with `-p cpus/2` (4 non-directional instances → `-p 3`; combined index → one instance `-p cpus`), `--combined_index` (+ `--combined_index_sequential` for non-directional; Bismark marks this experimental and not byte-identical to per-strand), `--hisat2 -p 12/3/6`, hisat2 splice sites via `known_splices`. Without trimming, raw/concatenated reads are staged as the canonical trimmed names. The `_se` variant drops `--minins`/`--maxins` (upstream `!meta.single_end` gate) |
| BISMARK_ALIGN (5-Base/TAPS) | `bismark_align_5base` | bismark 3.6.0, bwa-mem3 0.18.0 | `--taps --bwamem3` or `--illumina_5base --bwamem3`, `--five_base_index <prefix>` from `refs/Bwamem3Index`, `--genome refs/FastaRef`, `--five_base_baseq` when set, `-p max(2, cpus)`; writes the normal downstream names (the upstream `_bismark_bwamem3_` infix is renamed, see deviations) |
| BISMARK_COVERAGE2CYTOSINE (5-Base/TAPS) | `bismark_coverage2cytosine_5base` | bismark 3.6.0 | `coverage2cytosine --genome refs/FastaRef` (no Bismark index in this mode); same CpG report + context summary outputs |
| BWAMEM3 downstream | `methyldackel_*_bwamem3`, `rastair_*_bwamem3`, `rastair2_*_bwamem3`, `samtools_*_bwamem3`, `qualimap_bamqc_bwamem3`, `preseq_lcextrap_bwamem3` | as their upstream tools | final BAM is the deduplicated `*.markdup.sorted.bam` or, with `skip_deduplication`/`rrbs`, `*.sorted.bam`; MethylDackel files use canonical `*.markdup.sorted_*` names in both modes (deviation) |
| BISMARK_DEDUPLICATE | `bismark_deduplicate` / `bismark_deduplicate_se` | bismark 3.6.0 | identical command plus `--parallel min(cpus, 8)` (5.0.0 BGZF decode/encode threads); `-s`/`-p`; skipped with `skip_deduplication`/`rrbs` like upstream (the alignment BAM is staged canonically instead; see deviation 9 and the `bismark_stage_skipdedup` rules) |
| SAMTOOLS_SORT | `samtools_sort` | samtools 1.25, htslib 1.25 | upstream prefix `${sample}.deduplicated.sorted`; takes the SE deduplicated BAM when the sample is single-end |
| SAMTOOLS_INDEX | `samtools_index` | samtools 1.25 | identical command |
| BISMARK_METHYLATIONEXTRACTOR | `bismark_methylationextractor` / `_se` (+ `_comprehensive` variants) | bismark 3.6.0 | identical 5.0.0 command on the deduplicated BAM; no `--multicore`/`--buffer_size`; split `CpG_OT`/`CpG_OB`/... calls by default, merged `*_context_*` files with `comprehensive = true`; R2 ignore auto (0 when Trim Galore handles the end, else 2); `--CX` for `nomeseq`; single-end uses `-s` and drops the R2 flags |
| BISMARK_COVERAGE2CYTOSINE | `bismark_coverage2cytosine` / `_nomeseq` | bismark 3.6.0 | off by default; `cytosine_report` writes `{sample}.CpG_report.txt.gz` + `{sample}.cytosine_context_summary.txt` (Bismark 3.6.0 has no CpG `.cov.gz`); `nomeseq` writes the `NOMe.CpG`/`NOMe.GpC` report + cov files and the summary; takes the SE coverage file when the sample is single-end |
| BISMARK_REPORT | `bismark_report` / `bismark_report_se` | bismark 3.6.0 | bismark2report run with the four reports co-located, as in the upstream workdir; the `_se` variant feeds the `*_SE_report.txt` files |
| BISMARK_SUMMARY | `bismark_summary` | bismark 3.6.0 | bismark2summary with upstream BAM-name arguments; per-sample SE/PE detection via a `[ -f ]` probe on the SE alignment report |
| BWAMETH_INDEX | `bwameth_index` | bwameth 0.2.10 | `bwameth.py index`, or `index-mem2` with `use_mem2`; index dir `refs/BwamethIndex` |
| BWAMETH_ALIGN | `bwameth_align` | bwameth 0.2.10, samtools 1.25 | identical command with a task-local `bwameth_ref/` directory of symlinks (5.0.0 fix: never writes into the shared index); one or two reads per sample (SE/PE from its metadata row); raw/concatenated fallbacks with `skip_trimming`; the upstream GPU path (`PARABRICKS_FQ2BAMMETH`) is not ported |
| BWA_INDEX | `bwa_index` | bwa 0.7.19 | `bwa index -p`; fixed 4 threads/24G/24h budget (upstream sizes memory dynamically) |
| BWA_MEM | `bwa_mem` | bwa 0.7.19, samtools 1.22.1 | upstream module env; upstream `sort_bam = true`: `bwa mem \| samtools sort`; index prefix found by globbing `*.amb`; raw/concatenated fallbacks with `skip_trimming` |
| BWAMEM3_INDEX | `bwamem3_index` / `bwamem3_untar` | bwa-mem3 0.18.0 | `index --meth --meth-only --tmp-dir . --max-memory <task budget> -t cpus -p bwamem3/<fasta>`; a prebuilt `bwamem3_index` may be a `.tar.gz`, a directory or an index prefix. Upstream sizes memory per FASTA; the port uses a fixed 72G budget (documented) |
| BWAMEM3_MEM | `bwamem3_align_unsorted` / `bwamem3_align_sorted` | bwa-mem3 0.18.0, samtools 1.25 | `mem --meth` (bisulfite/EM-seq) or `mem --meth=taps` (TAPS/5-Base), `-K 150000000`, Illumina read group; unsorted + level-1 BAM for dupblaster, or `samtools sort --write-index` with Picard/no dedup |
| DUPBLASTER | `dupblaster` | dupblaster 0.3.1 | default bwa-mem3 dedup: `--single-end-strategy strand-aware/picard-exact`, sequencing-duplicate detection off unless `dupblaster_sequencing_duplicates`, level-1 compression |
| MAKO | `mako` | fg-mako 0.1.8 | coordinate sort + BAI of the dupblaster-marked BAM (`--write-index --max-memory 256M --tmp-dir .`) |
| SAMTOOLS_INDEX_ALIGNMENTS | `samtools_index_alignment` | samtools 1.25 | index of the sorted alignment BAM (bwameth/bwamem) |
| SAMTOOLS_FLAGSTAT | `samtools_flagstat` | samtools 1.25 | identical command; 4 CPUs (5.0.0 resource change) |
| SAMTOOLS_STATS | `samtools_stats` | samtools 1.25 | identical command |
| SAMTOOLS_IDXSTATS | `samtools_idxstats` | samtools 1.25 | bwamem branch; `--threads cpus-1` as upstream |
| PICARD_MARKDUPLICATES | `picard_markduplicates` / `picard_markduplicates_bwamem` | picard 3.5.0 | identical args; metrics file is now `*.markdup.sorted.metrics.txt` (5.0.0 naming; was `*.MarkDuplicates.metrics.txt`); -Xmx = 0.8 x memory |
| PICARD_ADDORREPLACEREADGROUPS | `picard_addorreplacereadgroups` | picard 3.5.0 | identical args; upstream does not publish this BAM — the port declares it so the DAG can consume it |
| SAMTOOLS_INDEX_DEDUPLICATED | `samtools_index_deduplicated` / `samtools_index_deduplicated_bwamem` | samtools 1.25 | index of the deduplicated BAM |
| METHYLDACKEL_EXTRACT | `methyldackel_extract` (+ `_allcontexts`, `_methylkit`) | methyldackel 0.6.1 | same flags (CHG/CHH, mergeContext, ignoreFlags, minDepth, methylKit); the methylKit table and the all-contexts bedGraphs are separate gated rules |
| METHYLDACKEL_MBIAS | `methyldackel_mbias` | methyldackel 0.6.1 | identical command |
| RASTAIR_MBIAS | `rastair_mbias_bwameth` / `rastair_mbias_bwamem` / `rastair_mbias_bwamem3` | rastair 0.8.2 | active with taps/illumina_5base on bwameth/bwamem3 and always on bwamem; skipped when `trim_OT`/`trim_OB` are given |
| RASTAIR_MBIASPARSER | `rastair_mbiasparser` | rastair 0.8.2, r-base 4.4.0 | plot_mbias.R + parse_mbias.R |
| RASTAIR_CALL | `rastair_call_bwameth` / `rastair_call_bwamem` / `rastair_call_bwamem3` | rastair 0.8.2 | trims flow from the mbiasparser CSV, or from `trim_OT`/`trim_OB` (an unset one = `0,0,0,0`), exactly like upstream |
| RASTAIR2_MBIAS | `rastair2_mbias_bwameth` / `_bwamem` / `_bwamem3` | rastair 2.2.0 | `rastair per-read --count-clipped --region ... --guess-read-orientation`, then `rastair mbias --no-vbias --no-gc`; paired-end only; default region is the first 10 Mb of the longest contig; one chosen cutoffs file is published |
| RASTAIR2_CALL | `rastair2_call` | rastair 2.2.0 | `rastair call` with `--cpgs-only` unless `rastair2_all_sites`, `--no-ml` or `--ml <threshold>`, `--unpaired` for single-end, explicit/M-bias trims; VCF + CpG BED + tabix |
| BCFTOOLS_STATS | `bcftools_stats` | bcftools 1.25, htslib 1.25 | `bcftools stats` on the rastair 2 VCF |
| RASTAIR2_SUMMARY | `rastair2_summary` | gawk 5.3.1, gzip 1.15 | upstream `methylation_summary.sh -f rastair2 -n rastair2`; General Statistics, CpG distribution and per-contig MultiQC custom content |
| RASTAIR_METHYLKIT | `rastair_methylkit` | rastair 0.8.2 | `rastair_call_to_methylkit.sh \| gzip` |
| QUALIMAP_BAMQC | `qualimap_bamqc` / `qualimap_bamqc_alt` | qualimap 2.3 | `-p non-strand-specific`, `--gff` with `bamqc_regions_file`, `_JAVA_OPTIONS` tmpdir; `--collect-overlap-pairs` only for paired-end samples |
| PRESEQ_LCEXTRAP | `preseq_lcextrap` / `preseq_lcextrap_alt` | preseq 3.2.0 | `-verbose -bam`, `-pe` only for paired-end samples; the `*.command.log` is preseq's own stderr. Upstream 5.0.0 now runs preseq on the pre-deduplication Bismark BAM; the port still uses the final (deduplicated) BAM (documented deviation below) |
| PICARD_CREATESEQUENCEDICTIONARY | `picard_createsequencedictionary` | picard 3.4.0 | runs only when `collecthsmetrics` is requested, like upstream; targeted env |
| PICARD_BEDTOINTERVALLIST | `picard_bedtointervallist` | picard 3.4.0 | output named `target_regions.intervallist` (fixed name; see deviations); targeted env |
| WIDEN_TARGETS_CPG | `widen_targets_cpg` | bedtools 2.31.1, gawk 5.3.1 | vendored upstream `widen_targets_cpg.sh`: widens target edges that cut a CpG, reports skipped/clipped targets |
| FILTER_BEDGRAPH_TARGETS | `bedtools_intersect` (+ `_bwameth`, `_chg`, `_chh`, `_rastair`, `_rastair2`) | bedtools 2.31.1 | 5.0.0 header-preserving `bedtools intersect -wa -u`; rastair/rastair2 calls are padded to their CpG per strand and restored; outputs `*.targeted.bedGraph` / `*.targeted.bed` |
| FILTER_COV_TARGETS | `filter_cov_targets` | bedtools 2.31.1 | 5.0.0 Bismark coverage filter, output `*.targeted.cov` |
| PICARD_COLLECTHSMETRICS | `picard_collecthsmetrics` / `_alt` / `_bwamem3` / `_panels` | picard 3.4.0 | same intervals for bait and target; runs on the final BAM of every aligner, including TAPS/5-Base, like upstream 5.0.0; `_panels` loops over the multi-panel manifest and writes `<sample>.<panel>.CollectHsMetrics.coverage_metrics` |
| RIKER_MULTI | `riker_multi` / `riker_multi_se` | riker 0.5.0, bedtools 2.31.1 | `riker multi -i <final BAM> --reference <fasta> -o <sample> --threads cpus --tools alignment basic [isize] wgs gcbias [hybcap]`, `--wgs::include-unpaired-reads` for SE, `--hybcap::near-distance 500` with the targets as baits+targets (panel union for a multi-panel run); ten txt tables published, hybcap tables extra, PDF/RNA/BigWig out (deviation 29) |
| METHURATOR_GTESTIMATOR / PLOT | `methurator_gtestimator` / `methurator_plot` | methurator 2.2.0 | `gt-estimator <bam> --fasta <fasta> -@ cpus --outdir . [--compute_ci --rrbs --minimum-coverage --t-max]`, `mv methurator_summary.yml <sample>.yml`, then `plot --summary <sample>.yml`; plots published per sample (upstream's error-ignore policy is a deviation 31) |
| METHYLSIEVE (whole BAM) | `methylsieve_collate` + `methylsieve` | methylsieve 0.3.0, samtools 1.25 | `samtools collate --input-fmt-option 'filter=!(flag & 0xD00)'`, then `methylsieve --chemistry taps|illumina-5base --sample <id> --mbias-mask --compression-level 1 --control-contig <contig>...`; masked BAM discarded; `*.tsv`/`*.pdf` published per sample |
| METHYLSIEVE_REGIONS + SELECT_REGION_PAIRS | `methylsieve_regions` | methylsieve 0.3.0, samtools 1.25 | one run per panel BED and control contig: `samtools view -F 0xD04 -M -L <bed>` names, `samtools view -P -L <bed> -F 0xD00 -N names` collated; zero templates warns and skips; no `--control-contig` for regions |
| METHYLSIEVE_SUMMARY | folded into `methylsieve` / `methylsieve_regions` | gawk 5.3.1, gzip 1.15 | vendored `methylsieve_summary.sh` (`-r region -k panel|control`) writes the conversion table and CpG M-bias line graph per run |
| METHYLATION_SUMMARY | `methylation_summary` / `targeted_panels_methylation_summary` | gawk 5.3.1, gzip 1.15 | vendored `methylation_summary.sh` with `-f bedgraph|rastair|rastair2`, `-n bismark|methyldackel|rastair[2]`, `-c control_contigs`, `-l panel -H` for panels; outputs `*_generalstats/_beta_hist/_contigs/_controls_generalstats_mqc.tsv` |
| FASTQ_CONTROLS_BISMARK | `control_bismark_genomepreparation` + `control_bismark_calls` | bismark 3.6.0 | one control index, then per sample Bismark `--upto control_reads`, `--CX` extraction and `coverage2cytosine --CX`; `*.controls.CX_report.txt.gz` + alignment report feed the summary; low-read warning |
| CONTROL CONTIG CHECK | `control_contigs_check` | coreutils 9.5 | fails before work when a name is absent from a generated FASTA index; upstream warns when no index exists |
| FGUMI_EXTRACT / FGUMI_FASTQ | `fgumi_extract` / `fgumi_fastq` / `fgumi_fastq_se` | fgumi 0.9.0, gzip 1.14 | read structures or read-name UMIs, UMI-stripped FASTQs fed to Trim Galore; `--annotate-read-names` for Bismark |
| FGUMI_ZIPPER / SORT / DEDUP | `fgumi_zipper` / `fgumi_sort_template` / `fgumi_dedup` / `fgumi_sort_coordinate` | fgumi 0.9.0 | zipper copies UMIs onto bwameth/bwamem alignments, template sort, `dedup --strategy --include-unmapped --include-non-pf-reads`, coordinate sort + index |
| FGUMI_RUNALL / DEDUP / SORT | `fgumi_runall` / `fgumi_dedup_bwamem3` / `fgumi_sort_bwamem3` / `_nodedup` | fgumi 0.9.0, bwa-mem3 0.18.0 | runall extract|sort with bwa-mem3 `--meth`/`--meth=taps`, dedup unless `skip_deduplication`, coordinate sort + index |
| UMI_CHECK | `umi_check` | coreutils 9.5 | per-sample structure count/M-segment/RRBS-R2/read-name checks before trimming (upstream `checkUmiInput`/`checkUmiReadNames`) |
| BISMARK_DEDUPLICATE (UMI) | `bismark_deduplicate` / `_se` | bismark 3.6.0 | `--barcode --umi_mismatches 0|1` with `with_umi` (`identity` vs `adjacency`) |
| MULTI-PANEL TARGETED | `widen_targets_cpg_panels` / `filter_bedgraph_panels` / `filter_cov_panels` / `picard_collecthsmetrics_panels` / `target_panels_multiqc_config` | bedtools 2.31.1, picard 3.4.0 | explicit `target_panels_manifest`; per-panel widened BEDs, filtered `*.targeted.*`, HsMetrics and generated MultiQC sections; declared directory/TSV aggregates (deviation 30) |
| UNMAPPED | `bismark_unmapped` / `bismark_unmapped_se` | coreutils 9.5 | publishes `*.fq.gz_unmapped_reads_1.fq.gz` / `_2` (SE `*_unmapped_reads.fq.gz`) in `results/bismark/alignments/unmapped/<sample>/` (deviation 34) |
| MULTIQC | `multiqc` / `multiqc_bwameth` / `multiqc_bwamem` / `multiqc_bwamem3` | multiqc 1.35 | one rule per aligner branch; feeds the 5.0.0 inputs: Trim Galore JSON reports, raw + trimmed FastQC zips (plus standalone zips with `skip_trimming`), bismark/samtools/picard/qualimap/preseq files, rastair 2 bcftools stats + summaries, the dupblaster/fgumi custom-content tables, methylsieve/general-summary/riker/methurator content, the Bismark alignment-mode table and the per-panel HsMetrics sections; the `multiqc_config_trimgalore_fastqc.yml` split gives separate "FastQC (raw)" and "FastQC (trimmed)" sections |
| SAMTOOLS_FAIDX | `samtools_faidx` | samtools 1.25, htslib 1.25, gzip 1.13 | stages the reference at `refs/FastaRef/reference.fa`; upstream gate (bwameth/bwamem/collecthsmetrics) reproduced |
| softwareVersionsToYAML + collectFile | `multiqc_versions` | — | upstream extracts versions at runtime; port pins the module versions statically (updated to the 5.0.0 pins) |
| CAT_FASTQ | `cat_fastq_r1` / `cat_fastq_r2` | coreutils 9.5 | ported via the engine's `input_groups` primitive: one instance per sample with >1 fastq pair, R1s and R2s concatenated into `results/fastq/<sample>_R{1,2}.fastq.gz`; single-pair samples pass through unchanged |

Additional notes: single-end samples are supported via the engine's
metadata binding (see Usage); `--save_*` / `publish_dir_mode` params are N/A
(oxo-flow publishes every declared output); per-process `withName:` resource
overrides are baked into `[rules.resources]` (upstream labels
process_single/low/medium/high + BISMARK_ALIGN 8d / 32G, DEDUPLICATE 2d /
8 threads, METHYLATIONEXTRACTOR 1d / process_medium).

### Documented deviations

Each deviation is cosmetic, a mechanism swap, or an explicitly recorded
limitation — never a silent claim of parity:

1. **bismark_hisat output names** — hisat2-mode alignments are renamed from
   the upstream `_bismark_hisat2_` infix to the canonical `_bismark_bt2_`
   names so the shared downstream chain works unchanged (cosmetic).
2. **`--known-splicesite-infile`** — upstream passes `<(...)` (process
   substitution); the port materializes the same
   `hisat2_extract_splice_sites.py` output to a temp file.
3. **`--PROGRAM_RECORD_ID null`** — passed unquoted; the upstream quotes are
   Groovy escaping and the effective value is the bare word `null`.
4. **preseq `*.command.log`** — upstream copies the whole Nextflow task
   stderr (`.command.err`); oxo-flow has no such file, so the port's log is
   preseq's stderr (the informative part of the upstream log).
5. **Canonical staging names** — the Bismark index dir always contains the
   FASTA as `reference.fa`, the bwameth/bwamem/HS branches use
   `refs/FastaRef/reference.fa` + `refs/RefDict/reference.dict`, and
   `picard_bedtointervallist` writes `target_regions.intervallist` (upstream
   uses the BED file's basename).
6. **Envs consolidated** — the upstream GUNZIP/UNTAR coreutils env is merged
   into the tool envs (gzip added to `bismark_genomeprep`/`samtools_faidx`),
   and the four upstream rastair 0.8 envs are consolidated into one
   (`rastair=0.8.2=*_2` + `r-base=4.4.0`). The rastair 2 env keeps
   upstream's `htslib=1.24`/`rastair=2.2.0` pins and adds
   `r-base=4.4.3`, the version its conda-forge `r-markdown`/`r-digest`
   builds require (without the pin the macOS arm64 solve picked R 4.4.1
   and `digest.so` failed to load).
7. **TAPS on the bismark aligner** — upstream 5.0.0 gives `--aligner
   bismark` a bwa-mem3 5-Base/TAPS mode, ported in Phase 2; rastair does not
   run on that branch (Bismark makes the calls), exactly like upstream. The
   pre-5.0.0 behavior (no fasta index, rastair produced nothing) no longer
   applies.
8. **`bwa_index` resources** — upstream requests `5.37 x fasta.size()`
   memory dynamically; the port uses a fixed 4 threads / 24G / 24h budget.
9. **`skip_deduplication`/`rrbs`** — upstream passes the *alignment* BAM
   downstream when deduplication is skipped, and preseq therefore runs on
   the pre-dedup BAM. The port publishes a canonical
   `<sample>...deduplicated.bam` (Bismark) or `<sample>.markdup.sorted.bam`
   (bwameth/bwamem) symlink to that alignment BAM via
   `bismark_stage_skipdedup`/`bismark_stage_skipdedup_se` and
   `bwa_stage_skipdedup`. Extraction, coverage2cytosine, reports,
   MethylDackel, qualimap, preseq, riker and methurator all consume the same
   pre-dedup bytes under the deduplicated name, matching upstream's
   downstream input but not its file name (naming/staging deviation 28).
   This is not a missing path. The R2-ignore auto rule still treats `rrbs`
   as an R2-handling mode, matching the upstream estimation.
10. **MethylDackel `--methylKit`** — the tool emits only `*.methylKit` files
    when the flag is given, so the port runs
    `methyldackel_extract_methylkit` as a separate gated rule in addition to
    the bedGraph-producing run.
11. **MultiQC per aligner** — one `multiqc` rule per aligner branch with the
    branch's always-present files declared and the conditional extras
    (qualimap dirs, preseq logs, HS metrics, picard metrics) symlinked
    in-shell when they exist.
12. **CAT_FASTQ as two rules + a shell fallback** — upstream runs one
    `CAT_FASTQ` process on `ch_samplesheet.multiple` and mixes its outputs
    with `ch_samplesheet.single`; the port splits the merge into
    `cat_fastq_r1` / `cat_fastq_r2` and the downstream rules fall back to the
    raw pair (or, with `skip_trimming`, choose concatenated > raw).
13. **Single-end via engine metadata** — upstream decides `single_end` per
    sample from the samplesheet; the port binds it with
    `[workflow] metadata_file` + `{meta.endedness}`, gated on
    `config.single_end_mode` (off by default).
14. **Per-sample SE detection in cohort rules** — `bismark_summary` and
    `multiqc` run once over the cohort, so they probe for the SE report
    names with `[ -f ]` and list both name sets.
15. **Methylation extractor memory** — the port reserves 72G for the
    extraction rule (upstream: process_medium 36G, raised to 72G only with
    `--nomeseq`) so one rule covers both modes; the default command and
    outputs are unchanged.
16. **`comprehensive` variants** — oxo-flow validates every declared output,
    so the split (default) and merged (`comprehensive = true`) call files are
    separate rules with complementary `when` gates sharing one shell.
17. **FastQC without fastqc** — the `skip_fastqc` and default paths are
    separate Trim Galore rules because the raw/trimmed FastQC outputs are
    conditional; the trimmed-read/report paths are shared and the
    complementary `when` gates select the writer.
18. **`--unmapped` outputs** — the flag is passed to Bismark and the
    `bismark_unmapped`/`bismark_unmapped_se` rules publish the files Bismark
    writes: paired-end
    `<sample>_1_val_1.fq.gz_unmapped_reads_1.fq.gz` and
    `<sample>_2_val_2.fq.gz_unmapped_reads_2.fq.gz`, single-end
    `<sample>_trimmed.fq.gz_unmapped_reads.fq.gz`, under
    `results/bismark/alignments/unmapped/<sample>/` (see deviation 34).
    With zero unmapped reads the per-sample directory is empty, matching
    upstream's glob that publishes nothing. Applies to the plain
    bismark/bismark_hisat routes, including 5-Base/TAPS mode.
19. **rastair 0.8 single-end warning** — upstream 5.0.0 warns that rastair
    0.8 cannot call single-end TAPS samples. The three rastair 0.8 call
    rules (`rastair_call_bwameth`, `rastair_call_bwamem`,
    `rastair_call_bwamem3`) emit the same warning on single-end samples and
    continue without failing; single-end TAPS users should use
    `taps_caller = "rastair2"`. The warning branch is asserted in the
    acceptance suite.
20. **`taps` does not change `aligner`** — upstream's config default
    `aligner = params.taps ? 'bwamem3' : 'bismark'` is dynamic; oxo-flow
    config values are literal, so `taps = true` alone keeps `bismark`
    (Bismark's 5-Base/TAPS mode) and the rastair route needs
    `aligner = "bwamem3"` explicitly. Both are valid upstream invocations
    (`--aligner bismark --taps` vs `--taps`), but the bare `--taps` default
    is not reproduced.
21. **5-Base/TAPS output names** — Bismark names 5-Base/TAPS alignments
    `*_bismark_bwamem3_*`; the port renames them to the canonical
    `*_bismark_bt2_*` names so the shared dedup/extraction/report chain runs
    unchanged (the same cosmetic normalization as the hisat2 deviation #1).
22. **bwamem3 downstream names with `skip_deduplication`/`rrbs`** — upstream
    names MethylDackel files after `<sample>.sorted.bam` in that mode. The
    port stages a canonical `<sample>.markdup.sorted.bam` symlink for the
    MethylDackel rules, so call-file names stay identical to the deduplicated
    run; the final BAM itself keeps the upstream `*.sorted.bam` name.
23. **rastair 2 M-bias files** — upstream publishes every per-contig
    `*.cutoffs.txt`; the port publishes only the cutoffs for the longest
    contig (the one its call uses). The rastair 2 summary tables are staged
    per sample under `results/rastair2/summary/<sample>/` and fed to MultiQC;
    upstream does not publish them at all.
24. **dupblaster intermediate BAM** — upstream publishes only the dupblaster
    metrics and mako's sorted BAM; the port additionally declares
    `results/bwamem3/deduplicated/dupblaster/<sample>.markdup.bam` so the
    oxo-flow DAG has a concrete intermediate. The dupblaster
    `sequencing-units`/`spectrum`/PDF outputs are not declared.
25. **Targeted panel input and coverage naming** — multi-panel runs use the
    explicit `target_panels_manifest` TSV instead of upstream's
    comma-separated `--target_regions_file` list; config_guard rejects a
    comma list rather than mis-reading it as one path (see deviation 30 for
    the manifest and output layout). Per-panel files keep the upstream
    `<source>.<panel>.targeted.*` names; single-panel `*.targeted.cov` and
    `*.targeted.bedGraph` keep the port's canonical sample names, while
    upstream prefixes them with the input file's basename.
26. **rastair 2 M-bias report on macOS** — rastair's `QC_report.Rmd` calls
    `zcat`; macOS `/usr/bin/zcat` is BSD and refuses `.gz` files. The rule
    prepends a GNU-compatible `zcat` shim (`gzip -cd`) to PATH for that call,
    matching the Linux containers upstream uses. No change on Linux.
27. **Consolidated Phase 3 environments** — upstream gives riker, methylsieve,
    its region selector, methylsieve_summary, the four fgumi processes and
    the control/coverage helpers separate envs. The port merges them into
    `envs/riker.yaml` (riker + bedtools for the union BED),
    `envs/methylsieve.yaml` (methylsieve + samtools/htslib for region
    selection + gawk/gzip for the summary), `envs/fgumi.yaml` (fgumi + gzip)
    and `envs/fgumi_runall.yaml` (upstream's exact bwa-mem3/fgumi/coreutils/
    findutils pins). Versions are unchanged.
28. **Skipped-deduplication BAM names** — upstream passes the alignment BAM
    downstream and publishes it as `<sample>.sorted.bam` (Bismark) or the
    sorted alignment (bwameth/bwamem). The port stages a canonical
    `<sample>...deduplicated.bam` / `<sample>.markdup.sorted.bam` symlink to
    the alignment BAM (the Phase 2 bwamem3 pattern), so call, HTML and
    MultiQC names stay identical across dedup modes; the final BAM itself
    carries the canonical deduplicated name.
29. **riker outputs** — the port declares the ten upstream-published txt
    tables. `--hybcap` also writes `*.hybcap-metrics.txt` /
    `*.hybcap-per-target.txt` into `results/riker/` (extra, undeclared files
    that MultiQC still reads); both are treated as optional because riker
    0.5.0 does not write the per-target table for BED3 targets (upstream
    declares it optional too). The PDF, RNA and BigWig outputs (upstream
    optional emits, only written when requested) are not declared.
30. **Multi-panel layout** — oxo-flow rule outputs are static, so the panel
    list comes from `target_panels_manifest` instead of upstream's
    comma-separated `--target_regions_file`. Per-panel files keep the
    upstream names (`<source>.<panel>.targeted.*`,
    `<sample>.<panel>.CollectHsMetrics.coverage_metrics`) but are published
    in `results/targeted/panels/{widened,bedgraph,coverage,enrichment_metrics,
    methylation_summary}/<...>/` with an aggregate `panels.tsv`; extraction
    and HsMetrics loop over the panels within one per-sample task instead of
    one Nextflow task per panel. Panel sections in MultiQC are generated from
    the manifest, matching upstream's anchors.
31. **methurator error policy** — upstream sets `errorStrategy = ignore` for
    `METHURATOR_GTESTIMATOR`/`METHURATOR_PLOT`. The port's rules fail loudly
    (a missing summary is not silently accepted), at the cost of not
    matching upstream's ignore-on-error behavior.
32. **Spike-in control implementation** — upstream runs
    `FASTQ_CONTROLS_BISMARK` as a subworkflow with separate Bismark
    align/extract/coverage2cytosine tasks; the port consolidates them into
    `control_bismark_genomepreparation` + `control_bismark_calls` so the
    intermediate BAM/coverage stay out of the published tree. The
    `read-name` routing is simplified to the canonical
    `<sample>.controls_align_report.txt` name (upstream's control reports all
    use the `controls` prefix). `control_contigs` is checked against the
    FASTA index whenever one is built; upstream only checks when an index
    channel exists and otherwise warns.
33. **methylsieve file layout** — the masked BAM is discarded in both, but
    the port publishes the metrics as `results/methylsieve/<sample>/` and
    `results/methylsieve/regions/<sample>/` (upstream's flat
    `results/methylsieve/<sample>.*` and panel/control subdirectories).
    The conversion-matrix TSV/PDF is kept when methylsieve writes it, so no
    optional output is lost. `METHYLSIEVE_SUMMARY` is folded into the same
    rules (upstream runs it as a separate process).
34. **`--unmapped` file layout** — upstream publishes
    `<input>_unmapped_reads_1/2.fq.gz` flat in
    `results/<aligner>/alignments/unmapped/`. Because rule outputs are
    static, the port publishes them in
    `results/bismark/alignments/unmapped/<sample>/` (same file names inside,
    per-sample directory); with zero unmapped reads the directory is empty,
    matching upstream's glob that publishes nothing.
35. **Per-sample scratch directories** — the engine runs rule instances in
    the project working directory, so the Phase 3 per-sample rules that run
    tools there work in a literal `.<rule>-<sample>` directory (e.g.
    `.methylation-summary-S1`, `.methylsieve-region-S1`) and remove only that
    directory; tools run from inside it receive absolute reference/input
    paths where needed. This keeps `-j 2` multi-sample runs isolated;
    upstream uses per-task Nextflow work directories. Test-only
    `OXO_TEST_SUMMARY_SLEEP` widens the summary window in the concurrency
    regression and is unset in normal runs.

<details class="ox-evidence" markdown="1"><summary>Verification evidence</summary>

Phase 3 completes the nf-core/methylseq 5.0.0 refresh: riker and methurator QC, methylsieve conversion/M-bias metrics on the whole BAM and on panel/control regions, the general methylation summary with spike-in control alignment, UMI/fgumi deduplication on the Bismark, bwa-meth and bwa-mem/bwa-mem3 routes, multi-panel targeted sequencing with per-panel HsMetrics/MultiQC/methylation summaries, --unmapped publication and canonical staging for skip-deduplication/rrbs. 138 rules; validate/lint/dry-run are green and every new branch was exercised live on the bundled fixtures. The independent review blocked the merge twice on scientific-correctness issues (UMI+skip_trimming, UMI+skip-deduplication, riker+targeted, per-panel CHG/CHH classification and absolute out_dir) and passed only after they were fixed. No surface-bound evidence pair exists for this surface yet, so the rating is Verified, not Live-tested. Excluded: the upstream mouse test_taps dataset (a synthetic C->T fixture exercises the TAPS paths; no upstream-data comparison claimed), riker PDF/RNA/BigWig extras, and methurator's upstream error-ignore policy (the port fails loudly).

</details>

## Links

- Repository: [oxo-flow-methylseq](https://github.com/oxo-flow-community/oxo-flow-methylseq)
- Upstream: [nf-core/methylseq](https://github.com/nf-core/methylseq) @ `5.0.0`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-08-15 · last catalog sync 2026-12-14. See the repository's NOTICE for full attribution.
