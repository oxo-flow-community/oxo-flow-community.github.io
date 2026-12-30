/* Fleet status renderer. Vanilla JS; only runs on pages with the #ox-fleet mount. */
(() => {
  "use strict";
  const FLEET_URL =
    "https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/fleet.json";
  const BENCH_URL =
    "https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/bench/bench.json";
  const STALE_MS = 26 * 60 * 60 * 1000;
  const BENCH_STALE_MS = 15 * 60 * 1000;
  const mount = document.getElementById("ox-fleet");
  if (!mount) return;
  const banner = document.getElementById("ox-status-banner");
  const benchMount = document.getElementById("ox-bench");

  const esc = (value) =>
    String(value == null ? "" : value).replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));

  const cell = (value) => `<td>${esc(value)}</td>`;
  const CHECK_SYMBOL = { pass: "✔", fail: "✘", pending: "…", unknown: "?" };
  const sym = (state) => CHECK_SYMBOL[state] || "?";

  function checksText(entry) {
    const checks = entry.checks || {};
    return [
      `V${sym((checks.validate || {}).state)}`,
      `L${sym((checks.lint || {}).state)}`,
      `D${sym((checks.dry_run || {}).state)}`,
      `CI${sym((checks.repo_ci || {}).state)}`,
    ].join(" ");
  }

  function checksTitle(entry) {
    const checks = entry.checks || {};
    return ["validate", "lint", "dry_run"].map((key) => {
      const state = (checks[key] || {}).state || "unknown";
      return `${key.replace("_", "-")} ${state}`;
    }).concat(`ci ${(checks.repo_ci || {}).state || "unknown"}`).join(" · ");
  }

  function ratingText(entry) {
    const rating = entry.rating || {};
    const derived = rating.derived || rating.registry || "community";
    if (rating.registry && rating.registry !== derived) {
      return `${derived} (registry ${rating.registry})`;
    }
    return derived;
  }

  function statusUrl(name) {
    return "https://raw.githubusercontent.com/oxo-flow-community/" +
      `oxo-flow-community.github.io/status/status/${encodeURIComponent(name)}.json`;
  }

  function upstreamText(entry) {
    const upstream = entry.upstream || {};
    if (upstream.state === "behind" && upstream.latest_tag) {
      return `behind · ${upstream.latest_tag}`;
    }
    return upstream.state || "untracked";
  }

  function engineText(entry) {
    const version = (entry.engine || {}).version || "—";
    const latestState = (entry.engine_compat || {}).latest_state;
    if (!latestState) return version;
    const glyph = latestState === "pass" ? "✔"
      : latestState === "fail" ? "✘" : "?";
    return `${version} (latest ${glyph})`;
  }

  function liveText(entry) {
    const live = entry.live || {};
    const date = (live.evidence || {}).date || "";
    if (live.state === "valid") return date || "valid";
    if (live.state === "stale") return `stale ${date}`.trim();
    if (live.state === "legacy") return `legacy ${date}`.trim();
    return "—";
  }

  function render(fleet) {
    const entries = fleet.entries || [];
    const rows = entries.map((entry) => {
      const rating = entry.rating || {};
      const state = entry.health || "unknown";
      const healthClass = state === "ok" ? "ok"
        : state === "failing" ? "bad" : "warn";
      const reason = rating.reason || "";
      const checked = (entry.checked_at || "—").slice(0, 10);
      return [
        `<tr class="${state === "failing" ? "ox-status-bad" : ""}">`,
        `<th scope="row"><a href="/pipelines/${esc(entry.name)}/" ` +
          `title="${esc(entry.name)}">${esc(entry.name)}</a></th>`,
        `<td title="${esc(reason)}">` +
          `<span class="ox-status-health ox-status-health--${healthClass}">${esc(state)}</span>` +
          `${esc(ratingText(entry))}` +
          `<span class="ox-status-sub">live: ${esc(liveText(entry))}</span></td>`,
        `<td title="${esc(checksTitle(entry))}">${esc(checksText(entry))}</td>`,
        `<td>${esc(engineText(entry))}` +
          `<span class="ox-status-sub">upstream: ${esc(upstreamText(entry))}</span></td>`,
        `<td><a href="${statusUrl(entry.name)}">${esc(checked)}</a></td>`,
        "</tr>",
      ].join("");
    });
    mount.innerHTML =
      '<div class="ox-status-scroll" tabindex="0" role="region" ' +
      'aria-label="Catalog status table"><table class="ox-status-table">' +
      "<thead><tr><th scope=\"col\">Workflow</th>" +
      "<th scope=\"col\">Rating / live evidence</th><th scope=\"col\">Checks</th>" +
      "<th scope=\"col\">Engine / upstream</th><th scope=\"col\">Checked</th>" +
      "</tr></thead><tbody>" +
      rows.join("") +
      "</tbody></table></div>";
    const hint = document.querySelector(".ox-status-hint");
    const scroll = mount.querySelector(".ox-status-scroll");
    if (hint && scroll) {
      const updateHint = () => {
        hint.hidden = scroll.scrollWidth <= scroll.clientWidth + 1;
      };
      updateHint();
      window.addEventListener("resize", updateHint);
    }
    if (banner) {
      const count = (state) => entries.filter((e) => e.health === state).length;
      const summary = `${count("ok")}/${entries.length} passing · ` +
        `${count("failing")} failing · ${count("unknown")} unknown`;
      const generated = Date.parse(fleet.generated_at || "");
      const age = Date.now() - generated;
      if (!Number.isFinite(generated) || age > STALE_MS) {
        banner.textContent =
          `Catalog status is stale — last checked ${fleet.generated_at || "unknown"} ` +
          `(${summary}).`;
        banner.classList.add("ox-status-stale");
      } else {
        banner.textContent =
          `Catalog checks · last checked ${fleet.generated_at} · ${summary}.`;
        banner.classList.remove("ox-status-stale");
      }
    }
  }

  function renderBench(bench) {
    if (!benchMount) return;
    const heartbeat = Date.parse(bench.heartbeat_at || "");
    const age = Date.now() - heartbeat;
    const online = Number.isFinite(heartbeat) && age <= BENCH_STALE_MS;
    const lanes = (bench.lanes || []).map(
      (lane) => `${esc(lane.repo)}${lane.rule ? ` · ${esc(lane.rule)}` : ""}`);
    benchMount.innerHTML =
      `<strong>Bench ${online ? "online" : "offline"}</strong>` +
      ` · heartbeat ${esc(bench.heartbeat_at || "unknown")}` +
      ` · running ${lanes.length ? lanes.join(", ") : "—"}` +
      ` · queue ${(bench.queue || []).length}` +
      ` · disk ${esc(bench.disk_free_gb)} GB free`;
    benchMount.classList.toggle("ox-status-stale", !online);
    renderTests(bench);
  }

  /* Live-test table: one row per catalog repo, from the heartbeat's tests
     section (published every 5 min on the bench branch). */
  const TEST_ORDER = { fail: 0, running: 1, parked: 2, never_run: 3, pass: 4 };
  const TEST_BADGE = {
    pass: "ox-status-health--ok",
    fail: "ox-status-health--bad",
    running: "ox-status-health--warn",
    parked: "ox-status-health--warn",
    never_run: "ox-status-health--warn",
  };
  const TEST_GLYPH = {
    pass: "✔", fail: "✘", running: "↻", parked: "⏸", never_run: "…",
  };

  function skippedCell(t) {
    const count = t.skipped;
    const inputs = Array.isArray(t.skipped_inputs) ? t.skipped_inputs : [];
    const total = Number.isFinite(Number(t.skipped_entries))
      ? Number(t.skipped_entries) : inputs.length;
    let text = "—";
    if (typeof count === "number" || /^\d+$/.test(String(count ?? ""))) {
      text = String(count);
    }
    let title = "";
    if (inputs.length) {
      title = inputs.join("\n");
      if (total > inputs.length) title += `\n(+${total - inputs.length} more)`;
    }
    return `<td title="${esc(title)}">${esc(text)}</td>`;
  }

  function renderTests(bench) {
    const testsMount = document.getElementById("ox-bench-tests");
    if (!testsMount) return;
    const tests = bench.tests || {};
    const names = Object.keys(tests).sort((a, b) => {
      const va = (tests[a] || {}).verdict || "never_run";
      const vb = (tests[b] || {}).verdict || "never_run";
      return ((TEST_ORDER[va] ?? 9) - (TEST_ORDER[vb] ?? 9)) ||
        a.localeCompare(b);
    });
    const rows = names.map((repo) => {
      const t = tests[repo] || {};
      const verdict = t.verdict || "never_run";
      const badge = TEST_BADGE[verdict] || "ox-status-health--warn";
      const cause = t.root_cause || "";
      const rule = t.failed_rule || "";
      const at = (t.at || "").slice(0, 19);
      return [
        `<tr class="${verdict === "fail" ? "ox-status-bad" : ""}">`,
        `<th scope="row"><a href="/pipelines/${esc(repo)}/">${esc(repo)}</a></th>`,
        `<td><span class="ox-status-health ${badge}">` +
          `${esc(TEST_GLYPH[verdict] || "?")} ${esc(verdict)}</span></td>`,
        `<td>${esc(t.exit != null ? `exit ${esc(t.exit)}` : "—")}</td>`,
        skippedCell(t),
        `<td>${esc(at || "—")}</td>`,
        `<td title="${esc(rule)}">${esc(rule || "—")}</td>`,
        `<td title="${esc(cause)}">${esc(cause || "—")}</td>`,
        "</tr>",
      ].join("");
    });
    const count = (v) => names.filter(
      (r) => (tests[r] || {}).verdict === v).length;
    const skippedTotal = names.reduce((sum, repo) => {
      const value = Number((tests[repo] || {}).skipped);
      return sum + (Number.isFinite(value) && value > 0 ? value : 0);
    }, 0);
    testsMount.innerHTML =
      '<div class="ox-status-scroll" tabindex="0" role="region" ' +
      'aria-label="Bench test results table"><table class="ox-status-table">' +
      "<thead><tr><th scope=\"col\">Workflow</th>" +
      '<th scope="col">Verdict</th><th scope="col">Exit</th>' +
      '<th scope="col">Skipped</th><th scope="col">Last run</th>' +
      '<th scope="col">Failing rule</th>' +
      "<th scope=\"col\">Root cause</th></tr></thead><tbody>" +
      rows.join("") +
      "</tbody></table></div>" +
      `<p class="ox-status-hint">` +
      `${count("pass")} pass · ${count("fail")} fail · ` +
      `${count("running")} running · ` +
      `${count("parked")} parked · ${count("never_run")} never run` +
      `${skippedTotal ? ` · ${skippedTotal} skipped` : ""} · ` +
      `published ${(bench.heartbeat_at || "unknown")} (every 5 min)</p>`;
  }

  fetch(FLEET_URL, { cache: "no-store" })
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then(render)
    .catch(() => {
      mount.innerHTML =
        '<p class="ox-empty">Status is unavailable right now — see the raw status branch.</p>';
      if (banner) {
        banner.textContent = "Catalog status is unavailable.";
        banner.classList.add("ox-status-stale");
      }
    });

  if (benchMount) {
    fetch(BENCH_URL, { cache: "no-store" })
      .then((response) => {
        // No bench branch yet is a normal state, not an error: hide the panel.
        if (response.status === 404) return null;
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then((bench) => {
        if (!bench) {
          benchMount.hidden = true;
          return;
        }
        renderBench(bench);
      })
      .catch(() => {
        benchMount.textContent = "Bench status is unavailable.";
        benchMount.classList.add("ox-status-stale");
      });
  }
})();
