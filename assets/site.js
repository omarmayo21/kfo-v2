/* KFO site behaviour: intro curtain, sticky nav, reveal on scroll, hover peek, filters. */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------------------------------------------------------- intro curtain */
  var intro = document.getElementById("intro");
  if (intro) {
    var seen = false;
    try { seen = sessionStorage.getItem("kfo-intro") === "1"; } catch (e) {}
    var finish = function (remember) {
      if (!intro || intro.classList.contains("intro--done")) return;
      intro.classList.add("intro--done");
      window.setTimeout(function () { intro.classList.add("intro--gone"); }, 950);
      if (remember) { try { sessionStorage.setItem("kfo-intro", "1"); } catch (e) {} }
      document.body.classList.add("intro-finished");
    };
    if (seen || reduce) {
      intro.classList.add("intro--gone");
      document.body.classList.add("intro-finished");
    } else {
      document.documentElement.style.overflow = "hidden";
      window.setTimeout(function () {
        document.documentElement.style.overflow = "";
        finish(true);
      }, 2150);
      intro.addEventListener("click", function () {
        document.documentElement.style.overflow = "";
        finish(true);
      });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" || e.key === " " || e.key === "Enter") {
          document.documentElement.style.overflow = "";
          finish(true);
        }
      });
    }
  }

  /* ---------------------------------------------------------- nav */
  var nav = document.getElementById("nav");
  var onScroll = function () {
    if (!nav) return;
    if (window.scrollY > 40) nav.classList.add("is-solid");
    else nav.classList.remove("is-solid");
  };
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  var burger = document.querySelector("[data-menu]");
  var mobile = document.getElementById("mobilemenu");
  if (burger && mobile) {
    burger.addEventListener("click", function () {
      var open = mobile.hasAttribute("hidden");
      if (open) mobile.removeAttribute("hidden");
      else mobile.setAttribute("hidden", "");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
      document.documentElement.style.overflow = open ? "hidden" : "";
    });
  }

  /* ---------------------------------------------------------- reveal on scroll */
  var revealables = [].slice.call(document.querySelectorAll("[data-reveal]"));
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -12% 0px", threshold: 0.08 });
    revealables.forEach(function (el) { io.observe(el); });
  } else {
    revealables.forEach(function (el) { el.classList.add("in"); });
  }

  /* ---------------------------------------------------------- hover peek */
  var peek = document.querySelector("[data-peek-host]");
  if (peek && window.matchMedia("(hover: hover)").matches) {
    var peekImg = peek.querySelector("img");
    document.querySelectorAll("[data-peek]").forEach(function (row) {
      row.addEventListener("mouseenter", function () {
        var src = row.getAttribute("data-peek");
        if (!src) return;
        peekImg.src = src;
        peek.classList.add("is-on");
      });
      row.addEventListener("mouseleave", function () { peek.classList.remove("is-on"); });
      row.addEventListener("mousemove", function (e) {
        peek.style.left = e.clientX + "px";
        peek.style.top = e.clientY + "px";
      });
    });
  }

  /* ---------------------------------------------------------- project filter */
  var filterBar = document.querySelector("[data-filter-bar]");
  if (filterBar) {
    var items = [].slice.call(document.querySelectorAll("[data-sector]"));
    var apply = function (slug) {
      items.forEach(function (el) {
        var show = slug === "all" || el.getAttribute("data-sector") === slug;
        el.style.display = show ? "" : "none";
      });
      [].slice.call(filterBar.querySelectorAll(".chip")).forEach(function (chip) {
        var on = chip.getAttribute("data-filter") === slug;
        chip.classList.toggle("is-on", on);
        chip.setAttribute("aria-pressed", on ? "true" : "false");
      });
    };
    filterBar.addEventListener("click", function (e) {
      var chip = e.target.closest(".chip");
      if (!chip) return;
      var slug = chip.getAttribute("data-filter");
      apply(slug);
      var url = new URL(window.location.href);
      if (slug === "all") url.searchParams.delete("sector");
      else url.searchParams.set("sector", slug);
      history.replaceState(null, "", url.toString());
    });
    var initial = new URLSearchParams(window.location.search).get("sector");
    if (initial) apply(initial);
  }
})();
