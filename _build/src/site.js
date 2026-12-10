(function () {
  "use strict";

  var doc = document.documentElement;
  doc.classList.add("js");

  /* ---- header state ---- */
  var hdr = document.querySelector(".hdr");
  if (hdr) {
    var solidAt = hdr.classList.contains("on-hero") ? window.innerHeight * 0.72 : 8;
    var setHdr = function () {
      if (window.scrollY > solidAt) hdr.classList.add("is-solid");
      else hdr.classList.remove("is-solid");
    };
    setHdr();
    window.addEventListener("scroll", setHdr, { passive: true });
    window.addEventListener("resize", function () {
      solidAt = hdr.classList.contains("on-hero") ? window.innerHeight * 0.72 : 8;
      setHdr();
    });
  }

  /* ---- mobile menu ---- */
  var mnav = document.querySelector(".mnav");
  var burger = document.querySelector(".burger");
  var closeBtn = document.querySelector(".mnav__close");
  function openMenu() {
    if (!mnav) return;
    mnav.classList.add("is-open");
    if (burger) burger.setAttribute("aria-expanded", "true");
    document.body.style.overflow = "hidden";
  }
  function closeMenu() {
    if (!mnav) return;
    mnav.classList.remove("is-open");
    if (burger) burger.setAttribute("aria-expanded", "false");
    document.body.style.overflow = "";
  }
  if (burger) burger.addEventListener("click", openMenu);
  if (closeBtn) closeBtn.addEventListener("click", closeMenu);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeMenu();
  });

  /* ---- reveal on scroll ---- */
  var targets = document.querySelectorAll("[data-reveal]");
  if ("IntersectionObserver" in window && targets.length) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.add("is-in");
            io.unobserve(en.target);
          }
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.05 }
    );
    targets.forEach(function (t) { io.observe(t); });
  } else {
    targets.forEach(function (t) { t.classList.add("is-in"); });
  }

  /* ---- sector hover peek ---- */
  var peek = document.querySelector(".hover-peek");
  var rows = document.querySelectorAll("[data-peek]");
  if (peek && rows.length && window.matchMedia("(hover: hover) and (min-width: 900px)").matches) {
    var img = peek.querySelector("img");
    var raf = null, px = 0, py = 0;
    rows.forEach(function (row) {
      row.addEventListener("mouseenter", function () {
        var src = row.getAttribute("data-peek");
        if (src && img.getAttribute("src") !== src) img.setAttribute("src", src);
        peek.classList.add("is-on");
      });
      row.addEventListener("mouseleave", function () { peek.classList.remove("is-on"); });
      row.addEventListener("mousemove", function (e) {
        px = e.clientX; py = e.clientY;
        if (raf) return;
        raf = requestAnimationFrame(function () {
          peek.style.left = px + "px";
          peek.style.top = py + "px";
          raf = null;
        });
      });
    });
  }

  /* ---- work filters ---- */
  var chips = document.querySelectorAll("[data-filter]");
  var cards = document.querySelectorAll("[data-sector]");
  var empty = document.querySelector(".empty");
  if (chips.length && cards.length) {
    var apply = function (sector) {
      var shown = 0;
      cards.forEach(function (c) {
        var on = sector === "all" || c.getAttribute("data-sector") === sector;
        c.style.display = on ? "" : "none";
        if (on) shown++;
      });
      if (empty) empty.hidden = shown !== 0;
      chips.forEach(function (b) {
        b.classList.toggle("is-on", b.getAttribute("data-filter") === sector);
        b.setAttribute("aria-pressed", b.getAttribute("data-filter") === sector ? "true" : "false");
      });
    };
    chips.forEach(function (b) {
      b.addEventListener("click", function () {
        var s = b.getAttribute("data-filter");
        apply(s);
        var url = new URL(window.location.href);
        if (s === "all") url.searchParams.delete("sector");
        else url.searchParams.set("sector", s);
        history.replaceState(null, "", url);
      });
    });
    var initial = new URL(window.location.href).searchParams.get("sector");
    if (initial && document.querySelector('[data-filter="' + initial + '"]')) apply(initial);
  }
})();
