---
title: "RNA-seq: alignment, quantification and QC"
description: "RNA-seq: alignment, quantification and QC — a nextflow workflow in transcriptomics, 177 rules, 48 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-rnaseq</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>RNA-seq: alignment, quantification and QC</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-rnaseq">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span><span class=ox-tag-sep></span><span class="ox-tag">rna-seq</span><span class="ox-tag">star</span><span class="ox-tag">hisat2</span><span class="ox-tag">salmon</span><span class="ox-tag">rsem</span><span class="ox-tag">transcriptomics</span><span class="ox-tag ox-more-item">nf-core</span><span class="ox-tag ox-more-item">gene-expression</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+2</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-rnaseq" data-fleet-mode="full"></div>
<p class="ox-desc">End-to-end bulk RNA-seq analysis for paired-end reads: fq lint and FastQC raw-read QC, TrimGalore adapter/quality trimming (including the UMI-extraction path), STAR, HISAT2 and Bowtie2-transcriptome (bowtie2_salmon) alignment with the BBSplit / SortMeRNA / Bowtie2 / Ribodetector rRNA-filtered read variants, Picard MarkDuplicates or UMI-tools / UMICollapse dedup (genome and transcriptome chains), Salmon quantification in alignment mode (STAR and Bowtie2 orig_bams, raw and UMI-prepared) and pseudo-alignment mode (Salmon or Kallisto), RSEM alignment-mode quantification with per-sample results and merged count tables, tximport-merged gene/transcript count tables with SummarizedExperiment R objects, StringTie reference-guided assembly and quantification, featureCounts gene counts with biotype tables, RSeQC / dupRadar / Qualimap QC, DESeq2 sample-level QC (PCA, sample distances, size factors) per quantification branch, strand-specific bigWig tracks, and one final MultiQC report with the nf-core/rnaseq custom content (fail_trimmed / fail_mapped tables, strandedness checks, software versions). A faithful port of the nf-core/rnaseq 3.28.0 default star_salmon path plus the star_rsem, hisat2, bowtie2_salmon, with_umi, salmon-pseudo, kallisto-pseudo and ribodetector rRNA-removal branches — same tools, same versions, same commands.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-rnaseq" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-rnaseq</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-rnaseq" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">177</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 12 CPUs / 72 GB per rule (STAR align)">up to 12 CPUs / 72 GB per rule (STAR align)</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">transcriptomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/nf-core/rnaseq">nf-core/rnaseq</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>3.28.0</code></span></div>
<div class="ox-kv"><span class="k">Last verified</span><span class="v">2026-11-20</span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2278.1"><code>10.48546/workflowhub.workflow.2278.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="bbmap">bbmap</span><span class="tchip" title="bedtools">bedtools</span><span class="tchip ox-more-item" title="bioconductor-biocparallel">bioconductor-biocparallel</span><span class="tchip ox-more-item" title="bioconductor-complexheatmap">bioconductor-complexheatmap</span><span class="tchip ox-more-item" title="bioconductor-deseq2">bioconductor-deseq2</span><span class="tchip ox-more-item" title="bioconductor-dupradar">bioconductor-dupradar</span><span class="tchip ox-more-item" title="bioconductor-summarizedexperiment">bioconductor-summarizedexperiment</span><span class="tchip ox-more-item" title="bioconductor-tximeta">bioconductor-tximeta</span><span class="tchip ox-more-item" title="bioconductor-tximport">bioconductor-tximport</span><span class="tchip ox-more-item" title="bowtie2">bowtie2</span><span class="tchip ox-more-item" title="coreutils">coreutils</span><span class="tchip ox-more-item" title="fastqc">fastqc</span><span class="tchip ox-more-item" title="fq">fq</span><span class="tchip ox-more-item" title="gawk">gawk</span><span class="tchip ox-more-item" title="grep">grep</span><span class="tchip ox-more-item" title="gzip">gzip</span><span class="tchip ox-more-item" title="hisat2">hisat2</span><span class="tchip ox-more-item" title="htslib">htslib</span><span class="tchip ox-more-item" title="kallisto">kallisto</span><span class="tchip ox-more-item" title="lbzip2">lbzip2</span><span class="tchip ox-more-item" title="multiqc">multiqc</span><span class="tchip ox-more-item" title="perl">perl</span><span class="tchip ox-more-item" title="picard">picard</span><span class="tchip ox-more-item" title="pysam">pysam</span><span class="tchip ox-more-item" title="python">python</span><span class="tchip ox-more-item" title="qualimap">qualimap</span><span class="tchip ox-more-item" title="r-base">r-base</span><span class="tchip ox-more-item" title="r-ggplot2">r-ggplot2</span><span class="tchip ox-more-item" title="r-optparse">r-optparse</span><span class="tchip ox-more-item" title="r-pheatmap">r-pheatmap</span><span class="tchip ox-more-item" title="r-rcolorbrewer">r-rcolorbrewer</span><span class="tchip ox-more-item" title="ribodetector">ribodetector</span><span class="tchip ox-more-item" title="rsem">rsem</span><span class="tchip ox-more-item" title="rseqc">rseqc</span><span class="tchip ox-more-item" title="salmon">salmon</span><span class="tchip ox-more-item" title="samtools">samtools</span><span class="tchip ox-more-item" title="sed">sed</span><span class="tchip ox-more-item" title="seqkit">seqkit</span><span class="tchip ox-more-item" title="sortmerna">sortmerna</span><span class="tchip ox-more-item" title="star">star</span><span class="tchip ox-more-item" title="stringtie">stringtie</span><span class="tchip ox-more-item" title="subread">subread</span><span class="tchip ox-more-item" title="tar">tar</span><span class="tchip ox-more-item" title="trim-galore">trim-galore</span><span class="tchip ox-more-item" title="ucsc-bedclip">ucsc-bedclip</span><span class="tchip ox-more-item" title="ucsc-bedgraphtobigwig">ucsc-bedgraphtobigwig</span><span class="tchip ox-more-item" title="umi_tools">umi_tools</span><span class="tchip ox-more-item" title="umicollapse">umicollapse</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+46</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-rnaseq</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>RNA-seq analysis pipeline</strong> (oxo-flow port of nf-core/rnaseq): given raw reads plus a genome FASTA and GTF, it trims, aligns, marks duplicates, quantifies expression and runs BAM QC, all unified in a MultiQC report; config keys pick branches (aligner, skip_bbsplit, remove_ribo_rna, with_umi, pseudo_aligner), defaulting to star_salmon.</p>
<p><strong>1. Reference preparation</strong> — <code>prepare_genome::gene_bed</code>, <code>prepare_genome::chrom_sizes</code> and <code>prepare_genome::transcript_fasta</code> derive the gene BED, chromosome sizes and transcript FASTA from genome + GTF feeding RSeQC, the bigWig chain and Salmon/Kallisto/Bowtie2 steps.</p>
<p><strong>2. Read QC and trimming</strong> — <code>fastq_qc::fq_lint_raw</code> lints raw FASTQs and <code>fastq_qc::fastqc_raw</code> runs FastQC; <code>fastq_qc::trimgalore</code> trims adapters (internal FastQC) and <code>fastq_qc::fq_lint_trimmed</code> lints trimmed reads. In UMI mode <code>fastq_qc::umitools_extract_umis</code> runs first, feeding <code>fastq_qc::trimgalore_umi</code>.</p>
<p><strong>3. Optional read filters</strong> — trimmed reads may go to BBSplit (<code>fastq_qc::bbsplit_index</code> → <code>fastq_qc::bbsplit</code>) and rRNA removal — SortMeRNA (<code>fastq_qc::rrna_fastas_prepare</code> → <code>fastq_qc::sortmerna_index</code> → <code>fastq_qc::sortmerna</code>) or the Bowtie2 route (<code>fastq_qc::bowtie2_align_rrna</code> → <code>fastq_qc::samtools_view_rrna</code> → <code>fastq_qc::samtools_fastq_rrna</code>).</p>
<p><strong>4. Alignment</strong> — star_salmon (default) aligns trimmed reads with <code>alignment::star_align</code>; star_rsem picks <code>alignment::star_align_rsem</code>; HISAT2/Bowtie2 modes use <code>alignment::hisat2_align</code> / <code>alignment::bowtie2_align</code> after <code>alignment::hisat2_index</code> (<code>alignment::hisat2_splicesites</code>) and <code>alignment::bowtie2_index</code>. BAMs are sorted (<code>alignment::samtools_sort</code>, <code>alignment::samtools_sort_hisat2</code>, <code>alignment::samtools_sort_bowtie2</code>), indexed (<code>alignment::samtools_index_sorted</code>), statted (<code>alignment::samtools_stats_sorted</code>), and marked (<code>alignment::picard_markduplicates</code> → <code>alignment::samtools_index_markdup</code>); UMI mode uses <code>alignment::bam_dedup_genome_umitools</code> / <code>alignment::bam_dedup_genome_umicollapse</code>.</p>
<p><strong>5. Quantification</strong> — <code>quantification::salmon_quant</code> quantifies the STAR transcriptome BAM; <code>quantification::tx2gene</code> → <code>quantification::tximport</code> → <code>quantification::summarizedexperiment</code> merge to RDS objects; <code>quantification::stringtie</code> assembles reference transcripts. RSEM (<code>quantification::rsem_calculateexpression</code> → <code>quantification::rsem_merge_counts</code>) and pseudo-alignment (<code>quantification::salmon_quant_pseudo</code> / <code>quantification::kallisto_quant_pseudo</code>) routes mirror it, each ending in a DESeq2 QC (<code>quantification::deseq2_qc</code>, <code>quantification::deseq2_qc_rsem</code>, <code>quantification::deseq2_qc_pseudo</code>).</p>
<p><strong>6. BAM QC and tracks</strong> — <code>bam_qc::featurecounts</code> counts reads (<code>bam_qc::biotype_multiqc</code> table); the RSeQC suite (<code>bam_qc::rseqc_infer_experiment</code>, <code>bam_qc::rseqc_read_distribution</code>), <code>bam_qc::dupradar</code> and <code>bam_qc::samtools_sort_qualimap</code> → <code>bam_qc::qualimap_rnaseq</code> profile the BAM; <code>bigwig::genomecov_fw</code> / <code>bigwig::genomecov_rev</code> / <code>bigwig::genomecov_combined</code> become the <code>bigwig::bigwig_fw</code> / <code>bigwig::bigwig_rev</code> / <code>bigwig::bigwig_combined</code> tracks.</p>
<p><strong>7. Reporting</strong> — <code>multiqc_custom_content</code> builds fail_trimmed/fail_mapped tables and strand-check JSONs; <code>multiqc</code> aggregates everything into one report.</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-rnaseq+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-rnaseq
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-rnaseq` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-rnaseq@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-rnaseq` clones the repo into `./oxo-flow-rnaseq`, then `oxo-flow dry-run oxo-flow-rnaseq/main.oxoflow` previews it. If `./oxo-flow-rnaseq` already exists, reuse it and run only the dry-run command.


