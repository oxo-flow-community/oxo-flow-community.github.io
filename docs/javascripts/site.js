/* Site-wide chrome: the primary top navigation and a remembered sidebar toggle. */
(() => {
  "use strict";

  const NAV = [
    { label: "Home", href: "/" },
    { label: "Get started", href: "/about/getting-started/" },
    { label: "Catalog", href: "/pipelines/" },
    {
      label: "Guides",
      items: [
        { label: "Curation & ratings", href: "/about/curation/" },
        { label: "Selection", href: "/about/selection/" },
        { label: "Porting guide", href: "/about/porting/" },
        { label: "Workflow repo spec", href: "/about/workflow-repo-spec/" },
        { label: "Live testing", href: "/about/live-testing/" },
      ],
    },
    {
      label: "Project",
      items: [
        { label: "Fleet status", href: "/status/" },
        { label: "Contributing", href: "/about/contributing/" },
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
          closeTimer = window.setTimeout(() => closeItem(item), 140);
        });
        trigger.addEventListener("click", () => {
          if (item.classList.contains("is-open")) closeItem(item);
          else openItem(item);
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

})();
