/* KFO site behaviour: intro curtain, sticky nav, reveal on scroll, masked line rise,
   scroll-driven image scale, sector tab strip, client logo marquee (CSS), featured
   project carousel with drag and arrows, sector-row photograph, cursor-follow VIEW label,
   project filters. */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var rtl = (document.documentElement.getAttribute("dir") || "ltr") === "rtl";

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

  /* ---------------------------------------------------------- reveal + masked line rise */
  var revealables = [].slice.call(document.querySelectorAll("[data-reveal], [data-rise]"));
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

  /* ---------------------------------------------------------- scroll-driven image scale */
  var zoomers = [].slice.call(document.querySelectorAll("[data-zoom]"));
  var stage = document.querySelector(".sectabs__stage");
  var stageMedias = [].slice.call(document.querySelectorAll(".sectabs__media"));
  var clamp = function (v, a, b) { return v < a ? a : (v > b ? b : v); };
  if ((zoomers.length || stage) && !reduce) {
    var ticking = false;
    var frame = function () {
      var vh = window.innerHeight;
      zoomers.forEach(function (img) {
        var box = img.parentNode.getBoundingClientRect();
        if (box.bottom < -200 || box.top > vh + 200) return;
        var p = clamp((vh - box.top) / (vh + box.height), 0, 1);
        img.style.transform = "scale(" + (1.09 - p * 0.09).toFixed(4) + ")";
      });
      if (stage) {
        var r = stage.getBoundingClientRect();
        if (r.bottom > -200 && r.top < vh + 200) {
          var sp = clamp((vh - r.top) / (vh + r.height), 0, 1);
          var shift = ((sp - 0.5) * -7).toFixed(2);
          stageMedias.forEach(function (m) { m.style.transform = "translate3d(0," + shift + "%,0)"; });
        }
      }
      ticking = false;
    };
    var queue = function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(frame); }
    };
    window.addEventListener("scroll", queue, { passive: true });
    window.addEventListener("resize", queue);
    frame();
  }

  /* ---------------------------------------------------------- featured projects carousel */
  [].slice.call(document.querySelectorAll("[data-car]")).forEach(function (car) {
    var track = car.querySelector("[data-car-track]");
    if (!track) return;
    var prev = car.querySelector("[data-car-prev]");
    var next = car.querySelector("[data-car-next]");
    var slides = [].slice.call(track.children);
    var gap = function () {
      var g = parseFloat(getComputedStyle(track).columnGap || getComputedStyle(track).gap || "0");
      return isNaN(g) ? 0 : g;
    };
    var stepWidth = function () {
      return slides.length ? slides[0].getBoundingClientRect().width + gap() : track.clientWidth * 0.8;
    };
    var edges = function () {
      if (!slides.length) return { start: true, end: true };
      var max = track.scrollWidth - track.clientWidth;
      var pos = Math.abs(track.scrollLeft);
      return { start: pos <= 2, end: pos >= max - 2 };
    };
    var sync = function () {
      var e = edges();
      if (prev) prev.disabled = e.start;
      if (next) next.disabled = e.end;
    };
    if (prev) prev.addEventListener("click", function () {
      track.scrollBy({ left: -stepWidth() * (rtl ? -1 : 1), behavior: reduce ? "auto" : "smooth" });
    });
    if (next) next.addEventListener("click", function () {
      track.scrollBy({ left: stepWidth() * (rtl ? -1 : 1), behavior: reduce ? "auto" : "smooth" });
    });
    track.addEventListener("scroll", sync, { passive: true });
    window.addEventListener("resize", sync);

    var down = false, startX = 0, startLeft = 0, moved = 0;
    track.addEventListener("pointerdown", function (e) {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      down = true; moved = 0;
      startX = e.clientX;
      startLeft = track.scrollLeft;
      track.classList.add("is-dragging");
    });
    track.addEventListener("pointermove", function (e) {
      if (!down) return;
      var dx = e.clientX - startX;
      moved = Math.max(moved, Math.abs(dx));
      if (moved > 4) track.scrollLeft = startLeft - dx * (rtl ? -1 : 1);
    });
    var snap = function () {
      if (!down) return;
      down = false;
      track.classList.remove("is-dragging");
      if (moved < 6 || !slides.length) return;
      var tr = track.getBoundingClientRect();
      var best = slides[0], bestD = Infinity;
      slides.forEach(function (s) {
        var d = Math.abs(s.getBoundingClientRect().left - tr.left);
        if (d < bestD) { bestD = d; best = s; }
      });
      var target = track.scrollLeft + (best.getBoundingClientRect().left - tr.left);
      track.scrollTo({ left: target, behavior: reduce ? "auto" : "smooth" });
    };
    track.addEventListener("pointerup", snap);
    track.addEventListener("pointercancel", snap);
    track.addEventListener("pointerleave", snap);
    track.addEventListener("click", function (e) {
      if (moved > 6) { e.preventDefault(); e.stopPropagation(); }
    }, true);
    sync();
  });

  /* ---------------------------------------------------------- slider dots */
  [].slice.call(document.querySelectorAll("[data-car]")).forEach(function (car) {
    var track = car.querySelector("[data-car-track]");
    var dots = car.querySelector("[data-car-dots]");
    if (!track || !dots) return;
    var slides = [].slice.call(track.children);
    var btns = [].slice.call(dots.querySelectorAll("button"));
    if (!slides.length || !btns.length) return;
    var paint = function () {
      var tr = track.getBoundingClientRect(), best = 0, bestD = Infinity;
      slides.forEach(function (s, i) {
        var d = Math.abs(s.getBoundingClientRect().left - tr.left);
        if (d < bestD) { bestD = d; best = i; }
      });
      btns.forEach(function (b, i) { b.classList.toggle("is-on", i === best); });
    };
    btns.forEach(function (b, i) {
      b.addEventListener("click", function () {
        var s = slides[i];
        if (!s) return;
        var tr = track.getBoundingClientRect();
        track.scrollTo({ left: track.scrollLeft + (s.getBoundingClientRect().left - tr.left), behavior: reduce ? "auto" : "smooth" });
      });
    });
    track.addEventListener("scroll", paint, { passive: true });
    window.addEventListener("resize", paint);
    paint();
  });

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
