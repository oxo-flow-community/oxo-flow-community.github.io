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

  function checksText(entry) {
    const checks = entry.checks || {};
    const parts = ["validate", "lint", "dry_run"].map((key) => {
      const state = (checks[key] || {}).state || "unknown";
      return `${key.replace("_", "-")} ${state}`;
    });
    return parts.join(" · ");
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
    return `${version} (latest ${latestState === "pass" ? "✔" : "✘"})`;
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
      const health = entry.health === "ok" ? "" : ` (${entry.health})`;
      return [
        `<tr class="${entry.health === "failing" ? "ox-status-bad" : ""}">`,
        `<th scope="row"><a href="/pipelines/${esc(entry.name)}/">${esc(entry.name)}</a></th>`,
        cell(`${rating.derived || rating.registry || "community"}${health}`),
        cell(checksText(entry)),
        cell(engineText(entry)),
        cell(upstreamText(entry)),
        cell(liveText(entry)),
        cell(entry.checked_at || "—"),
        "</tr>",
      ].join("");
    });
    mount.innerHTML =
      '<div class="ox-status-scroll"><table class="ox-status-table">' +
      "<thead><tr><th scope=\"col\">Workflow</th><th scope=\"col\">Rating</th>" +
      "<th scope=\"col\">Checks</th><th scope=\"col\">Engine</th>" +
      "<th scope=\"col\">Upstream</th><th scope=\"col\">Live evidence</th>" +
      "<th scope=\"col\">Checked</th></tr></thead><tbody>" +
      rows.join("") +
      "</tbody></table></div>";
    if (banner) {
      const generated = Date.parse(fleet.generated_at || "");
      const age = Date.now() - generated;
      if (!Number.isFinite(generated) || age > STALE_MS) {
        banner.textContent =
          `Fleet status is stale — last checked ${fleet.generated_at || "unknown"}.`;
        banner.classList.add("ox-status-stale");
      } else {
        banner.textContent = `Fleet checked ${fleet.generated_at}.`;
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
        banner.textContent = "Fleet status is unavailable.";
        banner.classList.add("ox-status-stale");
      }
    });

  if (benchMount) {
    fetch(BENCH_URL, { cache: "no-store" })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then(renderBench)
      .catch(() => {
        benchMount.textContent = "Bench status is unavailable.";
        benchMount.classList.add("ox-status-stale");
      });
  }
})();
