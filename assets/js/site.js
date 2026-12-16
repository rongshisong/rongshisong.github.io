/* Shi Song Rong — page interactions
   Vanilla JS, progressive enhancement, no dependencies. */

(function () {
  "use strict";

  var root = document.documentElement;
  var THEME_KEY = "theme";

  function readStoredTheme() {
    try {
      var value = window.localStorage.getItem(THEME_KEY);
      return value === "light" || value === "dark" ? value : null;
    } catch (error) {
      return null;
    }
  }

  function writeStoredTheme(theme) {
    try {
      window.localStorage.setItem(THEME_KEY, theme);
    } catch (error) {
      /* Storage can be unavailable in private browsing; the toggle still works. */
    }
  }

  function setupTheme() {
    var buttons = Array.prototype.slice.call(
      document.querySelectorAll("[data-theme-toggle]")
    );
    var meta = document.getElementById("theme-color-meta");
    var media = window.matchMedia
      ? window.matchMedia("(prefers-color-scheme: dark)")
      : null;

    function updateThemeUi(theme) {
      buttons.forEach(function (button) {
        button.setAttribute(
          "aria-label",
          theme === "dark" ? "Switch to light theme" : "Switch to dark theme"
        );
        button.setAttribute("title", theme === "dark" ? "Light theme" : "Dark theme");
      });
      if (meta) {
        var background = window
          .getComputedStyle(root)
          .getPropertyValue("--bg")
          .trim();
        if (background) meta.setAttribute("content", background);
      }
    }

    function setTheme(theme, persist) {
      root.dataset.theme = theme;
      if (persist) writeStoredTheme(theme);
      updateThemeUi(theme);
    }

    if (!root.dataset.theme) {
      setTheme(
        media && media.matches ? "dark" : "light",
        false
      );
    } else {
      updateThemeUi(root.dataset.theme);
    }

    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        setTheme(root.dataset.theme === "dark" ? "light" : "dark", true);
      });
    });

    if (media) {
      var handleSystemChange = function (event) {
        if (!readStoredTheme()) {
          setTheme(event.matches ? "dark" : "light", false);
        }
      };
      if (typeof media.addEventListener === "function") {
        media.addEventListener("change", handleSystemChange);
      } else if (typeof media.addListener === "function") {
        media.addListener(handleSystemChange);
      }
    }
  }

  function setupNavigation() {
    var header = document.querySelector("[data-header]");
    var toggle = document.querySelector("[data-nav-toggle]");
    var nav = document.getElementById("site-nav");
    if (!header || !toggle || !nav) return;

    var desktop = window.matchMedia
      ? window.matchMedia("(min-width: 881px)")
      : null;

    function setOpen(open, restoreFocus) {
      nav.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      if (!open && restoreFocus) toggle.focus();
    }

    toggle.addEventListener("click", function () {
      setOpen(!nav.classList.contains("is-open"), false);
    });

    nav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        if (nav.classList.contains("is-open")) setOpen(false, false);
      });
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && nav.classList.contains("is-open")) {
        setOpen(false, true);
      }
    });

    document.addEventListener("click", function (event) {
      if (
        nav.classList.contains("is-open") &&
        !header.contains(event.target)
      ) {
        setOpen(false, false);
      }
    });

    if (desktop) {
      var handleDesktopChange = function (event) {
        if (event.matches) setOpen(false, false);
      };
      if (typeof desktop.addEventListener === "function") {
        desktop.addEventListener("change", handleDesktopChange);
      } else if (typeof desktop.addListener === "function") {
        desktop.addListener(handleDesktopChange);
      }
    }

    function updateHeader() {
      header.classList.toggle("is-scrolled", window.scrollY > 8);
    }

    var ticking = false;
    window.addEventListener(
      "scroll",
      function () {
        if (ticking) return;
        ticking = true;
        window.requestAnimationFrame(function () {
          updateHeader();
          ticking = false;
        });
      },
      { passive: true }
    );
    updateHeader();
  }

  function normalizeSearch(value) {
    return String(value || "")
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();
  }

  function setupPublications() {
    var list = document.querySelector("[data-pub-list]");
    if (!list) return;

    var items = Array.prototype.slice.call(
      list.querySelectorAll("[data-pub-item]")
    );
    var total = items.length;
    var originalIndex = new Map();
    items.forEach(function (item, index) {
      originalIndex.set(item, index);
    });

    var search = document.querySelector("[data-pub-search]");
    var sort = document.querySelector("[data-pub-sort]");
    var count = document.querySelector("[data-pub-count]");
    var empty = document.querySelector("[data-pub-empty]");
    var reset = document.querySelector("[data-pub-reset]");

    function visibleItems() {
      return items.filter(function (item) {
        return !item.hidden;
      }).length;
    }

    function sortItems() {
      var mode = sort ? sort.value : "newest";
      var sorted = items.slice().sort(function (a, b) {
        var yearA = Number(a.dataset.year || 0);
        var yearB = Number(b.dataset.year || 0);
        var citedA = Number(a.dataset.citations || 0);
        var citedB = Number(b.dataset.citations || 0);
        var first;
        var second;
        if (mode === "cited") {
          first = citedB - citedA || yearB - yearA;
        } else {
          first = yearB - yearA || citedB - citedA;
        }
        second = first || originalIndex.get(a) - originalIndex.get(b);
        return second;
      });
      sorted.forEach(function (item) {
        list.appendChild(item);
      });
    }

    function applyFilters() {
      var query = normalizeSearch(search ? search.value : "");
      var terms = query.split(/\s+/).filter(Boolean);
      var shown = 0;

      items.forEach(function (item) {
        var haystack = normalizeSearch(item.dataset.search || "");
        var matches = terms.every(function (term) {
          return haystack.indexOf(term) !== -1;
        });
        item.hidden = !matches;
        if (matches) shown += 1;
      });

      if (count) {
        count.textContent =
          "Showing " +
          shown +
          " of " +
          total +
          (total === 1 ? " publication" : " publications");
      }
      if (empty) empty.hidden = shown !== 0;
      list.hidden = shown === 0;
    }

    function handleSearchChange() {
      applyFilters();
    }

    if (search) {
      search.addEventListener("input", handleSearchChange);
      search.addEventListener("search", handleSearchChange);
      search.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && search.value) {
          search.value = "";
          applyFilters();
        }
      });
    }

    if (sort) {
      sort.addEventListener("change", function () {
        sortItems();
        applyFilters();
      });
    }

    if (reset && search) {
      reset.addEventListener("click", function () {
        search.value = "";
        applyFilters();
        search.focus();
      });
    }

    sortItems();
    applyFilters();
  }

  function init() {
    setupTheme();
    setupNavigation();
    setupPublications();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
