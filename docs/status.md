---
title: Catalog status
description: >-
  Live fleet status for the oxo-flow catalog: engine validation, upstream drift,
  live-test evidence age, and bench heartbeat.
hide:
  - toc
---

# Catalog status

Every catalog workflow is re-checked daily against the released engine. This page
fetches the latest machine-readable snapshot from the `status` branch; a badge only
claims what its evidence supports.

Legend: **health** is the overall state of the daily checks. **Rating** is the
fleet-derived evidence tier (the catalog's registry value is shown in parentheses
when it differs). **Live** is the state and date of the surface-bound live
evidence in the fleet store (the site repository's `evidence` branch) — not the bench verdict; **upstream**
is the latest upstream-tag drift.

**V/L/D** = validate / lint / dry-run, **CI** = the repository's own CI;
**✔** pass, **✘** fail, **?** unknown, **…** pending. Hover a cell for the full
state; the checked date links to the per-entry JSON.

<div id="ox-status-banner" class="ox-status-banner" role="status" aria-live="polite"></div>
<p class="ox-status-hint" hidden>Swipe the table sideways →</p>
<div id="ox-fleet" aria-live="polite">
  <p class="ox-empty">Loading catalog status…</p>
</div>
<div id="ox-bench" class="ox-bench-panel" aria-live="polite"></div>

## Bench test runs

Every catalog workflow is periodically executed end-to-end on the bench
server; the verdict is published with each heartbeat (every 5 minutes) and
rendered here. These are **operational** run results. A pass becomes the
✔ **live-tested** rating only when surface-bound evidence is published to the
fleet store (the site repository's `evidence` branch) and accepted for the
current surface — so
this pass count and the rating count can differ. What a live-tested rating
covered — fixture/profile overrides and branches the live run did not exercise
— is recorded in each pipeline entry's **Live-test profile** on its catalog
page. `fail` rows carry the failing
rule and the engine's own root cause — the same signal the triage loop
consumes; `running` marks an in-flight lane without a verdict yet. `Skipped`
counts engine-skipped entries from the run's `Cluster:` summary (hover for the
skipped inputs); gated-off inputs appear as skipped, which does not by itself
fail a run — a run can still `pass` — while each pipeline's **Live-test
profile** documents the branches the live run exercises. Raw snapshot:
<a href="https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/bench/bench.json">bench/bench.json</a>.

<div id="ox-bench-tests" aria-live="polite">
  <p class="ox-empty">Loading bench test runs…</p>
</div>

<noscript>
  <p class="ox-empty">
    The catalog status table needs JavaScript. The raw snapshot is at
    <a href="https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/fleet.json">status/fleet.json</a>;
    bench test runs are at
    <a href="https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/bench/bench.json">bench/bench.json</a>.
  </p>
</noscript>

Freshness is part of the claim: the banner turns red when the last fleet run is older
than 26 hours. Live-test evidence carries the date of the run that produced it; a
material workflow change invalidates it until the bench re-runs.
