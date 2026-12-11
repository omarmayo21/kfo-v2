/* KFO site behaviour: intro curtain, sticky nav, reveal on scroll, masked line rise,
   scroll-driven image scale, sector tab strip, client logo marquee (CSS), featured
   project carousel with drag and arrows, sector-row photograph, cursor-follow VIEW label,
   project filters. */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var rtl = (document.documentElement.getAttribute("dir") || "ltr") === "rtl";

  (function () {
    var ease = function (t) { return t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t; };
    /* one coordinate space for both directions: distance travelled from the start edge */
    var maxOf = function (track) { return track.scrollWidth - track.clientWidth; };
    var posOf = function (track) { return Math.abs(track.scrollLeft); };
    var setPos = function (track, v) { track.scrollLeft = rtl ? -v : v; };
    var deltaOf = function (track, slide) {
      var tr = track.getBoundingClientRect(), sr = slide.getBoundingClientRect();
      return rtl ? (tr.right - sr.right) : (sr.left - tr.left);
    };
    var scrollTo = function (track, to) {
      var max = maxOf(track);
      to = Math.max(0, Math.min(max, to));
      var from = posOf(track), dist = to - from, start = null, dur = 420;
      if (Math.abs(dist) < 1) return;
      if (track.__raf) cancelAnimationFrame(track.__raf);
      if (reduce) { setPos(track, to); return; }
      var step = function (ts) {
        if (start === null) start = ts;
        var p = Math.min(1, (ts - start) / dur);
        setPos(track, from + dist * ease(p));
        if (p < 1) track.__raf = requestAnimationFrame(step); else track.__raf = null;
      };
      track.__raf = requestAnimationFrame(step);
    };

    [].slice.call(document.querySelectorAll("[data-car]")).forEach(function (car) {
      try {
        var track = car.querySelector("[data-car-track]");
        if (!track) return;
        var prev = car.querySelector("[data-car-prev]");
        var next = car.querySelector("[data-car-next]");
        var dots = car.querySelector("[data-car-dots]");
        var dotBtns = dots ? [].slice.call(dots.querySelectorAll("button")) : [];
        /* the tiles and the sectors bands glide; the featured band still steps */
        var glides = function () { return /(tiles|sectors)__track/.test(track.className); };

        /* seamless loop: the slides are cloned once so the track is two identical runs.
           Every position has a twin half a track away, which makes the wrap invisible in
           both directions — no snapping back to a start, and the arrows never dead-end. */
        var origCount = track.children.length;
        var cloned = origCount > 1;
        if (cloned) {
          var frag = document.createDocumentFragment();
          /* two clone runs, not one: with a single run the track ran out of content about half a
             step past the seam, so an arrow click clamped at the end and left the band off square.
             three runs always leave a full step of travel ahead of the seam. */
          for (var ci = 0; ci < origCount * 2; ci++) {
            var cp = track.children[ci % origCount].cloneNode(true);
            cp.setAttribute("aria-hidden", "true");
            [].slice.call(cp.querySelectorAll("a, button")).forEach(function (el) { el.tabIndex = -1; });
            frag.appendChild(cp);
          }
          track.appendChild(frag);
          /* the original run opens with the gutter margin on its first child; the clone run needs
             the same margin on its first child, or at the wrap the tail of the previous run shows
             in the gutter where the pristine start has empty paper. */
          var g0 = parseFloat(getComputedStyle(track.children[0]).marginInlineStart) || 0;
          if (g0 > 0) {
            track.children[origCount].style.marginInlineStart = g0 + "px";
            if (track.children[origCount * 2]) track.children[origCount * 2].style.marginInlineStart = g0 + "px";
          }
        }
        /* the distance from the first slide of the first run to the first slide of the clone run.
           Measuring it beats half the scroll width: the gutter margin and the gap at the join are
           only on one side, and half the scroll width left the wrap a few pixels out. */
        var halfOf = function () {
          if (!cloned) return 0;
          return Math.abs(track.children[origCount].offsetLeft - track.children[0].offsetLeft);
        };
        var normalise = function () {
          if (!cloned || down || track.__raf) return;
          var h = halfOf();
          if (h < 20) return;
          var p = posOf(track);
          /* rebase forward as soon as the second run is reached, and backward only at the
             hard edge, so the two thresholds can never chase each other */
          if (p > h) setPos(track, p - h);
          else if (p <= 0) setPos(track, p + h);
        };

        var touched = false;
        /* the tiles band glides, so the pointer can land on a card that sits half past the gutter.
           on entering the band, ease it to the nearest card and leave it there while the reader is
           inside; the glide resumes when the pointer leaves. */
        var snapGutter = function () {
          return parseFloat(getComputedStyle(track.children[0]).marginInlineStart) || 0;
        };
        var snapNearest = function () {
          if (!cloned || down || !glides()) return;
          var s = slides()[nearest()];
          if (!s) return;
          var d = deltaOf(track, s) - snapGutter();
          if (Math.abs(d) < 3) return;
          normalise();
          scrollTo(track, posOf(track) + d);
        };
        var slides = function () { return [].slice.call(track.children); };
        var gap = function () {
          var g = parseFloat(getComputedStyle(track).columnGap || getComputedStyle(track).gap || "0");
          return isNaN(g) ? 0 : g;
        };
        var stepWidth = function () {
          var s = slides()[0];
          return s ? s.getBoundingClientRect().width + gap() : Math.round(track.clientWidth * 0.8);
        };
        var nearest = function () {
          var best = 0, bestD = Infinity;
          slides().forEach(function (s, i) {
            var d = Math.abs(deltaOf(track, s));
            if (d < bestD) { bestD = d; best = i; }
          });
          return best;
        };
        var sync = function () {
          var over = maxOf(track) > 4;
          if (prev) { prev.style.display = over ? "" : "none"; prev.disabled = !over; }
          if (next) { next.style.display = over ? "" : "none"; next.disabled = !over; }
          if (dotBtns.length) {
            var k = nearest() % (origCount || 1);
            dotBtns.forEach(function (b, i) { b.classList.toggle("is-on", i === k); });
          }
          normalise();
        };

        if (prev) prev.addEventListener("click", function (e) { e.preventDefault(); touched = true; normalise(); scrollTo(track, posOf(track) - stepWidth()); });
        if (next) next.addEventListener("click", function (e) { e.preventDefault(); touched = true; normalise(); scrollTo(track, posOf(track) + stepWidth()); });
        dotBtns.forEach(function (b, i) {
          b.addEventListener("click", function (e) {
            e.preventDefault();
            normalise();
            var s = slides()[i];
            if (!s) return;
            scrollTo(track, posOf(track) + deltaOf(track, s));
          });
        });

        /* drag: pointer events where they exist, touch + mouse otherwise */
        var down = false, startX = 0, startLeft = 0, moved = 0;
        var begin = function (x) { touched = true; down = true; moved = 0; startX = x; startLeft = posOf(track); track.classList.add("is-dragging"); };
        var move = function (x) {
          if (!down) return;
          var dx = x - startX;
          moved = Math.max(moved, Math.abs(dx));
          if (moved <= 3) return;
          var target = startLeft - dx;
          var h = halfOf();
          if (cloned && h > 20) {
            /* rebase the drag by one run whenever it runs past either edge: the content
               under the finger is identical, so the hand-off is invisible and dragging
               keeps working in both directions without a wall */
            if (target < 0) { startLeft += h; startX = x; setPos(track, startLeft); return; }
            if (target > 2 * h - 1) { startLeft -= h; startX = x; setPos(track, startLeft); return; }
          }
          setPos(track, target);
        };
        var end = function () {
          if (!down) return;
          down = false;
          track.classList.remove("is-dragging");
          if (moved < 6) return;
          normalise();
          var s = slides()[nearest()];
          if (!s) return;
          scrollTo(track, posOf(track) + deltaOf(track, s));
        };
        if (window.PointerEvent) {
          track.addEventListener("pointerdown", function (e) { if (e.pointerType === "mouse" && e.button !== 0) return; begin(e.clientX); });
          track.addEventListener("pointermove", function (e) { move(e.clientX); });
          track.addEventListener("pointerup", end);
          track.addEventListener("pointercancel", end);
          track.addEventListener("pointerleave", end);
        } else {
          track.addEventListener("touchstart", function (e) { if (e.touches[0]) begin(e.touches[0].clientX); }, { passive: true });
          track.addEventListener("touchmove", function (e) { if (e.touches[0]) move(e.touches[0].clientX); }, { passive: true });
          track.addEventListener("touchend", end);
          track.addEventListener("mousedown", function (e) { if (e.button === 0) begin(e.clientX); });
          track.addEventListener("mousemove", function (e) { move(e.clientX); });
          track.addEventListener("mouseup", end);
          track.addEventListener("mouseleave", end);
        }
        track.addEventListener("click", function (e) { if (moved > 6) { e.preventDefault(); e.stopPropagation(); } }, true);

        track.addEventListener("scroll", sync, { passive: true });
        window.addEventListener("resize", sync);
        var centre = function () {
          if (!cloned) return;
          var h = halfOf();
          if (h > 20 && posOf(track) < h * 0.9) setPos(track, h);
        };
        window.addEventListener("load", function () { centre(); sync(); });
        if (cloned) {
          setPos(track, halfOf());
          /* the first measurement can land before the slides have their final width, so take the
             seam again once layout has settled — unless the reader has already moved the slider */
          window.setTimeout(function () { if (!touched) setPos(track, halfOf()); sync(); }, 900);
        }
        sync();

        /* autoplay: one slide every 8s, only while the block is on screen, never fighting the reader */
        var onScreen = false, hovering = false, lastTouch = 0;
        var touch = function () { lastTouch = Date.now(); };
        var tick = function () {
          if (!onScreen || hovering || down) return;
          touched = true;
          if (Date.now() - lastTouch < 8000) return;
          if (maxOf(track) <= 4) return;
          normalise();
          /* no end to reach: always the next slide, and the clone run makes it continuous */
          scrollTo(track, posOf(track) + stepWidth());
        };
        if (!reduce) {
          if (window.IntersectionObserver) {
            try {
              new IntersectionObserver(function (entries) {
                entries.forEach(function (en) { onScreen = en.isIntersecting; });
              }, { threshold: 0.35 }).observe(car);
            } catch (e) { onScreen = true; }
          } else { onScreen = true; }

          if (glides()) {
            /* the service tiles never come to rest between slides: one slide width every 8s,
               walked frame by frame, so the band glides instead of stepping. Hover, a drag or
               an arrow click holds it, and it picks the glide up again when the reader lets go. */
            var glideStart = Date.now(), glidePrev = null, glideStep = 0, glideN = 0;
            var glide = function (ts) {
              if (glidePrev === null) glidePrev = ts;
              var dt = Math.min(80, ts - glidePrev);
              glidePrev = ts;
              if (onScreen && !hovering && !down && !track.__raf &&
                  Date.now() - lastTouch > 900 && Date.now() - glideStart > 1100 &&
                  maxOf(track) > 4) {
                if (!glideStep || (++glideN % 180) === 0) glideStep = stepWidth();
                setPos(track, posOf(track) + (glideStep / 8000) * dt);
                normalise();
              }
              requestAnimationFrame(glide);
            };
            requestAnimationFrame(glide);
          } else {
            window.setInterval(tick, 8000);
          }
        }
        car.addEventListener("pointerenter", function () { hovering = true; snapNearest(); });
        track.addEventListener("pointerenter", function () { hovering = true; snapNearest(); });
        track.addEventListener("pointerleave", function () { hovering = false; });
        car.addEventListener("pointerleave", function () { hovering = false; });
        car.addEventListener("focusin", function () { hovering = true; });
        car.addEventListener("focusout", function () { hovering = false; });
        if (prev) prev.addEventListener("click", touch);
        if (next) next.addEventListener("click", touch);
        dotBtns.forEach(function (b) { b.addEventListener("click", touch); });
        track.addEventListener("pointerdown", touch);
        track.addEventListener("pointerup", touch);
        document.addEventListener("visibilitychange", function () { hovering = document.hidden; });
      } catch (err) { /* one broken slider must never stop the rest of the page */ }
    });
  })();

  /* everything below is cosmetic: if any of it throws, the page must still work */
  try {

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

  /* ---------------------------------------------------------- per-section entrances */
  (function () {
    var ents = [].slice.call(document.querySelectorAll("[data-ent]"));
    if (!ents.length) return;
    document.documentElement.classList.add("ent-ready");
    var easeOut = function (t) { return 1 - Math.pow(1 - t, 3); };
    var countUp = function (el) {
      var m = el.textContent.trim().match(/^(\d+)(\D*)$/);
      if (!m) return;
      var target = parseInt(m[1], 10), suffix = m[2], t0 = 0;
      if (!target || target < 2) return;
      el.textContent = "0" + suffix;
      var step = function (now) {
        if (!t0) t0 = now;
        var p = Math.min(1, (now - t0) / 1150);
        el.textContent = Math.round(easeOut(p) * target) + suffix;
        if (p < 1) window.requestAnimationFrame(step);
      };
      window.requestAnimationFrame(step);
    };
    var fire = function (el) {
      if (el.classList.contains("in")) return;
      el.classList.add("in");
      if (el.getAttribute("data-ent") === "numbers") {
        [].slice.call(el.querySelectorAll(".numbers__num")).forEach(function (n) {
          try { countUp(n); } catch (e) {}
        });
      }
    };
    if ("IntersectionObserver" in window && !reduce) {
      try {
        var io = new IntersectionObserver(function (entries) {
          entries.forEach(function (en) { if (en.isIntersecting) { fire(en.target); io.unobserve(en.target); } });
        }, { rootMargin: "0px 0px -8% 0px", threshold: 0.12 });
        ents.forEach(function (el) { io.observe(el); });
      } catch (e) { ents.forEach(fire); }
    } else {
      ents.forEach(fire);
    }
  })();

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

  /* ---------------------------------------------------------- sliders (self-contained, guarded) */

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
  /* ------------------------------------------------- work index: cursor-follow preview */
  (function () {
    var rows = document.querySelector(".rows");
    if (!rows) return;
    if (!(window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches)) return;
    var box = document.createElement("div");
    box.className = "prow-preview";
    var im = document.createElement("img");
    im.alt = "";
    box.appendChild(im);
    document.body.appendChild(box);
    var tx = 0, ty = 0, cx = 0, cy = 0, live = false, raf = null;
    var tick = function () {
      cx += (tx - cx) * 0.18;
      cy += (ty - cy) * 0.18;
      box.style.transform = "translate3d(" + Math.round(cx + 26) + "px," + Math.round(cy - 118) + "px,0)";
      raf = (live || Math.abs(tx - cx) > 0.4 || Math.abs(ty - cy) > 0.4) ? requestAnimationFrame(tick) : null;
    };
    var kick = function () { if (!raf) raf = requestAnimationFrame(tick); };
    var enter = function (e) {
      var src = e.currentTarget.getAttribute("data-preview");
      if (!src) return;
      if (im.getAttribute("src") !== src) im.setAttribute("src", src);
      cx = tx = e.clientX; cy = ty = e.clientY;
      live = true;
      box.classList.add("is-on");
      kick();
    };
    var move = function (e) { tx = e.clientX; ty = e.clientY; kick(); };
    var leave = function () { live = false; box.classList.remove("is-on"); };
    [].slice.call(rows.querySelectorAll(".prow")).forEach(function (row) {
      row.addEventListener("mouseenter", enter);
      row.addEventListener("mousemove", move);
      row.addEventListener("mouseleave", leave);
    });
  })();

  } catch (e) { /* non-critical features must never break the page */ }
})();
