---
title: "Biosynthetic gene cluster (BGC) genome mining: annotation, antiSMASH and data warehouse"
description: "Biosynthetic gene cluster (BGC) genome mining: annotation, antiSMASH and data warehouse — a snakemake workflow in genome-mining, 126 rules, 20 tools; run notes and fleet evidence included."
---
<div class="ox-crumb"><a href="/pipelines/">Catalog</a> / <span>oxo-flow-bgcflow</span></div>
<div class="ox-detail-cols">
<div class="ox-detail-main">
<h1>Biosynthetic gene cluster (BGC) genome mining: annotation, antiSMASH and data warehouse</h1>
<div class="ox-page-badges"><span class="ox-badge ox-badge--pending" data-rating-badge="oxo-flow-bgcflow">Fleet evidence …</span> <span class="ox-badge ox-badge--origin">Official port</span> <span class="ox-badge ox-badge--sn"><span class="dot" aria-hidden="true"></span>snakemake port</span><span class=ox-tag-sep></span><span class="ox-tag">bgc</span><span class="ox-tag">secondary-metabolites</span><span class="ox-tag">antismash</span><span class="ox-tag">genome-mining</span><span class="ox-tag">prokka</span><span class="ox-tag">gtdb</span><span class="ox-tag ox-more-item">mibig</span><span class="ox-tag ox-more-item">snakemake</span><button type="button" class="ox-tag ox-more-toggle" aria-expanded="false" title="Show all tags">+2</button></div>
<div class="ox-fleet-line" data-fleet-name="oxo-flow-bgcflow" data-fleet-mode="full"></div>
<p class="ox-desc">End-to-end biosynthetic gene cluster (BGC) analysis of user-provided bacterial genomes: prokka annotation, antiSMASH 7 secondary-metabolite mining with automated database setup, per-genome BGC counts and overview tables, GTDB taxonomy lookup, MIBiG reference table download, BigSCAPE-compatible comparison preparation (symlinks, taxonomy, dataset registry, visualization mapping), and conversion of all result tables into a parquet data warehouse — ready for downstream comparison and exploration.</p>
<button type="button" class="ox-desc-toggle" aria-expanded="false" hidden>Read full description</button>
<div class="ox-hero-cta"><a class="ox-btn ox-btn--run" href="#run-it">▶ Run it</a><a class="ox-btn" href="https://github.com/oxo-flow-community/oxo-flow-bgcflow" rel="noopener">GitHub ↗</a><code class="ox-hero-cmd">$ oxo-flow run gh:oxo-flow-community/oxo-flow-bgcflow</code></div>
</div>
<div>
<div class="ox-glance">
<div class="ox-glance-title">At a glance</div>
<div class="ox-kv"><span class="k">Rating</span><span class="v live"><span class="ox-rating-pending" data-rating-badge="oxo-flow-bgcflow" data-rating-style="text">Fleet evidence</span></span></div>
<div class="ox-kv"><span class="k">Rules</span><span class="v">126</span></div>
<div class="ox-kv"><span class="k">Compute</span><span class="v"><span title="up to 4 CPUs per rule (antiSMASH)">up to 4 CPUs per rule (antiSMASH)</span></span></div>
<div class="ox-kv"><span class="k">Engine</span><span class="v"><span class="ox-badge ox-badge--sn"><span class="dot" aria-hidden="true"></span>snakemake port</span></span></div>
<div class="ox-kv"><span class="k">Origin</span><span class="v">Official port</span></div>
<div class="ox-kv"><span class="k">Domain</span><span class="v">genome-mining</span></div>
<div class="ox-kv"><span class="k">Source</span><span class="v"><a href="https://github.com/NBChub/bgcflow">NBChub/bgcflow</a></span></div>
<div class="ox-kv"><span class="k">Pinned version</span><span class="v"><code>v1.1.2</code></span></div>
<div class="ox-kv"><span class="k">Ported</span><span class="v">2026-08-15</span></div>
<div class="ox-kv"><span class="k">License</span><span class="v">Apache-2.0</span></div>
<div class="ox-kv"><span class="k">Cite</span><span class="v"><a href="https://doi.org/10.48546/workflowhub.workflow.2296.1"><code>10.48546/workflowhub.workflow.2296.1</code></a></span></div>
<div class="ox-glance-tools"><span class="k">Tools</span><div class="chips"><span class="tchip" title="prokka">prokka</span><span class="tchip" title="antismash">antismash</span><span class="tchip ox-more-item" title="python">python</span><span class="tchip ox-more-item" title="pandas">pandas</span><span class="tchip ox-more-item" title="pyarrow">pyarrow</span><span class="tchip ox-more-item" title="biopython">biopython</span><span class="tchip ox-more-item" title="requests">requests</span><span class="tchip ox-more-item" title="alive_progress">alive_progress</span><span class="tchip ox-more-item" title="lsaBGC">lsaBGC</span><span class="tchip ox-more-item" title="Core-Alleleome">Core-Alleleome</span><span class="tchip ox-more-item" title="PPanGGOLiN">PPanGGOLiN</span><span class="tchip ox-more-item" title="clinker">clinker</span><span class="tchip ox-more-item" title="InterProScan">InterProScan</span><span class="tchip ox-more-item" title="mmseqs2">mmseqs2</span><span class="tchip ox-more-item" title="getphylo">getphylo</span><span class="tchip ox-more-item" title="diamond">diamond</span><span class="tchip ox-more-item" title="mlst">mlst</span><span class="tchip ox-more-item" title="refseq_masher">refseq_masher</span><span class="tchip ox-more-item" title="metabase">metabase</span><span class="tchip ox-more-item" title="duckdb">duckdb</span><button type="button" class="tchip tchip--more ox-more-toggle" aria-expanded="false" title="Show all tools">+18</button></div></div>
<p class="cmd">$ oxo-flow pull \
  gh:oxo-flow-community/oxo-flow-bgcflow</p>
