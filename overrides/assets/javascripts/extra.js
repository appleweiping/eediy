(() => {
  "use strict";

  const storagePrefix = "eediy:v2:check:";

  function safeGet(key) {
    try {
      return window.localStorage.getItem(key);
    } catch (_err) {
      return null;
    }
  }

  function safeSet(key, value) {
    try {
      window.localStorage.setItem(key, value);
    } catch (_err) {
      // Ignore storage errors in private browsing mode.
    }
  }

  function pageScope() {
    return window.location.pathname.replace(/\/+$/, "") || "/";
  }

  function bindInteractiveChecklists() {
    const scope = pageScope();
    document.querySelectorAll("ul.task-list").forEach((list, listIdx) => {
      list
        .querySelectorAll(":scope > .task-list-item input[type='checkbox']")
        .forEach((checkbox, itemIdx) => {
          const key = `${storagePrefix}${scope}:${listIdx}:${itemIdx}`;
          checkbox.disabled = false;
          const saved = safeGet(key);
          if (saved !== null) {
            checkbox.checked = saved === "1";
          }
          if (!checkbox.dataset.eeBound) {
            checkbox.dataset.eeBound = "1";
            checkbox.addEventListener("change", () => {
              safeSet(key, checkbox.checked ? "1" : "0");
            });
          }
        });
    });
  }

  if (typeof document$ !== "undefined" && document$.subscribe) {
    document$.subscribe(bindInteractiveChecklists);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bindInteractiveChecklists, {
      once: true,
    });
  } else {
    bindInteractiveChecklists();
  }
})();
