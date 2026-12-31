---
title: "Cancer genome & transcriptome analysis (WES/WGS/RNA, single entry): somatic+germline+CNV+SV calling, MAF annotation, case report"
description: "Cancer genome & transcriptome analysis (WES/WGS/RNA, single entry): somatic+germline+CNV+SV calling, MAF annotation, case report — a snakemake workflow in cancer genomics, 207 rules, 25 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-clindet</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>Cancer genome &amp; transcriptome analysis (WES/WGS/RNA, single entry): somatic+germline+CNV+SV calling, MAF annotation, case report</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-clindet">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--sn"><span class="dot" aria-hidden="true"></span>snakemake port</span><span class=ox-tag-sep></span><span class="ox-tag">wes</span><span class="ox-tag">wgs</span><span class="ox-tag">rna</span><span class="ox-tag">somatic</span><span class="ox-tag">germline</span><span class="ox-tag">cnv</span><span class="ox-tag ox-more-item">sv</span><span class="ox-tag ox-more-item">unpaired</span><span class="ox-tag ox-more-item">tumor-only</span><span class="ox-tag ox-more-item">maf</span><span class="ox-tag ox-more-item">vep</span><span class="ox-tag ox-more-item">vcf2maf</span><span class="ox-tag ox-more-item">mutect2</span><span class="ox-tag ox-more-item">vardict</span><span class="ox-tag ox-more-item">varscan2</span><span class="ox-tag ox-more-item">muse</span><span class="ox-tag ox-more-item">strelka2</span><span class="ox-tag ox-more-item">caveman</span><span class="ox-tag ox-more-item">delly</span><span class="ox-tag ox-more-item">svaba</span><span class="ox-tag ox-more-item">manta</span><span class="ox-tag ox-more-item">control-freec</span><span class="ox-tag ox-more-item">sequenza</span><span class="ox-tag ox-more-item">exomedepth</span><span class="ox-tag ox-more-item">ascat</span><span class="ox-tag ox-more-item">arriba</span><span class="ox-tag ox-more-item">trust4</span><span class="ox-tag ox-more-item">isofox</span><span class="ox-tag ox-more-item">bqsr</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+23</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-clindet" data-fleet-mode="full"></div>
<p class="ox-desc">Cancer genome and transcriptome workflow ported from zyllifeworld/clindet @ 360c81d6 in its upstream single-entry form: one workflow file, [config] run_type (wes|wgs|rna) selects the rule tree, and paired vs tumor-only WES is derived per pair from the sample sheet. 207 rules cover paired/tumor-only WES somatic and germline calling (Mutect2, VarDict, VarScan2, MuSE, HaplotypeCaller, Strelka2+Manta, default-on CaVEMan), bcftools normalization, merged VCFs, vcf2maf/VEP MAF annotation, mutation flagging, SNP/indel MAF split, cancer report and MultiQC, paired ngs-bits QC (SampleGender + MappingQC); opt-in BQSR; a fail-closed CNV subset (paired Control-FREEC, Sequenza, ExomeDepth, ASCAT; tumor-only WES Control-FREEC under the pair-level wildcard.control == &#x27;&#x27; gate); WGS SV/callers (delly, svaba, lumpy+svtyper, Manta); and RNA fusion/expression (arriba, TRUST4, isofox; RNA remains a draft). Gates: the VEP/MAF/case-report tail is disabled while vep_cache_ready=false; CaVEMan is on by default and requires envs/caveman.post-deploy.sh (pass skip_caveman=true to opt out); CNV is off unless cnv_enabled=true; RNA alternative splicing is excluded. Default WES runs use skip_caveman=false and vep_cache_ready=false; with skip_caveman=true they produce BAMs, caller/normalized/merged VCFs and MultiQC. The Mutect2 panel-of-normals surface is a user-supplied tabix-indexed PoN VCF (config.pon fallback or config.wes_pon/config.wgs_pon; fail-fast validation); the upstream PoN build chain is D-class excluded with FACETS. The default WES path has prior end-to-end fixture validation recorded in docs/verification.md; current CI executes dry-run gates and offline rule-shell tests across CaVEMan, VEP/MAF/case-report, WGS and RNA branches.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/WangLabCSU/oxo-flow-clindet" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:WangLabCSU/oxo-flow-clindet</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-clindet" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">207</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 30 threads / 10 GB per rule">up to 30 threads / 10 GB per rule</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--sn"><span class="dot" aria-hidden="true"></span>snakemake port</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">cancer genomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/zyllifeworld/clindet">zyllifeworld/clindet</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>360c81d6</code></span></div>
<div class="ox-kv"><span class="k">Last verified</span><span class="v">2026-12-12</span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2299.1"><code>10.48546/workflowhub.workflow.2299.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="fastp">fastp</span><span class="tchip" title="bwa 0.7.19">bwa 0.7.19</span><span class="tchip ox-more-item" title="samtools">samtools</span><span class="tchip ox-more-item" title="gatk4 4.6.2.0 (envs/gatk4.yaml)">gatk4 4.6.2.0 (envs/gatk4.yaml)</span><span class="tchip ox-more-item" title="bcftools 1.25">bcftools 1.25</span><span class="tchip ox-more-item" title="bgzip">bgzip</span><span class="tchip ox-more-item" title="tabix">tabix</span><span class="tchip ox-more-item" title="varscan 2.4.6">varscan 2.4.6</span><span class="tchip ox-more-item" title="vardict-java 1.8.3 (envs/vardict.yaml)">vardict-java 1.8.3 (envs/vardict.yaml)</span><span class="tchip ox-more-item" title="muse 2.1.2 (envs/muse.yaml)">muse 2.1.2 (envs/muse.yaml)</span><span class="tchip ox-more-item" title="lofreq 2.1.5 (envs/lofreq.yaml)">lofreq 2.1.5 (envs/lofreq.yaml)</span><span class="tchip ox-more-item" title="freebayes 1.3.9 (envs/freebayes.yaml)">freebayes 1.3.9 (envs/freebayes.yaml)</span><span class="tchip ox-more-item" title="strelka2">strelka2</span><span class="tchip ox-more-item" title="manta">manta</span><span class="tchip ox-more-item" title="caveman 1.15.3 (envs/caveman.yaml + envs/caveman.post-deploy.sh pinned source build)">caveman 1.15.3 (envs/caveman.yaml + envs/caveman.post-deploy.sh pinned source build)</span><span class="tchip ox-more-item" title="delly 1.7.2 (envs/delly.yaml)">delly 1.7.2 (envs/delly.yaml)</span><span class="tchip ox-more-item" title="svaba 1.2.0 (envs/svaba.yaml)">svaba 1.2.0 (envs/svaba.yaml)</span><span class="tchip ox-more-item" title="lumpy 0.3.1 + svtyper 0.7.1 (envs/lumpy.yaml)">lumpy 0.3.1 + svtyper 0.7.1 (envs/lumpy.yaml)</span><span class="tchip ox-more-item" title="arriba 2.4.0=hdbdd923_4 (envs/arriba.yaml)">arriba 2.4.0=hdbdd923_4 (envs/arriba.yaml)</span><span class="tchip ox-more-item" title="vcf2maf 1.6.22">vcf2maf 1.6.22</span><span class="tchip ox-more-item" title="ensembl-vep 114.2">ensembl-vep 114.2</span><span class="tchip ox-more-item" title="libboost 1.85.0">libboost 1.85.0</span><span class="tchip ox-more-item" title="multiqc">multiqc</span><span class="tchip ox-more-item" title="R &gt;= 4.4 (knitr, data.table, gpgr via post-deploy)">R &gt;= 4.4 (knitr, data.table, gpgr via post-deploy)</span><span class="tchip ox-more-item" title="ngs-bits 2025_12 (envs/ngs_bit.yaml)">ngs-bits 2025_12 (envs/ngs_bit.yaml)</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+23</button></div></div>
<p class="cmd">$ oxo-flow pull gh:WangLabCSU/oxo-flow-clindet</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>clindet pipeline</strong>: one entry point (<code>wes</code>/<code>wgs</code> = DNA, <code>rna</code> = RNA) calling somatic, germline and tumor-only variants, copy-number, SV, fusion and QC analysis, ending in merged VCF/MAF, case report and MultiQC.</p>
<p><strong>Shared inputs</strong> — pairs split into tumor/normal: <code>fastp_tumor_sample</code>/<code>fastp_normal_sample</code> trim, BWA mem aligns (<code>map_reads_tumor</code>, <code>map_reads_normal</code>), <code>mark_duplicates_tumor</code>/<code>mark_duplicates_normal</code> deduplicate, and <code>recal_link_tumor</code>/<code>recal_link_normal</code> (or <code>recalibrate_base_qualities_tumor</code> → <code>apply_base_quality_recalibration_tumor</code>, BQSR on) feed DNA rules.</p>
<p><strong>DNA module</strong></p>
<p>1. <strong>Sequencing quality</strong> — <code>bam_flagstat_tumor</code>/<code>bam_flagstat_normal</code>; <code>bed_to_interval_list</code> feeds <code>picard_collect_wes_tumor</code>/<code>picard_collect_wes_normal</code> (WGS: <code>picard_collect_wgs_tumor</code>, <code>picard_flength_wgs_tumor</code>); <code>prep_multiqc_data</code> and WGS/tumor-only variants lead to <code>combined_multiqc_prep_multiqc_data</code> → <code>combined_multiqc</code>.</p>
<p>2. <strong>Somatic and germline calling</strong> — <code>call_variants_HaplotypeCaller</code>, <code>vardict_paired_mode</code> → <code>vardict_filter_somatic</code>, <code>varscan2_mpileup</code> → <code>varscan2_call</code> → <code>varscan2_som_filter</code> → <code>varscan2_merge_somatic</code>, MuSE <code>muse_call</code> → <code>muse_sump</code>, Mutect2 (<code>mutect2</code>, <code>M2_ST</code>/<code>M2_SNC</code> → <code>M2_contam</code> → <code>M2_filter</code>), CaVEMan <code>CM_call</code> → <code>CM_flag</code>/<code>CM_germ_flag</code>; germline: <code>call_config_strelka</code> → <code>call_strelka_manta_germline</code>/<code>call_strelka_somatic_manta</code> → <code>merge_strelka_manta</code>/<code>merge_strelka_somatic_manta</code>; WGS reruns them on whole-genome data.</p>
<p>3. <strong>Tumor-only calling</strong> — control-less pairs run <code>unpaired_mutect2_call</code> → <code>M2_filter_unpaired</code>, <code>unpaired_call_config_strelka</code> → <code>unpaired_call_strelka_manta</code> → <code>unpaired_strelka_filter</code>, <code>unpaired_vardict_single_mode</code> → <code>unpaired_filter_vardict</code>, <code>lofreq_somatic_unpaired</code> → <code>unpair_lofreq_filter</code>, <code>varscan2_mpileup_unpaired</code> → <code>varscan2_merge_unpaired</code> (via <code>varscan2_call_unpaired_snp</code>/indel twin), plus <code>unpaired_call_variants_HaplotypeCaller</code>/<code>unpaired_freebayes</code>; <code>merge_unpaired_vcf</code> → <code>all_unpaired</code>.</p>
<p>4. <strong>Normalization and outputs</strong> — <code>vcf_norm_Mutect2</code>/<code>vcf_norm_vardict</code> and twins precede MAF conversion (<code>vcf2maf_Mutect2</code> and siblings); <code>merge_paired_vcf</code> → <code>all_vcf</code>; <code>merge_paired_maf</code> feeds <code>flag_mutation_pairead_maf</code> (<code>make_region_bed_list</code>) and <code>run_cancer_report</code>. CNV (<code>freec_config</code> → <code>freec_call_paired</code> → <code>plot_freec</code>; <code>sequenza_bam2seqz</code> → <code>sequenza_seqz_binning</code> → <code>sequenza_call</code>; <code>CNA_ASCAT</code> → <code>ASCAT_EXTRACT_PURITYPLOIDY</code>, <code>CNA_exomedepth</code>) fills <code>all_cnv</code>; WGS SVs (<code>SV_delly</code> → <code>SV_delly_filter_somatic</code> → <code>SV_delly_to_vcf</code> → <code>delly_filter</code> → <code>delly2bnd</code>, <code>SV_svaba</code> → <code>SV_sansa_anno_svaba</code>, Manta via <code>call_config_strelka_wgs</code>) fill <code>all_sv</code>.</p>
<p><strong>RNA module</strong></p>
<p>1. <strong>QC, alignment, quant</strong> — <code>fastp_trim</code>; <code>STAR_1_pass</code>, then <code>STAR_arriba_map</code>/<code>STAR_mut_map</code> re-align (plus <code>STAR_isofox_map</code> → <code>isofox_call</code>, <code>cal_exp_RSEM</code> → <code>RSEM_sort_genome</code>).
2. <strong>Fusion and immune receptors</strong> — <code>arriba_fusion</code> → <code>arriba_draw</code> (plus RSEM BAM) and <code>TRUST4_TBCR</code>.
3. <strong>Mutation and MAF</strong> — <code>link_bam</code> → <code>SplitNCigarReads</code> unlocks <code>mutect2_call</code> → <code>M2_filter_unpaired_rna</code>, <code>call_variants_HaplotypeCaller_rna</code>, <code>unpaired_freebayes_rna</code>, <code>unpaired_call_config_strelka_rna</code> → <code>unpaired_call_strelka_manta_rna</code> → <code>unpaired_strelka_filter_rna</code>, <code>lofreq_call_up</code> → <code>lofreq_norm_filter</code>, <code>unpaired_vardict_single_mode_rna</code> → <code>unpaired_filter_vardict_rna</code>, and the varscan2 RNA chain (<code>varscan2_mpileup_unpaired_rna</code> → SNP/indel calls → <code>varscan2_filter_snp</code> and the indel twin → <code>varscan2_merge_unpaired_rna</code>); each converts to MAF (<code>vcf2maf_rna_freebayes</code>, <code>vcf2maf_rna_Mutect2</code> and siblings).</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-clindet+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:WangLabCSU/oxo-flow-clindet
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-clindet` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:WangLabCSU/oxo-flow-clindet@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:WangLabCSU/oxo-flow-clindet` clones the repo into `./oxo-flow-clindet`, then `oxo-flow dry-run oxo-flow-clindet/main.oxoflow` previews it. If `./oxo-flow-clindet` already exists, reuse it and run only the dry-run command.


Needs clinical sequencing inputs — see Requirements.

## Installation

**Engine.** oxo-flow >= 0.38.0

**Toolchain.** conda or mamba on PATH (the oxo-flow conda backend builds the repo-local envs automatically) + conda envs (envs/*.yaml) for every tool/computational rule (default WES, opt-in BQSR, WGS, RNA, CaVEMan; the six all* aggregators, CM_cnv touch-only and two site-provided sansa rules declare no env): gatk4, vardict, muse, lofreq, freebayes, varscan, strelka2, manta, clindet_vep, delly, svaba, arriba, hmftools (isofox), ngs_bits (ngs_bit); CaVEMan wrapper/post-processing/core binaries have no bioconda/conda-forge packages and are built from pinned upstream sources by envs/caveman.post-deploy.sh; the VEP cache is installed via the clindet_vep env post-deploy

**Requirements.**

- Linux x86_64; oxo-flow >= 0.38.0 (CI-pinned release asset with SHA-256).
- Conda or mamba available on PATH: every computational rule runs in a repo-local conda env from envs/*.yaml, created automatically by oxo-flow; without conda/mamba, oxo-flow env check fails for every computational rule.
- Reference data: genome FASTA + .fai + .dict, target BED, dbSNP / Mills indels / gnomAD VCFs (paths in [config]); tabix indexes for annotation VCFs.
- VEP cache (GRCh38, version 110) at the configured vep_data path when enabling vcf2maf/MAF/case report with vep_cache_ready=true.
- Compute: up to 24 threads / 10 GB per rule; the optional RNA isofox stage uses a 30 GB JVM heap (isofox_mem_mb=30000) and isofox_call declares memory 36000M to leave JVM metaspace/native-overhead headroom; GATK/Picard rules create per-rule scratch dirs under ${TMPDIR:-/tmp}, so point TMPDIR at a large local disk.
- CaVEMan requires a one-time envs/caveman.post-deploy.sh build (x86_64 with 32-bit ELF support); pass --arg skip_caveman=true to omit it.
- Default gates: run_type=wes, skip_caveman=false, vep_cache_ready=false, cnv_enabled=false, run_report=true. The default WES path (with --arg skip_caveman=true and vep_cache_ready=false) produces BAMs, caller/normalized/merged VCFs and MultiQC. CaVEMan is on by default (opt out with skip_caveman=true) and requires envs/caveman.post-deploy.sh; VEP/MAF/case-report, CNV, BQSR, WGS and RNA are opt-in branches. Gate branches and rule shells are covered by dry-run and executed offline tests: CaVEMan CM_call/CM_flag/CM_germ_flag/CM_cnv, all vcf2maf_* plus MAF merge and case-report shells, CNV, BQSR, WGS/SV and RNA.
- Network only for the optional TRUST4 setup (pinned v1.1.5 commit 54967e39; pre-stage refs offline), initial conda/package downloads and the pinned CaVEMan source build.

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
oxo-flow pull gh:WangLabCSU/oxo-flow-clindet
#    (alternative: plain git clone)
#    git clone https://github.com/WangLabCSU/oxo-flow-clindet
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:WangLabCSU/oxo-flow-clindet key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy annotate_beds_file = value" aria-label="Copy annotate_beds_file =  to clipboard" data-copy="annotate_beds_file = ">annotate_beds_file</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">BED tracks used by mutation_flag — name/path TSV mirroring upstream<br>softwares_params[genome].annotate_beds dict (empty = header-only, no flags)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy arriba_blacklist = value" aria-label="Copy arriba_blacklist = test/fixtures/refs/annotations/arriba_blacklist.tsv to clipboard" data-copy="arriba_blacklist = test/fixtures/refs/annotations/arriba_blacklist.tsv">arriba_blacklist</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/arriba_blacklist.tsv</code></td>
<td class="ox-p-desc">Arriba databases (upstream softwares_params[genome].arriba.database).<br>Mini-test: blacklist + mini known_fusions/protein_domains/cytobands are<br>local files matching the 922 bp fixture reference (the whole-genome DBs<br>in the uhrigs/arriba:2.4.0 image fail to parse against it, observed live).<br>Real hg38 runs keep the container paths; the mini DBs mirror the formats 1:1.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy arriba_cytobands = value" aria-label="Copy arriba_cytobands = test/fixtures/refs/annotations/arriba_cytobands_mini.tsv to clipboard" data-copy="arriba_cytobands = test/fixtures/refs/annotations/arriba_cytobands_mini.tsv">arriba_cytobands</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/arriba_cytobands_mini.tsv</code></td>
<td class="ox-p-desc">Arriba databases (upstream softwares_params[genome].arriba.database).<br>Mini-test: blacklist + mini known_fusions/protein_domains/cytobands are<br>local files matching the 922 bp fixture reference (the whole-genome DBs<br>in the uhrigs/arriba:2.4.0 image fail to parse against it, observed live).<br>Real hg38 runs keep the container paths; the mini DBs mirror the formats 1:1.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy arriba_known_fusions = value" aria-label="Copy arriba_known_fusions = test/fixtures/refs/annotations/arriba_known_fusions_mini.tsv.gz to clipboard" data-copy="arriba_known_fusions = test/fixtures/refs/annotations/arriba_known_fusions_mini.tsv.gz">arriba_known_fusions</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/arriba_known_fusions_mini.tsv.gz</code></td>
<td class="ox-p-desc">Arriba databases (upstream softwares_params[genome].arriba.database).<br>Mini-test: blacklist + mini known_fusions/protein_domains/cytobands are<br>local files matching the 922 bp fixture reference (the whole-genome DBs<br>in the uhrigs/arriba:2.4.0 image fail to parse against it, observed live).<br>Real hg38 runs keep the container paths; the mini DBs mirror the formats 1:1.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy arriba_protein_domains = value" aria-label="Copy arriba_protein_domains = test/fixtures/refs/annotations/arriba_protein_domains_mini.gff3 to clipboard" data-copy="arriba_protein_domains = test/fixtures/refs/annotations/arriba_protein_domains_mini.gff3">arriba_protein_domains</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/arriba_protein_domains_mini.gff3</code></td>
<td class="ox-p-desc">Arriba databases (upstream softwares_params[genome].arriba.database).<br>Mini-test: blacklist + mini known_fusions/protein_domains/cytobands are<br>local files matching the 922 bp fixture reference (the whole-genome DBs<br>in the uhrigs/arriba:2.4.0 image fail to parse against it, observed live).<br>Real hg38 runs keep the container paths; the mini DBs mirror the formats 1:1.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ascat_alleles_prefix = value" aria-label="Copy ascat_alleles_prefix = test/fixtures/cnv/ascat_alleles/ to clipboard" data-copy="ascat_alleles_prefix = test/fixtures/cnv/ascat_alleles/">ascat_alleles_prefix</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/cnv/ascat_alleles/</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ascat_chroms = value" aria-label="Copy ascat_chroms = 21 to clipboard" data-copy="ascat_chroms = 21">ascat_chroms</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>21</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ascat_gc_file = value" aria-label="Copy ascat_gc_file = test/fixtures/cnv/ascat_gc.txt to clipboard" data-copy="ascat_gc_file = test/fixtures/cnv/ascat_gc.txt">ascat_gc_file</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/cnv/ascat_gc.txt</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ascat_loci_prefix = value" aria-label="Copy ascat_loci_prefix = test/fixtures/cnv/ascat_loci/ to clipboard" data-copy="ascat_loci_prefix = test/fixtures/cnv/ascat_loci/">ascat_loci_prefix</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/cnv/ascat_loci/</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ascat_rt_file = value" aria-label="Copy ascat_rt_file =  to clipboard" data-copy="ascat_rt_file = ">ascat_rt_file</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cnv_enabled = value" aria-label="Copy cnv_enabled = false to clipboard" data-copy="cnv_enabled = false">cnv_enabled</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>10</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy dbsnp = value" aria-label="Copy dbsnp = test/fixtures/refs/annotations/dbsnp_146.hg38_chr21.vcf.gz to clipboard" data-copy="dbsnp = test/fixtures/refs/annotations/dbsnp_146.hg38_chr21.vcf.gz">dbsnp</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/dbsnp_146.hg38_chr21.vcf.gz</code></td>
<td class="ox-p-desc">cgpFlagCaVEMan configs (bed-based flags dropped: no chr21 flag data)<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy dbsnp_gz = value" aria-label="Copy dbsnp_gz = test/fixtures/refs/annotations/dbsnp_146.hg38_chr21.vcf.gz to clipboard" data-copy="dbsnp_gz = test/fixtures/refs/annotations/dbsnp_146.hg38_chr21.vcf.gz">dbsnp_gz</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/dbsnp_146.hg38_chr21.vcf.gz</code></td>
<td class="ox-p-desc">MuSE sump needs a gzipped dbSNP<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy dbsnp_indel = value" aria-label="Copy dbsnp_indel = test/fixtures/refs/annotations/Mills_and_1000G_gold_standard.indels.hg38_chr21.vcf.gz to clipboard" data-copy="dbsnp_indel = test/fixtures/refs/annotations/Mills_and_1000G_gold_standard.indels.hg38_chr21.vcf.gz">dbsnp_indel</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/Mills_and_1000G_gold_standard.indels.hg38_chr21.vcf.gz</code></td>
<td class="ox-p-desc">cgpFlagCaVEMan configs (bed-based flags dropped: no chr21 flag data)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy exomedepth_bed = value" aria-label="Copy exomedepth_bed = test/fixtures/cnv/exomedepth_regions.bed to clipboard" data-copy="exomedepth_bed = test/fixtures/cnv/exomedepth_regions.bed">exomedepth_bed</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/cnv/exomedepth_regions.bed</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy exomedepth_use_target_bed = value" aria-label="Copy exomedepth_use_target_bed = true to clipboard" data-copy="exomedepth_use_target_bed = true">exomedepth_use_target_bed</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy flag_config_dir = value" aria-label="Copy flag_config_dir = test/fixtures/flag to clipboard" data-copy="flag_config_dir = test/fixtures/flag">flag_config_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/flag</code></td>
<td class="ox-p-desc">cgpFlagCaVEMan configs (bed-based flags dropped: no chr21 flag data)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy freec_chr_files = value" aria-label="Copy freec_chr_files = test/fixtures/cnv/freec_chr_fasta to clipboard" data-copy="freec_chr_files = test/fixtures/cnv/freec_chr_fasta">freec_chr_files</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/cnv/freec_chr_fasta</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy freec_chr_len_file = value" aria-label="Copy freec_chr_len_file = test/fixtures/cnv/freec_chrlen.txt to clipboard" data-copy="freec_chr_len_file = test/fixtures/cnv/freec_chrlen.txt">freec_chr_len_file</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/cnv/freec_chrlen.txt</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy freec_ini_template = value" aria-label="Copy freec_ini_template = scripts/config_exome.mini.ini to clipboard" data-copy="freec_ini_template = scripts/config_exome.mini.ini">freec_ini_template</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>scripts/config_exome.mini.ini</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy freec_sambamba = value" aria-label="Copy freec_sambamba = sambamba to clipboard" data-copy="freec_sambamba = sambamba">freec_sambamba</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>sambamba</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy genome_version = value" aria-label="Copy genome_version = hg38_chr21 to clipboard" data-copy="genome_version = hg38_chr21">genome_version</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>hg38_chr21</code></td>
<td class="ox-p-desc">Upstream Snakefile dispatch key (VALID_RUN_TYPES): wes | wgs | rna<br><span class="ox-param-usedby">used by <code>188</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy germ_caller_list = value" aria-label="Copy germ_caller_list = strelkamanta, caveman to clipboard" data-copy="germ_caller_list = strelkamanta, caveman">germ_caller_list</button></td>
<td class="ox-p-t"><code>array</code></td>
<td class="ox-p-d"><code>strelkamanta, caveman</code></td>
<td class="ox-p-desc">Caller lists (upstream run_params)<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy hmftools_ensembl_data_dir = value" aria-label="Copy hmftools_ensembl_data_dir =  to clipboard" data-copy="hmftools_ensembl_data_dir = ">hmftools_ensembl_data_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">HMF tools (isofox; excluded for hg38_chr21 upstream — needs the multi-GB<br>hmf_pipeline_resources tree, not shipped in the mini-test)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy isofox_mem_mb = value" aria-label="Copy isofox_mem_mb = 30000 to clipboard" data-copy="isofox_mem_mb = 30000">isofox_mem_mb</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>30000</code></td>
<td class="ox-p-desc">HMF tools (isofox; excluded for hg38_chr21 upstream — needs the multi-GB<br>hmf_pipeline_resources tree, not shipped in the mini-test)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy java_temp_dir = value" aria-label="Copy java_temp_dir = /tmp to clipboard" data-copy="java_temp_dir = /tmp">java_temp_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>/tmp</code></td>
<td class="ox-p-desc">Java temp dir (upstream: config[&#x27;params&#x27;][&#x27;java&#x27;][&#x27;temp_directory&#x27;])<br><span class="ox-param-usedby">used by <code>36</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy kallisto_index = value" aria-label="Copy kallisto_index =  to clipboard" data-copy="kallisto_index = ">kallisto_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Quant indexes are empty in the upstream hg38_chr21 test config — the<br>RSEM/kallisto/salmon rules only run when explicitly targeted<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy known_sites1 = value" aria-label="Copy known_sites1 = test/fixtures/refs/annotations/known_sites1.mini.vcf.gz to clipboard" data-copy="known_sites1 = test/fixtures/refs/annotations/known_sites1.mini.vcf.gz">known_sites1</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/known_sites1.mini.vcf.gz</code></td>
<td class="ox-p-desc">BQSR (upstream config[&#x27;project&#x27;][&#x27;recal_BQSR&#x27;] + resources[&#x27;varanno&#x27;][genome]):<br>recal_bqsr = false is the upstream mini-test default (recal_link symlinks the<br>dedup BAM); set true to run BaseRecalibrator + ApplyBQSR instead.<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy known_sites2 = value" aria-label="Copy known_sites2 = test/fixtures/refs/annotations/known_sites2.mini.vcf.gz to clipboard" data-copy="known_sites2 = test/fixtures/refs/annotations/known_sites2.mini.vcf.gz">known_sites2</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/known_sites2.mini.vcf.gz</code></td>
<td class="ox-p-desc">BQSR (upstream config[&#x27;project&#x27;][&#x27;recal_BQSR&#x27;] + resources[&#x27;varanno&#x27;][genome]):<br>recal_bqsr = false is the upstream mini-test default (recal_link symlinks the<br>dedup BAM); set true to run BaseRecalibrator + ApplyBQSR instead.<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mutect2_germline_vcf = value" aria-label="Copy mutect2_germline_vcf = test/fixtures/refs/annotations/gnomAD.r2.1.1.GRCh38.PASS.AC.AF.only_chr21.vcf.gz to clipboard" data-copy="mutect2_germline_vcf = test/fixtures/refs/annotations/gnomAD.r2.1.1.GRCh38.PASS.AC.AF.only_chr21.vcf.gz">mutect2_germline_vcf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/gnomAD.r2.1.1.GRCh38.PASS.AC.AF.only_chr21.vcf.gz</code></td>
<td class="ox-p-desc">Mutect2 GetPileupSummaries sites + germline resource<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mutect2_vcf = value" aria-label="Copy mutect2_vcf = test/fixtures/refs/annotations/gnomAD.r2.1.1.GRCh38.PASS.AC.AF.only_chr21.vcf.gz to clipboard" data-copy="mutect2_vcf = test/fixtures/refs/annotations/gnomAD.r2.1.1.GRCh38.PASS.AC.AF.only_chr21.vcf.gz">mutect2_vcf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/gnomAD.r2.1.1.GRCh38.PASS.AC.AF.only_chr21.vcf.gz</code></td>
<td class="ox-p-desc">Mutect2 GetPileupSummaries sites + germline resource<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ncbi_build = value" aria-label="Copy ncbi_build = GRCh38 to clipboard" data-copy="ncbi_build = GRCh38">ncbi_build</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>GRCh38</code></td>
<td class="ox-p-desc">vcf2maf / VEP (upstream: config[&#x27;softwares_params&#x27;][genome_version][&#x27;vcf2maf&#x27;])<br><span class="ox-param-usedby">used by <code>20</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy normal_fastq_r1 = value" aria-label="Copy normal_fastq_r1 = test/fixtures/reads/mini-NC_R1.fq.gz to clipboard" data-copy="normal_fastq_r1 = test/fixtures/reads/mini-NC_R1.fq.gz">normal_fastq_r1</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reads/mini-NC_R1.fq.gz</code></td>
<td class="ox-p-desc">Reads (upstream samplesheet columns Tumor_R1_file_path / Normal_R1_file_path<br>...). The sample-sheet pairs (pairs_file above) drive {pair_id}/{experiment}/<br>{control} fan-out; these config paths are the fixture FASTQ locations.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy normal_fastq_r2 = value" aria-label="Copy normal_fastq_r2 = test/fixtures/reads/mini-NC_R2.fq.gz to clipboard" data-copy="normal_fastq_r2 = test/fixtures/reads/mini-NC_R2.fq.gz">normal_fastq_r2</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reads/mini-NC_R2.fq.gz</code></td>
<td class="ox-p-desc">Reads (upstream samplesheet columns Tumor_R1_file_path / Normal_R1_file_path<br>...). The sample-sheet pairs (pairs_file above) drive {pair_id}/{experiment}/<br>{control} fan-out; these config paths are the fixture FASTQ locations.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy output_dir = value" aria-label="Copy output_dir = mini_test to clipboard" data-copy="output_dir = mini_test">output_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>mini_test</code></td>
<td class="ox-p-desc">Upstream Snakefile dispatch key (VALID_RUN_TYPES): wes | wgs | rna<br><span class="ox-param-usedby">used by <code>188</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy recal_bqsr = value" aria-label="Copy recal_bqsr = false to clipboard" data-copy="recal_bqsr = false">recal_bqsr</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">BQSR (upstream config[&#x27;project&#x27;][&#x27;recal_BQSR&#x27;] + resources[&#x27;varanno&#x27;][genome]):<br>recal_bqsr = false is the upstream mini-test default (recal_link symlinks the<br>dedup BAM); set true to run BaseRecalibrator + ApplyBQSR instead.<br><span class="ox-param-usedby">used by <code>9</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy reference = value" aria-label="Copy reference = test/fixtures/refs/sequence/Homo_sapiens_assembly38_chr21.fasta to clipboard" data-copy="reference = test/fixtures/refs/sequence/Homo_sapiens_assembly38_chr21.fasta">reference</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/sequence/Homo_sapiens_assembly38_chr21.fasta</code></td>
<td class="ox-p-desc">Resources (upstream: config[&#x27;resources&#x27;][genome_version])<br><span class="ox-param-usedby">used by <code>103</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy reference_dict = value" aria-label="Copy reference_dict = test/fixtures/refs/sequence/Homo_sapiens_assembly38_chr21.dict to clipboard" data-copy="reference_dict = test/fixtures/refs/sequence/Homo_sapiens_assembly38_chr21.dict">reference_dict</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/sequence/Homo_sapiens_assembly38_chr21.dict</code></td>
<td class="ox-p-desc">Resources (upstream: config[&#x27;resources&#x27;][genome_version])<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rna_caller_list = value" aria-label="Copy rna_caller_list = freebayes, HaplotypeCaller, lofreq, Mutect2, vardict, varscan2 to clipboard" data-copy="rna_caller_list = freebayes, HaplotypeCaller, lofreq, Mutect2, vardict, varscan2">rna_caller_list</button></td>
<td class="ox-p-t"><code>array</code></td>
<td class="ox-p-d"><code>freebayes, HaplotypeCaller, lofreq, Mutect2, vardict, varscan2</code></td>
<td class="ox-p-desc">RNA SNV callers for the vcf2maf merge tail (upstream<br>run_params.rna_caller_list in mini_test_data/rna/fusion/data/test_rna.yaml;<br>matches the six unrolled vcf2maf_rna_* rules in rules/rna/60_vcf2maf_merge.oxoflow)<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rna_fastq_r1 = value" aria-label="Copy rna_fastq_r1 = test/fixtures/reads/mini-T_RNA_R1.fq.gz to clipboard" data-copy="rna_fastq_r1 = test/fixtures/reads/mini-T_RNA_R1.fq.gz">rna_fastq_r1</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reads/mini-T_RNA_R1.fq.gz</code></td>
<td class="ox-p-desc">RNA (upstream wrapper/rna.smk; run_type = &quot;rna&quot;). Default stages:<br>[arriba, call_mut]; quant/isofox rules run when explicitly targeted.<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rna_fastq_r2 = value" aria-label="Copy rna_fastq_r2 = test/fixtures/reads/mini-T_RNA_R2.fq.gz to clipboard" data-copy="rna_fastq_r2 = test/fixtures/reads/mini-T_RNA_R2.fq.gz">rna_fastq_r2</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reads/mini-T_RNA_R2.fq.gz</code></td>
<td class="ox-p-desc">RNA (upstream wrapper/rna.smk; run_type = &quot;rna&quot;). Default stages:<br>[arriba, call_mut]; quant/isofox rules run when explicitly targeted.<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rna_gtf = value" aria-label="Copy rna_gtf = test/fixtures/refs/annotations/mini_chr21.gtf to clipboard" data-copy="rna_gtf = test/fixtures/refs/annotations/mini_chr21.gtf">rna_gtf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/annotations/mini_chr21.gtf</code></td>
<td class="ox-p-desc">RNA (upstream wrapper/rna.smk; run_type = &quot;rna&quot;). Default stages:<br>[arriba, call_mut]; quant/isofox rules run when explicitly targeted.<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy rsem_index = value" aria-label="Copy rsem_index =  to clipboard" data-copy="rsem_index = ">rsem_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Quant indexes are empty in the upstream hg38_chr21 test config — the<br>RSEM/kallisto/salmon rules only run when explicitly targeted<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_report = value" aria-label="Copy run_report = true to clipboard" data-copy="run_report = true">run_report</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">Report stages (upstream <code>stages</code>): case_report + multiqc are ON in the port<br>default; set run_report = false to match the upstream mini-test default.<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_type = value" aria-label="Copy run_type = wes to clipboard" data-copy="run_type = wes">run_type</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>wes</code></td>
<td class="ox-p-desc">Upstream Snakefile dispatch key (VALID_RUN_TYPES): wes | wgs | rna<br><span class="ox-param-usedby">used by <code>188</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sage_ref_genome_version = value" aria-label="Copy sage_ref_genome_version = 38 to clipboard" data-copy="sage_ref_genome_version = 38">sage_ref_genome_version</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>38</code></td>
<td class="ox-p-desc">HMF tools (isofox; excluded for hg38_chr21 upstream — needs the multi-GB<br>hmf_pipeline_resources tree, not shipped in the mini-test)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy salmon_index = value" aria-label="Copy salmon_index =  to clipboard" data-copy="salmon_index = ">salmon_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Quant indexes are empty in the upstream hg38_chr21 test config — the<br>RSEM/kallisto/salmon rules only run when explicitly targeted<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sansa_call = value" aria-label="Copy sansa_call = sansa to clipboard" data-copy="sansa_call = sansa">sansa_call</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>sansa</code></td>
<td class="ox-p-desc">SV annotation branch (issue #7; upstream WGS SV rules gate on the sansa<br>software config being present — absent upstream by default, so these are<br>off by default and the port mirrors that with empty keys = zero instances).<br>sansa_db/sansa_g: the sansa annotate -a database and -g gene-model inputs<br>(upstream softwares.sansa[&lt;genome_version&gt;].{db,g}); sansa_call: the<br>binary/invocation (upstream config[softwares][sansa][call]).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sansa_db = value" aria-label="Copy sansa_db =  to clipboard" data-copy="sansa_db = ">sansa_db</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">SV annotation branch (issue #7; upstream WGS SV rules gate on the sansa<br>software config being present — absent upstream by default, so these are<br>off by default and the port mirrors that with empty keys = zero instances).<br>sansa_db/sansa_g: the sansa annotate -a database and -g gene-model inputs<br>(upstream softwares.sansa[&lt;genome_version&gt;].{db,g}); sansa_call: the<br>binary/invocation (upstream config[softwares][sansa][call]).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sansa_g = value" aria-label="Copy sansa_g =  to clipboard" data-copy="sansa_g = ">sansa_g</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">SV annotation branch (issue #7; upstream WGS SV rules gate on the sansa<br>software config being present — absent upstream by default, so these are<br>off by default and the port mirrors that with empty keys = zero instances).<br>sansa_db/sansa_g: the sansa annotate -a database and -g gene-model inputs<br>(upstream softwares.sansa[&lt;genome_version&gt;].{db,g}); sansa_call: the<br>binary/invocation (upstream config[softwares][sansa][call]).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sequenza_gc_wiggle = value" aria-label="Copy sequenza_gc_wiggle = test/fixtures/cnv/sequenza_gc.wig to clipboard" data-copy="sequenza_gc_wiggle = test/fixtures/cnv/sequenza_gc.wig">sequenza_gc_wiggle</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/cnv/sequenza_gc.wig</code></td>
<td class="ox-p-desc">CNV branch (upstream somatic_cnv_list; mini-test default = [notrun]<br>sentinel -&gt; off). Set true to run the ported subset<br>(freec/sequenza/exomedepth/ASCAT — purple/amber/cobalt/facets need the<br>upstream&#x27;s custom containers, see rules/80_cnv.oxoflow).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy somatic_caller_list = value" aria-label="Copy somatic_caller_list = HaplotypeCaller, vardict, varscan2, muse, Mutect2 to clipboard" data-copy="somatic_caller_list = HaplotypeCaller, vardict, varscan2, muse, Mutect2">somatic_caller_list</button></td>
<td class="ox-p-t"><code>array</code></td>
<td class="ox-p-d"><code>HaplotypeCaller, vardict, varscan2, muse, Mutect2</code></td>
<td class="ox-p-desc">Caller lists (upstream run_params)<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy star_index = value" aria-label="Copy star_index = test/fixtures/refs/star_index to clipboard" data-copy="star_index = test/fixtures/refs/star_index">star_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/refs/star_index</code></td>
<td class="ox-p-desc">STAR index built inline by STAR_1_pass when missing (upstream ships a<br>pre-built index; the synthetic fixture reference needs its own)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy svanno_gtf = value" aria-label="Copy svanno_gtf =  to clipboard" data-copy="svanno_gtf = ">svanno_gtf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">svanno: gatk SVAnnotate needs a protein-coding GTF (upstream<br>resources[genome_version].GTF). Empty default = rule never runs.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy target_bed = value" aria-label="Copy target_bed = test/fixtures/bed/exome_target_hg38_chr21.bed to clipboard" data-copy="target_bed = test/fixtures/bed/exome_target_hg38_chr21.bed">target_bed</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/bed/exome_target_hg38_chr21.bed</code></td>
<td class="ox-p-desc">Resources (upstream: config[&#x27;resources&#x27;][genome_version])<br><span class="ox-param-usedby">used by <code>33</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trust4_dir = value" aria-label="Copy trust4_dir = resources/softwares/TRUST4 to clipboard" data-copy="trust4_dir = resources/softwares/TRUST4">trust4_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>resources/softwares/TRUST4</code></td>
<td class="ox-p-desc">TRUST4 (upstream softwares_params[genome].trust4; git-cloned at rule<br>runtime into trust4_dir when trust4_f is missing — not in default stages)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trust4_f = value" aria-label="Copy trust4_f = resources/softwares/TRUST4/hg38_bcrtcr.fa to clipboard" data-copy="trust4_f = resources/softwares/TRUST4/hg38_bcrtcr.fa">trust4_f</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>resources/softwares/TRUST4/hg38_bcrtcr.fa</code></td>
<td class="ox-p-desc">TRUST4 (upstream softwares_params[genome].trust4; git-cloned at rule<br>runtime into trust4_dir when trust4_f is missing — not in default stages)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trust4_ref = value" aria-label="Copy trust4_ref = resources/softwares/TRUST4/human_IMGT+C.fa to clipboard" data-copy="trust4_ref = resources/softwares/TRUST4/human_IMGT+C.fa">trust4_ref</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>resources/softwares/TRUST4/human_IMGT+C.fa</code></td>
<td class="ox-p-desc">TRUST4 (upstream softwares_params[genome].trust4; git-cloned at rule<br>runtime into trust4_dir when trust4_f is missing — not in default stages)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy tumor_fastq_r1 = value" aria-label="Copy tumor_fastq_r1 = test/fixtures/reads/mini-T_R1.fq.gz to clipboard" data-copy="tumor_fastq_r1 = test/fixtures/reads/mini-T_R1.fq.gz">tumor_fastq_r1</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reads/mini-T_R1.fq.gz</code></td>
<td class="ox-p-desc">Reads (upstream samplesheet columns Tumor_R1_file_path / Normal_R1_file_path<br>...). The sample-sheet pairs (pairs_file above) drive {pair_id}/{experiment}/<br>{control} fan-out; these config paths are the fixture FASTQ locations.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy tumor_fastq_r2 = value" aria-label="Copy tumor_fastq_r2 = test/fixtures/reads/mini-T_R2.fq.gz to clipboard" data-copy="tumor_fastq_r2 = test/fixtures/reads/mini-T_R2.fq.gz">tumor_fastq_r2</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/reads/mini-T_R2.fq.gz</code></td>
<td class="ox-p-desc">Reads (upstream samplesheet columns Tumor_R1_file_path / Normal_R1_file_path<br>...). The sample-sheet pairs (pairs_file above) drive {pair_id}/{experiment}/<br>{control} fan-out; these config paths are the fixture FASTQ locations.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy unpaired_caller_list = value" aria-label="Copy unpaired_caller_list = Mutect2, HaplotypeCaller, varscan2, strelka, vardict, lofreq, freebayes to clipboard" data-copy="unpaired_caller_list = Mutect2, HaplotypeCaller, varscan2, strelka, vardict, lofreq, freebayes">unpaired_caller_list</button></td>
<td class="ox-p-t"><code>array</code></td>
<td class="ox-p-d"><code>Mutect2, HaplotypeCaller, varscan2, strelka, vardict, lofreq, freebayes</code></td>
<td class="ox-p-desc">Tumor-only callers (upstream run_params.tumor_only_caller; upstream default<br>is [sage] — needs the custom hmftools container, so the port defaults to<br>the seven portable callers, see rules/70_unpaired.oxoflow)<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy vep_cache_ready = value" aria-label="Copy vep_cache_ready = false to clipboard" data-copy="vep_cache_ready = false">vep_cache_ready</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">VEP needs a local cache at {vep_data}/{vep_species} (~10GB download; the<br>fixture kit does not ship it). The vcf2maf rules and the downstream MAF<br>merge/flag/cancer-report tail gate on this flag — set true once the cache<br>is in place (upstream fails hard without it).<br><span class="ox-param-usedby">used by <code>28</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy vep_cache_version = value" aria-label="Copy vep_cache_version = 110 to clipboard" data-copy="vep_cache_version = 110">vep_cache_version</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>110</code></td>
<td class="ox-p-desc">vcf2maf / VEP (upstream: config[&#x27;softwares_params&#x27;][genome_version][&#x27;vcf2maf&#x27;])<br><span class="ox-param-usedby">used by <code>20</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy vep_data = value" aria-label="Copy vep_data = resources/ref_genome/hg38/vep to clipboard" data-copy="vep_data = resources/ref_genome/hg38/vep">vep_data</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>resources/ref_genome/hg38/vep</code></td>
<td class="ox-p-desc">vcf2maf / VEP (upstream: config[&#x27;softwares_params&#x27;][genome_version][&#x27;vcf2maf&#x27;])<br><span class="ox-param-usedby">used by <code>20</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy vep_species = value" aria-label="Copy vep_species = homo_sapiens to clipboard" data-copy="vep_species = homo_sapiens">vep_species</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>homo_sapiens</code></td>
<td class="ox-p-desc">vcf2maf / VEP (upstream: config[&#x27;softwares_params&#x27;][genome_version][&#x27;vcf2maf&#x27;])<br><span class="ox-param-usedby">used by <code>20</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy wes_pon = value" aria-label="Copy wes_pon =  to clipboard" data-copy="wes_pon = ">wes_pon</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Upstream hg38_chr21 has no panel of normals (WES_PON: null) — leave empty<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy wgs_pon = value" aria-label="Copy wgs_pon =  to clipboard" data-copy="wgs_pon = ">wgs_pon</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Upstream hg38_chr21 has no panel of normals (WES_PON: null) — leave empty<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view" open>
<summary>DNA — WES/WGS paired, germline, CNV, tumor-only unpaired</summary>
<div class="ox-dag-card">
<a href="/assets/dag/oxo-flow-clindet-dna.svg?v=9717a1c6e5" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-clindet-dna.svg?v=9717a1c6e5" alt="oxo-flow-clindet dna flow view" loading="lazy"></a>
<p class="ox-dag-note">Stations are the sub-flow's modules; a stage name above the module set tells what the module does. Unconnected stations are conditional or auxiliary modules without a dataflow edge on the template DAG (clindet: QC, Isofox).</p>
</div>
</details>
<details class="ox-flow-view" open>
<summary>RNA — fusion calling, unpaired SNV callers, isofox/quantifiers (run with -t)</summary>
<div class="ox-dag-card">
<a href="/assets/dag/oxo-flow-clindet-rna.svg?v=3e69b6e84d" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-clindet-rna.svg?v=3e69b6e84d" alt="oxo-flow-clindet rna flow view" loading="lazy"></a>
<p class="ox-dag-note">Stations are the sub-flow's modules; a stage name above the module set tells what the module does. Unconnected stations are conditional or auxiliary modules without a dataflow edge on the template DAG (clindet: QC, Isofox).</p>
</div>
</details>
<details class="ox-flow-view">
<summary>Exact rule DAG (multi-route truth — operational view)</summary>
<div class="ox-dag-card ox-dag-card--wide">
<a href="/assets/dag/oxo-flow-clindet-rules.svg?v=230d2125f0" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-clindet-rules.svg?v=230d2125f0" alt="oxo-flow-clindet rule-level detail" loading="lazy"></a>
</div>
</details>
<details class="ox-flow-view">
<summary>Overview — all modules</summary>
<div class="ox-dag-card ox-dag-card--wide" markdown="1">

<a href="/assets/dag/oxo-flow-clindet.svg?v=971520e3ae" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-clindet.svg?v=971520e3ae" alt="oxo-flow-clindet pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-clindet — Cancer genome and transcriptome workflow ported from zyllifeworld/clindet @ 360c81d6 in its upstream single-entry form: one workflow file, [config] run_type (wes|wgs|rna) selects the rule tree, and paired vs tumor-only WES is derived per pair from the sample sheet.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- ASCAT_EXTRACT_PURITYPLOIDY
- CM_call
- CM_cnv
- CM_flag
- CM_germ_flag
- CNA_ASCAT
- CNA_exomedepth
- M2_SNC
- M2_SNC_wgs
- M2_ST
- M2_ST_wgs
- M2_contam
- M2_contam_wgs
- M2_filter
- M2_filter_unpaired
- M2_filter_unpaired_rna
- M2_filter_wgs
- RSEM_sort_genome
- STAR_1_pass
- STAR_arriba_map
- STAR_index
- STAR_isofox_map
- STAR_mut_map
- SV_delly
- SV_delly_filter_somatic
- SV_delly_germ
- SV_delly_sample_tsv
- SV_delly_to_vcf
- SV_sansa_anno_svaba
- SV_sansa_annodelly
- SV_svaba
- SV_svanno_svaba
- SplitNCigarReads
- TRUST4_TBCR
- TRUST4_setup
- all
- all_cnv
- all_cnv_unpaired
- all_sv
- all_unpaired
- all_unpaired_maf
- all_vcf
- apply_base_quality_recalibration_normal
- apply_base_quality_recalibration_tumor
- apply_base_quality_recalibration_tumor_unpaired
- arriba_draw
- arriba_fusion
- bam_flagstat_normal
- bam_flagstat_tumor
- bed_to_interval_list
- cal_exp_RSEM
- call_config_strelka
- call_config_strelka_wgs
- call_strelka_manta_germline
- call_strelka_manta_wgs
- call_strelka_somatic_manta
- call_strelka_somatic_manta_wgs
- call_variants_HaplotypeCaller
- call_variants_HaplotypeCaller_rna
- call_variants_HaplotypeCaller_wgs
- combined_multiqc
- combined_multiqc_prep_multiqc_data
- delly2bnd
- delly_filter
- extract_lumpy_evidence_normal
- extract_lumpy_evidence_tumor
- fastp_normal_sample
- fastp_trim
- fastp_tumor_sample
- fastp_tumor_sample_unpaired
- flag_mutation_pairead_maf
- freec_call_paired
- freec_call_unpaired
- freec_config
- isofox_call
- kallisto
- known_sites_index
- link_bam
- lofreq_call_up
- lofreq_norm_filter
- lofreq_somatic_unpaired
- lumpy_call_paired
- lumpy_svtyper_paired
- make_region_bed_list
- map_reads_normal
- map_reads_tumor
- map_reads_tumor_unpaired
- mark_duplicates_normal
- mark_duplicates_tumor
- mark_duplicates_tumor_unpaired
- merge_paired_germ_maf
- merge_paired_germ_maf_no_caveman
- merge_paired_maf
- merge_paired_vcf
- merge_rna_maf
- merge_strelka_manta
- merge_strelka_manta_wgs
- merge_strelka_somatic_manta
- merge_strelka_somatic_manta_wgs
- merge_unpaired_maf
- merge_unpaired_vcf
- muse_call
- muse_call_wgs
- muse_sump
- muse_sump_wgs
- mutect2
- mutect2_call
- mutect2_wgs
- ngs_bit_mapping_normal
- ngs_bit_mapping_tumor
- ngs_bit_sample_gender
- norm_filter_HaplotypeCaller
- norm_filter_freebayes
- picard_collect_wes_normal
- picard_collect_wes_tumor
- picard_collect_wgs_normal
- picard_collect_wgs_tumor
- picard_flength_wgs_normal
- picard_flength_wgs_tumor
- plot_freec
- plot_freec_unpaired
- prep_multiqc_data
- prep_multiqc_data_tumor_only
- prep_multiqc_data_wgs
- recal_link_normal
- recal_link_tumor
- recal_link_tumor_unpaired
- recalibrate_base_qualities_normal
- recalibrate_base_qualities_tumor
- recalibrate_base_qualities_tumor_unpaired
- reference_bwa_index
- reference_index
- run_cancer_report
- salmon
- sequenza_bam2seqz
- sequenza_call
- sequenza_seqz_binning
- split_maf_snp_indel
- target_bed_index
- unpair_freec_config
- unpair_lofreq_filter
- unpaired_call_config_strelka
- unpaired_call_config_strelka_rna
- unpaired_call_strelka_manta
- unpaired_call_strelka_manta_rna
- unpaired_call_variants_HaplotypeCaller
- unpaired_filter_vardict
- unpaired_filter_vardict_rna
- unpaired_freebayes
- unpaired_freebayes_rna
- unpaired_mutect2_call
- unpaired_strelka_filter
- unpaired_strelka_filter_rna
- unpaired_vardict_single_mode
- unpaired_vardict_single_mode_rna
- vardict_filter_somatic
- vardict_filter_somatic_wgs
- vardict_paired_mode
- vardict_paired_mode_wgs
- vardict_wgs_bed_wgs
- varscan2_call
- varscan2_call_unpaired_indel
- varscan2_call_unpaired_indel_rna
- varscan2_call_unpaired_snp
- varscan2_call_unpaired_snp_rna
- varscan2_call_wgs
- varscan2_filter_indel
- varscan2_filter_snp
- varscan2_merge_somatic
- varscan2_merge_somatic_wgs
- varscan2_merge_unpaired
- varscan2_merge_unpaired_rna
- varscan2_mpileup
- varscan2_mpileup_unpaired
- varscan2_mpileup_unpaired_rna
- varscan2_mpileup_wgs
- varscan2_processSomatic
- varscan2_processSomatic_wgs
- varscan2_som_filter
- varscan2_som_filter_wgs
- vcf2maf_HaplotypeCaller
- vcf2maf_Mutect2
- vcf2maf_germ_caveman
- vcf2maf_germ_strelkamanta
- vcf2maf_muse
- vcf2maf_rna_HaplotypeCaller
- vcf2maf_rna_Mutect2
- vcf2maf_rna_freebayes
- vcf2maf_rna_lofreq
- vcf2maf_rna_vardict
- vcf2maf_rna_varscan2
- vcf2maf_unpaired_HaplotypeCaller
- vcf2maf_unpaired_Mutect2
- vcf2maf_unpaired_freebayes
- vcf2maf_unpaired_lofreq
- vcf2maf_unpaired_strelka
- vcf2maf_unpaired_vardict
- vcf2maf_unpaired_varscan2
- vcf2maf_vardict
- vcf2maf_varscan2
- vcf_norm_HaplotypeCaller
- vcf_norm_Mutect2
- vcf_norm_germline_caveman
- vcf_norm_germline_strelkamanta
- vcf_norm_muse
- vcf_norm_vardict
- vcf_norm_varscan2

**Excluded**

- RNA alternative splicing (upstream 360c81d6: workflow/RNA/rules/splicing.smk + envs/spladder.yaml + scripts/detect_strandness.py and select_suppa_fields.py + the RNA mapping single-end/layout refactor): STAR_splice_map, splicing_salmon_quant, splicing_detect_strandness, splicing_read_length, splicing_rmats (rMATS), splicing_majiq_ini/build/psi + splicing_voila_modulize/tsv (MAJIQ/Voila), splicing_suppa2_events/tpm/suppa2, splicing_spladder — MAJIQ needs an academic license and a custom Singularity image, the other callers need splicing transcriptome/event references not shipped in the mini fixture, and end-to-end RNA testing is out of scope; the ported RNA path stays draft
- CNV: purple/amber/cobalt/FACETS — HMF/Sanger custom containers (hmftools.sif, facets-suite image) + multi-GB hmf_pipeline_resources / snp-pileup PoN trees built via the upstream pull_zenodo run type; unpaired purple (upstream unpaired/CNV/purple.smk) also needs sage VCF + HMF resources and remains excluded, while unpaired Control-FREEC IS ported for tumor-only WES pairs under a pair-level wildcard.control == '' + run_type == 'wes' gate (unpair_freec_config / freec_call_unpaired / plot_freec_unpaired / all_cnv_unpaired; no [control] section, forceGC=1); WGS unpaired is not wired because the port has no WGS unpaired BAM producers; the conda-portable paired subset freec/sequenza/exomedepth/ASCAT and tumor-only freec are covered by executed offline CNV suites (not part of the default WES path)
- CNV: SM_check / CNA_ABSOLUTE_GISTIC / CNA_Battenberg — marked 'for future development' upstream (workflow/WES/rules/rtm/paired/CNV.smk comment); ABSOLUTE/GISTIC2 are Broad tools without conda packages (same family: WGS ASCAT_GISTIC), Battenberg needs the cgpbattenberg sif + 1000G impute reference data
- SV: gridss/BRASS/linx/igcaller/jasmine — upstream custom sifs (gridss 2.13.2, brass634, linx, jasminesv) or hardcoded local software paths (/public/ClinicalExam/...) plus Sanger/HMF reference trees (the merge chain continues into SV_merge_final — bcftools filter SUPP>=2); delly/svaba/lumpy+svtyper/Manta ARE ported
- unpaired-mode callers beyond the seven portable ones (note: some of these tools do have paired variants upstream — pindel cgppindel PI_ggz, deepvariant WES/WGS SNV/DeepVariant.smk, sage — the exclusion covers their custom containers either way) (sage/deepvariant/pindel/octopus/UnifiedGeniTyper — custom containers) + WGS Battenberg/ecDNA/VirusScan (custom containers + resource trees)
- conpair contamination check — custom conpair_latest.sif container
- ASCATsc (feeds the BRASS input chain; HMF ASCATsc.R) + multi-lane entry variant (mapping_muliti.smk) — non-default-path variants
- Mutect2 PoN build chain (upstream WES/WGS SNV/Mutect2_pon.smk: call_variants_pon / pon_GB / M2_CSPN / M2_ST / M2_SNC / M2_contam / M2_filter; and pon_facetsCH in WES/WGS CNV/facets.smk) — D-class excluded because it needs the excluded FACETS family (snp-pileup/FACETS container inputs and a facility-specific GenomicsDB workspace); the portable surface is a user-supplied tabix-indexed PoN VCF passed via config.pon (fallback) or config.wes_pon/config.wgs_pon to the four Mutect2 callers as GATK -pon, with fail-fast validation for missing/empty/unindexed files and --germline-resource always passed; see README 'Mutect2 panel of normals (PoN)'
- BIC-seq2 (upstream WES workflow/WES/rules/rtm/paired/CNV/bicseq2.smk + WGS workflow/WGS/rules/rtm/paired/CNV/bicseq.smk): WES rules are incomplete stubs (blank input/conda/output/params, undefined {params.ref_dif}, `touch {ouput.log}` typo); WGS bicseq.smk is not included by CNV.smk and references undefined $bam_processing_lib/$tumor_bam/$ref/$norm_map; workflow/WES/scripts/bicseq2/bicseq2_norm.sh hardcodes b37 chr1-23 names and local site paths and writes $bam.bam.stats beside the input BAM. Conda has bicseq2-norm 0.2.4 and bicseq2-seg 0.7.2 components, but there is no runnable upstream pipeline to port faithfully
- esvee (upstream WGS workflow/WGS/rules/rtm/paired/SV/esvee.smk): only esvee_prep is active and the file is not included by SV.smk; the depth/assembly/caller rules are commented out, so upstream has no complete caller; esvee_prep hardcodes ~/softwares/hmftools/esvee_v1.0-rc.5.jar and ~/.conda/envs/snake/bin/sambamba, requires the HMF esvee known_fusion_bed resource tree and misnames its output SV_gridss_{sample}.vcf; bioconda hmftools-esvee 2.0.1 exists, but porting it would be a new implementation rather than this upstream rule
- lancet2 (upstream WES workflow/WES/rules/rtm/paired/SNV/Lancet2.smk): not included by WES SNV.smk; uses the custom upstream registry container for lancet:v2.8.6-main-6b2317c8 (singularity.yaml) and writes {input.regions}.lancet2 beside the shared target BED (cross-pair race); no conda-portable upstream branch
- moalmanac (upstream workflow/common/rules/case_report.smk): moalmanac_annotation invokes hardcoded /moalmanac/moalmanac.py and /moalmanac/{config,annotation-databases,preclinical-databases}.ini inside the vanallenlab/moalmanac:latest container, hardcodes tumor_type SKCM, and requires the excluded FACETS .cna.txt + ASCAT purity/ploidy outputs; split_maf_snp_indel is ported separately
- orange + bamMetrics WGS report (upstream workflow/WGS/rules/report/orange.smk): not included by the WGS Snakefile; bamMetrics_tumor invokes HMF bamtools with non-standard -output_id/-sample/-bam_file flags (not bioconda bamtools); orange has a trailing-dot output syntax error, {outpur.output_dir}/{input.putple} typos, consumes excluded linx/purple/sage outputs and HMF hmf_pipeline_resources orange doid/cohort/driver-gene/ensembl/signatures trees, plus a hmftools-pave container
- Other non-ported callers/utilities: sentieon WGS paired caller (WGS SNV/sentieon.smk; the RNA-side sentieon chain is already noted in the port), summary_softwares version grid (common summary_softwares.smk; the port substitutes conda env versions in MultiQC)
- Reference-data/setup rule family (upstream setup/* download_* x19, build_b37_ref / build_hg38_ref / build_bwa_index / build_star_index / rsem_star_index etc.) — the README records the concept (reference-data utilities without a mini fixture, not ported); these rule names are not individually listed upstream-side documents — see the README setup note

**Not applicable** (upstream-absent features, boilerplate, dead code, deliberate non-goals — see the excluded-key taxonomy in [Traitome/oxo-flow#267](https://github.com/Traitome/oxo-flow/issues/267))

- sansa-annotation (SV_sansa_*) + svaba svanno — gated on an upstream sansa config absent from the mini test (svanno additionally needs the GTF, empty in the mini test)
- telomerecat — marked 'departed' upstream (workflow/WGS/rules/mapping.smk)
- WES rules/filtering.smk select_calls / hard_filter_calls / recalibrate_calls / merge_calls — upstream dead chain (the `results/genotyped/all.vcf.gz` input has no producer in the tree), so nothing to port

## Live-test profile

Published bench evidence (2026-12-30, oxo-flow 0.38.1, exit 0) covers the default WES paired and tumor-only paths: 73 tasks succeeded across 207 rules with skip_caveman=true and the shipped default vep_cache_ready=false. CaVEMan (CM_*), the VEP/vcf2maf/MAF/case-report tail, opt-in BQSR/CNV and the WGS/RNA trees are not exercised by that published run. The repository's docs/verification.md separately records 2026-12-30 live branch verification runs (WES VEP/vcf2maf + full MAF/report tail 94/94 rules; WES CNV with cnv_fixture_fallback=true 87/87; WGS CNV 76/76; RNA with VEP 69/69) that are not published as fleet evidence.

**Profile overrides**

- --arg skip_caveman=true
- vep_cache_ready=false (shipped default)
- recal_bqsr=false (default; opt-in off)
- cnv_enabled=false (default; opt-in off)

**Not exercised by the live run**

- CaVEMan branch (CM_*; no container directives: envs/caveman.yaml installs dependencies and envs/caveman.post-deploy.sh builds the pinned upstream CaVEMan sources one time; requires x86_64 host with 32-bit ELF support; default skip_caveman=false keeps the branch on once the post-deploy hook succeeds)
- VEP / vcf2maf / MAF merge / region flagging / cancer-report tail (gated off at vep_cache_ready=false; repo docs/verification.md records a separate 2026-12-30 94/94 live branch verification run)
- opt-in BQSR (recal_bqsr=true)
- opt-in CNV (cnv_enabled=true; repo docs/verification.md records separate 2026-12-30 87/87 WES CNV and 76/76 WGS CNV live branch runs)
- WGS tree (run_type=wgs) and RNA tree (run_type=rna); repo docs/verification.md records separate 2026-12-30 live branch runs (WGS CNV 76/76, RNA with VEP 69/69), not published as fleet evidence

Source: [workflow repository README](https://github.com/WangLabCSU/oxo-flow-clindet/blob/2ab4960d60558a1428ec6e22f771f6f1c896a625/README.md#verified-scope-and-limitations).

## Fidelity

| Upstream process/rule | oxo-flow rule | Tool (version) | Notes |
|---|---|---|---|
| fastp (T/N) | `fastp_tumor_sample` / `fastp_normal_sample` | fastp | identical flags (`-w 8 -Q -c -L`) |
| bam flagstat (T/N) | `bam_flagstat_tumor` / `bam_flagstat_normal` | samtools | identical command |
| map_reads (T/N) | `map_reads_tumor` / `map_reads_normal` | bwa >=0.7.18, samtools | `bwa mem -MR` + `fixmate` + `sort` |
| mark_duplicates (T/N) | `mark_duplicates_tumor` / `mark_duplicates_normal` | gatk4 4.6.2.0 (container) | `MarkDuplicates --CREATE_INDEX true`, `VALIDATION_STRINGENCY SILENT` |
| recal_link (T/N) | `recal_link_tumor` / `recal_link_normal` | ln -s | `when = "!config.recal_bqsr"` (upstream mini-test default `recal_BQSR: False`) |
| recalibrate_base_qualities (T/N) | `recalibrate_base_qualities_tumor` / `recalibrate_base_qualities_normal` | gatk4 (container) | `BaseRecalibrator --use-original-qualities`, known-sites = upstream varanno KNOWN_SITES1/2; `when = "config.recal_bqsr"` |
| apply_base_quality_recalibration (T/N) | `apply_base_quality_recalibration_tumor` / `apply_base_quality_recalibration_normal` | gatk4 (container) | `ApplyBQSR -use-original-qualities` + `samtools index`; `when = "config.recal_bqsr"` |
| bed_to_interval_list | `bed_to_interval_list` | gatk4 (container) | `BedToIntervalList --SORT true` |
| picard_collect_wes (T/N) | `picard_collect_wes_tumor` / `picard_collect_wes_normal` | gatk4 (container) | `CollectHsMetrics` |
| call_variants_HaplotypeCaller | `call_variants_HaplotypeCaller` | gatk4 (container) | identical `-A` annotation flags |
| vardict_paired_mode | `vardict_paired_mode` | vardict-java 1.8.3 (container) | `vardict-java` + `testsomatic.R` + `var2vcf_paired.pl` |
| vardict_filter_somatic | `vardict_filter_somatic` | bcftools >=1.22 | StrongSomatic/LikelySomatic + `SSF <= 0.05` |
| varscan2 mpileup/call/processSomatic/filter | `varscan2_mpileup` … `merge_somatic` | varscan 2.4.6, samtools, bcftools | `--strand-filter 1`, `--output-vcf 1`, concat chain |
| muse_call / muse_sump | `muse_call` / `muse_sump` | muse 2.1.2 (container) | `sump -E -n {threads} -D {dbsnp_gz}` |
| mutect2 chain | `M2_ST`/`M2_SNC`/`M2_contam`/`mutect2`/`M2_filter` | gatk4 (container) | `-pon` only when `wes_pon` set (upstream hg38_chr21 has none) |
| call_config_strelka | `call_config_strelka` | manta | `configManta.py --exome --callRegions` |
| call_strelka_manta_germline | `call_strelka_manta_germline` | strelka2, manta | `configureStrelkaGermlineWorkflow` + `runWorkflow.py` |
| merge_strelka_manta | `merge_strelka_manta` | bcftools | upstream `{params.indel}` bug fixed (single concat+sort) |
| strelka somatic (via manta) | `call_strelka_somatic_manta` + `merge_strelka_somatic_manta` | strelka2, manta, bcftools | same pipeline on somatic config |
| CM_cnv | `CM_cnv` | touch | empty tumour/normal CNV beds (upstream default) |
| CM_call / CM_flag | `CM_call` / `CM_flag` | caveman 1.15.3 (container) | `-td 2 -nd 2 -seqType WGS -no-flagging`, flag with `-umv .`; `-ignore-file` fed a one-region bed on a contig absent from the reference (upstream passes `""`, which caveman 1.15.3 rejects — same "no ignore regions" semantics); flagger gets real `-c`/`-v` configs from `test/fixtures/flag` (GRCh38 params verbatim, bed-based flags dropped — no chr21 flag data) plus empty `-b`/`-ab` dirs and `-t genomic` (upstream's `""`/`""`/`"genome"` are rejected by cgpFlagCaVEMan 1.15.3) |
| CM_germ_flag | `CM_germ_flag` | bcftools | `-e 'DP<=30' -s LowDP --mode x` |
| vcf_norm (per caller) | `vcf_norm_{Mutect2,vardict,varscan2,muse,HaplotypeCaller,germline_strelkamanta,germline_caveman}` | bcftools >=1.22 | verbatim per-caller FILTER rules incl. vardict contig-header branch |
| loop_vcf2maf_paired | `vcf2maf_{Mutect2,vardict,varscan2,muse,HaplotypeCaller}` | vcf2maf 1.6.22, ensembl-vep 114.2 | verbatim tumor/normal IDs per `get_vcf_name`; gated on `vep_cache_ready` |
| loop_vcf2maf_germ_paired | `vcf2maf_germ_strelkamanta` / `vcf2maf_germ_caveman` | vcf2maf 1.6.22 | TUMOUR/NORMAL for CaVEMan; gated on `vep_cache_ready` |
| unpaired WES vcf2maf tail (freebayes) | `vcf2maf_unpaired_freebayes` | vcf2maf 1.6.22, bcftools | FreeBayes VCF sorted with `bcftools sort` before vcf2maf (upstream `360c81d6`; `bcftools` added to the VEP env) |
| merge_loop (somatic) | `merge_paired_maf` | merge_maf.R (verbatim) | driven via scripts/smk.R shim |
| merge_paired_vcf | `merge_paired_vcf` | merge_caller_vcfs.py (verbatim) + pysam | driven via scripts/smk.py shim; upstream mini-test default stage `call_mut_vcf` |
| merge_loop_germline | `merge_paired_germ_maf` | merge_maf.R (verbatim) | |
| make_region_bed_list + flag_mutation_pairead_maf | `make_region_bed_list` + `flag_mutation_pairead_maf` | flag_mutation_maf.R (verbatim) | empty bed_list = header-only TSV |
| run_cancer_report | `run_cancer_report` | R >=4.4 (knitr, gpgr via post-deploy) | only MAF/panel/Rmd params; CNV/QC params unset (NULL) as in upstream default path |
| combined_multiqc | `prep_multiqc_data` + `combined_multiqc_prep_multiqc_data` + `combined_multiqc` | multiqc | conpair/purple inputs out of scope |
| freec_config / freec_call_paired / plot_freec | `freec_config` / `freec_call_paired` / `plot_freec` | Control-FREEC >=11.6, sambamba | verbatim `config_freec.py` + `config_exome.ini`; upstream runs freec in the facets-suite container, port uses bioconda control-freec; `when = "config.cnv_enabled"` |
| sequenza bam2seqz/binning/call | `sequenza_bam2seqz` / `sequenza_seqz_binning` / `sequenza_call` | sequenza-utils, r-sequenza | upstream's referenced `scripts/sequenza.R` does not exist in the tree — port ships the standard extract→fit→results chain (`scripts/sequenza_call.R`) |
| CNA_exomedepth | `CNA_exomedepth` | ExomeDepth (Bioc) | verbatim `ExomeDepth.R`; upstream counts over hardcoded exons.hg19 (dead `target.file` read) — port keeps that and adds a documented `use_target_bed` switch for the mini fixture |
| CNA_ASCAT / ASCAT_EXTRACT_PURITYPLOIDY | `CNA_ASCAT` / `ASCAT_EXTRACT_PURITYPLOIDY` | ASCAT >=3.2, alleleCounter | verbatim `ASCAT.R` (+chroms/GC/rt from config — upstream hardcodes c(1:22)); `ascat_pp.R` verbatim |
| WGS mapping/recal/QC | shared `00_common` rules | bwa/gatk4/picard | upstream WGS map_reads/markdup/BQSR/recal_link are identical to WES |
| WGS callers (no exome restrictions) | `rules/91_wgs_callers.oxoflow` | gatk4/muse/varscan/vardict/strelka2/manta | no `--intervals`/`--callRegions`/`--exome`; Manta emits somaticSV; germline Strelka takes BOTH bams (WES: normal only); vardict regions from `vardict_wgs_bed` |
| WGS picard_collect_wgs / picard_flength_wgs | `picard_collect_wgs_{tumor,normal}` / `picard_flength_wgs_{tumor,normal}` | picard | CollectWgsMetrics + CollectInsertSizeMetrics (telomerecat is "departed" upstream — not ported) |
| SV_delly chain | `SV_delly` → `SV_delly_sample_tsv` → `SV_delly_filter_somatic` → `SV_delly_to_vcf` → `delly_filter` → `delly2bnd` | delly 1.7.2 (container), bcftools | verbatim; `delly2bnd.py` verbatim (upstream env lacks cyvcf2 — added to envs/clindet.yaml, upstream bug) |
| SV_svaba | `SV_svaba` | svaba (container) | verbatim run |
| sansa-annotation (svaba + delly) | `SV_sansa_anno_svaba` / `SV_sansa_annodelly` | site-provided sansa binary (`sansa_call`) | gated on `sansa_db`/`sansa_g` being set (upstream gates on the sansa software config being present — absent upstream by default, so off by default here too; zero instances without the keys) |
| svanno (gatk SVAnnotate) | `SV_svanno_svaba` | gatk4 (container) | gated on `svanno_gtf` (protein-coding GTF); zero instances without the key |
| Manta SV | `call_config_strelka` (WGS) | manta | `somaticSV.vcf.gz` from the WGS Manta run (upstream SV list entry 'Manta') |

**Not ported** (upstream branches with reasons):
- CNV purple/amber/cobalt: HMF tools run in the upstream's custom
  hmftools.sif with the multi-GB hmf_pipeline_resources tree (built
  locally upstream, `pull_zenodo` run type) — not a portable image;
  dryclean has no rule file upstream (list-only).
- CNV FACETS/facets-suite: custom facets-suite-dev.img + snp-pileup PoN
  chain, requires compiling cnv_facets C++.
- CNV CNA_ABSOLUTE_GISTIC / ASCAT_GISTIC: ABSOLUTE + GISTIC2 are Broad
  tools without conda packages; SM_check / CNA_Battenberg are marked
  "for future development" upstream (Battenberg needs cgpbattenberg371.sif
  + 1000G impute reference data).
- SV gridss/BRASS/linx/igv-caller/jasmine: custom containers (gridss2/
  brass634/jasminesv sifs) + Sanger VAGrENT/BRASS and HMF resource trees.
- WGS unpaired callers (sage/deepvariant/pindel/octopus/UnifiedGeniTyper)
  and WGS Battenberg/ecDNA/VirusScan: custom containers + resource trees
  as above.
- conpair contamination check: custom conpair_latest.sif container.
- unpaired CNV (upstream `rtm/unpaired/CNV.smk`: freec + purple): the
  ported CNV branch is paired-only (upstream mini-test default
  `somatic_cnv_list: [notrun]`).
- non-human genomes: supported at config level (WBcel235/mm10 parity table
  above) — the upstream rule set itself is species-agnostic.

<details class="ox-evidence" markdown="1"><summary>Verification evidence</summary>

single entry (upstream Snakefile form): run_type wes/wgs/rna; paired vs unpaired WES derived per pair from the sample sheet. Merged form live-verified on tx-ubuntu (PR #187 engine): wes (paired+tumor-only in one DAG), wgs (paired-only), rna (default stages). The vcf2maf/VEP chain was live-verified in the 4-entry era and runs identical commands here. That live evidence predates the current fleet evidence schema (legacy); the badge stays at Verified until the bench re-test.

</details>

## Links

- Repository: [oxo-flow-clindet](https://github.com/WangLabCSU/oxo-flow-clindet)
- Upstream: [zyllifeworld/clindet](https://github.com/zyllifeworld/clindet) @ `360c81d6`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-08-15 · last catalog sync 2026-12-12. See the repository's NOTICE for full attribution.