</div>
</div>
</div>

<nav class="ox-tabs" aria-label="Page sections"><a href="#semantic-overview">Introduction</a><a href="#run-it">Run it</a><a href="#installation">Installation</a><a href="#parameters">Parameters</a><a href="#workflow-graph">Workflow graph</a><a href="#scope">Scope</a><a href="#live-test-profile">Live profile</a><a href="#fidelity">Fidelity</a></nav>

<details class="ox-flow-view" open id="semantic-overview">
<summary>Semantic overview — plain-language walkthrough <span class="ox-badge ox-badge--sem">text</span></summary>
<div class="ox-sem-text">
<p><strong>BGCflow pipeline</strong>: given assembled genomes, it annotates them with prokka, detects biosynthetic gene clusters with antiSMASH, and assembles comparison datasets, project summary tables, and a parquet data warehouse.</p>
<p><strong>1. Genome input and metadata</strong> — <code>copy_custom_fasta</code> stages user FASTA files (<code>genbank_to_fna</code> covers the genbank route); <code>extract_meta_prokka</code> pulls organism metadata and <code>gtdb_prep</code> fetches GTDB taxonomy per genome. Optional branches run in parallel: <code>seqfu_stats</code> → <code>seqfu_combine</code>, <code>mash</code> → <code>mash_convert</code>, <code>fastani</code> → <code>fastani_convert</code>, <code>install_checkm</code> → <code>checkm</code>, and <code>gtdbtk</code>.</p>
<p><strong>2. Annotation</strong> — <code>prokka</code> annotates (<code>prokka_gbk</code> takes genbank input), and <code>format_gbk</code> stamps BGCflow metadata comments onto the prokka genbank. Analyses off prokka: <code>install_amrfinder</code> → <code>amrfinderplus</code> → <code>amrfinder_gather</code>, <code>roary</code> → <code>roary_out</code>, <code>install_eggnog</code> → <code>eggnog</code>, <code>deeptfactor_setup</code> → <code>deeptfactor</code> → <code>deeptfactor_to_json</code> → <code>deeptfactor_summary</code>; <code>gecco</code>, <code>cblaster_genome_db</code>, and <code>prep_automlst_gbk</code> → <code>automlst_wrapper</code> → <code>automlst_wrapper_out</code> read the formatted genbank.</p>
<p><strong>3. antiSMASH mining</strong> — <code>antismash_db_setup</code> prepares the reference databases; <code>antismash</code> (v7; <code>antismash_v6</code> for the v6 branch) then detects clusters and fans out to <code>copy_antismash</code>, <code>bgc_count</code>, <code>antismash_overview</code>, and the optional <code>arts</code> screen, plus the <code>bigscape</code> branch.</p>
<p><strong>4. Comparison preparation and summary</strong> — <code>fix_gtdb_taxonomy</code> merges the per-genome taxonomy into a table feeding <code>downstream_bgc_prep</code>, staging BGC folders for optional <code>bigslice_prep</code> → <code>bigslice</code> (via <code>install_bigslice</code>); a separate BiG-FAM chain runs <code>fetch_bigslice_db</code> → <code>query_bigslice</code> → <code>summarize_bigslice_query</code> → <code>annotate_bigfam_hits</code>. <code>antismash_overview_gather</code>, <code>copy_log_changes</code>, and <code>bgc_count</code> converge in <code>antismash_summary</code>.</p>
<p><strong>5. Data warehouse</strong> — <code>get_mibig_table</code> fetches the MIBiG reference set and <code>copy_mibig_table</code> copies it into the project tables; the antiSMASH summary, MIBiG table, and GTDB taxonomy converge into <code>csv_to_parquet</code>.</p>
<p><em>Verified: every rule name above is a real rule of main.oxoflow (oxo-flow validate); the described order follows the actual rule dependencies.</em></p>
<p class="ox-sem-line"><a class="ox-issue-mini" href="https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new?title=%5Boverview%5D+oxo-flow-bgcflow+semantic+text+correction&body=Which step or rule name looks wrong (paste the step/rule names)">Report a correction to this overview</a></p>
</div>
</details>

## Run it

```bash
oxo-flow run gh:oxo-flow-community/oxo-flow-bgcflow
```

