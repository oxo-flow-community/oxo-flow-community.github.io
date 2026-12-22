---
title: Small and structural variant calling with Varlociraptor
description: Small and structural variant calling with Varlociraptor — a snakemake workflow in genomics, 214 rules, 46 tools; run notes and fleet evidence included.
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-varlociraptor</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>Small and structural variant calling with Varlociraptor</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-varlociraptor">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--sn"><span class="dot" aria-hidden="true"></span>snakemake port</span><span class=ox-tag-sep></span><span class="ox-tag">variant-calling</span><span class="ox-tag">structural-variants</span><span class="ox-tag">varlociraptor</span><span class="ox-tag">vg</span><span class="ox-tag">freebayes</span><span class="ox-tag">delly</span><span class="ox-tag ox-more-item">pangenome</span><span class="ox-tag ox-more-item">snakemake-workflows</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+2</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-varlociraptor" data-fleet-mode="full"></div>
<p class="ox-desc">Scenario-driven somatic small and structural variant calling with Varlociraptor: paired-end DNA reads are aligned against the 1000 Genomes human pangenome with vg giraffe (datatype = &quot;rna&quot; routes to STAR), QC&#x27;d with FastQC/MultiQC, covered with mosdepth, and used for freebayes and delly candidate calling (the vembrane candidate filter keeps MODERATE and HIGH impact variants since v6.12.0); Varlociraptor then estimates alignment properties and calls variants under a tumor scenario (events somatic_tumor_high + somatic_tumor_medium, FDR 0.05; the default event list dropped <code>present</code> in v6.13.0 and an optional as_artifact list can reclassify events), FDR is controlled per variant type (SNV/INS/DEL/MNV/BND/INV/DUP/REP) with merge and phred decoding, and the calls are annotated with VEP (LoFtool/REVEL plugins) and dbSNFP/dbSNP, filtered, turned into a 35-column variant table (including SWISSPROT for the AlphaMissense linkout) (plus the fusions table joined with arriba annotations, when the group calls fusions) with oncoprint label-sorting and ProtVar/DECIPHER/AlphaMissense linkouts, and rendered as interactive datavzrd variant, fusion-call and gene-coverage reports. Somalier sample-swap plots are ported but opt-in (config.sample_swaps_activate, default false). All reference data (GRCh38 FASTA and GTF, VEP cache/plugins, REVEL scores, known-variants VCFs, HPRC pangenome graph) is downloaded automatically into resources/.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-varlociraptor" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-varlociraptor</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-varlociraptor" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">214</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 64 CPUs / 32 GB per rule (freebayes candidates 48 threads; vg giraffe 64 threads)">up to 64 CPUs / 32 GB per rule (freebayes candidates 48 threa…</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--sn"><span class="dot" aria-hidden="true"></span>snakemake port</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">genomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/snakemake-workflows/dna-seq-varlociraptor">snakemake-workflows/dna-seq-varlociraptor</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>v6.13.1</code></span></div>
<div class="ox-kv"><span class="k">Last verified</span><span class="v">2026-12-12</span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2291.1"><code>10.48546/workflowhub.workflow.2291.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="altair">altair</span><span class="tchip" title="arriba">arriba</span><span class="tchip ox-more-item" title="bcftools">bcftools</span><span class="tchip ox-more-item" title="bedtools">bedtools</span><span class="tchip ox-more-item" title="biopython">biopython</span><span class="tchip ox-more-item" title="bwa">bwa</span><span class="tchip ox-more-item" title="curl">curl</span><span class="tchip ox-more-item" title="datavzrd">datavzrd</span><span class="tchip ox-more-item" title="delly">delly</span><span class="tchip ox-more-item" title="ensembl-vep">ensembl-vep</span><span class="tchip ox-more-item" title="fastp">fastp</span><span class="tchip ox-more-item" title="fastqc">fastqc</span><span class="tchip ox-more-item" title="fgbio">fgbio</span><span class="tchip ox-more-item" title="freebayes">freebayes</span><span class="tchip ox-more-item" title="gatk4">gatk4</span><span class="tchip ox-more-item" title="gawk">gawk</span><span class="tchip ox-more-item" title="htslib">htslib</span><span class="tchip ox-more-item" title="mosdepth">mosdepth</span><span class="tchip ox-more-item" title="multiqc">multiqc</span><span class="tchip ox-more-item" title="networkx">networkx</span><span class="tchip ox-more-item" title="openpyxl">openpyxl</span><span class="tchip ox-more-item" title="pandas">pandas</span><span class="tchip ox-more-item" title="parallel">parallel</span><span class="tchip ox-more-item" title="picard">picard</span><span class="tchip ox-more-item" title="polars">polars</span><span class="tchip ox-more-item" title="pyarrow">pyarrow</span><span class="tchip ox-more-item" title="pysam">pysam</span><span class="tchip ox-more-item" title="python">python</span><span class="tchip ox-more-item" title="rust-bio-tools">rust-bio-tools</span><span class="tchip ox-more-item" title="samtools">samtools</span><span class="tchip ox-more-item" title="scikit-learn">scikit-learn</span><span class="tchip ox-more-item" title="sed">sed</span><span class="tchip ox-more-item" title="siglasso">siglasso</span><span class="tchip ox-more-item" title="snpsift">snpsift</span><span class="tchip ox-more-item" title="somalier">somalier</span><span class="tchip ox-more-item" title="sra-tools">sra-tools</span><span class="tchip ox-more-item" title="star">star</span><span class="tchip ox-more-item" title="statsmodels">statsmodels</span><span class="tchip ox-more-item" title="umi_tools">umi_tools</span><span class="tchip ox-more-item" title="unzip">unzip</span><span class="tchip ox-more-item" title="varlociraptor">varlociraptor</span><span class="tchip ox-more-item" title="vcf2maf">vcf2maf</span><span class="tchip ox-more-item" title="vcflib">vcflib</span><span class="tchip ox-more-item" title="vega-lite-cli">vega-lite-cli</span><span class="tchip ox-more-item" title="vembrane">vembrane</span><span class="tchip ox-more-item" title="vg">vg</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+44</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-varlociraptor</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>VarLociRaptor small-and-structural variant calling</strong>: one tumor sample's reads are pangenome-mapped, candidates called with freebayes and delly, re-filtered by Varlociraptor scenario, FDR-controlled per event type, and delivered as annotated calls plus interactive reports.</p>
<p><strong>1. Reference and read preparation</strong> — <code>get_genome</code>/<code>get_annotation</code> fetch the genome and annotation, feeding genome indexes (<code>genome_faidx</code>, <code>genome_dict</code>), the pangenome (<code>get_pangenome</code> → <code>pangenome_autoindex</code> → <code>get_reference_paths</code>), VEP cache/plugins (<code>get_vep_cache</code>, <code>get_vep_plugins</code>) and REVEL scores (<code>download_revel</code> → <code>process_revel_scores</code> → <code>tabix_revel</code>). Reads enter alignment through merged trimmed FASTQs (<code>merge_trimmed_fastqs_r1</code>/<code>merge_trimmed_fastqs_r2</code>), with <code>fastp_pe</code>/<code>fastp_se</code>/<code>fastp_pipe</code> trimming optional.</p>
<p><strong>2. Alignment, BQSR and QC</strong> — <code>map_reads_vg</code> aligns to the pangenome, then <code>postprocess_vg_alignments</code> → <code>sort_alignments</code> → <code>mark_duplicates</code> → <code>bam_index_dedup</code> → <code>recalibrate_base_qualities</code> → <code>apply_bqsr</code> yields the calibrated BAM; <code>multiqc</code> gathers <code>fastqc_r1</code>/<code>fastqc_r2</code>, <code>samtools_stats</code>/<code>samtools_idxstats</code>. A gated consensus branch (<code>calc_consensus_reads</code> → <code>map_consensus_reads_pe</code>/<code>map_consensus_reads_se</code> → <code>apply_bqsr_consensus</code>) reconverges downstream.</p>
<p><strong>3. Regions and primers</strong> — <code>build_sample_regions</code> computes per-base coverage; <code>merge_expanded_group_regions</code> → <code>filter_group_regions_expanded</code> and <code>merge_covered_group_regions</code> → <code>filter_group_regions_covered</code> restrict candidate calling. The primer chain (<code>map_primers</code> → <code>filter_unmapped_primers</code> → <code>primer_to_bed</code> → <code>build_primer_regions</code> → <code>assign_primers</code> → <code>filter_primerless_reads</code> → <code>trim_primers</code>) filters reads by primer.</p>
<p><strong>4. Candidates and Varlociraptor</strong> — <code>freebayes</code>/<code>delly</code> call candidates (<code>delly</code> also uses <code>download_delly_excluded_regions</code>); <code>fix_delly_calls</code> cleans delly output; <code>scatter_candidates_freebayes</code>/<code>scatter_candidates_delly</code> split callsets for <code>annotate_candidate_variants_freebayes</code>/<code>annotate_candidate_variants_delly</code> (VEP) and <code>filter_candidates_by_annotation_freebayes</code>/<code>filter_candidates_by_annotation_delly</code>. After <code>varlociraptor_alignment_properties</code>, the <code>varlociraptor_preprocess_freebayes</code>/<code>varlociraptor_preprocess_delly</code> observations feed <code>varlociraptor_call_freebayes</code>/<code>varlociraptor_call_delly</code> under the <code>render_scenario</code> scenario, converging at <code>bcftools_concat</code>.</p>
<p><strong>5. Annotation, FDR control and reporting</strong> — <code>bcftools_concat</code> output is VEP-annotated (<code>annotate_variants</code> → <code>bcf_index_vep_annotated</code> → <code>annotate_vcfs</code>, optional <code>annotate_dgidb</code>); after <code>filter_by_annotation</code> and <code>gather_calls</code>, per-type FDR control (<code>control_fdr_SNV</code>, <code>control_fdr_INS</code>, <code>control_fdr_DEL</code>, <code>control_fdr_MNV</code>, <code>control_fdr_BND</code>, <code>control_fdr_INV</code>, <code>control_fdr_DUP</code>, <code>control_fdr_REP</code>) leads to <code>merge_calls</code> → <code>convert_phred_scores</code> → <code>vembrane_table</code> → <code>process_call_tables</code>, alongside <code>prepare_oncoprint</code> → <code>datavzrd_variants_calls</code> and <code>bedtools_merge</code> → <code>coverage_table</code> → <code>datavzrd_coverage</code>.</p>
<p><strong>6. Gated branches</strong> — population-DB filtering (<code>gather_annotated_calls</code>, <code>population_filter_variants</code>), MAF export (<code>group_bcf_to_vcf_variants</code>, <code>group_vcf_to_maf_variants</code>), COSMIC signatures (<code>create_mutational_context_file</code>, <code>annotate_mutational_signatures</code>, <code>plot_mutational_signatures</code>), fusion calling (<code>star_index</code>, <code>star_align</code>, <code>arriba</code>, <code>sort_arriba_calls</code>) and CHM benchmarking (<code>chm_eval</code>).</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-varlociraptor+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-varlociraptor
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-varlociraptor` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-varlociraptor@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-varlociraptor` clones the repo into `./oxo-flow-varlociraptor`, then `oxo-flow dry-run oxo-flow-varlociraptor/main.oxoflow` previews it. If `./oxo-flow-varlociraptor` already exists, reuse it and run only the dry-run command.


