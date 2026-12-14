/* Testimonials carousel. Plain JavaScript, no libraries, no network requests.
 * Progressive enhancement: without this script the testimonials stay a
 * stacked list. All carousel styles hang off the .is-carousel class.
 * No auto-advance: the carousel only moves when the visitor asks it to.
 */
(function () {
  "use strict";

  var root = document.getElementById("testimonials");
  if (!root) return;
  var track = root.querySelector(".testimonials-track");
  if (!track) return;
  var slides = Array.prototype.slice.call(track.querySelectorAll(".testimonial"));
  if (slides.length < 2) return;

  var WIDE_QUERY = window.matchMedia("(min-width: 900px)");
  var SWIPE_THRESHOLD = 40; // px of horizontal travel needed for a swipe
  var FOCUSABLE = "a[href], button, input, select, textarea, [tabindex]";

  var index = 0;
  var perView = 1;

  /* Structure */
  root.classList.add("is-carousel");
  root.setAttribute("role", "region");
  root.setAttribute("aria-roledescription", "carousel");
  root.setAttribute("aria-label", "Testimonials");

  var viewport = document.createElement("div");
  viewport.className = "carousel-viewport";
  viewport.setAttribute("aria-live", "polite");
  track.parentNode.insertBefore(viewport, track);
  viewport.appendChild(track);

  var controls = document.createElement("div");
  controls.className = "carousel-controls";

  var prev = makeButton("carousel-prev", "Previous testimonial", "‹");
  var dots = document.createElement("div");
  dots.className = "carousel-dots";
  var next = makeButton("carousel-next", "Next testimonial", "›");

  controls.appendChild(prev);
  controls.appendChild(dots);
  controls.appendChild(next);
  root.appendChild(controls);

  function makeButton(className, label, text) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = className;
    b.setAttribute("aria-label", label);
    var span = document.createElement("span");
    span.setAttribute("aria-hidden", "true");
    span.textContent = text;
    b.appendChild(span);
    return b;
  }

  function positions() {
    return Math.max(1, slides.length - perView + 1);
  }

  function buildDots() {
    while (dots.firstChild) dots.removeChild(dots.firstChild);
    for (var i = 0; i < positions(); i++) {
      var d = document.createElement("button");
      d.type = "button";
      d.className = "carousel-dot";
      d.setAttribute("aria-label", "Show testimonial " + (i + 1));
      d.setAttribute("data-index", String(i));
      dots.appendChild(d);
    }
  }

  function setFocusable(slide, enabled) {
    var items = slide.querySelectorAll(FOCUSABLE);
    for (var i = 0; i < items.length; i++) {
      var el = items[i];
      if (enabled) {
        if (el.hasAttribute("data-carousel-tabindex")) {
          var orig = el.getAttribute("data-carousel-tabindex");
          if (orig === "") el.removeAttribute("tabindex");
          else el.setAttribute("tabindex", orig);
          el.removeAttribute("data-carousel-tabindex");
        }
      } else if (!el.hasAttribute("data-carousel-tabindex")) {
        el.setAttribute("data-carousel-tabindex", el.getAttribute("tabindex") || "");
        el.setAttribute("tabindex", "-1");
      }
    }
  }

  function render() {
    var offset = slides[index].offsetLeft - slides[0].offsetLeft;
    track.style.transform = "translateX(" + (-offset) + "px)";

    slides.forEach(function (slide, i) {
      var visible = i >= index && i < index + perView;
      if (visible) {
        slide.removeAttribute("aria-hidden");
        slide.inert = false;
      } else {
        slide.setAttribute("aria-hidden", "true");
        slide.inert = true;
      }
      setFocusable(slide, visible);
    });

    var ds = dots.children;
    for (var i = 0; i < ds.length; i++) {
      if (i === index) ds[i].setAttribute("aria-current", "true");
      else ds[i].removeAttribute("aria-current");
    }
  }

  function goTo(i) {
    var n = positions();
    index = ((i % n) + n) % n; // wrap around at both ends
    render();
  }

  function layout() {
    var newPerView = WIDE_QUERY.matches ? 2 : 1;
    if (newPerView !== perView || !dots.children.length) {
      perView = newPerView;
      root.setAttribute("data-per-view", String(perView));
      buildDots();
      if (index > positions() - 1) index = positions() - 1;
    }
    // Recalculate the offset without animating the jump.
    root.classList.add("is-resizing");
    render();
    void track.offsetWidth;
    root.classList.remove("is-resizing");
  }

  /* Events */
  prev.addEventListener("click", function () { goTo(index - 1); });
  next.addEventListener("click", function () { goTo(index + 1); });
  dots.addEventListener("click", function (e) {
    var t = e.target.closest ? e.target.closest(".carousel-dot") : null;
    if (t) goTo(parseInt(t.getAttribute("data-index"), 10));
  });

  root.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft" || e.key === "Left") {
      e.preventDefault();
      goTo(index - 1);
    } else if (e.key === "ArrowRight" || e.key === "Right") {
      e.preventDefault();
      goTo(index + 1);
    }
  });

  // Swipe. touch-action: pan-y in the CSS leaves vertical scrolling to the browser.
  var startX = null;
  var startY = 0;
  viewport.addEventListener("pointerdown", function (e) {
    if (e.pointerType === "mouse") return;
    startX = e.clientX;
    startY = e.clientY;
  });
  viewport.addEventListener("pointerup", function (e) {
    if (startX === null) return;
    var dx = e.clientX - startX;
    var dy = e.clientY - startY;
    startX = null;
    if (Math.abs(dx) >= SWIPE_THRESHOLD && Math.abs(dx) > Math.abs(dy)) {
      goTo(dx < 0 ? index + 1 : index - 1);
    }
  });
  viewport.addEventListener("pointercancel", function () { startX = null; });

  var resizeTimer = null;
  window.addEventListener("resize", function () {
    if (resizeTimer) window.clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(layout, 100);
  });
  if (WIDE_QUERY.addEventListener) WIDE_QUERY.addEventListener("change", layout);
  else if (WIDE_QUERY.addListener) WIDE_QUERY.addListener(layout);

  layout();
})();
