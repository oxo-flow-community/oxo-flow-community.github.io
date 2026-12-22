---
title: ERV / transposable-element quantification with four tools on one annotation
description: ERV / transposable-element quantification with four tools on one annotation — a oxo-flow workflow in transcriptomics, 22 rules, 10 tools; run notes and fleet evidence included.
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-erv</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>ERV / transposable-element quantification with four tools on one annotation</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-erv">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span><span class=ox-tag-sep></span><span class="ox-tag">erv</span><span class="ox-tag">transposable-elements</span><span class="ox-tag">rna-seq</span><span class="ox-tag">ervmap</span><span class="ox-tag">telescope</span><span class="ox-tag">squire</span><span class="ox-tag ox-more-item">tetranscripts</span><span class="ox-tag ox-more-item">star</span><span class="ox-tag ox-more-item">featurecounts</span><span class="ox-tag ox-more-item">snakemake</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+4</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-erv" data-fleet-mode="full"></div>
<p class="ox-desc">RNA-seq from FASTQ to a comparable ERV expression table. fastp trims the reads; STAR aligns the trimmed reads; four published tools then quantify endogenous retroviruses on one RepeatMasker-derived annotation, all from the same trimmed read set (ERVmap at provirus level from the official 3,220-provirus BED with its own strict-unique STAR alignment + bedtools coverage, Telescope and TEtranscripts at locus level on the shared coordinate-sorted STAR BAM, SQuIRE at locus and subfamily level on the same BAM). The ERV definition passes the four certain RepeatMasker ERV families plus the uncertain ERV1?/ERVL? families, reproducing the source dictionary&#x27;s 693,078 primary-assembly loci / 550 subfamilies; featureCounts gives gene counts from the same BAM; the aggregation layer writes a unified long table, per-sample QC and per-subfamily cross-tool evidence from the explicit config.aggregate_samples manifest (stale per-sample tables from removed samples/cohorts are deleted and excluded). Sample groups (cohorts) are a first-class directory level, and ERVmap is computed here instead of imported, with guards for the BED chromosome-name and contig-order pitfalls; locus GTF/exon/map rows follow the FASTA index contig order. The SQuIRE clean_folder and fetch names are fixed to hg38; paired- and single-end layouts are both supported.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-erv" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-erv</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-erv" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">22</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v">—</span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">transcriptomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/SunPast/ERV-pipeline">SunPast/ERV-pipeline</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>main@9075e96</code></span></div>
<div class="ox-kv"><span class="k">Last verified</span><span class="v">2026-12-14</span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-11-05</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="fastp">fastp</span><span class="tchip" title="star">star</span><span class="tchip ox-more-item" title="samtools">samtools</span><span class="tchip ox-more-item" title="subread">subread</span><span class="tchip ox-more-item" title="bedtools">bedtools</span><span class="tchip ox-more-item" title="ervmap">ervmap</span><span class="tchip ox-more-item" title="telescope">telescope</span><span class="tchip ox-more-item" title="tetranscripts">tetranscripts</span><span class="tchip ox-more-item" title="squire">squire</span><span class="tchip ox-more-item" title="python">python</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+8</button></div></div>
<p class="cmd">$ oxo-flow pull gh:oxo-flow-community/oxo-flow-erv</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>


## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-erv
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-erv` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-erv@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-erv` clones the repo into `./oxo-flow-erv`, then `oxo-flow dry-run oxo-flow-erv/main.oxoflow` previews it. If `./oxo-flow-erv` already exists, reuse it and run only the dry-run command.


Rated ◆ — CI proves `validate` + `dry-run` green with the released engine, but this workflow has **not** run end-to-end on reference data yet. Check the plan before spending compute: `oxo-flow dry-run oxo-flow-erv/main.oxoflow` after fetching the repo (see Installation). Expect rough edges — report them via the issue link in the footer.

## Installation

**Engine.** oxo-flow >= 0.13.1 (tested with 0.36.1; CI-pinned release asset with SHA-256; compat.yml tests the latest release; main.oxoflow declares min_version 0.13.1)

