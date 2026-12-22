---
title: "Tumor multi-omics WGS/WES: somatic SNV/indel, CNV, SV, MSI and signature analysis with bulk/scRNA-seq cohort clinical reporting"
description: "Tumor multi-omics WGS/WES: somatic SNV/indel, CNV, SV, MSI and signature analysis with bulk/scRNA-seq cohort clinical reporting — a oxo-flow workflow in cancer genomics, 96 rules, 19 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-venus</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>Tumor multi-omics WGS/WES: somatic SNV/indel, CNV, SV, MSI and signature analysis with bulk/scRNA-seq cohort clinical reporting</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-venus">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Original</span> <span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span><span class=ox-tag-sep></span><span class="ox-tag">tumor-multi-omics</span><span class="ox-tag">wgs</span><span class="ox-tag">wes</span><span class="ox-tag">somatic-calling</span><span class="ox-tag">mutect2</span><span class="ox-tag">copy-number-analysis</span><span class="ox-tag ox-more-item">structural-variants</span><span class="ox-tag ox-more-item">msi</span><span class="ox-tag ox-more-item">mutational-signatures</span><span class="ox-tag ox-more-item">bulk-rna-seq</span><span class="ox-tag ox-more-item">single-cell-rna-seq</span><span class="ox-tag ox-more-item">ecdna</span><span class="ox-tag ox-more-item">neoantigen</span><span class="ox-tag ox-more-item">clinical-report</span><span class="ox-tag ox-more-item">hla</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+9</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-venus" data-fleet-mode="full"></div>
<p class="ox-desc">Tumor multi-omics pipeline covering the path from raw FASTQ to a cohort clinical report with an auto-generated methods section. DNA chain: BWA-MEM2 alignment with MarkDuplicates and BQSR, Mutect2 somatic SNV/indel calling in paired and tumor-only modes with orientation-bias filtering, CNVkit copy-number profiles, ASCAT purity/ploidy fits, AmpliconSuite ecDNA classification, Manta SVs, MSIsensor MSI, in-house SBS96/COSMIC signature fits, vep-rs annotation and CIViC-based clinical interpretation. RNA chain: two-pass STAR + featureCounts bulk RNA-seq with fusion screening, dnbc4tools single-cell counting, and an opt-in SpecHLA -&gt; VEP -&gt; pVACseq/pVACfuse neoantigen module (run_neoantigen=true, requires the opt-in pvac environment with a local BigMHC checkout; default false). Cross-sample contamination is estimated with VerifyBamID2 (run_verifybamid2=true by default). Cohort reports (TMB, clinical evidence tables, MSI/frameshift and ICB pages) aggregate exactly the runs that executed, per the engine rule_runs checkpoint.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#preview-the-plan">▶ Preview the plan</a><a class="ox-btn" href="https://github.com/WangLabCSU/oxo-flow-venus" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow pull gh:WangLabCSU/oxo-flow-venus &amp;&amp; oxo-flow dry-run oxo-flow-venus/venus.oxoflow</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-venus" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">96</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 22 threads / 64 GB per rule (ascat_paired); 16 threads / 64 GB for bwa_mem2, star_align, scrna_count and ampliconsuite; whole-cohort runs need the full WGS/WES + RNA FASTQ set and GB-to-TB scratch under .oxo-flow/">up to 22 threads / 64 GB per rule (ascat_paired); 16 threads…</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--native"><span class="dot" aria-hidden="true"></span>oxo-flow native</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Original</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">cancer genomics</span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>v0.5.0</code></span></div>
<div class="ox-kv"><span class="k">Added</span><span class="v">2026-05-19</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="fastp">fastp</span><span class="tchip" title="fastqc">fastqc</span><span class="tchip ox-more-item" title="multiqc">multiqc</span><span class="tchip ox-more-item" title="bwa-mem2">bwa-mem2</span><span class="tchip ox-more-item" title="picard">picard</span><span class="tchip ox-more-item" title="gatk4">gatk4</span><span class="tchip ox-more-item" title="mutect2">mutect2</span><span class="tchip ox-more-item" title="vep-rs">vep-rs</span><span class="tchip ox-more-item" title="cnvkit">cnvkit</span><span class="tchip ox-more-item" title="ascat">ascat</span><span class="tchip ox-more-item" title="ampliconsuite">ampliconsuite</span><span class="tchip ox-more-item" title="manta">manta</span><span class="tchip ox-more-item" title="msisensor-pro">msisensor-pro</span><span class="tchip ox-more-item" title="star">star</span><span class="tchip ox-more-item" title="featurecounts">featurecounts</span><span class="tchip ox-more-item" title="dnbc4tools">dnbc4tools</span><span class="tchip ox-more-item" title="spec-hla">spec-hla</span><span class="tchip ox-more-item" title="pvacseq">pvacseq</span><span class="tchip ox-more-item" title="pvacfuse">pvacfuse</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+17</button></div></div>
<p class="cmd">$ oxo-flow pull gh:WangLabCSU/oxo-flow-venus</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#preview-the-plan">Preview the plan</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a></nav>


## Preview the plan

```bash
oxo-flow pull gh:WangLabCSU/oxo-flow-venus
oxo-flow dry-run oxo-flow-venus/venus.oxoflow
```

