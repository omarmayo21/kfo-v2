/* KFO featured projects band, direction B: a slow glide, a sliver that takes the lead on hover. */
(function () {
  "use strict";
  var rail = document.querySelector("[data-fb2]");
  if (!rail) return;
  var slides = [].slice.call(rail.querySelectorAll(".fb2__slide"));
  var n = slides.length;
  if (!n) return;

  var GAP = 6, PEEK = 92, MAXPEEK = 2;
  var CYCLE = 8000;          /* one project per 8s, same pace as the tiles band */
  var SETTLE = 300, STEP = 420;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var lead = 0, t = 0, hovering = false, lastTouch = 0, onScreen = true, born = Date.now();
  var anim = null, prevTs = null, lastPromote = 0;

  function mainW() { return Math.max(240, rail.clientWidth - MAXPEEK * (PEEK + GAP)); }

  /* width vector for a whole composition at progress tt between lead and lead+1 */
  function compose(l, tt) {
    var w = [], mw = mainW(), a = l % n, b = (l + 1) % n, c = (l + 2) % n, d = (l + 3) % n;
    for (var k = 0; k < n; k++) w[k] = 0;
    if (tt <= 0) {
      w[a] = mw;
      if (n > 1) w[b] = PEEK;
      if (n > 2) w[c] = PEEK;
      return w;
    }
    w[a] = Math.max(0, mw * (1 - tt));
    if (n > 1) w[b] = PEEK + (mw - PEEK) * tt;
    if (n > 2) w[c] = PEEK;
    if (n > 3) w[d] = PEEK * tt;
    return w;
  }

  function metaOpacity(l, tt) {
    var o = [], a = l % n, b = (l + 1) % n;
    for (var k = 0; k < n; k++) o[k] = 0;
    if (tt <= 0) { o[a] = 1; return o; }
    o[a] = Math.max(0, 1 - tt * 4);
    if (n > 1) o[b] = Math.max(0, (tt - 0.9) / 0.1);
    return o;
  }

  function apply(w, op) {
    var mw = mainW(), span = Math.max(1, mw - PEEK);
    for (var i = 0; i < n; i++) {
      var s = slides[i], wi = w[i];
      s.style.width = wi + "px";
      s.style.visibility = wi > 0.5 ? "" : "hidden";
      var f = Math.max(0, Math.min(1, (wi - PEEK) / span));
      var shade = s.querySelector(".fb2__shade"), scrim = s.querySelector(".fb2__scrim");
      if (shade) shade.style.opacity = String(1 - f);
      if (scrim) scrim.style.opacity = String(f);
      s.classList.toggle("is-main", wi >= mw - 1);
      s.classList.toggle("is-peek", wi > 1 && wi < mw - 1);
      var meta = s.querySelector(".fb2__meta");
      if (meta) meta.style.opacity = String(op[i]);
      var hit = s.querySelector(".fb2__hit");
      if (hit) hit.tabIndex = wi >= mw - 1 ? 0 : -1;
    }
  }

  function paint(l, tt) { apply(compose(l, tt), metaOpacity(l, tt)); }

  function morphTo(l, dur) {
    var from = slides.map(function (s) { return parseFloat(s.style.width) || 0; });
    var to = compose(l, 0);
    anim = { from: from, to: to, start: performance.now(), dur: dur || STEP, lead: l % n };
    t = 0;
  }

  function frame(ts) {
    var dt = prevTs === null ? 16 : Math.min(90, ts - prevTs);
    prevTs = ts;

    if (anim) {
      var p = Math.min(1, (ts - anim.start) / anim.dur);
      var e = p < 0.5 ? 2 * p * p : -1 + (4 - 2 * p) * p;
      var w = [], o = [], mw = mainW();
      for (var i = 0; i < n; i++) {
        w[i] = anim.from[i] + (anim.to[i] - anim.from[i]) * e;
        o[i] = w[i] >= mw - 1 ? 1 : Math.max(0, (w[i] - PEEK) / Math.max(1, mw - PEEK));
      }
      apply(w, o);
      if (p >= 1) { lead = anim.lead; t = 0; anim = null; paint(lead, 0); }
    } else if (!reduce && !hovering && onScreen && Date.now() - lastTouch > 900 && Date.now() - born > 1100) {
      t += dt / CYCLE;
      if (t >= 1) { lead = (lead + 1) % n; t = 0; }
      paint(lead, t);
    }
    window.requestAnimationFrame(frame);
  }

  rail.addEventListener("pointerenter", function (e) {
    hovering = true;
    if (anim) return;
    var near = t > 0.5 ? (lead + 1) % n : lead;
    morphTo(near, SETTLE);
  });
  rail.addEventListener("pointerleave", function () {
    hovering = false;
    if (!anim) { t = 0; paint(lead, 0); }
  });

  slides.forEach(function (s, i) {
    s.addEventListener("mouseenter", function () {
      var mw = mainW();
      var w = parseFloat(s.style.width) || 0;
      if (w >= mw - 1) return;            /* already the lead */
      if (i === lead) return;
      if (Date.now() - lastPromote < 900) return;   /* one handover per gesture */
      lastPromote = Date.now();
      lead = i; t = 0; morphTo(i, STEP);
    });
  });

  rail.addEventListener("click", function (e) {
    var b = e.target.closest("[data-fb2-next],[data-fb2-prev]");
    if (!b) return;
    e.preventDefault();
    e.stopPropagation();
    lastTouch = Date.now();
    var l = (lead + (b.hasAttribute("data-fb2-next") ? 1 : -1) + n) % n;
    lead = l; t = 0; morphTo(l, STEP);
  });

  if (window.IntersectionObserver) {
    try {
      new IntersectionObserver(function (en) {
        en.forEach(function (x) { onScreen = x.isIntersecting; });
      }, { threshold: 0.25 }).observe(rail);
    } catch (err) { onScreen = true; }
  }

  paint(0, 0);
  window.requestAnimationFrame(frame);
})();
