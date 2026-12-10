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

  /* ---------------------------------------------------------- sector rows: photograph follows the cursor */
  var peek = document.querySelector("[data-peek-el]");
  var peekImg = peek ? peek.querySelector("img") : null;
  if (peek && peekImg && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    var px = 0, py = 0, tx = 0, ty = 0, looping = false, shown = false;
    var loop = function () {
      px += (tx - px) * 0.16;
      py += (ty - py) * 0.16;
      peek.style.left = px.toFixed(1) + "px";
      peek.style.top = py.toFixed(1) + "px";
      if (shown || Math.abs(tx - px) > 0.6 || Math.abs(ty - py) > 0.6) {
        window.requestAnimationFrame(loop);
      } else {
        looping = false;
      }
    };
    var start = function () {
      if (!looping) { looping = true; window.requestAnimationFrame(loop); }
    };
    document.addEventListener("mousemove", function (e) {
      tx = e.clientX; ty = e.clientY;
      if (!px && !py) { px = tx; py = ty; }
      if (shown) start();
    }, { passive: true });
    document.addEventListener("mouseover", function (e) {
      var row = e.target.closest(".irow[data-peek]");
      if (!row) return;
      var src = row.getAttribute("data-peek");
      if (peekImg.getAttribute("src") !== src) peekImg.setAttribute("src", src);
      peek.classList.add("is-on");
      shown = true;
      start();
    });
    document.addEventListener("mouseout", function (e) {
      var row = e.target.closest(".irow[data-peek]");
      if (!row) return;
      if (e.relatedTarget && row.contains(e.relatedTarget)) return;
      peek.classList.remove("is-on");
      shown = false;
    });
    document.addEventListener("scroll", function () {
      peek.classList.remove("is-on");
      shown = false;
    }, { passive: true });
  }

  /* ---------------------------------------------------------- featured projects carousel */
  [].slice.call(document.querySelectorAll("[data-car]")).forEach(function (car) {
    var track = car.querySelector("[data-car-track]");
    if (!track) return;
    var prev = car.querySelector("[data-car-prev]");
    var next = car.querySelector("[data-car-next]");
    var slides = [].slice.call(track.querySelectorAll(".slide"));
    var gap = function () {
      var g = parseFloat(getComputedStyle(track).columnGap || getComputedStyle(track).gap || "0");
      return isNaN(g) ? 0 : g;
    };
    var stepWidth = function () {
      return slides.length ? slides[0].getBoundingClientRect().width + gap() : track.clientWidth * 0.8;
    };
    var edges = function () {
      if (!slides.length) return { start: true, end: true };
      var tr = track.getBoundingClientRect();
      var first = slides[0].getBoundingClientRect();
      var last = slides[slides.length - 1].getBoundingClientRect();
      return { start: first.left >= tr.left - 2, end: last.right <= tr.right + 2 };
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

  /* ---------------------------------------------------------- cursor-follow VIEW label */
  var label = document.querySelector("[data-cursorlabel]");
  if (label && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    var move = function (e) {
      label.style.left = e.clientX + "px";
      label.style.top = e.clientY + "px";
    };
    document.addEventListener("mousemove", move, { passive: true });
    document.addEventListener("pointerover", function (e) {
      if (e.target.closest("[data-cursor='view']")) label.classList.add("is-on");
    });
    document.addEventListener("pointerout", function (e) {
      if (e.target.closest("[data-cursor='view']")) label.classList.remove("is-on");
    });
    document.addEventListener("scroll", function () { label.classList.remove("is-on"); }, { passive: true });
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
