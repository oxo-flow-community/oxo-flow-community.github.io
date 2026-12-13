/* Site-wide chrome: the primary top navigation and a remembered sidebar toggle. */
(() => {
  "use strict";

  const NAV = [
    { label: "Home", href: "/" },
    { label: "Contributing", href: "/about/contributing/" },
    { label: "Catalog", href: "/pipelines/" },
    {
      label: "Guides",
      items: [
        { label: "Curation & ratings", href: "/about/curation/" },
        { label: "Selection", href: "/about/selection/" },
        { label: "Porting guide (historical)", href: "/about/porting/" },
        { label: "Workflow repo spec", href: "/about/workflow-repo-spec/" },
        { label: "Live testing", href: "/about/live-testing/" },
      ],
    },
    {
      label: "Project",
      items: [
        { label: "Fleet status", href: "/status/" },
        { label: "Architecture", href: "/about/architecture/" },
        { label: "Operations", href: "/about/operations/" },
        { label: "Bench fleet", href: "/about/bench-fleet/" },
        { label: "Audits", href: "/about/audits/" },
        {
          label: "Report an issue",
          href: "https://github.com/oxo-flow-community/oxo-flow-community.github.io/issues/new",
          external: true,
        },
      ],
    },
  ];

  const path = location.pathname.replace(/\/+$/, "") || "/";
  const isActive = (href) => {
    const normalized = href.replace(/\/+$/, "") || "/";
    if (normalized === "/") return path === "/";
    return path === normalized || path.startsWith(normalized + "/");
  };

  const header = document.querySelector(".md-header__inner");

  function buildTopNav() {
    const nav = document.createElement("nav");
    nav.className = "ox-topnav";
    nav.setAttribute("aria-label", "Primary");
    const list = document.createElement("ul");
    list.className = "ox-topnav-list";

    const closeItem = (item) => {
      item.classList.remove("is-open");
      delete item.dataset.pinned;
      const trigger = item.querySelector(".ox-topnav-trigger");
      const menu = item.querySelector(".ox-topnav-menu");
      if (trigger) trigger.setAttribute("aria-expanded", "false");
      if (menu) menu.hidden = true;
    };

    const openItem = (item) => {
      list.querySelectorAll(".ox-topnav-item.is-open").forEach((other) => {
        if (other !== item) closeItem(other);
      });
      item.classList.add("is-open");
      const trigger = item.querySelector(".ox-topnav-trigger");
      const menu = item.querySelector(".ox-topnav-menu");
      if (trigger) trigger.setAttribute("aria-expanded", "true");
      if (menu) menu.hidden = false;
    };

    NAV.forEach((entry, index) => {
      const item = document.createElement("li");
      item.className = "ox-topnav-item";
      if (entry.items) {
        const trigger = document.createElement("button");
        trigger.type = "button";
        trigger.className = "ox-topnav-link ox-topnav-trigger";
        trigger.setAttribute("aria-expanded", "false");
        trigger.setAttribute("aria-haspopup", "true");
        trigger.setAttribute("aria-controls", `ox-topnav-menu-${index}`);
        trigger.innerHTML = `${entry.label}<span class="ox-caret" aria-hidden="true">▾</span>`;
        if (entry.items.some((child) => isActive(child.href))) {
          trigger.classList.add("is-active");
        }
        const menu = document.createElement("ul");
        menu.className = "ox-topnav-menu";
        menu.id = `ox-topnav-menu-${index}`;
        menu.hidden = true;
        entry.items.forEach((child) => {
          const childItem = document.createElement("li");
          const link = document.createElement("a");
          link.href = child.href;
          link.textContent = child.label;
          if (child.external) {
            link.target = "_blank";
            link.rel = "noopener";
          } else if (isActive(child.href)) {
            link.setAttribute("aria-current", "page");
          }
          childItem.appendChild(link);
          menu.appendChild(childItem);
        });
        item.append(trigger, menu);

        let closeTimer = null;
        item.addEventListener("mouseenter", () => {
          window.clearTimeout(closeTimer);
          openItem(item);
        });
        item.addEventListener("mouseleave", () => {
          if (item.dataset.pinned === "1") return;
          closeTimer = window.setTimeout(() => closeItem(item), 140);
        });
        trigger.addEventListener("click", () => {
          if (item.classList.contains("is-open") && item.dataset.pinned === "1") {
            closeItem(item);
          } else {
            openItem(item);
            item.dataset.pinned = "1";
          }
        });
        item.addEventListener("keydown", (event) => {
          if (event.key === "Escape") {
            closeItem(item);
            trigger.focus();
          }
        });
        item.addEventListener("focusout", () => {
          window.setTimeout(() => {
            if (!item.contains(document.activeElement)) closeItem(item);
          }, 0);
        });
      } else {
        const link = document.createElement("a");
        link.className = "ox-topnav-link";
        link.href = entry.href;
        link.textContent = entry.label;
        if (isActive(entry.href)) {
          link.setAttribute("aria-current", "page");
          link.classList.add("is-active");
        }
        item.appendChild(link);
      }
      list.appendChild(item);
    });

    document.addEventListener("click", (event) => {
      if (!nav.contains(event.target)) {
        list.querySelectorAll(".ox-topnav-item.is-open").forEach(closeItem);
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        list.querySelectorAll(".ox-topnav-item.is-open").forEach(closeItem);
      }
    });

    nav.appendChild(list);
    return nav;
  }

  if (header) {
    const existing = header.querySelector(".md-header__title");
    if (existing) {
      header.insertBefore(buildTopNav(), header.querySelector(".md-header__option"));
    }
    const source = header.querySelector(".md-header__source a");
    if (source) source.setAttribute("aria-label", "GitHub repository");
  }

  function setupDescription() {
    const desc = document.querySelector(".ox-detail-cols .ox-desc");
    const toggle = document.querySelector(".ox-desc-toggle");
    if (!desc || !toggle) return;
    let expanded = false;

    const overflows = () => {
      desc.classList.add("is-clamped");
      const result = desc.scrollHeight > desc.clientHeight + 4;
      if (!result) desc.classList.remove("is-clamped");
      return result;
    };

    if (!overflows()) {
      toggle.hidden = true;
      return;
    }
    toggle.hidden = false;
    toggle.addEventListener("click", () => {
      expanded = !expanded;
      desc.classList.toggle("is-clamped", !expanded);
      toggle.textContent = expanded ? "Show less" : "Read full description";
      toggle.setAttribute("aria-expanded", String(expanded));
    });
    window.addEventListener("resize", () => {
      if (!expanded && !overflows()) {
        desc.classList.remove("is-clamped");
        toggle.hidden = true;
      } else if (!expanded) {
        toggle.hidden = false;
      }
    });
  }

  function setupDrawer() {
    const drawer = document.getElementById("__drawer");
    const label = document.querySelector(
      '.md-header label[for="__drawer"], label.md-header__button[for="__drawer"]');
    const sidebar = document.querySelector(".md-sidebar--primary");
    if (!drawer || !label || !sidebar) return;

    label.setAttribute("role", "button");
    label.setAttribute("tabindex", "0");
    if (!sidebar.id) sidebar.id = "ox-primary-nav";
    label.setAttribute("aria-controls", sidebar.id);

    const firstVisible = (selector) =>
      [...sidebar.querySelectorAll(selector)]
        .find((candidate) => candidate.offsetParent !== null);

    const focusFirstLink = (attempt = 0) => {
      if (!drawer.checked) return;
      // The active page's primary anchor is hidden (its label toggles the
      // section); focus the first visible top-level link, then any link.
      const link =
        firstVisible(".md-nav--primary > .md-nav__list > li > a.md-nav__link")
        || firstVisible("a.md-nav__link");
      if (link) {
        link.focus();
        return;
      }
      if (attempt < 6) {
        window.setTimeout(() => focusFirstLink(attempt + 1), 100);
      }
    };

    const sync = (open, focusFirst) => {
      label.setAttribute("aria-expanded", String(open));
      label.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
      if (open) {
        sidebar.removeAttribute("inert");
        if (focusFirst) {
          window.setTimeout(focusFirstLink, 150);
        }
      } else {
        if (sidebar.contains(document.activeElement)) label.focus();
        sidebar.setAttribute("inert", "");
      }
    };
    sync(drawer.checked, false);
    drawer.addEventListener("change", () => sync(drawer.checked, drawer.checked));
    label.addEventListener("keydown", (event) => {
      // Enter is handled natively by the label (a synthesized click on the
      // checkbox). Space is not, so toggle it once here; handling Enter too
      // toggled twice — the manual toggle plus the native click.
      if (event.key === " " && !event.repeat) {
        event.preventDefault();
        drawer.click();
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && drawer.checked) {
        drawer.checked = false;
        drawer.dispatchEvent(new Event("change", { bubbles: true }));
        sync(false, false);
        label.focus();
      }
    });
  }

  function setupMoreToggles() {
    document.addEventListener("click", (event) => {
      const toggle = event.target.closest(".ox-more-toggle");
      if (!toggle) return;
      const scope = toggle.closest(".ox-page-badges, .chips");
      if (!scope) return;
      scope.querySelectorAll(".ox-more-item").forEach((item) => {
        item.classList.remove("ox-more-item");
      });
      toggle.setAttribute("aria-expanded", "true");
      toggle.remove();
    });
  }

  setupDescription();
  setupDrawer();
  setupMoreToggles();

})();
