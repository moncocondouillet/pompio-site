/* Et Clac — petites animations. Aucun cookie, aucune requête externe.
   Tout reste lisible sans JavaScript ; le mouvement est coupé si le
   système demande de réduire les animations. */
(function () {
  "use strict";
  var root = document.documentElement;
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* En-tête : fond flouté dès qu’on défile */
  var top = document.querySelector(".top");
  function onScrollHeader() {
    if (top) top.classList.toggle("scrolled", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScrollHeader, { passive: true });
  onScrollHeader();

  if (calm) return;

  /* Apparition au défilement */
  var items = document.querySelectorAll(".reveal, .weights-bar");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add("in");
          io.unobserve(e.target);
        }
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.12 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("in"); });
  }

  /* Léger effet de profondeur sur les téléphones de l’ouverture */
  var visual = document.querySelector(".visual");
  if (visual) {
    var ticking = false;
    window.addEventListener("scroll", function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var y = Math.min(window.scrollY, 900);
        visual.style.setProperty("--py", (y * 0.12).toFixed(1));
        ticking = false;
      });
    }, { passive: true });
  }

  /* Le prix défile comme sur un afficheur de station */
  var price = document.querySelector("[data-count]");
  if (price) {
    var big = price.querySelector(".big");
    var sup = price.querySelector("sup");
    var end = parseInt(price.getAttribute("data-count"), 10); // millièmes d’euro
    var start = end + 140;
    var t0 = null;
    var dur = 1600;
    var fmt = function (v) {
      var s = String(v);
      big.textContent = s.charAt(0) + "," + s.slice(1, 3);
      sup.textContent = s.charAt(3);
    };
    fmt(start);
    setTimeout(function () {
      requestAnimationFrame(function step(ts) {
        if (t0 === null) t0 = ts;
        var p = Math.min((ts - t0) / dur, 1);
        var eased = 1 - Math.pow(1 - p, 4);
        fmt(Math.round(start - (start - end) * eased));
        if (p < 1) requestAnimationFrame(step);
      });
    }, 900);
  }

  /* Profondeur au défilement : chaque élément [data-parallax] reçoit --p,
     de -1 (sous l’écran) à 1 (au-dessus), que la feuille de style exploite. */
  var deep = document.querySelectorAll("[data-parallax]");
  if (deep.length) {
    var busy = false;
    var place = function () {
      var vh = window.innerHeight;
      deep.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        var p = ((r.top + r.height / 2) - vh / 2) / vh;
        el.style.setProperty("--p", Math.max(-1, Math.min(1, p)).toFixed(3));
      });
      busy = false;
    };
    window.addEventListener("scroll", function () {
      if (busy) return;
      busy = true;
      requestAnimationFrame(place);
    }, { passive: true });
    place();
  }
})();