Needs reference data — see Requirements; preview with `oxo-flow dry-run oxo-flow-varlociraptor/main.oxoflow --samples first:1`.

## Installation

**Engine.** oxo-flow >= 0.12.0

**Toolchain.** conda envs — pinned versions (no containers)

**Requirements.**

- paired-end FASTQ reads at reads_dir/SRR702070_1.fastq.gz / reads_dir/SRR702070_2.fastq.gz — the current port freezes sample id SRR702070 and group name SRR702070_group in rule paths (see README for the rename sweep); [[sample_groups]] declares that one tumor sample group and its calling metadata; fixtures bundled for dry-run
- reference data: downloaded automatically into resources/ by default — GRCh38 primary assembly FASTA (Ensembl release 111) + .fai/.dict, Ensembl release 111 GTF, VEP cache and plugins (release 111), REVEL scores, Ensembl known-variants VCFs, HPRC v1.1 human pangenome graph; offline/air-gapped hosts can stage them under BENCH_HOME/refdata/ and pass skip_ref_downloads=true, skip_pangenome_autoindex=true (pre-built Giraffe indexes), delly_excluded_regions and datavzrd_spells_dir — see README
- compute: up to 24 threads / 32 GB per rule on the default path (freebayes candidate calling 24 threads with a 24-way parallel split and bcftools 23 threads; vg giraffe mapping 24 threads / samtools view 23 threads; pangenome autoindex 24 threads; samtools sort 16 threads/32G; Varlociraptor calling 8G; consensus/bam-name sorting 16 threads/64G when the gated branches are on)
- tools: conda envs with pinned versions (envs/*.yaml, one env per tool pin set); conda/mamba required at runtime; envs/vep.yaml pins ensembl-vep 115.2 with the Ensembl release 111 cache/plugins (upstream v6.13.1 wrapper pairing)
- disk: tens of GB of reference downloads under resources/ (~44 GB compressed / ~50 GB unpacked: pangenome graph, VEP cache, known-variants VCFs; plus ~46 GB for pre-built pangenome Giraffe indexes) and results/ for BAMs, BCFs, tables and reports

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-varlociraptor
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-varlociraptor
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-varlociraptor key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy annotation_selection = value" aria-label="Copy annotation_selection = db_annotated to clipboard" data-copy="annotation_selection = db_annotated">annotation_selection</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>db_annotated</code></td>
<td class="ox-p-desc">The annotated-callset selection for gather_annotated_calls (upstream<br>get_final_selected_annotation): &quot;db_annotated&quot; (annotations/vcfs active,<br>the default), &quot;dgidb_annotated&quot; when dgidb is activated, or &quot;vep_annotated&quot;<br>when annotations/vcfs is deactivated.<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy benchmarking_activate = value" aria-label="Copy benchmarking_activate = false to clipboard" data-copy="benchmarking_activate = false">benchmarking_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: benchmarking (Snakefile rule benchmark / benchmarking.smk;<br>the full CHM-eval flow is ported, except the chm sample group vertical<br>slice (see module header)).<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bwa_align_activate = value" aria-label="Copy bwa_align_activate = false to clipboard" data-copy="bwa_align_activate = false">bwa_align_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: linear-reference (bwa) aligner branch of mapping.smk<br>(map_reads_bwa + ref.smk bwa_index). The default path aligns with vg<br>giraffe to the pangenome (ref/pangenome/activate = true upstream).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cadd_build = value" aria-label="Copy cadd_build = GRCh38 to clipboard" data-copy="cadd_build = GRCh38">cadd_build</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>GRCh38</code></td>
<td class="ox-p-desc">upstream config: plugins (download_cadd_scores_for_vep; download_revel and<br>process_revel_scores are already ported in ref.oxoflow). cadd_build /<br>cadd_version / cadd_variant_type are the upstream wildcards of the same<br>rule with their upstream defaults.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cadd_variant_type = value" aria-label="Copy cadd_variant_type = snv to clipboard" data-copy="cadd_variant_type = snv">cadd_variant_type</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>snv</code></td>
<td class="ox-p-desc">upstream config: plugins (download_cadd_scores_for_vep; download_revel and<br>process_revel_scores are already ported in ref.oxoflow). cadd_build /<br>cadd_version / cadd_variant_type are the upstream wildcards of the same<br>rule with their upstream defaults.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cadd_version = value" aria-label="Copy cadd_version = v1.7 to clipboard" data-copy="cadd_version = v1.7">cadd_version</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>v1.7</code></td>
<td class="ox-p-desc">upstream config: plugins (download_cadd_scores_for_vep; download_revel and<br>process_revel_scores are already ported in ref.oxoflow). cadd_build /<br>cadd_version / cadd_variant_type are the upstream wildcards of the same<br>rule with their upstream defaults.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy consensus_activate = value" aria-label="Copy consensus_activate = false to clipboard" data-copy="consensus_activate = false">consensus_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: calc_consensus_reads/activate (consensus.oxoflow: rbt<br>collapse-reads-to-fragments + re-mapping to the linear bwa reference).<br>Activating it also needs the bwa reference index (bwa_align_activate or<br>primers_activate builds it) and, upstream-faithful,<br>markduplicates_extra = &quot;--TAG_DUPLICATE_SET_MEMBERS true&quot; and<br>freebayes_min_alternate_count = 1 (see those keys below).<br><span class="ox-param-usedby">used by <code>10</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy dgidb_activate = value" aria-label="Copy dgidb_activate = false to clipboard" data-copy="dgidb_activate = false">dgidb_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: annotations/dgidb (annotate_dgidb; datasources = [DrugBank]).<br>Activating dgidb changes which annotated callset the final-calls chain<br>consumes upstream (get_final_selected_annotation): set annotation_selection<br>below to &quot;dgidb_annotated&quot; together with this key.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy freebayes_min_alternate_count = value" aria-label="Copy freebayes_min_alternate_count = 2 to clipboard" data-copy="freebayes_min_alternate_count = 2">freebayes_min_alternate_count</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>2</code></td>
<td class="ox-p-desc">upstream config: params/freebayes — the min-alternate-count for candidate<br>calling (2, or 1 when calc_consensus_reads is active).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy fusion_activate = value" aria-label="Copy fusion_activate = false to clipboard" data-copy="fusion_activate = false">fusion_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: fusion calling branch (fusion_calling.smk star_arriba<br>meta wrapper: star_index / star_align / arriba / annotate_exons /<br>convert_fusions / sort_arriba_calls / bcftools_concat_candidates).<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy maf_activate = value" aria-label="Copy maf_activate = false to clipboard" data-copy="maf_activate = false">maf_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: maf/activate (group_bcf_to_vcf + group_vcf_to_maf).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy markduplicates_extra = value" aria-label="Copy markduplicates_extra =  to clipboard" data-copy="markduplicates_extra = ">markduplicates_extra</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">upstream config: params/picard/MarkDuplicates + get_markduplicates_extra —<br>extra MarkDuplicates arguments (upstream adds<br>&quot;--TAG_DUPLICATE_SET_MEMBERS true&quot; when calc_consensus_reads is active;<br>empty by default).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mutational_burden_activate = value" aria-label="Copy mutational_burden_activate = false to clipboard" data-copy="mutational_burden_activate = false">mutational_burden_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: mutational_burden/activate + events<br>(calculate_covered_coding_sites + estimate_mutational_burden; events are<br>comma-joined, split to space-separated in the rule shells).<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mutational_burden_events = value" aria-label="Copy mutational_burden_events = somatic_tumor_low,somatic_tumor_medium,somatic_tumor_high to clipboard" data-copy="mutational_burden_events = somatic_tumor_low,somatic_tumor_medium,somatic_tumor_high">mutational_burden_events</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>somatic_tumor_low,somatic_tumor_medium,somatic_tumor_high</code></td>
<td class="ox-p-desc">upstream config: mutational_burden/activate + events<br>(calculate_covered_coding_sites + estimate_mutational_burden; events are<br>comma-joined, split to space-separated in the rule shells).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mutational_signatures_activate = value" aria-label="Copy mutational_signatures_activate = false to clipboard" data-copy="mutational_signatures_activate = false">mutational_signatures_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: mutational_signatures/activate<br>(create_mutational_context_file ... plot_mutational_signatures; upstream<br>default events = [some_id], samples = [tumor], frozen in the module).<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy plugins_activate = value" aria-label="Copy plugins_activate = false to clipboard" data-copy="plugins_activate = false">plugins_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: plugins (download_cadd_scores_for_vep; download_revel and<br>process_revel_scores are already ported in ref.oxoflow). cadd_build /<br>cadd_version / cadd_variant_type are the upstream wildcards of the same<br>rule with their upstream defaults.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy population_db_activate = value" aria-label="Copy population_db_activate = false to clipboard" data-copy="population_db_activate = false">population_db_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: population/db/activate + path/alias/fdr/events<br>(rules clean_population_db / population_filter_variants / population_db_update).<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy population_db_alias = value" aria-label="Copy population_db_alias = tumor to clipboard" data-copy="population_db_alias = tumor">population_db_alias</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>tumor</code></td>
<td class="ox-p-desc">upstream config: population/db/activate + path/alias/fdr/events<br>(rules clean_population_db / population_filter_variants / population_db_update).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy population_db_events = value" aria-label="Copy population_db_events = somatic_tumor_high,somatic_tumor_medium to clipboard" data-copy="population_db_events = somatic_tumor_high,somatic_tumor_medium">population_db_events</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>somatic_tumor_high,somatic_tumor_medium</code></td>
<td class="ox-p-desc">upstream config: population/db/activate + path/alias/fdr/events<br>(rules clean_population_db / population_filter_variants / population_db_update).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy population_db_fdr = value" aria-label="Copy population_db_fdr = 0.05 to clipboard" data-copy="population_db_fdr = 0.05">population_db_fdr</button></td>
<td class="ox-p-t"><code>float</code></td>
<td class="ox-p-d"><code>0.05</code></td>
<td class="ox-p-desc">upstream config: population/db/activate + path/alias/fdr/events<br>(rules clean_population_db / population_filter_variants / population_db_update).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy population_db_path = value" aria-label="Copy population_db_path = resources/population_db.variants.bcf to clipboard" data-copy="population_db_path = resources/population_db.variants.bcf">population_db_path</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>resources/population_db.variants.bcf</code></td>
<td class="ox-p-desc">upstream config: population/db/activate + path/alias/fdr/events<br>(rules clean_population_db / population_filter_variants / population_db_update).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy primers_activate = value" aria-label="Copy primers_activate = false to clipboard" data-copy="primers_activate = false">primers_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: primers/trimming (rules assign_primers ... build_primer_regions).<br>primers_fa1/primers_fa2 are the upstream primers/trimming/primers_fa{1,2} fasta<br>files (empty upstream default = primers flow off); fa2 empty means single-end<br>primer fasta.<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy primers_fa1 = value" aria-label="Copy primers_fa1 =  to clipboard" data-copy="primers_fa1 = ">primers_fa1</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">upstream config: primers/trimming (rules assign_primers ... build_primer_regions).<br>primers_fa1/primers_fa2 are the upstream primers/trimming/primers_fa{1,2} fasta<br>files (empty upstream default = primers flow off); fa2 empty means single-end<br>primer fasta.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy primers_fa2 = value" aria-label="Copy primers_fa2 =  to clipboard" data-copy="primers_fa2 = ">primers_fa2</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">upstream config: primers/trimming (rules assign_primers ... build_primer_regions).<br>primers_fa1/primers_fa2 are the upstream primers/trimming/primers_fa{1,2} fasta<br>files (empty upstream default = primers flow off); fa2 empty means single-end<br>primer fasta.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy reads_dir = value" aria-label="Copy reads_dir = test/fixtures/raw to clipboard" data-copy="reads_dir = test/fixtures/raw">reads_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/raw</code></td>
<td class="ox-p-desc">Path to the raw paired-end FASTQs of the single sample (upstream<br>config/units.tsv points at absolute /projects/... paths; the port reads<br>from the repository fixtures instead).<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_ref_downloads = value" aria-label="Copy skip_ref_downloads = false to clipboard" data-copy="skip_ref_downloads = false">skip_ref_downloads</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Skip the ref:: download rules (genome, annotation, VEP cache/plugins,<br>pangenome, REVEL, known variants — ~5 GB of public databases). Set to<br>true when you have pre-placed the files at the resource paths the rules<br>declare (see README &quot;Reference databases&quot;); the downloads are hardcoded<br>upstream URLs and need unimpeded network access.<br><span class="ox-param-usedby">used by <code>7</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trimming_activate = value" aria-label="Copy trimming_activate = false to clipboard" data-copy="trimming_activate = false">trimming_activate</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream config: trimming (get_sra / fastp rules). The default path has no<br>trimming configured — reads pass through mapping::merge_trimmed_fastqs.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card ox-dag-card--wide" markdown="1">

<a href="/assets/dag/oxo-flow-varlociraptor.svg?v=a4b2037492" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-varlociraptor.svg?v=a4b2037492" alt="oxo-flow-varlociraptor pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-varlociraptor — Scenario-driven somatic small and structural variant calling with Varlociraptor: paired-end DNA reads are aligned against the 1000 Genomes human pangenome with vg giraffe (datatype = &quot;rna&quot; routes to STAR), QC&#x27;d with FastQC/MultiQC, covered with mosdepth, and used for freebayes and delly candidate calling (the vembrane candidate filter keeps MODERATE and HIGH impact variants since v6.12.0); Varlociraptor then estimates alignment properties and calls variants under a tumor scenario (events somatic_tumor_high + somatic_tumor_medium, FDR 0.05; the default event list dropped `present` in v6.13.0 and an optional as_artifact list can reclassify events), FDR is controlled per variant type (SNV/INS/DEL/MNV/BND/INV/DUP/REP) with merge and phred decoding, and the calls are annotated with VEP (LoFtool/REVEL plugins) and dbSNFP/dbSNP, filtered, turned into a 35-column variant table (including SWISSPROT for the AlphaMissense linkout) (plus the fusions table joined with arriba annotations, when the group calls fusions) with oncoprint label-sorting and ProtVar/DECIPHER/AlphaMissense linkouts, and rendered as interactive datavzrd variant, fusion-call and gene-coverage reports.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- annotate_candidate_variants_delly
- annotate_candidate_variants_freebayes
- annotate_descriptions
- annotate_dgidb
- annotate_exons
- annotate_mutational_signatures
- annotate_umis
- annotate_umis_bwa
- annotate_umis_star
- annotate_variants
- annotate_vcfs
- annotated_index
- apply_bqsr
- apply_bqsr_consensus
- apply_bqsr_primers
- apply_bqsr_rna
- arriba
- assign_primers
- bam_index_consensus
- bam_index_dedup
- bam_index_sorted
- bam_index_sorted_bwa
- bam_index_sorted_star
- bam_index_split
- bam_index_trimmed
- bcf_index_arriba
- bcf_index_arriba_candidates
- bcf_index_candidate_delly
- bcf_index_candidate_freebayes
- bcf_index_cleaned_db
- bcf_index_db_annotated
- bcf_index_delly
- bcf_index_fdr_BND
- bcf_index_fdr_BND_fusions
- bcf_index_fdr_DEL
- bcf_index_fdr_DUP
- bcf_index_fdr_INS
- bcf_index_fdr_INV
- bcf_index_fdr_MNV
- bcf_index_fdr_REP
- bcf_index_fdr_SNV
- bcf_index_filtered
- bcf_index_final
- bcf_index_freebayes
- bcf_index_fusions_callset
- bcf_index_population_filtered
- bcf_index_vep_annotated
- bcftools_concat
- bcftools_concat_candidates
- bcftools_concat_fusions
- bedtools_merge
- build_primer_regions
- build_primer_regions_paired
- build_sample_regions
- bwa_index
- calc_consensus_reads
- calc_consensus_reads_primers
- calculate_covered_coding_sites
- chm_eval
- chm_eval_kit
- chm_eval_sample
- chm_namesort
- chm_to_fastq
- chromosome_map
- clean_population_db
- control_fdr_BND
- control_fdr_BND_fusions
- control_fdr_DEL
- control_fdr_DUP
- control_fdr_INS
- control_fdr_INV
- control_fdr_MNV
- control_fdr_REP
- control_fdr_SNV
- convert_fusions
- convert_phred_scores
- convert_phred_scores_fusions
- coverage_table
- create_mutational_context_file
- datavzrd_coverage
- datavzrd_fusion_calls
- datavzrd_variants_calls
- delly
- determine_coding_regions
- download_cadd_scores_for_vep
- download_cosmic_signatures
- download_delly_excluded_regions
- download_revel
- estimate_mutational_burden_curve
- estimate_mutational_burden_hist
- fastp_pe
- fastp_pipe
- fastp_se
- fastqc_r1
- fastqc_r2
- filter_by_annotation
- filter_candidates_by_annotation_delly
- filter_candidates_by_annotation_freebayes
- filter_group_regions_covered
- filter_group_regions_covered_targets
- filter_group_regions_expanded
- filter_group_regions_expanded_targets
- filter_offtarget_variants_delly
- filter_offtarget_variants_freebayes
- filter_primerless_reads
- filter_unmapped_primers
- filter_unmapped_primers_paired
- fix_delly_calls
- freebayes
- freebayes_atomize
- freebayes_atomize_sort
- gather_annotated_calls
- gather_annotated_calls_fusions
- gather_benchmark_calls
- gather_calls
- gather_observations_delly
- gather_observations_freebayes
- genome_dict
- genome_faidx
- get_annotation
- get_genome
- get_known_variants
- get_pangenome
- get_reference_paths
- get_sra
- get_target_regions
- get_vep_cache
- get_vep_plugins
- group_bcf_to_vcf_fusions
- group_bcf_to_vcf_variants
- group_vcf_to_maf_fusions
- group_vcf_to_maf_variants
- join_mutational_signatures
- map_consensus_reads_pe
- map_consensus_reads_se
- map_primers
- map_primers_paired
- map_reads_bwa
- map_reads_vg
- mark_duplicates
- mark_duplicates_bwa
- mark_duplicates_star
- mark_duplicates_umi
- mark_duplicates_umi_bwa
- mark_duplicates_umi_star
- merge_calls
- merge_calls_fusions
- merge_consensus_reads
- merge_covered_group_regions
- merge_expanded_group_regions
- merge_trimmed_fastqs_r1
- merge_trimmed_fastqs_r1_trimmed
- merge_trimmed_fastqs_r2
- merge_trimmed_fastqs_r2_trimmed
- multiqc
- pangenome_autoindex
- plot_mutational_signatures
- plot_putative_sample_swaps
- population_db_update
- population_filter_variants
- postprocess_vg_alignments
- prepare_oncoprint
- primer_to_bed
- primer_to_bed_paired
- process_call_tables
- process_call_tables_population
- process_fusion_call_tables
- process_revel_scores
- recalibrate_base_qualities
- recalibrate_base_qualities_consensus
- recalibrate_base_qualities_primers
- recalibrate_base_qualities_rna
- remove_iupac_codes
- rename_chromosomes
- render_scenario
- samtools_idxstats
- samtools_stats
- scatter_candidates_delly
- scatter_candidates_delly_targets
- scatter_candidates_freebayes
- scatter_candidates_freebayes_atomized
- scatter_candidates_freebayes_targets
- somalier_extract
- somalier_find_sites
- somalier_groups
- somalier_relate
- sort_alignments
- sort_alignments_bwa
- sort_alignments_star
- sort_arriba_calls
- sort_calls_arriba
- sort_calls_delly
- sort_calls_freebayes
- sort_consensus_reads
- splitncigarreads
- star_align
- star_index
- tabix_noiupac
- tabix_revel
- tabix_variation
- testcase_delly
- testcase_freebayes
- transform_gene_annotations
- trim_primers
- varlociraptor_alignment_properties
- varlociraptor_call_arriba
- varlociraptor_call_delly
- varlociraptor_call_freebayes
- varlociraptor_preprocess_arriba
- varlociraptor_preprocess_delly
- varlociraptor_preprocess_freebayes
- varlociraptor_preprocess_freebayes_atomized
- vembrane_table
- vembrane_table_fusions

**Excluded**

- annotate_umis (upstream mapping.smk:77, UMI branch via umi_tools group) and splitncigarreads (upstream mapping.smk:173, RNA-datatype branch in get_recalibrate_quality_input) — now ported as gated rules (mapping.oxoflow): config.umi_read (empty default = UMI flow off, mirroring an empty upstream samples.tsv column) and config.datatype = "rna" (default "dna" keeps the DNA path). The remaining datatype branches of the upstream samples.tsv columns (e.g. long-read datatypes) stay unported — the port models DNA/RNA short-read data only.
- upstream testcase.smk debug module (`gather_observations` + `testcase`: varlociraptor call --testcase-prefix/--testcase-locus mode, results/testcases/) — now ported as the gated testcase.oxoflow module (config.testcase_activate + config.testcase_locus; opt-in like upstream, no rule-all consumer). (The upstream `bcf_to_vcf_gz`, `vg2svg` and `only_alignment` tools have no consumers/producers in the upstream tree at the pinned tag — dead tools, intentionally not ported)
- taxonomic profiling with ganon2 (upstream v6.13.0: workflow/rules/taxonomic_profiling.smk, the ganon 2.4.4 env, plot/postprocess scripts and the taxonomy schema section) — not ported; this optional branch is deferred. The same upstream commit also changed the gated trimming rules from Snakemake temp() to pipe() outputs and added vegafusion/vl-convert-python to envs/pystats.yaml for the ganon plot. oxo-flow has no Snakemake pipe() output equivalent (its `pipe = true` stages remote inputs), so the trimmed-FASTQ pipe optimization is engine-inapplicable and the port's gated fastp rules keep regular outputs; the pystats additions ride with the deferred ganon plot.
- benchmarking (CHM1/CHM13): the executable CHM-eval kit and sample download chain (chm_eval_sample -> chm_namesort -> chm_to_fastq, chm_eval_kit, chromosome_map) is targeted, but the chm sample group vertical slice (chm reads through mapping -> calling -> control_fdr) is not ported; gather_benchmark_calls, rename_chromosomes and chm_eval retain orphan inputs and are intentionally not targets (documented boundary, not a verified path).

## Live-test profile

The published live bench run (2026-12-15, oxo-flow 0.35.1, exit 0) covered the default path with offline-staged references supplied through operator profile overrides: 80/80 scheduled rules (88 default-path rules minus the reference-download and pangenome-autoindex rules gated off by the profile). No gated branch module or non-default caller mode was active, so no live-parity claim is made for those branches.

**Profile overrides**

- --arg skip_ref_downloads=true
- --arg skip_pangenome_autoindex=true
- --arg delly_excluded_regions=… (staged local TSV)
- --arg datavzrd_spells_dir=… (staged local spells tree)

**Not exercised by the live run**

- reference downloads and pangenome autoindex (gated off by the offline profile; index outputs pre-staged)
- gated branch modules and opt-in modes (fusions, target_regions, umi_read, datatype=rna, consensus_activate, sample_swaps_activate, calling_atomize, non-default caller flags)

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-varlociraptor/blob/b9120265f4f26dc93bf54fc2bba24b24308306be/README.md#offline--air-gapped-deployment-bench-profile).

## Fidelity

The port aims for byte-identical commands on the default path. Known,
deliberate deviations:

| upstream | port | reason |
|---|---|---|
| `scatter.calling(16)` (rules run 16x, once per scatter item) | single chunk, `scatteritem=0` | the port freezes `scatteritem=0`; `rbt vcf-split` with one output chunk writes the whole callset, so the chunk content is identical to upstream's 16 chunks gathered with `bcftools concat -a` before `control_fdr` (oxo-flow does have a scatter construct; it is not exercised because the port's single sample makes the split work-identical) |
| rule outputs that are directories (VEP cache/plugins, oncoprint `label_sortings/`/`variant-oncoprints/` dirs) | directory + `.completed` marker file output | oxo-flow targets files, not directories |
| scenario rendered at run time from `config/scenario.yaml` (yte template) | pre-rendered `resources/scenarios/SRR702070_group.yaml` for the default sample group; the template is kept verbatim at `config/scenario.yaml` | one scenario (purity 1.0) in the default path |
| `download_vep_plugins.py` with a hard-coded Ensembl variation FTP list and fallback | the `--release`/`--output`/`--log` argv variant of the same wrapper port | one release (111), one output dir; the FTP fallback list was dropped as dead code in the default path |
| wrapper-utils based rules (calls, tables, report) | plain `python scripts/*.py` argv ports of the same wrappers | wrapper-utils is a Snakemake runtime; the ported scripts keep the wrapper logic verbatim |
| `filter_odds` | not ported | not reachable in the default path (mode local-smart selects the annotation-filtered `filtered_ann` callset via `get_control_fdr_input`); the population/burden branches consume `gather_annotated_calls` instead (ported in `population.oxoflow`) |
| template oncoprint views (`gene_oncoprint` / `variant_oncoprints` datasets) | empty (upstream defaults with a single group) | `prepare_oncoprint` itself runs and feeds the label-sorting table, exactly like upstream |
| vembrane filter expressions evaluated from Python at run time | precomputed literal expressions (`config.candidate_filter` for candidates, the 34-column table header/expression) | same semantics, evaluated once; the candidate expression is configurable with the upstream default |
| `calling/candidates: "'MODERATE' in ANN['IMPACT']"` (v6.11.4) | `config.candidate_filter = "ANN['IMPACT'] in ['MODERATE', 'HIGH']"` (upstream #490) spliced into both candidate filter rules | upstream v6.12.0 keeps HIGH impact variants as candidates; `test/run.sh` asserts both expanded commands and runs the expression on the upstream fixture when vembrane is available |
| `control-fdr --events present somatic_tumor_high somatic_tumor_medium` and no artifact flag (v6.11.4) | `--events {config.fdr_events}` (default `somatic_tumor_high somatic_tumor_medium`) plus optional `--as-artifact {config.fdr_as_artifact}` (default empty) | upstream v6.13.0 (varlociraptor 8.13) dropped `present` from the default events and added `as_artifact`; the port exposes both as config keys with upstream defaults, and the fusions BND rule uses the same flags |
| DECIPHER linkout on `row.gene`, no ProtVar, oncoprint parquet `position` inferred as float | upstream v6.12.0 linkout fixes adopted: DECIPHER on `row.symbol`, hidden `symbol` add-column, ProtVar linkout (missense/stop-gained, GRCh37/38 SNVs), `position` cast to `Int64` in `scripts/oncoprint.py` | without the Int64 cast the group-annotation concat turns positions into floats (e.g. 7675088.0) and breaks the genomic linkouts |
| upstream `config/units.tsv` absolute `/projects/...` read paths | `config.reads_dir` + sample group fixture paths | portability |
| Snakemake `temp()` outputs | `temporary = true` | engine equivalent |
| per-rule conda environments | one env per tool pin set (`envs/`) | same packages, same pins, consolidated |
| snakemake `before_update`/`update` flags (population db) | no input edge; the db path is read/written as-is | oxo-flow has no such flags; a declared input would create a DAG cycle (`validate` rejects it) |
| snakemake `temp()` outputs of the gated branch modules | plain outputs (`temporary = true` where the default path used it) | see the module headers; `join_mutational_signatures` writes with `>` instead of the upstream `>>` because the engine does not pre-delete outputs |
| snakemake script API (`snakemake.input/output/params`) in the 8 branch scripts | argv ports (`--output`/`--log` flags, comma-joined lists) | same logic verbatim, cf. the default-path script ports |
| chm sample group vertical slice (benchmarking) | not ported | the ported CHM-eval flow (`chm_eval_sample` ... `chm_eval`) re-derives the CHM1 FASTQs, but the chm sample is not in the port's `config/samples.tsv`, so the chm reads do not flow through mapping -> calling -> `control_fdr`; `rename_chromosomes`/`chm_eval` keep orphan inputs (validate warns, like upstream without the chm sample) |
| consensus-read calling (`calc_consensus_reads` flow) | `consensus.oxoflow`, gated on `consensus_activate` | upstream switches the `recalibrate_base_qualities`/`apply_bqsr` input via `get_recalibrate_quality_input`; the port models this as gated duplicate rules with the same outputs and exclusive `when` gates (`!consensus_activate` vs `consensus_activate`) |
| `annotate_umis` (mapping.smk UMI branch) + `get_markduplicates_input`/`get_markduplicates_extra` UMI branch | `mapping.oxoflow` `annotate_umis`/`mark_duplicates_umi` twins, gated on `umi_read` | upstream switches MarkDuplicates to the umi_tools-annotated BAM with `--BARCODE_TAG BX` when the samples.tsv `umi_read` column is set; the port models this as exclusive twins of the plain dedup rules (`umi_tools group`, `umi_tools` env), with the sorted-BAM index (`bam_index_sorted`) gated like its only consumer |
| `splitncigarreads` (mapping.smk) + `get_recalibrate_quality_input` RNA branch | `mapping.oxoflow` `splitncigarreads`/`bam_index_split`/`*_rna` twins, gated on `datatype = "rna"` | upstream inserts SplitNCigarReads and re-sources BQSR from the split BAM when the samples.tsv `datatype` column is `rna`; the port models this as `*_rna` twins of the BQSR chain, with the three-way gate (dna / rna / consensus) shared with `consensus.oxoflow` |
| `testcase.smk` debug module (`gather_observations`, `testcase`) | `testcase.oxoflow`, gated on `testcase_activate` + `testcase_locus` | upstream debug rules with no rule-all consumer (opt-in via invocation); the port freezes the caller wildcard to the two ported callers and `{locus}` to `config.testcase_locus`, the `directory()` output becomes a directory + `.completed` marker, and the `--obs tumor=` group alias is hardcoded like upstream `get_varlociraptor_obs_args` |
| `annotate_dgidb` | `annotation::annotate_dgidb`, gated on `dgidb_activate` + `annotation_selection` | upstream `get_final_selected_annotation` switches the annotated callset consumed by filtering and the final-calls chain; the port exposes the same selection as `config.annotation_selection` |
| `filter_offtarget_variants` (wrapper v2.3.2/bio/bcftools/filter, `params.extra=""`) | pass-through `bcftools filter -o/-O b` on the fixed calls; the `regions`/index inputs are declared (as upstream) so `get_target_regions` and the candidate indexes exist pre-scatter | the pinned wrapper consumes only `input[0]` (verified against its source); the actual target-region restriction is the `filter_group_regions` bedtools intersect below |
| `target_regions` list config | single BED path or a list of BED paths (`config.target_regions`, `len(...) > 0` gate) | upstream merges one or more files; the port merges all configured files with the same `sort -k1,1 -k2,2n | mergeBed` pipeline |
| `filter_group_regions` `get_filter_targets` (bedtools intersect) | same command inline in the two `filter_group_regions_*` rules | byte-identical output; intersect branch only when `target_regions` is set |
| per-group `calling` column of `config/samples.tsv` | `[sample_groups.metadata] calling` on each group | fusions continuation rules gate on `wildcard.calling == "fusions" || "variants,fusions"` — the `calling.oxoflow` continuation, the `filtering.oxoflow` fusions FDR-control chain, and the fusions exports (`table::vembrane_table_fusions`, `report::process_fusion_call_tables`, `report::datavzrd_fusion_calls`); per upstream `get_control_fdr_input`, the fusions chain bypasses the annotation filter and consumes the raw fusions callset |
| `vembrane_table` (calling_type=fusions instance of the single wildcard rule) | `table::vembrane_table_fusions`, same `when` gate as the filtering fusions chain | the fusions instance of `get_vembrane_config` drops the ANN fields (fusions records carry no ANN annotation) and `INFO['EVENT']` (consumed by the partner pairing) — 23 columns, header/expr precomputed like the variants instance |
| `process_fusion_call_tables` arriba input (`expand` over the group's rna/fusions samples) | frozen to the default sample `results/arriba/SRR702070.fusions.annotated.tsv` (producer `fusion::annotate_exons`) | single fixture sample; with more than one fusions sample the port would need one rule per sample |
| `get_candidate_calls` for caller=arriba (UNFILTERED group concat) + `get_varlociraptor_params` (propagate-info-fields extra) | `calling::varlociraptor_preprocess_arriba`/`varlociraptor_call_arriba` consuming `results/candidate-calls/arriba/{group}/{group}.bcf` | command text identical; the arriba path has no scatter fan-out (no scatteritem) |
| `scatter_candidates`/`filter_group_regions` conditional inputs (Python `if config.get("target_regions", None)`) | `optional = "any"` input pairs + `if [ -n "{config.target_regions}" ]` shell switch | engine equivalent of the upstream input selection |
| upstream `get_target_regions` chr-strip (`awk '{sub("^chr","",$0); print}'`) | verbatim | target BEDs must be chr-less (Ensembl GRCh38 primary assembly); chr-prefixed files fail closed, exactly as upstream |
| `calling/atomize` + `params/freebayes/use_best_n_alleles` switches (Python params) | `config.calling_atomize` + `config.freebayes_use_best_n_alleles` (empty = unset) with exclusive `when`-gated twin rules | upstream picks the atomized candidate input and the preprocess extra `--atomic-candidate-variants` in Python (`get_fixed_candidate_calls`, `get_varlociraptor_params`); the port models the two exclusive branches as twin rules on the same outputs (atomize chain `candidate_calling::freebayes_atomize` → `freebayes_atomize_sort` (temporary file) → `scatter_candidates_freebayes_atomized` + `calling::varlociraptor_preprocess_freebayes_atomized`), default off — with the flag empty/off the plan is rule-identical to v6.10.0 (the `freebayes` rule just splices an empty string where the upstream format string splices `get_freebayes_use_best_n_alleles()`) |
| vembrane `{fmt,tsv|parquet}` wildcard + `vembrane table --output-fmt {fmt} ... --output {output}` (v6.11.0) | frozen to the `parquet` instance (`--output-fmt parquet`); the tsv/csv instance (`tables/activate`) stays unported like that switch | the parquet table is the only one consumed on the default path (datavzrd chain); both the variant and the fusions table rules, `process_call_tables`, `prepare_oncoprint` (gene/variant oncoprints + `color-domains.json`), the fusion join and the datavzrd variables files follow the parquet end-to-end; the v6.11.0 MAX_AF rename (`gnomad genome af`→`max population frequency`, `ANN['MAX_AF']`) is adopted in the 34-column header/expression; the user-annotation pass-through and SWISSPROT `sort_order` additions are default-config no-ops (`[EXON]` already position-fixed) |
| `prepare_oncoprint` `min_recurrence` chi2 filter + shared color domains (`report/label_dependency/min_recurrence`, default config 5) | `--min-recurrence 5` argument, `--color-domains` output, `scripts/oncoprint.py` adopts the filtered-feature/`p-value dependency` index handling | the code lookup default is 1, the upstream default config sets 5 — frozen with a comment; `color-domains.json` is a declared input of `datavzrd_variants_calls` as upstream |
| somalier sample-swap detection chain (`somalier find-sites`/`extract`/`groups`/`relate`/`plot`, v6.11.0; opt-in from v6.12.0) | `qc::somalier_*` + `qc::plot_putative_sample_swaps`, gated on `config.sample_swaps_activate` (default `false`); the plot rule is a target only when the gate is on | shells verbatim; the script-API rules (samples sheet params) become argv ports with the frame-encoded JSON idiom; upstream `report()` category/subcategory/caption/labels annotations are report-decoration machinery the port has no counterpart for — plots ship as plain HTML (the `.rst` captions are not ported); env `envs/somalier.yaml` (somalier 0.3.7) updated, the orphaned upstream `envs/kmc.yaml` deletion adopted; upstream keeps the feature off because the somalier flow still reports a somalier-related failure |
| `workflow/envs/vembrane.yaml`: `- vembrane =2.6` (unpinned patch line, upstream #487) | `envs/vembrane.yaml`: `- bioconda::vembrane=2.6` | the unpinned patch line is intentional upstream and pulls the vembrane bug fixes; no deviation |
| `workflow/rules/taxonomic_profiling.smk` + `envs/ganon.yaml` + ganon plot/postprocess scripts + `taxonomic_profiling` config/schema (v6.13.0) | not ported | optional, sizeable branch; deferred. The same upstream commit changed the gated trimming rules from `temp()` to `pipe()` outputs and added vegafusion/vl-convert-python to `envs/pystats.yaml` for the ganon plot; oxo-flow has no Snakemake `pipe()` output equivalent (its `pipe = true` stages remote inputs), so the port's fastp rules keep regular outputs and the pystats additions ride with the deferred ganon plot |
| `mapping.smk` quote fix, `Snakefile` `min_version` bump (Snakemake 9.25.2), `CHANGELOG.md`, `.test/` configs, `workflow/config.yaml` plugins `sort:` list (binned max vaf/impact/revel) | not ported | cosmetic; engine N/A (oxo-flow has no Snakemake min_version); changelog not a runtime artifact; test configs are upstream harness fixtures; the plugins `sort:` list has no consumer in any upstream rule at the tag (decline, recorded here — flagged for the reviewer) |
| `workflow/rules/vega.smk` `rule vg2svg` (`shell: "vl2svg {input} {output} 2> {log}"`, conda `../envs/vega.yaml` = `- vega-lite-cli =5.16`) | not ported | dead binding rule at the tag: no rule, config entry or report template in the whole tree requests a `{prefix}.svg`/`{prefix}.vl.json` (whole-tree grep at the tag — only vega.smk itself names those files), so the rule has no plan edge; the datavzrd label-sorting table is fed directly by the `prepare_oncoprint` outputs (`gene-oncoprint.parquet`, `label_sortings/`, `color-domains.json`, cf. the `prepare_oncoprint` row above); the vega-lite binding that does ride into the port is re-pinned in `envs/varlociraptor.yaml`, next row |
| `workflow/envs/varlociraptor.yaml`: `- varlociraptor =8.13.1`, `- vega-lite-cli =5.16`, `- bcftools =1.21` | `envs/varlociraptor.yaml`: same tool set with the vega-lite binding re-pinned to `- conda-forge::vega-lite-cli=6.4.3` | `5.16` is no longer on the channels (live `PackagesNotFoundError` on env setup, recorded in the env header comment); `6.4.3` is the remaining conda-forge build of the same binding as it co-ships with the varlociraptor CLI upstream; the varlociraptor pin follows upstream 8.13.1 and bcftools is unchanged |
| datavzrd report environment: wrapper `v9.18.1/utils/datavzrd` `environment.yaml`: `- datavzrd =2.74.0`, `- yte`, `- numpy`, `- pandas`, `- polars` | `envs/datavzrd.yaml`: `- conda-forge::datavzrd=2.71.0` plus the yte/numpy/polars set (`python=3.12`); the three `datavzrd_*` report rules keep the wrapper CLI semantics via `scripts/datavzrd.py` | datavzrd is a conda-forge package (the bioconda prefix never had it) and the wrapper-era pin recorded in the env header comment (`2.70.0`) is gone from the channel (live `PackagesNotFoundError`), so the env pins the resolvable conda-forge build; the referenced wrapper tag pins `2.74.0` — recorded here because the general per-rule-conda row above claims "same packages, same pins" verbatim |

<details class="ox-evidence" markdown="1"><summary>Verification evidence</summary>

189 rules (default path: pangenome mapping, freebayes + delly candidates, Varlociraptor calling, VEP annotation, oncoprint report; somalier sample-swap detection is ported but opt-in via config.sample_swaps_activate; gated modules/twins behind config toggles, incl. atomize/preprocess/scatter call modes). The 2026-12-12 re-port to upstream v6.13.1 is validate/lint/dry-run green: repo CI (oxo-flow 0.35.0) reports 0 errors and 111 warnings, and the fleet check (pinned engine 0.31.0) reports 0 errors and 112 warnings. The historical live-verified bench runs (on the v6.10.0-era port) predate the v6.11.4 and v6.13.1 re-ports, so the badge rests at Verified per the ratings policy until the community test bench re-confirms end-to-end.

</details>

## Links

- Repository: [oxo-flow-varlociraptor](https://github.com/oxo-flow-community/oxo-flow-varlociraptor)
- Upstream: [snakemake-workflows/dna-seq-varlociraptor](https://github.com/snakemake-workflows/dna-seq-varlociraptor) @ `v6.13.1`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-08-15 · last catalog sync 2026-12-12. See the repository's NOTICE for full attribution.
