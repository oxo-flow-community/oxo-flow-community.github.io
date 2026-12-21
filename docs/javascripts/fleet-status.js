/* Decorate pipeline pages, catalog cards, and summaries with fleet evidence. */
(() => {
  "use strict";
  const FLEET_URL =
    "https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/status/fleet.json";
  const BENCH_URL =
    "https://raw.githubusercontent.com/oxo-flow-community/oxo-flow-community.github.io/bench/bench.json";
  const mounts = document.querySelectorAll(
    "[data-fleet-name], [data-fleet-mode='summary']");
  if (!mounts.length) return;

  const esc = (value) =>
    String(value == null ? "" : value).replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));

  const statusUrl = (name) =>
    "https://raw.githubusercontent.com/oxo-flow-community/" +
    `oxo-flow-community.github.io/status/status/${encodeURIComponent(name)}.json`;

  const health = (entry) => {
    const state = entry.health || "unknown";
    if (state === "ok") return { cls: "ok", label: "✔ passing" };
    if (state === "failing") return { cls: "bad", label: "✘ failing" };
    return { cls: "warn", label: "? unknown" };
  };

  const rating = (entry) => {
    const value = entry.rating || {};
    if (value.registry && value.derived && value.registry !== value.derived) {
      return `${value.derived} (registry ${value.registry})`;
    }
    return value.derived || value.registry || "community";
  };

  const live = (entry) => {
    const value = entry.live || {};
    const date = (value.evidence || {}).date || "";
    if (value.state === "valid") return `live evidence ${date}`.trim();
    if (value.state === "stale") return `live evidence stale ${date}`.trim();
    if (value.state === "legacy") return `live evidence legacy ${date}`.trim();
    return "live evidence —";
  };

  const upstream = (entry) => {
    const value = entry.upstream || {};
    if (value.state === "behind" && value.latest_tag) {
      return `upstream ${value.latest_tag} ↑`;
    }
    return `upstream ${value.state || "untracked"}`;
  };

  const checked = (entry) => String(entry.checked_at || "").slice(0, 10);

  const TIER = {
    "live-verified": ["✔ Live-tested", "ox-badge--live"],
    "verified": ["★ Verified", "ox-badge--star"],
    "dry-run-verified": ["◆ Dry-run verified", "ox-badge--dry"],
    "community": ["☆ Community", ""],
  };

  function paintRating(el, entry) {
    const rating = entry.rating || {};
    const tier = rating.derived || rating.registry || "community";
    const failing = entry.health === "failing";
    const coverage = el.getAttribute("data-rating-coverage") || "";
    el.classList.remove("ox-rating-pending");
    const [label, cls] = TIER[tier] || TIER.community;
    el.textContent = failing
      ? "✘ Failing"
      : label + (coverage ? ` · ${coverage}` : "");
    if (el.getAttribute("data-rating-style") === "text") {
      el.closest(".v")?.classList.toggle(
        "live", !failing && tier === "live-verified");
    } else {
      el.className = "ox-badge " + (failing ? "ox-badge--bad" : cls);
    }
    el.title = `checks: ${health(entry).label}; rating: ${tier}; ` +
      `registry: ${rating.registry || "—"}; ` +
      `${live(entry)}; ${upstream(entry)}`;
    const card = el.closest(".ox-card");
    if (card) {
      card.classList.toggle(
        "live-card", !failing && tier === "live-verified");
    }
  }

  function paintRatings(root) {
    (root || document).querySelectorAll("[data-rating-badge]").forEach((el) => {
      const entry = byName.get(el.getAttribute("data-rating-badge"));
      if (entry) paintRating(el, entry);
    });
  }

  function paintStats() {
    const stat = document.getElementById("ox-stat-live");
    if (!stat || !fleetData) return;
    const entries = [...byName.values()];
    const live = entries.filter((entry) => {
      const rating = entry.rating || {};
      return (rating.derived || rating.registry) === "live-verified"
        && entry.health === "ok";
    }).length;
    stat.textContent = `${live}/${entries.length}`;
    const label = document.getElementById("ox-stat-live-label");
    if (label) label.textContent = "live-tested rating";
    stat.title = `surface-bound live evidence; registry: ` +
      `${stat.dataset.registryLive || "?"}/${entries.length}; ` +
      "bench verdicts are separate";
  }

  let benchRequested = false;
  function paintBenchStat() {
    const el = document.getElementById("ox-stat-bench");
    if (!el || benchRequested) return;
    benchRequested = true;
    fetch(BENCH_URL, { cache: "no-store" })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then((bench) => {
        const tests = bench.tests || {};
        const values = Object.values(tests);
        const pass = values.filter(
          (test) => test && test.verdict === "pass").length;
        const running = values.filter(
          (test) => test && test.verdict === "running").length;
        el.innerHTML = `Bench test runs: <strong>${pass}/${values.length}</strong>` +
          ` pass${running ? ` (${running} running)` : ""}` +
          ' — operational verdicts, not the live-tested rating. ' +
          '<a href="/status/">Status</a>';
        el.hidden = false;
      })
      .catch(() => {});
  }

  function badge(entry) {
    const state = health(entry);
    const title = [
      `fleet: ${state.label}`,
      `rating: ${rating(entry)}`,
      live(entry),
      upstream(entry),
      `checked ${checked(entry)}`,
    ].join(" · ");
    const text = state.label;
    return `<a class="ox-fleet-badge ox-fleet-badge--${state.cls}" ` +
      `href="/status/" title="${esc(title)}" aria-label="${esc(title)}">` +
      `${text}</a>`;
  }

  function full(entry) {
    return [
      '<span class="ox-fleet-label">Checks</span>',
      badge(entry),
      '<span class="ox-fleet-sep">·</span>',
      `<span>${esc(rating(entry))}</span>`,
      '<span class="ox-fleet-sep">·</span>',
      `<span>${esc(live(entry))}</span>`,
      '<span class="ox-fleet-sep">·</span>',
      `<span>${esc(upstream(entry))}</span>`,
      '<span class="ox-fleet-sep">·</span>',
      `<a href="${statusUrl(entry.name)}">checked ${esc(checked(entry))}</a>`,
    ].join(" ");
  }

  function summary(fleet) {
    const entries = fleet.entries || [];
    const count = (state) => entries.filter((e) => e.health === state).length;
    const ok = count("ok");
    const bad = count("failing");
    const unknown = count("unknown");
    const date = String(fleet.generated_at || "").slice(0, 10);
    const total = entries.length;
    const parts = [
      '<span class="ox-fleet-label">Catalog checks</span>',
      `<span class="ox-fleet-badge ox-fleet-badge--ok" ` +
        `title="daily validate, lint, dry-run and repository CI">` +
        `✔ ${ok}/${total} passing</span>`,
    ];
    if (bad) {
      parts.push(`<span class="ox-fleet-badge ox-fleet-badge--bad">✘ ${bad} failing</span>`);
    }
    if (unknown) {
      parts.push(`<span class="ox-fleet-badge ox-fleet-badge--warn">? ${unknown} unknown</span>`);
    }
    parts.push(`<a href="/status/">last checked ${esc(date)}</a>`);
    return parts.join(" ");
  }

  let fleetData = null;
  const byName = new Map();

  function decorate(node) {
    if (!fleetData || node.dataset.fleetReady === "1") return;
    const mode = node.getAttribute("data-fleet-mode") || "full";
    if (mode === "summary") {
      node.innerHTML = summary(fleetData);
      node.dataset.fleetReady = "1";
      return;
    }
    const entry = byName.get(node.getAttribute("data-fleet-name"));
    if (!entry) {
      node.hidden = true;
      return;
    }
    node.innerHTML = mode === "compact" ? badge(entry) : full(entry);
    node.dataset.fleetReady = "1";
  }

  function decorateAll() {
    document.querySelectorAll(
      "[data-fleet-name], [data-fleet-mode='summary']").forEach(decorate);
    paintRatings(document);
    paintStats();
    paintBenchStat();
  }

  fetch(FLEET_URL, { cache: "no-store" })
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then((fleet) => {
      fleetData = fleet;
      (fleet.entries || []).forEach((entry) => byName.set(entry.name, entry));
      decorateAll();
      // Catalog cards and home cards are rendered after this script runs.
      const observer = new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
          mutation.addedNodes.forEach((node) => {
            if (node.nodeType !== Node.ELEMENT_NODE) return;
            if (node.matches(
              "[data-fleet-name], [data-fleet-mode='summary']")) {
              decorate(node);
            }
            node.querySelectorAll?.(
              "[data-fleet-name], [data-fleet-mode='summary']").forEach(decorate);
            paintRatings(node);
            paintStats();
            paintBenchStat();
          });
        });
      });
      observer.observe(document.body, { childList: true, subtree: true });
    })
    .catch(() => {
      document.querySelectorAll("[data-fleet-name]").forEach((node) => {
        node.hidden = true;
      });
    });
})();