**Toolchain.** conda envs — exact version pins (fastp 0.23.4, STAR 2.7.7a, samtools 1.15.1, samtools 1.18 for Telescope, subread 2.0.1, bedtools 2.31.1, telescope 1.0.3, numpy 1.23.5, tetranscripts 2.2.3, python 3.10.8; SQuIRE 0.9.9.92 at commit 885bf4d39cdb98c13036a9019bad12c52f4fd790 with python 2.7.15, bedtools 2.25.0, samtools 1.15.1, stringtie 1.3.3b, pyfaidx 0.5.9.5, six 1.16.0, pip 20.0.2, plus the complete urllib3[secure] pip closure: urllib3 1.25.8, certifi 2019.9.11, cryptography 2.8, cffi 1.14.0, pycparser 2.19, enum34 1.1.10, idna 2.9, ipaddress 1.0.18, pyOpenSSL 19.1.0, PySocks 1.7.1; conda-forge + bioconda)

**Requirements.**

- GRCh38/hg38 genome FASTA, GENCODE GTF, UCSC hg38_rmsk.txt and the official ERVmap BED with a chr prefix (3,220 proviruses); the auto-built star_index_dir [[references]] builder follows [config] (source genome_fa, --sjdbGTFfile gene_gtf, output star_index_dir/genomeParameters.txt, parameters star_sjdb_overhang, star_genome_sa_index_nbases and star_build_threads; defaults 99/6/8 are fixture-sized), so for real hg38 set star_sjdb_overhang = read length - 1 (e.g. 149), star_genome_sa_index_nbases = 14 and a larger star_build_threads, or pre-build a STAR 2.7.7a index containing genomeParameters.txt at star_index_dir (the builder is then skipped, also under --rerun)
- reads at reads_dir/<sample>_1.fastq.gz (+ _2.fastq.gz for layout = "pe") for every sample in [[sample_groups]]; aggregate_samples (comma-separated GROUP/SAMPLE list) must stay in sync with [[sample_groups]]; squire_read_length must match the reads (default 100 matches the 100 bp fixtures; upstream source default 36)
- compute: up to 10 threads per rule (STAR), 32 GB for STAR and ERVmap STAR; STAR reference builder 8 threads / 16 GB (see README scheduler resources)
- conda or mamba at runtime to create the exact-pinned envs/*.yaml environments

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-erv
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-erv
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-erv key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy chroms = value" aria-label="Copy chroms = ^chr([0-9]+|X|Y)$ to clipboard" data-copy="chroms = ^chr([0-9]+|X|Y)$">chroms</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>^chr([0-9]+|X|Y)$</code></td>
<td class="ox-p-desc">Chromosome regex for the RepeatMasker annotation builds: keep the primary<br>assembly (chr1-22,X,Y) and drop alt/fix/random/chrUn fragments. The ERVmap<br>BED has its own contig guard in annotation::ervmap_bed_sorted.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy erv_families = value" aria-label="Copy erv_families = ERV1,ERVK,ERVL,ERVL-MaLR,ERV1?,ERVL? to clipboard" data-copy="erv_families = ERV1,ERVK,ERVL,ERVL-MaLR,ERV1?,ERVL?">erv_families</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>ERV1,ERVK,ERVL,ERVL-MaLR,ERV1?,ERVL?</code></td>
<td class="ox-p-desc">ERV definition: the source project&#x27;s 550-subfamily dictionary includes five<br>names whose RepeatMasker repFamily is uncertain: LTR103_Mam/LTR103b_Mam<br>(ERV1?) and LTR55/LTR87/LTR89 (ERVL?).  The four certain families alone give<br>545 subfamilies / 689,691 loci; adding the two <code>?</code> families reproduces the<br>canonical 550 / 693,078 loci on chr1-22,X,Y (ltr 594,425 + internal 98,653).<br>The non-dictionary ERV1?/ERVL? names (EUTREP15, Eutr10, LTR89B) have no<br>primary-assembly copies, so the default <code>chroms</code> regex keeps this exact.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ervmap_align_intron_max = value" aria-label="Copy ervmap_align_intron_max = 1000000 to clipboard" data-copy="ervmap_align_intron_max = 1000000">ervmap_align_intron_max</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>1000000</code></td>
<td class="ox-p-desc">ERVmap STAR (parameters of the project&#x27;s ERVmap rerun)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ervmap_align_intron_min = value" aria-label="Copy ervmap_align_intron_min = 20 to clipboard" data-copy="ervmap_align_intron_min = 20">ervmap_align_intron_min</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>20</code></td>
<td class="ox-p-desc">ERVmap STAR (parameters of the project&#x27;s ERVmap rerun)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ervmap_align_mates_gap_max = value" aria-label="Copy ervmap_align_mates_gap_max = 1000000 to clipboard" data-copy="ervmap_align_mates_gap_max = 1000000">ervmap_align_mates_gap_max</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>1000000</code></td>
<td class="ox-p-desc">ERVmap STAR (parameters of the project&#x27;s ERVmap rerun)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ervmap_bed = value" aria-label="Copy ervmap_bed = test/fixtures/reference/ERVmap.bed to clipboard" data-copy="ervmap_bed = test/fixtures/reference/ERVmap.bed">ervmap_bed</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/ERVmap.bed</code></td>
<td class="ox-p-desc">reference (tiny synthetic kit; real hg38 for production)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ervmap_limit_bam_sort_ram = value" aria-label="Copy ervmap_limit_bam_sort_ram = 0 to clipboard" data-copy="ervmap_limit_bam_sort_ram = 0">ervmap_limit_bam_sort_ram</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">0 = do not pass --limitBAMsortRAM (STAR sizes it from available memory).<br>The project scripts pinned 151290751290 bytes on their host; set that value<br>to reproduce their exact invocation.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ervmap_mismatch_nover_lmax = value" aria-label="Copy ervmap_mismatch_nover_lmax = 0.02 to clipboard" data-copy="ervmap_mismatch_nover_lmax = 0.02">ervmap_mismatch_nover_lmax</button></td>
<td class="ox-p-t"><code>float</code></td>
<td class="ox-p-d"><code>0.02</code></td>
<td class="ox-p-desc">ERVmap STAR (parameters of the project&#x27;s ERVmap rerun)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ervmap_multimap_nmax = value" aria-label="Copy ervmap_multimap_nmax = 1 to clipboard" data-copy="ervmap_multimap_nmax = 1">ervmap_multimap_nmax</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>1</code></td>
<td class="ox-p-desc">ERVmap STAR (parameters of the project&#x27;s ERVmap rerun)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fastp_min_length = value" aria-label="Copy fastp_min_length = 36 to clipboard" data-copy="fastp_min_length = 36">fastp_min_length</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>36</code></td>
<td class="ox-p-desc">fastp (parameters inherited from the TCASIA-aligned alignment stage)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fastp_n_base_limit = value" aria-label="Copy fastp_n_base_limit = 5 to clipboard" data-copy="fastp_n_base_limit = 5">fastp_n_base_limit</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>5</code></td>
<td class="ox-p-desc">fastp (parameters inherited from the TCASIA-aligned alignment stage)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fastp_qualified_quality_phred = value" aria-label="Copy fastp_qualified_quality_phred = 20 to clipboard" data-copy="fastp_qualified_quality_phred = 20">fastp_qualified_quality_phred</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>20</code></td>
<td class="ox-p-desc">fastp (parameters inherited from the TCASIA-aligned alignment stage)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fastp_unqualified_percent_limit = value" aria-label="Copy fastp_unqualified_percent_limit = 40 to clipboard" data-copy="fastp_unqualified_percent_limit = 40">fastp_unqualified_percent_limit</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>40</code></td>
<td class="ox-p-desc">fastp (parameters inherited from the TCASIA-aligned alignment stage)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gene_gtf = value" aria-label="Copy gene_gtf = test/fixtures/reference/genes.gtf to clipboard" data-copy="gene_gtf = test/fixtures/reference/genes.gtf">gene_gtf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/genes.gtf</code></td>
<td class="ox-p-desc">reference (tiny synthetic kit; real hg38 for production)<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy genome_fa = value" aria-label="Copy genome_fa = test/fixtures/reference/genome.fa to clipboard" data-copy="genome_fa = test/fixtures/reference/genome.fa">genome_fa</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/genome.fa</code></td>
<td class="ox-p-desc">reference (tiny synthetic kit; real hg38 for production)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy layout = value" aria-label="Copy layout = pe to clipboard" data-copy="layout = pe">layout</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>pe</code></td>
<td class="ox-p-desc">library layout<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy min_count = value" aria-label="Copy min_count = 2 to clipboard" data-copy="min_count = 2">min_count</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>2</code></td>
<td class="ox-p-desc">a subfamily counts as &quot;supported by a tool&quot; when any sample reaches this count.<br>2 is the source default, our platform-wide noise floor. It only affects<br>erv_subfamily_evidence.tsv (never the per-sample counts); set 1 to reproduce<br>the upstream raw-count comparison, which applied no threshold.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy out_dir = value" aria-label="Copy out_dir = results to clipboard" data-copy="out_dir = results">out_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>results</code></td>
<td class="ox-p-desc">input / output<br><span class="ox-param-usedby">used by <code>22</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy reads_dir = value" aria-label="Copy reads_dir = test/fixtures/raw to clipboard" data-copy="reads_dir = test/fixtures/raw">reads_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/raw</code></td>
<td class="ox-p-desc">input / output<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rmsk_table = value" aria-label="Copy rmsk_table = test/fixtures/reference/rmsk.txt to clipboard" data-copy="rmsk_table = test/fixtures/reference/rmsk.txt">rmsk_table</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/rmsk.txt</code></td>
<td class="ox-p-desc">reference (tiny synthetic kit; real hg38 for production)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy squire_build = value" aria-label="Copy squire_build = hg38 to clipboard" data-copy="squire_build = hg38">squire_build</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>hg38</code></td>
<td class="ox-p-desc">Genome build label passed to <code>squire Count --build</code>; hg38 for this workflow.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy squire_patch = value" aria-label="Copy squire_patch = on to clipboard" data-copy="squire_patch = on">squire_patch</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>on</code></td>
<td class="ox-p-desc">&quot;on&quot; patches a private copy of SQuIRE&#x27;s Count.py once, because the stock<br>version raises ZeroDivisionError on samples whose reads are all uniquely<br>mapped (an empty temp file makes <code>awk &#x27;FNR==NR&#x27;</code> drop every line). Set &quot;off&quot;<br>to run the conda environment unchanged.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy squire_read_length = value" aria-label="Copy squire_read_length = 36 to clipboard" data-copy="squire_read_length = 36">squire_read_length</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>36</code></td>
<td class="ox-p-desc">36 is the source default and the value hard-coded in the rerun scripts<br>(<code>squire Count --read_length 36</code>); set it to your actual read length otherwise.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy star_index_dir = value" aria-label="Copy star_index_dir = test/fixtures/reference/STAR_index to clipboard" data-copy="star_index_dir = test/fixtures/reference/STAR_index">star_index_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reference/STAR_index</code></td>
<td class="ox-p-desc">reference (tiny synthetic kit; real hg38 for production)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy star_limit_bam_sort_ram = value" aria-label="Copy star_limit_bam_sort_ram = 0 to clipboard" data-copy="star_limit_bam_sort_ram = 0">star_limit_bam_sort_ram</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">0 = do not pass --limitBAMsortRAM (STAR then sizes it itself).  The source<br>pipeline pinned ~36 GB; set a byte count to reproduce that exactly.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy star_out_filter_mismatch_nmax = value" aria-label="Copy star_out_filter_mismatch_nmax = 15 to clipboard" data-copy="star_out_filter_mismatch_nmax = 15">star_out_filter_mismatch_nmax</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>15</code></td>
<td class="ox-p-desc">STAR (genome alignment for the three RepeatMasker-based tools)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy telescope_max_iter = value" aria-label="Copy telescope_max_iter = 200 to clipboard" data-copy="telescope_max_iter = 200">telescope_max_iter</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>200</code></td>
<td class="ox-p-desc">Telescope<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy telescope_ncpu = value" aria-label="Copy telescope_ncpu = 1 to clipboard" data-copy="telescope_ncpu = 1">telescope_ncpu</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>1</code></td>
<td class="ox-p-desc">1 on purpose: &gt;1 uses telescope&#x27;s parallel loader, which needs an indexed<br>BAM; the workflow passes a name-collated BAM (see modules/telescope.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy telescope_theta_prior = value" aria-label="Copy telescope_theta_prior = 200000 to clipboard" data-copy="telescope_theta_prior = 200000">telescope_theta_prior</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>200000</code></td>
<td class="ox-p-desc">source value; telescope 1.0.3 takes an integer (&quot;equivalent to adding n<br>non-unique reads&quot;)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view">
<summary>Exact rule DAG (multi-route truth — operational view)</summary>
<div class="ox-dag-card ox-dag-card--wide">
<a href="/assets/dag/oxo-flow-erv-rules.svg?v=b3143e19c4" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-erv-rules.svg?v=b3143e19c4" alt="oxo-flow-erv rule-level detail" loading="lazy"></a>
</div>
</details>
<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card" markdown="1">

<a href="/assets/dag/oxo-flow-erv.svg?v=45d3cfe6ea" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-erv.svg?v=45d3cfe6ea" alt="oxo-flow-erv pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-erv — RNA-seq from FASTQ to a comparable ERV expression table.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- fastp_pe
- fastp_se
- star_align_pe
- star_align_se
- samtools_sort
- featurecounts_pe
- featurecounts_se
- genome_fai
- build_locus_gtf
- build_full_locus_map
- squire_clean_folder
- ervmap_bed_sorted
- ervmap_annotate
- ervmap_star_pe
- ervmap_star_se
- ervmap_count
- ervmap_normalize
- telescope_assign
- tetranscripts_count
- squire_count
- aggregate_sample
- merge_aggregate

**Excluded**

- merge_gene_counts
- compute_gene_factors
- import_external_gene_counts
- export_standard
- squire_map
- annotation_check

## Live-test profile

A full default-config paired-end live run on 2026-12-15 (engine 0.35.1, bench-slurm cluster profile) succeeded: 37 rules resolved, 29 Slurm jobs, exit 0; both fixture cohorts passed all four quantification tools (ERVmap, Telescope, TEtranscripts, SQuIRE with squire_patch=on), featureCounts and aggregation. The run predates the squire_read_length=100 fixture read-length change, so the bench will re-test the new surface once merged.

**Not exercised by the live run**

- single-end branch (layout=se; validate/lint/dry-run verified, not live-run)
- hg38-scale resources (synthetic fixture only; QC flags are LOW_COUNTS)
- current surface re-verification after the fixture read-length change (the 2026-12-15 run predates it)

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-erv/blob/2e1aa274c72998b381b0500fcb2deeae02b0b9fb/README.md#verification).

## Fidelity

Ported at upstream `main@9075e96` (15 commits after the original `main@02ae748`
pin). The three commits after the previous pin — `8c313db` (config/preflight),
`9dee9fb` (excluded external-counts import) and `9075e96` (docs) — changed no
ported rule. `-O` (upstream `44a6673`), the SQuIRE runtime patch and the
four-tool long/QC/subfamily products were already present. The one
output-schema gap — the aggregation column was named `group` — is fixed here to
match upstream's `cohort`.

The 2026-12 review also corrected the ERV family default: five names in the
source dictionary have an uncertain RepeatMasker family (`ERV1?` or `ERVL?`),
so filtering only the four certain families produced 545 subfamilies / 689,691
loci instead of the canonical 550 / 693,078. The default now passes all six
families (see Tools table).

| Upstream rule (Snakemake) | oxo-flow rule | Tool (version) | Notes |
|---|---|---|---|
| `fastp` | `alignment::fastp_pe` / `fastp_se` | fastp 0.23.4 | same flags; the port splits paired/single-end and gates on `layout` (upstream branches on `fq2`) |
| `star_align` | `alignment::star_align_pe` / `star_align_se` | STAR 2.7.7a | same flags; upstream pins `--limitBAMsortRAM` (~39 GB), the port passes it only when `star_limit_bam_sort_ram > 0` |
| `samtools_sort` | `alignment::samtools_sort` | samtools 1.15 | same `sort -m 2G` + index in one rule |
| `gene_counts` | `alignment::featurecounts_pe` / `featurecounts_se` | subread 2.0.1 | same flags incl. `-O` (upstream `44a6673`; a read counts for every gene it overlaps); `-p` only for paired-end, `-s 0` explicit |
| `build_locus_gtf` | `annotation::build_locus_gtf` | python 3.10 | six-family filter instead of the 550-name dictionary (see Deviations); one rmsk fragment = one locus |
| `build_full_locus_map` | `annotation::build_full_locus_map` | python 3.10 | identical |
| `squire_clean_folder` | `annotation::squire_clean_folder` | python 3.10 | identical clean_folder written from the unfiltered repeat map, not SQuIRE's native `Build` output |
| `annotation_check` | — | — | diagnostic overlap report over the private provirus GTF; not ported (the port does not depend on that GTF) |
| `ervmap_import` | `ervmap::ervmap_normalize` | python 3.10 | port computes ERVmap instead of importing; same normalized provirus table with subfamily |
| `ervmap_provirus_map` | `annotation::ervmap_annotate` | python 3.10 | max-overlap assignment to rmsk fragments instead of the private `int_model` catalog |
| — (new) | `annotation::ervmap_bed_sorted` | bedtools 2.31.1 | contig-name guard + BED sort into BAM order |
| `telescope_assign` | `telescope::telescope_assign` | telescope 1.0.3 + samtools 1.18 | identical command; `--attribute` is not passed (its default `locus` equals `gene_id`) |
| `tetranscripts_locus` | `tetranscripts::tetranscripts_count` | TEtranscripts 2.2.3 | identical command |
| `squire_count` | `squire::squire_count` | SQuIRE 0.9.9.92 | same `Count` call on `annotation/squire_clean`; conda instead of the container; `squire_patch` mirrors the shipped upstream patch (`6adb30e`) |
| `aggregate_shard` + `aggregate_expression` | `aggregate::aggregate_sample` + `merge_aggregate` | python 3.10 | port shards per sample (finer than the upstream per-cohort shard), then merges; both write the upstream `cohort` column |
| `export_standard` | — | — | excluded; upstream writes seven standard CSVs (including `telescope_subf_standard.csv`, `73fbced`), while the unified long table is the deliverable here; its telescope subfamily rows already carry the same sums |
| `merge_gene_counts` / `compute_gene_factors` | — | — | excluded; gene counts stay per sample. Upstream's per-cohort median-ratio factors (`3a153c2`) belong to this excluded layer |
| `import_external_gene_counts` | — | — | excluded (precomputed cohort matrices are out of scope). Upstream `9dee9fb` makes the importer fail on an unparseable cell; that hardening is not ported because this workflow ships no importer and never reads an external matrix |
| `squire_map` | — | — | excluded (would rebuild a STAR index per sample) |
| `rule all` | — (DAG targets) | — | every output above is a default target of the chained DAG |

<details class="ox-evidence" markdown="1"><summary>Verification evidence</summary>

Refreshed to upstream main@9075e96: the three commits since the previous pin changed no ported rule (config/preflight, the excluded external-counts importer, and docs). The audit also corrected the ERV family default so the canonical 693,078 loci / 550 subfamilies are reproduced (the four certain families alone give 689,691/545; the five ERV1?/ERVL? dictionary subfamilies are now included). 22 rules; validate/lint/dry-run green and the test suite passes, including a family-filter regression test. Rating remains Dry-run verified: no fidelity attestation or surface-bound live evidence exists for this port yet.

</details>

## Links

- Repository: [oxo-flow-erv](https://github.com/oxo-flow-community/oxo-flow-erv)
- Upstream: [SunPast/ERV-pipeline](https://github.com/SunPast/ERV-pipeline) @ `main@9075e96`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-11-05 · last catalog sync 2026-12-14. See the repository's NOTICE for full attribution.
