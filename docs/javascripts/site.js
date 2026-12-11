/* Site-wide chrome: a remembered desktop sidebar collapse toggle. */
(() => {
  "use strict";
  const KEY = "ox-sidebar-collapsed";
  const header = document.querySelector(".md-header__inner");
  if (!header) return;

  const button = document.createElement("button");
  button.type = "button";
  button.className = "md-header__button ox-sidebar-toggle";
  button.title = "Toggle navigation";
  button.setAttribute("aria-label", "Toggle navigation");
  button.innerHTML =
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" ' +
    'width="20" height="20" aria-hidden="true">' +
    '<path d="M3 6h18M3 12h18M3 18h18" fill="none" stroke="currentColor" ' +
    'stroke-width="2" stroke-linecap="round"/></svg>';
  header.insertBefore(button, header.firstChild);

  const apply = (collapsed) => {
    document.body.classList.toggle("ox-sidebar-collapsed", collapsed);
    button.setAttribute("aria-expanded", String(!collapsed));
    button.title = collapsed ? "Show navigation" : "Hide navigation";
  };
  // The top tabs carry the main menu; the contextual sidebar starts collapsed
  // so the content (especially the status table) gets the width. A stored
  // preference always wins.
  const stored = localStorage.getItem(KEY);
  apply(stored === null ? true : stored === "1");

  button.addEventListener("click", () => {
    const collapsed = !document.body.classList.contains("ox-sidebar-collapsed");
    localStorage.setItem(KEY, collapsed ? "1" : "0");
    apply(collapsed);
  });
})();
