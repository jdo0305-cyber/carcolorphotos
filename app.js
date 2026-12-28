/* ==========================================================================
   CarColorPhotos (pilot) — small, dependency-free interactions
   1. Mobile navigation toggle
   2. Brand filter on the home page (All / Kia / Hyundai)
   3. Reading progress bar + table-of-contents highlight on guide pages
   4. Contact form: opens the visitor's email app (no backend required)
   5. Footer year
   ========================================================================== */

(function () {
  "use strict";

  var doc = document;

  /* ---------- 1. Mobile navigation ---------- */
  var navToggle = doc.querySelector(".nav-toggle");
  var primaryNav = doc.getElementById("primary-nav");

  function setNav(open) {
    if (!navToggle || !primaryNav) return;
    navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    primaryNav.classList.toggle("is-open", open);
  }

  if (navToggle && primaryNav) {
    navToggle.addEventListener("click", function () {
      setNav(navToggle.getAttribute("aria-expanded") !== "true");
    });
    primaryNav.addEventListener("click", function (event) {
      if (event.target.closest("a")) setNav(false);
    });
    doc.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && navToggle.getAttribute("aria-expanded") === "true") {
        setNav(false);
        navToggle.focus();
      }
    });
    doc.addEventListener("click", function (event) {
      if (
        navToggle.getAttribute("aria-expanded") === "true" &&
        !event.target.closest(".site-header")
      ) {
        setNav(false);
      }
    });
  }

  /* ---------- 2. Brand filter (home page) ---------- */
  var chips = Array.prototype.slice.call(doc.querySelectorAll(".chip[data-filter]"));
  var cards = Array.prototype.slice.call(doc.querySelectorAll(".guide-card[data-brand]"));
  var filterStatus = doc.querySelector("[data-filter-status]");
  var emptyState = doc.querySelector("[data-empty-state]");

  var LABELS = { all: "All brands", kia: "Kia", hyundai: "Hyundai" };

  function applyFilter(key, opts) {
    opts = opts || {};
    if (!cards.length) return;
    if (!LABELS[key]) key = "all";

    var shown = 0;
    cards.forEach(function (card) {
      var brands = (card.getAttribute("data-brand") || "").split(/\s+/);
      var match = key === "all" || brands.indexOf(key) !== -1;
      card.hidden = !match;
      if (match) shown += 1;
    });

    chips.forEach(function (chip) {
      chip.setAttribute("aria-pressed", chip.getAttribute("data-filter") === key ? "true" : "false");
    });

    if (filterStatus) {
      filterStatus.textContent =
        key === "all"
          ? "Showing all " + shown + " color guide" + (shown === 1 ? "" : "s")
          : "Showing " + shown + " " + LABELS[key] + " color guide" + (shown === 1 ? "" : "s");
    }
    if (emptyState) emptyState.hidden = shown !== 0;

    if (opts.updateUrl !== false && window.history && window.history.replaceState) {
      var url = new URL(window.location.href);
      if (key === "all") url.searchParams.delete("brand");
      else url.searchParams.set("brand", key);
      window.history.replaceState(null, "", url.toString());
    }
  }

  if (chips.length && cards.length) {
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        applyFilter(chip.getAttribute("data-filter"));
      });
    });

    var initial = "all";
    try {
      var param = new URLSearchParams(window.location.search).get("brand");
      if (param && LABELS[param]) initial = param;
    } catch (e) { /* older browser: fall back to all */ }
    applyFilter(initial, { updateUrl: false });
  }

  /* ---------- 3. Reading progress + TOC active state ---------- */
  var progressFill = doc.querySelector(".progress-bar span");
  if (progressFill) {
    var updateProgress = function () {
      var scrollTop = window.scrollY || doc.documentElement.scrollTop;
      var height = doc.documentElement.scrollHeight - window.innerHeight;
      var pct = height > 0 ? Math.min(100, Math.max(0, (scrollTop / height) * 100)) : 0;
      progressFill.style.width = pct + "%";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress);
    updateProgress();
  }

  var tocLinks = Array.prototype.slice.call(doc.querySelectorAll(".toc a[href^='#']"));
  if (tocLinks.length && "IntersectionObserver" in window) {
    var headings = tocLinks
      .map(function (link) { return doc.getElementById(link.getAttribute("href").slice(1)); })
      .filter(Boolean);

    var setActive = function (id) {
      tocLinks.forEach(function (link) {
        link.classList.toggle("is-active", link.getAttribute("href") === "#" + id);
      });
    };

    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) setActive(entry.target.id);
        });
      },
      { rootMargin: "-20% 0px -70% 0px", threshold: 0 }
    );
    headings.forEach(function (h) { observer.observe(h); });

    // Near the top of the article (title, notice) no section is active yet.
    window.addEventListener("scroll", function () {
      if ((window.scrollY || doc.documentElement.scrollTop || 0) < 240) {
        tocLinks.forEach(function (link) { link.classList.remove("is-active"); });
      }
    }, { passive: true });
  }

  /* ---------- 4. Contact form (mailto, no backend) ---------- */
  var mailForm = doc.querySelector("form[data-mailto-form]");
  if (mailForm) {
    mailForm.addEventListener("submit", function (event) {
      event.preventDefault();
      var to = mailForm.getAttribute("data-recipient") || "";
      var name = (mailForm.elements.name && mailForm.elements.name.value || "").trim();
      var email = (mailForm.elements.email && mailForm.elements.email.value || "").trim();
      var topic = (mailForm.elements.topic && mailForm.elements.topic.value || "General question").trim();
      var message = (mailForm.elements.message && mailForm.elements.message.value || "").trim();
      var status = mailForm.querySelector(".form-status");

      if (!name || !email || !message) {
        if (status) {
          status.textContent = "Please fill in your name, email address and message.";
          status.style.color = "#a53816";
        }
        return;
      }
      var subject = "[CarColorPhotos] " + topic;
      var body = message + "\n\n\u2014 " + name + "\n" + email;
      var href = "mailto:" + to + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
      window.location.href = href;
      if (status) {
        status.style.color = "";
        status.textContent = "Opening your email app\u2026 If nothing happens, please email us directly at " + to + ".";
      }
    });
  }

  /* ---------- 5. Footer year ---------- */
  Array.prototype.forEach.call(doc.querySelectorAll("[data-year]"), function (el) {
    el.textContent = String(new Date().getFullYear());
  });
})();
