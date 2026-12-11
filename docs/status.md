---
title: Status
description: >-
  Live fleet status for the oxo-flow catalog: engine validation, upstream drift,
  live-test evidence age, and bench heartbeat.
hide:
  - toc
---

# Fleet status

Every catalog workflow is re-checked daily against the released engine. This page
fetches the latest machine-readable snapshot from the `status` branch; a badge only
claims what its evidence supports.

Legend: **health** is the overall state of the daily checks. **Rating** is the
fleet-derived evidence tier (the catalog's registry value is shown in parentheses
when it differs). **Live** is the age of the bench evidence; **upstream** is the
latest upstream-tag drift.

**V/L/D** = validate / lint / dry-run, **CI** = the repository's own CI;
**✔** pass, **✘** fail, **?** unknown, **…** pending. Hover a cell for the full
state; the checked date links to the per-entry JSON.

<div id="ox-status-banner" class="ox-status-banner" role="status" aria-live="polite"></div>
<p class="ox-status-hint" hidden>Swipe the table sideways →</p>
<div id="ox-fleet" aria-live="polite">
  <p class="ox-empty">Loading fleet status…</p>
</div>
<div id="ox-bench" class="ox-bench-panel" aria-live="polite"></div>

<noscript>
  <p class="ox-empty">
    The live table needs JavaScript. The raw snapshot is at
    <a href="https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/fleet.json">status/fleet.json</a>.
  </p>
</noscript>

Freshness is part of the claim: the banner turns red when the last fleet run is older
than 26 hours. Live-test evidence carries the date of the run that produced it; a
material workflow change invalidates it until the bench re-runs.
