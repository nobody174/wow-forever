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
  // "Your character": the class you last picked on Builds or Talent Calc, as a crest in the top bar.
  function chip() {
    var COL = { priest: "#E6E2D6", warlock: "#9482C9", mage: "#69CCF0", rogue: "#FFF569", druid: "#FF7D0A", shaman: "#4C8BFF", hunter: "#ABD473", paladin: "#F58CBA", warrior: "#C79C6E" };
    var id = null;
    try { id = localStorage.getItem("wf-my-class"); } catch (e) { /* private mode */ }
    var old = bar.querySelector(".me-chip");
    if (old) old.remove();
    if (!id || !COL[id]) return;
    var name = id.charAt(0).toUpperCase() + id.slice(1);
    var a = document.createElement("a");
    a.className = "me-chip"; a.style.setProperty("--own", COL[id]);
    a.href = "guides/" + id + ".html";
    a.title = "Your character: " + name + ". Opens your class page.";
    a.innerHTML = '<img src="https://wow.zamimg.com/images/wow/icons/large/classicon_' + id + '.jpg" alt="" width="28" height="28"><span>' + name + "</span>";
    var menuBtn = bar.querySelector(".menu-btn");
    bar.insertBefore(a, menuBtn || null);
  }
  chip();
  window.addEventListener("wf-my-class", chip);
  // Floating buttons (Saved builds, Shopping list) slide out of the way while the page scrolls. Wide screens get
  // them back when it stops. Phones and tablets, where they sit on top of the text, keep them away while you read
  // down; scrolling up, reaching the end or adding to the shopping list brings them back.
  var lastY = window.scrollY, awayTimer = 0;
  var narrow = window.matchMedia("(max-width:1280px),(max-height:640px)");
  function early() { document.body.classList.toggle("fab-early", window.scrollY < 260); }   // no floating button on top of the first screen
  function back() { document.body.classList.remove("fab-away"); }
  early();
  window.addEventListener("scroll", function () {
    var y = window.scrollY, moved = y - lastY; lastY = y; early();
    if (Math.abs(moved) < 6) return;
    clearTimeout(awayTimer);
    var atEnd = window.innerHeight + y >= document.documentElement.scrollHeight - 40;
    if (narrow.matches) { document.body.classList.toggle("fab-away", moved > 0 && !atEnd); return; }
    document.body.classList.add("fab-away");
    awayTimer = setTimeout(back, 350);
  }, { passive: true });
  document.addEventListener("click", function (e) { if (e.target.closest(".add-btn")) back(); });
  window.addEventListener("resize", measure);
  window.addEventListener("load", measure);
  window.addEventListener("scroll", solid, { passive: true });
  // Dropdown menus in the bar (Classes, Tools, More): a button that opens a panel of plain links, so they also work without this script.
  function dropdown(cm, panelSel, btnSel, alsoHere) {
    var cbtn = cm && cm.querySelector(btnSel);
    if (!cm || !cbtn) return;
    function links() { return Array.prototype.slice.call(cm.querySelectorAll(panelSel + " a")); }
    function isOpen() { return cm.classList.contains("open"); }
    function setMenu(open, focusBtn) {
      if (open === isOpen()) return;
      cm.classList.toggle("open", open);
      cbtn.setAttribute("aria-expanded", String(open));
      if (!open && focusBtn) cbtn.focus({ preventScroll: true });
    }
    var here = location.pathname.replace(/^.*\/wow-forever\//, "/").replace(/\/+$/, "");
    links().forEach(function (a) {
      if (a.pathname.replace(/^.*\/wow-forever\//, "/") === here) { a.setAttribute("aria-current", "page"); cbtn.classList.add("here"); }
    });
    if (alsoHere && alsoHere.test(location.pathname)) cbtn.classList.add("here");
    cbtn.addEventListener("click", function () { setMenu(!isOpen(), false); });
    cm.addEventListener("keydown", function (e) {
      var ls = links(), i = ls.indexOf(document.activeElement);
      if (e.target === cbtn && (e.key === "ArrowDown" || e.key === "ArrowUp")) { e.preventDefault(); setMenu(true, false); (e.key === "ArrowDown" ? ls[0] : ls[ls.length - 1]).focus(); return; }
      if (i < 0) return;
      var next = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: ls.length - 1 }[e.key];
      if (next == null) return;
      e.preventDefault();
      if (next < 0) { cbtn.focus(); return; }
      if (ls[next]) ls[next].focus();
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && isOpen()) { e.preventDefault(); setMenu(false, cm.contains(document.activeElement)); } });
    document.addEventListener("click", function (e) { if (isOpen() && !cm.contains(e.target)) setMenu(false, false); });
    cm.addEventListener("focusout", function (e) { if (isOpen() && e.relatedTarget && !cm.contains(e.relatedTarget)) setMenu(false, false); });
    // opening one menu closes the other
    cbtn.addEventListener("click", function () {
      Array.prototype.forEach.call(bar.querySelectorAll(".nav-classes.open,.nav-moredrop.open"), function (o) {
        if (o !== cm) { o.classList.remove("open"); var b = o.querySelector("button"); if (b) b.setAttribute("aria-expanded", "false"); }
      });
    });
  }
  dropdown(bar.querySelector(".nav-classes"), ".classes-menu", ".nav-classes-btn", /\/guides\//);
  Array.prototype.forEach.call(bar.querySelectorAll(".nav-moredrop"), function (d) { dropdown(d, ".more-menu", ".nav-more-btn", null); });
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
  close.addEventListener("click", function () { setMenu(false, false); set(false, true); });
  bar.querySelector(".menu-shade").addEventListener("click", function () { set(false, true); });
  nav.addEventListener("click", function (e) { if (e.target.closest("a")) set(false, false); });
  document.addEventListener("keydown", function (e) {
    if (e.defaultPrevented || !isOpen()) return;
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
