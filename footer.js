/* Shared site footer: What's new (with a glowing "new" rune), Coming next, and the Discord ideas channel.
   Content comes from news.json; load this file with `defer` on every page. */
(function () {
  "use strict";
  var SEEN_KEY = "wf-news-seen";
  var DISCORD = "https://discord.gg/Yh2sTMZksq";
  var css = ".site-foot{position:relative;margin-top:40px;padding:30px 16px calc(24px + env(safe-area-inset-bottom,0px));text-align:center;font:14px/1.5 var(--sans);color:var(--muted);" +
      "background:var(--noise),linear-gradient(180deg,var(--stone-600) 0,var(--stone-700) 10px,var(--stone-800) 11px,var(--stone-900) 100%);border-top:2px solid var(--bronze-500);" +
      "box-shadow:inset 0 1px 0 rgba(var(--gold-rgb),.3),inset 0 11px 0 -10px var(--abyss),0 -6px 18px rgba(var(--abyss-rgb),.6)}" +
    ".site-foot::before{content:'';position:absolute;left:50%;top:-8px;width:12px;height:12px;margin-left:-7px;transform:rotate(45deg);background:var(--stone-700);border:1px solid var(--gold-400);box-shadow:0 0 10px var(--rune-glow)}" +
    ".site-foot .foot-word{display:inline-flex;align-items:center;min-height:44px;margin:0;font:700 22px/1.3 var(--display);color:var(--gold-300);text-shadow:0 2px 0 var(--abyss)}" +
    ".site-foot nav{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 28px;max-width:640px;margin:0 auto 12px;padding-top:8px;border-top:1px solid var(--bronze-700)}" +
    ".site-foot nav a{display:inline-flex;align-items:center;gap:9px;min-height:44px;font:400 15px/1.2 var(--serif);letter-spacing:.1em;color:var(--vellum)}" +
    ".site-foot a{color:var(--gold-300);text-decoration:none}.site-foot a:hover{color:var(--gold-300);text-decoration:underline;text-underline-offset:4px}" +
    ".site-foot .new{display:inline-block;width:8px;height:8px;transform:rotate(45deg);background:var(--gold-300);box-shadow:0 0 8px 2px var(--rune-glow),0 0 4px var(--gold-300);animation:rune 2.4s ease-in-out infinite}" +
    "@keyframes rune{50%{box-shadow:0 0 14px 4px var(--rune-glow),0 0 6px var(--gold-300)}}" +
    "@media (prefers-reduced-motion:reduce){.site-foot .new{animation:none}}" +
    ".site-foot small{display:block;font-size:12.5px}" +
    "@media (max-width:820px){body:has(.ts-fab,.list-fab) .site-foot{padding-bottom:calc(86px + env(safe-area-inset-bottom,0px))}}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
  var f = document.createElement("footer");
  f.className = "site-foot";
  f.innerHTML = '<a class="foot-word" href="index.html">Road to Forever</a><nav aria-label="Site news"><a href="news.html" id="foot-news">News</a><a href="news.html#next">Coming next</a>' +
    '<a href="' + DISCORD + '" target="_blank" rel="noopener" id="foot-idea">Send an idea or report a bug (Discord)</a></nav>' +
    "<small>Road to Forever is a fan site for WoW Forever, not made by or affiliated with Blizzard.</small>";
  document.body.appendChild(f);
  // Pages with a fixed bottom tray (Addons downloads, Macros export): keep the footer above it.
  function clearTrays() {
    var h = 0;
    document.querySelectorAll(".tray, .xtray").forEach(function (t) {
      var cs = getComputedStyle(t), r = t.getBoundingClientRect();
      if (cs.position === "fixed" && cs.visibility !== "hidden" && r.top < innerHeight) h = Math.max(h, innerHeight - r.top);
    });
    f.style.marginBottom = h ? h + "px" : "";
  }
  clearTrays();
  window.addEventListener("resize", clearTrays);
  document.addEventListener("click", function () { setTimeout(clearTrays, 350); });
  fetch("news.json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (!j) return;
    if (j.discord) document.getElementById("foot-idea").href = j.discord;
    var latest = j.news && j.news[0] && j.news[0].date, seen = null;
    try { seen = localStorage.getItem(SEEN_KEY); } catch (e) { /* blocked */ }
    if (latest && seen !== latest && !/news\.html$/.test(location.pathname)) {
      var a = document.getElementById("foot-news");
      a.insertAdjacentHTML("beforeend", '<span class="new" title="New since your last visit"></span>');
      a.setAttribute("aria-label", "What’s new (new since your last visit)");
    }
  }).catch(function () { /* footer still works without the dot */ });
})();