The default config ships with `test/fixtures/` so the plan previews with no data; a real run needs your reads plus the reference artifacts under Requirements (STAR index, GTF, transcriptome, gene BED, chrom.sizes). Preview first: `oxo-flow dry-run oxo-flow-rnaseq/main.oxoflow --samples first:1`.

## Installation

**Engine.** oxo-flow >= 0.36.1

**Toolchain.** conda envs — pinned (envs/*.yaml, versions pinned to the upstream nf-core/rnaseq 3.28.0 module environments; requires conda or mamba)

**Requirements.**

- paired-end FASTQ reads: reads_dir/<sample>_R1.fastq.gz + _R2.fastq.gz, cohort declared in [[sample_groups]]
- reference genome FASTA (uncompressed)
- gene annotation GTF
- transcriptome FASTA (Salmon alignment-mode quant + the bowtie2/salmon/kallisto index builders); empty config key = derived from fasta + gtf by prepare_genome::transcript_fasta (RSEM)
- 12-column gene BED (RSeQC input); empty config key = derived from the GTF by prepare_genome::gene_bed (ea-utils gtf2bed)
- UCSC chrom.sizes file; empty config key = derived from the fasta by prepare_genome::chrom_sizes (samtools faidx)
- branch indexes (STAR / HISAT2 / RSEM / Salmon / Bowtie2 / Kallisto) are auto-built by when-gated builder rules from the configured reference artifacts (STAR from processed genome.fa + gtf.processed.gtf, including additional_fasta transgenes) when the config key is empty; alternatively set config.star_index / hisat2_index / rsem_index / salmon_index / bowtie2_index / kallisto_index to your own index directories
- compute: up to 12 CPUs / 200 GB per rule (UMI dedup); STAR align 12 CPUs / 72 GB; most rules run on 6 CPUs / 36 GB or 1 CPU / 6 GB
- conda or mamba to create the pinned per-rule environments (envs/)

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-rnaseq
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-rnaseq
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-rnaseq key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy aligner = value" aria-label="Copy aligner = star_salmon to clipboard" data-copy="aligner = star_salmon">aligner</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>star_salmon</code></td>
<td class="ox-p-desc">Aligner selector (upstream: --aligner). The port supports the upstream<br>default &#x27;star_salmon&#x27; plus the non-default branches (star_rsem, hisat2,<br>bowtie2_salmon); all downstream results paths follow<br>{config.out_dir}/{config.aligner}/... exactly like upstream&#x27;s<br>params.aligner-based publishDirs. bowtie2_salmon maps reads to the<br>transcriptome with Bowtie2 and quantifies the orig_bam with Salmon<br>(upstream ALIGN_BOWTIE2 -&gt; QUANTIFY_BAM_SALMON).<br><span class="ox-param-usedby">used by <code>96</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bbsplit_fasta_list = value" aria-label="Copy bbsplit_fasta_list =  to clipboard" data-copy="bbsplit_fasta_list = ">bbsplit_fasta_list</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">BBSplit genome filtering (upstream: --skip_bbsplit / --bbsplit_fasta_list /<br>--save_bbsplit_reads; same defaults). bbsplit_fasta_list is a 2-column CSV<br>(short_name,path_to_fasta) plus the primary genome in config.fasta.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bbsplit_index = value" aria-label="Copy bbsplit_index =  to clipboard" data-copy="bbsplit_index = ">bbsplit_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Non-default alignment branches (upstream: --aligner / --skip_alignment /<br>--rsem_index / --hisat2_index / --salmon_index / --bbsplit_index /<br>--sortmerna_index). Empty index keys are auto-built by when-gated builder<br>rules in modules/alignment.oxoflow / quantification.oxoflow from the<br>shipped fixtures when the branch is enabled (like star_index); a<br>user-supplied path is symlinked in instead.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bowtie2_index = value" aria-label="Copy bowtie2_index =  to clipboard" data-copy="bowtie2_index = ">bowtie2_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Non-default alignment branches (upstream: --aligner / --skip_alignment /<br>--rsem_index / --hisat2_index / --salmon_index / --bbsplit_index /<br>--sortmerna_index). Empty index keys are auto-built by when-gated builder<br>rules in modules/alignment.oxoflow / quantification.oxoflow from the<br>shipped fixtures when the branch is enabled (like star_index); a<br>user-supplied path is symlinked in instead.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy chrom_sizes = value" aria-label="Copy chrom_sizes = test/fixtures/reference/chrom_sizes.txt to clipboard" data-copy="chrom_sizes = test/fixtures/reference/chrom_sizes.txt">chrom_sizes</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/chrom_sizes.txt</code></td>
<td class="ox-p-desc">Reference artifacts (upstream: --fasta / --gtf / --gene_bed / --chrom_sizes<br>/ --transcript_fasta / STAR index). fasta and gtf are always inputs; the<br>other three are inputs by default but are DERIVED from fasta+gtf when the<br>key is empty (modules/prepare_genome.oxoflow mirrors upstream PREPARE_GENOME:<br>gene_bed via ea-utils gtf2bed, chrom_sizes via samtools faidx, transcript_fasta<br>via RSEM). The STAR index is an input (auto-built from the shipped fixture<br>genome by the [[references]] builder below when SAindex is missing).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy deseq2_vst = value" aria-label="Copy deseq2_vst = true to clipboard" data-copy="deseq2_vst = true">deseq2_vst</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">DESeq2 QC transform: variance stabilizing transformation (upstream<br>--deseq2_vst default true).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy extra_fqlint_args = value" aria-label="Copy extra_fqlint_args = --disable-validator P001 to clipboard" data-copy="extra_fqlint_args = --disable-validator P001">extra_fqlint_args</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>--disable-validator P001</code></td>
<td class="ox-p-desc">fq lint extra args (upstream: --extra_fqlint_args).<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fasta = value" aria-label="Copy fasta = test/fixtures/reference/genome.fa to clipboard" data-copy="fasta = test/fixtures/reference/genome.fa">fasta</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/genome.fa</code></td>
<td class="ox-p-desc">Reference artifacts (upstream: --fasta / --gtf / --gene_bed / --chrom_sizes<br>/ --transcript_fasta / STAR index). fasta and gtf are always inputs; the<br>other three are inputs by default but are DERIVED from fasta+gtf when the<br>key is empty (modules/prepare_genome.oxoflow mirrors upstream PREPARE_GENOME:<br>gene_bed via ea-utils gtf2bed, chrom_sizes via samtools faidx, transcript_fasta<br>via RSEM). The STAR index is an input (auto-built from the shipped fixture<br>genome by the [[references]] builder below when SAindex is missing).<br><span class="ox-param-usedby">used by <code>18</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy featurecounts_feature_type = value" aria-label="Copy featurecounts_feature_type = exon to clipboard" data-copy="featurecounts_feature_type = exon">featurecounts_feature_type</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>exon</code></td>
<td class="ox-p-desc">featureCounts settings (upstream params with the same defaults).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy featurecounts_group_type = value" aria-label="Copy featurecounts_group_type = gene_biotype to clipboard" data-copy="featurecounts_group_type = gene_biotype">featurecounts_group_type</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>gene_biotype</code></td>
<td class="ox-p-desc">featureCounts settings (upstream params with the same defaults).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gene_bed = value" aria-label="Copy gene_bed = test/fixtures/reference/gene.bed to clipboard" data-copy="gene_bed = test/fixtures/reference/gene.bed">gene_bed</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/gene.bed</code></td>
<td class="ox-p-desc">Reference artifacts (upstream: --fasta / --gtf / --gene_bed / --chrom_sizes<br>/ --transcript_fasta / STAR index). fasta and gtf are always inputs; the<br>other three are inputs by default but are DERIVED from fasta+gtf when the<br>key is empty (modules/prepare_genome.oxoflow mirrors upstream PREPARE_GENOME:<br>gene_bed via ea-utils gtf2bed, chrom_sizes via samtools faidx, transcript_fasta<br>via RSEM). The STAR index is an input (auto-built from the shipped fixture<br>genome by the [[references]] builder below when SAindex is missing).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtf = value" aria-label="Copy gtf = test/fixtures/reference/genes.gtf to clipboard" data-copy="gtf = test/fixtures/reference/genes.gtf">gtf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/genes.gtf</code></td>
<td class="ox-p-desc">Reference artifacts (upstream: --fasta / --gtf / --gene_bed / --chrom_sizes<br>/ --transcript_fasta / STAR index). fasta and gtf are always inputs; the<br>other three are inputs by default but are DERIVED from fasta+gtf when the<br>key is empty (modules/prepare_genome.oxoflow mirrors upstream PREPARE_GENOME:<br>gene_bed via ea-utils gtf2bed, chrom_sizes via samtools faidx, transcript_fasta<br>via RSEM). The STAR index is an input (auto-built from the shipped fixture<br>genome by the [[references]] builder below when SAindex is missing).<br><span class="ox-param-usedby">used by <code>31</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtf_extra_attributes = value" aria-label="Copy gtf_extra_attributes = gene_name to clipboard" data-copy="gtf_extra_attributes = gene_name">gtf_extra_attributes</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>gene_name</code></td>
<td class="ox-p-desc">tximport gene attributes (upstream: --gtf_group_features /<br>--gtf_extra_attributes; same defaults).<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtf_group_features = value" aria-label="Copy gtf_group_features = gene_id to clipboard" data-copy="gtf_group_features = gene_id">gtf_group_features</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>gene_id</code></td>
<td class="ox-p-desc">tximport gene attributes (upstream: --gtf_group_features /<br>--gtf_extra_attributes; same defaults).<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy hisat2_index = value" aria-label="Copy hisat2_index =  to clipboard" data-copy="hisat2_index = ">hisat2_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Non-default alignment branches (upstream: --aligner / --skip_alignment /<br>--rsem_index / --hisat2_index / --salmon_index / --bbsplit_index /<br>--sortmerna_index). Empty index keys are auto-built by when-gated builder<br>rules in modules/alignment.oxoflow / quantification.oxoflow from the<br>shipped fixtures when the branch is enabled (like star_index); a<br>user-supplied path is symlinked in instead.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy kallisto_index = value" aria-label="Copy kallisto_index =  to clipboard" data-copy="kallisto_index = ">kallisto_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Pseudo-alignment (upstream: --pseudo_aligner, &#x27;salmon&#x27; or &#x27;kallisto&#x27;;<br>default null = alignment-mode Salmon only). Both aligners are ported; the<br>index builders are when-gated on this key (salmon_index / kallisto_index<br>short-circuit with a user-supplied path). pseudo_aligner_kmer_size is the<br>upstream KALLISTO_INDEX -k default (31).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy min_mapped_reads = value" aria-label="Copy min_mapped_reads = 5 to clipboard" data-copy="min_mapped_reads = 5">min_mapped_reads</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>5</code></td>
<td class="ox-p-desc">Thresholds (upstream params with the same defaults).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy min_trimmed_reads = value" aria-label="Copy min_trimmed_reads = 10000 to clipboard" data-copy="min_trimmed_reads = 10000">min_trimmed_reads</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>10000</code></td>
<td class="ox-p-desc">Thresholds (upstream params with the same defaults).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy out_dir = value" aria-label="Copy out_dir = results to clipboard" data-copy="out_dir = results">out_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>results</code></td>
<td class="ox-p-desc">Output directory (upstream: --outdir).<br><span class="ox-param-usedby">used by <code>135</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy pseudo_aligner = value" aria-label="Copy pseudo_aligner =  to clipboard" data-copy="pseudo_aligner = ">pseudo_aligner</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Pseudo-alignment (upstream: --pseudo_aligner, &#x27;salmon&#x27; or &#x27;kallisto&#x27;;<br>default null = alignment-mode Salmon only). Both aligners are ported; the<br>index builders are when-gated on this key (salmon_index / kallisto_index<br>short-circuit with a user-supplied path). pseudo_aligner_kmer_size is the<br>upstream KALLISTO_INDEX -k default (31).<br><span class="ox-param-usedby">used by <code>16</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy pseudo_aligner_kmer_size = value" aria-label="Copy pseudo_aligner_kmer_size = 31 to clipboard" data-copy="pseudo_aligner_kmer_size = 31">pseudo_aligner_kmer_size</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>31</code></td>
<td class="ox-p-desc">Pseudo-alignment (upstream: --pseudo_aligner, &#x27;salmon&#x27; or &#x27;kallisto&#x27;;<br>default null = alignment-mode Salmon only). Both aligners are ported; the<br>index builders are when-gated on this key (salmon_index / kallisto_index<br>short-circuit with a user-supplied path). pseudo_aligner_kmer_size is the<br>upstream KALLISTO_INDEX -k default (31).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy reads_dir = value" aria-label="Copy reads_dir = test/fixtures/raw to clipboard" data-copy="reads_dir = test/fixtures/raw">reads_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/raw</code></td>
<td class="ox-p-desc">Input reads directory: reads_dir/&lt;sample&gt;_R1.fastq.gz + _R2.fastq.gz<br>(paired-end). The repo default ships the tiny committed fixtures; point<br>this at your data.<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy remove_ribo_rna = value" aria-label="Copy remove_ribo_rna = false to clipboard" data-copy="remove_ribo_rna = false">remove_ribo_rna</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Ribosomal RNA removal (upstream: --remove_ribo_rna / --ribo_removal_tool /<br>--ribo_database_manifest / --save_non_ribo_reads; same defaults). The<br>manifest is one fasta path per line; .gz entries are gunzipped before use.<br><span class="ox-param-usedby">used by <code>38</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ribo_database_manifest = value" aria-label="Copy ribo_database_manifest = assets/rrna-db-defaults.txt to clipboard" data-copy="ribo_database_manifest = assets/rrna-db-defaults.txt">ribo_database_manifest</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>assets/rrna-db-defaults.txt</code></td>
<td class="ox-p-desc">Ribosomal RNA removal (upstream: --remove_ribo_rna / --ribo_removal_tool /<br>--ribo_database_manifest / --save_non_ribo_reads; same defaults). The<br>manifest is one fasta path per line; .gz entries are gunzipped before use.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ribo_removal_tool = value" aria-label="Copy ribo_removal_tool = sortmerna to clipboard" data-copy="ribo_removal_tool = sortmerna">ribo_removal_tool</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>sortmerna</code></td>
<td class="ox-p-desc">Ribosomal RNA removal (upstream: --remove_ribo_rna / --ribo_removal_tool /<br>--ribo_database_manifest / --save_non_ribo_reads; same defaults). The<br>manifest is one fasta path per line; .gz entries are gunzipped before use.<br><span class="ox-param-usedby">used by <code>25</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rsem_index = value" aria-label="Copy rsem_index =  to clipboard" data-copy="rsem_index = ">rsem_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Non-default alignment branches (upstream: --aligner / --skip_alignment /<br>--rsem_index / --hisat2_index / --salmon_index / --bbsplit_index /<br>--sortmerna_index). Empty index keys are auto-built by when-gated builder<br>rules in modules/alignment.oxoflow / quantification.oxoflow from the<br>shipped fixtures when the branch is enabled (like star_index); a<br>user-supplied path is symlinked in instead.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy salmon_index = value" aria-label="Copy salmon_index =  to clipboard" data-copy="salmon_index = ">salmon_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Non-default alignment branches (upstream: --aligner / --skip_alignment /<br>--rsem_index / --hisat2_index / --salmon_index / --bbsplit_index /<br>--sortmerna_index). Empty index keys are auto-built by when-gated builder<br>rules in modules/alignment.oxoflow / quantification.oxoflow from the<br>shipped fixtures when the branch is enabled (like star_index); a<br>user-supplied path is symlinked in instead.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy salmon_quant_libtype = value" aria-label="Copy salmon_quant_libtype =  to clipboard" data-copy="salmon_quant_libtype = ">salmon_quant_libtype</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Salmon quantification (upstream default path, alignment mode on the STAR<br>toTranscriptome BAM). --libType is derived from config.strandedness<br>(forward -&gt; ISF, reverse -&gt; ISR, unstranded -&gt; IU); set<br>salmon_quant_libtype to override (e.g. &quot;A&quot; for auto-detection).<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy save_align_intermeds = value" aria-label="Copy save_align_intermeds = false to clipboard" data-copy="save_align_intermeds = false">save_align_intermeds</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Publication controls (upstream: --save_trimmed / --save_align_intermeds).<br>The port keeps trimmed FASTQs and intermediate BAMs at results/ paths<br>regardless (they double as checkpoints); these keys are accepted for<br>upstream parity and reserved for future use.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy save_bbsplit_reads = value" aria-label="Copy save_bbsplit_reads = false to clipboard" data-copy="save_bbsplit_reads = false">save_bbsplit_reads</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">BBSplit genome filtering (upstream: --skip_bbsplit / --bbsplit_fasta_list /<br>--save_bbsplit_reads; same defaults). bbsplit_fasta_list is a 2-column CSV<br>(short_name,path_to_fasta) plus the primary genome in config.fasta.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy save_non_ribo_reads = value" aria-label="Copy save_non_ribo_reads = false to clipboard" data-copy="save_non_ribo_reads = false">save_non_ribo_reads</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Ribosomal RNA removal (upstream: --remove_ribo_rna / --ribo_removal_tool /<br>--ribo_database_manifest / --save_non_ribo_reads; same defaults). The<br>manifest is one fasta path per line; .gz entries are gunzipped before use.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy save_trimmed = value" aria-label="Copy save_trimmed = false to clipboard" data-copy="save_trimmed = false">save_trimmed</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Publication controls (upstream: --save_trimmed / --save_align_intermeds).<br>The port keeps trimmed FASTQs and intermediate BAMs at results/ paths<br>regardless (they double as checkpoints); these keys are accepted for<br>upstream parity and reserved for future use.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy save_umi_intermeds = value" aria-label="Copy save_umi_intermeds = false to clipboard" data-copy="save_umi_intermeds = false">save_umi_intermeds</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Empty = no --umi-separator flag (upstream default null).<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_alignment = value" aria-label="Copy skip_alignment = false to clipboard" data-copy="skip_alignment = false">skip_alignment</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Non-default alignment branches (upstream: --aligner / --skip_alignment /<br>--rsem_index / --hisat2_index / --salmon_index / --bbsplit_index /<br>--sortmerna_index). Empty index keys are auto-built by when-gated builder<br>rules in modules/alignment.oxoflow / quantification.oxoflow from the<br>shipped fixtures when the branch is enabled (like star_index); a<br>user-supplied path is symlinked in instead.<br><span class="ox-param-usedby">used by <code>61</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_bbsplit = value" aria-label="Copy skip_bbsplit = true to clipboard" data-copy="skip_bbsplit = true">skip_bbsplit</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">BBSplit genome filtering (upstream: --skip_bbsplit / --bbsplit_fasta_list /<br>--save_bbsplit_reads; same defaults). bbsplit_fasta_list is a 2-column CSV<br>(short_name,path_to_fasta) plus the primary genome in config.fasta.<br><span class="ox-param-usedby">used by <code>20</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_bigwig = value" aria-label="Copy skip_bigwig = false to clipboard" data-copy="skip_bigwig = false">skip_bigwig</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_linting / --skip_trimming /<br>--skip_markduplicates / --skip_qc / --skip_bigwig). Same defaults as<br>upstream. NOTE: skip_trimming=true and skip_markduplicates=true break the<br>downstream chain (trimmed reads / markdup BAM are inputs of later rules);<br>unlike upstream there is no per-branch rewire, see README fidelity table.<br><span class="ox-param-usedby">used by <code>10</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_deseq2_qc = value" aria-label="Copy skip_deseq2_qc = false to clipboard" data-copy="skip_deseq2_qc = false">skip_deseq2_qc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">DESeq2 sample-level QC (PCA / sample distances / size factors; upstream<br>default path, runs on salmon.merged.gene_counts_length_scaled.tsv).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_fastqc = value" aria-label="Copy skip_fastqc = false to clipboard" data-copy="skip_fastqc = false">skip_fastqc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_linting / --skip_trimming /<br>--skip_markduplicates / --skip_qc / --skip_bigwig). Same defaults as<br>upstream. NOTE: skip_trimming=true and skip_markduplicates=true break the<br>downstream chain (trimmed reads / markdup BAM are inputs of later rules);<br>unlike upstream there is no per-branch rewire, see README fidelity table.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_linting = value" aria-label="Copy skip_linting = false to clipboard" data-copy="skip_linting = false">skip_linting</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_linting / --skip_trimming /<br>--skip_markduplicates / --skip_qc / --skip_bigwig). Same defaults as<br>upstream. NOTE: skip_trimming=true and skip_markduplicates=true break the<br>downstream chain (trimmed reads / markdup BAM are inputs of later rules);<br>unlike upstream there is no per-branch rewire, see README fidelity table.<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_markduplicates = value" aria-label="Copy skip_markduplicates = false to clipboard" data-copy="skip_markduplicates = false">skip_markduplicates</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_linting / --skip_trimming /<br>--skip_markduplicates / --skip_qc / --skip_bigwig). Same defaults as<br>upstream. NOTE: skip_trimming=true and skip_markduplicates=true break the<br>downstream chain (trimmed reads / markdup BAM are inputs of later rules);<br>unlike upstream there is no per-branch rewire, see README fidelity table.<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_pseudo_alignment = value" aria-label="Copy skip_pseudo_alignment = false to clipboard" data-copy="skip_pseudo_alignment = false">skip_pseudo_alignment</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Pseudo-alignment (upstream: --pseudo_aligner, &#x27;salmon&#x27; or &#x27;kallisto&#x27;;<br>default null = alignment-mode Salmon only). Both aligners are ported; the<br>index builders are when-gated on this key (salmon_index / kallisto_index<br>short-circuit with a user-supplied path). pseudo_aligner_kmer_size is the<br>upstream KALLISTO_INDEX -k default (31).<br><span class="ox-param-usedby">used by <code>15</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_qc = value" aria-label="Copy skip_qc = false to clipboard" data-copy="skip_qc = false">skip_qc</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_linting / --skip_trimming /<br>--skip_markduplicates / --skip_qc / --skip_bigwig). Same defaults as<br>upstream. NOTE: skip_trimming=true and skip_markduplicates=true break the<br>downstream chain (trimmed reads / markdup BAM are inputs of later rules);<br>unlike upstream there is no per-branch rewire, see README fidelity table.<br><span class="ox-param-usedby">used by <code>16</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_quantification_merge = value" aria-label="Copy skip_quantification_merge = false to clipboard" data-copy="skip_quantification_merge = false">skip_quantification_merge</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Cross-sample tximport merge + SummarizedExperiment RDS objects.<br><span class="ox-param-usedby">used by <code>10</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_stringtie = value" aria-label="Copy skip_stringtie = false to clipboard" data-copy="skip_stringtie = false">skip_stringtie</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">StringTie reference-guided assembly/quantification (-G gtf, -e, ballgown).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_trimming = value" aria-label="Copy skip_trimming = false to clipboard" data-copy="skip_trimming = false">skip_trimming</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip options (upstream: --skip_fastqc / --skip_linting / --skip_trimming /<br>--skip_markduplicates / --skip_qc / --skip_bigwig). Same defaults as<br>upstream. NOTE: skip_trimming=true and skip_markduplicates=true break the<br>downstream chain (trimmed reads / markdup BAM are inputs of later rules);<br>unlike upstream there is no per-branch rewire, see README fidelity table.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_umi_extract = value" aria-label="Copy skip_umi_extract = false to clipboard" data-copy="skip_umi_extract = false">skip_umi_extract</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">UMI handling (upstream: --with_umi / --skip_umi_extract / --umi_dedup_tool /<br>--umitools_* / --umi_discard_read / --save_umi_intermeds; same defaults).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sortmerna_index = value" aria-label="Copy sortmerna_index =  to clipboard" data-copy="sortmerna_index = ">sortmerna_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Non-default alignment branches (upstream: --aligner / --skip_alignment /<br>--rsem_index / --hisat2_index / --salmon_index / --bbsplit_index /<br>--sortmerna_index). Empty index keys are auto-built by when-gated builder<br>rules in modules/alignment.oxoflow / quantification.oxoflow from the<br>shipped fixtures when the branch is enabled (like star_index); a<br>user-supplied path is symlinked in instead.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy star_index = value" aria-label="Copy star_index = test/fixtures/reference/star_index to clipboard" data-copy="star_index = test/fixtures/reference/star_index">star_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/star_index</code></td>
<td class="ox-p-desc">Reference artifacts (upstream: --fasta / --gtf / --gene_bed / --chrom_sizes<br>/ --transcript_fasta / STAR index). fasta and gtf are always inputs; the<br>other three are inputs by default but are DERIVED from fasta+gtf when the<br>key is empty (modules/prepare_genome.oxoflow mirrors upstream PREPARE_GENOME:<br>gene_bed via ea-utils gtf2bed, chrom_sizes via samtools faidx, transcript_fasta<br>via RSEM). The STAR index is an input (auto-built from the shipped fixture<br>genome by the [[references]] builder below when SAindex is missing).<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy stranded_threshold = value" aria-label="Copy stranded_threshold = 0.8 to clipboard" data-copy="stranded_threshold = 0.8">stranded_threshold</button></td>
<td class="ox-p-t"><code>float</code></td>
<td class="ox-p-d"><code>0.8</code></td>
<td class="ox-p-desc">Thresholds (upstream params with the same defaults).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy strandedness = value" aria-label="Copy strandedness = unstranded to clipboard" data-copy="strandedness = unstranded">strandedness</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>unstranded</code></td>
<td class="ox-p-desc">Library strandedness. Upstream reads this per-sample from the samplesheet<br>(&#x27;auto&#x27; supported); the port is pipeline-level and supports the three<br>explicit values only. Used by featureCounts (-s), Qualimap (-p), dupRadar<br>and the forward/reverse bigWig gates.<br><span class="ox-param-usedby">used by <code>28</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy transcript_fasta = value" aria-label="Copy transcript_fasta = test/fixtures/reference/transcripts.fa to clipboard" data-copy="transcript_fasta = test/fixtures/reference/transcripts.fa">transcript_fasta</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/transcripts.fa</code></td>
<td class="ox-p-desc">Reference artifacts (upstream: --fasta / --gtf / --gene_bed / --chrom_sizes<br>/ --transcript_fasta / STAR index). fasta and gtf are always inputs; the<br>other three are inputs by default but are DERIVED from fasta+gtf when the<br>key is empty (modules/prepare_genome.oxoflow mirrors upstream PREPARE_GENOME:<br>gene_bed via ea-utils gtf2bed, chrom_sizes via samtools faidx, transcript_fasta<br>via RSEM). The STAR index is an input (auto-built from the shipped fixture<br>genome by the [[references]] builder below when SAindex is missing).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy umi_dedup_tool = value" aria-label="Copy umi_dedup_tool = umitools to clipboard" data-copy="umi_dedup_tool = umitools">umi_dedup_tool</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>umitools</code></td>
<td class="ox-p-desc">UMI handling (upstream: --with_umi / --skip_umi_extract / --umi_dedup_tool /<br>--umitools_* / --umi_discard_read / --save_umi_intermeds; same defaults).<br><span class="ox-param-usedby">used by <code>14</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy umi_discard_read = value" aria-label="Copy umi_discard_read = 0 to clipboard" data-copy="umi_discard_read = 0">umi_discard_read</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">Empty = no --umi-separator flag (upstream default null).<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy umitools_dedup_primary_only = value" aria-label="Copy umitools_dedup_primary_only = false to clipboard" data-copy="umitools_dedup_primary_only = false">umitools_dedup_primary_only</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">UMI handling (upstream: --with_umi / --skip_umi_extract / --umi_dedup_tool /<br>--umitools_* / --umi_discard_read / --save_umi_intermeds; same defaults).<br><span class="ox-param-usedby">used by <code>12</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy umitools_dedup_stats = value" aria-label="Copy umitools_dedup_stats = false to clipboard" data-copy="umitools_dedup_stats = false">umitools_dedup_stats</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">UMI handling (upstream: --with_umi / --skip_umi_extract / --umi_dedup_tool /<br>--umitools_* / --umi_discard_read / --save_umi_intermeds; same defaults).<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy umitools_grouping_method = value" aria-label="Copy umitools_grouping_method = directional to clipboard" data-copy="umitools_grouping_method = directional">umitools_grouping_method</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>directional</code></td>
<td class="ox-p-desc">UMI handling (upstream: --with_umi / --skip_umi_extract / --umi_dedup_tool /<br>--umitools_* / --umi_discard_read / --save_umi_intermeds; same defaults).<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy umitools_umi_separator = value" aria-label="Copy umitools_umi_separator =  to clipboard" data-copy="umitools_umi_separator = ">umitools_umi_separator</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Empty = no --umi-separator flag (upstream default null).<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy unstranded_threshold = value" aria-label="Copy unstranded_threshold = 0.1 to clipboard" data-copy="unstranded_threshold = 0.1">unstranded_threshold</button></td>
<td class="ox-p-t"><code>float</code></td>
<td class="ox-p-d"><code>0.1</code></td>
<td class="ox-p-desc">Thresholds (upstream params with the same defaults).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy with_umi = value" aria-label="Copy with_umi = false to clipboard" data-copy="with_umi = false">with_umi</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">UMI handling (upstream: --with_umi / --skip_umi_extract / --umi_dedup_tool /<br>--umitools_* / --umi_discard_read / --save_umi_intermeds; same defaults).<br><span class="ox-param-usedby">used by <code>38</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view">
<summary>Exact rule DAG (multi-route truth — operational view)</summary>
<div class="ox-dag-card ox-dag-card--wide">
<a href="/assets/dag/oxo-flow-rnaseq-rules.svg?v=afa13aece8" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-rnaseq-rules.svg?v=afa13aece8" alt="oxo-flow-rnaseq rule-level detail" loading="lazy"></a>
</div>
</details>
<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card" markdown="1">

<a href="/assets/dag/oxo-flow-rnaseq.svg?v=f462a4c466" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-rnaseq.svg?v=f462a4c466" alt="oxo-flow-rnaseq pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-rnaseq — End-to-end bulk RNA-seq analysis for paired-end reads: fq lint and FastQC raw-read QC, TrimGalore adapter/quality trimming (including the UMI-extraction path), STAR, HISAT2 and Bowtie2-transcriptome (bowtie2_salmon) alignment with the BBSplit / SortMeRNA / Bowtie2 / Ribodetector rRNA-filtered read variants, Picard MarkDuplicates or UMI-tools / UMICollapse dedup (genome and transcriptome chains), Salmon quantification in alignment mode (STAR and Bowtie2 orig_bams, raw and UMI-prepared) and pseudo-alignment mode (Salmon or Kallisto), RSEM alignment-mode quantification with per-sample results and merged count tables, tximport-merged gene/transcript count tables with SummarizedExperiment R objects, StringTie reference-guided assembly and quantification, featureCounts gene counts with biotype tables, RSeQC / dupRadar / Qualimap QC, DESeq2 sample-level QC (PCA, sample distances, size factors) per quantification branch, strand-specific bigWig tracks, and one final MultiQC report with the nf-core/rnaseq custom content (fail_trimmed / fail_mapped tables, strandedness checks, software versions).</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- bam_dedup_genome_umicollapse
- bam_dedup_genome_umitools
- bam_dedup_genome_umitools_primary
- bam_dedup_genome_umitools_primary_stats
- bam_dedup_genome_umitools_stats
- bam_dedup_transcriptome_umicollapse
- bam_dedup_transcriptome_umitools
- bam_dedup_transcriptome_umitools_primary
- bam_dedup_transcriptome_umitools_primary_stats
- bam_dedup_transcriptome_umitools_stats
- bam_sort_transcriptome
- bam_sort_transcriptome_bowtie2
- bbsplit
- bbsplit_index
- bbsplit_index_path_guard
- bedclip_combined
- bedclip_fw
- bedclip_rev
- bigwig_combined
- bigwig_fw
- bigwig_rev
- biotype_multiqc
- bowtie2_align
- bowtie2_align_bbsplit
- bowtie2_align_bowtie2
- bowtie2_align_ribodetector
- bowtie2_align_rrna
- bowtie2_align_rrna_bbsplit
- bowtie2_align_sortmerna
- bowtie2_index
- bowtie2_index_path_guard
- bowtie2_rrna_index
- bracken
- cat_reads
- chrom_sizes
- chrom_sizes_path_guard
- deseq2_qc
- deseq2_qc_pseudo
- deseq2_qc_rsem
- dupradar
- fa_additional
- fa_gunzip
- fastqc_filtered_bbsplit
- fastqc_filtered_bowtie2
- fastqc_filtered_ribodetector
- fastqc_filtered_sortmerna
- fastqc_raw
- featurecounts
- fq_lint_bbsplit
- fq_lint_raw
- fq_lint_rrna_bowtie2
- fq_lint_rrna_ribodetector
- fq_lint_rrna_sortmerna
- fq_lint_trimmed
- gene_bed
- gene_bed_path_guard
- genomecov_combined
- genomecov_fw
- genomecov_rev
- gffread_gtf
- gtf_additional
- gtf_filter
- gtf_filter_pass
- gtf_gunzip
- gtf_pass
- hisat2_align
- hisat2_align_bbsplit
- hisat2_align_bowtie2
- hisat2_align_ribodetector
- hisat2_align_sortmerna
- hisat2_index
- hisat2_index_path_guard
- hisat2_splicesites
- kallisto_index
- kallisto_index_path_guard
- kallisto_quant_pseudo
- kallisto_quant_pseudo_bbsplit
- kallisto_quant_pseudo_bowtie2
- kallisto_quant_pseudo_ribodetector
- kallisto_quant_pseudo_sortmerna
- kraken2
- markdup_skip_passthrough
- multiqc
- multiqc_custom_content
- multiqc_pseudo
- picard_markduplicates
- qualimap_rnaseq
- ribodetector
- ribodetector_bbsplit
- rrna_fastas_prepare
- rsem_calculateexpression
- rsem_calculateexpression_umi
- rsem_index
- rsem_index_path_guard
- rsem_merge_counts
- rseqc_bam_stat
- rseqc_infer_experiment
- rseqc_inner_distance
- rseqc_junction_annotation
- rseqc_junction_saturation
- rseqc_read_distribution
- rseqc_read_duplication
- salmon_index
- salmon_index_path_guard
- salmon_quant
- salmon_quant_bowtie2
- salmon_quant_pseudo
- salmon_quant_pseudo_bbsplit
- salmon_quant_pseudo_bowtie2
- salmon_quant_pseudo_ribodetector
- salmon_quant_pseudo_sortmerna
- salmon_quant_umi
- samtools_fastq_rrna
- samtools_flagstat_dedup
- samtools_flagstat_markdup
- samtools_flagstat_sorted
- samtools_flagstat_transcriptome_dedup
- samtools_idxstats_dedup
- samtools_idxstats_markdup
- samtools_idxstats_sorted
- samtools_idxstats_transcriptome_dedup
- samtools_index_dedup
- samtools_index_markdup
- samtools_index_primary
- samtools_index_primary_transcriptome
- samtools_index_sorted
- samtools_sort
- samtools_sort_bowtie2
- samtools_sort_hisat2
- samtools_sort_name_transcriptome
- samtools_sort_qualimap
- samtools_stats_dedup
- samtools_stats_markdup
- samtools_stats_sorted
- samtools_stats_transcriptome_dedup
- samtools_view_primary
- samtools_view_primary_transcriptome
- samtools_view_rrna
- seqkit_stats
- seqkit_stats_bbsplit
- sortmerna
- sortmerna_bbsplit
- sortmerna_index
- sortmerna_index_path_guard
- star_align
- star_align_bbsplit
- star_align_bowtie2
- star_align_ribodetector
- star_align_rsem
- star_align_rsem_bbsplit
- star_align_rsem_bowtie2
- star_align_rsem_ribodetector
- star_align_rsem_sortmerna
- star_align_sortmerna
- star_index
- star_index_path_guard
- strandedness_meta
- stringtie
- summarizedexperiment
- summarizedexperiment_pseudo
- summarizedexperiment_rsem
- sylph_profile
- sylphtax_taxprof
- transcript_fasta
- transcript_fasta_path_guard
- trim_skip_passthrough
- trim_skip_passthrough_umi
- trimgalore
- trimgalore_umi
- tx2gene
- tx2gene_pseudo
- tx2gene_rsem
- tximport
- tximport_pseudo
- tximport_rsem
- umitools_extract_umis
- umitools_prepareforrsem

**Excluded**

- chain-wide per-sample min_trimmed_reads drop (alignment, quantification and downstream steps remain scheduled for samples below the threshold; only the fastqc_filtered_* QC rules gate on the active filtered-read source R2 count via reads_count >= config.min_trimmed_reads, bypassed under skip_trimming, see README fidelity row 5)
- auto strandedness inference without a [workflow] metadata_file column (no Salmon --libType A inference run; auto/empty cells fall back to config.strandedness, unresolved auto/empty uses the unstranded else-branch, and the MultiQC strand check compares each sample's resolved effective value, see README fidelity row 1)
- umi_discard_read 1/2 (upstream UMITOOLS_EXTRACT read-discard option that drops R1 or R2 after UMI extraction; this paired-end port fails closed for non-zero values instead of dropping a mate, see README fidelity row 15)
- --use_gpu_ribodetector flag (the port always runs ribodetector_cpu, see README fidelity row 29)
- contaminant_screening_input = unmapped (upstream STAR Unmapped.out reads; the port reads post-trim reads via contaminant_screening_input = trimmed and fails closed on other values, see README fidelity row 30)

## Live-test profile

The live bench profile supplies a pre-built STAR index through the star_index config key (the workflow's [[references]] STAR builder only builds from the shipped fixture paths; real-data runs pre-build the index). The shipped default strandedness is unstranded, unlike upstream nf-core/rnaseq's automatic inference (auto): strand-specific libraries need strandedness=forward|reverse or a metadata_file strandedness column. The 2026-11-20/21 re-port to upstream 3.28.0 is validate/lint/dry-run green; historical live-verified runs (2026-08-27, engine 0.15.0) predate that re-port and the badge rests at Verified until the bench re-confirms.

**Profile overrides**

- star_index=… (pre-built STAR index directory supplied by the bench profile)

**Not exercised by the live run**

- upstream auto strandedness inference without a metadata_file column (auto/empty falls back to config.strandedness)
- gated branches off by default: UMI, pseudo-alignment (salmon/kallisto), RSEM/HISAT2/bowtie2_salmon, rRNA-removal variants, contaminant screening
- current 3.28.0 surface live re-verification (historical live runs predate the re-port)

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-rnaseq/blob/b3a140831f90500c4eec8aa6e3ba06a105511d90/README.md#running-on-your-own-data).

## Fidelity

Commands mirror the upstream modules byte-for-byte under default parameters
(flag-for-flag, including upstream quirks such as `samtools stats` receiving
the `.bai` as a positional argument and RSeQC's stdout redirections). Upstream
process labels are reproduced as `[rules.resources]`. Every tool is pinned to
the exact upstream conda version (see `envs/`).

Known, documented deviations:

| # | upstream (3.26.0) | port | reason |
|---|---|---|---|
| 1 | Per-sample strandedness from the samplesheet (`auto` supported) | Ported via a `metadata_file` `strandedness` column: `forward` / `reverse` / `unstranded` resolve per sample, empty / `auto` / missing cells fall back to `config.strandedness`, bigWig FW/REV rules prune per sample at plan time | `auto` resolves to the pipeline-level value instead of a Salmon `--libType A` inference run; runs without a `metadata_file` keep the previous single-config behavior |
| 2 | `PREPARE_GENOME` derives the reference artifacts (gene_bed via EAUTILS_GTF2BED, chrom_sizes via SAMTOOLS_FAIDX, transcript_fasta via RSEM_PREPAREREFERENCE) and builds the branch indexes (STAR / HISAT2 / RSEM / Salmon) | The artifact derivations are ported as `prepare_genome::gene_bed` / `chrom_sizes` / `transcript_fasta` builder rules (empty config key = derive from fasta + gtf like upstream; non-empty key = the user path is symlinked in); the index builders: STAR via the `[[references]]` builder, HISAT2 / RSEM / Salmon / Bowtie2 / Kallisto via when-gated builder rules | The GTF preprocessing chain is ported (CUSTOM_GTFFILTER with the upstream `filter_gtf_needed` gate, gffread GFF→GTF, additional_fasta transgenes, GENCODE preprocessing, `.gz` references — see `modules/prepare_genome.oxoflow`); fasta and gtf remain required inputs; user-supplied `bbsplit_index` / `sortmerna_index` paths are staged into the canonical dir like upstream `UNTAR_BBSPLIT_INDEX` / `UNTAR_SORTMERNA_INDEX` (`.tar.gz`/`.tgz`/`.tar` archives untarred, directories symlinked) |
| 3 | Non-default branches: `star_rsem`, `hisat2`, `bowtie2_salmon`, `--with_umi`, `--pseudo_aligner salmon`, `--pseudo_aligner kallisto` | Ported — see rows 16-27 for their deviations | RSEM runs in `--alignments` mode in every RSEM path, exactly like upstream (the nf-core `as_quantification` mode never existed in the rnaseq pipeline) |
| 4 | SALMON_QUANT (alignment mode) + CUSTOM_TX2GENE + TXIMETA_TXIMPORT + SUMMARIZEDEXPERIMENT_* — the default-path quantification chain | Ported as `quantification::salmon_quant` / `tx2gene` / `tximport` / `summarizedexperiment` | The upstream 4-process chain is mirrored as 4 rules; tx2gene runs on the first sample's quant dir (upstream `.first()`); the SE process runs twice (gene + transcript) inside one rule with the upstream `--assay_names` values |
| 5 | `min_trimmed_reads` gate drops failing samples from the downstream chain | The `fastqc_filtered_*` QC rules gate on the R2 trimmed-read count via `reads_count('{config.out_dir}/trimgalore/{sample}_trimmed_2_val_2.fq.gz') >= config.min_trimmed_reads` (matching the upstream drop filter `>=`); failing samples get their filtered-read QC skipped and the MultiQC fail_trimmed table is still produced | Requires oxo-flow >= 0.17.0. The port gates only the filtered-read QC steps — the upstream chain-wide per-sample drop (alignment, quantification and every other downstream step also excluded for failing samples) is data-dependent channel state and remains not ported; the fail_trimmed TSV keeps the upstream `n <= threshold` listing quirk (a sample exactly at the threshold passes the drop but is still listed) |
| 6 | `skip_trimming` / `skip_markduplicates` rewire the downstream inputs (QC runs on raw / sorted BAM) | `skip_trimming=true` / `skip_markduplicates=true` break the downstream chain (trimmed reads / markdup BAM are rule inputs) | oxo-flow inputs are static paths; use the defaults |
| 7 | `save_trimmed` / `save_align_intermeds` control publication; intermediates live in workdir | Trimmed FASTQs and intermediate BAMs are always kept at `results/` paths (they double as run checkpoints) | oxo-flow re-executes from declared outputs |
| 8 | RSeQC PDFs are published upstream: `*.pdf` outputs of RSEQC_JUNCTIONANNOTATION (`splice_events.pdf`, `splice_junction.pdf`), RSEQC_JUNCTIONSATURATION (`junctionSaturation_plot.pdf`), read_duplication and inner_distance — plus two zero-byte touch placeholders (`junction.pdf`, `events.pdf`) | The same PDFs are kept under `junction_annotation/pdf/`, `junction_saturation/pdf/`, `read_duplication/pdf/`, `inner_distance/pdf/` with `<id>.`-prefixed tool-native names (e.g. `<id>.splice_events.pdf`); the zero-byte `junction.pdf` / `events.pdf` touch placeholders are not produced. `junction_annotation` also publishes `bed/<id>.junction.Interact.bed` (upstream `interact_bed` emit) | Layout only — the published artifact set is the same; the touch placeholders are upstream artifacts MultiQC ignores |
| 9 | `BEDTOOLS_GENOMECOV_FW/REV` swap their prefixes between forward and reverse libraries | `genomecov_fw` always emits `<id>.forward` (strand `+`), `genomecov_rev` always `<id>.reverse` (strand `-`) | With pipeline-level strandedness both rules never run together; the published artifact set is identical |
| 10 | `workflow_summary_mqc.yaml` and `methods_description_mqc.yaml` MultiQC sections (Nextflow-param rendered) | Generated by `scripts/multiqc_custom_content.py` (`workflow_summary_mqc.yaml`, `methods_description_mqc.yaml`) | `paramsSummaryMap` runs only over params passed as `--config` CLI flags plus hardcoded port options (`strandedness`, `reads_dir`); Core group shows the engine version / command instead of Nextflow runtime info |
| 11 | Merged-mode software versions are runtime-collated from per-process `versions.yml` | Static `nf_core_rnaseq_software_mqc_versions.yml` pinned to the env versions | Tools are pinned in `envs/*.yaml`; there are no per-process version captures in oxo-flow |
| 12 | `CUSTOM_MULTIQCCUSTOMBIOTYPE` supports `--max_biotypes` via `ext.args` | Fixed at the upstream default `100` | The upstream pipeline never sets it |
| 13 | STRINGTIE_STRINGTIE (default path, runs on the markdup BAM with `-G gtf -e`) | Ported as `quantification::stringtie` (`--fr`/`--rf` from strandedness like upstream) | The `<id>.ballgown/` directory is moved into `results/` but is not declared as a rule output (upstream emits it) |
| 14 | DESEQ2_QC (default path, runs on `salmon.merged.gene_counts_length_scaled.tsv` with `--id_col 1 --sample_suffix '' --count_col 3`, `--vst TRUE` by default) | Ported as `quantification::deseq2_qc` with the upstream header sed (label `star_salmon`); the port script is byte-identical to upstream `bin/deseq2_qc.r` and the three args equal the script's defaults (upstream `conf/modules/deseq2_qc.config` passes them explicitly) | Blind design (`design=~1`, as upstream), with the upstream sample-name group decomposition (Group1/Group2 coldata columns split on `_` when the sample names decompose consistently) live in the byte-identical script; the `star_salmon.*_mqc.tsv` tables are kept in `results/` (upstream feeds them to MultiQC without publishing). Like `skip_qc` for the other QC files, `skip_deseq2_qc=true` / `skip_quantification_merge=true` leave the MultiQC rule's DESeq2 inputs missing — use the defaults |
| 15 | UMI extraction (`umitools`), BBSplit, SortMeRNA/Bowtie2/Ribodetector rRNA removal | Ported as when-gated rules (off by default, same gates as upstream: `with_umi` / `!skip_bbsplit` / `remove_ribo_rna` + `ribo_removal_tool`) | The four trimmed-read variants each feed the aligners, quantification and MultiQC exactly like upstream; `cat_fastq` multi-pair read merging is ported as `fastq_qc::cat_reads` (input_groups, single-pair samples pass through byte-identically). All three upstream `ribo_removal_tool` values are wired (row 29 for ribodetector) |
| 16 | UMI transcriptome intermediates are unpublished Nextflow work-dir files (`{id}.bam`, `{id}.sorted.bam`, `{id}.filtered.bam` from `bam_dedup_umi`'s SAMTOOLS_SORT / UMITOOLS_PREPAREFORRSEM) | Stable canonical names: `{sample}.transcriptome.sorted.bam` → `{sample}.umi_dedup.transcriptome.sorted.bam` → `{sample}.umi_dedup.transcriptome.bam` → `{sample}.umi_dedup.transcriptome.filtered.bam` | oxo-flow has no work dirs; every intermediate is a declared output. Published names are unchanged upstream (logs, stats, prepared BAM) |
| 17 | UMI dedup outputs are tool-specific upstream (`{prefix}.dedup.bam` from UMITOOLS_DEDUP, `{prefix}.UMICollapse.bam` from UMICOLLAPSE) | All four umitools variants and the umicollapse variant write the shared path `{sample}.markdup.sorted.bam` (exclusive when-gates; downstream rules resolve one path) | Duplicate-output exclusive-gate idiom — same published artifact set per config; the `.log` / `_UMICollapse.log` logs keep their tool-specific names |
| 18 | Transcriptome-side BAM stats (`samtools_stats` for `{prefix}.umi_dedup.transcriptome.sorted.bam`) | Only the dedup-side stats are ported (`{aligner}/samtools_stats/{sample}.umi_dedup.transcriptome.sorted.bam.{stats,flagstat,idxstats}`); the coordinate-sorted index + sort-side stats are not | Sort-side stats and the index are unpublished upstream unless `--save_umi_intermeds`; dedup-side stats publish unconditionally. MultiQC excludes the transcriptome stats upstream too (`bam_dedup_umi` never mixes them into `multiqc_files`) — the port mirrors that |
| 19 | `RSEM_PREPAREREFERENCE` emits `transcripts.fa` next to the index | The `rsem_index` builder does not emit it; the separate `prepare_genome::transcript_fasta` builder derives `reference/transcripts.fa` for the Salmon / bowtie2 / pseudo-alignment consumers (gated off the star_rsem branch) | Nothing in the RSEM chain consumes `transcripts.fa`; the align-mode RSEM input is the toTranscriptome BAM |
| 20 | `STAR_ALIGN` passes no `--limitBAMsortRAM` | The port adds `--limitBAMsortRAM $(( effective_memory_mb * 1000000 ))` | Without it STAR's 50 GB default sort-RAM cap can fail on small hosts; the value is derived from the rule's memory like every other engine resource |
| 21 | `HISAT2_EXTRACTSPLICESITES` names the splice-site file after the GTF (`{gtf.baseName}.splice_sites.txt`) | Fixed canonical path `reference/genes.splice_sites.txt` | The port's hisat2 index builder and align rules consume it; the align command's `--rna-strandness` is rendered via a shell branch (FR forward / RF reverse / omitted unstranded — same values as the upstream `meta.strandedness` branch) |
| 22 | `SALMON_QUANT` (alignment mode) runs without `--no-version-check` | The port adds `--no-version-check` | Pre-existing port-wide deviation kept for consistency across all salmon quant rules (bam / umi / pseudo) |
| 23 | RSEM tximport reads the flat per-sample `*.isoforms.results` files; `DESEQ2_QC_RSEM` passes `--id_col 1 --sample_suffix '' --count_col 3` via the rsem deseq2 config | `tx2gene_rsem` stages the first sample's `isoforms.results` into a flat dir (same first-sample semantics as the salmon tx2gene); `deseq2_qc_rsem` passes the three args explicitly | The args equal the port script defaults but are passed explicitly for parity; the flat staging preserves the upstream first-sample `.first()` semantics |
| 24 | `bowtie2_salmon` aligner: `BOWTIE2_ALIGN` (sort_bam=false → `samtools view` keeps the query-grouped orig_bam) → `BAM_SORT_STATS_SAMTOOLS` → `QUANTIFY_BAM_SALMON` on the orig_bam; the BAM-chain prefix is hardcoded `salmon.merged` | Ported as `alignment::bowtie2_index` + `bowtie2_align` (+3 read-source variants) + `samtools_sort_bowtie2`; `quantification::salmon_quant_bowtie2` quantifies the orig_bam (`-t transcript_fasta -a orig_bam`); tx2gene/tximport/SE/DESeq2 share the star_salmon rules via widened when-gates | The upstream `salmon.merged` prefix quirk is preserved (quantify_bam_salmon.config hardcodes it for both aligners); the UMI transcriptome chain (`bam_sort_transcriptome_bowtie2` → dedup → `salmon_quant_umi`) mirrors the STAR chain; the MultiQC fail_mapped table keeps the hardcoded `STAR uniquely mapped reads (%)` header with the percent parsed from `{id}.bowtie2.log` ("N% overall alignment rate") — an upstream quirk of multiqc_rnaseq |
| 25 | `kallisto` pseudo-aligner: `KALLISTO_INDEX` (`kallisto index -k 31 -i kallisto tx.fa`, process_medium) + `KALLISTO_QUANT` (process_high, `--gtf`, `--fr/--rf-stranded` from strandedness, `2> >(tee log)`) | Ported as `quantification::kallisto_index` + `kallisto_quant_pseudo` (+3 read-source variants) reusing the salmon pseudo branch's when gates; tx2gene/tximport/SE/DESeq2 pseudo rules are shared via widened when-gates with the tool label (`--quant-type`, MultiQC `KALLISTO DESeq2 ...` labels) | The port scripts (tx2gene.py / tximport.r) already handle kallisto (`abundance.tsv`, `dropInfReps=TRUE`); `-k` comes from `config.pseudo_aligner_kmer_size` (upstream default 31); extra_kallisto_quant_args stays at the upstream default (null) |
| 26 | `KALLISTO_QUANT` logs: upstream publishes the work-dir `{prefix}.log` (the `.run_info.json` and `.log` copies are unpublished, saveAs null) and feeds MultiQC from the work dir | The port declares `{pseudo_aligner}/<id>/kallisto_quant.log` as a rule output and stages it into MultiQC as `<id>.kallisto_quant.log` | oxo-flow has no work dirs, so the log must be a declared output to reach MultiQC; the MultiQC kallisto module matches by content ("[quant] finding pseudoalignments for the reads"), so the per-sample rename is safe |
| 27 | `DESEQ2_QC_PSEUDO` MultiQC labels come from `params.pseudo_aligner` (SALMON / KALLISTO) | The port derives the label from `config.pseudo_aligner` at render time (`tr [:lower:] [:upper:]`) | Config-derived label — same value as upstream's param-derived label |
| 28 | `PREPARE_GENOME` output (transgenes from `additional_fasta` included) feeds `STAR_GENOMEGENERATE`, so the upstream STAR index contains the transgene sequences | The `[[references]]` `star_index` builder in `main.oxoflow` builds from the raw fixture paths (`config.fasta` / `config.gtf`) | `[[references]]` build before the rule DAG and cannot consume `prepare_genome` rule outputs (see `modules/prepare_genome.oxoflow` header); with `additional_fasta` set the STAR index lacks the transgene contigs while the other index builders (HISAT2 / RSEM / Salmon) use the processed `results/reference/` artifacts — point `config.star_index` at an externally built index if transgenes must be in the STAR index |
| 29 | `RIBODETECTOR` rRNA removal (`--ribo_removal_tool ribodetector`): `SEQKIT_STATS` on the filtered reads derives the read length (`getReadLengthFromSeqkitStats`: mean of `avg_len` rounded, fallback 100), then `ribodetector_cpu` filters both reads (`-l <len> -t <cpus>`), process_medium 6/36G, conda `bioconda::ribodetector=0.3.3` (no openjdk — the CPU binary embeds its runtime) | Ported as `fastq_qc::seqkit_stats` (+`_bbsplit`) + `fastq_qc::ribodetector` (+`_bbsplit`) with the same awk mean/round/fallback read-length derivation, published as `ribodetector/{sample}_1/_2.non_rRNA.fastq.gz` + `{sample}.log`; aligner and pseudo-quantification read the ribodetector outputs via the `_ribodetector` twins (STAR ×2, HISAT2, Bowtie2, Salmon pseudo, Kallisto pseudo); `fq_lint_rrna_ribodetector` + `fastqc_filtered_ribodetector` mirror the other rRNA branches' QC | The GPU flag is dropped: upstream `--use_gpu_ribodetector` switches to the `ribodetector` binary + GPU accelerator profile; the port always runs `ribodetector_cpu` (no GPU resources in oxo-flow) — the config comment documents the divergence. Unlike SortMeRNA/Bowtie2, ribodetector is ML-based and reference-free, so `rrna_fastas` / `sortmerna_index` / `bowtie2_rrna_index` are not read on this branch (the `rrna_fastas_prepare` gate stays `sortmerna \|\| bowtie2` like upstream) |
| 30 | Contaminant screening (`--contaminant_screening kraken2 \| kraken2_bracken \| sylph`, gated on `!params.skip_qc`): Kraken2 2.1.6 (`--confidence 0.05 --minimum-hit-groups 3` + `--gzip-compressed --report`), Bracken 3.1 (`-d -i -o` on the report), Sylph 0.9.0 (`profile -c 100 -u`), sylph-tax 1.2.0 (`taxprof <profiles> -t <taxonomy>`, output `.sylphmpa`) | Ported as `contaminant::kraken2` / `contaminant::bracken` / `contaminant::sylph_profile` / `contaminant::sylphtax_taxprof` (module `modules/contaminant_screening.oxoflow`, gated on `config.contaminant_screening`, published under `contaminant_screening/`); kraken DBs, sylph DB and taxonomy config are user-provided via `config.kraken_db` / `config.sylph_db` / `config.sylph_taxonomy` (fail-style like the GTDB/geNomad conventions — the engine cannot download them mid-run) | Two divergences: `contaminant_screening_input` is fixed to `trimmed` (upstream default `unmapped` reads STAR's `Unmapped.out` reads, which the port's star_align rules do not emit); a comma-separated `sylph_db` list is not supported (the port takes the whole value as one DB path) — both recorded in the config comments and Not ported |
| 31 | `pipeline_info/` published (runtime-collated software versions + report); MultiQC custom content (`fail_trimmed` / `fail_mapped`, strand checks, deseq2 pca/dists, biotype, dupradar) is fed to MultiQC unpublished; no `reference/` or `read_merging/` top-level dirs | No `pipeline_info/` — the software-versions YAML publishes as `multiqc/nf_core_rnaseq_software_mqc_versions.yml` and feeds MultiQC from there (row 11 covers the collation gap); mqc custom content publishes to `results/multiqc/` (top level) and the producing rule's dir (`<aligner>/deseq2_qc/`, `featurecounts/`, `dupradar/multiqc/`); port-only top-level `reference/` (canonical reference chain) and `read_merging/` (CAT_FASTQ merges), `*.R_sessionInfo.log` files published next to their producers | oxo-flow re-executes from declared outputs, so every artifact MultiQC consumes stays published (rows 7/16 rationale); `pipeline_info` equivalents live next to the MultiQC inputs |
| 32 | 3.28.0 module environments add dependencies the ported rules never invoke (tag-file verified): `pigz=2.8` (`modules/nf-core/bbmap/bbsplit/environment.yml`), `conda-forge::pigz=2.8` (`modules/nf-core/bowtie2/align/environment.yml`), `coreutils=9.5` + `pigz=2.8` (`modules/nf-core/kraken2/kraken2/environment.yml`), `conda-forge::jq=1.8.2` (`modules/nf-core/tximeta/tximport/environment.yml`), the umitools py stack `future=0.18.3 / matplotlib=3.8.2 / numpy=1.26.4 / pandas=2.2.0 / pybktree=1.1 / python=3.9.18 / regex=2023.12.25 / scipy=1.12.0` (`modules/nf-core/umitools/dedup/environment.yml`) | None present in port `envs/` (grep-verified absent) | Ported rule commands never shell those binaries; carrying them would grow conda-solver surface without fidelity gain. Separately: the merged `envs/python.yaml` (cat_additional_fasta + gtffilter) follows the newer gtffilter pin `conda-forge::python=3.14.5` (tag catadditionalfasta stays 3.12.2; merged env is stdlib-only), and the `python=3.12.12` / `rich` entries in `envs/multiqc.yaml` are port-carried additions, not tag-sourced |
| 33 | 3.28.0 adds `conf/containers_{docker,singularity_oras,singularity_https,conda_lock_files}_{amd64,arm64}.config` profile wiring, reworks `.github` CI, and deletes `bin/fastq_dir_to_samplesheet.py` | Not ported — no oxo-flow expression | Container addressing is engine-level (`[rules.container]`) in oxo-flow, with no per-arch profile configs; cohorts come from `[[sample_groups]]`, so the samplesheet generator has no port entrypoint; the upstream `.github` surface is Nextflow-CI-specific |

## Not ported (metadata `excluded`)

The chain-wide per-sample `min_trimmed_reads` drop (alignment, quantification
and all other downstream steps of failing samples remain scheduled; only the
`fastqc_filtered_*` QC rules gate on the trimmed-read count via
`reads_count(...) >= config.min_trimmed_reads`, requires oxo-flow >= 0.17.0);
`auto` strandedness inference without a metadata_file column (with the column,
`auto` / empty values fall back to `config.strandedness` — no Salmon
`--libType A` inference run). The `--use_gpu_ribodetector` flag is dropped:
the port always runs `ribodetector_cpu` (see fidelity row 29).
User-supplied
`bbsplit_index` / `sortmerna_index` bundles are staged like upstream
(`.tar.gz`/`.tgz`/`.tar` archives untarred into the canonical dir, plain
directories symlinked; gtf, gff, fasta, additional_fasta and
transcript_fasta accept plain or `.gz` paths). The contaminant-screening
`unmapped` input mode is not ported (see fidelity row 30).

<details class="ox-evidence" markdown="1"><summary>Verification evidence</summary>

161 rules across the default star_salmon path + gated branches: rRNA-removal variants (bbsplit / sortmerna / bowtie2 / ribodetector), UMI, pseudo-alignment (salmon/kallisto), RSEM/HISAT2/bowtie2_salmon, prepare_genome builders, and the contaminant module (contaminant::kraken2/bracken + sylph/sylphtax with seqkit QC) — the latter on when config.contaminant_screening is set, off by default. The 2026-11-20/21 re-port to upstream 3.28.0 is validate/lint/dry-run green in CI under the deterministic engine pin v0.21.1: 0 errors, 253 warnings accepted by the repo gate policy (test/run.sh: `lint (warnings are acceptable, errors are not)`), 2771 dry-run plan lines, DAG/ribo/contaminant suite assertions PASS (0.31.0-era builds prune the MultiQC chain — engine-side regression, follow-up filed; hence the pin). The historical live-verified bench runs (engine 0.15.0, 2026-08-27) predate the 3.26.0→3.28.0 re-ports, so the badge rests at Verified per the ratings policy until the community test bench re-confirms end-to-end.

</details>

## Links

- Repository: [oxo-flow-rnaseq](https://github.com/oxo-flow-community/oxo-flow-rnaseq)
- Upstream: [nf-core/rnaseq](https://github.com/nf-core/rnaseq) @ `3.28.0`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-08-15 · last catalog sync 2026-11-20. See the repository's NOTICE for full attribution.
