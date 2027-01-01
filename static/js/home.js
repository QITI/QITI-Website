/* Homepage behaviour: the research timeline carousel and the "Enlarge figure" view.
   Without JavaScript the timeline is still a swipeable row of stories with year links,
   and "Enlarge" opens the figure itself. */
(function () {
  "use strict";

  /* ---------- research timeline ---------- */
  document.querySelectorAll("[data-tl]").forEach(function (tl) {
    var view = tl.querySelector(".qiti-tl-view");
    var slides = Array.prototype.slice.call(tl.querySelectorAll(".qiti-tl-slide"));
    var years = Array.prototype.slice.call(tl.querySelectorAll(".qiti-tl-year"));
    var prev = tl.querySelector("[data-tl-prev]");
    var next = tl.querySelector("[data-tl-next]");
    var status = tl.querySelector("[data-tl-status]");
    if (!view || !slides.length) return;
    tl.classList.add("is-ready");
    var current = -1;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    function yearOf(i) {
      for (var k = years.length - 1; k >= 0; k--) {
        if (i >= +years[k].dataset.first) return k;
      }
      return 0;
    }

    function update(i) {
      if (i === current) return;
      current = i;
      var k = yearOf(i), y = years[k];
      years.forEach(function (a, j) {
        if (j === k) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
      });
      slides.forEach(function (s, j) {
        s.setAttribute("aria-hidden", j === i ? "false" : "true");
        s.querySelectorAll("a").forEach(function (a) { a.tabIndex = j === i ? 0 : -1; });
      });
      if (y) {
        var n = +y.dataset.count, m = i - (+y.dataset.first) + 1;
        status.textContent = y.querySelector(".qiti-tl-yr").textContent + ", story " + m + " of " + n;
        // keep the selected year visible in the year row on narrow screens
        var row = y.closest("ol");
        if (row && row.scrollWidth > row.clientWidth) {
          row.scrollTo({ left: y.parentNode.offsetLeft - 16, behavior: reduce ? "auto" : "smooth" });
        }
      }
      prev.disabled = i === 0;
      next.disabled = i === slides.length - 1;
    }

    function go(i) {
      i = Math.max(0, Math.min(slides.length - 1, i));
      view.scrollTo({ left: slides[i].offsetLeft - slides[0].offsetLeft, behavior: reduce ? "auto" : "smooth" });
      update(i);
    }

    var t;
    view.addEventListener("scroll", function () {
      clearTimeout(t);
      t = setTimeout(function () {
        var w = slides[0].getBoundingClientRect().width || 1;
        update(Math.round(view.scrollLeft / w));
      }, 60);
    }, { passive: true });

    prev.addEventListener("click", function () { go(current - 1); });
    next.addEventListener("click", function () { go(current + 1); });

    view.addEventListener("keydown", function (e) {
      if (e.target !== view) return;
      if (e.key === "ArrowRight") { e.preventDefault(); go(current + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); go(current - 1); }
      else if (e.key === "Home") { e.preventDefault(); go(0); }
      else if (e.key === "End") { e.preventDefault(); go(slides.length - 1); }
    });

    years.forEach(function (a, k) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        go(+a.dataset.first);
      });
      a.addEventListener("keydown", function (e) {
        var to = null;
        if (e.key === "ArrowRight") to = Math.min(years.length - 1, k + 1);
        else if (e.key === "ArrowLeft") to = Math.max(0, k - 1);
        if (to !== null) { e.preventDefault(); years[to].focus(); go(+years[to].dataset.first); }
      });
    });

    window.addEventListener("resize", function () {
      var i = current; current = -1;
      view.scrollTo({ left: slides[i].offsetLeft - slides[0].offsetLeft });
      update(i);
    });

    update(0);
  });

  /* ---------- "Enlarge figure" ---------- */
  var dlg = document.querySelector("[data-zoom-dialog]");
  if (dlg && typeof dlg.showModal === "function") {
    var img = dlg.querySelector(".qiti-zoom-img");
    var title = dlg.querySelector(".qiti-zoom-title");
    var paper = dlg.querySelector("[data-zoom-paper]");
    var opener = null;
    document.querySelectorAll("[data-zoom]").forEach(function (a) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        opener = a;
        img.src = a.getAttribute("href");
        img.alt = "Figure: " + a.dataset.zoomTitle;
        title.textContent = a.dataset.zoomTitle;
        if (a.dataset.zoomUrl) { paper.href = a.dataset.zoomUrl; paper.hidden = false; } else { paper.hidden = true; }
        dlg.showModal();
      });
    });
    dlg.querySelector("[data-zoom-close]").addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });   // click outside the figure
    dlg.addEventListener("close", function () { if (opener) opener.focus(); });
  }
})();
