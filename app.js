/* ==========================================================================
   CarColorPhotos (pilot) — small, dependency-free interactions
   1. Mobile navigation toggle
   2. Brand filter on the home page (All / Kia / Hyundai)
   3. Reading progress bar + table-of-contents highlight on guide pages
   4. Contact form: opens the visitor's email app (no backend required)
   5. Footer year
   6. Footer visitor counter (Today / Total)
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

  /* ---------- 6. Footer visitor counter (Today / Total) ---------- */
  var todayEl = doc.getElementById("visit-today");
  var totalEl = doc.getElementById("visit-total");
  if (todayEl || totalEl) {
    var COUNTER_API = "https://abacus.jasoncameron.dev";
    var COUNTER_NS = "carcolorphotos-jdo0305";
    var COUNTER_CACHE_KEY = "ccp-visitor-counter";

    var pad2 = function (n) { return n < 10 ? "0" + n : String(n); };
    // Day key uses the Asia/Seoul calendar date (the daily stats schedule reads KST days).
    var todayDate = (function () {
      try {
        var parts = new Intl.DateTimeFormat("en-US", {
          timeZone: "Asia/Seoul", year: "numeric", month: "2-digit", day: "2-digit"
        }).formatToParts(new Date());
        var map = {};
        parts.forEach(function (p) { map[p.type] = p.value; });
        if (map.year && map.month && map.day) return map.year + "-" + map.month + "-" + map.day;
      } catch (e) { /* fall back to the visitor's local date */ }
      var now = new Date();
      return now.getFullYear() + "-" + pad2(now.getMonth() + 1) + "-" + pad2(now.getDate());
    })();
    var todayKey = "today-" + todayDate;

    var formatCount = function (n) {
      try { return Number(n).toLocaleString("en-US"); } catch (e) { return String(n); }
    };

    var readCache = function () {
      try {
        var raw = window.sessionStorage.getItem(COUNTER_CACHE_KEY);
        var data = raw ? JSON.parse(raw) : null;
        return data && typeof data === "object" ? data : {};
      } catch (e) { return {}; }
    };
    var writeCache = function (data) {
      try { window.sessionStorage.setItem(COUNTER_CACHE_KEY, JSON.stringify(data)); } catch (e) { /* storage unavailable */ }
    };

    var cache = readCache();

    var paint = function (el, value) {
      if (!el) return;
      if (typeof value === "number" && isFinite(value)) el.textContent = formatCount(value);
      else el.textContent = "\u2014";
    };

    var requestCount = function (action, key) {
      return new Promise(function (resolve, reject) {
        var controller = "AbortController" in window ? new AbortController() : null;
        var timer = setTimeout(function () {
          if (controller) controller.abort();
          reject(new Error("timeout"));
        }, 6000);
        fetch(COUNTER_API + "/" + action + "/" + COUNTER_NS + "/" + encodeURIComponent(key), {
          cache: "no-store",
          signal: controller ? controller.signal : undefined
        })
          .then(function (res) {
            if (!res.ok) throw new Error("HTTP " + res.status);
            return res.json();
          })
          .then(function (data) {
            if (!data || typeof data.value !== "number" || !isFinite(data.value)) {
              throw new Error("Unexpected response");
            }
            clearTimeout(timer);
            resolve(data.value);
          })
          .catch(function (err) {
            clearTimeout(timer);
            reject(err);
          });
      });
    };

    // Show values already counted in this tab session right away.
    if (cache.totalCounted && typeof cache.total === "number") paint(totalEl, cache.total);
    if (cache.todayDate === todayDate && cache.todayCounted && typeof cache.today === "number") {
      paint(todayEl, cache.today);
    }

    // Total: increment once per tab session; reuse the stored value afterwards.
    if (!(cache.totalCounted && typeof cache.total === "number")) {
      requestCount("hit", "total")
        .then(function (value) {
          cache.total = value;
          cache.totalCounted = true;
          writeCache(cache);
          paint(totalEl, value);
        })
        .catch(function () {
          if (typeof cache.total !== "number") paint(totalEl, null);
        });
    }

    // Today: increment once per day per tab session; reuse the stored value afterwards.
    if (!(cache.todayDate === todayDate && cache.todayCounted && typeof cache.today === "number")) {
      requestCount("hit", todayKey)
        .then(function (value) {
          cache.todayDate = todayDate;
          cache.today = value;
          cache.todayCounted = true;
          writeCache(cache);
          paint(todayEl, value);
        })
        .catch(function () {
          if (!(cache.todayDate === todayDate && typeof cache.today === "number")) paint(todayEl, null);
        });
    }
  }
})();
