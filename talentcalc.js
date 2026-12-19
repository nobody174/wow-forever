/* =============================================================================
   Shared WoW Forever talent calculator (talents.html + builds.html).

   Data: Wowhead publishes its Forever talent data as a script that calls
   WH.setPageData("wow.talentCalcClassic.classicplus.data", {...}). A plain
   <script> tag is not blocked by CORS, so we provide a tiny WH shim and let the
   script hand us the data. Format per tree id:
     { talentId: { id, row, col, icon, name, ranks[], descriptions{1..n},
                   requires[{id,qty}], requiredPoints } }

   API:
     TalentCalc.CLASSES            class list (id, name, color, trees)
     TalentCalc.load()             Promise -> raw data (loaded once, cached)
     TalentCalc.mount(el, opts)    render a calculator into el, returns an instance
       opts.cls        class id ("mage")
       opts.code       share code "<t1>-<t2>-<t3>" (digits per talent)
       opts.preset     [[talentName, rank], ...] (used when no code is given)
       opts.compact    true = the builds page view: its own bar on top, no ledger, paintings load when in view
       opts.onChange   function(instance) after every point change
       opts.saveName   default name offered by the "Save build" button
       opts.world      true = the page follows the build: body[data-class][data-spec] (spec with most points)
     instance.encode() "<class>/<code>"   instance.reset()   instance.setCode(code)
     instance.link()   "<class>/<code>~<hash>" (what every link we hand out uses)
     instance.split() [pts, pts, pts]      instance.mainTree()   instance.total()
     instance.level()  build level of the points (counts the Talented perk when on)
     TalentCalc.talented() / setTalented(on) / mountTalentedSwitch(el)   the +5 points switch
     TalentCalc.presetCode(raw, cls, preset) -> "<class>/<code>" or ""
     TalentCalc.treeHash(raw, cls)   4-char check of the class's talent names
     TalentCalc.hashFor(cls)         same, from the data already loaded ("" if none)
     TalentCalc.cleanCode(code)      code with any "~<hash>" removed (link readers)
   The ~hash (ADDON_PLAN.md 13.3) lets the Road to Forever addon refuse a link
   made from different talent trees than the game has. Talents.lua computes the
   identical hash; addon/tests/run_tests.py runs both on one fixture.
   A "Save build" button is added to the bar when talentsaved.js is on the page.
   ============================================================================= */