Install the engine first (see [Installation](#installation)); the command fetches the workflow itself.

Runs straight from the catalog — `oxo-flow` checks the repo out under `.oxo-flow/repos/oxo-flow-bgcflow` and keeps outputs/checkpoints in the current directory, no manual clone. Pin a revision with `gh:oxo-flow-community/oxo-flow-bgcflow@<branch-or-tag>`.

Preview the plan first: `oxo-flow pull gh:oxo-flow-community/oxo-flow-bgcflow` clones the repo into `./oxo-flow-bgcflow`, then `oxo-flow dry-run oxo-flow-bgcflow/main.oxoflow` previews it. If `./oxo-flow-bgcflow` already exists, reuse it and run only the dry-run command.


Needs input genomes and the antiSMASH database — see Requirements.

## Installation

**Engine.** oxo-flow >= 0.38.0 (tested with 0.38.0; CI-pinned release asset with SHA-256; main.oxoflow declares min_version 0.38.0)

**Toolchain.** conda envs — direct dependencies pinned to resolved versions across all repo env specs (pip deps pinned to exact versions or immutable VCS refs); default main path uses envs/antismash.yaml, envs/prokka.yaml, envs/bgc_analytics.yaml

**Requirements.**

- genome FASTA per genome at {config.raw_dir}/fasta/<genome_id>.fna (raw_dir defaults to test/fixtures/raw; .fna/.fasta/.fa accepted)
- sample table config/samples.csv — columns genome_id,source,organism,genus,species,strain,closest_placement_reference (closest GTDB/NCBI reference accession used for taxonomy lookup; column required, value may be empty); [[sample_groups]] samples and config.samples_list must match the genome_id rows (the table does not create the sample fan-out)
- network access on first run: antiSMASH databases (~several GB, into resources/antismash_db), GTDB bac120_metadata_r220.tsv fallback table, MIBiG JSON 3.1
- optional offline/pre-staged mode: skip the antiSMASH DB download with skip_antismash_db_setup=true and a prepared DB at antismash_db_path; supply pre-staged MIBiG JSON via mibig_staged_json; GTDB offline taxonomy TSVs via gtdb_tax_paths + gtdb_offline=true
- compute: default path up to 4 CPUs per rule (prokka, antiSMASH); optional branches use upstream thread requests (antismash_v6 4, checkm 16, gtdbtk 32); no explicit memory limits — antiSMASH dominates memory and should be given scheduler headroom or a [rules.resources] memory declaration on memory-limited hosts
- disk: several GB for downloaded resources (antiSMASH DB, MIBiG) plus the data/ output tree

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
oxo-flow pull gh:oxo-flow-community/oxo-flow-bgcflow
#    (alternative: plain git clone)
#    git clone https://github.com/oxo-flow-community/oxo-flow-bgcflow
```

## Parameters

<p class="ox-param-usage">Parameters are consumed by rules through <code>{config.key}</code> placeholders in inputs, outputs, and shells. Set a value in the workflow's <code>[config]</code> section (edit the file), or override at run time with <code>oxo-flow run gh:oxo-flow-community/oxo-flow-bgcflow key=value</code> (positional, or <code>--arg key=value</code>; repeat for multiple keys). Copy a row to paste the key directly. Click any parameter name to copy <code>key = value</code>; clicking <code>default</code> copies just the value.</p>
<table class="ox-params">
<thead><tr><th>Parameter</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>
<tbody>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy antismash_db_path = value" aria-label="Copy antismash_db_path = resources/antismash_db to clipboard" data-copy="antismash_db_path = resources/antismash_db">antismash_db_path</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>resources/antismash_db</code></td>
<td class="ox-p-desc">upstream resources_path.antismash_db<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy antismash_major = value" aria-label="Copy antismash_major = 7 to clipboard" data-copy="antismash_major = 7">antismash_major</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>7</code></td>
<td class="ox-p-desc">antiSMASH (upstream rule_parameters.antismash + envs/antismash.yaml)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy antismash_taxon = value" aria-label="Copy antismash_taxon = bacteria to clipboard" data-copy="antismash_taxon = bacteria">antismash_taxon</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>bacteria</code></td>
<td class="ox-p-desc">upstream env var BGCFLOW_ANTISMASH_MODE<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy antismash_version = value" aria-label="Copy antismash_version = 7.1.0 to clipboard" data-copy="antismash_version = 7.1.0">antismash_version</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>7.1.0</code></td>
<td class="ox-p-desc">matches envs/antismash.yaml bioconda::antismash=7.1.0<br><span class="ox-param-usedby">used by <code>17</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bgc_dataset = value" aria-label="Copy bgc_dataset = data/interim/bgcs/datasets.tsv to clipboard" data-copy="bgc_dataset = data/interim/bgcs/datasets.tsv">bgc_dataset</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>data/interim/bgcs/datasets.tsv</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy bgcflow_version = value" aria-label="Copy bgcflow_version = 1.1.2 to clipboard" data-copy="bgcflow_version = 1.1.2">bgcflow_version</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>1.1.2</code></td>
<td class="ox-p-desc">BGCflow housekeeping<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gecco_version = value" aria-label="Copy gecco_version = 0.9.10 to clipboard" data-copy="gecco_version = 0.9.10">gecco_version</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>0.9.10</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtdb_api_base = value" aria-label="Copy gtdb_api_base = https://gtdb-api.ecogenomic.org to clipboard" data-copy="gtdb_api_base = https://gtdb-api.ecogenomic.org">gtdb_api_base</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>https://gtdb-api.ecogenomic.org</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtdb_offline = value" aria-label="Copy gtdb_offline = False to clipboard" data-copy="gtdb_offline = False">gtdb_offline</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>False</code></td>
<td class="ox-p-desc">upstream: use_gtdb_api False -&gt; offline mode<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtdb_release = value" aria-label="Copy gtdb_release = 220.0 to clipboard" data-copy="gtdb_release = 220.0">gtdb_release</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>220.0</code></td>
<td class="ox-p-desc">GTDB taxonomy (upstream rule_parameters.install_gtdbtk + use_gtdb_api)<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtdb_release_major = value" aria-label="Copy gtdb_release_major = 220 to clipboard" data-copy="gtdb_release_major = 220">gtdb_release_major</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>220</code></td>
<td class="ox-p-desc">GTDB release major version (upstream: release.split(&#x27;.&#x27;)[0])<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtdb_release_version = value" aria-label="Copy gtdb_release_version = r220 to clipboard" data-copy="gtdb_release_version = r220">gtdb_release_version</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>r220</code></td>
<td class="ox-p-desc">GTDB release id (e.g. r214, r220)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy gtdb_tax_paths = value" aria-label="Copy gtdb_tax_paths = [] to clipboard" data-copy="gtdb_tax_paths = []">gtdb_tax_paths</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>[]</code></td>
<td class="ox-p-desc">upstream GTDB_PATHS: space-separated user gtdb-tax tsv(s)<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy input_type = value" aria-label="Copy input_type = fna to clipboard" data-copy="input_type = fna">input_type</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>fna</code></td>
<td class="ox-p-desc">upstream get_input_location(): fna | gbk<br><span class="ox-param-usedby">used by <code>6</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy mibig_version = value" aria-label="Copy mibig_version = 3.1 to clipboard" data-copy="mibig_version = 3.1">mibig_version</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>3.1</code></td>
<td class="ox-p-desc">MIBiG JSON release used by get_mibig_table<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy ncbi_genera = value" aria-label="Copy ncbi_genera =  to clipboard" data-copy="ncbi_genera = ">ncbi_genera</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code></code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy project = value" aria-label="Copy project = genomes to clipboard" data-copy="project = genomes">project</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>genomes</code></td>
<td class="ox-p-desc">Project / input genomes (upstream: config.yaml <code>projects</code> + data/raw/fasta)<br><span class="ox-param-usedby">used by <code>29</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy project_source = value" aria-label="Copy project_source = custom to clipboard" data-copy="project_source = custom">project_source</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>custom</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy raw_dir = value" aria-label="Copy raw_dir = test/fixtures/raw to clipboard" data-copy="raw_dir = test/fixtures/raw">raw_dir</button></td>
<td class="ox-p-t"><code>string</code></td>
<td class="ox-p-d"><code>test/fixtures/raw</code></td>
<td class="ox-p-desc">directory containing fasta/&lt;genome_id&gt;.fna<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_amrfinderplus = value" aria-label="Copy run_amrfinderplus = false to clipboard" data-copy="run_amrfinderplus = false">run_amrfinderplus</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_arts = value" aria-label="Copy run_arts = false to clipboard" data-copy="run_arts = false">run_arts</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_automlst = value" aria-label="Copy run_automlst = false to clipboard" data-copy="run_automlst = false">run_automlst</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream pipelines.automlst-wrapper<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_bigscape = value" aria-label="Copy run_bigscape = false to clipboard" data-copy="run_bigscape = false">run_bigscape</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_bigslice = value" aria-label="Copy run_bigslice = false to clipboard" data-copy="run_bigslice = false">run_bigslice</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream pipelines.bigslice<br><span class="ox-param-usedby">used by <code>3</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_cblaster = value" aria-label="Copy run_cblaster = false to clipboard" data-copy="run_cblaster = false">run_cblaster</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_checkm = value" aria-label="Copy run_checkm = false to clipboard" data-copy="run_checkm = false">run_checkm</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_deeptfactor = value" aria-label="Copy run_deeptfactor = false to clipboard" data-copy="run_deeptfactor = false">run_deeptfactor</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream pipelines.deeptfactor<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_eggnog = value" aria-label="Copy run_eggnog = false to clipboard" data-copy="run_eggnog = false">run_eggnog</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_fastani = value" aria-label="Copy run_fastani = false to clipboard" data-copy="run_fastani = false">run_fastani</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_gecco = value" aria-label="Copy run_gecco = false to clipboard" data-copy="run_gecco = false">run_gecco</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_gtdbtk = value" aria-label="Copy run_gtdbtk = false to clipboard" data-copy="run_gtdbtk = false">run_gtdbtk</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_mash = value" aria-label="Copy run_mash = false to clipboard" data-copy="run_mash = false">run_mash</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_query_bigslice = value" aria-label="Copy run_query_bigslice = false to clipboard" data-copy="run_query_bigslice = false">run_query_bigslice</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">upstream pipelines.query-bigslice (needs the 18GB BiG-FAM bundle)<br><span class="ox-param-usedby">used by <code>4</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_roary = value" aria-label="Copy run_roary = false to clipboard" data-copy="run_roary = false">run_roary</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy run_seqfu = value" aria-label="Copy run_seqfu = false to clipboard" data-copy="run_seqfu = false">run_seqfu</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">see rules/branches.oxoflow; samples_list is the engine-injected sample ids<br><span class="ox-param-usedby">used by <code>2</code> rules</span></td>
</tr>
<tr>
<td class="ox-p-k"><button class="ox-p-copy" type="button" title="Copy write_dependency_versions = value" aria-label="Copy write_dependency_versions = false to clipboard" data-copy="write_dependency_versions = false">write_dependency_versions</button></td>
<td class="ox-p-t"><code>bool</code></td>
<td class="ox-p-d"><code>false</code></td>
<td class="ox-p-desc">—<br><span class="ox-param-usedby">used by <code>1</code> rules</span></td>
</tr>
</tbody>
</table>

Descriptions are the workflow's own `#` comments from its `[config]` section (and the `[config]` sections of its included modules), surfaced by `oxo-flow info` — no schema file to maintain.

## Workflow graph

<details class="ox-flow-view" open>
<summary>Overview — all modules</summary>
<div class="ox-dag-card" markdown="1">

<a href="/assets/dag/oxo-flow-bgcflow.svg?v=389f641bcb" target="_blank" rel="noopener" title="Open at native resolution"><img src="/assets/dag/oxo-flow-bgcflow.svg?v=389f641bcb" alt="oxo-flow-bgcflow pipeline overview" loading="lazy"></a>

<p class="ox-dag-caption">figure · oxo-flow-bgcflow — End-to-end biosynthetic gene cluster (BGC) analysis of user-provided bacterial genomes: prokka annotation, antiSMASH 7 secondary-metabolite mining with automated database setup, per-genome BGC counts and overview tables, GTDB taxonomy lookup, MIBiG reference table download, BigSCAPE-compatible comparison preparation (symlinks, taxonomy, dataset registry, visualization mapping), and conversion of all result tables into a parquet data warehouse — ready for downstream comparison and exploration.</p>

</div>
</details>

<p class="ox-dag-note">Read: stations are rules (or module groups); a line is a data dependency; stations without any line are <em>off-track</em> inputs/terminal exports with no dataflow edge; separate groups of lines are independent chains (e.g. a quantifier reading raw reads while the alignment chain runs aside — live: tcasia salmon_quant). The map shows the template DAG; <code>oxo-flow graph --expanded</code> adds one node per sample instance.</p>

The graph is derived at catalog-build time from `oxo-flow graph -f metro` through the adaptive render ladder (`scripts/metro_tiers.py`): each workflow gets the finest metro tier that nf-metro renders while staying readable at site width — rule-level stations for smaller workflows, module-stage or moduleoverview stations for dense ones. Colored transit lines group stations by analysis stage. Wildcard `{sample}` instances expand at run time when sample data is discovered (the runtime view is `oxo-flow graph --expanded`).

## Scope

The default-parameters main path of the source pipeline was ported rule-for-rule; alternate paths are documented as excluded.

**In scope**

- alleleome
- amrfinder_gather
- amrfinderplus
- annotate_bigfam_hits
- antismash
- antismash_colourmap
- antismash_db_setup
- antismash_db_setup_v6
- antismash_overview
- antismash_overview_gather
- antismash_summary
- antismash_v6
- arts
- automlst_wrapper
- automlst_wrapper_out
- bgc_count
- bigscape
- bigslice
- bigslice_prep
- cblaster_genome_db
- checkm
- clinker
- clinker_extract
- clinker_gene_functions
- copy_antismash
- copy_custom_fasta
- copy_custom_genbank
- copy_log_changes
- copy_mibig_table
- create_diamond_db
- csv_to_parquet
- deeptfactor
- deeptfactor_setup
- deeptfactor_summary
- deeptfactor_to_json
- downstream_bgc_prep
- eggnog
- extract_meta_prokka
- fastani
- fastani_convert
- fetch_bigslice_db
- fix_gtdb_taxonomy
- format_gbk
- gecco
- genbank_to_fna
- get_mibig_table
- get_project_metadata
- getphylo
- getphylo_prep
- gtdb_prep
- gtdbtk
- install_amrfinder
- install_automlst_wrapper
- install_bigslice
- install_checkm
- install_eggnog
- install_gtdbtk
- install_interproscan
- install_lsabgc_db
- interproscan
- lsabgc_autoanalyze
- lsabgc_prepare
- lsabgc_prepare_tax
- lsabgc_ready
- mash
- mash_convert
- minimap2
- mlst
- mmseq_all
- mmseqs2
- mmseqs2_annotate_cog
- mmseqs2_easy_cluster
- mmseqs2_extract
- mmseqs2_extract_cog
- ncbi_genome_download
- ppanggolin_BGC
- ppanggolin_bgc_prep
- ppanggolin_genome
- ppanggolin_genome_borders
- ppanggolin_genome_draw_spots
- ppanggolin_genome_draw_tile_plot
- ppanggolin_genome_draw_tile_plot_nocloud
- ppanggolin_genome_draw_ucurve
- ppanggolin_genome_families
- ppanggolin_genome_gene_pres_abs
- ppanggolin_genome_gexf
- ppanggolin_genome_modules
- ppanggolin_genome_partitions
- ppanggolin_genome_projection
- ppanggolin_genome_roary
- ppanggolin_genome_roary_borders
- ppanggolin_genome_roary_draw_spots
- ppanggolin_genome_roary_draw_tile_plot
- ppanggolin_genome_roary_draw_tile_plot_nocloud
- ppanggolin_genome_roary_draw_ucurve
- ppanggolin_genome_roary_families
- ppanggolin_genome_roary_gene_pres_abs
- ppanggolin_genome_roary_gexf
- ppanggolin_genome_roary_modules
- ppanggolin_genome_roary_partitions
- ppanggolin_genome_roary_projection
- ppanggolin_genome_roary_spot_modules
- ppanggolin_genome_roary_write_regions
- ppanggolin_genome_roary_write_spots
- ppanggolin_genome_roary_write_stats
- ppanggolin_genome_spot_modules
- ppanggolin_genome_write_regions
- ppanggolin_genome_write_spots
- ppanggolin_genome_write_stats
- prep_automlst_gbk
- prep_clinker
- prep_gbk_mmseqs2
- prepare_aa_interproscan
- prepare_aa_mmseqs2
- prepare_alleleome
- prepare_alleleome_fasta
- prokka
- prokka_gbk
- query_bigslice
- refseq_masher
- roary
- roary_out
- seqfu_combine
- seqfu_stats
- summarize_bigslice_query
- write_dependency_versions

**Excluded**

- Group-level upstream gaps (fidelity-table rows): arts_extract, arts_allhits_combine, arts_bgctable_combine, arts_coretable_combine, arts_final, arts_knownhits_combine, checkm_out, gtdbtk_fna_fail, evaluate_gtdbtk_input, install_bigscape, bigscape_no_mibig, bigscape_to_cytoscape, copy_bigscape_zip, copy_bigscape, roary_reassign_pangene_categories, eggnog_roary, eggnog_roary_result_copy, deeptfactor_roary, diamond_roary, cblaster_bgc_db, antismash_sideload_gecco, gecco_aggregate — ARTS extraction plus its 5 combine/final report rules, CheckM output, GTDB-Tk input evaluation, BiG-SCAPE no-MIBiG/cytoscape/copy variants, Roary cross-tool copies, cblaster MIBiG DB, and GECCO report rules; see README fidelity table.
- Prokka upstream rules with no ported counterpart: rnammer_setup, prokka_db_setup, copy_prokka_gbk — RNAmmer resource test, Prokka reference-DB setup, and processed-GenBank copy to data/processed; the port's metadata config still echoes upstream's processed-GenBank final-output declaration.
- GenBank conversion upstream rules with no ported counterpart: genbank_to_faa, extract_meta_genbank, genbank_to_gff, copy_converted_gbk, summarize_converted_gbk — only the custom-GBK copy and GBK-to-FNA conversion are ported.
- NCBI / PATRIC upstream rules with no ported counterpart: extract_ncbi_information, download_patric_tables, extract_patric_meta, patric_genome_download — NCBI extraction and PATRIC download/meta rules (the PATRIC endpoint is dead; verified 550/connection refused 2026-08-06).
- Report upstream rules with no ported counterpart: copy_readme, copy_template_notebook, copy_template_rnotebook, mkdocs_py_report, mkdocs_rpy_report — upstream report assembly/notebook copy; upstream reaches them through the separate workflow/Report Snakemake entrypoint (which includes rules/report.smk), not the main Snakefile; not ported (the advertised bgcflow build report CLI is an unimplemented stub).
- downstream_bgc_prep_selection (upstream workflow/rules/bgc_selection.smk, workflow/BGC peppy multi-project entrypoint) is NOT ported; the port's main-path single-project BGC prep rule is the equivalent (same helper scripts and datasets.tsv registry).
- Database subworkflow extras with no oxo-flow coverage: antismash_db_duckdb, antismash_json_extract, build_cdss_table, build_database, build_dna_sequences_table, build_regions_table, build_warehouse, get_dbt_template — not reachable from the main Snakefile entrypoint, none ported.
- Metabase server/DuckDB-driver upstream rules with no oxo-flow port: metabase_install, metabase_duckdb_plugin — separate workflow/Metabase entrypoint; no wrapper CLI. Upstream toolchain notes: Metabase v0.49.6 jar (363MB) + DuckDB driver 0.2.8 (66MB); server boots with upstream env vars (java 17, -Xms2g); register a real .duckdb database via engine=duckdb and details key database_file (not db). See docs/verification.md.

## Live-test profile

Published live bench evidence (2026-12-31, oxo-flow 0.38.1, exit 0) covers the default mini-fixture path with optional run_* gates off: 26 tasks succeeded across 126 rules, spanning Prokka annotation, antiSMASH and summary/overview, BGC counting, MIBiG table copy/lookup, CSV-to-Parquet and GTDB preparation, and downstream BGC preparation. A pre-staged local antiSMASH database is supplied through the operator profile (no antismash_db_setup task ran).

**Not exercised by the live run**

- optional run_* branches not enabled in this live run (e.g. seqfu, mash, fastani, roary, checkm, amrfinderplus, plus resource-gated branches gtdbtk, eggnog, gecco/cblaster/arts/bigscape, bigslice, automlst, deeptfactor, lsabgc, alleleome, ppanggolin, clinker/interproscan/mmseqs2/getphylo); README Verification notes record earlier optional-branch checks and offline stub tests, but they are not part of this live evidence
- metabase/warehouse chain (excluded from the main workflow; separate upstream entrypoints, toolchain verified separately)

Source: [workflow repository README](https://github.com/oxo-flow-community/oxo-flow-bgcflow/blob/9a9e8693d4d12934f8a0c7559acb6d8ea8877261/README.md).

## Fidelity

| Upstream rule | oxo-flow rule | Tool (version) | Notes |
|---|---|---|---|
| copy_custom_fasta | `copy_custom_fasta` | bash/coreutils | identical command |
| gtdb_prep | `gtdb_prep` | python 3.9.18, requests 2.31.0 | identical command + wget/API fallback |
| extract_meta_prokka | `extract_meta_prokka` | python 3.9.18, pandas 2.0.3 | identical command |
| prokka | `prokka` | prokka 1.14.6 | identical command; `--cpus {threads}` (4) |
| format_gbk | `format_gbk` | python 3.9.18, biopython 1.81 | identical command |
| antismash_db_setup | `antismash_db_setup` | antiSMASH 7.1.0 | v7 branch, identical command |
| antismash | `antismash` | antiSMASH 7.1.0 | v7 branch, identical command incl. reuse-result retry |
| copy_antismash | `copy_antismash` | bash/coreutils | symlink loop, identical |
| bgc_count | `bgc_count` | python 3.9.18, biopython 1.81 | identical command |
| antismash_overview | `antismash_overview` | python 3.9.18 | identical command |
| downstream_bgc_prep | `downstream_bgc_prep` | python 3.9.18, pandas 2.0.3 | identical command |
| antismash_overview_gather | `antismash_overview_gather` | python 3.9.18, pandas 2.0.3 | identical command |
| copy_log_changes | `copy_log_changes` | bash/coreutils | identical command |
| antismash_summary | `antismash_summary` | python 3.9.18, pandas 2.0.3 | identical command |
| fix_gtdb_taxonomy | `fix_gtdb_taxonomy` | python 3.9.18, pandas 2.0.3 | identical command |
| get_mibig_table | `get_mibig_table` | python 3.9.18, pandas 2.0.3 | identical command |
| copy_mibig_table | `copy_mibig_table` | bash/coreutils | identical command |
| csv_to_parquet | `csv_to_parquet` | python 3.9.18, pandas 2.0.3, pyarrow 14.0.2 | identical command |
| prokka_gbk | `prokka_gbk` | prokka 1.14.6 | `when = config.input_type == 'gbk'`; default copy_custom_fasta/prokka/format_gbk now gate on `'fna'` (upstream resolves the same producer overlap with input-function branching) |
| antismash (v6 branch) | `antismash_v6` | antiSMASH 6.x | `when = config.antismash_major == '6'`, envs/antismash6.yaml (upstream antismash_v6.yaml verbatim) |
| write_dependency_versions | `write_dependency_versions` | python 3.9.18, pyyaml 6.0.1 | `when = config.write_dependency_versions`; upstream get_dependencies.py ported as scripts/write_dependency_versions.py (metadata/dependency_versions.json, upstream output path) |
| seqfu_stats / seqfu_combine | `seqfu_stats` / `seqfu_combine` | seqfu 1.20.3 | `when = config.run_seqfu`; combine gathers via expand_inputs |
| mash / mash_convert | `mash` / `mash_convert` | mash 2.3 | `when = config.run_mash`; convert_triangular_matrix.py verbatim |
| fastani / fastani_convert | `fastani` / `fastani_convert` | fastani 1.33 | `when = config.run_fastani` |
| install_checkm / checkm / checkm_out | `install_checkm` / `checkm` | checkm-genome 1.2.2 | `when = config.run_checkm`; the 2015 CheckM DB download is the upstream install rule; checkm_out (report-table extraction via get_checkm_data.py) not ported |
| install_gtdbtk / gtdbtk / gtdbtk_fna_fail / evaluate_gtdbtk_input | `install_gtdbtk` / `gtdbtk` | gtdbtk 2.4.0 | `when = config.run_gtdbtk`; the release package download is multi-GB (upstream install rule); the gtdbtk_fna_fail rule + evaluate_gtdbtk_input branching (fna-fail reroute) not ported |
| prokka_db_setup / install_* rules | `install_checkm` / `install_gtdbtk` / `install_eggnog` | various | install rules for the off-by-default pipelines, same downloads as upstream |
| bigscape / bigscape_no_mibig / copy_bigscape_zip / bigscape_to_cytoscape / copy_bigscape | `bigscape` | bigscape (conda) | `when = config.run_bigscape`; needs the pfam + MIBiG databases in resources/ (upstream install_bigscape step); bigscape_no_mibig / copy_bigscape_zip / bigscape_to_cytoscape / copy_bigscape (report-view variants) not ported — documented in the rule header |
| bigslice / bigslice_prep | `bigslice` / `bigslice_prep` | bigslice (NBChub fork) | `when = config.run_bigslice`; models downloaded by install_bigslice (upstream env post-deploy equivalent); env pip-installs the NBChub fork @c0085de (original medema-group/bigslice discontinued) |
| fetch_bigslice_db / query_bigslice / summarize_bigslice_query / annotate_bigfam_hits | `fetch_bigslice_db` / `query_bigslice` / `summarize_bigslice_query` / `annotate_bigfam_hits` | bigslice + python | `when = config.run_query_bigslice`; fetch_bigslice_db downloads the BiG-FAM full-run-result bundle (~18GB, bioinformatics.nl — verified alive 2026-08) |
| automlst_wrapper / automlst_wrapper_out / prep_automlst_gbk / install_automlst_wrapper | `automlst_wrapper` / `automlst_wrapper_out` / `prep_automlst_gbk` / `install_automlst_wrapper` | automlst-simplified-wrapper 0.1.2 (python 2.7 env) | `when = config.run_automlst`; install downloads the release zip (not a git clone); scripts verbatim |
| arts + 6 arts_* rules | `arts` | arts env (upstream pins) | `when = config.run_arts`; needs the ARTS reference bundle in resources/arts; arts_extract + the 5 arts_*_combine/final report rules not ported (arts_extract_all.py is shipped but no rule consumes it) |
| roary / roary_out / roary_reassign_pangene_categories / eggnog_roary / eggnog_roary_result_copy / deeptfactor_roary / diamond_roary | `roary` / `roary_out` | roary 3.13.0 | `when = config.run_roary`; verbatim flags (-i 80 -g 80000 -e -n -r -v); the reassign / eggnog_roary / deeptfactor_roary / diamond_roary report rules not ported |
| install_eggnog / eggnog | `install_eggnog` / `eggnog` | eggnog-mapper 2.1.6 | `when = config.run_eggnog`; DB download + create_dbs.py as upstream |
| deeptfactor / deeptfactor_setup / deeptfactor_to_json / deeptfactor_summary | `deeptfactor` / `deeptfactor_setup` / `deeptfactor_to_json` / `deeptfactor_summary` | deeptfactor (bitbucket, ~23MB) | `when = config.run_deeptfactor`; setup git-clones the unpinned bitbucket repo (model bundle included — verified public 2026-08); env is upstream's python 3.6 + pytorch 1.10.2 pin |
| cblaster_genome_db / cblaster_bgc_db | `cblaster_genome_db` | cblaster 1.3.18 | `when = config.run_cblaster`; verbatim makedb over prokka GBKs; cblaster_bgc_db (MIBiG-BGC database build) not ported |
| gecco / antismash_sideload_gecco / gecco_aggregate | `gecco` | gecco 0.9.10 | `when = config.run_gecco`; verbatim gecco run --antismash-sideload; antismash_sideload_gecco + gecco_aggregate (report tables) not ported |
| amrfinderplus / amrfinder_gather | `amrfinderplus` / `amrfinder_gather` | ncbi-amrfinderplus | `when = config.run_amrfinderplus`; verbatim flags; gather_amrfinder.py verbatim |
| create_diamond_db | not ported | diamond | rules/diamond.smk (main Snakefile include): concatenates prokka `.faa` + `diamond makedb`; no ported rule |
| mlst | not ported | mlst | rules/mlst.smk (main Snakefile include): `mlst --csv` per genome; the port ships `automlst_wrapper` instead (different tool, gated) |
| refseq_masher | not ported | refseq-masher | rules/refseq_masher.smk (main Snakefile include): `refseq_masher matches --top-n-results 10` |
| get_project_metadata | not ported | peppy | rules/bgc_analytics.smk; the port only mentions it in a comment (`branches.oxoflow`) |
| metabase_install / metabase_duckdb_plugin / build_warehouse | not ported | metabase/duckdb | metabase.smk + build-database.smk are not in the main Snakefile; upstream reaches them via its own entrypoint `workflow/Metabase` / `workflow/Database` (`snakemake --snakefile workflow/<Name>`) — no oxo-flow port of those entrypoints. There is no wrapper CLI: `workflow/bgcflow/bgcflow/cli.py` is a console-script stub and the advertised `bgcflow build report` is unimplemented; the warehouse branch additionally needs a live Metabase server + credentials |
| ncbi_genome_download / extract_ncbi_information (+ patric meta rules) | `ncbi_genome_download` | ncbi-genome-download | `when = config.project_source == 'ncbi'`; deviation: bulk genus download via `--genera` (upstream fetches per-accession with `-A`); extract_ncbi_information / download_patric_tables / extract_patric_meta meta rules not ported |
| patric_genome_download + patric meta rules | not ported | patric | per-sample source=patric; download endpoint ftp.patricbrc.org is dead (PATRIC decommissioned 2023, merged into BV-BRC; verified 550/connection-refused 2026-08) |
| copy_custom_genbank / genbank_to_fna + genbank_to_faa / extract_meta_genbank / genbank_to_gff / copy_converted_gbk / summarize_converted_gbk | `copy_custom_genbank` / `genbank_to_fna` | python | gbk-input path (`input_type = 'gbk'`); genbank_to_fna reads the raw gbk directly (upstream uses input-function branching to avoid the producer overlap); the faa/gff/meta/summary extras not ported |
| report rules (copy_readme, copy_template_notebook, mkdocs_*_report) | not ported | jupyter/mkdocs | separate `bgcflow build report` command, not in the main Snakefile |

Known deviations: the upstream `mlst`, `refseq_masher`, and `diamond` modules
are unreachable in upstream's own default DAG (no pipeline gate or consumer
wires them in) and are therefore not ported; `diamond` survives only inside
the eggnog DB build (`create_dbs.py -m diamond`).

<details class="ox-evidence" markdown="1"><summary>Verification evidence</summary>

default-path + branch module (42 rules, gated off by default); default path + tier-1 (seqfu/mash/fastani/roary) + tier-2 (checkm/amrfinderplus) branches live-verified on bioinfo-wsx (engine 0.14.1)

</details>

## Links

- Repository: [oxo-flow-bgcflow](https://github.com/oxo-flow-community/oxo-flow-bgcflow)
- Upstream: [NBChub/bgcflow](https://github.com/NBChub/bgcflow) @ `v1.1.2`
- License: Apache-2.0 (this workflow) · MIT (upstream)

Created on 2026-08-15 — this entry may lag behind upstream releases. See the repository's NOTICE for full attribution.
