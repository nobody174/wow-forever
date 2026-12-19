/* PvP gear page: builds everything from the JSON named in #pvp[data-pvp], prices from data/pvp/prices.json. New class = new JSON file + tools/make_pvp_page.py. */
(function () {
  "use strict";
  var ICON = "https://wow.zamimg.com/images/wow/icons/large/";
  var root = document.getElementById("pvp");
  if (!root) return;
  var store = { get: function (k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } },
                set: function (k, v) { try { window.localStorage.setItem(k, v); } catch (e) { /* storage blocked: page still works */ } } };
  var D, P, KEY, FACTION = "Alliance", S = { bought: {}, marks: {} };
  var SET_SLOTS = ["Head", "Shoulders", "Chest", "Hands", "Legs", "Feet"];   // overridden by D.setSlots
  var horde = function () { return FACTION === "Horde"; };
  // Horde: an item or set may carry a "horde" object that overrides fields (name, metaforgeSlug, itemId, icon, stats, equip, bonuses).
  function V(x) { return horde() && x.horde ? Object.assign({}, x, x.horde) : x; }
  function nm(it) { return V(it).name; }
  function setName(st) { return V(st).name; }
  function who() { return D.specName === D.class ? "all " + D.class + " specs" : D.specName; }   // "Holy / Discipline", "all Warrior specs"
  function hordeReady() { return D.blueSet.pieces.concat(D.epicSet.pieces).every(function (i) { return !!i.horde; }) && !!D.blueSet.horde && !!D.epicSet.horde; }

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function num(n) { return Number(n).toLocaleString("en-US"); }
  function id(it) { return it.metaforgeSlug; }
  function load() {
    try { var o = JSON.parse(store.get(KEY) || "{}"); if (o && typeof o === "object") { S.bought = o.bought || {}; S.marks = o.marks || {}; } } catch (e) { /* ignore */ }
  }
  function save() { store.set(KEY, JSON.stringify(S)); }

  function iconFor(it) { return ICON + (V(it).icon || D.slotIcons[it.slot] || "inv_misc_questionmark") + ".jpg"; }

  function tooltip(it0, set0) {
    var it = V(it0), set = V(set0);
    var t = el("div", "pvp-tip pvp-" + it.quality);
    var h = el("div", "h"), im = el("img"); im.src = iconFor(it); im.width = 44; im.height = 44; im.loading = "eager"; im.alt = nm(it) + " icon";
    im.onerror = function () { var f = ICON + (D.slotIcons[it.slot] || "inv_misc_questionmark") + ".jpg"; im.onerror = null; if (im.src !== f) im.src = f; };
    var hd = el("div"); hd.appendChild(el("div", "nm", nm(it)));
    hd.appendChild(el("div", "sub", (it.quality === "epic" ? "Epic " : "Rare ") + it.slot + " " + D.armorType));
    h.appendChild(im); h.appendChild(hd); t.appendChild(h);
    t.appendChild(el("div", "sub", "Binds when picked up"));
    var r = el("div", "r"); r.appendChild(el("span", "", it.slot)); r.appendChild(el("span", "", D.armorType)); t.appendChild(r);
    var stats = it.stats || [["Stamina", it.stamina], ["Intellect", it.intellect], ["Strength", it.strength]].filter(function (x) { return x[1]; });
    if (!stats.length && it.armor != null) {
      t.appendChild(el("div", "", num(it.armor) + " Armor"));
      t.appendChild(el("div", "none", "Stats not available yet"));
    } else {
      if (it.armor != null) t.appendChild(el("div", "", num(it.armor) + " Armor"));
      stats.forEach(function (x) { t.appendChild(el("div", "", "+" + x[1] + " " + x[0])); });
      [].concat(it.equip || []).forEach(function (line) { t.appendChild(el("div", "eq", "Equip: " + line)); });
    }
    if (SET_SLOTS.indexOf(it.slot) >= 0) {
      var fold = el("details", "pvp-setfold");   // open on wide screens, closed on phones (a card is otherwise taller than the screen)
      if (window.matchMedia && window.matchMedia("(min-width: 601px)").matches) fold.open = true;
      fold.appendChild(el("summary", "set", setName(set) + " (0/" + SET_SLOTS.length + ")"));
      var ul = el("ul", "gr");
      set0.pieces.forEach(function (p) { if (SET_SLOTS.indexOf(p.slot) >= 0) ul.appendChild(el("li", "", nm(p))); });
      fold.appendChild(ul);
      var sb = el("div", "sb gr");
      set.bonuses.forEach(function (b) { sb.appendChild(el("div", "", "(" + b.pieces + ") Set: " + b.text)); });
      fold.appendChild(sb);
      t.appendChild(fold);
    }
    t.appendChild(el("div", "", "Classes: " + D.class));
    t.appendChild(el("div", "", "Requires Level " + it.requiredLevel));
    return t;
  }

  function card(it, set) {
    var w = el("article", "pvp-item"); w.setAttribute("data-id", id(it));
    w.appendChild(tooltip(it, set));
    var c = el("div", "pvp-cost");
    if (it.quality === "epic") {
      var a = el("span"); a.appendChild(el("b", "", num(it.honor))); a.appendChild(document.createTextNode(" Honor")); c.appendChild(a);
      c.appendChild(el("span", "pvp-rank", "Rank " + it.rank));
    } else {
      var b1 = el("span"); b1.appendChild(el("b", "", num(it.honor))); b1.appendChild(document.createTextNode(" Honor")); c.appendChild(b1);
      var b2 = el("span"); b2.appendChild(el("b", "", it.marks)); b2.appendChild(document.createTextNode(" Marks, " + it.battleground)); c.appendChild(b2);
    }
    w.appendChild(c);
    if (it.quality === "epic") {   // step 2 upgrades the blue piece of the same slot (plus a Seal when the data names it)
      var from = blue.filter(function (b) { return b.slot === it.slot; })[0];
      if (from) w.appendChild(el("p", "pvp-up", "Upgrades: " + nm(from) + (P.sealName ? " + " + P.sealName : "")));
    }
    var lk = el("div", "pvp-lk");
    var m = el("a", "", "View on Metaforge"); m.href = "https://metaforge.app/wow-forever/database/armor/" + V(it).metaforgeSlug;
    var q = el("a", "", "Wowhead search"); q.href = "https://www.wowhead.com/search?q=" + encodeURIComponent(nm(it));
    [m, q].forEach(function (a2) { a2.target = "_blank"; a2.rel = "noopener"; lk.appendChild(a2); });
    w.appendChild(lk);
    var lab = el("label", "pvp-bought"), cb = el("input"); cb.type = "checkbox"; cb.checked = !!S.bought[id(it)];
    cb.addEventListener("change", function () { if (cb.checked) S.bought[id(it)] = 1; else delete S.bought[id(it)]; save(); update(); });
    lab.appendChild(cb); lab.appendChild(el("span", "pvp-bt", "Bought")); w.appendChild(lab);
    if (cb.checked) w.classList.add("got");
    return w;
  }

  function sum(a, f) { return a.reduce(function (n, x) { return n + f(x); }, 0); }
  var blue, epic, bgNames;

  function update() {
    var all = blue.concat(epic);
    document.querySelectorAll(".pvp-item").forEach(function (n) { n.classList.toggle("got", !!S.bought[n.getAttribute("data-id")]); });
    var left = function (a) { return a.filter(function (i) { return !S.bought[id(i)]; }); };
    var bH = sum(blue, function (i) { return i.honor; }), eH = sum(epic, function (i) { return i.honor; });
    var rem = sum(left(all), function (i) { return i.honor; });
    set("sum-blue", num(bH) + " Honor + " + sum(blue, function (i) { return i.marks; }) + " Marks");
    set("sum-seal", num(eH) + " Honor");
    set("sum-all", num(bH + eH) + " Honor");
    set("sum-cap", num(P.honorCap) + " Honor");
    set("sum-rem", num(rem) + " Honor");
    var farm = 0;
    bgNames.forEach(function (bg, k) {
      var need = sum(left(blue).filter(function (i) { return i.battleground === bg; }), function (i) { return i.marks; });
      var tot = sum(blue.filter(function (i) { return i.battleground === bg; }), function (i) { return i.marks; });
      var have = Math.max(0, parseInt(S.marks[bg], 10) || 0), more = Math.max(0, need - have);
      farm += more;
      var slots = left(blue).filter(function (i) { return i.battleground === bg; }).map(function (i) { return i.slot; });
      set("bg-need-" + k, !need ? "Done: nothing left to buy here" : more ? more + " more Marks (" + slots.join(", ") + ")" : "Done: you have enough Marks here (" + have + " of " + need + ")");
      var bar = document.getElementById("bg-bar-" + k);
      if (bar) bar.style.width = (need ? Math.min(100, have / need * 100) : 100) + "%";
      set("bg-tot-" + k, tot + " Marks for the full set");
    });
    set("sum-marks", farm + " Marks");
    var ticked = all.filter(function (i) { return S.bought[id(i)]; }).length;
    var entered = bgNames.reduce(function (n, bg) { return n + Math.max(0, parseInt(S.marks[bg], 10) || 0); }, 0);
    set("sum-state", ticked || entered ? "Counting " + ticked + " of " + all.length + " items as bought and " + entered + " Marks entered." : "Nothing ticked or entered yet, so these are the full-set numbers.");
  }
  function set(i, t) { var e = document.getElementById(i); if (e) e.textContent = t; }

  function panel(title, subText) {
    var s = el("section", "pn"); s.style.setProperty("--c", D.color);
    s.appendChild(el("h2", "", title)); if (subText) s.appendChild(el("p", "sub", subText)); return s;
  }
  function sumBox(idv, label, warn) { var d = el("div", "pvp-sum" + (warn ? " warn" : "")); var b = el("b", "", "-"); b.id = idv; d.appendChild(b); d.appendChild(el("span", "", label)); return d; }

  function build() {
    document.title = D.title + " — WoW Forever";
    document.getElementById("pvp-h1").textContent = D.title;
    document.getElementById("pvp-tag").textContent = D.tagline.split(D.setName).join(V(D).setName);
    var hn = document.getElementById("pvp-horde"); if (hn) hn.textContent = FACTION + ": " + V(D).setName + " set, for " + who() + ". Prices are the same for both factions.";
    if (D.setSlots) SET_SLOTS = D.setSlots;
    blue = D.blueSet.pieces; epic = D.epicSet.pieces;
    blue.forEach(function (i) { var x = P.blue[i.slot] || {}; i.honor = x.honor; i.marks = x.marks; i.battleground = x.battleground; });
    epic.forEach(function (i) { var x = P.epic[i.slot] || {}; i.honor = x.honor; i.rank = x.rank; });
    bgNames = []; blue.forEach(function (i) { if (bgNames.indexOf(i.battleground) < 0) bgNames.push(i.battleground); });
    bgNames.sort(function (a, b) { return sum(blue.filter(function (i) { return i.battleground === a; }), function (i) { return i.marks; }) < sum(blue.filter(function (i) { return i.battleground === b; }), function (i) { return i.marks; }) ? 1 : -1; });
    var fb = el("div", "pvp-faction"); fb.setAttribute("role", "group"); fb.setAttribute("aria-label", "Faction");
    ["Alliance", "Horde"].forEach(function (f) {
      var b = el("button", "pvp-fbtn", f); b.type = "button"; b.setAttribute("aria-pressed", String(FACTION === f));
      if (f === "Horde" && !hordeReady()) b.disabled = true;
      b.addEventListener("click", function () { if (FACTION === f) return; FACTION = f; store.set("wf-pvp-faction", f); root.textContent = ""; build(); });
      fb.appendChild(b);
    });
    fb.appendChild(el("span", "pvp-fnote", hordeReady() ? "Showing: " + FACTION + " set, " + V(D).setName : "Horde data coming soon"));
    root.appendChild(fb);
    var extras = blue.filter(function (i) { return SET_SLOTS.indexOf(i.slot) < 0; });
    var exNote = extras.length ? " The totals include " + extras.map(function (i) { return i.slot.toLowerCase(); }).join(" and ") + " (" + sum(extras, function (i) { return i.marks; }) + " Marks, " + num(sum(extras, function (i) { return i.honor; })) + " Honor): not set pieces, buy them only if you want them." : "";
    var p = el("section", "pn"); p.style.setProperty("--c", D.color);
    p.appendChild(el("h2", "", "Totals"));
    p.appendChild(el("h3", "pvp-sumh", "Whole set (does not change)"));
    var g0 = el("div", "pvp-sums pvp-sums3");
    g0.appendChild(sumBox("sum-blue", "Blue set (Step 1)")); g0.appendChild(sumBox("sum-seal", "Epic set (Step 2)")); g0.appendChild(sumBox("sum-all", "Grand total"));
    p.appendChild(g0);
    p.appendChild(el("h3", "pvp-sumh", "Still to get (updates as you tick Bought)"));
    var g = el("div", "pvp-sums pvp-sums2");
    g.appendChild(sumBox("sum-rem", "Honor still to spend", true)); g.appendChild(sumBox("sum-marks", "Marks still to farm", true));
    p.appendChild(g);
    var stn = el("p", "pvp-totnote"); stn.id = "sum-state"; p.appendChild(stn);
    var capn = el("p", "pvp-totnote"); capn.appendChild(document.createTextNode("Honor cap: you can hold at most ")); var cb2 = el("b", "", "-"); cb2.id = "sum-cap"; capn.appendChild(cb2); capn.appendChild(document.createTextNode(" at once, so spend it as you go. "));
    if (exNote) capn.appendChild(document.createTextNode(exNote.trim()));
    p.appendChild(capn);
    var sv = el("div", "pvp-saved"); sv.appendChild(el("span", "", "Your ticks and Marks are saved on this device only."));
    var rb = el("button", "pvp-reset", "Reset ticks and Marks"); rb.type = "button";
    var ask = el("span", "pvp-ask"); ask.hidden = true; ask.setAttribute("role", "group"); ask.setAttribute("aria-label", "Confirm reset");
    ask.appendChild(el("span", "", "Clear all ticks and Marks on this page?"));
    var yes = el("button", "pvp-reset pvp-yes", "Yes, clear"); yes.type = "button";
    var no = el("button", "pvp-reset", "Keep them"); no.type = "button";
    rb.addEventListener("click", function () { rb.hidden = true; ask.hidden = false; no.focus(); });
    no.addEventListener("click", function () { ask.hidden = true; rb.hidden = false; rb.focus(); });
    yes.addEventListener("click", function () { S.bought = {}; S.marks = {}; save(); root.textContent = ""; build(); });
    ask.appendChild(yes); ask.appendChild(no);
    sv.appendChild(rb); sv.appendChild(ask); p.appendChild(sv);
    root.appendChild(p);

    var m = panel("Marks to farm", "Marks are per battleground. Type how many you hold in each.");
    var bgs = el("div", "pvp-bgs");
    bgNames.forEach(function (bg, k) {
      var c = el("div", "pvp-bgc"); c.appendChild(el("b", "", bg));
      var s1 = el("small"); s1.id = "bg-tot-" + k; c.appendChild(s1);
      var hv = el("label", "pvp-have"); hv.appendChild(document.createTextNode("I have "));
      var inp = el("input"); inp.type = "number"; inp.min = "0"; inp.inputMode = "numeric"; inp.setAttribute("aria-label", "Marks I have, " + bg);
      inp.value = S.marks[bg] || ""; inp.placeholder = "0";
      inp.addEventListener("input", function () { S.marks[bg] = inp.value; save(); update(); });
      hv.appendChild(inp); c.appendChild(hv);
      var bar = el("div", "pvp-bar"), fill = el("i"); fill.id = "bg-bar-" + k; bar.appendChild(fill); c.appendChild(bar);
      var s2 = el("small"); s2.id = "bg-need-" + k; c.appendChild(s2); bgs.appendChild(c);
    });
    m.appendChild(bgs); root.appendChild(m);

    var s1p = panel("Step 1: blue set", setName(D.blueSet) + " (" + FACTION + ", for " + who() + "). Honor plus Marks. " + D.blueSet.note + ".");
    var g1 = el("div", "pvp-grid"); blue.forEach(function (i) { g1.appendChild(card(i, D.blueSet)); }); s1p.appendChild(g1); root.appendChild(s1p);
    var s2p = panel("Step 2: epic set", setName(D.epicSet) + " (" + FACTION + ", for " + who() + "). Honor plus PvP rank: the rank is the PvP rank you must have reached before you can buy that piece. " + D.epicSet.note + ".");
    var g2 = el("div", "pvp-grid"); epic.forEach(function (i) { g2.appendChild(card(i, D.epicSet)); }); s2p.appendChild(g2); root.appendChild(s2p);

    var cp = panel("Set bonuses", "What each set gives at 2, 3, 4 and 6 pieces worn. Wrist and waist do not count.");
    cp.appendChild(el("p", "pvp-warn", "Rare and epic pieces do not count toward the same set bonus, so upgrading can cost you the blue set bonus. Wrist and waist never count toward a set."));
    var tw = el("div", "pvp-tablewrap"), tb = el("table", "pvp-cmp"), tr = el("tr");
    [setName(D.blueSet), setName(D.epicSet)].forEach(function (h) { var th = el("th", "", h); th.scope = "col"; tr.appendChild(th); });
    var th0 = el("thead"); th0.appendChild(tr); tb.appendChild(th0);
    var body = el("tbody"), row = el("tr");
    [D.blueSet, D.epicSet].forEach(function (st) {
      var td = el("td"), ul = el("ul", "pvp-bl");
      V(st).bonuses.forEach(function (b) { var li = el("li"); li.appendChild(el("b", "", b.pieces + " pieces: ")); li.appendChild(document.createTextNode(b.text)); ul.appendChild(li); });
      td.appendChild(ul); row.appendChild(td);
    });
    body.appendChild(row); tb.appendChild(body); tw.appendChild(tb); cp.appendChild(tw); root.appendChild(cp);

    var ft = el("p", "foot", "Data checked " + D.dataCheckedAt + " against the Metaforge Forever database. Stats and item levels can change with Blizzard patches: verify in game.");
    root.appendChild(ft);
    update();
  }

  // Background art: only files listed in data/pvp/backgrounds.json are requested (no 404s). pvp-<class>.webp wins over pvp-default.webp.
  function background(cls) {
    var banner = document.querySelector(".pvp .banner"); if (!banner) return;
    fetch("data/pvp/backgrounds.json").then(function (r) { return r.ok ? r.json() : { files: [] }; }).catch(function () { return { files: [] }; }).then(function (m) {
      var have = (m && m.files) || [], url = ["pvp-" + cls + ".webp", "pvp-default.webp"].filter(function (f) { return have.indexOf(f) >= 0; })[0];
      if (!url) return;
      var im = new Image();
      im.onload = function () { banner.style.setProperty("--pvp-art", 'url("assets/bg/' + url + '")'); banner.classList.add("pvp-art"); };
      im.src = "assets/bg/" + url;
    });
  }

  var getJSON = function (u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error(u + " " + r.status); return r.json(); }); };
  Promise.all([getJSON(root.getAttribute("data-pvp")), getJSON(root.getAttribute("data-prices") || "data/pvp/prices.json")]).then(function (a) {
    D = a[0]; P = a[1]; var f = store.get("wf-pvp-faction"); if (f === "Horde") FACTION = "Horde"; if (FACTION === "Horde" && !hordeReady()) FACTION = "Alliance"; KEY = "wf-pvp-" + D.specKey + "-v1"; load(); root.textContent = ""; build(); background(D.classKey);
  }).catch(function () { root.textContent = "Could not load the gear data. Reload the page."; });
})();