Install the engine first (see [Installation](#installation)); the pull step clones the workflow.

Previews from a local clone: `oxo-flow pull gh:WangLabCSU/oxo-flow-venus` clones the repo into `./oxo-flow-venus`, then `oxo-flow dry-run oxo-flow-venus/venus.oxoflow` plans it without executing any rule. This entry has no full-run quickstart — running it needs the data and references under Requirements. If `./oxo-flow-venus` already exists, skip the pull and re-run only the dry-run line.


Data-gated tumor multi-omics pipeline (WGS/WES + bulk/scRNA inputs, cohort sheets). Dry-run validates the DAG without compute; committed `tests/` parse and cross-check the shipped workflow fragments and pixi environments.

## Installation

**Engine.** oxo-flow >= 0.24 (workflow features); tested and CI-pinned at v0.36.1 (includes the [engine] disk-pressure guard).

**Toolchain.** pixi — pinned per-rule environments in envs/*/pixi.toml with a tracked pixi.lock for every module; materialized at envs/<module>/.pixi/envs/default by scripts/bootstrap_envs.sh. The neoantigen pvac environment is opt-in because its BigMHC dependency requires a local checkout

**Requirements.**

- Linux x86-64; tested/CI-pinned oxo-flow v0.36.1; pixi on PATH.
- Run scripts/bootstrap_envs.sh to materialize the default module environments (pvac is opt-in: supply envs/pvac/refdata/bigmhc_src, run scripts/prepare_bigmhc_shim.sh to write refdata/bin/bigmhc_predict, and run scripts/bootstrap_envs.sh pvac before --arg run_neoantigen=true).
- Reference data (exact keys in venus.oxoflow [config]): GRCh38 FASTA with UCSC-style chr-prefixed contigs + BWA-MEM2 index, STAR index + GENCODE GTF, GATK resource bundle (dbsnp/mills/gnomad/PoN), vep-rs binary + JSON cache, single-cell reference for dnbc4tools, CNVkit normal reference for tumor-only CNV, ASCAT G1000 hg38 reference set, AmpliconSuite ecDNA data repo (aa_data_repo), clinical knowledgebases (CIViC + ClinVar), VerifyBamID2 binary + 1000G SVD panel for contamination QC; portable sources, download/build steps and verification (checksums where upstream publishes them) are in docs/refdata.md.
- Cohort inputs: raw/{sample}_R1.fastq.gz / _R2.fastq.gz in the run workdir; homogeneous cohort declared in config/pairs.tsv (all pairs paired or all tumor-only; set tumor_only=true for tumor-only) and config/groups.tsv (assay column drives wgs/rnaseq/scrna gating).
- Default gates: run_ecdna=true, run_ascat=true, run_verifybamid2=true, run_neoantigen=false (opt-in pvac/BigMHC), run_bqsr=true; disable or enable via --arg KEY=value.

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
oxo-flow pull gh:WangLabCSU/oxo-flow-venus
#    (alternative: plain git clone)
#    git clone https://github.com/WangLabCSU/oxo-flow-venus
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:WangLabCSU/oxo-flow-venus key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy aa_data_repo = value" aria-label="Copy aa_data_repo = refdata/aa_data_repo to clipboard" data-copy="aa_data_repo = refdata/aa_data_repo">aa_data_repo</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/aa_data_repo</code></td>
<td class="ox-p-desc">ecDNA (AmpliconSuite): aa_data_repo is the suite&#x27;s AA_DATA_REPO data dir<br>(conserved-region blacklist, gene models, centromere gaps, prebuilt CNVkit<br>tumor-only references; download with the suite&#x27;s install.sh). aa_solver is<br>AmpliconArchitect&#x27;s conic solver — &quot;clarabel&quot; needs no license (mosek does;<br>the rule pip-installs the mosek wheel only so its module-level import<br>succeeds). ecdna_args passes extra suite flags verbatim, e.g. --normal_bam/<br>--sv_vcf/--cnv_bed (see rules/ecdna.oxoflow header).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy aa_solver = value" aria-label="Copy aa_solver = clarabel to clipboard" data-copy="aa_solver = clarabel">aa_solver</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>clarabel</code></td>
<td class="ox-p-desc">ecDNA (AmpliconSuite): aa_data_repo is the suite&#x27;s AA_DATA_REPO data dir<br>(conserved-region blacklist, gene models, centromere gaps, prebuilt CNVkit<br>tumor-only references; download with the suite&#x27;s install.sh). aa_solver is<br>AmpliconArchitect&#x27;s conic solver — &quot;clarabel&quot; needs no license (mosek does;<br>the rule pip-installs the mosek wheel only so its module-level import<br>succeeds). ecdna_args passes extra suite flags verbatim, e.g. --normal_bam/<br>--sv_vcf/--cnv_bed (see rules/ecdna.oxoflow header).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ascat_refdir = value" aria-label="Copy ascat_refdir = refdata/v3.2-hg38-wgs to clipboard" data-copy="ascat_refdir = refdata/v3.2-hg38-wgs">ascat_refdir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/v3.2-hg38-wgs</code></td>
<td class="ox-p-desc">ASCAT (allelic CNV) reference: G1000 loci/alleles + GC/RT correction<br>(VanLoo-lab Zenodo record 14008443, WGS hg38 set).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy assembly = value" aria-label="Copy assembly = GRCh38 to clipboard" data-copy="assembly = GRCh38">assembly</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>GRCh38</code></td>
<td class="ox-p-desc">VEP — vep-rs 0.3.1 with a JSON transcript cache (v113, GRCh38)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bigmhc_shim_dir = value" aria-label="Copy bigmhc_shim_dir = refdata/bin to clipboard" data-copy="bigmhc_shim_dir = refdata/bin">bigmhc_shim_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/bin</code></td>
<td class="ox-p-desc">BigMHC is invoked by the bare name &quot;bigmhc_predict&quot; over PATH; this dir<br>holds the memory/CPU-bound shim wrapper that shadows the pvac env binary<br>(see rules/neoantigen.oxoflow PATH wiring).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bwa_prefix = value" aria-label="Copy bwa_prefix = refdata/GRCh38.d1.vd1.fa to clipboard" data-copy="bwa_prefix = refdata/GRCh38.d1.vd1.fa">bwa_prefix</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/GRCh38.d1.vd1.fa</code></td>
<td class="ox-p-desc">Reference — GRCh38.d1.vd1 (GDC build; chr-prefixed contigs)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy chromosomes = value" aria-label="Copy chromosomes = chr1, chr2, chr3, chr4, chr5, chr6, chr7, chr8, chr9, chr10, chr11, chr12, chr13, chr14, chr15, chr16, chr17, chr18, chr19, chr20, chr21, chr22, chrX, chrY to clipboard" data-copy="chromosomes = chr1, chr2, chr3, chr4, chr5, chr6, chr7, chr8, chr9, chr10, chr11, chr12, chr13, chr14, chr15, chr16, chr17, chr18, chr19, chr20, chr21, chr22, chrX, chrY">chromosomes</button></td>
<td class="ox-p-t"><code>array</code></td>
<td class="ox-p-d"><code>chr1, chr2, chr3, chr4, chr5, chr6, chr7, chr8, chr9, chr10, chr11, chr12, chr13, chr14, chr15, chr16, chr17, chr18, chr19, chr20, chr21, chr22, chrX, chrY</code></td>
<td class="ox-p-desc">Chromosomes scattered over for Mutect2 (must match reference contig names)<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy civic_assertion_tsv = value" aria-label="Copy civic_assertion_tsv = refdata/01-Oct-2026-AcceptedAssertionSummaries.tsv to clipboard" data-copy="civic_assertion_tsv = refdata/01-Oct-2026-AcceptedAssertionSummaries.tsv">civic_assertion_tsv</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/01-Oct-2026-AcceptedAssertionSummaries.tsv</code></td>
<td class="ox-p-desc">cohort_tumor_type gates the curated NMPA/CSCO therapy table by indication<br>(P1): the table&#x27;s tumor_scope column tags every row (gastric_gej /<br>colorectal / pan_cancer / ...). A cohort declares its own type here and<br>clinical_interpret.py suppresses rows matching a DIFFERENT solid-tumor<br>indication (pan_cancer rows always survive). Empty string disables scoping<br>and reproduces the pre-scope behaviour (every row emitted). Comma-separate<br>to allow more than one type (OR-ed).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy civic_evidence_tsv = value" aria-label="Copy civic_evidence_tsv = refdata/01-Oct-2026-AcceptedClinicalEvidenceSummaries.tsv to clipboard" data-copy="civic_evidence_tsv = refdata/01-Oct-2026-AcceptedClinicalEvidenceSummaries.tsv">civic_evidence_tsv</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/01-Oct-2026-AcceptedClinicalEvidenceSummaries.tsv</code></td>
<td class="ox-p-desc">cohort_tumor_type gates the curated NMPA/CSCO therapy table by indication<br>(P1): the table&#x27;s tumor_scope column tags every row (gastric_gej /<br>colorectal / pan_cancer / ...). A cohort declares its own type here and<br>clinical_interpret.py suppresses rows matching a DIFFERENT solid-tumor<br>indication (pan_cancer rows always survive). Empty string disables scoping<br>and reproduces the pre-scope behaviour (every row emitted). Comma-separate<br>to allow more than one type (OR-ed).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy civic_variant_tsv = value" aria-label="Copy civic_variant_tsv = refdata/01-Oct-2026-VariantSummaries.tsv to clipboard" data-copy="civic_variant_tsv = refdata/01-Oct-2026-VariantSummaries.tsv">civic_variant_tsv</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/01-Oct-2026-VariantSummaries.tsv</code></td>
<td class="ox-p-desc">cohort_tumor_type gates the curated NMPA/CSCO therapy table by indication<br>(P1): the table&#x27;s tumor_scope column tags every row (gastric_gej /<br>colorectal / pan_cancer / ...). A cohort declares its own type here and<br>clinical_interpret.py suppresses rows matching a DIFFERENT solid-tumor<br>indication (pan_cancer rows always survive). Empty string disables scoping<br>and reproduces the pre-scope behaviour (every row emitted). Comma-separate<br>to allow more than one type (OR-ed).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy clinical_kb_tag = value" aria-label="Copy clinical_kb_tag = CIViC_01-Oct-2026 to clipboard" data-copy="clinical_kb_tag = CIViC_01-Oct-2026">clinical_kb_tag</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>CIViC_01-Oct-2026</code></td>
<td class="ox-p-desc">Clinical interpretation knowledgebases (CIViC monthly dump + ClinVar weekly<br>VCF; download/refresh via scripts/prepare_clinical_kb.sh, checklist in<br>docs/refdata.md). CIViC coordinates are GRCh37 — clinical_tier.py matches<br>build-independently (gene+protein change, ClinVar VariationID bridge).<br>clinical_kb_tag is provenance only; bump it when the dumps are refreshed.<br>oncokb_token_file: path to a file containing the OncoKB API token (free<br>academic registration at https://www.oncokb.org/api-access). A file keeps<br>the token out of engine command logs/checkpoints. Empty string disables the<br>OncoKB enrichment rule (CIViC remains the backbone).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy clinvar_vcf = value" aria-label="Copy clinvar_vcf = refdata/clinvar.chr.vcf.gz to clipboard" data-copy="clinvar_vcf = refdata/clinvar.chr.vcf.gz">clinvar_vcf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/clinvar.chr.vcf.gz</code></td>
<td class="ox-p-desc">cohort_tumor_type gates the curated NMPA/CSCO therapy table by indication<br>(P1): the table&#x27;s tumor_scope column tags every row (gastric_gej /<br>colorectal / pan_cancer / ...). A cohort declares its own type here and<br>clinical_interpret.py suppresses rows matching a DIFFERENT solid-tumor<br>indication (pan_cancer rows always survive). Empty string disables scoping<br>and reproduces the pre-scope behaviour (every row emitted). Comma-separate<br>to allow more than one type (OR-ed).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cnv_annotate_args = value" aria-label="Copy cnv_annotate_args =  to clipboard" data-copy="cnv_annotate_args = ">cnv_annotate_args</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">CNVkit gene model for bin naming (gene column of .cnn/.cnr/.cns). Empty &quot;&quot;<br>leaves gene = &quot;-&quot;; set e.g. --annotate /path/gencode_v47.gene.bed so report<br>tables show gene names without coordinate fallbacks. Only valid where a<br>reference is BUILT (paired mode / reference build): cnvkit batch --reference<br>rejects it. Tumor-only naming comes from the reference .cnn gene column —<br>re-annotate that file with scripts/annotate_cnv_reference.py.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cnv_method = value" aria-label="Copy cnv_method = wgs to clipboard" data-copy="cnv_method = wgs">cnv_method</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>wgs</code></td>
<td class="ox-p-desc">CNVkit binning method: &quot;wgs&quot; (default) or &quot;hybrid&quot; for exome/panel capture.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cnv_reference = value" aria-label="Copy cnv_reference = refdata/hg38.wgs.reference.cnn to clipboard" data-copy="cnv_reference = refdata/hg38.wgs.reference.cnn">cnv_reference</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/hg38.wgs.reference.cnn</code></td>
<td class="ox-p-desc">CNV: tumor-only mode falls back to a prebuilt normal reference (.cnn).<br>CNV target argument fragment: &quot;&quot; for WGS; for WES/panel set e.g.<br>--targets /path/to/regions.bed (passed through verbatim to cnvkit batch).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cnv_targets_args = value" aria-label="Copy cnv_targets_args =  to clipboard" data-copy="cnv_targets_args = ">cnv_targets_args</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">CNV: tumor-only mode falls back to a prebuilt normal reference (.cnn).<br>CNV target argument fragment: &quot;&quot; for WGS; for WES/panel set e.g.<br>--targets /path/to/regions.bed (passed through verbatim to cnvkit batch).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy cohort_tumor_type = value" aria-label="Copy cohort_tumor_type =  to clipboard" data-copy="cohort_tumor_type = ">cohort_tumor_type</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">cohort_tumor_type gates the curated NMPA/CSCO therapy table by indication<br>(P1): the table&#x27;s tumor_scope column tags every row (gastric_gej /<br>colorectal / pan_cancer / ...). A cohort declares its own type here and<br>clinical_interpret.py suppresses rows matching a DIFFERENT solid-tumor<br>indication (pan_cancer rows always survive). Empty string disables scoping<br>and reproduces the pre-scope behaviour (every row emitted). Comma-separate<br>to allow more than one type (OR-ed).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy dbsnp = value" aria-label="Copy dbsnp = refdata/Homo_sapiens_assembly38.dbsnp138.vcf.gz to clipboard" data-copy="dbsnp = refdata/Homo_sapiens_assembly38.dbsnp138.vcf.gz">dbsnp</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/Homo_sapiens_assembly38.dbsnp138.vcf.gz</code></td>
<td class="ox-p-desc">Variant-calling resources (GATK resource bundle, hg38)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ecdna_args = value" aria-label="Copy ecdna_args =  to clipboard" data-copy="ecdna_args = ">ecdna_args</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">ecDNA (AmpliconSuite): aa_data_repo is the suite&#x27;s AA_DATA_REPO data dir<br>(conserved-region blacklist, gene models, centromere gaps, prebuilt CNVkit<br>tumor-only references; download with the suite&#x27;s install.sh). aa_solver is<br>AmpliconArchitect&#x27;s conic solver — &quot;clarabel&quot; needs no license (mosek does;<br>the rule pip-installs the mosek wheel only so its module-level import<br>succeeds). ecdna_args passes extra suite flags verbatim, e.g. --normal_bam/<br>--sv_vcf/--cnv_bed (see rules/ecdna.oxoflow header).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy featurecounts_strandedness = value" aria-label="Copy featurecounts_strandedness = 0 to clipboard" data-copy="featurecounts_strandedness = 0">featurecounts_strandedness</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>0</code></td>
<td class="ox-p-desc">featureCounts strandedness (-s): 0 = unstranded (current default, verified<br>empirically for this library type — see README &quot;Library strandedness&quot;);<br>1 = sense/forward, 2 = antisense/reverse. Changing this value re-runs<br>featureCounts on the next run (config-referencing rules are invalidated) and<br>invalidates every downstream consumer of the count matrix (merge_counts,<br>neoantigen expression filter). Verify before flipping: a stranded library<br>counted with the wrong -s silently halves/zeroes counts.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gencode_gtf = value" aria-label="Copy gencode_gtf = refdata/gencode.v47.primary_assembly.annotation.gtf to clipboard" data-copy="gencode_gtf = refdata/gencode.v47.primary_assembly.annotation.gtf">gencode_gtf</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/gencode.v47.primary_assembly.annotation.gtf</code></td>
<td class="ox-p-desc">Bulk-RNA alignment (built from GRCh38.d1.vd1.fa + GENCODE v47 GTF)<br><span class="ox-param-usedby">used by <code>9</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy genome_dict = value" aria-label="Copy genome_dict = refdata/GRCh38.d1.vd1.dict to clipboard" data-copy="genome_dict = refdata/GRCh38.d1.vd1.dict">genome_dict</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/GRCh38.d1.vd1.dict</code></td>
<td class="ox-p-desc">Reference — GRCh38.d1.vd1 (GDC build; chr-prefixed contigs)<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy genome_fa = value" aria-label="Copy genome_fa = refdata/GRCh38.d1.vd1.fa to clipboard" data-copy="genome_fa = refdata/GRCh38.d1.vd1.fa">genome_fa</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/GRCh38.d1.vd1.fa</code></td>
<td class="ox-p-desc">Reference — GRCh38.d1.vd1 (GDC build; chr-prefixed contigs)<br><span class="ox-param-usedby">used by <code>16</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy genome_fai = value" aria-label="Copy genome_fai = refdata/GRCh38.d1.vd1.fa.fai to clipboard" data-copy="genome_fai = refdata/GRCh38.d1.vd1.fa.fai">genome_fai</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/GRCh38.d1.vd1.fa.fai</code></td>
<td class="ox-p-desc">Reference — GRCh38.d1.vd1 (GDC build; chr-prefixed contigs)<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gnomad = value" aria-label="Copy gnomad = refdata/af-only-gnomad.hg38.vcf.gz to clipboard" data-copy="gnomad = refdata/af-only-gnomad.hg38.vcf.gz">gnomad</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/af-only-gnomad.hg38.vcf.gz</code></td>
<td class="ox-p-desc">Variant-calling resources (GATK resource bundle, hg38)<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy has_dna = value" aria-label="Copy has_dna = true to clipboard" data-copy="has_dna = true">has_dna</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">DNA-input presence flag for report gating: &quot;true&quot; = the cohort has<br>at least one DNA sample (a DNA group in config/groups.tsv). String flag<br>(same convention as tumor_only; when-comparisons compare strings). The<br>DNA-anchored cohort collector wgs_alignqc_summary is gated on<br>has_dna == &quot;true&quot;; its companion wgs_alignqc_summary_nodna<br>(== &quot;false&quot;, input = []) writes the header-only table so the report<br>chain stays resolvable for cohorts with no DNA samples. The engine has no<br>builtin to test a group presence from config/groups.tsv, so this key MUST<br>be set by the operator: default &quot;true&quot; keeps existing (DNA-bearing) runs<br>unchanged; a no-DNA run passes --arg has_dna=false.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy hla_loh_het_cutoff = value" aria-label="Copy hla_loh_het_cutoff = 5 to clipboard" data-copy="hla_loh_het_cutoff = 5">hla_loh_het_cutoff</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>5</code></td>
<td class="ox-p-desc">HLA-LOH (venus#31 P1 item 4, hla_loh): spechla-loh (SpecHLA 1.0.12&#x27;s<br>built-in cal.hla.copy.pl — DASH is not packaged on bioconda/pypi, disclosed<br>in the method rationale) with purity/ploidy from the ASCAT fit. &quot;false&quot;<br>(default): opt-in — spechla-loh is not auto-invoked by SpecHLA and its<br>copy-ratio inference inherits tumor-purity uncertainty. &quot;true&quot; + a paired<br>cohort instantiates hla_loh/{pair_id}.loh.tsv per WGS pair. -C het-SNP<br>cutoff stays at the tool default 5 (hla_loh_het_cutoff).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mhcflurry_data_dir = value" aria-label="Copy mhcflurry_data_dir = refdata/mhcflurry_data to clipboard" data-copy="mhcflurry_data_dir = refdata/mhcflurry_data">mhcflurry_data_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/mhcflurry_data</code></td>
<td class="ox-p-desc">MHC-II epitope window (decision 2026-12-08): --class-ii-epitope-length<br>(-e2) takes a comma list. A single 15 collapsed class-II prediction to<br>15-mers only; restore the full pVACtools-author default [12..18]. The<br>window is a subset of both class-II predictors&#x27; valid lengths<br>(MHCnuggetsII 11-30, MixMHC2pred 12-21), so every length is predictable<br>and the union still covers the canonical 9-mer-core register.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mills = value" aria-label="Copy mills = refdata/Mills_and_1000G_gold_standard.indels.hg38.vcf.gz to clipboard" data-copy="mills = refdata/Mills_and_1000G_gold_standard.indels.hg38.vcf.gz">mills</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/Mills_and_1000G_gold_standard.indels.hg38.vcf.gz</code></td>
<td class="ox-p-desc">Variant-calling resources (GATK resource bundle, hg38)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mixmhc2pred_dir = value" aria-label="Copy mixmhc2pred_dir = refdata/MixMHC2pred-2.0 to clipboard" data-copy="mixmhc2pred_dir = refdata/MixMHC2pred-2.0">mixmhc2pred_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/MixMHC2pred-2.0</code></td>
<td class="ox-p-desc">MixMHC2pred v2.0.2 (free for all use) — predict() resolves the literal<br>binary &quot;MixMHC2pred_unix&quot; from PATH; on the pvac PATH line below.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mixmhcpred_dir = value" aria-label="Copy mixmhcpred_dir = refdata/MixMHCpred-3.0 to clipboard" data-copy="mixmhcpred_dir = refdata/MixMHCpred-3.0">mixmhcpred_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/MixMHCpred-3.0</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy msi_coverage = value" aria-label="Copy msi_coverage = 15 to clipboard" data-copy="msi_coverage = 15">msi_coverage</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>15</code></td>
<td class="ox-p-desc">MSI (MSIsensor-pro): per-site coverage threshold (-c; tool default 15 for<br>WGS, 20 recommended for WES). Paired runs only — tumor-only MSI needs a<br>panel-of-normals baseline MSIsensor-pro cannot build from a single cohort.<br>msi_targets_args is RESERVED and must stay &quot;&quot;: msisensor-pro v1.3.0 has no<br>BED/target-restriction flag (its -b sets the thread count, which the rule<br>binds to {threads}), so capture-restricted MSI is not available.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy msi_targets_args = value" aria-label="Copy msi_targets_args =  to clipboard" data-copy="msi_targets_args = ">msi_targets_args</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">MSI (MSIsensor-pro): per-site coverage threshold (-c; tool default 15 for<br>WGS, 20 recommended for WES). Paired runs only — tumor-only MSI needs a<br>panel-of-normals baseline MSIsensor-pro cannot build from a single cohort.<br>msi_targets_args is RESERVED and must stay &quot;&quot;: msisensor-pro v1.3.0 has no<br>BED/target-restriction flag (its -b sets the thread count, which the rule<br>binds to {threads}), so capture-restricted MSI is not available.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mutect_target_args = value" aria-label="Copy mutect_target_args =  to clipboard" data-copy="mutect_target_args = ">mutect_target_args</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">WES/panel mode: target intervals + captured Mb. Empty target_bed =&gt; WGS<br>mode. target_mb is the ALL-somatic TMB denominator (default ~3000 Mb<br>callable WGS); the clinical TMB denominator is coding territory (~34 Mb<br>CCDS via --coding-mb in tmb_from_maf.py) for BOTH WGS and WES. Pass<br>tmb_target_args = &quot;--target-bed /path/regions.bed&quot; for WES/panel so the<br>all-somatic Mb is computed from merged capture intervals instead.<br>target_bed itself is the documented anchor for the interval set; the tools<br>that need it receive it through the *_args fragments below (rules cannot<br>branch on config, so each tool has its own passthrough key).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy neo_binding_nm = value" aria-label="Copy neo_binding_nm = 500 to clipboard" data-copy="neo_binding_nm = 500">neo_binding_nm</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>500</code></td>
<td class="ox-p-desc">MHC-II epitope window (decision 2026-12-08): --class-ii-epitope-length<br>(-e2) takes a comma list. A single 15 collapsed class-II prediction to<br>15-mers only; restore the full pVACtools-author default [12..18]. The<br>window is a subset of both class-II predictors&#x27; valid lengths<br>(MHCnuggetsII 11-30, MixMHC2pred 12-21), so every length is predictable<br>and the union still covers the canonical 9-mer-core register.<br><span class="ox-param-usedby">used by <code>8</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy neo_class_ii_epitope_len = value" aria-label="Copy neo_class_ii_epitope_len = 12,13,14,15,16,17,18 to clipboard" data-copy="neo_class_ii_epitope_len = 12,13,14,15,16,17,18">neo_class_ii_epitope_len</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>12,13,14,15,16,17,18</code></td>
<td class="ox-p-desc">MHC-II epitope window (decision 2026-12-08): --class-ii-epitope-length<br>(-e2) takes a comma list. A single 15 collapsed class-II prediction to<br>15-mers only; restore the full pVACtools-author default [12..18]. The<br>window is a subset of both class-II predictors&#x27; valid lengths<br>(MHCnuggetsII 11-30, MixMHC2pred 12-21), so every length is predictable<br>and the union still covers the canonical 9-mer-core register.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy neo_min_alleles = value" aria-label="Copy neo_min_alleles = 2 to clipboard" data-copy="neo_min_alleles = 2">neo_min_alleles</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>2</code></td>
<td class="ox-p-desc">MHC-II epitope window (decision 2026-12-08): --class-ii-epitope-length<br>(-e2) takes a comma list. A single 15 collapsed class-II prediction to<br>15-mers only; restore the full pVACtools-author default [12..18]. The<br>window is a subset of both class-II predictors&#x27; valid lengths<br>(MHCnuggetsII 11-30, MixMHC2pred 12-21), so every length is predictable<br>and the union still covers the canonical 9-mer-core register.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy neo_predictors = value" aria-label="Copy neo_predictors = MHCflurry MixMHCpred PRIME BigMHC_EL BigMHC_IM to clipboard" data-copy="neo_predictors = MHCflurry MixMHCpred PRIME BigMHC_EL BigMHC_IM">neo_predictors</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>MHCflurry MixMHCpred PRIME BigMHC_EL BigMHC_IM</code></td>
<td class="ox-p-desc">Neoantigen module (venus#31): SpecHLA typing + pVACtools prediction.<br>P0 predictor = MHCflurry (Apache-2.0, models pre-fetched by<br>scripts/prepare_neoantigen_ref.sh into mhcflurry_data_dir); DTU<br>NetMHCpan/NetMHCIIpan are excluded until an operator manually installs<br>them (academic license forbids redistribution; see vep_plugins_dir for the<br>Ensembl VEP plugin dir used by the re-annotation rule).<br>Tumor purity stays unset in the tumor-only organoid cohort: pvactools then<br>estimates purity directly from the variant VAFs (no ASCAT matched-normal<br>estimate available). --tumor-ploidy does not exist in pvactools 7.x.<br>MHC-II channel (decision 2026-12-01): pvacseq runs BOTH classes in one pass —<br>MHCflurry (MHC-I) + MHCnuggetsII + MixMHC2pred (MHC-II). Both class-II<br>predictors are free/open (no DTU academic-license application); MixMHC2pred<br>is the v2.0.2 binary in mixmhc2pred_dir. neo_predictors stays the class-I-only<br>list for the pVACfuse rules and for the report&#x27;s MHC-I provenance string;<br>neo_predictors_seq is what pvacseq consumes (class-II-inclusive).<br><span class="ox-param-usedby">used by <code>5</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy neo_predictors_seq = value" aria-label="Copy neo_predictors_seq = MHCflurry MixMHCpred PRIME BigMHC_EL BigMHC_IM MHCnuggetsII MixMHC2pred to clipboard" data-copy="neo_predictors_seq = MHCflurry MixMHCpred PRIME BigMHC_EL BigMHC_IM MHCnuggetsII MixMHC2pred">neo_predictors_seq</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>MHCflurry MixMHCpred PRIME BigMHC_EL BigMHC_IM MHCnuggetsII MixMHC2pred</code></td>
<td class="ox-p-desc">Neoantigen module (venus#31): SpecHLA typing + pVACtools prediction.<br>P0 predictor = MHCflurry (Apache-2.0, models pre-fetched by<br>scripts/prepare_neoantigen_ref.sh into mhcflurry_data_dir); DTU<br>NetMHCpan/NetMHCIIpan are excluded until an operator manually installs<br>them (academic license forbids redistribution; see vep_plugins_dir for the<br>Ensembl VEP plugin dir used by the re-annotation rule).<br>Tumor purity stays unset in the tumor-only organoid cohort: pvactools then<br>estimates purity directly from the variant VAFs (no ASCAT matched-normal<br>estimate available). --tumor-ploidy does not exist in pvactools 7.x.<br>MHC-II channel (decision 2026-12-01): pvacseq runs BOTH classes in one pass —<br>MHCflurry (MHC-I) + MHCnuggetsII + MixMHC2pred (MHC-II). Both class-II<br>predictors are free/open (no DTU academic-license application); MixMHC2pred<br>is the v2.0.2 binary in mixmhc2pred_dir. neo_predictors stays the class-I-only<br>list for the pVACfuse rules and for the report&#x27;s MHC-I provenance string;<br>neo_predictors_seq is what pvacseq consumes (class-II-inclusive).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy neo_tumor_purity = value" aria-label="Copy neo_tumor_purity =  to clipboard" data-copy="neo_tumor_purity = ">neo_tumor_purity</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">MHC-II epitope window (decision 2026-12-08): --class-ii-epitope-length<br>(-e2) takes a comma list. A single 15 collapsed class-II prediction to<br>15-mers only; restore the full pVACtools-author default [12..18]. The<br>window is a subset of both class-II predictors&#x27; valid lengths<br>(MHCnuggetsII 11-30, MixMHC2pred 12-21), so every length is predictable<br>and the union still covers the canonical 9-mer-core register.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy oncokb_token_file = value" aria-label="Copy oncokb_token_file =  to clipboard" data-copy="oncokb_token_file = ">oncokb_token_file</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">cohort_tumor_type gates the curated NMPA/CSCO therapy table by indication<br>(P1): the table&#x27;s tumor_scope column tags every row (gastric_gej /<br>colorectal / pan_cancer / ...). A cohort declares its own type here and<br>clinical_interpret.py suppresses rows matching a DIFFERENT solid-tumor<br>indication (pan_cancer rows always survive). Empty string disables scoping<br>and reproduces the pre-scope behaviour (every row emitted). Comma-separate<br>to allow more than one type (OR-ed).<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy pon = value" aria-label="Copy pon = refdata/1000g_pon.hg38.vcf.gz to clipboard" data-copy="pon = refdata/1000g_pon.hg38.vcf.gz">pon</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/1000g_pon.hg38.vcf.gz</code></td>
<td class="ox-p-desc">Variant-calling resources (GATK resource bundle, hg38)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy prime_dir = value" aria-label="Copy prime_dir = refdata/PRIME-2.1 to clipboard" data-copy="prime_dir = refdata/PRIME-2.1">prime_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/PRIME-2.1</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy pvac_env_bin = value" aria-label="Copy pvac_env_bin = envs/pvac/.pixi/envs/default/bin to clipboard" data-copy="pvac_env_bin = envs/pvac/.pixi/envs/default/bin">pvac_env_bin</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>envs/pvac/.pixi/envs/default/bin</code></td>
<td class="ox-p-desc">The pvac pixi env&#x27;s own bin dir: MHCnuggets II&#x27;s predict() shells out to the<br>literal command &quot;python&quot;, which must resolve to the pvac env interpreter.<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy read_group_platform = value" aria-label="Copy read_group_platform = BGI to clipboard" data-copy="read_group_platform = BGI">read_group_platform</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>BGI</code></td>
<td class="ox-p-desc">Read-group PL (platform unit) written into BAM headers. &quot;BGI&quot; for<br>DNBSEQ/MGISEQ data; set &quot;ILLUMINA&quot; for Illumina FASTQs.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_bqsr = value" aria-label="Copy run_bqsr = true to clipboard" data-copy="run_bqsr = true">run_bqsr</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">Base-recalibration: &quot;true&quot;/&quot;false&quot; (string; tested with when = comparisons).<br>&quot;false&quot; publishes the un-recalibrated markdup BAM under the same bqsr/<br>paths via the companion rule bqsr_passthrough (rules/align.oxoflow), so the<br>full downstream somatic chain stays producible without BQSR (issue #33 N1).<br>&quot;true&quot; runs the GATK BQSR chain as before. Note the swap invalidates the<br>affected rules&#x27; fingerprints (different producing rule behind identical<br>output paths) — the bqsr/{sample}/ products are re-created on next run.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_hla_loh = value" aria-label="Copy run_hla_loh = false to clipboard" data-copy="run_hla_loh = false">run_hla_loh</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">HLA-LOH (venus#31 P1 item 4, hla_loh): spechla-loh (SpecHLA 1.0.12&#x27;s<br>built-in cal.hla.copy.pl — DASH is not packaged on bioconda/pypi, disclosed<br>in the method rationale) with purity/ploidy from the ASCAT fit. &quot;false&quot;<br>(default): opt-in — spechla-loh is not auto-invoked by SpecHLA and its<br>copy-ratio inference inherits tumor-purity uncertainty. &quot;true&quot; + a paired<br>cohort instantiates hla_loh/{pair_id}.loh.tsv per WGS pair. -C het-SNP<br>cutoff stays at the tool default 5 (hla_loh_het_cutoff).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_hla_rna = value" aria-label="Copy run_hla_rna = false to clipboard" data-copy="run_hla_rna = false">run_hla_rna</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">RNA-side HLA typing (venus#31 P1 item 3, hla_dna_rna_qc): arcasHLA from the<br>bulk-RNA BAM, cross-checked against the SpecHLA DNA typing per gene<br>(hla_qc/{pair_id}.consistency.tsv). &quot;false&quot; (default) = not a hard<br>dependency — same rationale as run_tcr: opt-in bulk-RNA module whose<br>reference bring-up is a per-machine ops step (arcasHLA builds dat/ INSIDE<br>its env prefix; run scripts/prepare_arcas_ref.sh once after pixi install of<br>envs/arcas). &quot;true&quot; instantiates hla_rna/{sample}/... per bulk-RNA sample<br>and hla_qc/{pair_id}.consistency.tsv per WGS pair.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_scrna_corr = value" aria-label="Copy run_scrna_corr = false to clipboard" data-copy="run_scrna_corr = false">run_scrna_corr</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">scRNA corroboration of neoantigen candidates (venus#31 P1 item 5,<br>scrna_corroboration + neoantigen_report_scrna): %positive of each candidate<br>gene in the pair&#x27;s OWN scrna/count/{pair_id}/outs/filter_feature.h5ad,<br>merged into the per-patient neoantigen report as scrna_* columns.<br>&quot;false&quot; (default): opt-in — (a) the h5ad only exists for cohorts that ran<br>the scrna module; (b) the corroboration runs in envs/scrna (the only env<br>with h5py — reused, so NO new env and NO new lock gap). HONEST CAVEAT:<br>dnbc4tools&#x27; h5ad carries NO malignant-cell annotation, so %positive is<br>over ALL filtered cells of the sample — a coarse &quot;is the mutated gene<br>expressed at all&quot; signal, never tumor-cell expression prevalence; the<br>caveat travels with the data (report summary detail + markdown).<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_tcr = value" aria-label="Copy run_tcr = false to clipboard" data-copy="run_tcr = false">run_tcr</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">TCR repertoire (venus#31 P1 item 2): TRUST4 from the bulk-RNA BAM.<br>&quot;false&quot; (default) = not a hard dependency — most venus cohorts are<br>tumor-only organoids where bulk-RNA TCR adds little and sensitivity is<br>depth-dependent. &quot;true&quot; instantiates tcr/{sample}.tcrb.clonotypes.tsv per<br>bulk-RNA sample. Requires trust_bcrtcr_fa + trust_imgt_fa built once via<br>scripts/prepare_trust4_ref.sh (venus.oxoflow: trust_ref_dir usage).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy scrna_bin = value" aria-label="Copy scrna_bin = refdata/dnbc4tools to clipboard" data-copy="scrna_bin = refdata/dnbc4tools">scrna_bin</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/dnbc4tools</code></td>
<td class="ox-p-desc">Single-cell reference (dnbc4tools genomeDir; includes STAR index + genes)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy scrna_chemistry = value" aria-label="Copy scrna_chemistry = scRNAv2HT to clipboard" data-copy="scrna_chemistry = scRNAv2HT">scrna_chemistry</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>scRNAv2HT</code></td>
<td class="ox-p-desc">Single-cell reference (dnbc4tools genomeDir; includes STAR index + genes)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy scrna_darkreaction = value" aria-label="Copy scrna_darkreaction = R1,R1 to clipboard" data-copy="scrna_darkreaction = R1,R1">scrna_darkreaction</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>R1,R1</code></td>
<td class="ox-p-desc">Single-cell reference (dnbc4tools genomeDir; includes STAR index + genes)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy scrna_min_umi = value" aria-label="Copy scrna_min_umi = 1000 to clipboard" data-copy="scrna_min_umi = 1000">scrna_min_umi</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>1000</code></td>
<td class="ox-p-desc">Single-cell reference (dnbc4tools genomeDir; includes STAR index + genes)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy scrna_reference = value" aria-label="Copy scrna_reference = refdata/ref-Homo_sapiens to clipboard" data-copy="scrna_reference = refdata/ref-Homo_sapiens">scrna_reference</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/ref-Homo_sapiens</code></td>
<td class="ox-p-desc">Single-cell reference (dnbc4tools genomeDir; includes STAR index + genes)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy star_index = value" aria-label="Copy star_index = refdata/star_index_GRCh38_d1vd1 to clipboard" data-copy="star_index = refdata/star_index_GRCh38_d1vd1">star_index</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/star_index_GRCh38_d1vd1</code></td>
<td class="ox-p-desc">Bulk-RNA alignment (built from GRCh38.d1.vd1.fa + GENCODE v47 GTF)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sv_exome_args = value" aria-label="Copy sv_exome_args =  to clipboard" data-copy="sv_exome_args = ">sv_exome_args</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">SV (Manta): &quot;&quot; for WGS; for WES/panel set &quot;--exome&quot; so Manta&#x27;s depth-based<br>filters (off-target high-depth suppression) do not discard real events.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy target_bed = value" aria-label="Copy target_bed =  to clipboard" data-copy="target_bed = ">target_bed</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">WES/panel mode: target intervals + captured Mb. Empty target_bed =&gt; WGS<br>mode. target_mb is the ALL-somatic TMB denominator (default ~3000 Mb<br>callable WGS); the clinical TMB denominator is coding territory (~34 Mb<br>CCDS via --coding-mb in tmb_from_maf.py) for BOTH WGS and WES. Pass<br>tmb_target_args = &quot;--target-bed /path/regions.bed&quot; for WES/panel so the<br>all-somatic Mb is computed from merged capture intervals instead.<br>target_bed itself is the documented anchor for the interval set; the tools<br>that need it receive it through the *_args fragments below (rules cannot<br>branch on config, so each tool has its own passthrough key).<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy target_mb = value" aria-label="Copy target_mb = 3000 to clipboard" data-copy="target_mb = 3000">target_mb</button></td>
<td class="ox-p-t"><code>int</code></td>
<td class="ox-p-d"><code>3000</code></td>
<td class="ox-p-desc">WES/panel mode: target intervals + captured Mb. Empty target_bed =&gt; WGS<br>mode. target_mb is the ALL-somatic TMB denominator (default ~3000 Mb<br>callable WGS); the clinical TMB denominator is coding territory (~34 Mb<br>CCDS via --coding-mb in tmb_from_maf.py) for BOTH WGS and WES. Pass<br>tmb_target_args = &quot;--target-bed /path/regions.bed&quot; for WES/panel so the<br>all-somatic Mb is computed from merged capture intervals instead.<br>target_bed itself is the documented anchor for the interval set; the tools<br>that need it receive it through the *_args fragments below (rules cannot<br>branch on config, so each tool has its own passthrough key).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy tmb_target_args = value" aria-label="Copy tmb_target_args =  to clipboard" data-copy="tmb_target_args = ">tmb_target_args</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">WES/panel mode: target intervals + captured Mb. Empty target_bed =&gt; WGS<br>mode. target_mb is the ALL-somatic TMB denominator (default ~3000 Mb<br>callable WGS); the clinical TMB denominator is coding territory (~34 Mb<br>CCDS via --coding-mb in tmb_from_maf.py) for BOTH WGS and WES. Pass<br>tmb_target_args = &quot;--target-bed /path/regions.bed&quot; for WES/panel so the<br>all-somatic Mb is computed from merged capture intervals instead.<br>target_bed itself is the documented anchor for the interval set; the tools<br>that need it receive it through the *_args fragments below (rules cannot<br>branch on config, so each tool has its own passthrough key).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trust_bcrtcr_fa = value" aria-label="Copy trust_bcrtcr_fa = refdata/bcrtcr.fa to clipboard" data-copy="trust_bcrtcr_fa = refdata/bcrtcr.fa">trust_bcrtcr_fa</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/bcrtcr.fa</code></td>
<td class="ox-p-desc">TCR repertoire (venus#31 P1 item 2): TRUST4 from the bulk-RNA BAM.<br>&quot;false&quot; (default) = not a hard dependency — most venus cohorts are<br>tumor-only organoids where bulk-RNA TCR adds little and sensitivity is<br>depth-dependent. &quot;true&quot; instantiates tcr/{sample}.tcrb.clonotypes.tsv per<br>bulk-RNA sample. Requires trust_bcrtcr_fa + trust_imgt_fa built once via<br>scripts/prepare_trust4_ref.sh (venus.oxoflow: trust_ref_dir usage).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy trust_imgt_fa = value" aria-label="Copy trust_imgt_fa = refdata/human_IMGT+C.fa to clipboard" data-copy="trust_imgt_fa = refdata/human_IMGT+C.fa">trust_imgt_fa</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/human_IMGT+C.fa</code></td>
<td class="ox-p-desc">TCR repertoire (venus#31 P1 item 2): TRUST4 from the bulk-RNA BAM.<br>&quot;false&quot; (default) = not a hard dependency — most venus cohorts are<br>tumor-only organoids where bulk-RNA TCR adds little and sensitivity is<br>depth-dependent. &quot;true&quot; instantiates tcr/{sample}.tcrb.clonotypes.tsv per<br>bulk-RNA sample. Requires trust_bcrtcr_fa + trust_imgt_fa built once via<br>scripts/prepare_trust4_ref.sh (venus.oxoflow: trust_ref_dir usage).<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy tumor_only = value" aria-label="Copy tumor_only = false to clipboard" data-copy="tumor_only = false">tumor_only</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Cohort mode flag for report gating: &quot;true&quot; = tumor-only cohort (no pair in<br>config/pairs.tsv has a control). String flag (same convention as run_bqsr —<br>when-comparisons compare strings). In a tumor-only cohort the paired-only<br>rules (ascat_paired, msi_paired, cnvkit_paired) are not instantiated, and<br>their cohort consumers are redirected to tumor-only companions that share<br>output paths with complementary when-gates:<br>ascat_cohort (tumor_only != &#x27;true&#x27;)  &lt;-&gt;  ascat_cohort_tumoronly (== &#x27;true&#x27;)<br>msi_cohort   (tumor_only != &#x27;true&#x27;)  &lt;-&gt;  msi_cohort_tumoronly (== &#x27;true&#x27;)<br>Default &quot;false&quot; (paired cohort) keeps existing runs unchanged; tumor-only<br>runs pass --arg tumor_only=true. A MIXED cohort (some pairs with a control,<br>some without) is NOT resolved by this flag — the paired cohort rules&#x27;<br>expand_inputs fan-out over config.pairs_list still references unproducible<br>per-pair inputs for the tumor-only pairs (engine limitation: no injected<br>list of paired-only pairs; documented in README &quot;Tumor-only cohorts&quot;).<br><span class="ox-param-usedby">used by <code>12</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy venus_tools = value" aria-label="Copy venus_tools = scripts to clipboard" data-copy="venus_tools = scripts">venus_tools</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>scripts</code></td>
<td class="ox-p-desc">Pipeline helpers<br><span class="ox-param-usedby">used by <code>44</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy vep_bin = value" aria-label="Copy vep_bin = refdata/vep to clipboard" data-copy="vep_bin = refdata/vep">vep_bin</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/vep</code></td>
<td class="ox-p-desc">VEP — vep-rs 0.3.1 with a JSON transcript cache (v113, GRCh38)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy vep_cache_dir = value" aria-label="Copy vep_cache_dir = refdata/vep_cache to clipboard" data-copy="vep_cache_dir = refdata/vep_cache">vep_cache_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/vep_cache</code></td>
<td class="ox-p-desc">VEP — vep-rs 0.3.1 with a JSON transcript cache (v113, GRCh38)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy vep_perl_cache = value" aria-label="Copy vep_perl_cache = refdata/vep_cache_perl to clipboard" data-copy="vep_perl_cache = refdata/vep_cache_perl">vep_perl_cache</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/vep_cache_perl</code></td>
<td class="ox-p-desc">Standard (Perl) VEP cache for the neoantigen re-annotation rule. The<br>pipeline&#x27;s primary cache (vep_cache_dir) is a vep-rs JSON cache that Perl<br>VEP cannot read — the two are separate deployments of the same release.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy vep_plugins_dir = value" aria-label="Copy vep_plugins_dir = refdata/vep_plugins to clipboard" data-copy="vep_plugins_dir = refdata/vep_plugins">vep_plugins_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>refdata/vep_plugins</code></td>
<td class="ox-p-desc">The pvac pixi env&#x27;s own bin dir: MHCnuggets II&#x27;s predict() shells out to the<br>literal command &quot;python&quot;, which must resolve to the pvac env interpreter.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card" markdown="1">

<a href="/assets/dag/oxo-flow-venus.svg?v=7e343d9047" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-venus.svg?v=7e343d9047" alt="oxo-flow-venus pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-venus — Tumor multi-omics pipeline covering the path from raw FASTQ to a cohort clinical report with an auto-generated methods section.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

Native oxo-flow design — no upstream port: steps implemented by this workflow are listed as in scope; alternate paths of the domain's conventional pipelines appear under excluded.

**In scope**

- ampliconsuite
- ampliconsuite_notrun
- ascat_cohort
- ascat_cohort_notrun
- ascat_cohort_tumoronly
- ascat_paired
- bqsr
- bqsr_passthrough
- bwa_mem2
- clinical_biomarkers_paired
- clinical_biomarkers_tumoronly
- clinical_cnv_genes
- clinical_cohort
- clinical_cohort_none
- clinical_kb_prep
- clinical_oncokb
- clinical_oncokb_skip
- clinical_report
- clinical_snv_annotate
- clinical_sv_fusions_paired
- clinical_sv_fusions_tumoronly
- cnvkit_paired
- cnvkit_tumoronly
- cohort_tables
- cohort_tables_none
- ecdna_cohort
- ecdna_cohort_none
- fastp
- fastqc
- featurecounts
- filter_mutect
- gather_chr_vcfs
- gene_symbol_map
- hla_dna_rna_qc
- hla_loh
- hla_loh_cohort
- hla_loh_cohort_none
- hla_type_dna
- hla_type_rna
- icb_linkage_page
- learn_orientation
- manta_paired
- manta_tumoronly
- mark_duplicates
- merge_counts
- merge_mutect_stats
- methods_from_rule_runs
- msi_cohort
- msi_cohort_tumoronly
- msi_frameshift_page
- msi_paired
- msisensor_scan
- multiqc
- mutect2_paired
- mutect2_tumoronly
- neoantigen_cohort
- neoantigen_cohort_none
- neoantigen_report
- neoantigen_report_paired
- neoantigen_report_scrna
- neoantigen_report_scrna_paired
- pvacfuse_run_paired
- pvacfuse_run_tumoronly
- pvacseq_run
- pvacseq_run_paired
- rna_fusion_cohort
- rna_fusion_cohort_none
- rna_fusion_screen
- rna_qc_summary
- rna_qc_summary_none
- sbs96_fit
- scrna_corroboration
- scrna_count
- scrna_fastqc
- scrna_integrate
- scrna_integrate_none
- scrna_metrics_cohort
- scrna_metrics_cohort_none
- scrna_qc_cluster
- scrna_qc_doublet
- select_pass
- star_align
- sv_deliver_paired
- sv_deliver_tumoronly
- tcr_from_rna
- tmb_per_pair
- vcf2maf
- vep_annotate
- vep_reannotate_plugins
- wgs_alignqc_summary
- wgs_alignqc_summary_nodna
- wgs_bamstats
- wgs_flagstat
- wgs_mosdepth
- wgs_verifybamid2
- wgs_verifybamid2_notrun

**Excluded**

- none

## Links

- Repository: [oxo-flow-venus](https://github.com/WangLabCSU/oxo-flow-venus)
- Upstream: [WangLabCSU/oxo-flow-venus](https://github.com/WangLabCSU/oxo-flow-venus) @ `v0.5.0`
- License: Apache-2.0 (this workflow) · Apache-2.0 (upstream)

Created on 2026-05-19 — this entry may lag behind upstream releases. See the repository's NOTICE for full attribution.
