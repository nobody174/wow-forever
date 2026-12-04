/* The phone menu: the top bar's links as a drawer from the left. Markup is in every page's top bar, styles come from
   tools/sync_topbar.py. */
(function () {
  "use strict";
  var bar = document.querySelector(".topbar");
  if (!bar) return;
  var btn = bar.querySelector(".menu-btn"), nav = bar.querySelector("nav"), close = nav && nav.querySelector(".menu-close");
  var phone = window.matchMedia("(max-width:700px)");
  function measure() { document.documentElement.style.setProperty("--topbar-h", bar.offsetHeight + "px"); }
  function solid() { bar.classList.toggle("scrolled", window.scrollY > 20); }
  measure(); solid();
  window.addEventListener("resize", measure);
  window.addEventListener("load", measure);
  window.addEventListener("scroll", solid, { passive: true });
  if (!btn || !close) return;
  function isOpen() { return bar.classList.contains("menu-open"); }
  function set(open, giveFocusBack) {
    if (open === isOpen()) return;
    bar.classList.toggle("menu-open", open);
    document.documentElement.classList.toggle("menu-lock", open);
    btn.setAttribute("aria-expanded", String(open));
    if (open) { nav.setAttribute("role", "dialog"); nav.setAttribute("aria-modal", "true"); }
    else { nav.removeAttribute("role"); nav.removeAttribute("aria-modal"); }
    if (open) close.focus({ preventScroll: true });
    else if (giveFocusBack) btn.focus({ preventScroll: true });
  }
  btn.addEventListener("click", function () { set(!isOpen(), true); });
  close.addEventListener("click", function () { set(false, true); });
  bar.querySelector(".menu-shade").addEventListener("click", function () { set(false, true); });
  nav.addEventListener("click", function (e) { if (e.target.closest("a")) set(false, false); });
  document.addEventListener("keydown", function (e) {
    if (!isOpen()) return;
    if (e.key === "Escape") { e.preventDefault(); set(false, true); return; }
    if (e.key !== "Tab") return;
    // Tab stays inside the drawer while it is open.
    var items = nav.querySelectorAll("button, a"), first = items[0], last = items[items.length - 1];
    if (e.shiftKey && (document.activeElement === first || !nav.contains(document.activeElement))) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && (document.activeElement === last || !nav.contains(document.activeElement))) { e.preventDefault(); first.focus(); }
  });
  function widened() { if (!phone.matches) set(false, false); }
  if (phone.addEventListener) phone.addEventListener("change", widened);
  window.addEventListener("pageshow", function () { set(false, false); });
})();