(function () {
  "use strict";

  var DATA_URL = "https://nether.wowhead.com/forever/data/talents-classic";
  var ICON = "https://wow.zamimg.com/images/wow/icons/large/";
  var MAX_POINTS = 51;

  // The "Talented" legacy perk (5 ranks): talent points start at level 10 - rank
  // instead of level 10, so the build level of N points is N + 9 - rank. Five
  // ranks = 5 extra points at any level below the 51-point cap. One setting for
  // the whole site (localStorage wf-talented: "5" or absent), shared by every
  // calculator on the page; the switch itself is TalentCalc.mountTalentedSwitch.
  var TALENTED_KEY = "wf-talented", TALENTED_RANK = 5;
  var talented = false;
  try { talented = localStorage.getItem(TALENTED_KEY) === "5"; } catch (e) { /* private mode */ }
  var instances = [];
  function perkRank() { return talented ? TALENTED_RANK : 0; }
  function levelFor(points) { return points ? points + 9 - perkRank() : 0; }
  function setTalented(on) {
    talented = !!on;
    try { if (talented) localStorage.setItem(TALENTED_KEY, "5"); else localStorage.removeItem(TALENTED_KEY); } catch (e) { /* ignore */ }
    instances = instances.filter(function (i) { return i.el.isConnected; });
    instances.forEach(function (i) { i.refresh(); });
    document.dispatchEvent(new CustomEvent("wf-talented", { detail: { on: talented } }));
  }
  // A labelled on/off switch in `host`; every instance on the page follows it.
  function mountTalentedSwitch(host) {
    if (!host) return null;
    host.innerHTML = '<div class="tc-perk"><button type="button" role="switch" class="tc-sw" aria-checked="false" aria-label="Talented legacy perk">' +
      '<span class="tc-sw-knob"></span></button><span class="tc-perk-text"><b>Talented</b> legacy perk: +5 talent points ' +
      '<small>You start earning points at level 5 instead of 10, so a build is reached 5 levels sooner. In the beta every character had it; in the live game you start with no Legacy points (the first comes at level 25), so the 26-point builds only fit once you have it.</small></span></div>';
    var sw = host.querySelector(".tc-sw");
    function paint() { sw.setAttribute("aria-checked", talented ? "true" : "false"); }
    sw.addEventListener("click", function () { setTalented(!talented); });
    host.querySelector(".tc-perk-text").addEventListener("click", function () { setTalented(!talented); });
    document.addEventListener("wf-talented", paint);
    window.addEventListener("storage", function (e) {
      if (e.key === TALENTED_KEY) { talented = e.newValue === "5"; instances = instances.filter(function (i) { return i.el.isConnected; }); instances.forEach(function (i) { i.refresh(); }); paint(); document.dispatchEvent(new CustomEvent("wf-talented", { detail: { on: talented } })); }
    });
    paint();
    return sw;
  }

  // Alphabetical like the rest of the site; tree ids in in-game tab order.
  var CLASSES = [
    { id: "druid",   name: "Druid",   color: "#FF7D0A", trees: [[283, "Balance"], [281, "Feral Combat"], [282, "Restoration"]] },
    { id: "hunter",  name: "Hunter",  color: "#ABD473", trees: [[361, "Beast Mastery"], [363, "Marksmanship"], [362, "Survival"]] },
    { id: "mage",    name: "Mage",    color: "#69CCF0", trees: [[81, "Arcane"], [41, "Fire"], [61, "Frost"]] },
    { id: "paladin", name: "Paladin", color: "#F58CBA", trees: [[382, "Holy"], [383, "Protection"], [381, "Retribution"]] },
    { id: "priest",  name: "Priest",  color: "#E6E2D6", trees: [[201, "Discipline"], [202, "Holy"], [203, "Shadow"]] },
    { id: "rogue",   name: "Rogue",   color: "#FFF569", trees: [[182, "Assassination"], [181, "Combat"], [183, "Subtlety"]] },
    { id: "shaman",  name: "Shaman",  color: "#4C8BFF", trees: [[261, "Elemental"], [263, "Enhancement"], [262, "Restoration"]] },
    { id: "warlock", name: "Warlock", color: "#9482C9", trees: [[302, "Affliction"], [303, "Demonology"], [301, "Destruction"]] },
    { id: "warrior", name: "Warrior", color: "#C79C6E", trees: [[161, "Arms"], [164, "Fury"], [163, "Protection"]] }
  ];
  // Tree titles shown over the artwork (design bible, Part 8), in each class's tree order.
  var TITLES = {
    priest: ["The Infinite Ward", "The Eternal Dawn", "The Everwatching Void"],
    warlock: ["The Withering Curse", "The Abyssal Gate", "The Fel Cataclysm"],
    mage: ["The Infinite Nexus", "The Worldforge", "The Frozen Throne"],
    rogue: ["The Poisoned Throne", "The Duelist's Arena", "The Endless Veil"],
    druid: ["The Celestial Grove", "The First Predator", "The Evergreen Heart"],
    shaman: ["The Maelstrom Core", "The Spiritforge", "The Living Waters"],
    hunter: ["The Wild Heart", "The Eagle's Eye", "The Last Tracker"],
    paladin: ["The Sacred Beacon", "The Citadel Eternal", "The Final Judgement"],
    warrior: ["The Crimson Battlefield", "The Storm of Iron", "The Last Bastion"]
  };
  function specId(clsId, treeName) { return clsId + "-" + treeName.toLowerCase().replace(/ /g, "-"); }
  // The spec a share code leans to (most points), without the talent data: for the sigil on cards. "" when empty.
  var SPEC_IDS = {
    priest: "discipline holy shadow", warlock: "affliction demonology destruction", mage: "arcane fire frost",
    rogue: "assassination combat subtlety", druid: "balance feral-combat restoration", shaman: "elemental enhancement restoration",
    hunter: "beast-mastery marksmanship survival", paladin: "holy protection retribution", warrior: "arms fury protection"
  };
  function specOf(clsId, code) {
    var names = (SPEC_IDS[clsId] || "").split(" "), best = -1, top = 0;
    String(code).replace(/^.*\//, "").split("~")[0].split("-").forEach(function (part, i) {
      var n = part.split("").reduce(function (a, d) { return a + (+d || 0); }, 0);
      if (n > top) { top = n; best = i; }
    });
    return best >= 0 && names[best] ? clsId + "-" + names[best] : "";
  }
  function sigil(spec) { return spec ? '<i class="sig" data-spec="' + spec + '" aria-hidden="true"></i>' : ""; }
  function classById(id) { return CLASSES.filter(function (c) { return c.id === id; })[0] || null; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  // --- Link order + the ~hash (ADDON_PLAN.md 13.2 / 13.3) -----------------------
  // One class's three trees, each talent list sorted by row, then column. This
  // is the share code's digit order (one digit per talent), and the addon sorts
  // GetTalentInfo by tier, then column to get the same list.
  function sortedTrees(raw, cls) {
    return cls.trees.map(function (tr) {
      var src = (raw && raw[tr[0]]) || {};
      var list = Object.keys(src).map(function (k) { return src[k]; });
      list.sort(function (a, b) { return a.row - b.row || a.col - b.col; });
      return { id: tr[0], name: tr[1], talents: list };
    });
  }
  // The check appended to links: djb2 over the class's talent names in link
  // order ("," between talents, ";" between trees, so a talent moving across a
  // tree boundary also changes it), as UTF-8 bytes (WoW's Lua strings are UTF-8
  // bytes), wrapped to 32 bits, then mod 36^4 in base36, zero-padded to 4.
  // The names are hashed in link order on purpose: if the game's list differs
  // in any position, digit k would land on a different talent, and that is
  // exactly what the hash must catch. Talents.lua (R2F.Talents.Hash) must stay
  // byte-for-byte identical.
  function hashText(text) {
    var bytes = unescape(encodeURIComponent(text)), h = 5381;
    for (var i = 0; i < bytes.length; i++) h = (Math.imul(h, 33) + bytes.charCodeAt(i)) >>> 0;
    return ("000" + (h % 1679616).toString(36)).slice(-4);
  }
  function treeHash(raw, cls) {
    return hashText(sortedTrees(raw, cls).map(function (t) {
      return t.talents.map(function (x) { return x.name; }).join(",");
    }).join(";"));
  }
  // Link readers ignore everything from "~" on, so links from before the hash
  // existed and links with it both open (13.3). Without this the hash's
  // letters and digits would be read as ranks of the last tree's talents.
  function cleanCode(c) { c = String(c == null ? "" : c); var i = c.indexOf("~"); return i === -1 ? c : c.slice(0, i); }

  // --- Data loading (once per page) -------------------------------------------
  var loading = null, loadedRaw = null;
  function load() {
    if (loading) return loading;
    loading = new Promise(function (resolve, reject) {
      var raw = null;
      window.WH = window.WH || {};
      // The data file also hands item and spell names to Wowhead's Gatherer; we do not use them.
      window.WH.Gatherer = window.WH.Gatherer || { addData: function () {} };
      var prev = window.WH.setPageData;
      window.WH.setPageData = function (key, value) {
        if (/talentCalcClassic/.test(key) && value && value.talents) raw = value.talents;
        if (typeof prev === "function") try { prev.apply(this, arguments); } catch (e) { /* ignore */ }
      };
      var s = document.createElement("script");
      s.src = DATA_URL;
      s.async = true;
      s.onload = function () { if (raw) { loadedRaw = raw; resolve(raw); } else reject(new Error("no data")); };
      s.onerror = function () { reject(new Error("load failed")); };
      setTimeout(function () { if (!raw) reject(new Error("timeout")); }, 15000);
      document.head.appendChild(s);
    });
    return loading;
  }

  // --- Shared tooltip + pointer tracking -----------------------------------------
  var tip = null, tipState = null, lastPointer = "mouse";
  function ensureTip() {
    if (tip) return tip;
    tip = document.createElement("div");
    tip.className = "tc-tip";
    tip.hidden = true;
    tip.setAttribute("role", "dialog");
    document.body.appendChild(tip);
    document.addEventListener("pointerdown", function (e) { lastPointer = e.pointerType || "mouse"; }, true);
    tip.addEventListener("click", function (e) {
      var b = e.target.closest("[data-act]");
      if (!b || !tipState) return;
      var inst = tipState.inst, x = tipState.x;
      if (b.dataset.act === "plus") inst._add(x, false);
      else if (b.dataset.act === "minus") inst._remove(x, false);
      else hideTip();
    });
    // composedPath: the tooltip re-renders on +/-, so e.target may already be detached.
    document.addEventListener("click", function (e) {
      var path = e.composedPath ? e.composedPath() : [];
      if (tipState && tipState.touch && path.indexOf(tip) === -1 && !(e.target.closest && e.target.closest(".tc-cell"))) hideTip();
    });
    window.addEventListener("scroll", function () { if (tipState && !tipState.touch) hideTip(); }, { passive: true });
    return tip;
  }
  function hideTip() { if (tip) tip.hidden = true; tipState = null; }

  // --- Tab icon and "my class" ---------------------------------------------------------
  // The browser tab wears the sigil of the tree you are putting points in (the page's own icon when none);
  var iconLink = null, iconOriginal = "";
  function favicon() {
    try {
      iconLink = iconLink || document.querySelector('link[rel="icon"]');
      if (!iconLink) return;
      if (!iconOriginal) iconOriginal = iconLink.getAttribute("href");
      var cs = getComputedStyle(document.body), sig = cs.getPropertyValue("--sigil"), hue = cs.getPropertyValue("--spec-hue").trim();
      var m = document.body.hasAttribute("data-spec") && /data:image\/svg\+xml,([^"]+)/.exec(sig);
      if (!m || !hue) { iconLink.setAttribute("href", iconOriginal); iconLink.removeAttribute("type"); return; }
      var svg = decodeURIComponent(m[1]).replace("stroke='black'", "stroke='" + hue + "'").replace("stroke-width='1.6'", "stroke-width='2.2'")
        .replace(/(<svg[^>]*>)/, "$1<rect width='24' height='24' rx='5' fill='#161210'/>");
      iconLink.setAttribute("type", "image/svg+xml");
      iconLink.setAttribute("href", "data:image/svg+xml," + encodeURIComponent(svg));
    } catch (e) { /* the tab icon is a nicety */ }
  }

  // --- One calculator instance ------------------------------------------------------
  function Calc(el, raw, opts) {
    var self = this;
    var cls = classById(opts.cls) || CLASSES[0];
    var compact = !!opts.compact;
    if (raw) loadedRaw = loadedRaw || raw;
    var trees = sortedTrees(raw, cls);
    var linkHash = treeHash(raw, cls);
    var byId = {}, byName = {}, ranks = {};
    trees.forEach(function (t, ti) {
      t.talents.forEach(function (x) { x._tree = ti; byId[x.id] = x; byName[x.name.toLowerCase()] = byName[x.name.toLowerCase()] || x; });
    });
    var active = 0;   // visible tree in compact mode and on phones
    var dom = -1;     // the dominant tree: most points, -1 with none spent

    // Rules
    function rank(x) { return ranks[x.id] || 0; }
    function treePoints(ti) { return trees[ti].talents.reduce(function (a, x) { return a + rank(x); }, 0); }
    function total() { var n = 0; for (var i = 0; i < trees.length; i++) n += treePoints(i); return n; }
    function need(x) { return x.requiredPoints || x.row * 5; }
    function pointsBelow(ti, row) { return trees[ti].talents.reduce(function (a, x) { return a + (x.row < row ? rank(x) : 0); }, 0); }
    function prereqsMet(x) { return (x.requires || []).every(function (q) { var p = byId[q.id]; return p && rank(p) >= q.qty; }); }
    function tierMet(x) { return pointsBelow(x._tree, x.row) >= need(x); }
    function canAdd(x) { return total() < MAX_POINTS && rank(x) < x.ranks.length && tierMet(x) && prereqsMet(x); }
    function canRemove(x) {
      var r = rank(x);
      if (!r) return false;
      var t = trees[x._tree].talents;
      for (var i = 0; i < t.length; i++) {
        var u = t[i];
        if (!rank(u)) continue;
        var q = (u.requires || []).filter(function (q) { return q.id === x.id; })[0];
        if (q && r - 1 < q.qty) return false;
        if (u.row > x.row && pointsBelow(x._tree, u.row) - 1 < need(u)) return false;
      }
      return true;
    }
    function valid() {
      if (total() > MAX_POINTS) return false;
      return trees.every(function (t) { return t.talents.every(function (x) {
        return rank(x) <= x.ranks.length && (!rank(x) || (tierMet(x) && prereqsMet(x)));
      }); });
    }

    // Share code: one digit per talent in row/col order, trees joined by "-".
    function code() {
      return trees.map(function (t) {
        return t.talents.map(function (x) { return rank(x); }).join("").replace(/0+$/, "");
      }).join("-").replace(/-+$/, "");
    }
    function applyCode(c) {
      ranks = {};
      var parts = cleanCode(c).split("-");
      trees.forEach(function (t, ti) {
        var s = parts[ti] || "";
        t.talents.forEach(function (x, i) { var n = parseInt(s.charAt(i), 10) || 0; if (n) ranks[x.id] = n; });
      });
      if (!valid()) ranks = {};
    }
    function applyPreset(list) {
      ranks = {};
      (list || []).forEach(function (p) { var x = byName[String(p[0]).toLowerCase()]; if (x) ranks[x.id] = parseInt(p[1], 10) || 0; });
      if (!valid()) ranks = {};
    }
    var initial = null;
    function captureInitial() { initial = JSON.stringify(ranks); }

    if (opts.code) applyCode(opts.code); else applyPreset(opts.preset);
    captureInitial();
    // Compact mode (and the phone view) opens on the tree with the most points.
    trees.forEach(function (t, ti) { if (treePoints(ti) > treePoints(active)) active = ti; });

    // Rendering
    function cellBox(row, col) {
      var cs = getComputedStyle(el);
      var size = parseFloat(cs.getPropertyValue("--cell")) || 46, gap = parseFloat(cs.getPropertyValue("--gap")) || 14;
      return { x: col * (size + gap), y: row * (size + gap), s: size };
    }
    function arrowsHTML(t) {
      var html = "";
      t.talents.forEach(function (x) {
        (x.requires || []).forEach(function (q) {
          var p = byId[q.id];
          if (!p) return;
          var a = cellBox(p.row, p.col), b = cellBox(x.row, x.col), w = 4, key = ' data-from="' + p.id + '" data-qty="' + q.qty + '"';
          var bar = function (l, tp, wd, ht) { return '<span class="tc-arrow"' + key + ' style="left:' + l + "px;top:" + tp + "px;width:" + wd + "px;height:" + ht + 'px"></span>'; };
          var head = function (kind, l, tp) { return '<span class="tc-arrow tc-hd' + kind + '"' + key + ' style="left:' + l + "px;top:" + tp + 'px"></span>'; };
          if (p.row === x.row) {
            var midY = a.y + a.s / 2;
            if (p.col < x.col) { html += bar(a.x + a.s, midY - w / 2, b.x - a.x - a.s - 6, w) + head(" tc-r", b.x - 8, midY - 6); }
            else { html += bar(b.x + b.s + 6, midY - w / 2, a.x - b.x - b.s - 6, w) + head(" tc-l", b.x + b.s, midY - 6); }
          } else {
            var cx = b.x + b.s / 2 - w / 2, top = a.y + a.s;
            if (p.col !== x.col) {
              var fromX = p.col < x.col ? a.x + a.s : a.x, toX = cx + (p.col < x.col ? w : 0);
              html += bar(Math.min(fromX, toX), a.y + a.s / 2 - w / 2, Math.abs(toX - fromX), w);
              top = a.y + a.s / 2 - w / 2;
            }
            html += bar(cx, top, w, b.y - top - 6) + head("", b.x + b.s / 2 - 6, b.y - 8);
          }
        });
      });
      return html;
    }
    function tabs() {
      return '<div class="tc-tabs tc-spectabs" role="tablist">' + trees.map(function (t, ti) {
        return '<button type="button" role="tab" data-tab="' + ti + '" data-spec="' + specId(cls.id, t.name) + '" aria-selected="' + (ti === active) + '">' + sigil(specId(cls.id, t.name)) + esc(t.name) + '<span class="tc-n" data-pts="' + ti + '">0</span></button>';
      }).join("") + "</div>";
    }
    // The dominant tree gets the relic frame and sets the page's light; a tie keeps the current one.
    function paintWorld() {
      var sp = trees.map(function (t, ti) { return treePoints(ti); }), best = Math.max.apply(null, sp);
      if (!best) dom = -1; else if (dom < 0 || sp[dom] < best) dom = sp.indexOf(best);
      el.querySelectorAll(".tc-tree").forEach(function (t) {
        var i = +t.dataset.tree;
        t.classList.toggle("tc-dom", i === dom);
        t.classList.toggle("tc-dim", dom >= 0 && i !== dom);
      });
      var fill = el.querySelector('[data-tc="fill"]');
      if (fill) fill.style.width = (total() / MAX_POINTS * 100) + "%";
      if (!opts.world) return;
      document.body.setAttribute("data-class", cls.id);
      document.body.style.setProperty("--class", cls.color);
      if (dom >= 0) document.body.setAttribute("data-spec", specId(cls.id, trees[dom].name));
      else document.body.removeAttribute("data-spec");
      favicon();
    }
    function render() {
      el.classList.add("tc");
      el.classList.toggle("tc-compact", compact);
      el.style.setProperty("--c", cls.color);
      var saveBtn = window.TalentSaved ? '<button type="button" class="tc-btn tc-save" data-tc-act="save">Save build</button>' : "";
      var bar = compact
        ? '<div class="tc-bar"><span class="tc-stat">Points <b data-tc="spent">0</b> / 51</span><span class="tc-stat">Level <b data-tc="level">—</b><span class="tc-perkbadge" data-tc="perk" title="Counting the Talented legacy perk (+5 points)" hidden>Talented +5</span></span>' +
          '<button type="button" class="tc-btn tc-danger" data-tc-act="reset">Reset to build</button>' +
          '<button type="button" class="tc-btn" data-tc-act="copy">Copy link</button>' + saveBtn +
          '<button type="button" class="tc-btn tc-perk-btn" data-tc-act="perk" data-tc="perkbtn" aria-pressed="false" title="Talented legacy perk: +5 talent points (the same switch as under Rites in the talent calculator). It stays on until you switch it off.">Talented perk: +5 points</button>' +
          '<a class="tc-btn" data-tc="open" href="talents.html">Open in Talent Calc</a></div>' + tabs()
        : tabs();
      // The full calculator's points ledger sits under the trees and stays on screen.
      var ledger = compact ? "" :
        '<div class="tc-bar tc-ledger"><span class="tc-hint"><span class="tc-mouse">Click to add a point, right-click to remove, Shift-click to max.</span> <span class="tc-touch">Tap a talent for + and − buttons.</span></span><span class="tc-stat tc-split">' + esc(cls.name) + ' <b data-tc="split">0 / 0 / 0</b></span>' +
        '<span class="tc-rail" aria-hidden="true"><i data-tc="fill"></i></span>' +
        '<span class="tc-stat">Spent <b data-tc="spent">0</b> / 51</span><span class="tc-stat tc-left">Left <b data-tc="left">51</b></span>' +
        '<span class="tc-stat">Level <b data-tc="level">—</b><span class="tc-perkbadge" data-tc="perk" title="Counting the Talented legacy perk (+5 points)" hidden>Talented +5</span></span>' +
        '<span class="tc-acts"><button type="button" class="tc-btn" data-tc-act="copy">Copy link</button>' + saveBtn +
        (window.TalentSaved ? '<button type="button" class="tc-btn tc-saved" data-tc-act="saved">My saved builds</button>' : "") +
        '<button type="button" class="tc-btn tc-danger" data-tc-act="reset">Reset</button></span></div>';
      var html = trees.map(function (t, ti) {
        var cells = t.talents.map(function (x) {
          return '<button type="button" class="tc-cell" data-id="' + x.id + '" style="grid-row:' + (x.row + 1) + ";grid-column:" + (x.col + 1) +
            '" aria-label="' + esc(x.name) + '"><img src="' + ICON + x.icon + '.jpg" alt="" loading="lazy"><span class="tc-rk"></span></button>';
        }).join("");
        var shown = ti === active ? " tc-shown" : "";
        return '<section class="tc-tree' + shown + '" data-tree="' + ti + '" data-spec="' + specId(cls.id, t.name) +
          '"><div class="tc-head"><h3>' + sigil(specId(cls.id, t.name)) + esc(t.name) + '<small>' + esc(TITLES[cls.id][ti]) + "</small>" +
          '</h3><span class="tc-pts" data-pts="' + ti + '">0</span><button type="button" class="tc-reset-tree" data-reset="' + ti +
          '" aria-label="Reset ' + esc(t.name) + '" title="Reset this tree">×</button></div><div class="tc-grid">' + arrowsHTML(t) + cells + "</div></section>";
      }).join("");
      el.innerHTML = bar + '<div class="tc-trees">' + html + "</div>" + ledger;
      update(false);
    }
    function q(sel) { return el.querySelector(sel); }
    function update(changed) {
      var spent = total();
      el.querySelectorAll(".tc-cell").forEach(function (c) {
        var x = byId[c.dataset.id], r = rank(x), m = x.ranks.length;
        c.className = "tc-cell" + (r >= m ? " tc-max" : r ? " tc-some" : canAdd(x) ? " tc-avail" : "");
        c.querySelector(".tc-rk").textContent = r + "/" + m;
      });
      el.querySelectorAll(".tc-arrow").forEach(function (a) { a.classList.toggle("tc-on", rank(byId[a.dataset.from]) >= +a.dataset.qty); });
      el.querySelectorAll("[data-pts]").forEach(function (s) { s.textContent = treePoints(+s.dataset.pts); });
      el.querySelectorAll("[data-tab]").forEach(function (b) { b.classList.toggle("tc-has", treePoints(+b.dataset.tab) > 0); });
      var set = function (k, v) { var n = q('[data-tc="' + k + '"]'); if (n) n.textContent = v; };
      set("split", trees.map(function (t, ti) { return treePoints(ti); }).join(" / "));
      set("spent", spent);
      set("left", MAX_POINTS - spent);
      set("level", spent ? String(levelFor(spent)) : "—");
      paintWorld();
      var pk = q('[data-tc="perk"]'); if (pk) pk.hidden = !(talented && spent);
      var pb = q('[data-tc="perkbtn"]'); if (pb) pb.setAttribute("aria-pressed", talented ? "true" : "false");
      var open = q('[data-tc="open"]');
      if (open) open.href = "talents.html#" + self.link();
      if (changed && typeof opts.onChange === "function") opts.onChange(self);
      if (tipState && tipState.inst === self) showTip(tipState.x, tipState.anchor, tipState.touch);
    }

    function add(x, max) { var ch = false; while (canAdd(x)) { ranks[x.id] = rank(x) + 1; ch = true; if (!max) break; } if (ch) update(true); }
    function remove(x, all) {
      var ch = false;
      while (canRemove(x)) { ranks[x.id] = rank(x) - 1; if (!ranks[x.id]) delete ranks[x.id]; ch = true; if (!all) break; }
      if (ch) update(true);
    }

    // Tooltip
    function descHTML(s) { return esc(s).replace(/\n/g, "<br>"); }
    function showTip(x, anchor, touch) {
      ensureTip();
      tipState = { inst: self, x: x, anchor: anchor, touch: touch };
      var r = rank(x), m = x.ranks.length, d = x.descriptions || {};
      var html = '<p class="tc-tn">' + esc(x.name) + '</p><p class="tc-tr">Rank ' + r + "/" + m + "</p>";
      html += '<p class="tc-td">' + descHTML(d[Math.max(r, 1)] || "") + "</p>";
      if (r && r < m && d[r + 1]) html += '<p class="tc-tl">Next rank</p><p class="tc-td">' + descHTML(d[r + 1]) + "</p>";
      if (!tierMet(x)) html += '<p class="tc-req">Requires ' + need(x) + " points in " + esc(trees[x._tree].name) + "</p>";
      (x.requires || []).forEach(function (rq) {
        var p = byId[rq.id];
        if (p && rank(p) < rq.qty) html += '<p class="tc-req">Requires ' + rq.qty + " point" + (rq.qty > 1 ? "s" : "") + " in " + esc(p.name) + "</p>";
      });
      html += '<p class="tc-how">Click: +1 · Right-click: −1 · Shift-click: max</p>';
      html += '<div class="tc-ctl"><button type="button" data-act="minus" aria-label="Remove a point">−</button><button type="button" data-act="plus" aria-label="Add a point">+</button><button type="button" class="tc-close" data-act="close">Close</button></div>';
      tip.innerHTML = html;
      tip.className = "tc-tip" + (touch ? " tc-touch" : "");
      tip.style.setProperty("--c", cls.color);
      tip.hidden = false;
      if (!touch) {
        var b = anchor.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
        var left = b.right + 12 + w > window.innerWidth ? Math.max(8, b.left - w - 12) : b.right + 12;
        tip.style.left = left + "px";
        tip.style.top = Math.min(Math.max(8, b.top), window.innerHeight - h - 8) + "px";
      }
    }

    // One visible tree on phones: a tab press or a sideways swipe picks it.
    function setActive(n) {
      if (n < 0 || n >= trees.length) return;
      active = n;
      el.querySelectorAll("[data-tab]").forEach(function (b) { b.setAttribute("aria-selected", String(+b.dataset.tab === active)); });
      el.querySelectorAll(".tc-tree").forEach(function (t) { var on = +t.dataset.tree === active; t.classList.toggle("tc-shown", on); });
      hideTip();
    }
    var swipe = null;
    // Events (delegated on the root)
    // A new instance on the same root (class switch) must drop the old instance's listeners: they still point at its own talent table.
    if (el._tcAbort) el._tcAbort.abort();
    var abortCtl = el._tcAbort = new AbortController();
    function on(type, fn) { el.addEventListener(type, fn, { signal: abortCtl.signal }); }
    on("touchstart", function (e) {
      var tabs = el.querySelector(".tc-spectabs");
      if (!tabs || !tabs.offsetParent || e.touches.length !== 1 || e.target.closest(".tc-ledger, .tc-tip")) { swipe = null; return; }
      swipe = { x: e.touches[0].clientX, y: e.touches[0].clientY, t: Date.now() };
    });
    on("touchend", function (e) {
      if (!swipe || !e.changedTouches.length) return;
      var dx = e.changedTouches[0].clientX - swipe.x, dy = e.changedTouches[0].clientY - swipe.y, fast = Date.now() - swipe.t < 700;
      swipe = null;
      if (fast && Math.abs(dx) > 70 && Math.abs(dy) < 45) setActive(active + (dx < 0 ? 1 : -1));
    });
    on("click", function (e) {
      var act = e.target.closest("[data-tc-act]");
      if (act) {
        if (act.dataset.tcAct === "save") { if (window.TalentSaved) window.TalentSaved.openSave(self, opts.saveName); }
        else if (act.dataset.tcAct === "saved") { if (window.TalentSaved) window.TalentSaved.open(); }
        else if (act.dataset.tcAct === "reset") { ranks = compact ? JSON.parse(initial) : {}; update(true); }
        else if (act.dataset.tcAct === "perk") { setTalented(!talented); }
        else if (act.dataset.tcAct === "copy") {
          var url = new URL("talents.html#" + self.link(), document.baseURI).href;
          var done = function () { act.textContent = "Copied!"; setTimeout(function () { act.textContent = "Copy link"; }, 1500); };
          if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { window.prompt("Copy this link:", url); });
          else window.prompt("Copy this link:", url);
        }
        return;
      }
      var tab = e.target.closest("[data-tab]");
      if (tab) { setActive(+tab.dataset.tab); return; }
      var reset = e.target.closest("[data-reset]");
      if (reset) { trees[+reset.dataset.reset].talents.forEach(function (x) { delete ranks[x.id]; }); update(true); return; }
      var c = e.target.closest(".tc-cell");
      if (!c) return;
      var x = byId[c.dataset.id];
      if (lastPointer === "touch" || lastPointer === "pen") { showTip(x, c, true); return; }
      add(x, e.shiftKey);
    });
    on("contextmenu", function (e) {
      var c = e.target.closest(".tc-cell");
      if (!c) return;
      e.preventDefault();
      remove(byId[c.dataset.id], e.shiftKey);
    });
    on("keydown", function (e) {
      var c = e.target.closest(".tc-cell");
      if (!c) return;
      var x = byId[c.dataset.id];
      if (e.key === "-" || e.key === "Backspace" || e.key === "Delete") { e.preventDefault(); remove(x, e.shiftKey); }
      else if (e.key === "+" || e.key === "=") { e.preventDefault(); add(x, e.shiftKey); }
    });
    on("mouseover", function (e) {
      var c = e.target.closest(".tc-cell");
      if (c && lastPointer === "mouse") showTip(byId[c.dataset.id], c, false);
    });
    on("mouseout", function (e) {
      var rel = e.relatedTarget;
      if (tipState && !tipState.touch && e.target.closest(".tc-cell") && !(rel && rel.closest && rel.closest(".tc-cell"))) hideTip();
    });
    on("focusin", function (e) {
      var c = e.target.closest(".tc-cell");
      if (c && lastPointer !== "touch") showTip(byId[c.dataset.id], c, false);
    });
    on("focusout", function () { if (tipState && !tipState.touch) hideTip(); });

    // Public API
    this.cls = cls;
    // encode() is the stored form (saved builds, Group picks): no hash, so
    // talentsaved.js can sum its digits. link() is what we hand out: always
    // "<class>/<code>~<hash>", even with no points ("hunter/~<hash>"), the same
    // shape the addon's Copy my build makes.
    this.encode = function () { var c = code(); return cls.id + (c ? "/" + c : ""); };
    this.link = function () { return cls.id + "/" + code() + "~" + linkHash; };
    // Points per tree, e.g. [31, 20, 0], and the tree with the most points.
    this.split = function () { return trees.map(function (t, ti) { return treePoints(ti); }); };
    this.mainTree = function () { var sp = self.split(), m = 0; sp.forEach(function (n, i) { if (n > sp[m]) m = i; }); return sp[m] ? trees[m].name : ""; };
    this.total = total;
    this.el = el;
    this.level = function () { return levelFor(total()); };
    this.refresh = function () { update(false); };
    instances.push(this);
    this.reset = function () { ranks = {}; captureInitial(); update(true); };
    this.setCode = function (c) { applyCode(c); update(false); };
    this._add = add;
    this._remove = remove;
    ensureTip();
    render();
    // A builds page can hold many calculators: their paintings are fetched only when they come near the screen.
    if (compact) {
      var box = el.getBoundingClientRect(), near = box.height && box.top < window.innerHeight + 300 && box.bottom > -300;
      if (near || !window.IntersectionObserver) el.classList.add("tc-lit");
      else new IntersectionObserver(function (es, o) {
        if (es.some(function (e) { return e.isIntersecting; })) { el.classList.add("tc-lit"); o.disconnect(); }
      }, { rootMargin: "300px" }).observe(el);
    }
  }

  window.TalentCalc = {
    specOf: specOf, sigil: sigil,
    CLASSES: CLASSES,
    ICON: ICON,
    DATA_URL: DATA_URL,
    classById: classById,
    sortedTrees: function (raw, clsId) { var c = classById(clsId); return c ? sortedTrees(raw, c) : []; },
    levelFor: levelFor,
    load: load,
    mount: function (el, opts) { return load().then(function (raw) { return new Calc(el, raw, opts || {}); }); },
    mountSync: function (el, raw, opts) { return new Calc(el, raw, opts || {}); },
    // Resolve a [[talentName, rank]] preset to a share code without showing it
    // (used for Group picks written by talent name). Returns "" if invalid.
    presetCode: function (raw, clsId, preset) {
      var inst = new Calc(document.createElement("div"), raw, { cls: clsId, preset: preset });
      return inst.total() ? inst.encode() : "";
    },
    treeHash: function (raw, clsId) { var c = classById(clsId); return c ? treeHash(raw, c) : ""; },
    // For pages that only hold a stored code (talentsaved.js): the hash from
    // the data this page already loaded, or "" before it has loaded.
    hashFor: function (clsId) { var c = classById(clsId); return c && loadedRaw ? treeHash(loadedRaw, c) : ""; },
    cleanCode: cleanCode,
    talented: function () { return talented; },
    setTalented: setTalented,
    mountTalentedSwitch: mountTalentedSwitch
  };
})();
