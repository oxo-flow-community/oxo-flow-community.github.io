---
title: "Fetching public sequencing data: FastQ download, metadata and samplesheets"
description: "Fetching public sequencing data: FastQ download, metadata and samplesheets — a nextflow workflow in genomics, 22 rules, 9 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-fetchngs</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>Fetching public sequencing data: FastQ download, metadata and samplesheets</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-fetchngs">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span><span class=ox-tag-sep></span><span class="ox-tag">sra</span><span class="ox-tag">ena</span><span class="ox-tag">ddbj</span><span class="ox-tag">geo</span><span class="ox-tag">fetch</span><span class="ox-tag">fastq-download</span><span class="ox-tag ox-more-item">samplesheet</span><span class="ox-tag ox-more-item">nf-core</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+2</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-fetchngs" data-fleet-mode="full"></div>
<p class="ox-desc">Fetch metadata and raw data from public databases: SRA/ENA/DDBJ/GEO sequencing runs and PRIDE proteomics projects. Given run, experiment, study, biosample, GEO-series or PRIDE project identifiers, the workflow retrieves ENA metadata, downloads FastQ files (FTP by default, or sra-tools/Aspera/fastq-dl with upstream per-run fallback), validates checksums, and auto-creates a samplesheet, id mappings and MultiQC config under ngs/ ready for downstream nf-core pipelines (including mag 5.x, detaxizer and viralmetagenome formats). PRIDE project files are listed and downloaded under proteomics/. Optional --sample_names names runs from templates with an NCBI GEO lookup and report. Same tool versions and equivalent analysis steps, invoked through oxo-flow.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-fetchngs" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-fetchngs</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-fetchngs" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">22</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 2 CPUs / 12 GB per rule (download)">up to 2 CPUs / 12 GB per rule (download)</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--nf"><span class="dot" aria-hidden="true"></span>nf-core port</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">genomics</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/nf-core/fetchngs">nf-core/fetchngs</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>2.0.0</code></span></div>
<div class="ox-kv"><span class="k">Last verified</span><span class="v">2026-12-13</span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2289.1"><code>10.48546/workflowhub.workflow.2289.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="python">python</span><span class="tchip" title="wget">wget</span><span class="tchip ox-more-item" title="coreutils">coreutils</span><span class="tchip ox-more-item" title="curl">curl</span><span class="tchip ox-more-item" title="sra-tools">sra-tools</span><span class="tchip ox-more-item" title="pigz">pigz</span><span class="tchip ox-more-item" title="fastq-dl">fastq-dl</span><span class="tchip ox-more-item" title="aspera-cli">aspera-cli</span><span class="tchip ox-more-item" title="pridepy">pridepy</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+7</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-fetchngs</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>SRA data fetch pipeline</strong>: give it a list of SRA/ENA/DDBJ accessions (e.g. <code>SRR9984183</code>) and it validates them, fetches run metadata, downloads FASTQ through several backends, and emits a standard samplesheet ready for nf-core pipelines — plus a MultiQC config.</p>
<p><strong>1. Input validation</strong> — the <code>ids</code> sample group defines the accessions to fetch; <code>check_ids</code> validates them against the SRA/ENA/DDBJ/GEO accession patterns and deduplicates; everything downstream is gated on this list, and <code>sra_ids_to_runinfo</code> pulls the ENA run metadata (runinfo) for each validated id.</p>
<p><strong>2. Download manifest</strong> — <code>sra_runinfo_to_ftp</code> turns the metadata into one download manifest per sample; this is the common entry point of every download route.</p>
<p><strong>3. FASTQ download (parallel tool backends)</strong> — from the manifest the pipeline fans out several download routes: <code>sra_fastq_ftp</code> over FTP; <code>sra_prefetch</code> prefetches and <code>sra_fastq_sratools</code> converts to FASTQ; <code>sra_fastq_aspera</code> over Aspera; plus a fallback chain (<code>sra_prefetch_fallback</code> → <code>sra_fastq_sratools_fallback</code>, and <code>sra_fastq_ftp_aspera_fallback</code>) and a dbGaP-specific chain (<code>sra_prefetch_dbgap</code> → <code>sra_fastq_sratools_dbgap</code>). Which route actually runs depends on the data source and runtime conditions — the results converge into the same samplesheet generation step.</p>
<p><strong>4. Samplesheet assembly and aggregation</strong> — <code>sra_to_samplesheet</code> consolidates metadata and all FASTQ routes into the downstream samplesheet; <code>combine_samplesheets</code> and <code>combine_mappings</code> then merge per-sample sheets and mappings (the <code>nf_core_pipeline</code> config can tailor row format for a specific downstream nf-core pipeline).</p>
<p><strong>5. Reporting</strong> — after the mappings are combined, <code>multiqc_mappings_config</code> generates the MultiQC configuration used by the downstream aggregate report.</p>
<p><em>Verified: every rule name above is a real rule of <code>main.oxoflow</code> (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-fetchngs+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-fetchngs
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-fetchngs` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-fetchngs@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-fetchngs` clones the repo into `./oxo-flow-fetchngs`, then `oxo-flow dry-run oxo-flow-fetchngs/main.oxoflow` previews it. If `./oxo-flow-fetchngs` already exists, reuse it and run only the dry-run command.


Downloads public data by SRA/ENA accessions (network required) — configure your IDs first.

## Installation

**Engine.** oxo-flow >= 0.35.0 (tested with 0.36.1)

**Toolchain.** conda envs — content-addressed pinned specs under envs/*.yaml (bioconda/conda-forge; full installed closure pinned, seeded from the upstream nf-core/fetchngs 2.0.0 module environments); requires conda or mamba; oxo-flow auto-creates content-addressed envs on first use; no container runtime required

**Requirements.**

- ids file: one SRA/ENA/DDBJ/GEO accession or PRIDE project id per line (config.input, default test/fixtures/ids.txt), kept in sync with the [[sample_groups]] sources (sra / pride); a --samples @sheet.tsv override replaces the domain without editing either
- reference data: none — the workflow downloads data from public archives; no genome FASTA, annotation or indices required
- network: outbound access to ENA over FTP (wget -t 5 -nv -w 5 --random-wait -c -T 60, 2 retries); the sratools branch needs NCBI SRA outbound access (prefetch/fasterq-dump) plus the NCBI locate endpoint (locate.ncbi.nlm.nih.gov) for md5 verification of checksum-less prefetch archives; the aspera branch needs ENA fasp on port 33001 and outbound internet at runtime (the 4.28.0 aspera-cli package downloads the ascp client via `ascli conf ascp install`); the fastq-dl branch queries ENA and downloads from ENA's own mirrors; the PRIDE branch reaches www.ebi.ac.uk and ftp.pride.ebi.ac.uk (each pridepy call bounded by pride_timeout_seconds, default 3600 s, because pridepy's internal HTTP clients lack timeouts); --sample_names with GSM rows or geo_* fields also reaches NCBI E-utilities
- compute: up to 2 CPUs / 12 GB per rule (FTP 1 thread/1 GB, sra-tools conversion 2 threads/8 GB, fastq-dl 2 threads/12 GB, metadata 1 thread/6 GB); tool thread flags follow each rule's configured threads (upstream task.cpus); download and metadata rules carry 4 h time limits
- disk: results/ngs/fastq/ grows with the downloaded FastQ files plus md5/ checksums; results/ngs/metadata/ holds the runinfo tables (raw, filtered, and fastq-dl tables); results/ngs/manifests/ and results/proteomics/manifests/ hold the small per-instance completion manifests; results/proteomics/files/<PXD>/ grows with the selected PRIDE files; samplesheet/ stays small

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-fetchngs
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-fetchngs
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-fetchngs key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy dbgap_key = value" aria-label="Copy dbgap_key =  to clipboard" data-copy="dbgap_key = ">dbgap_key</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">dbGaP authorized-access certificate for the sratools branch (upstream<br>--dbgap_key): path to a .ngc or .jwt file. Empty = public data only — the<br>public sratools branch works without it; when set, the certificate is<br>passed through verbatim (prefetch/fasterq-dump --ngc or --perm).<br>Declared sensitive so the value is env-routed and never lands in plaintext<br>in command records, logs, or the checkpoint (lint W032).<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy download_method = value" aria-label="Copy download_method = ftp to clipboard" data-copy="download_method = ftp">download_method</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>ftp</code></td>
<td class="ox-p-desc">Download method, one of &#x27;ftp&#x27; (upstream default), &#x27;sratools&#x27;, &#x27;aspera&#x27; or<br>&#x27;fastq-dl&#x27;. Upstream 2.0.0 also accepts &#x27;aws&#x27; (SRA mirror on AWS); that<br>branch is not ported — see the README exclusion note.<br>Each method gates its own branch of download rules. The ftp/aspera<br>defaults also enable the upstream per-run sra-tools fallback<br>(sra_tools_fallback = true); set it false to opt out.<br><span class="ox-param-usedby">used by <code>12</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy email = value" aria-label="Copy email =  to clipboard" data-copy="email = ">email</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Completion notifications (upstream PIPELINE_COMPLETION, --email /<br>--email_on_fail; upstream defaults are null, here &quot;&quot;):<br>- email          address the completion summary is mailed to (sendmail/mail<br>on the host) after a run without failed rules<br>- email_on_fail  address mailed after a failed run; falls back to <code>email</code><br>when empty<br>These drive the [workflow] on_complete / on_error hooks above (engine &gt;=<br>0.17.0). With both empty (the default) both hooks are no-ops, matching<br>upstream&#x27;s null params; older engines ignore the [workflow] keys entirely.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy email_on_fail = value" aria-label="Copy email_on_fail =  to clipboard" data-copy="email_on_fail = ">email_on_fail</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Completion notifications (upstream PIPELINE_COMPLETION, --email /<br>--email_on_fail; upstream defaults are null, here &quot;&quot;):<br>- email          address the completion summary is mailed to (sendmail/mail<br>on the host) after a run without failed rules<br>- email_on_fail  address mailed after a failed run; falls back to <code>email</code><br>when empty<br>These drive the [workflow] on_complete / on_error hooks above (engine &gt;=<br>0.17.0). With both empty (the default) both hooks are no-ops, matching<br>upstream&#x27;s null params; older engines ignore the [workflow] keys entirely.<br><span class="ox-param-unused">not referenced by any rule (ported for upstream compatibility — overriding has no effect here)</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ena_metadata_fields = value" aria-label="Copy ena_metadata_fields =  to clipboard" data-copy="ena_metadata_fields = ">ena_metadata_fields</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Comma-separated ENA metadata fields; empty = upstream default field list.<br>Must include run_accession (checked by sra_ids_to_runinfo.py, as upstream).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy extra_fastqdl_args = value" aria-label="Copy extra_fastqdl_args =  to clipboard" data-copy="extra_fastqdl_args = ">extra_fastqdl_args</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">Additional arguments passed to fastq-dl when download_method = &#x27;fastq-dl&#x27;,<br>e.g. &#x27;--protocol https&#x27; (upstream --extra_fastqdl_args). Empty by default.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy input = value" aria-label="Copy input = test/fixtures/ids.txt to clipboard" data-copy="input = test/fixtures/ids.txt">input</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/ids.txt</code></td>
<td class="ox-p-desc">File containing SRA/ENA/GEO/DDBJ/PRIDE identifiers, one per line (upstream<br>--input). Keep in sync with the [[sample_groups]] sources below: check_ids<br>validates this file, the sample sources drive the per-id expansion.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy nf_core_pipeline = value" aria-label="Copy nf_core_pipeline =  to clipboard" data-copy="nf_core_pipeline = ">nf_core_pipeline</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">nf-core pipeline to tailor the samplesheet for (upstream 2.0.0 schema<br>enum: ampliseq / atacseq / detaxizer / mag / metatdenovo / rnaseq / sarek /<br>taxprofiler / viralmetagenome / viralrecon; metatdenovo and viralrecon add<br>no extra columns); empty = none.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy nf_core_rnaseq_strandedness = value" aria-label="Copy nf_core_rnaseq_strandedness = auto to clipboard" data-copy="nf_core_rnaseq_strandedness = auto">nf_core_rnaseq_strandedness</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>auto</code></td>
<td class="ox-p-desc">nf-core pipeline to tailor the samplesheet for (upstream 2.0.0 schema<br>enum: ampliseq / atacseq / detaxizer / mag / metatdenovo / rnaseq / sarek /<br>taxprofiler / viralmetagenome / viralrecon; metatdenovo and viralrecon add<br>no extra columns); empty = none.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy out_dir = value" aria-label="Copy out_dir = results to clipboard" data-copy="out_dir = results">out_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>results</code></td>
<td class="ox-p-desc">File containing SRA/ENA/GEO/DDBJ/PRIDE identifiers, one per line (upstream<br>--input). Keep in sync with the [[sample_groups]] sources below: check_ids<br>validates this file, the sample sources drive the per-id expansion.<br><span class="ox-param-usedby">used by <code>22</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy proteomics_file_categories = value" aria-label="Copy proteomics_file_categories = RAW to clipboard" data-copy="proteomics_file_categories = RAW">proteomics_file_categories</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>RAW</code></td>
<td class="ox-p-desc">PRIDE file categories to download (upstream --proteomics_file_categories).<br>The engine validates the comma-separated list at the config boundary (also<br>in dry-run): categories must be unique and in canonical order<br>RAW,PEAK,SEARCH,RESULT,SPECTRUM_LIBRARY,OTHER,FASTA. SDRF files describing<br>the experimental design are always downloaded.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sample_mapping_fields = value" aria-label="Copy sample_mapping_fields = experiment_accession,run_accession,sample_accession,experiment_alias,run_alias,sample_alias,experiment_title,sample_title,sample_description to clipboard" data-copy="sample_mapping_fields = experiment_accession,run_accession,sample_accession,experiment_alias,run_alias,sample_alias,experiment_title,sample_title,sample_description">sample_mapping_fields</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>experiment_accession,run_accession,sample_accession,experiment_alias,run_alias,sample_alias,experiment_title,sample_title,sample_description</code></td>
<td class="ox-p-desc">nf-core pipeline to tailor the samplesheet for (upstream 2.0.0 schema<br>enum: ampliseq / atacseq / detaxizer / mag / metatdenovo / rnaseq / sarek /<br>taxprofiler / viralmetagenome / viralrecon; metatdenovo and viralrecon add<br>no extra columns); empty = none.<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sample_names = value" aria-label="Copy sample_names =  to clipboard" data-copy="sample_names = ">sample_names</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">CSV/TSV with columns accession, name and optional sample, used to name the<br>downloaded FastQ files and the samplesheet samples (upstream --sample_names).<br>Not available with download_method = &#x27;fastq-dl&#x27;. Empty = default names<br>(&lt;experiment&gt;_&lt;run&gt;). See README.md for the template rules.<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy skip_download = value" aria-label="Copy skip_download = false to clipboard" data-copy="skip_download = false">skip_download</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">Upstream 2.0.0 renamed --skip_fastq_download to --skip_download: only fetch<br>metadata (and PRIDE file lists) and write the samplesheet/report, download<br>no FastQ or PRIDE files. Upstream keeps the old name only as a hidden<br>deprecated parameter that accepts false; this port does not declare it.<br><span class="ox-param-usedby">used by <code>12</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy sra_tools_fallback = value" aria-label="Copy sra_tools_fallback = true to clipboard" data-copy="sra_tools_fallback = true">sra_tools_fallback</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>true</code></td>
<td class="ox-p-desc">Per-run fallback (upstream SRA workflow <code>branch</code>), ON by default to match<br>nf-core/fetchngs 2.0.0, which routes a run with NEITHER an FTP link<br>(fastq_1) NOR a fasp link (fastq_aspera) to sra-tools under every download<br>method:<br>- download_method = &#x27;ftp&#x27;: link-less runs -&gt; prefetch + fasterq-dump<br>(sra_prefetch_fallback + sra_fastq_sratools_fallback);<br>- download_method = &#x27;aspera&#x27;: link-less runs -&gt; prefetch + fasterq-dump;<br>runs with an FTP link but no fasp link -&gt; the FTP fallback<br>(sra_fastq_ftp_aspera_fallback);<br>- download_method = &#x27;fastq-dl&#x27;: link-less runs -&gt; prefetch +<br>fasterq-dump (unconditional, like the other methods).<br>Set false to opt out: such runs are then skipped with a warning (a<br>documented deviation from upstream).<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card ox-dag-card--wide" markdown="1">

<a href="/assets/dag/oxo-flow-fetchngs.svg?v=685d02910a" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-fetchngs.svg?v=685d02910a" alt="oxo-flow-fetchngs pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-fetchngs — Fetch metadata and raw data from public databases: SRA/ENA/DDBJ/GEO sequencing runs and PRIDE proteomics projects.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- check_ids
- sra_ids_to_runinfo
- sra_runinfo_to_ftp
- sra_run_ownership
- sra_apply_ownership
- sra_sample_names
- sra_fastq_ftp
- sra_prefetch
- sra_fastq_sratools
- sra_fastq_fastqdl
- sra_prefetch_fallback
- sra_fastq_sratools_fallback
- sra_prefetch_dbgap
- sra_fastq_sratools_dbgap
- sra_fastq_aspera
- sra_fastq_ftp_aspera_fallback
- sra_to_samplesheet
- combine_samplesheets
- combine_mappings
- multiqc_mappings_config
- pride_files_metadata
- pride_download

**Excluded**

- --download_method aws (P2, optional download variant): not ported. Upstream 2.0.0 (commit a41a9e370a3731188c713ac1a374ea10084f2491) download_method enum is [aspera, aws, fastq-dl, ftp, sratools]; the port supports ftp (default), sratools, aspera and fastq-dl. Upstream's aws branch stages per-run s3://sra-pub-run-odp/ objects with Nextflow's anonymous S3 filesystem (tests set aws.client.anonymous = true) and falls back per run when an object is missing. The pinned oxo-flow S3 backend is feature-gated and credential-only, and no upstream-pinned environment bundles sra-tools with an S3 client, so a faithful branch would need a new composite environment plus a per-run existence manifest. The config boundary rejects --download_method aws (and any other value outside the supported choices [ftp, sratools, aspera, fastq-dl]) at validation time with a non-zero exit before any rule is planned: Error: invalid value 'aws' for config 'download_method'. Allowed: [ftp, sratools, aspera, fastq-dl]. See README.md (Download method scope).

**Not applicable** (upstream-absent features, boilerplate, dead code, deliberate non-goals — see the excluded-key taxonomy in [Traitome/oxo-flow#267](https://github.com/Traitome/oxo-flow/issues/267))

- nf-core/untar module: already unreachable in 1.12.0 (no workflow/subworkflow included it) and removed from the upstream tree entirely in 1.13.0; the port never carried a rule for it
- adaptivecard/slackreport webhook assets + hook_url/imNotification: removed by upstream in 1.13.0, so there is nothing to port (see the README fidelity table)
- softwareVersionsToYAML + pipeline_info/nf_core_fetchngs_software_versions.yml: nf-core plugin/topic boilerplate; covered by the engine-native `oxo-flow report --versions-yml` export, not by a runtime rule (see README)
- deprecated --skip_fastq_download alias: upstream 2.0.0 keeps the old name only as a hidden deprecated parameter that accepts false. The port does not declare it; use --skip_download.

## Live-test profile

Published live bench evidence (2026-12-31, oxo-flow 0.38.1, exit 0) covers the default configuration (download_method=ftp, skip_download=false, no sample_names) on the shipped fixture accessions (three SRA runs plus PRIDE PXD000001): 28 tasks succeeded across 22 rules, including ENA metadata lookups, FTP downloads, per-run sra-tools prefetch/fasterq-dump fallbacks, PRIDE metadata/download, and samplesheet/mapping outputs.

**Not exercised by the live run**

- non-default download methods and branches: download_method=aspera, fastq-dl and explicitly selected sratools; dbgap_key certificate path
- skip_download=true and sample_names/GEO lookup branches
- download_method=aws (excluded upstream branch, not ported)

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-fetchngs/blob/fd24de44ecf12eee8e9c2e8128d110883eb52432/README.md#fidelity).

## Fidelity

Default-parameters main execution path (`--download_method ftp`,
`--skip_download false`, no `--sample_names`). Rows cover every upstream
process/subworkflow that the default path touches, plus the ported optional
branches.

| Upstream process/rule | oxo-flow rule | Tool (version) | Notes |
|---|---|---|---|
| PIPELINE_INITIALISATION (input schema) | `check_ids` | python 3.13.7 | Upstream 2.0.0 validates `--input` against `assets/schema_input.json` via the nf-schema plugin (`samplesheetToList`); oxo-flow has no schema plugin, so `scripts/check_ids.py` enforces the same two patterns (SRA/ENA/DDBJ/GEO and PRIDE `PXD\d{6,}`), the same one-id-per-line contract, deduplication, the schema error wording and the upstream minimal `--ena_metadata_fields` check. Outputs `results/pipeline_info/input_ids.txt` (the effective selected ids) plus internal `.fetchngs/sra_ids.txt` / `.fetchngs/pride_ids.txt` manifests — the selected ids split by source, which drive the aggregate samplesheet/multiqc rules and `--sample_names` (so a PRIDE id never needs a sequencing samplesheet and a `--samples` subset never pulls in stale per-id outputs). The fixture file is validated in full; the ids channel itself is the selected `[[sample_groups]]` domain (`sra` / `pride`), so keep `[config] input` and the groups in sync for permanent edits. |
| SRA_IDS_TO_RUNINFO | `sra_ids_to_runinfo` | python 3.13.7 (`quay.io/biocontainers/python:3.13.7`, the upstream 2.0.0 pin) | Upstream `sra_ids_to_runinfo.py` **verbatim from 2.0.0**: bounded retries (4 attempts, 5 s exponential backoff, 300 s cap, 60 s timeout), damaged/truncated/empty ENA replies re-requested and then fatal, an id whose experiment has no runs fails after 2 empty-reply attempts instead of being dropped, `run_accession` required, `--ena_metadata_fields` quoting/whitespace collapse as upstream. One instance per input id. The intermediate `<id>.runinfo.tsv` is kept in `ngs/metadata/` (upstream leaves it unpublished in the work directory; oxo-flow requires declared outputs for the DAG contract). |
| SRA_RUNINFO_TO_FTP | `sra_runinfo_to_ftp` | python 3.9.5 | `sra_runinfo_to_ftp.py` verbatim (2.0.0 unchanged from 1.13.0), with the port's `lineterminator="\n"` fix so `cut -f` lookups work. Output `<id>.runinfo_ftp.tsv` → `ngs/metadata/`. |
| SRA_FETCH_FASTQ `--sample_names` + SRA_NCBI_LOOKUP (2.0.0) | `sra_sample_names` | python 3.13.7 | Port of `sraReadSampleNames`, `sraCheckSampleNames`, `resolveSampleNames` and the `sampleName*` helpers of `subworkflows/local/sra_fetch_fastq/main.nf` / `utils_nfcore_fetchngs_pipeline/main.nf`, plus the upstream `bin/sra_ncbi_lookup.py` verbatim for the GEO/organism lookup. Resolves run > experiment > sample > study precedence, fallback chains, collisions, shared-sample checks, 200-character limits and the report; writes `ngs/samplesheet/sample_names_report.tsv`, `ngs/metadata/ncbi_lookup.tsv` (only when needed) and a port-side run mapping `ngs/metadata/sample_names.tsv` read by the download/samplesheet rules. Deviation: validation runs after the metadata fetch (upstream validates at pipeline start); naming problems still fail before any FastQ download. Live check against GSM4907283 reproduced the upstream names (`SRR13055517_GSM4907283_PanCK-ROI009_Homo_sapiens_OTHER`) and sample labels. |
| SRA_FASTQ_FTP | `sra_fastq_ftp` | wget 1.25.0 (`community.wave.seqera.io/library/gzip_wget:041a8ba200c3fa3f`, the upstream Seqera Wave image bundling gzip 1.14 + wget 1.25.0), md5sum (coreutils, same image) | wget flags `-t 5 -nv -w 5 --random-wait -c -T 60`, `<prefix>[_1\|_2].fastq.gz` naming (prefix = `--sample_names` name or `<experiment>_<run>`) and `echo md5 … \| md5sum -c` verification byte-identical; fastq → `ngs/fastq/`, md5 → `ngs/fastq/md5/`. Upstream 2.0.0 resource change (PR 411): 1 CPU / 1 GB. **No outputs declared** because the produced file set (single- vs paired-end, per-run names) is data-dependent — md5 verification in the command is the correctness gate. Runs without an FTP link are routed to the per-run sratools fallback by default (`sra_tools_fallback = true`, upstream `branch` triage); only an explicit `sra_tools_fallback = false` skips them with a warning. |
| FASTQDL | `sra_fastq_fastqdl` | fastq-dl 4.0.1 (`community.wave.seqera.io/library/fastq-dl:4.0.1--0758300a069ba945`, the upstream 2.0.0 module pin) | When-gated on `download_method = "fastq-dl"`. `fastq-dl {extra_fastqdl_args} --prefix <id> --accession <run> --cpus 2 --outdir .` — the upstream script with `ext.args = params.extra_fastqdl_args` (2.0.0 PR 415). Runs with neither FTP nor fasp link are triaged to the sratools fallback rules (upstream `branch`), enabled unconditionally for this method. The tool's `<run>[_1\|_2].fastq.gz` outputs move to `ngs/fastq/`, `<id>-run-info.tsv` (+ paired-run `<id>-run-mergers.tsv`, upstream optional) to `ngs/metadata/`. Deviations: `retries = 1` (the module carries no `error_retry` label), and the port keeps 2 threads / 12 GB (upstream `process_medium` is 6 / 36 GB). |
| CUSTOM_SRATOOLSNCBISETTINGS + SRATOOLS_PREFETCH | `sra_prefetch` | sra-tools 3.2.1 + curl 8.14.1 (`community.wave.seqera.io/library/sra-tools_curl:c1e36977de327cd2`, the upstream 2.0.0 Wave image) | When-gated branch, off by default (`download_method = "sratools"` + `dbgap_key` empty): per-run `prefetch` under the upstream `retry_with_backoff` policy (5 attempts / 1 s base / 100 s max) + `vdb-validate <run>` and, when the archive carries no checksums, an md5 comparison against the NCBI locate endpoint. One `ngs/custom/user-settings.mkfg` is copied from an existing `vdb-config -o n NCBI_SETTINGS` file when present, otherwise written with a GUID and cloud identity reporting, published as upstream. SRA records land in `ngs/sra/<id>/` (intermediates; upstream leaves them in the work directory). |
| SRATOOLS_FASTERQDUMP | `sra_fastq_sratools` | sra-tools 3.2.1 + pigz 2.8 (`community.wave.seqera.io/library/sra-tools_pigz:dd7a0b6dd85ec25a`, the upstream 2.0.0 Wave image) | When-gated on `download_method = "sratools"`; depends on `sra_prefetch`. Consumes the per-run prefetch directories. `fasterq-dump --split-files --include-technical --threads 2 --outfile <prefix>.fastq` + the paired-run guard `mv <prefix>.fastq <prefix> \|\| echo 'No third file'` (ncbi/sra-tools#865) + `pigz --no-name --processes 2`. Files land in `ngs/fastq/`; the split files are `<prefix>_1.fastq` / `<prefix>_2.fastq` (plus the `<prefix>.fastq` "third file", moved aside), so paired runs produce `<prefix>_1.fastq.gz` / `<prefix>_2.fastq.gz`. |
| Per-run sratools fallback (upstream FETCHNGS `branch`: runs without FTP/fasp links — gated on `sra_tools_fallback` for ftp/aspera, unconditionally for fastq-dl) | `sra_prefetch_fallback` + `sra_fastq_sratools_fallback` | same sra-tools images as above | On by default for `ftp`/`aspera` (`sra_tools_fallback = true`) and unconditional for `fastq-dl`; processes exactly the rows whose metadata has neither `fastq_1` nor `fastq_aspera` (re-derived from the runinfo tsv), mirroring the sratools-method rules. The FTP rule keeps the runs that do have links. A configured dbGaP certificate flows into the triage too, like upstream. |
| dbGaP (`--dbgap_key`) | `sra_prefetch_dbgap` + `sra_fastq_sratools_dbgap` | same sra-tools images | When-gated on `download_method = "sratools"` + `dbgap_key` set. The certificate is passed through verbatim (`.ngc` → `--ngc`, `.jwt` → `--perm`) exactly like the upstream modules; the port itself needs no credentials. |
| ASPERA_CLI | `sra_fastq_aspera` | aspera-cli 4.28.0 (`quay.io/biocontainers/aspera-cli:4.28.0--hdfd78af_0`, the upstream 2.0.0 pin) | When-gated on `download_method = "aspera"`: `"$ASCP" -QT -l 300m -P33001 -i "$BYPASS_KEY"` against the `fastq_aspera` fasp links with user `era-fasp`, md5-verified like FTP. 2.0.0 (PR 418) updates the CLI to 4.28.0; ascp is installed at runtime via `ascli conf ascp install` and the RSA bypass key is read from the SDK directory next to the installed ascp (the 1.13.0 `assets/aspera_bypass_rsa.pem` asset is gone). Upstream also sends runs without fasp links to the ftp/sra-tools branches per run; that triage is ported as the sratools and FTP fallback rules, on by default (`sra_tools_fallback = true`). |
| Per-run FTP fallback for the aspera method | `sra_fastq_ftp_aspera_fallback` | wget 1.25.0 (same Wave image as `sra_fastq_ftp`) | On by default for `download_method = "aspera"` (`sra_tools_fallback = true`): downloads exactly the rows with `fastq_1` set and `fastq_aspera` empty, with the same wget flags/md5 verification as `sra_fastq_ftp`. Together with the sratools fallback the runinfo tsv is fully partitioned — every run is downloaded exactly once. |
| Resolved SRA metadata `.unique()` | `sra_run_ownership` + `sra_apply_ownership` | python 3.9.5 | Port-added dedup rules: overlapping input ids (an experiment plus one of its runs, or overlapping study/experiment ids) resolve to the same ENA run rows. Each run is assigned to the first selected id that resolves it and every per-id runinfo table is filtered to its owned rows, so downloads and samplesheets see each run exactly once (upstream `ch_sra_metadata.unique()`). Shadowed ids produce empty intermediates, which the aggregate rules skip. |
| CHANNEL_SRA_CREATE_CSV + `buildPipelineMap` | `sra_to_samplesheet` | python 3.9.5 | Ported 1:1 from 2.0.0 `buildPipelineMap`: removed keys (`id`, `md5_1/2`, `single_end`, `fastq_1/2`, `sample_name`, `sample_label`), `sample` = `--sample_names` label or the experiment accession, `fastq_1/2` = `<outdir>/ngs/fastq/<file>` named per the routed branch (ftp/aspera `<prefix>[_1\|_2]`; sratools `<prefix>[_1\|_2].fastq.gz`; fastq-dl `<run>[_1\|_2]`), ENA columns appended, quoted header/values as upstream, and the `--sample_mapping_fields` validation with upstream error text. With `--skip_download` no FastQ exists, so the ENA links are written instead (upstream keeps the metadata channel unchanged). Upstream 2.0.0 `nf_core_pipeline` extras: **mag 5.x** (`sample,run,group,short_reads_1,short_reads_2,short_reads_platform,long_reads,long_reads_platform`; ONT/PacBio rows go to `long_reads`, `group` = study accession or `0`), **detaxizer** (one row per run, `sample` = `<sample>_<run>`, `short_reads_fastq_1/2`, `long_reads_fastq_1`), **viralmetagenome** (`sample` = run accession, `group` = sanitized experiment/label, `fastq_1/2`), plus ampliseq/atacseq/rnaseq/sarek/taxprofiler and the no-extra-column metatdenovo/viralrecon values. |
| `collectFile('samplesheet.csv')` | `combine_samplesheets` | system (bash + coreutils) | Gathers the per-id sheets named in `.fetchngs/sra_ids.txt` (the `check_ids` manifest restricted to the selected samples), waits for every `sra_to_samplesheet` instance, then applies `keepHeader: true, sort: true` semantics — header once, value rows sorted (`LC_ALL=C sort`, identical for the ASCII rows). `ngs/samplesheet/samplesheet.csv`. Skipped by a `wc_lines` gate when there are no selected SRA ids (a PRIDE-only run has no sequencing samplesheet). |
| `collectFile('id_mappings.csv')` | `combine_mappings` | system (bash + coreutils) | Same manifest gather/sort semantics; `ngs/samplesheet/id_mappings.csv`. |
| MULTIQC_MAPPINGS_CONFIG | `multiqc_mappings_config` | python 3.9.5 | `multiqc_mappings_config.py` byte-identical to the upstream bin script; reads the `id_mappings.csv` produced by `combine_mappings` (same `sra_ids.txt` gate) and writes `ngs/samplesheet/multiqc_config.yml`. Gated on `sample_mapping_fields` being set (on by default) and selected SRA ids being present. |
| PRIDEPY_STREAMFILESMETADATA (2.0.0) | `pride_files_metadata` | pridepy 0.0.16 (`quay.io/biocontainers/pridepy:0.0.16--pyhdfd78af_0`) | One instance per `pride`-group id: `pridepy stream-files-metadata -a <PXD> -o <PXD>.files.json`, published under `proteomics/metadata/`. Fails explicitly on an empty file because pridepy exits 0 on request failures (upstream module guard); retries twice like the upstream `withName: 'PRIDEPY_.*'` block. Runs with `--skip_download` too. |
| PRIDEPY_DOWNLOADFILE (2.0.0) | `pride_download` | pridepy 0.0.16 (`community.wave.seqera.io/library/pridepy:0.0.16--561de450e6cb976f`, the upstream Wave image) | One instance per `pride`-group id, skipped with `--skip_download`. `scripts/pride_files_to_download.py` ports `filesToDownload`/`categoryOf`: requested categories plus the SDRF (category `EXPERIMENTAL DESIGN`), warning for categories the project lacks; then `pridepy download-file-by-name -a <PXD> -f <file> -o proteomics/files/<PXD> -p ftp`, failing on empty files. Upstream retries network failures twice and caps PRIDE connections; the port keeps `retries = 2`. |
| softwareVersionsToYAML + `versions.yml` | engine-native export: `oxo-flow report --versions-yml <file> main.oxoflow` | — | oxo-flow exports an nf-core-style `versions.yml` statically from the workflow declarations: one entry per rule (22 rules) with the pinned container image, or a `system` entry for host-tool gather rules. Deviation: a standalone CI-diff artifact, not a per-process runtime capture; the topic/plugin machinery has no oxo-flow equivalent. The collected file has no consumer in fetchngs itself. |
| PIPELINE_COMPLETION | `[workflow] on_complete` + `on_error` hooks (`scripts/pipeline_completion.sh`) | sendmail / mail (host tools) | Ported onto the engine's workflow-level terminal hooks: `email` mails the completion summary, `email_on_fail` after a failed run (falling back to `email`). Both default empty, so the hooks no-op; the upstream `workflow.onError` troubleshooting line is echoed on the failed path. Hooks are best-effort and never change the run status. |
| publishDir / `--publish_dir_mode` | n/a | — | oxo-flow has no publishDir; outputs are declared directly at their `ngs/…` and `proteomics/…` paths. |

<details class="ox-evidence" markdown="1"><summary>Verification evidence</summary>

nf-core/fetchngs 2.0.0 default path: ngs/{fastq,fastq/md5,metadata,samplesheet,custom} plus proteomics/{metadata,files}; skip_download; mag 5.x columns; ENA retry/empty-reply handling; PRIDE metadata/download; sample_names/GEO lookup; on-by-default per-run sra-tools fallback; overlapping-accession dedup. validate/lint/dry-run are green and the FTP, skip_download+PRIDE, sample_names/GEO, PRIDE-only, mag ONT+Illumina, sratools and overlap paths were exercised live. No new surface-bound evidence pair was committed, so the rating is Verified, not Live-tested. --download_method aws is the only ported-branch exclusion, documented in the README/metadata.

</details>

## Links

- Repository: [oxo-flow-fetchngs](https://github.com/oxo-flow-community/oxo-flow-fetchngs)
- Upstream: [nf-core/fetchngs](https://github.com/nf-core/fetchngs) @ `2.0.0`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-08-15 · last catalog sync 2026-12-13. See the repository's NOTICE for full attribution.
