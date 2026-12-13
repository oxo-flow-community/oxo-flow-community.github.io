---
hide:
  - toc
description: >-
  The full oxo-flow catalog — every workflow with its rating rung, engine,
  domain, tool chips, and the exact run command. Filter by domain, origin,
  or engine; search names, tools, tags, descriptions.
---

# Pipeline catalog

Every workflow in the catalog. Ratings are an [evidence ladder](../about/curation.md):
**✔ live-tested** end-to-end on real data, **★ verified** (fidelity-checked,
passes `validate` + `dry-run` in the daily fleet), **◆ dry-run verified** (maintained like
★ but no full end-to-end run yet), **☆ community** (meets listing
requirements, maintained by its authors). Filter by domain, origin, or source
engine; search by name, tool, tag, or description.

<div class="ox-filter">
  <input type="search" id="ox-search" placeholder="search: rna, star, variant, bam…" aria-label="Search workflows">
</div>
<div class="ox-filter" id="ox-chips" role="group" aria-label="Workflow filters"></div>
<p class="ox-mono" id="ox-count" role="status"></p>
<div class="ox-fleet-summary" data-fleet-mode="summary"></div>
<div id="ox-all" class="ox-cards"><noscript><p class="ox-empty">The interactive catalog needs JavaScript. The machine-readable snapshot is at <a href="https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/fleet.json">status/fleet.json</a>; each entry links to its per-workflow JSON.</p></noscript></div>
<div id="ox-empty" class="ox-empty" hidden>
  no workflows match — clear a filter to widen the search
</div>
