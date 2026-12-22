"""Unit + smoke tests for the Road to Forever addon, run OUTSIDE the game.

Lua: real PUC Lua 5.1 (the language version WoW uses) through the `lupa`
Python package (`pip install --user lupa`; its wheel bundles lua51).
Fixtures: `node addon/tests/make_fixtures.js` runs the site's own
importString() code from macros.html, so the import strings tested here are
exactly what the site's "Copy import string" button produces.

Usage (repo root):  python addon/tests/run_tests.py
Exit code 0 = every check passed.
"""
import base64
import json
import glob
import os
import re
import subprocess
import sys
import tempfile

try:
    import lupa.lua51 as lua51
except ImportError:
    sys.exit("run_tests.py needs lupa with Lua 5.1: python -m pip install --user lupa")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
ADDON = os.path.join(ROOT, "addon", "RoadToForever")
# The one place to raise the size budget of the shipped textures (addon/RoadToForever/media, fonts included), in bytes.
# Measured 6.54 MB after the RLE pass (docs/pipeline.md, "Texture sizes"), plus 10 percent.
MEDIA_BUDGET_BYTES = 7_200_000

FAILS = []
PASSES = 0


def check(cond, msg):
    global PASSES
    if cond:
        PASSES += 1
    else:
        FAILS.append(msg)
        print("FAIL:", msg)


def toc_files():
    files = []
    with open(os.path.join(ADDON, "RoadToForever.toc"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                files.append(line.replace("\\", "/"))
    return files


def fixtures():
    out = subprocess.run(["node", os.path.join(HERE, "make_fixtures.js")],
                         capture_output=True, check=True, cwd=ROOT)
    return json.loads(out.stdout.decode("utf-8"))


# A profile that has been used before and has every optional reminder ticked, as the old defaults left it. Tests of one
# reminder's behaviour start here; what a new or an old profile gets by default is tested from R2FDB = nil and from the
# frozen files (test_defaults_off).
USED_DB = ("R2FDB = { stance = { shown = true }, tracking = { shown = true }, buffs = { shown = true }, ammo = { shown = true }, "
           "aspect = { shown = true }, imbue = { shown = true }, maelstrom = { shown = true, sound = true }, "
           "clearcasting = { shown = true, sound = true }, timers = { walkonair = { shown = true }, wellfed = { shown = true }, "
           "seal = { shown = true }, sliceanddice = { shown = true } } }")


def new_runtime(templates=True, before_load=None):
    """Fresh Lua 5.1 state with the WoW stubs and the addon loaded in TOC order.
    before_load: optional Lua source run after the stubs but before any addon
    file, for scenarios that need an API gone before addon code captures it
    as a local (same reason templates=False works the way it does below)."""
    lua = lua51.LuaRuntime(unpack_returned_tuples=True)
    assert lua.eval("_VERSION") == "Lua 5.1", lua.eval("_VERSION")
    stubs = os.path.join(HERE, "wow_stubs.lua").replace("\\", "/")
    lua.execute('assert(loadfile("%s"))()' % stubs)
    # An install that has been used before: the first-login welcome (test_welcome) would open the window in every test.
    lua.execute(USED_DB)
    if before_load:
        lua.execute(before_load)
    if not templates:
        lua.execute("TEST.templates.PortraitFrameTemplate = nil; TEST.templates.ButtonFrameTemplate = nil;"
                    "TEST.templates.InputScrollFrameTemplate = nil; TEST.templates.UICheckButtonTemplate = nil;"
                    "TEST.templates.UIRadioButtonTemplate = nil;"
                    # Step 6 fallbacks: no tab template, no PanelTemplates helpers, no MenuUtil.
                    "TEST.templates.CharacterFrameTabButtonTemplate = nil; PanelTemplates_SetTab = nil;"
                    "PanelTemplates_SetNumTabs = nil; PanelTemplates_TabResize = nil; MenuUtil = nil;"
                    # Step 9 fallbacks: plain link box, no GameTooltip:SetTalent.
                    "TEST.templates.InputBoxTemplate = nil; GameTooltip.SetTalent = nil;"
                    # Step 10 fallbacks: no AnimationGroup (steady glow), no
                    # PanelTemplates_GetSelectedTab (reads .selectedTab).
                    "TEST.frameMethods.CreateAnimationGroup = nil; PanelTemplates_GetSelectedTab = nil")
    # Globals present before the addon loads, for the one-global audit.
    lua.execute("BEFORE = {} for k in pairs(_G) do BEFORE[k] = true end BEFORE.BEFORE = true")
    lua.execute("NS = {}")
    for rel in toc_files():
        path = os.path.join(ADDON, rel).replace("\\", "/")
        check(os.path.exists(path), "TOC file exists: " + rel)
        lua.execute('assert(loadfile("%s"))("RoadToForever", NS)' % path)
    # The bundled macro set would fill the library at login in every test; it is parked here and
    # restored by test_bundle (NS = the addon's namespace table).
    lua.execute("NS.MacroDataReal = NS.MacroData NS.MacroData = nil")
    return lua


def lua_table_to_list(t):
    return [t[i] for i in range(1, len(t) + 1)] if t is not None else []


# ---------------------------------------------------------------------------
def test_base64(lua, fx):
    dec = lua.eval("R2F.Base64.Decode")
    for case in fx["b64cases"]:
        check(dec(case["b64"]) == case["text"], "base64 decodes btoa output of %r" % case["text"])
    # Every byte value, cross-checked against Python's base64 (binary-safe
    # runtime: no UTF-8 conversion of Lua strings).
    raw = lua51.LuaRuntime(encoding=None)
    raw.execute(open(os.path.join(ADDON, "Base64.lua"), "rb").read().replace(b"local _, R2F = ...", b"local R2F = {} B64 = R2F"))
    for n in range(0, 8):
        data = bytes(range(256))[n:] + bytes([255, 0, 128])[:n % 3]
        check(raw.eval("B64.Base64.Decode")(base64.b64encode(data)) == data,
              "base64 binary round trip, %d bytes" % len(data))
    check(dec("YWJj\n ZA==") == "abcd", "base64 ignores whitespace")
    check(dec("YWJjZA") == "abcd", "base64 accepts missing padding")
    for bad in ["Y", "YW=J", "YW===", "@@@@", "YWJjZ", "Y W J j Z"]:
        check(dec(bad) is None, "base64 rejects %r" % bad)


def test_import_parse(lua, fx):
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    L = lua.eval("R2F.L")
    for key in ("warriorUniversal", "everything", "utf8"):
        fixture = fx[key]
        res, err = parse(fixture["string"])
        check(res is not None, "%s: parses (%s)" % (key, err))
        if res is None:
            continue
        recs = lua_table_to_list(res.records)
        check(len(recs) == len(fixture["records"]), "%s: record count %d == site %d" % (key, len(recs), len(fixture["records"])))
        check(res.skipped == 0, "%s: no skipped records" % key)
        for r, want in zip(recs, fixture["records"]):
            for field in ("id", "class", "section", "group", "name", "short", "body"):
                check(r[field] == want[field], "%s %s: field %s" % (key, want["id"], field))
            check((r.icon or "") == want["icon"], "%s %s: icon" % (key, want["id"]))
            check((r.note or "") == want["note"], "%s %s: note" % (key, want["id"]))

    def enc(text):
        return "R2F1:" + base64.b64encode(text.encode("utf-8")).decode()

    good = "ANY/Zoom\x1fANY\x1fUniversal\x1fMisc / UI\x1fZoom\x1fZoom\x1fAbility_Hunter_Pet_Bat\x1f/console x\x1f"
    cases = [
        ("garbage", L.IMPORT_BAD),
        ("R2F2:abcd", L.IMPORT_NEWER),
        ("R2F1:@@@", L.IMPORT_BAD),
        (enc("v=2\n" + good), L.IMPORT_NEWER),
        (enc("x=1\n" + good), L.IMPORT_BAD),
        (enc("v=1\n"), L.IMPORT_EMPTY),
        ("", L.IMPORT_BAD),
    ]
    for text, msg in cases:
        res, err = parse(text)
        check(res is None and err == msg, "bad string %r -> %r (got %r)" % (text[:20], msg, err))

    res, err = parse("\n  " + enc("v=1\n" + good) + "  \n")
    check(res is not None and len(res.records) == 1, "surrounding whitespace is ignored")
    rec = res.records[1]
    check(rec.icon == "Ability_Hunter_Pet_Bat" and rec.note is None, "empty note -> nil, icon kept")

    bad_records = [
        good.replace("\x1f/console x\x1f", "\x1f/console x"),                     # 8 fields
        good.replace("ANY/Zoom", "ANY/ThisIsSeventeen12").replace("\x1fZoom\x1fAbility", "\x1fThisIsSeventeen12\x1fAbility"),  # short 17
        good.replace("/console x", "x" * 256),                                    # body 256
        good.replace("ANY/Zoom\x1fANY", "FOO/Zoom\x1fFOO"),                         # unknown class
        good.replace("ANY/Zoom", "ANY/Other"),                                    # id != class/short
        good.replace("\x1fZoom\x1fZoom\x1f", "\x1fZoom\x1f\x1f"),                   # empty short
    ]
    payload = "v=1\n" + "\x1e".join([good] + bad_records + [good])
    res, err = parse(enc(payload))
    check(res is not None and len(res.records) == 1 and res.skipped == len(bad_records) + 1,
          "invalid + duplicate records are skipped and counted (got %s)" % str(res and (len(res.records), res.skipped)))
    ok16 = good.replace("ANY/Zoom", "ANY/Sixteen_chars_").replace("\x1fZoom\x1fAbility", "\x1fSixteen_chars_\x1fAbility")
    res, _ = parse(enc("v=1\n" + ok16.replace("Sixteen_chars_", "Sixteen_chars_16")))
    check(res is not None and len(res.records) == 1, "16-character short is accepted")
    res, _ = parse(enc("v=1\n" + good.replace("/console x", "y" * 255)))
    check(res is not None and len(res.records) == 1, "255-character body is accepted")
    res, _ = parse(enc("v=1\n" + good.replace("ANY/Zoom\x1fANY", "DRUID/Zoom\x1fDRUID")))
    check(res is not None and len(res.records) == 1, "DRUID is a known class token")
    utf8len = lua.eval("R2F.Import.utf8len")
    check(utf8len("1H\u21942H") == 5, "utf8len counts characters, not bytes")


def test_diff_and_library(lua, fx):
    lua.execute("R2F.Library.Init()")
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    diff = lua.eval("R2F.Import.Diff")
    lib = lua.eval("R2F.Library")
    preview = lua.eval("R2F.Import.PreviewText")

    wu, _ = parse(fx["warriorUniversal"]["string"])
    n = len(fx["warriorUniversal"]["records"])
    d = diff(wu, lib.db.library, "WARRIOR")
    check((d.total, d.new, d.updated, d.unchanged, d.otherClass) == (n, n, 0, 0, 0),
          "fresh library: all new (%s)" % [d.total, d.new, d.updated, d.unchanged, d.otherClass])
    check(preview(d) == "%d macros: %d new, 0 updated, 0 unchanged." % (n, n), "preview text: " + preview(d))
    lib.Apply(wu.records, 1000)
    check(lib.Count() == n, "library holds every imported macro")

    everything, _ = parse(fx["everything"]["string"])
    total = len(fx["everything"]["records"])
    d = diff(everything, lib.db.library, "WARRIOR")
    check((d.new, d.unchanged, d.updated) == (total - n, n, 0), "superset import: new/unchanged split")
    check(d.otherClass == total - n, "other-class count = everything except Warrior + Universal")
    check(" are for another class and will be kept for those characters." in preview(d), "preview mentions other classes")

    # One changed body -> updated.
    lua.execute('local r = R2F.Library.db.library["WARRIOR/Ham"]; r.body = r.body .. "\\n/say hi"')
    d = diff(wu, lib.db.library, "WARRIOR")
    check((d.updated, d.unchanged) == (1, n - 1), "edited library entry shows as updated")
    check(d.status["WARRIOR/Ham"] == "updated", "status per id")
    lib.Apply(wu.records, 1001)

    # Tab/section order vs the site's page order.
    secs = lib.Sections("WARRIOR")
    names = [secs[i].section for i in range(1, len(secs) + 1)]
    check(names == ["General", "Arms", "Fury", "Protection"], "Warrior section order " + str(names))
    site_order = [r["id"] for r in fx["warriorUniversal"]["records"] if r["class"] == "WARRIOR"]
    lua_order = []
    for i in range(1, len(secs) + 1):
        es = secs[i].entries
        lua_order += [es[j].id for j in range(1, len(es) + 1)]
    check(lua_order == site_order, "Macro Book entry order == site page order")
    anys = lib.Sections("ANY")
    check(len(anys) == 1 and anys[1].section == "Universal", "Universal is one section")

    # Hash: stable 8 hex digits, differs on change.
    h = lua.eval("R2F.Library.Hash")
    check(re.fullmatch(r"[0-9a-f]{8}", h("abc")) is not None and h("abc") != h("abd"), "hash format")
    check(h("") == "00001505", "djb2 of empty string = 5381")
    # Python djb2 cross-check on a real body.
    body = fx["warriorUniversal"]["records"][0]["body"]
    hv = 5381
    for b in body.encode("utf-8"):
        hv = (hv * 33 + b) % 2**32
    check(h(body) == "%08x" % hv, "Lua hash == reference djb2")

    # Init keeps existing data and fills gaps.
    lua.execute('R2FDB = { library = { x = { class = "ANY" } }, settings = { slotsFirst = "bogus" } } R2FCharDB = nil R2F.Library.Init()')
    check(lua.eval('R2FDB.library.x ~= nil and R2FDB.version == 2 and R2FDB.settings.slotsFirst == "character" and type(R2FCharDB.created) == "table" and type(R2FDB.createdAccount) == "table"'),
          "Init migrates/fills without wiping")


def test_site_cross_check(lua, fx):
    """Ids/shorts/sections as build.py emits them (macros.html JSON) vs the addon's rules."""
    html = open(os.path.join(ROOT, "macros.html"), encoding="utf-8").read()
    data = json.loads(re.search(r"^const D = (.*);$", html, re.M).group(1))
    ids = []

    def walk(token, groups):
        for g in groups:
            for m in g["macros"]:
                if m["code"]:
                    ids.append(m["id"])
                    check(m["id"] == token + "/" + m["short"], "build.py id rule for " + m["id"])
                    check(len(m["short"]) <= 16, "short <= 16: " + m["id"])

    walk("ANY", [g for s in data["universal"]["sections"] for g in s["groups"]])
    order = lua.eval("R2F.Library.SECTION_ORDER")
    for c in data["classes"]:
        token = c["name"].upper().replace(" ", "")
        for s in c["sections"]:
            walk(token, s["groups"])
        lua_secs = lua_table_to_list(order[token])
        check(lua_secs == [s["spec"] for s in c["sections"]],
              "Library.SECTION_ORDER[%s] matches data.py %s" % (token, [s["spec"] for s in c["sections"]]))
        check(lua.eval("R2F.Library.KNOWN_CLASSES")[token] is True, "known class token " + token)
    check(lua_table_to_list(lua.eval("R2F.Library.GROUP_ORDER")) == data["order"], "GROUP_ORDER matches data.py ORDER")
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    res, _ = parse(fx["everything"]["string"])
    check(sorted(lua_table_to_list(res.records) and [res.records[i].id for i in range(1, len(res.records) + 1)]) == sorted(ids),
          "every build.py id survives the round trip into the addon")


def test_macros(lua, fx):
    lua.execute("TEST.reset() R2FDB = nil R2FCharDB = nil R2F.Library.Init() R2F.playerClass = 'WARRIOR'")
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    res, _ = parse(fx["warriorUniversal"]["string"])
    lua.eval("R2F.Library.Apply")(res.records, 1)
    M = lua.eval("R2F.Macros")
    T = lua.eval("TEST")
    # Capture the confirm popup instead of showing it.
    lua.execute("CONFIRMS = {} R2F.UI.Confirm = function(text, a, b, fn) table.insert(CONFIRMS, {text=text, fn=fn}) end")

    check(M.Ensure("WARRIOR/Ham") is True, "Ensure creates a new macro")
    check(T.cursor == "Ham", "new macro is on the cursor")
    check(lua.eval("#TEST.macros.char") == 1 and lua.eval("#TEST.macros.acc") == 0, "goes to character slots first")
    check(lua.eval('TEST.macros.char[1].icon') == "INV_MISC_QUESTIONMARK", "#showtooltip macro created with question mark icon")
    check(lua.eval('R2FCharDB.created["WARRIOR/Ham"].hash == R2F.Library.Hash(TEST.bodyOf("Ham"))'), "created record stores body hash")

    T.cursor = None
    check(M.Ensure("WARRIOR/Ham") is True and T.cursor == "Ham" and lua.eval("#TEST.macros.char") == 1,
          "Ensure on an existing own macro just picks it up")

    # Icon macro (no #showtooltip) keeps its icon.
    icon_id = next(r["id"] for r in fx["warriorUniversal"]["records"] if r["icon"] and not r["body"].startswith("#showtooltip"))
    icon_rec = next(r for r in fx["warriorUniversal"]["records"] if r["id"] == icon_id)
    M.Ensure(icon_id)
    check(lua.eval("(select(2, GetMacroInfo(GetMacroIndexByName(%r))))" % icon_rec["short"]) == icon_rec["icon"],
          "icon macro created with its icon (%s)" % icon_id)

    # Player edits our macro -> popup; Replace restores it.
    T.setBody("Ham", "/say mine")
    T.cursor = None
    check(M.Ensure("WARRIOR/Ham") is False and lua.eval("#CONFIRMS") == 1, "edited own macro asks Replace/Keep mine")
    check('"Ham"' in lua.eval("CONFIRMS[1].text"), "popup names the macro")
    check(T.cursor is None, "nothing picked up before an answer")
    lua.execute("CONFIRMS[1].fn()")
    check(T.bodyOf("Ham") == lua.eval('R2F.Library.db.library["WARRIOR/Ham"].body') and T.cursor == "Ham",
          "Replace restores the library body and picks it up")

    # Foreign macro with same name, different body: Keep mine = untouched.
    T.addMacro("OP", "/cast Heroic Strike", False)
    check(M.Ensure("WARRIOR/OP") is False and lua.eval("#CONFIRMS") == 2, "foreign macro with our name asks first")
    check(T.bodyOf("OP") == "/cast Heroic Strike", "Keep mine (no accept) leaves it alone")
    # Foreign macro with identical body -> adopted silently.
    sunder_body = lua.eval('R2F.Library.db.library["WARRIOR/Disarm"].body')
    T.addMacro("Disarm", sunder_body, False)
    check(M.Ensure("WARRIOR/Disarm") is True and lua.eval("#CONFIRMS") == 2 and lua.eval('R2FDB.createdAccount["WARRIOR/Disarm"] ~= nil'),
          "identical foreign macro is adopted without a popup (recorded as account)")

    # Combat: refused, nothing written (the fake errors on protected calls).
    T.combat = True
    T.errors = lua.table()
    check(M.Ensure("WARRIOR/Mock") is False, "Ensure refused in combat")
    check(lua.eval("TEST.errors[1]") == lua.eval("R2F.L.ERR_COMBAT"), "combat error text")
    check(lua.eval('GetMacroIndexByName("Mock")') == 0, "no macro created in combat")
    T.combat = False

    # Slots: fill character slots -> account; all full -> error.
    lua.execute("for i = 1, 30 - #TEST.macros.char do TEST.addMacro('c' .. i, 'x', true) end")
    M.Ensure("WARRIOR/Mock")
    check(lua.eval('GetMacroIndexByName("Mock") <= 120 and GetMacroIndexByName("Mock") > 0'), "full character slots -> account slot")
    check(lua.eval('R2FDB.createdAccount["WARRIOR/Mock"].account == true'), "account macro recorded in createdAccount")
    lua.execute("for i = 1, 120 - #TEST.macros.acc do TEST.addMacro('a' .. i, 'x', false) end TEST.errors = {}")
    check(M.Ensure("WARRIOR/Slam") is False and lua.eval("TEST.errors[1]") == lua.eval("R2F.L.ERR_NO_SLOTS"), "no free slots error")
    counts = M.Counts()
    check(tuple(counts) == (120, 120, 30, 30), "Counts() = acc, maxAcc, char, maxChar")

    # slotsFirst = account
    lua.execute("TEST.reset() R2FCharDB.created = {} R2FDB.createdAccount = {} R2FDB.settings.slotsFirst = 'account'")
    M.Ensure("WARRIOR/Ham")
    check(lua.eval("#TEST.macros.acc") == 1, "slotsFirst=account uses account slots")
    lua.execute("R2FDB.settings.slotsFirst = 'character'")

    # Tidy up: three ours; one on a bar, one edited, one free -> only the free one.
    lua.execute("TEST.reset() R2FCharDB.created = {} R2FDB.createdAccount = {}")
    for i in ("WARRIOR/Ham", "WARRIOR/OP", "WARRIOR/Mock", "WARRIOR/Slam"):
        M.Ensure(i)
    lua.execute('TEST.actions[1] = "Ham" TEST.setBody("OP", "/say edited")')
    T.addMacro("Mine", "/dance", True)
    cands = M.TidyCandidates()
    names = sorted(cands[i].name for i in range(1, len(cands) + 1))
    check(names == ["Mock", "Slam"], "tidy candidates = unedited, not on bars, ours only: %s" % names)
    check(M.Tidy(cands) == 2, "Tidy deletes both (indices re-looked-up after each delete)")
    check(T.bodyOf("Mock") is None and T.bodyOf("Slam") is None and T.bodyOf("Ham") and T.bodyOf("OP") and T.bodyOf("Mine"),
          "only the candidates were deleted")
    check(lua.eval('R2FCharDB.created["WARRIOR/Mock"] == nil'), "deleted macro's record removed")
    # Player deleted one of ours by hand -> record forgotten.
    lua.execute('DeleteMacro(GetMacroIndexByName("Ham"))')
    M.TidyCandidates()
    check(lua.eval('R2FCharDB.created["WARRIOR/Ham"] == nil'), "stale record dropped when the macro is gone")
    # Tidy in combat writes nothing.
    T.combat = True
    check(M.Tidy(cands) == 0, "Tidy refused in combat")
    T.combat = False

    # On-your-bars marker.
    M.Ensure("WARRIOR/Ham")
    lua.execute('TEST.actions[5] = "Ham"')
    check(M.OnBars("WARRIOR/Ham", M.NamesOnBars()) is True and M.OnBars("WARRIOR/OP", M.NamesOnBars()) is False, "OnBars marker")

    # Update (step 4 uses it): unedited -> edited in place; edited -> left alone; combat -> queued.
    lua.execute('R2F.Library.db.library["WARRIOR/Ham"].body = "#showtooltip Victory Rush\\n/cast Victory Rush"')
    check(M.Update("WARRIOR/Ham") == "updated" and T.bodyOf("Ham") == "#showtooltip Victory Rush\n/cast Victory Rush", "Update edits an unedited macro")
    check(M.Update("WARRIOR/Ham") == "unchanged", "Update on an up-to-date macro reports unchanged")
    check(M.Update("WARRIOR/OP") == "edited" and T.bodyOf("OP") == "/say edited", "Update leaves an edited macro alone")
    check(M.Update("WARRIOR/Slam") == "none", "Update with no real macro reports none")
    lua.execute('R2F.Library.db.library["WARRIOR/Ham"].body = "#showtooltip Victory Rush\\n/cast [harm] Victory Rush"')
    T.combat = True
    check(M.Update("WARRIOR/Ham") == "queued" and M.QueueSize() == 1, "Update in combat is queued")
    T.combat = False
    M.RunQueue()
    check(T.bodyOf("Ham").endswith("/cast [harm] Victory Rush") and M.QueueSize() == 0, "queued write runs after combat")

    # Icons / Learn later.
    ts = M.TooltipSpell
    check(ts("#showtooltip Victory Rush\n/cast [harm] Victory Rush") == "Victory Rush", "TooltipSpell: explicit")
    check(ts("#showtooltip\n/cast [harm] Rend") == "Rend", "TooltipSpell: from /cast")
    check(ts("#showtooltip\n/castsequence reset=3 Rend, Slam") == "Rend", "TooltipSpell: castsequence")
    check(ts("#showtooltip\n/cast !Auto Shot") == "Auto Shot", "TooltipSpell: strips !")
    check(ts("#showtooltip [mod:shift] Cleave; Heroic Strike") == "Cleave", "TooltipSpell: first clause")
    check(ts("/petattack [harm]") is None, "TooltipSpell: no #showtooltip -> nil")
    tex, later = M.DisplayIcon(lua.eval('R2F.Library.db.library["WARRIOR/OP"]'))
    check(tex == "Interface\\Icons\\Ability_Rogue_Ambush" and later is False, "known spell -> spell icon")
    tex, later = M.DisplayIcon(lua.eval('R2F.Library.db.library["WARRIOR/Mock"]'))
    check(tex == "Interface\\Icons\\INV_MISC_QUESTIONMARK" and later is True, "unknown spell -> question mark + Learn later")
    lua.execute("""OLDTEX = GetSpellTexture OLDCS = C_Spell C_Spell = nil
      GetSpellTexture = function(x) if type(x) == 'number' then return 'icon-' .. x end return nil end""")
    tex, later = M.DisplayIcon(lua.eval('R2F.Library.db.library["WARRIOR/Mock"]'))
    check(str(tex).startswith("icon-") and later is True, "unknown spell in the trainer list -> its real icon, still Learn later: %s" % tex)
    lua.execute("GetSpellTexture = OLDTEX C_Spell = OLDCS")
    tex, later = M.DisplayIcon(lua.eval('{ body = "/petattack", icon = "Ability_GhoulFrenzy" }'))
    check(tex == "Interface\\Icons\\Ability_GhoulFrenzy" and later is False, "icon macro -> its icon")


FIELDS = ("id", "class", "section", "group", "name", "short", "icon", "body", "note")


def import_string(records):
    """Same format as the site's importString() (ADDON_PLAN 7)."""
    text = "v=1\n" + "\x1e".join("\x1f".join(r[k] for k in FIELDS) for r in records)
    return "R2F1:" + base64.b64encode(text.encode("utf-8")).decode()


def modified(records, changes):
    """Copy of the fixture records with {id: {field: value}} applied."""
    out = []
    for r in records:
        r = dict(r)
        r.update(changes.get(r["id"], {}))
        out.append(r)
    return out


def chat_lines(lua):
    c = lua.eval("TEST.chat")
    return [c[i] for i in range(1, len(c) + 1)]


def test_updates(lua, fx):
    """Step 4: re-import updates unedited macros, keeps edited ones, Changed flags, combat queue."""
    lua.execute("TEST.reset() R2FDB = nil R2FCharDB = nil R2F.Library.Init() R2F.playerClass = 'WARRIOR'")
    lua.execute("CONFIRMS = {} R2F.UI.Confirm = function(text, a, b, fn) table.insert(CONFIRMS, {text=text, fn=fn}) end")
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    commit = lua.eval("R2F.Import.Commit")
    preview = lua.eval("R2F.Import.PreviewText")
    diff = lua.eval("R2F.Import.Diff")
    M, T, Lib = lua.eval("R2F.Macros"), lua.eval("TEST"), lua.eval("R2F.Library")
    Ltxt = lua.eval("R2F.L")
    recs = fx["warriorUniversal"]["records"]

    res, _ = parse(import_string(recs))
    d = commit(res, "WARRIOR", 1)
    check(d.imported == len(recs) and len(d.plan.update) == 0 and len(d.plan.edited) == 0,
          "first import: nothing to update (no real macros yet)")
    for i in ("WARRIOR/Ham", "WARRIOR/OP", "WARRIOR/Mock", "WARRIOR/Slam"):
        M.Ensure(i)
    lua.execute('TEST.actions[1] = "Ham" TEST.actions[2] = "OP" TEST.actions[3] = "Slam"')
    T.setBody("OP", "/say my own HS")

    lib_body = lambda i: lua.eval('R2F.Library.db.library[%r].body' % i)
    new = {
        "WARRIOR/Ham": {"body": "#showtooltip Victory Rush\n/cast [harm] Victory Rush\n/say v2"},
        "WARRIOR/OP": {"body": "#showtooltip Heroic Strike\n/cast [harm] Heroic Strike\n/say v2"},
        "WARRIOR/Mock": {"body": "#showtooltip Rend\n/cast [harm] Rend\n/say v2"},
        "WARRIOR/Slam": {"note": "Only the note changed."},
    }
    res, _ = parse(import_string(modified(recs, new)))
    d = diff(res, Lib.db.library, "WARRIOR")
    check(d.updated == 4, "diff: 4 updated records (got %s)" % d.updated)
    check(lua_table_to_list(d.plan.update) == ["WARRIOR/Ham", "WARRIOR/Mock"],
          "plan: unedited real macros with a new body are updated, note-only change is not (%s)" % lua_table_to_list(d.plan.update))
    check(lua_table_to_list(d.plan.edited) == ["WARRIOR/OP"], "plan: the hand-edited macro is reported as kept")
    text = preview(d)
    check(text.split("\n")[0] == "%d macros: 0 new, 4 updated, %d unchanged." % (len(recs), len(recs) - 4),
          "preview first line keeps the 5.6 wording: " + text.split("\n")[0])
    check(text.endswith("\n" + Ltxt.IMPORT_WILL_UPDATE.replace("%d", "2") + " " + Ltxt.IMPORT_WILL_KEEP_ONE),
          "preview second line: will update 2, keep 1 edited: %r" % text)
    check(T.bodyOf("Ham") != new["WARRIOR/Ham"]["body"], "preview/diff writes nothing")

    T.calls = lua.table()
    T.chat = lua.table()
    d = commit(res, "WARRIOR", 2)
    calls = lua_table_to_list(T.calls)
    check(calls == ["edit:Ham", "edit:Mock"], "re-import EditMacro'd exactly the unedited changed macros: %s" % calls)
    check(T.bodyOf("Ham") == new["WARRIOR/Ham"]["body"] and T.bodyOf("Mock") == new["WARRIOR/Mock"]["body"],
          "re-import pushed the new bodies to the real macros")
    check(lua.eval('R2FCharDB.created["WARRIOR/Ham"].hash == R2F.Library.Hash(TEST.bodyOf("Ham"))'),
          "stored hash follows the update (so the macro still counts as unedited)")
    check(T.bodyOf("OP") == "/say my own HS", "hand-edited real macro left untouched")
    check(lib_body("WARRIOR/OP") == new["WARRIOR/OP"]["body"], "library still takes the new version of the edited macro")
    check(d.applied == "now", "updates ran right away out of combat")
    chat = chat_lines(lua)
    check(any("updated 2 of your macros to the new version." in c for c in chat), "chat: updated 2")
    check(any("kept your edits to OP." in c for c in chat), "chat: kept the edited one, by name: %s" % chat)
    check(lua.eval('R2FCharDB.changed["WARRIOR/Ham"]') == "updated", "Changed flag set for an updated macro on a bar")
    check(lua.eval('R2FCharDB.changed["WARRIOR/OP"]') == "edited", "Changed flag (edited kind) for the kept macro on a bar")
    check(lua.eval('R2FCharDB.changed["WARRIOR/Mock"]') is None, "no Changed flag for an updated macro not on any bar")
    check(lua.eval('R2FCharDB.changed["WARRIOR/Slam"]') is None, "no Changed flag for a note-only change")
    check(lua.eval('R2FDB.changed') is None, "Changed flags are per character, not in R2FDB")

    # Same string again: nothing written, the edited one isn't re-reported.
    T.calls = lua.table()
    T.chat = lua.table()
    d = commit(res, "WARRIOR", 3)
    check(len(T.calls) == 0 and len(d.plan.update) == 0 and len(d.plan.edited) == 0, "identical re-import writes nothing")
    check(not any("kept your edits" in c for c in chat_lines(lua)), "identical re-import doesn't repeat the kept-edit note")

    # Combat during an import: EditMacro is queued (one job), not skipped, not an error.
    v3 = dict(new)
    v3["WARRIOR/Ham"] = {"body": "#showtooltip Victory Rush\n/cast [harm] Victory Rush\n/say v3"}
    v3["WARRIOR/Mock"] = {"body": "#showtooltip Rend\n/cast [harm] Rend\n/say v3"}
    res3, _ = parse(import_string(modified(recs, v3)))
    lua.execute('R2FCharDB.changed = {}')
    T.calls = lua.table()
    T.chat = lua.table()
    T.combat = True
    d = commit(res3, "WARRIOR", 4)  # the fake client raises if EditMacro runs in combat
    check(d.applied == "queued" and M.QueueSize() == 1, "import in combat queues ONE update job")
    check(len(T.calls) == 0 and T.bodyOf("Ham").endswith("v2"), "nothing written in combat")
    check(lib_body("WARRIOR/Ham").endswith("v3"), "library updated even in combat (SavedVariables only)")
    check(any(Ltxt.UPDATED_QUEUED.replace("%d", "2") in c for c in chat_lines(lua)), "chat says it will update after combat")
    check(lua.eval('R2FCharDB.changed["WARRIOR/Ham"]') == "updated", "queued update shows its Changed marker right away")
    # The player edits Rend before combat ends: the queued job must re-check and leave it.
    T.setBody("Mock", "/say edited in combat")
    T.combat = False
    M.RunQueue()
    check(T.bodyOf("Ham").endswith("v3") and M.QueueSize() == 0, "queued EditMacro runs on PLAYER_REGEN_ENABLED")
    check(T.bodyOf("Mock") == "/say edited in combat", "queued update re-checks: macro edited meanwhile is left alone")
    check(any("updated 1 of your macros to the new version." in c for c in chat_lines(lua)), "after-combat chat counts what was written")

    # Icon-only change on a macro without #showtooltip.
    icon_rec = next(r for r in recs if r["icon"] and not r["body"].startswith("#showtooltip"))
    M.Ensure(icon_rec["id"])
    res4, _ = parse(import_string(modified(recs, dict(v3, **{icon_rec["id"]: {"icon": "INV_Misc_Bomb_01"}}))))
    d = commit(res4, "WARRIOR", 5)
    check(lua_table_to_list(d.plan.update) == [icon_rec["id"]], "icon-only change is an update")
    check(lua.eval("(select(2, GetMacroInfo(GetMacroIndexByName(%r))))" % icon_rec["short"]) == "INV_Misc_Bomb_01",
          "new icon pushed to the real macro")

    # Ensure on a stale-but-unedited macro updates it before picking it up.
    lua.execute('R2F.Library.db.library["WARRIOR/Ham"].body = "#showtooltip Victory Rush\\n/cast Victory Rush"')
    T.cursor = None
    check(M.Ensure("WARRIOR/Ham") is True and T.cursor == "Ham" and T.bodyOf("Ham") == "#showtooltip Victory Rush\n/cast Victory Rush"
          and lua.eval("#CONFIRMS") == 0, "Ensure updates a stale unedited macro, then picks it up (no popup)")

    # Login sync (library changed by an import on another character).
    lua.execute('R2F.Library.db.library["WARRIOR/Ham"].body = "#showtooltip Victory Rush\\n/cast [harm] Victory Rush\\n/say alt"')
    lua.execute('R2FCharDB.changed = { ["PALADIN/HL"] = "updated", ["WARRIOR/Gone"] = "updated" }')
    T.chat = lua.table()
    check(M.SyncOnLogin() == 1 and T.bodyOf("Ham").endswith("/say alt"), "login sync updates this character's stale unedited macro")
    check(T.bodyOf("Mock") == "/say edited in combat", "login sync leaves edited macros alone")
    check(any("to the version in your library" in c for c in chat_lines(lua)), "login sync says so in chat")
    check(lua.eval('R2FCharDB.changed["PALADIN/HL"] == nil and R2FCharDB.changed["WARRIOR/Gone"] == nil'),
          "login drops Changed flags that could never be hovered")
    check(lua.eval('R2FCharDB.changed["WARRIOR/Ham"]') == "updated", "login sync marks the updated macro on a bar")
    T.combat = True
    lua.execute('R2F.Library.db.library["WARRIOR/Ham"].body = "#showtooltip Victory Rush\\n/say reload in combat"')
    check(M.SyncOnLogin() == 1 and M.QueueSize() == 1 and not T.bodyOf("Ham").endswith("combat"), "login sync in combat is queued")
    T.combat = False
    M.RunQueue()
    check(T.bodyOf("Ham").endswith("reload in combat"), "queued login sync runs after combat")

    # Flags go away with the library entry or the real macro.
    lua.execute('R2F.Library.SetChanged("WARRIOR/Ham", "updated") R2F.Library.Remove("WARRIOR/Ham")')
    check(lua.eval('R2FCharDB.changed["WARRIOR/Ham"]') is None, "Remove from library clears the Changed flag")
    lua.execute('R2F.Library.SetChanged("WARRIOR/Slam", "updated") R2F.Library.SetCreated("WARRIOR/Slam", nil)')
    check(lua.eval('R2FCharDB.changed["WARRIOR/Slam"]') is None, "forgetting the real macro clears the Changed flag")
    # Replace answers an "edited" Changed note.
    lua.execute('R2F.Library.SetChanged("WARRIOR/OP", "edited")')
    M.Ensure("WARRIOR/OP")
    lua.execute("CONFIRMS[#CONFIRMS].fn()")
    check(T.bodyOf("OP") == lib_body("WARRIOR/OP") and lua.eval('R2FCharDB.changed["WARRIOR/OP"]') is None,
          "Replace on an edited macro installs the new version and clears its flag")


def test_stance():
    """Warrior stance icon: shown per stance, lock, scale, slash commands, non-warriors."""
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    check(lua.eval("R2FStanceFrame ~= nil"), "stance: frame built for a Warrior")
    st = "R2FDB.stance"
    check(lua.eval(st + ".shown") is True and lua.eval(st + ".scale") == 1.25 and lua.eval(st + ".lock") is True, "stance: ticked profile, default size, locked")
    lua.execute("TEST.stanceIndex = 3 R2F.Stance.Update()")
    check(lua.eval("R2FStanceFrame.border ~= nil"), "stance: border texture exists")
    lua.execute(st + ".lock = false")
    lua.execute('SlashCmdList.R2F("stance lock")')
    check(lua.eval(st + ".lock") is True, "stance: /r2f stance lock locks")
    lua.execute('SlashCmdList.R2F("stance")')
    check(lua.eval(st + ".shown") is False, "stance: /r2f stance hides")
    lua.execute("R2F.Stance.SetScale(9)")
    check(lua.eval(st + ".scale") == 3, "stance: scale clamped to 3")
    lua.execute("R2F.Stance.SetScale(0.1)")
    check(lua.eval(st + ".scale") == 0.5, "stance: scale clamped to 0.5")
    lua.execute("R2F.Settings.Show()")
    check(lua.eval("R2FStanceScale ~= nil"), "stance: Settings has the size slider")
    lua.execute('SlashCmdList.R2F("help")')
    # Non-warrior: no frame, no Settings section, command only prints.
    lua = new_runtime()
    T = lua.eval("TEST")
    T.classToken = "PRIEST"
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    check(lua.eval("R2FStanceFrame == nil"), "stance: no frame for a Priest")
    lua.execute('SlashCmdList.R2F("stance")')
    lua.execute("R2F.Settings.Show()")
    check(lua.eval("R2FStanceScale == nil"), "stance: no Settings section for a Priest")


def import_string_k(records, keep=None):
    """import_string plus K records (ADDON_PLAN 15.1): keep = {CLASS: [every id on the site]}."""
    parts = ["\x1f".join(r[k] for k in FIELDS) for r in records]
    for cls, ids in (keep or {}).items():
        parts.append("\x1f".join(["K", cls, ",".join(ids)]))
    return "R2F1:" + base64.b64encode(("v=1\n" + "\x1e".join(parts)).encode("utf-8")).decode()


def test_import_replaces(fx):
    """ADDON_PLAN 15.1: the import string's K lines make an import remove what the site dropped."""
    recs = {r["id"]: r for r in fx["warriorUniversal"]["records"]}
    war = [i for i in recs if i.startswith("WARRIOR/")]
    anyc = [i for i in recs if i.startswith("ANY/")]
    HAM, SLAM, EXE, OP, KICK, DIS = ("WARRIOR/Ham", "WARRIOR/Slam", "WARRIOR/Exe",
                                     "WARRIOR/OP", "WARRIOR/Kick", "WARRIOR/Disarm")
    for i in (HAM, SLAM, EXE, OP, KICK, DIS):
        check(i in recs, "15.1 fixture has " + i)

    def fresh():
        lua = new_runtime()
        lua.execute("TEST.reset() R2FDB = nil R2FCharDB = nil R2F.Library.Init() R2F.playerClass = 'WARRIOR'")
        lua.globals().S = import_string_k([recs[i] for i in recs])  # whole library, no K
        lua.execute("R2F.Library.Apply(R2F.Import.Parse(S).records, 1)")
        return lua, lua.eval("TEST")

    def commit(lua, ids, keep, replace=False):
        lua.globals().S = import_string_k([recs[i] for i in ids], keep)
        lua.globals().REPLACE = replace
        lua.execute("PARSED = R2F.Import.Parse(S) D = R2F.Import.Commit(PARSED, 'WARRIOR', 2, { replace = REPLACE })")

    def has(lua, i):
        return lua.eval('R2F.Library.Get("%s") ~= nil' % i)

    def chat(lua):
        return "\n".join(lua.eval("TEST.chat[%d]" % n) for n in range(1, lua.eval("#TEST.chat") + 1))

    # --- Parse: K lines are read, not counted as skipped ---------------------
    lua = new_runtime()
    lua.globals().S = import_string_k([recs[HAM]], {"WARRIOR": [HAM, SLAM], "ANY": []})
    check(lua.eval("R2F.Import.Parse(S).skipped") == 0 and lua.eval("#R2F.Import.Parse(S).records") == 1,
          "15.1 parse: K lines are not records and not 'skipped'")
    check(lua.eval("R2F.Import.Parse(S).keep.WARRIOR['%s']" % SLAM) is True
          and lua.eval("R2F.Import.Parse(S).keep.WARRIOR['%s']" % OP) is None
          and lua.eval("next(R2F.Import.Parse(S).keep.ANY)") is None, "15.1 parse: keep sets (and an empty one)")
    lua.globals().S = import_string_k([recs[HAM]], {"NOPE": [HAM]})
    check(lua.eval("R2F.Import.Parse(S).skipped") == 1 and lua.eval("next(R2F.Import.Parse(S).keep)") is None,
          "15.1 parse: a K line for an unknown class is skipped as damaged")
    # The real site string carries K lines listing every id of each carried class.
    lua.globals().S = fx["warriorUniversal"]["string"]
    every = {c: {r["id"] for r in fx["everything"]["records"] if r["class"] == c} for c in ("WARRIOR", "ANY")}
    check(lua.eval("R2F.Import.Parse(S).skipped") == 0, "15.1 site string: nothing skipped")
    for c, ids in every.items():
        n = lua.eval("(function() local n = 0 for _ in pairs(R2F.Import.Parse(S).keep.%s) do n = n + 1 end return n end)()" % c)
        check(n == len(ids), "15.1 site string: K %s lists all %d ids on the site (%d)" % (c, len(ids), n))

    # --- Old string (no K lines): add-only, as before --------------------------
    lua, T = fresh()
    before = lua.eval("R2F.Library.Count()")
    commit(lua, [HAM], None)
    check(lua.eval("R2F.Library.Count()") == before and lua.eval("#D.gone") == 0
          and "removed from the site" not in lua.eval("R2F.Import.PreviewText(D)"),
          "15.1 old string without K: nothing removed, no removal line")

    # --- Removed id leaves; unpicked id stays; other classes untouched ------------
    lua, T = fresh()
    keep_war = [i for i in war if i != SLAM]          # the site dropped Slam
    commit(lua, [HAM], {"WARRIOR": keep_war})
    check(not has(lua, SLAM), "15.1 an id missing from K leaves the library")
    check(has(lua, HAM) and has(lua, EXE) and has(lua, OP), "15.1 macros the player didn't pick (still in K) stay")
    check(all(has(lua, i) for i in anyc), "15.1 a class without a K line is not touched (Universal)")
    check(lua.eval("#D.gone") == 1, "15.1 diff lists exactly the one removed id")
    pv = lua.eval("R2F.Import.PreviewText(D)")
    check("1 macro was removed from the site and leaves your library." in pv, "15.1 preview line (one): %r" % pv)
    check(lua.eval("R2F.Library.Count()") == len(recs) - 1, "15.1 library count after")

    # Plural wording + 'exist as game macros' count in the preview (before commit).
    lua, T = fresh()
    for i in (SLAM, EXE):
        lua.execute('R2F.Macros.Ensure("%s")' % i)
    lua.globals().S = import_string_k([recs[HAM]], {"WARRIOR": [i for i in war if i not in (SLAM, EXE, OP)]})
    lua.execute("PARSED = R2F.Import.Parse(S) DD = R2F.Import.Diff(PARSED, R2F.Library.db.library, 'WARRIOR')")
    pv = lua.eval("R2F.Import.PreviewText(DD)")
    check("3 macros were removed from the site and leave your library. 2 of them exist as game macros." in pv,
          "15.1 preview line (plural + game macros): %r" % pv)

    # --- Game macros: unedited+unused deleted; on a bar / edited kept, listed ----
    lua, T = fresh()
    for i in (SLAM, EXE, OP, KICK, DIS):
        lua.execute('R2F.Macros.Ensure("%s")' % i)
    T.actions[5] = "Kick"                               # on a bar
    lua.execute('TEST.setBody("OP", "/say mine")')      # edited by the player
    T.addMacro("Mine", "/dance", True)                  # the player's own macro
    T.chat = lua.table()
    keep = [i for i in war if i not in (SLAM, EXE, OP, KICK, DIS)]
    commit(lua, [HAM], {"WARRIOR": keep})
    check(T.bodyOf("Slam") is None and T.bodyOf("Exe") is None and T.bodyOf("Disarm") is None,
          "15.1 unedited, unused game macros of removed entries are deleted")
    check(T.bodyOf("Kick") is not None and T.bodyOf("OP") == "/say mine" and T.bodyOf("Mine") == "/dance",
          "15.1 on-bar and edited game macros (and the player's own) are kept")
    txt = chat(lua)
    check("deleted 3 game macros" in txt, "15.1 chat: deleted count: %r" % txt)
    check("kept, still on your bars: Kick" in txt and "kept, edited by you: OP" in txt, "15.1 chat lists the kept ones")
    check(not any(has(lua, i) for i in (SLAM, EXE, OP, KICK, DIS)), "15.1 all five left the library")
    check(lua.eval('R2F.Library.Created("WARRIOR/Kick") ~= nil') and lua.eval('R2F.Library.Created("WARRIOR/Slam") == nil'),
          "15.1 kept macros stay tracked (Tidy up can take them later); deleted ones are forgotten")
    T.actions[5] = None   # Kick leaves the bar: Tidy up now offers it
    check("Kick" in names_of(lua.eval("R2F.Macros.TidyCandidates()")), "15.1 a kept macro is Tidy-able once off the bars")

    # --- Still on the site but changed: updates in place, not removed -------------
    lua, T = fresh()
    lua.execute('R2F.Macros.Ensure("%s")' % HAM)
    T.actions[1] = "Ham"
    changed = dict(recs[HAM])
    changed["body"] = "#showtooltip\n/cast Hamstring (new)"
    lua.globals().S = import_string_k([changed], {"WARRIOR": war})
    lua.execute("PARSED = R2F.Import.Parse(S) D = R2F.Import.Commit(PARSED, 'WARRIOR', 2)")
    check(has(lua, HAM) and T.bodyOf("Ham") == changed["body"] and lua.eval("#D.gone") == 0,
          "15.1 changed-but-still-on-site macro updates in place and stays")

    # --- Combat: library change now, game macro deletion queued -------------------
    lua, T = fresh()
    lua.execute('R2F.Macros.Ensure("%s")' % SLAM)
    T.combat = True
    T.calls = lua.table()
    T.chat = lua.table()
    commit(lua, [HAM], {"WARRIOR": [i for i in war if i != SLAM]})
    check(not has(lua, SLAM) and T.bodyOf("Slam") is not None and lua.eval("R2F.Macros.QueueSize()") == 1,
          "15.1 combat: library entry gone at once, game macro delete queued")
    check("when combat ends" in chat(lua), "15.1 combat: queued message")
    T.combat = False
    lua.execute("R2F.Macros.RunQueue()")
    check(T.bodyOf("Slam") is None and lua.eval("R2F.Macros.QueueSize()") == 0, "15.1 combat: deleted after combat")
    # Combat with nothing to delete (only kept macros): no queue, lists printed.
    lua, T = fresh()
    lua.execute('R2F.Macros.Ensure("%s")' % KICK)
    T.actions[3] = "Kick"
    T.combat = True
    T.chat = lua.table()
    commit(lua, [HAM], {"WARRIOR": [i for i in war if i != KICK]})
    check(lua.eval("R2F.Macros.QueueSize()") == 0 and T.bodyOf("Kick") is not None
          and "kept, still on your bars: Kick" in chat(lua), "15.1 combat: nothing to delete -> nothing queued, kept listed")
    T.combat = False

    # --- Replace checkbox: everything of the carried classes not in the string -----
    lua, T = fresh()
    lua.execute('R2F.Macros.Ensure("%s")' % EXE)
    lua.globals().S = import_string_k([recs[HAM]], None)          # old-style string, one macro
    lua.execute("PARSED = R2F.Import.Parse(S) DD = R2F.Import.Diff(PARSED, R2F.Library.db.library, 'WARRIOR', { replace = true })")
    check(lua.eval("#DD.gone") == len(war) - 1, "15.1 replace: diff = all other Warrior macros")
    check("are not in this string and leave your library" in lua.eval("R2F.Import.PreviewText(DD)"), "15.1 replace: preview wording")
    commit(lua, [HAM], None, replace=True)
    check(has(lua, HAM) and not any(has(lua, i) for i in war if i != HAM), "15.1 replace: only the string's macros remain for the class")
    check(all(has(lua, i) for i in anyc), "15.1 replace: classes the string doesn't carry are untouched")
    check(T.bodyOf("Exe") is None, "15.1 replace: unedited unused game macro deleted too")
    lua, T = fresh()
    commit(lua, [HAM, SLAM], {"WARRIOR": war}, replace=True)
    check(lua.eval("R2F.Library.Count()") == 2 + len(anyc), "15.1 replace with a K string: unpicked Warrior macros go too")


def test_settings_tab(templates, fx):
    """ADDON_PLAN 15.2: Settings tab, Home as 'what's next', tree names, checked-glow fix."""
    lua = new_runtime(templates)
    tag = "templates" if templates else "fallbacks"
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    L = lua.eval("R2F.L")
    R2F_L_STANCE_SHOW = lua.eval("R2F.L.SETTINGS_STANCE_SHOW")
    MW = lua.eval("R2F.MainWindow")
    res = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")(fx["warriorUniversal"]["string"])[0]
    lua.eval("R2F.Library.Apply")(res.records, 1)

    # --- /r2f settings opens the settings page (the Settings and Setup tabs were folded into it) ---------
    lua.execute("R2F.MainWindow.Hide() SlashCmdList.R2F('settings')")
    check(MW.IsShown() is True and MW.CurrentTab() == "options", "%s: /r2f settings opens the settings page" % tag)
    title = lua.eval("R2F.MainWindow.Title()")
    check(title == "Road to Forever: Settings", "%s: settings title: %r" % (tag, title))
    for old in ("settings", "setup"):
        lua.execute("R2FDB.settings.lastTab = '%s' R2F.Library.Init()" % old)
        check(lua.eval("R2FDB.settings.lastTab") == "options", "a saved lastTab of '%s' becomes the settings page" % old)
    lua.execute("R2F.MainWindow.SelectTab('macros')")
    check(lua.eval("R2F.Settings.IsShown()") is False, "Settings.IsShown() false on another tab")

    # --- Home: plate, two cards, three shortcuts, nothing to set -------------------
    lua.execute("R2F.MainWindow.SelectTab('home')")
    ui = "R2F.Home.Controls()"
    check(lua.eval("%s.plate.line:GetText()" % ui).endswith("Level %d" % lua.eval("UnitLevel('player')")), "%s: the plate names class and level" % tag)
    check(lua.eval("%s.train:IsVisible() and %s.talent:IsVisible()" % (ui, ui)) is True, "%s: both cards" % tag)
    check(lua.eval("%s.talent.line:GetText()" % ui) == lua.eval("R2F.L.HOME_TALENT_PICK")
          and lua.eval("%s.talent.button.__text" % ui) == lua.eval("R2F.L.BTN_RECOMMENDED_BUILDS"),
          "%s: no followed build: a sentence and a button" % tag)
    lua.execute("%s.shortcuts.macros:Click()" % ui)
    check(MW.CurrentTab() == "macros", "%s: the macros shortcut opens the Macros tab" % tag)
    for short, page in (("waypoint", "arrow"), ("reminders", "icons")):
        lua.execute("R2F.MainWindow.SelectTab('home') %s.shortcuts.%s:Click()" % (ui, short))
        check(MW.CurrentTab() == "gameplay" and lua.eval("R2FDB.settings.gameplayPage") == page, "%s: the %s shortcut" % (tag, short))
    lua.execute("R2F.MainWindow.SelectTab('home')")
    find_frames(lua, "f.qsItem ~= nil", "QSB")
    check(lua.eval("#QSB") == 6 and lua.eval("QSB[1]:IsVisible()") is False, "%s: no settings on Home" % tag)

    # --- The settings page and Tweaks > Game ---------------------------------------
    lua.execute("R2F.MainWindow.Show('options')")
    for key in ("OPT_LOOK", "OPT_COMBAT", "SETTINGS_MINIMAP", "SETTINGS_MACROS", "OPT_MAINTENANCE", "SETUP_ALTS"):
        check(font_text(lua, "^" + lua.eval("R2F.L.%s" % key) + "$") is not None, "the settings page has the %s heading" % key)
    find_frames(lua, "f.__kind == 'Button' and f.__text == R2F.L.HOME_PROFS and f:IsVisible()", "PROFS")
    check(lua.eval("#PROFS") == 1, "Export professions is on the settings page")
    lua.execute("R2F.Options.Controls().slots[2]:Click()")
    check(lua.eval("R2FDB.settings.slotsFirst") == "account", "settings page: account slots first")
    lua.execute("R2F.Options.Controls().slots[1]:Click()")
    check(lua.eval("R2FDB.settings.slotsFirst") == "character", "settings page: character slots first")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('game')")
    check(lua.eval("QSB[1]:IsVisible() and QSB[6]:IsVisible()") is True, "%s: Quick settings are on Tweaks > Game" % tag)
    check(font_text(lua, "^" + lua.eval("R2F.L.QS_TITLE") + "$") is not None, "Game page heading")
    find_frames(lua, "f.__kind == 'Button' and f.__text == R2F.L.GP_RESET_PAGE", "RST")
    if lua.eval("#RST") == 1:
        check(lua.eval("RST[1]:IsVisible()") is False, "no Reset on the Game page")
    # Combat greys the Quick settings switches and the settings page's write buttons.
    lua.execute("R2FDB.settings.combatClose = false")
    T.combat = True
    T.fire("PLAYER_REGEN_DISABLED")
    check(lua.eval("QSB[1]:IsEnabled()") is False, "combat greys the Quick settings switches")
    lua.execute("R2F.MainWindow.Show('options')")
    check(lua.eval("R2F.Options.Controls().removeAll:IsEnabled() or R2F.Options.Controls().import:IsEnabled()") is False,
          "combat greys Import and Remove all")
    T.combat = False
    T.fire("PLAYER_REGEN_ENABLED")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('game')")
    check(lua.eval("QSB[1]:IsEnabled()") is True, "after combat they are enabled again")
    # The old floating panel and its button are gone.
    check(lua.eval("R2FSettings == nil"), "no floating Settings panel")
    check("R2FSettings" not in lua_table_to_list(lua.eval("UISpecialFrames")), "R2FSettings not in UISpecialFrames")

    # --- Macros page Options menu: where new macros go, Remove all ----------------------
    lua.execute("R2F.MainWindow.SelectTab('macros') R2F.MacroBook.OptionsMenu()")
    check(lua.eval("R2FMenu:IsShown()") is True and lua.eval("R2FMenu.rows[6].text.__text") == lua.eval("R2F.L.BTN_REMOVE_ALL"),
          "%s: Remove all is in the Macros Options menu" % tag)
    check(lua.eval("R2FMenu.rows[2].check.__tex") == "Interface\\Buttons\\UI-CheckBox-Check",
          "%s: Options menu: character slots first by default" % tag)
    lua.execute("R2FMenu.rows[3]:Click()")
    check(lua.eval("R2FDB.settings.slotsFirst") == "account", "%s: Options menu: account slots first" % tag)
    lua.execute("R2F.MacroBook.OptionsMenu() R2FMenu.rows[2]:Click()")
    check(lua.eval("R2FDB.settings.slotsFirst") == "character", "%s: Options menu: back to character slots" % tag)
    find_frames(lua, "f.__kind == 'Button' and f.__text == R2F.L.BTN_MACRO_OPTIONS and f.__shown", "OPTBTN")
    check(lua.eval("#OPTBTN") == 1, "%s: the Macros page has an Options button" % tag)

    # --- Black squares: checked glow + icon fallback --------------------------------
    lua.execute("R2F.MainWindow.SelectTab('macros') R2F.MacroBook.Refresh()")
    check(lua.eval("R2F.UI.FALLBACK_ICON") == "Interface\\Icons\\INV_Misc_QuestionMark", "fallback icon is a standard icon")
    lua.execute("""
      GLOWS, BADGLOWS = 0, 0
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'CheckButton' and f.__checked_tex_marker == nil then
          local c = f.GetCheckedTexture and f:GetCheckedTexture()
          if c and c.__tex ~= 'Interface\\\\Buttons\\\\UI-CheckBox-Check' then
            GLOWS = GLOWS + 1
            if c.__blend ~= 'ADD' or c.__tex ~= 'Interface\\\\Buttons\\\\ButtonHilight-Square' then BADGLOWS = BADGLOWS + 1 end
          end
        end
      end""")
    check(lua.eval("GLOWS") >= 3 and lua.eval("BADGLOWS") == 0,
          "%s: every class circle and side tab draws its selected state as an ADD-blended glow (%s, %s bad)"
          % (tag, lua.eval("GLOWS"), lua.eval("BADGLOWS")))
    check(lua.eval("""(function()
        for _, f in ipairs(TEST.allFrames) do
          if f.__kind == 'CheckButton' and f.GetCheckedTexture and f:GetCheckedTexture() then
            if f:GetCheckedTexture().__tex == 'Interface\\\\Buttons\\\\CheckButtonHilight' then return false end
          end
        end
        return true end)()"""), "the black-square texture (CheckButtonHilight) is no longer used for checked states")
    lua.execute("""
      local b = CreateFrame('CheckButton', nil, UIParent)
      R2F.UI.SetNormalIcon(b, nil)
      NORM1 = b:GetNormalTexture().__tex
      R2F.UI.SetNormalIcon(b, 'Interface\\\\Icons\\\\INV_Misc_Book_09')
      NORM2 = b:GetNormalTexture().__tex""")
    check(lua.eval("NORM1") == "Interface\\Icons\\INV_Misc_QuestionMark" and lua.eval("NORM2") == "Interface\\Icons\\INV_Misc_Book_09",
          "SetNormalIcon falls back to the question mark for an empty path")


def test_talented_perk():
    """The Talented legacy perk: build level = points + 9 - 5 with it on; setting defaults off;
    talentcalc.js uses the same arithmetic."""
    lua = new_runtime()
    lua.execute("R2FDB = nil R2FCharDB = nil R2F.Library.Init()")
    check(lua.eval("R2F.Talents.LevelFor(21, false)") == 30, "perk: 21 points = level 30 without the perk")
    check(lua.eval("R2F.Talents.LevelFor(26, true)") == 30, "perk: 26 points = level 30 with the perk")
    check(lua.eval("R2F.Talents.LevelFor(26, false)") == 35, "perk: 26 points = level 35 without the perk")
    check(lua.eval("R2F.Talents.LevelFor(0, true)") == 0, "perk: no points = no level")
    check(lua.eval("R2F.Library.db.settings.talented") is True, "perk: setting defaults to on (owner's setup)")
    js = open(os.path.join(ROOT, "talentcalc.js"), encoding="utf-8").read()
    check("points + 9 - perkRank()" in js and "TALENTED_RANK = 5" in js,
          "perk: talentcalc.js uses points + 9 - 5, the same as Talents.LevelFor")


# A saved file as 0.91.0 could leave it: a look and an arrow that no longer exist, and places the player chose.
OLD_DB_0_91 = """R2FDB = {
  settings = { theme = %r, lastTab = "gameplay", gameplayPage = "arrow", menuScale = 1.2, menuAlpha = 0.8,
               windowPos = { point = "CENTER", x = 111, y = -22 } },
  nav = { x = 40, y = 250, size = "large", style = %r },
  gameplay = { arrow3d = %s },
}"""


def test_removed_looks():
    """Overhaul phase 2: a save that names a cut look or arrow loads safely; places and sizes are not touched."""
    for theme in ("obsidian", "forge", "arcane", "scribe", "gnomish", "azeroth", "classic", "junk"):
        want = "codex"      # none of these saves has themeRev: phase 3 moves them all to Codex once
        for style, three in (("slab", True), ("dart", False)):
            lua = new_runtime()
            lua.execute(OLD_DB_0_91 % (theme, style, "true" if three else "false"))
            T = lua.eval("TEST")
            T.fire("ADDON_LOADED", "RoadToForever")
            T.fire("PLAYER_LOGIN")
            lua.execute("R2F.MainWindow.Show('gameplay') R2F.MainWindow.Show('home') R2F.MainWindow.Show('talents')")
            check(lua.eval("R2FDB.settings.theme") == want and lua.eval("R2F.Theme.Get().key") == want,
                  "old save: look %s loads as %s" % (theme, want))
            check(lua.eval("R2FDB.nav.style") == "gilded" and lua.eval("R2F.Nav.Style()") == ("gilded" if three else "flat"),
                  "old save: arrow %s (3D %s) loads as %s" % (style, three, "gilded" if three else "flat"))
            check(lua.eval("R2FDB.nav.x == 40 and R2FDB.nav.y == 250 and R2FDB.nav.size == 'large'") is True
                  and lua.eval("R2FDB.settings.windowPos == nil and R2FDB.settings.shellRev == 2") is True
                  and lua.eval("R2FDB.settings.menuScale == 1.2 and R2FDB.settings.menuAlpha == 0.8") is True,
                  "old save (%s): the arrow's place and size and the window size are kept; the old window spot goes once" % theme)
    size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(ADDON) for f in fs)
    check(size < 15 * 1000 * 1000, "the addon folder is under 15 MB (%.1f MB)" % (size / 1e6))


def test_repair_layout():
    """Overhaul phase 1: the Classic pages end inside the window, no empty talent heading, no countdown left."""
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("R2F.MainWindow.Show('home')")
    ww, wh = lua.eval("R2FMain.__w"), lua.eval("R2FMain.__h")
    pw, ph = lua.eval("R2F.UI.CONTENT.w"), lua.eval("R2F.UI.CONTENT.h")
    for tab in ("talents", "gameplay"):
        lua.execute("R2F.MainWindow.Show('%s')" % tab)
        find_frames(lua, "f.__parent == R2FMain and f.__kind == 'Frame' and f.__w == %d and f.__h == %d and f.__shown "
                         "and f.__point and f.__point[4] ~= nil" % (pw, ph), "PG")
        x, y = lua.eval("PG[1].__point[4]"), -lua.eval("PG[1].__point[5]")
        check(x + pw <= ww - 4 and y + ph <= wh - 4, "repair: the %s page (%d,%d %dx%d) ends inside the %dx%d window" % (tab, x, y, pw, ph, ww, wh))
    sf = "R2FGameplayScroll"
    right = lua.eval(sf + ".__point[2]") + lua.eval(sf + ".__w") + 16
    bottom = -lua.eval(sf + ".__point[3]") + lua.eval(sf + ".__h")
    check(right <= pw and bottom <= ph, "repair: the Tweaks scroll view and its bar fit the page (%d, %d)" % (right, bottom))
    lua.execute("R2F.GameplayTab.ShowPage('alerts')")
    check(lua.eval(sf + ".r2fContentHeight") <= lua.eval(sf + ".__h"), "repair: the Alerts page fits without scrolling")
    lua.execute("R2F.GameplayTab.ShowPage('arrow')")
    check(lua.eval("R2F.GameplayTab.Frames().track:IsShown()") is False, "repair: no scroll bar on a page that fits")
    lua.execute("R2F.GameplayTab.ShowPage('icons') local h = R2F.RemindersTab.height R2F.RemindersTab.height = 900 "
                "R2F.RemindersTab.OnReflow() R2F.RemindersTab.height = h")
    check(lua.eval("R2F.GameplayTab.Frames().track:IsShown()") is True, "repair: the scroll bar shows on a page that does not fit")
    check(lua.eval("R2F.GameplayTab.Frames().thumb:GetHeight()") < lua.eval("R2F.GameplayTab.Frames().track:GetHeight()"),
          "repair: the thumb is shorter than the track (it shows how much of the page is in view)")
    lua.execute("R2F.GameplayTab.ShowPage('alerts')")
    check(lua.eval("R2F.GameplayTab.Frames().track:IsShown()") is False, "repair: and goes again")
    # No followed build: the talent card says so after a layout pass too.
    lua.execute("R2F.MainWindow.Show('home') R2F.Home.Refresh() R2F.MainWindow.ApplyLook()")
    check(lua.eval("R2F.Home.Controls().talent.name:IsShown()") is False, "repair: no empty talent lines")
    lua.execute("R2F.Talents.NextPoint = function() return { name = 'A Point', icon = 'x', rank = 1, maxRank = 5, level = 12 } end "
                "R2F.Home.Refresh() R2F.MainWindow.ApplyLook()")
    check(lua.eval("R2F.Home.Controls().talent.name:GetText()") == "A Point (1/5)"
          and lua.eval("R2F.Home.Controls().talent.at:GetText()") == "at level 12", "repair: the next point shows when there is one")
    check(lua.eval("R2F.Home.LAUNCH_AT == nil and R2F.Home.UpdateCountdown == nil and R2F.L.HOME_COUNTDOWN_LIVE == nil") is True,
          "repair: the countdown is gone")
    find_frames(lua, "f.__kind == 'FontString' and type(f.__text) == 'string' and (f.__text:lower():find('launch') or f.__text:find('Forever is live'))", "LT")
    check(lua.eval("#LT") == 0, "repair: no launch text on any built page")
    stale = lua.eval("""(function() local bad = {} local function scan(v) if type(v) == 'table' then for _, x in pairs(v) do scan(x) end
      elseif type(v) == 'string' then local s = v:lower() if s:find('launch') or s:find('countdown to') or s:find('biznav') or s:find('best in slot') or s:find('/r2f plan') then bad[#bad + 1] = v end end end
      scan(R2F.L) return table.concat(bad, ' | ') end)()""")
    check(stale == "", "repair: no stale player-facing text: %s" % stale)


def test_repair_talent_retry():
    """A talent read that fails shows a quiet "reading" line while retries are left, red only after the last one."""
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("""R2F.Talents.ClassId = function() return 'priest' end
      R2F.Talents.Preview = function() return { error = R2F.L.TALENT_READ_FAILED_TAB } end
      TEST.timers = {} R2F.MainWindow.Show('talents')
      R2F.TalentPanel.SetBoardUnchecked('priest', '1')""")
    def status():
        find_frames(lua, "f.__kind == 'FontString' and (f.__text == R2F.L.TALENT_READING or f.__text == R2F.L.TALENT_READ_FAILED_TAB)", "ST")
        return lua.eval("ST[1] and ST[1].__text"), lua.eval("#ST")
    check(status() == (lua.eval("R2F.L.TALENT_READING"), 1), "retry: first failure only says it is reading: %s" % (status(),))
    lua.execute("R2F.TalentPanel.Refresh() R2F.TalentPanel.Refresh()")
    run = "local l = TEST.timers TEST.timers = {} for _, fn in ipairs(l) do fn() end"
    for _ in range(12):
        lua.execute(run)
    check(status()[0] == lua.eval("R2F.L.TALENT_READ_FAILED_TAB"), "retry: red once the retries are used up")
    lua.execute("R2F.TalentPanel.TalentsChanged() R2F.TalentPanel.Refresh()")
    check(status()[0] == lua.eval("R2F.L.TALENT_READING"), "retry: a talent event starts the retries again")
    lua.execute("R2F.Talents.Preview = function() return {} end")
    lua.execute(run)
    check(status()[1] == 0, "retry: the line goes away once the read works")


def test_bundle(fx):
    """The macros inside the addon (MacroData.lua): current with data.py, same as the site's export of
    everything, installed once per version at login."""
    r = subprocess.run([sys.executable, "build.py", "--check-macro-data"], cwd=ROOT, capture_output=True, text=True)
    check(r.returncode == 0, "MacroData.lua matches data.py (run python build.py)")
    lua = new_runtime()
    check(lua.eval("NS.MacroDataReal ~= nil and NS.MacroDataReal.string == nil") is False, "MacroData.lua defines the bundle")
    check(lua.eval("NS.MacroDataReal.string") == fx["everything"]["string"],
          "the bundled string is byte-identical to what the site's export tray writes for every macro")
    lua.execute("R2FDB = nil R2FCharDB = nil R2F.Library.Init() R2F.playerClass = 'WARRIOR'")
    check(lua.eval("R2F.Bundle.Pending()") is False, "no bundle in the runtime: nothing pending")
    lua.execute("R2F.MacroData = NS.MacroDataReal")
    check(lua.eval("R2F.Bundle.Pending()") is True, "fresh install: the bundle is pending")
    lua.execute("R2F.Bundle.Run()")
    total = len(fx["everything"]["records"])
    check(lua.eval("R2F.Library.Count()") == total, "bundle installs all %d macros" % total)
    check(lua.eval("R2FDB.bundleVersion") == lua.eval("R2F.MacroData.version") and lua.eval("R2F.Bundle.Pending()") is False,
          "the installed version is remembered")
    lua.execute("R2F.Library.Remove('ANY/Zoom')")
    lua.execute("R2F.Bundle.Run()")
    check(lua.eval("R2F.Library.Get('ANY/Zoom')") is None, "same version: login does not reinstall")
    lua.execute("R2FDB.bundleVersion = 'old' R2F.Bundle.Run()")
    check(lua.eval("R2F.Library.Get('ANY/Zoom') ~= nil"), "a new bundled version restores / updates the macros")


def test_planner():
    """0.37.0: loadouts and sharing over the addon channel (the build comes from the sandbox calculator)."""
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    js = talent_js()
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    use_fixture_data(lua, fxt["talents"], "warrior")
    set_game_talents(lua, fxt["talents"], js["classes"]["warrior"], {})
    lua.execute("TL = R2F.Talents")
    lua.execute("CX = R2F.TalentCalc.FromCode('warrior', '1') LINK = TL.SITE_URL .. R2F.TalentCalc.Body(CX)")
    lua.execute("P2 = TL.Preview(LINK).plan")
    check(lua.eval("P2 ~= nil and P2.total") == 1, "planner: a link built from the calculator previews with 1 point")
    # Loadouts
    lua.execute("R2FDB.loadouts = R2FDB.loadouts or {} ")
    lua.execute("LO = TL.SaveLoadout('Leveling', LINK)")
    check(lua.eval("LO ~= nil and LO.by == nil and #TL.Loadouts('warrior')") == 1, "planner: a loadout is saved")
    lua.execute("TL.SaveLoadout('Leveling', LINK)")
    check(lua.eval("#TL.Loadouts('warrior')") == 1, "planner: same name updates instead of duplicating")
    check(lua.eval("TL.SaveLoadout('', LINK)") is None and lua.eval("TL.SaveLoadout('x', 'junk')") is None,
          "planner: empty name / bad link are refused")
    # Sharing
    T.addonSent = lua.table()
    lua.execute("TEST.addonSent = {}")
    check(lua.eval("TL.ShareLoadout(LO, 'PARTY')") is True and lua.eval("#TEST.addonSent") == 1
          and lua.eval("TEST.addonSent[1][1]") == "R2FT" and lua.eval("TEST.addonSent[1][3]") == "PARTY",
          "planner: share sends one R2FT message to the channel")
    lua.execute("MSG = TEST.addonSent[1][2]")
    lua.execute("TL.DeleteLoadout(LO.id)")
    check(lua.eval("#TL.Loadouts('warrior')") == 0, "planner: delete removes it")
    lua.execute("TL.OnAddonMessage('R2FT', MSG, 'PARTY', 'Bob-Realm')")
    check(lua.eval("#TL.Loadouts('warrior')") == 1 and lua.eval("TL.Loadouts('warrior')[1].by") == "Bob",
          "planner: a received loadout is saved, marked with the sender")
    lua.execute("TL.OnAddonMessage('R2FT', 'L\\tBad\\tnonsense', 'PARTY', 'Eve-Realm')")
    lua.execute("TL.OnAddonMessage('R2FT', MSG, 'PARTY', UnitName('player') .. '-Realm')")
    lua.execute("TL.OnAddonMessage('XXXX', MSG, 'PARTY', 'Zed-Realm')")
    check(lua.eval("#TL.Loadouts('warrior')") == 1, "planner: bad body, own name and wrong prefix are ignored")


def test_talent_cache_and_clear():
    """The Talents tab's "couldn't read your talents": names not loaded yet must not fail the read once a good read
    exists, and the Clear button gives an empty board to build from."""
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    js = talent_js()
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    set_game_talents(lua, fxt["talents"], js["classes"]["warrior"], {})
    lua.execute("TL = R2F.Talents")
    lua.execute("GOOD = TL.ReadTrees() GOODHASH = TL.Hash(GOOD)")
    check(lua.eval("GOOD ~= nil and #GOOD") == 3, "talent cache: a normal read gives 3 panes")
    check(lua.eval("R2FCharDB.talentCache ~= nil and #R2FCharDB.talentCache.trees") == 3, "talent cache: the structure is saved per character")
    # Names not loaded yet (the spell data is missing): the live read cannot finish...
    lua.execute("""
      REAL_NAME, REAL_INFO = C_Spell.GetSpellName, GetSpellInfo
      C_Spell.GetSpellName = function() return nil end
      GetSpellInfo = nil
      C_Traits.GetNodeInfo_real = C_Traits.GetNodeInfo
    """)
    check(lua.eval("TL.ReadTrees() ~= nil and #TL.ReadTrees()") == 3, "talent cache: with names not loaded, the last good structure is used")
    check(lua.eval("TL.Hash(TL.ReadTrees())") == lua.eval("GOODHASH"), "talent cache: same names in the same order (same ~hash)")
    # ... but a config that is really unreadable is still nil, not a stale guess
    lua.execute("TEST.traitsReady = false")
    check(lua.eval("TL.ReadTrees()") is None, "talent cache: no config -> nil even with a cache")
    lua.execute("TEST.traitsReady = true C_Spell.GetSpellName = REAL_NAME GetSpellInfo = REAL_INFO")
    # Reset
    lua.execute("R2F.MainWindow.Show('talents')")
    lua.execute("R2F.TalentPanel.Clear()")
    check(lua.eval("R2F.TalentPanel.CurrentBody() ~= nil"), "talent clear: Reset leaves an empty board with a link")
    check(lua.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())") == 0, "talent clear: the reset board has no points")
    check(lua.eval("R2FCharDB.lastTalentLink ~= nil"), "talent clear: the board is remembered")


def test_waypoint():
    """Waypoint.lua: map names to uiMapIDs, the BiZNav arrow, the /way line, dungeon entrances, /r2f here."""
    # --- Map resolution -------------------------------------------------------------------------------
    lua, T = waypoint_runtime()
    check(lua.eval("R2F.Waypoint.ResolveMap('Dun Morogh', 1426)") == 1426, "15.5 map hint used when its name matches")
    check(lua.eval("R2F.Waypoint.ResolveMap('Dun Morogh', 555)") == 1426, "15.5 wrong hint ignored; name lookup prefers the zone map over the dungeon one")
    check(lua.eval("R2F.Waypoint.ResolveMap('ironforge')") == 1455, "15.5 name lookup is case-insensitive")
    check(lua.eval("R2F.Waypoint.ResolveMap('Zephras Isle')") is None, "15.5 a zone this client doesn't have resolves to nil")
    check(lua.eval("R2F.Waypoint.ResolveMap(nil)") is None, "15.5 no zone name -> nil")
    lua.execute("C_Map = nil R2F.Waypoint.ResetMapCache()")
    check(lua.eval("R2F.Waypoint.ResolveMap('Dun Morogh')") is None, "15.5 no C_Map at all -> nil, no error")
    lua.execute(PLAN_MAPS_LUA + " R2F.Waypoint.ResetMapCache()")
    check(lua.eval("R2F.Waypoint.ResolveMap('Burning Steppes')") == 1428, "15.5 the map list is rebuilt when C_Map shows up later")

    # --- Waypoint paths: our arrow (BiZNav), the /way line, check points ---------------------------
    exact = "{ zone = 'Dun Morogh', mapHint = 1426, x = 29.9, y = 71.2, label = 'Anvilmar', conf = 'exact' }"
    lua, T = waypoint_runtime(nav=True)
    T.chat = lua.table()
    lua.execute("R = R2F.Waypoint.Go(%s)" % exact)
    tgt = lua.eval("R2F.Nav.Target()")
    check(lua.eval("R") == "arrow" and tgt is not None and tgt.mapID == 1426 and tgt.x == 29.9 and tgt.label == "Anvilmar",
          "BiZNav: the Waypoint button points the arrow at mapID x y")
    check("arrow: Anvilmar" in chat_all(lua) and lua.eval("R2FNavFrame:IsShown()") is True, "BiZNav: chat confirms and the arrow shows")
    T.chat = lua.table()
    lua.execute("R = R2F.Waypoint.Go({ zone = 'Zephras Isle', x = 10, y = 20, label = 'Valanaar', conf = 'approx' })")
    check(lua.eval("R") == "line" and "/way Zephras Isle 10 20 Valanaar" in chat_all(lua)
          and "no map called Zephras Isle" in chat_all(lua) and lua.eval("R2F.Nav.Target().label") == "Anvilmar",
          "BiZNav: unknown map prints the /way line and keeps the old arrow")
    T.chat = lua.table()
    lua.execute("R = R2F.Waypoint.Go({ zone = 'Zephras Isle', label = 'Valanaar', conf = 'check' })")
    check(lua.eval("R") is None and chat_all(lua) == "", "15.5 check points: no waypoint, nothing printed")
    lua, T = waypoint_runtime(nav=False)
    T.chat = lua.table()
    lua.execute("R = R2F.Waypoint.Go(%s)" % exact)
    check(lua.eval("R") == "line" and "/way Dun Morogh 29.9 71.2 Anvilmar" in chat_all(lua) and lua.eval("R2F.Nav.Target()") is None,
          "BiZNav: a client without GetWorldPosFromMapPos gets the /way line: %r" % chat_all(lua))
    check(lua.eval("R2F.Nav.Supported()") is False and lua.eval("R2F.Waypoint.HasPosition({ conf = 'check' })") is False
          and lua.eval("R2F.Waypoint.HasPosition({ conf = 'exact', x = 1, y = 2 })") is True, "BiZNav Supported / HasPosition")

    # --- The arrow: direction, distance, other continent, no position, arrival, clear --------------------
    lua, T = waypoint_runtime(nav=True)
    lua.execute("R2F.Library.db.gameplay.arrow3d = false")   # the flat dart rotates; the 3D arrow picks a frame
    lua.execute("TEST.hereMap = 1426 TEST.herePos = { 0.5, 0.5 }")
    def arrow(facing, x, y):
        lua.execute("TEST.facing = %r R2F.Nav.SetTarget(1426, %r, %r, 'Spot', 'Dun Morogh')" % (facing, x, y))
        lua.execute("R2FNavFrame:Fire('OnUpdate', 1)")
        return lua.eval("R2FNavFrame.arrow.__rotation"), lua.eval("R2FNavFrame.dist.__text")
    import math
    rot, dist = arrow(0, 50, 40)
    check(abs(rot) < 1e-9 and dist == "100 yd", "BiZNav: target 100 yd north, facing north -> straight up: %r %r" % (rot, dist))
    rot, _ = arrow(0, 60, 50)
    check(abs(rot + math.pi / 2) < 1e-9, "BiZNav: target east, facing north -> arrow turned right (clockwise): %r" % rot)
    rot, _ = arrow(0, 40, 50)
    check(abs(rot - math.pi / 2) < 1e-9, "BiZNav: target west -> arrow turned left: %r" % rot)
    rot, _ = arrow(math.pi / 2, 50, 40)
    check(abs(rot + math.pi / 2) < 1e-9, "BiZNav: facing west, target north -> arrow turned right: %r" % rot)
    rot, _ = arrow(0, 50, 60)
    check(abs(abs(rot) - math.pi) < 1e-9, "BiZNav: target south -> arrow points down: %r" % rot)
    _, dist = arrow(0, 50, 0)  # 500 yd north, on the map's top edge
    check(dist == "500 yd", "BiZNav: a target on the map's edge still measures: %r" % dist)
    lua.execute("R2F.Nav.SetTarget(1426, 99.5, 99.5, 'Corner', 'Dun Morogh') R2FNavFrame:Fire('OnUpdate', 1)")
    check(abs(lua.eval("R2FNavFrame.arrow.__rotation") + 3 * math.pi / 4) < 1e-6,
          "BiZNav: south-east corner target (probe flipped at the edge) -> down-right: %r" % lua.eval("R2FNavFrame.arrow.__rotation"))
    lua.execute("R2F.Nav.SetTarget(1455, 50, 50, 'IF', 'Ironforge') R2FNavFrame:Fire('OnUpdate', 1)")
    check(lua.eval("R2FNavFrame.arrow:IsShown()") is False and "another continent (Ironforge)" in lua.eval("R2FNavFrame.dist.__text"),
          "BiZNav: another continent hides the arrow and says so")
    lua.execute("R2F.Nav.SetTarget(1426, 50, 40, 'Spot', 'Dun Morogh') TEST.hereMap = nil R2FNavFrame:Fire('OnUpdate', 1)")
    check(lua.eval("R2FNavFrame.arrow:IsShown()") is False and lua.eval("R2FNavFrame.dist.__text") == "no position here",
          "BiZNav: no player position (instance) hides the arrow")
    check(lua.eval("R2F.Nav.SetTarget(9999, 50, 50, 'X', 'Nowhere')") is False, "BiZNav: a map with no world position is refused")
    T.chat = lua.table()
    lua.execute("TEST.hereMap = 1426 TEST.herePos = { 0.5, 0.405 } R2FNavFrame:Fire('OnUpdate', 1)")
    check(lua.eval("R2F.Nav.Target()") is None and lua.eval("R2FNavFrame:IsShown()") is False and "arrived: Spot" in chat_all(lua),
          "BiZNav: within 10 yd the target is reached, cleared and announced")
    lua.execute("R2F.Nav.SetTarget(1426, 50, 40, 'Spot', 'Dun Morogh') R2FNavFrame:Fire('OnMouseUp', 'RightButton')")
    check(lua.eval("R2F.Nav.Target()") is None and lua.eval("R2FNavFrame:IsShown()") is False, "BiZNav: right-click clears the arrow")
    lua.execute("R2FNavFrame.__cx, R2FNavFrame.__cy = 30, 40 R2FNavFrame:Fire('OnDragStart') R2FNavFrame:Fire('OnDragStop')")
    check(lua.eval("R2FDB.nav.x") == 30 and lua.eval("R2FDB.nav.y") == 40, "BiZNav: dragging saves the arrow position")
    # /r2f way and /r2f clear
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("way Dun Morogh 47.4 52.5 Kharanos Inn")')
    tgt = lua.eval("R2F.Nav.Target()")
    check(tgt is not None and tgt.mapID == 1426 and tgt.x == 47.4 and tgt.y == 52.5 and tgt.label == "Kharanos Inn"
          and "arrow: Kharanos Inn" in chat_all(lua), "BiZNav: /r2f way Zone x y label sets the arrow, label keeps its capitals")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("way dun morogh 10, 20")')
    check(lua.eval("R2F.Nav.Target().x") == 10 and "dun morogh 10.0, 20.0" in chat_all(lua), "BiZNav: /r2f way without a label names the spot")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("way Nowhere 1 2 spot")')
    check("no map called Nowhere" in chat_all(lua), "BiZNav: an unknown zone followed by a label says so")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("way")')
    lua.execute('SlashCmdList.R2F("way Dun Morogh 147 2")')
    check(chat_all(lua).count("usage: /bizway") == 2, "BiZNav: /r2f way without coordinates (or out of range) shows the usage")
    # /bizway: x y in the zone you are in, a label before the numbers, clear, size
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2FWAY("45 34")')
    tgt = lua.eval("R2F.Nav.Target()")
    check(tgt is not None and tgt.mapID == 1426 and tgt.x == 45 and tgt.y == 34 and tgt.label == "Dun Morogh 45.0, 34.0",
          "BiZNav: /bizway x y points at that spot in the zone you are in")
    lua.execute('SlashCmdList.R2FWAY("go here 45 34")')
    tgt = lua.eval("R2F.Nav.Target()")
    check(tgt.mapID == 1426 and tgt.label == "go here" and tgt.x == 45, "BiZNav: /bizway go here 45 34 = label + spot in your zone")
    lua.execute('SlashCmdList.R2FWAY("12 13 Camp")')
    check(lua.eval("R2F.Nav.Target().label") == "Camp", "BiZNav: /bizway x y label")
    lua.execute('SlashCmdList.R2FWAY("Dun Morogh 47.4 52.5")')
    check(lua.eval("R2F.Nav.Target().x") == 47.4, "BiZNav: /bizway zone x y still works")
    lua.execute('SlashCmdList.R2FWAY("size large")')
    check(lua.eval("R2FDB.nav.size") == "large" and abs(lua.eval("R2FNavFrame:GetScale()") - 1.8) < 1e-9
          and "arrow size: Large" in chat_all(lua), "BiZNav: /bizway size large saves and scales the arrow")
    lua.execute('SlashCmdList.R2FWAY("size huge")')
    check(lua.eval("R2FDB.nav.size") == "large", "BiZNav: an unknown size changes nothing")
    lua.execute('SlashCmdList.R2FWAY("clear")')
    check(lua.eval("R2F.Nav.Target()") is None, "BiZNav: /bizway clear")
    lua.execute("TEST.hereMap = nil")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2FWAY("45 34")')
    check("couldn't read your position" in chat_all(lua) and lua.eval("R2F.Nav.Target()") is None,
          "BiZNav: /bizway x y where the game gives no zone says so")
    lua.execute("TEST.hereMap = 1426")

    # World map: pin at the target, Alt + right-click sets the arrow.
    lua.execute("""
      local wm = CreateFrame('Frame', 'WorldMapFrame', UIParent)
      wm.ScrollContainer = CreateFrame('Frame', nil, wm)
      wm.ScrollContainer.Child = CreateFrame('Frame', nil, wm.ScrollContainer)
      wm.ScrollContainer.Child.GetWidth = function() return 1000 end
      wm.ScrollContainer.Child.GetHeight = function() return 600 end
      wm.mapID = 1426
      wm.GetMapID = function(self) return self.mapID end
      wm.ScrollContainer.GetNormalizedCursorPosition = function() return TEST.cursor[1], TEST.cursor[2] end
      TEST.alt = false
      function IsAltKeyDown() return TEST.alt end
    """)
    check(lua.eval("R2F.Nav.HookMap()") is True, "BiZNav: the world map is hooked once it exists")
    lua.execute("R2F.Nav.SetTarget(1426, 40, 25, 'Spot', 'Dun Morogh') WorldMapFrame:Show() R2F.Nav.UpdatePin()")
    pt = lua.eval("R2FNavPin.__point")
    check(lua.eval("R2FNavPin:IsShown()") is True and pt is not None and abs(pt[4] - 400) < 1e-6 and abs(pt[5] + 150) < 1e-6,
          "BiZNav: the map pin sits at the target on its own map")
    lua.execute("WorldMapFrame.mapID = 1455 R2F.Nav.UpdatePin()")
    check(lua.eval("R2FNavPin:IsShown()") is False, "BiZNav: no pin on a map the target is not on")
    lua.execute("WorldMapFrame.mapID = 1426 WorldMapFrame:Hide() R2F.Nav.UpdatePin()")
    check(lua.eval("R2FNavPin:IsShown()") is False, "BiZNav: no pin while the map is closed")
    lua.execute("WorldMapFrame:Show() R2F.Nav.Clear()")
    check(lua.eval("R2FNavPin:IsShown()") is False, "BiZNav: clearing the arrow removes the pin")
    lua.execute("TEST.cursor = { 0.3, 0.6 } WorldMapFrame.ScrollContainer:Fire('OnMouseDown', 'RightButton')")
    check(lua.eval("R2F.Nav.Target()") is None, "BiZNav: a plain right-click on the map does nothing")
    T.chat = lua.table()
    lua.execute("TEST.alt = true WorldMapFrame.ScrollContainer:Fire('OnMouseDown', 'RightButton')")
    tgt = lua.eval("R2F.Nav.Target()")
    check(tgt is not None and tgt.mapID == 1426 and abs(tgt.x - 30) < 1e-9 and abs(tgt.y - 60) < 1e-9
          and "arrow: Dun Morogh 30.0, 60.0" in chat_all(lua), "BiZNav: Alt + right-click on the map sets the arrow there")
    lua.execute("R2F.Nav.Clear() WorldMapFrame.ScrollContainer:Fire('OnMouseDown', 'LeftButton')")
    check(lua.eval("R2F.Nav.Target()") is None, "BiZNav: Alt + left-click does nothing")
    lua.execute("TEST.alt = false R2F.Nav.SetTarget(1426, 50, 20, 'Spot', 'Dun Morogh')")

    # Tweaks > Waypoint arrow: Small / Medium / Large buttons; Reset page puts Medium back.
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('arrow')")
    find_frames(lua, "f.__kind == 'Button' and f.navSize ~= nil", "SIZEBTN")
    names = sorted(lua.eval("SIZEBTN[%d].navSize" % i) for i in range(1, lua.eval("#SIZEBTN") + 1))
    check(names == ["large", "medium", "small"], "BiZNav: Tweaks has Small / Medium / Large arrow buttons: %r" % names)
    lua.execute("for _, b in ipairs(SIZEBTN) do if b.navSize == 'small' then b:Click() end end")
    check(lua.eval("R2FDB.nav.size") == "small" and abs(lua.eval("R2FNavFrame:GetScale()") - 1.0) < 1e-9,
          "BiZNav: clicking Small saves and applies it")
    lua.execute("R2F.GameplayTab.ResetPage()")
    check(lua.eval("R2FDB.nav.size") == "medium", "BiZNav: Reset page on Waypoint arrow puts the arrow back to Medium")

    # Questie: Ctrl + click on a map icon calls TomTom:AddWaypoint(uiMapId, x/100, y/100, {title, crazy, from})
    # and, on the next click, TomTom:RemoveWaypoint(saved) first (same icon = toggle off).
    check(lua.eval("TomTom") is None, "BiZNav: the stand-in is not installed until the switch is ticked")
    lua.execute("R2F.Gameplay.SetOn('tomtomshim', true)")
    check(lua.eval("TomTom == R2F.Nav.TomTomShim") is True, "BiZNav: without TomTom the stand-in is installed once ticked")
    T.chat = lua.table()
    lua.execute("QWP = TomTom:AddWaypoint(1426, 0.3, 0.7, { title = 'Wendigo', crazy = true, from = 'Questie' })")
    tgt = lua.eval("R2F.Nav.Target()")
    check(tgt is not None and tgt.mapID == 1426 and abs(tgt.x - 30) < 1e-9 and abs(tgt.y - 70) < 1e-9 and tgt.label == "Wendigo"
          and lua.eval("QWP[1] == 1426 and QWP[2] == 0.3 and QWP[3] == 0.7 and QWP.title == 'Wendigo' and QWP.from == 'Questie'")
          and "arrow: Wendigo" in chat_all(lua), "BiZNav: Questie's AddWaypoint points the arrow and returns the waypoint it keeps")
    lua.execute("TomTom:RemoveWaypoint({ 1426, 0.1, 0.1 })")
    check(lua.eval("R2F.Nav.Target() ~= nil"), "BiZNav: removing a different waypoint keeps the arrow")
    lua.execute("TomTom:RemoveWaypoint(QWP)")
    check(lua.eval("R2F.Nav.Target()") is None, "BiZNav: Questie's RemoveWaypoint (same icon again) clears the arrow")
    check(lua.eval("TomTom:AddWaypoint(9999, 0.5, 0.5, { title = 'X' })") is None, "BiZNav: a map with no world position returns nil")
    # The other calls addons make on TomTom must exist and never raise (they answer like TomTom with nothing to show).
    lua.execute("TomTom:SetCrazyArrow({ 1426, 0.4, 0.6, title = 'Crazy' }, 5, 'Crazy')")
    tgt = lua.eval("R2F.Nav.Target()")
    check(tgt is not None and abs(tgt.x - 40) < 1e-9 and tgt.label == "Crazy", "BiZNav: TomTom:SetCrazyArrow points the arrow")
    lua.execute("TomTom:ClearCrazyArrow()")
    check(lua.eval("R2F.Nav.Target()") is None, "BiZNav: TomTom:ClearCrazyArrow clears the arrow")
    lua.execute("TomTom:AddMFWaypoint(1426, 0, 0.2, 0.3, { title = 'MF' })")
    check(lua.eval("R2F.Nav.Target() ~= nil"), "BiZNav: TomTom:AddMFWaypoint is accepted")
    lua.execute("TomTom:ClearAllWaypoints()")
    check(lua.eval("R2F.Nav.Target()") is None and lua.eval("TomTom:WaypointExists(1426, 0.2, 0.3)") is False
          and lua.eval("TomTom:GetClosestWaypoint()") is None, "BiZNav: ClearAllWaypoints / WaypointExists / GetClosestWaypoint answer safely")
    lua.execute("TomTom = nil C_AddOns = C_AddOns or {} OLD_LOADED = C_AddOns.IsAddOnLoaded "
                "C_AddOns.IsAddOnLoaded = function(n) return n == 'TomTom' end")
    check(lua.eval("R2F.Nav.InstallTomTomShim()") is False and lua.eval("TomTom") is None,
          "BiZNav: no stand-in when the real TomTom addon is loaded")
    lua.execute("REAL = { AddWaypoint = function() end } TomTom = REAL C_AddOns.IsAddOnLoaded = OLD_LOADED")
    check(lua.eval("R2F.Nav.InstallTomTomShim()") is False and lua.eval("TomTom == REAL"), "BiZNav: never replaces an existing TomTom table")
    lua.execute("TomTom = R2F.Nav.TomTomShim")
    lua.execute("R2F.Nav.SetTarget(1426, 50, 20, 'Spot', 'Dun Morogh')")

    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("clear")')
    check(lua.eval("R2F.Nav.Target()") is None and chat_all(lua) == "", "BiZNav: /r2f clear removes the arrow")
    lua.execute('SlashCmdList.R2F("clear")')
    check("no arrow set" in chat_all(lua), "BiZNav: /r2f clear with nothing set says so")
    check(lua.eval("R2F.Waypoint.MayHaveMoved({ conf = 'classic' })") is True and lua.eval("R2F.Waypoint.MayHaveMoved({ conf = 'approx' })") is True
          and lua.eval("R2F.Waypoint.MayHaveMoved({ conf = 'exact' })") is False, "15.5 classic / approx get the 'may have moved' note, exact does not")

    # --- /r2f here ---------------------------------------------------------------------------------------------
    lua, T = waypoint_runtime()
    T.chat = lua.table()
    lua.execute("TEST.hereMap = 1426 TEST.herePos = { 0.474, 0.525 }")
    lua.execute('SlashCmdList.R2F("here")')
    txt = chat_all(lua)
    check("here: Dun Morogh (uiMapID 1426) 47.4, 52.5" in txt and "/way Dun Morogh 47.4 52.5" in txt, "15.5 /r2f here prints zone, uiMapID, x, y and a /way line: %r" % txt)
    T.chat = lua.table()
    lua.execute("TEST.hereMap = nil")
    lua.execute('SlashCmdList.R2F("here")')
    check("couldn't read your position" in chat_all(lua), "15.5 /r2f here without a map says so")
    T.chat = lua.table()
    lua.execute("TEST.hereMap = 1426 TEST.herePos = nil")
    lua.execute('SlashCmdList.R2F("here")')
    check("couldn't read your position" in chat_all(lua), "15.5 /r2f here without a position says so")


def test_dungeon_entrances():
    """A plan point with `dungeon` takes its position from the game's own map (the entrances Leatrix Maps draws)."""
    lua, T = waypoint_runtime(True, True, True)
    # Dun Morogh (1426) gets an entrance called "City of Dalaran", position as the game gives it (0..1 vector).
    lua.execute("""
      C_EncounterJournal = { GetDungeonEntrancesForMap = function(id)
        if id == 1426 then
          return { { areaPoiID = 1, name = 'City of Dalaran', position = { GetXY = function() return 0.25, 0.5 end } } }
        end
        return {}
      end }
      PT = { zone = 'Alterac Mountains', label = 'City of Dalaran (sewers)', dungeon = 'City of Dalaran', conf = 'check' }
    """)
    check(lua.eval("R2F.Waypoint.HasPosition(PT)") is True, "entrance: a dungeon point has a position once the game's map knows the entrance")
    check(lua.eval("R2F.Waypoint.EntranceFor('city of dalaran').mapID") == 1426 and lua.eval("R2F.Waypoint.EntranceFor('City of Dalaran').x") == 25,
          "entrance: the game's 0..1 position becomes map percent (25, 50)")
    check(lua.eval("R2F.Waypoint.EntranceFor('Dalaran').y") == 50, "entrance: a name that is part of the entrance's name still finds it")
    check(lua.eval("R2F.Waypoint.EntranceFor('Gnomeregan')") is None, "entrance: an unknown dungeon has none")
    lua.execute("R = R2F.Waypoint.Go(PT)")
    check(lua.eval("R") == "arrow" and lua.eval("R2F.Nav.Target().x") == 25 and lua.eval("R2F.Nav.Target().label") == "City of Dalaran (sewers)",
          "entrance: the Waypoint button points the arrow at the entrance")
    # No such API (a client without it): no position, no error.
    lua2, _ = waypoint_runtime(True, True, True)
    lua2.execute("C_EncounterJournal = nil PT = { zone = 'Alterac Mountains', label = 'x', dungeon = 'City of Dalaran', conf = 'check' }")
    check(lua2.eval("R2F.Waypoint.HasPosition(PT)") is False and lua2.eval("R2F.Waypoint.Go(PT)") is None,
          "entrance: without the API the point stays 'position not known yet'")


def test_corpse_arrow():
    """On death the arrow points at the corpse; alive again, the arrow from before comes back."""
    lua, T = waypoint_runtime(True, True, True)
    lua.execute("""
      TEST.hereMap = 1426
      TEST.ghost = false
      UnitIsGhost = function() return TEST.ghost end
      TEST.corpse = { 0.3, 0.6 }
      C_DeathInfo = { GetCorpseMapPosition = function(id)
        if id == 1426 and TEST.corpse then return { GetXY = function() return TEST.corpse[1], TEST.corpse[2] end } end
      end }
      R2F.Library.db.gameplay.corpsearrow = true
      R2F.Nav.Clear()
      R2F.Nav.SetTarget(1426, 40, 50, 'Anvilmar', 'Dun Morogh')
    """)
    check(lua.eval("R2F.Gameplay.IsOn('corpsearrow')") is True, "corpse arrow: ticked on")
    T.fire("PLAYER_DEAD")
    check(lua.eval("R2F.Nav.Target().label") == "Your corpse" and lua.eval("R2F.Nav.Target().x") == 30 and lua.eval("R2F.Nav.Target().y") == 60,
          "corpse arrow: dying points the arrow at the corpse (map percent 30, 60)")
    lua.execute("TEST.ghost = true")
    T.fire("PLAYER_ALIVE")
    check(lua.eval("R2F.Nav.Target().label") == "Your corpse", "corpse arrow: releasing (a ghost) keeps it on the corpse")
    lua.execute("TEST.ghost = false")
    T.fire("PLAYER_UNGHOST")
    check(lua.eval("R2F.Nav.Target().label") == "Anvilmar" and lua.eval("R2F.Nav.Target().x") == 40,
          "corpse arrow: alive again, the arrow from before is back")
    # Nothing was set before: alive again clears the arrow.
    lua.execute("R2F.Nav.Clear()")
    T.fire("PLAYER_DEAD")
    check(lua.eval("R2F.Nav.Target().label") == "Your corpse", "corpse arrow: works with no arrow set before")
    T.fire("PLAYER_ALIVE")
    check(lua.eval("R2F.Nav.Target()") is None, "corpse arrow: alive again with nothing before leaves no arrow")
    # A target you set while dead is left alone.
    lua.execute("R2F.Nav.Clear() R2F.Nav.SetTarget(1426, 40, 50, 'Anvilmar', 'Dun Morogh')")
    T.fire("PLAYER_DEAD")
    lua.execute("R2F.Nav.SetTarget(1426, 10, 10, 'Mine', 'Dun Morogh')")
    T.fire("PLAYER_UNGHOST")
    check(lua.eval("R2F.Nav.Target().label") == "Mine", "corpse arrow: an arrow you set yourself while dead stays")
    # No corpse position (not released yet / another map): no arrow, no error.
    lua.execute("R2F.Nav.Clear() TEST.corpse = nil")
    T.fire("PLAYER_DEAD")
    check(lua.eval("R2F.Nav.Target()") is None, "corpse arrow: no corpse position known -> no arrow")
    lua.execute("TEST.corpse = { 0.3, 0.6 } TEST.ghost = true")
    T.fire("PLAYER_ALIVE")
    check(lua.eval("R2F.Nav.Target().label") == "Your corpse", "corpse arrow: released later, the corpse position is found then")
    # A ghost wakes at a graveyard in another zone: only a map above the one it is on knows the corpse.
    lua.execute("""R2F.Nav.RestoreAfterCorpse() R2F.Nav.Clear() TEST.ghost = true
      OLD_INFO = C_Map.GetMapInfo
      C_Map.GetMapInfo = function(id) if id == 1426 then return { name = 'Dun Morogh', parentMapID = 1455 } end return OLD_INFO and OLD_INFO(id) end
      C_DeathInfo.GetCorpseMapPosition = function(id) if id == 1455 then return { x = 0.41, y = 0.52 } end end""")
    T.fire("PLAYER_ALIVE")
    check(lua.eval("R2F.Nav.Target().label") == "Your corpse" and lua.eval("R2F.Nav.Target().mapID") == 1455,
          "corpse arrow: the corpse is found on the parent map when the zone's own map does not have it")
    T.chat = lua.table()
    lua.execute("R2F.DEBUG.corpse()")
    check("map 1455" in chat_all(lua) and "Your corpse" in chat_all(lua), "corpse arrow: /r2f debug corpse lists the maps asked and the arrow")
    lua.execute("""C_Map.GetMapInfo = OLD_INFO
      C_DeathInfo.GetCorpseMapPosition = function(id)
        if id == 1426 and TEST.corpse then return { GetXY = function() return TEST.corpse[1], TEST.corpse[2] end } end
      end""")
    # Reload as a ghost.
    lua.execute("TEST.ghost = false R2F.Nav.RestoreAfterCorpse() R2F.Nav.Clear() TEST.ghost = true")
    T.fire("PLAYER_ENTERING_WORLD")
    check(lua.eval("R2F.Nav.Target().label") == "Your corpse", "corpse arrow: logging in as a ghost points at the corpse")
    # Switched off.
    lua.execute("TEST.ghost = false R2F.Nav.RestoreAfterCorpse() R2F.Nav.Clear() R2F.Library.db.gameplay.corpsearrow = false")
    T.fire("PLAYER_DEAD")
    check(lua.eval("R2F.Nav.Target()") is None, "corpse arrow: switched off, dying does nothing")


def test_arrow_3d():
    """The 3D arrow: a sprite sheet of 100 turn angles; the frame follows the turn angle, the flat dart is the switch-off."""
    import math
    lua, T = waypoint_runtime(True, True, True)
    check(lua.eval("R2F.Nav.FRAMES") == 100 and lua.eval("R2F.Nav.COLS") == 10, "3D arrow: 100 frames, 10 per row")
    check(lua.eval("R2F.Gameplay.IsOn('arrow3d')") is True, "3D arrow: on by default for a new character")
    for angle, frame in ((0, 0), (math.pi / 2, 25), (math.pi, 50), (-math.pi / 2, 75), (-0.01, 0), (0.0377, 1), (2 * math.pi + 0.0377, 1), (-math.pi, 50)):
        got = lua.eval("R2F.Nav.FrameFor(%r)" % angle)
        check(got == frame, "3D arrow: angle %.4f -> frame %d (got %s)" % (angle, frame, got))
    l, r, t, b = lua.eval("R2F.Nav.FrameCoords(0)")
    check(abs(l) < 1e-9 and abs(r - 102 / 1024) < 1e-9 and abs(t) < 1e-9 and abs(b - 102 / 1024) < 1e-9, "3D arrow: frame 0 is the top-left cell")
    l, r, t, b = lua.eval("R2F.Nav.FrameCoords(37)")
    check(abs(l - 7 * 102 / 1024) < 1e-9 and abs(t - 3 * 102 / 1024) < 1e-9 and abs(r - 8 * 102 / 1024) < 1e-9 and abs(b - 4 * 102 / 1024) < 1e-9,
          "3D arrow: frame 37 is column 7, row 3")
    # In the arrow frame: the 3D texture and a frame follow the target; the dart rotation stays 0.
    lua.execute("TEST.hereMap = 1426 TEST.herePos = { 0.5, 0.5 } TEST.facing = 0 R2F.Nav.SetTarget(1426, 60, 50, 'Spot', 'Dun Morogh')")
    lua.execute("R2FNavFrame:Fire('OnUpdate', 1)")
    tex = lua.eval("R2FNavFrame.arrow.__tex")
    check(tex is not None and tex.endswith("arrow3d_gilded"), "3D arrow: the sprite sheet is the texture: %r" % tex)
    check(lua.eval("R2FNavFrame.arrow.__texcoord ~= nil"), "3D arrow: a texture coordinate window is set")
    got = lua.eval("{ unpack(R2FNavFrame.arrow.__texcoord) }")
    want = lua.eval("{ R2F.Nav.FrameCoords(R2F.Nav.FrameFor(-math.pi / 2)) }")
    check(all(abs(got[i] - want[i]) < 1e-9 for i in range(1, 5)), "3D arrow: target east of a north-facing player -> frame 75 (pointing right)")
    check(abs(lua.eval("R2FNavFrame.arrow.__rotation or 0")) < 1e-9, "3D arrow: the picture is not rotated, the frame carries the angle")
    # Switching it off gives the flat dart back.
    lua.execute("R2F.Gameplay.SetOn('arrow3d', false)")
    tex = lua.eval("R2FNavFrame.arrow.__tex")
    check(tex is not None and tex.endswith("arrow") and not tex.endswith("arrow3d"), "3D arrow: switched off, the flat dart texture is back: %r" % tex)
    lua.execute("R2FNavFrame:Fire('OnUpdate', 1)")
    check(abs(lua.eval("R2FNavFrame.arrow.__rotation") + math.pi / 2) < 1e-9, "3D arrow: the flat dart turns by the angle again")
    lua.execute("R2F.Gameplay.SetOn('arrow3d', true)")
    check(lua.eval("string.sub(R2FNavFrame.arrow.__tex, -14)") == "arrow3d_gilded", "3D arrow: back to the sprite sheet")
    # Two looks (overhaul phase 2): Gilded and Flat, chosen with Nav.SetStyle (the Tweaks buttons).
    check(lua_table_to_list(lua.eval("R2F.Nav.STYLE_ORDER")) == ["gilded", "flat"], "arrow looks: Gilded and Flat only")
    lua.execute("R2F.Nav.SetStyle('flat')")
    tex = lua.eval("R2FNavFrame.arrow.__tex")
    check(lua.eval("R2F.Nav.Style()") == "flat" and tex.endswith("arrow") and not tex.endswith("arrow3d"), "3D arrow: the flat look: %s" % tex)
    lua.execute("R2F.Nav.SetStyle('gilded')")
    lua.execute("R2FNavFrame:Fire('OnUpdate', 1)")
    check(lua.eval("R2F.Nav.Style()") == "gilded" and lua.eval("R2FNavFrame.arrow.__tex").endswith("arrow3d_gilded"), "3D arrow: the Gilded look")
    for gone in ("dart", "arrow", "block", "needle", "plate", "slab", "nonsense"):
        check(lua.eval("R2F.Nav.SetStyle('%s')" % gone) is False, "3D arrow: the %s look is refused" % gone)
    for key in ("gilded", "flat"):
        path = lua.eval("R2F.Nav.STYLES.%s.tex" % key).split("media\\")[1]
        check(os.path.exists(os.path.join(ADDON, "media", path + ".tga")), "arrow look %s: its texture ships" % key)


def test_unknown_events():
    """Forever has no LEARNED_SPELL_IN_TAB (it is LEARNED_SPELL_IN_SKILL_LINE) and RegisterEvent errors on an
    unknown event: loading must not fail, and the new name must reach the same handlers."""
    before = """
      local realCreate = CreateFrame
      CreateFrame = function(...)
        local f = realCreate(...)
        local reg = f.RegisterEvent
        f.RegisterEvent = function(self, e)
          if e == 'LEARNED_SPELL_IN_TAB' then error('Attempt to register unknown event "' .. e .. '"', 2) end
          return reg(self, e)
        end
        return f
      end
    """
    lua = new_runtime(before_load=before)
    T = lua.eval("TEST")
    check(lua.eval("R2F ~= nil"), "unknown event: the addon loads although LEARNED_SPELL_IN_TAB is refused")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("R2FCharDB.training = R2FCharDB.training or {} CALLS_OK = 0")
    # The new event reaches the Ranks / refresh handler without an error.
    lua.execute("R2F.Ranks.OnLearned = function() CALLS_OK = CALLS_OK + 1 end")
    T.fire("LEARNED_SPELL_IN_SKILL_LINE", 101, 1, False)
    check(lua.eval("CALLS_OK") == 1, "unknown event: LEARNED_SPELL_IN_SKILL_LINE runs the learned-spell handler")


def test_tree_names():
    """15.2: the Talents tab's tree names = talentcalc.js CLASSES (same names, same order)."""
    js = open(os.path.join(ROOT, "talentcalc.js"), encoding="utf-8").read()
    classes = re.findall(r'\{ id: "(\w+)",\s+name: "\w+",\s+color: "#\w+", trees: \[\[\d+, "([^"]+)"\], \[\d+, "([^"]+)"\], \[\d+, "([^"]+)"\]\] \}', js)
    check(len(classes) == 9, "15.2 talentcalc.js CLASSES parsed: %d classes" % len(classes))
    lua = new_runtime()
    lua.execute("GetTalentTabInfo = nil")
    for cid, a, b, c in classes:
        got = [lua.eval("R2F.Talents.TreeName(%d, %r)" % (i, cid.upper())) for i in (1, 2, 3)]
        check(got == [a, b, c], "15.2 tree names for %s: %s" % (cid, got))
    check(lua.eval("(function() local n = 0 for _ in pairs(R2F.Talents.TREE_NAMES) do n = n + 1 end return n end)()") == 9,
          "15.2 TREE_NAMES has exactly the nine classes")


BAG_FRAMES_LUA = """
  local function mk(name, id)
    local f = CreateFrame('Frame', name, UIParent)
    f:SetID(id)
    f.__shown = false
    return f
  end
  NUM_CONTAINER_FRAMES = 3
  STYLE_CLASSIC, STYLE_COMBINED = %s, %s
  if STYLE_CLASSIC then
    mk('ContainerFrame1', 0) mk('ContainerFrame2', 1) mk('ContainerFrame3', 2)
  end
  if STYLE_COMBINED then mk('ContainerFrameCombinedBags', 0) end
  -- The game's own stacking: every open window sits at its default spot.
  ANCHOR_CALLS = 0
  function UpdateContainerFrameAnchors()
    ANCHOR_CALLS = ANCHOR_CALLS + 1
    for _, name in ipairs({ 'ContainerFrame1', 'ContainerFrame2', 'ContainerFrame3', 'ContainerFrameCombinedBags' }) do
      local f = _G[name]
      if f and f:IsShown() then
        f:ClearAllPoints()
        f:SetPoint('BOTTOMRIGHT', UIParent, 'BOTTOMRIGHT', -10, 100)
      end
    end
  end
  MOVES = 0
  for _, name in ipairs({ 'ContainerFrame1', 'ContainerFrame2', 'ContainerFrame3', 'ContainerFrameCombinedBags' }) do
    local f = _G[name]
    if f then f.StartMoving = function() MOVES = MOVES + 1 end end
  end
"""


def bag_runtime(classic, combined, saved=None):
    lua = new_runtime()
    lua.execute("TEST.reset()")
    lua.execute(BAG_FRAMES_LUA % ("true" if classic else "false", "true" if combined else "false"))
    if saved:
        lua.execute("R2FCharDB = %s" % saved)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def bag_point(lua, name):
    return lua.eval("(function() local p = %s.__point return p and table.concat({ tostring(p[1]), tostring(p[2] == UIParent and 'UIParent' or p[2]), "
                    "tostring(p[3]), tostring(p[4]), tostring(p[5]) }, ',') end)()" % name)


def bag_drag(lua, name, point, x, y, shift=True):
    """Simulate a Shift+drag (v0.20.0): the game reports `point` for the frame after StopMovingOrSizing."""
    lua.execute("%s.GetPoint = function() return %r, UIParent, %r, %d, %d end" % (name, point, point, x, y))
    lua.execute("TEST.shift = %s %s:Fire('OnDragStart') %s:Fire('OnDragStop') TEST.shift = false TEST.fire('MODIFIER_STATE_CHANGED')" % ("true" if shift else "false", name, name))
    lua.execute("%s.GetPoint = nil" % name)   # the game reports the point again (the fake keeps what SetPoint set)


def test_bags():
    """ADDON_PLAN 15.3: movable bags for classic ContainerFrameN and the combined bag."""
    # --- Detection at run time ----------------------------------------------------
    for classic, combined, want in ((True, False, "classic"), (False, True, "combined"), (True, True, "both"), (False, False, None)):
        lua, T = bag_runtime(classic, combined)
        check(lua.eval("R2F.Bags.Style()") == want, "15.3 detects the bag style: %s" % want)
        check(lua.eval("R2F.Bags.Available()") is (want is not None), "15.3 Available() for %s" % want)
    lua, T = bag_runtime(False, False)
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("bags")')
    check(any("no bag windows found" in c for c in lua_table_to_list(lua.eval("TEST.chat"))), "15.3 /r2f bags says when nothing is found")
    check(lua.eval("R2F.Bags.SetMovable(true)") is True and lua.eval("R2FCharDB.bags.movable") is True,
          "15.3 enabling with no bag windows is harmless")
    lua, T = bag_runtime(True, True)
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("bags")')
    check(any("bag windows found: both" in c for c in lua_table_to_list(lua.eval("TEST.chat"))), "15.3 /r2f bags reports both styles")

    # --- Defaults: off, per character, nothing touched ---------------------------------
    lua, T = bag_runtime(True, False)
    check(lua.eval("R2FCharDB.bags.movable") is False and lua.eval("R2FCharDB.bags.lock") is False
          and lua.eval("R2FDB.bags == nil"), "15.3 off by default, stored per character (R2FCharDB.bags)")
    lua.execute("ContainerFrame1:Show() UpdateContainerFrameAnchors()")
    bag_drag(lua, "ContainerFrame1", "BOTTOMLEFT", 300, 400)
    check(lua.eval("MOVES") == 0 and lua.eval("R2FCharDB.bags.bags[0] == nil"), "15.3 not movable: dragging does nothing and saves nothing")
    check(bag_point(lua, "ContainerFrame1") == "BOTTOMRIGHT,UIParent,BOTTOMRIGHT,-10,100", "15.3 not movable: the game's position stays")

    # --- Classic windows: drag, save, re-apply after the game re-anchors ------------------
    lua.execute("R2F.Bags.SetMovable(true)")
    check(lua.eval("R2F.Bags.IsMovable()") is True, "15.3 Movable bags on")
    bag_drag(lua, "ContainerFrame1", "BOTTOMLEFT", 300, 400)
    check(lua.eval("MOVES") == 1, "15.3 unlocked + movable: a drag starts moving the backpack window")
    check(lua.eval("R2FCharDB.bags.bags[0][1]") == "BOTTOMLEFT" and lua.eval("R2FCharDB.bags.bags[0][3]") == 300
          and lua.eval("R2FCharDB.bags.bags[0][4]") == 400, "15.3 position saved under bag id 0 (the backpack)")
    lua.execute("UpdateContainerFrameAnchors()")
    check(bag_point(lua, "ContainerFrame1") == "BOTTOMLEFT,UIParent,BOTTOMLEFT,300,400",
          "15.3 re-applied right after the game re-anchors: %s" % bag_point(lua, "ContainerFrame1"))
    lua.execute("ContainerFrame1:Hide() ContainerFrame1:Show()")
    check(bag_point(lua, "ContainerFrame1") == "BOTTOMLEFT,UIParent,BOTTOMLEFT,300,400", "15.3 re-applied when the window is shown again")
    # Another bag keeps the game's spot until it is dragged; keyed by bag id, not stack order.
    lua.execute("ContainerFrame2:Show() UpdateContainerFrameAnchors()")
    check(bag_point(lua, "ContainerFrame2") == "BOTTOMRIGHT,UIParent,BOTTOMRIGHT,-10,100",
          "15.3 a bag that was never moved keeps the game's position")
    bag_drag(lua, "ContainerFrame2", "TOPLEFT", 50, -60)
    lua.execute("UpdateContainerFrameAnchors()")
    check(bag_point(lua, "ContainerFrame2") == "TOPLEFT,UIParent,TOPLEFT,50,-60" and
          bag_point(lua, "ContainerFrame1") == "BOTTOMLEFT,UIParent,BOTTOMLEFT,300,400", "15.3 each bag has its own saved spot")

    # --- Lock: position kept, dragging refused ----------------------------------------------
    lua.execute("MOVES = 0 R2F.Bags.SetLock(true)")
    bag_drag(lua, "ContainerFrame1", "CENTER", 1, 2)
    check(lua.eval("MOVES") == 0 and lua.eval("R2FCharDB.bags.bags[0][3]") == 300, "15.3 locked: no drag, saved position unchanged")
    lua.execute("UpdateContainerFrameAnchors()")
    check(bag_point(lua, "ContainerFrame1") == "BOTTOMLEFT,UIParent,BOTTOMLEFT,300,400", "15.3 locked bags still sit at the saved spot")
    lua.execute("R2F.Bags.SetLock(false)")
    bag_drag(lua, "ContainerFrame1", "CENTER", 1, 2)
    check(lua.eval("MOVES") == 1, "15.3 unlocking allows dragging again")

    # --- Combat: nothing moves, hooks wait, applied afterwards -------------------------------------
    lua, T = bag_runtime(True, False)
    lua.execute("R2F.Bags.SetMovable(true) ContainerFrame1:Show() UpdateContainerFrameAnchors()")
    bag_drag(lua, "ContainerFrame1", "BOTTOMLEFT", 300, 400)
    lua.execute("MOVES = 0")
    T.combat = True
    bag_drag(lua, "ContainerFrame1", "CENTER", 9, 9)
    check(lua.eval("MOVES") == 0 and lua.eval("R2FCharDB.bags.bags[0][3]") == 300, "15.3 combat: a drag does not start and saves nothing")
    lua.execute("UpdateContainerFrameAnchors()")
    check(bag_point(lua, "ContainerFrame1") == "BOTTOMRIGHT,UIParent,BOTTOMRIGHT,-10,100",
          "15.3 combat: the game's re-anchor is not overridden (no SetPoint from us)")
    lua.execute("ContainerFrame1:Hide() ContainerFrame1:Show()")
    check(bag_point(lua, "ContainerFrame1") == "BOTTOMRIGHT,UIParent,BOTTOMRIGHT,-10,100", "15.3 combat: OnShow does not move the bag either")
    T.errors = lua.table()
    check(lua.eval("R2F.Bags.SetMovable(false)") is False and lua.eval("R2F.Bags.IsMovable()") is True
          and lua.eval("TEST.errors[1]") == lua.eval("R2F.L.QS_COMBAT"), "15.3 combat: the Movable setting cannot be changed")
    T.combat = False
    T.fire("PLAYER_REGEN_ENABLED")
    check(bag_point(lua, "ContainerFrame1") == "BOTTOMLEFT,UIParent,BOTTOMLEFT,300,400", "15.3 after combat the saved position is applied")

    # --- Turning it off hands the bags back to the game, saved spots are kept --------------------------
    anchors = lua.eval("ANCHOR_CALLS")
    lua.execute("R2F.Bags.SetMovable(false)")
    check(lua.eval("ANCHOR_CALLS") == anchors and bag_point(lua, "ContainerFrame1") == "BOTTOMRIGHT,UIParent,BOTTOMRIGHT,-10,100",
          "15.3 Movable off: the bags go back to where the game put them, WITHOUT calling the game's placement (it taints the bag code)")
    lua.execute("MOVES = 0")
    bag_drag(lua, "ContainerFrame1", "CENTER", 5, 5)
    lua.execute("UpdateContainerFrameAnchors()")
    check(lua.eval("MOVES") == 0 and bag_point(lua, "ContainerFrame1") == "BOTTOMRIGHT,UIParent,BOTTOMRIGHT,-10,100"
          and lua.eval("R2FCharDB.bags.bags[0][3]") == 300, "15.3 Movable off: hooks are inert, saved spot kept")
    lua.execute("R2F.Bags.SetMovable(true) UpdateContainerFrameAnchors()")
    check(bag_point(lua, "ContainerFrame1") == "BOTTOMLEFT,UIParent,BOTTOMLEFT,300,400", "15.3 switching it on again restores the saved spot")

    # --- Relog: saved position comes back from R2FCharDB ----------------------------------------------------
    saved = "{ bags = { movable = true, lock = false, bags = { [0] = { 'TOPRIGHT', 'TOPRIGHT', -40, -80 } } } }"
    lua, T = bag_runtime(True, False, saved)
    lua.execute("ContainerFrame1:Show()")
    check(bag_point(lua, "ContainerFrame1") == "TOPRIGHT,UIParent,TOPRIGHT,-40,-80", "15.3 relog: saved position applied when the bag opens")
    check(lua.eval("R2FCharDB.bags.movable") is True, "15.3 relog: setting persisted")

    # --- Combined bag ---------------------------------------------------------------------------------------------
    lua, T = bag_runtime(False, True)
    lua.execute("R2F.Bags.SetMovable(true) ContainerFrameCombinedBags:Show() UpdateContainerFrameAnchors()")
    bag_drag(lua, "ContainerFrameCombinedBags", "CENTER", 12, 34)
    check(lua.eval("MOVES") == 1 and lua.eval("R2FCharDB.bags.combined[3]") == 12 and lua.eval("R2FCharDB.bags.combined[4]") == 34,
          "15.3 combined bag: dragged and saved under 'combined'")
    lua.execute("UpdateContainerFrameAnchors()")
    check(bag_point(lua, "ContainerFrameCombinedBags") == "CENTER,UIParent,CENTER,12,34", "15.3 combined bag: re-applied after the game re-anchors")
    T.combat = True
    lua.execute("UpdateContainerFrameAnchors()")
    check(bag_point(lua, "ContainerFrameCombinedBags") == "BOTTOMRIGHT,UIParent,BOTTOMRIGHT,-10,100", "15.3 combined bag: combat blocks it too")
    T.combat = False
    T.fire("PLAYER_REGEN_ENABLED")
    check(bag_point(lua, "ContainerFrameCombinedBags") == "CENTER,UIParent,CENTER,12,34", "15.3 combined bag: applied after combat")

    # --- Both styles at once ------------------------------------------------------------------------------------
    lua, T = bag_runtime(True, True)
    lua.execute("R2F.Bags.SetMovable(true) ContainerFrame1:Show() ContainerFrameCombinedBags:Show()")
    bag_drag(lua, "ContainerFrame1", "LEFT", 1, 2)
    bag_drag(lua, "ContainerFrameCombinedBags", "RIGHT", 3, 4)
    lua.execute("UpdateContainerFrameAnchors()")
    check(bag_point(lua, "ContainerFrame1") == "LEFT,UIParent,LEFT,1,2" and bag_point(lua, "ContainerFrameCombinedBags") == "RIGHT,UIParent,RIGHT,3,4",
          "15.3 both styles present: each keeps its own spot")

    # --- A bag anchored to another frame is saved as an absolute spot --------------------------------------------
    lua, T = bag_runtime(True, False)
    lua.execute("R2F.Bags.SetMovable(true) ContainerFrame1:Show()")
    lua.execute("ContainerFrame1.GetPoint = function() return 'TOPRIGHT', ContainerFrame2, 'TOPLEFT', 0, 0 end"
                " ContainerFrame1.GetLeft = function() return 111 end ContainerFrame1.GetBottom = function() return 222 end"
                " TEST.shift = true ContainerFrame1:Fire('OnDragStart') ContainerFrame1:Fire('OnDragStop') TEST.shift = false")
    check(lua.eval("R2FCharDB.bags.bags[0][1]") == "BOTTOMLEFT" and lua.eval("R2FCharDB.bags.bags[0][3]") == 111
          and lua.eval("R2FCharDB.bags.bags[0][4]") == 222, "15.3 relative anchor -> saved as absolute BOTTOMLEFT")

    # --- v0.20.0: Shift+drag, grips, no game placement calls, ForeverPlus note ------------------------------------------
    lua, T = bag_runtime(True, True)
    lua.execute("R2F.Bags.SetMovable(true) ContainerFrame1:Show() ContainerFrameCombinedBags:Show() UpdateContainerFrameAnchors()")
    lua.execute("MOVES = 0")
    bag_drag(lua, "ContainerFrame1", "LEFT", 7, 8, shift=False)
    check(lua.eval("MOVES") == 0 and lua.eval("R2FCharDB.bags.bags[0] == nil"), "15.3 without Shift a drag on the bag window does nothing (the title stays the game's)")
    bag_drag(lua, "ContainerFrame1", "LEFT", 7, 8, shift=True)
    check(lua.eval("MOVES") == 1 and lua.eval("R2FCharDB.bags.bags[0][3]") == 7, "15.3 Shift+drag moves and saves it")
    # The grip over the title takes the mouse only while Shift is held.
    mouse = lambda: lua.eval("(function() local n = 0 for _, f in ipairs(TEST.allFrames) do if f.__mouse and f.__parent == ContainerFrame1 then n = n + 1 end end return n end)()")
    check(mouse() == 0, "15.3 no Shift: the grip over the title does not take the mouse")
    lua.execute("TEST.shift = true") ; T.fire("MODIFIER_STATE_CHANGED")
    check(mouse() == 1, "15.3 Shift held: the grip takes the mouse (the title bar becomes a handle)")
    lua.execute("TEST.shift = false") ; T.fire("MODIFIER_STATE_CHANGED")
    check(mouse() == 0, "15.3 Shift released: the grip lets go")
    lua.execute("R2F.Bags.SetLock(true) TEST.shift = true") ; T.fire("MODIFIER_STATE_CHANGED")
    check(mouse() == 0, "15.3 locked: Shift does not arm the grip")
    lua.execute("R2F.Bags.SetLock(false) TEST.shift = true") ; T.fire("MODIFIER_STATE_CHANGED")
    T.combat = True
    T.fire("MODIFIER_STATE_CHANGED")
    check(mouse() == 0, "15.3 combat: the grip is never armed")
    T.combat = False
    lua.execute("TEST.shift = false")
    # Grip's own drag handler starts the move too (the title bar drag).
    lua.execute("MOVES = 0 TEST.shift = true")
    for g in range(1):
        lua.execute("""for _, f in ipairs(TEST.allFrames) do if f.__parent == ContainerFrame1 and f.__scripts.OnDragStart then GRIP = f end end
          GRIP.__mouse = true GRIP:Fire('OnDragStart')""")
    check(lua.eval("MOVES") == 1, "15.3 dragging the title grip moves the window")
    lua.execute("GRIP:Fire('OnDragStop') TEST.shift = false")
    # Never run the game's placement code from our side.
    lua.execute("ANCHOR_CALLS = 0 R2F.Bags.SetMovable(false) R2F.Bags.SetMovable(true) R2F.Bags.SetLock(true) R2F.Bags.SetLock(false)")
    check(lua.eval("ANCHOR_CALLS") == 0, "15.3 switching settings never calls UpdateContainerFrameAnchors (ForeverPlus got 'blocked from an action' from that)")
    # ForeverPlus note.
    T.chat = lua.table()
    lua.execute("C_AddOns = { IsAddOnLoaded = function(name) return name == 'ForeverPlus' end }")
    lua.execute('SlashCmdList.R2F("bags")')
    check("ForeverPlus is loaded" in chat_all(lua), "15.3 /r2f bags warns when ForeverPlus (which also moves the bag window) is loaded")
    T.chat = lua.table()
    lua.execute("C_AddOns = { IsAddOnLoaded = function(name) return false end }")
    lua.execute('SlashCmdList.R2F("bags")')
    check("ForeverPlus" not in chat_all(lua), "15.3 no ForeverPlus warning when it is not loaded")

    # --- Settings tab boxes ----------------------------------------------------------------------------------------
    lua, T = bag_runtime(True, False)
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('bags')")
    find_frames(lua, "f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.BAGS_MOVABLE", "BM")
    find_frames(lua, "f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.BAGS_LOCK", "BL")
    check(lua.eval("#BM") == 1 and lua.eval("#BL") == 1 and lua.eval("BM[1]:IsVisible()") is True,
          "15.3 Tweaks > Bags page has Movable bags + Lock bags")
    lua.execute("BM[1]:Click()")
    check(lua.eval("R2FCharDB.bags.movable") is True and lua.eval("BM[1]:GetChecked()") is True, "15.3 clicking Movable bags turns it on")
    lua.execute("BL[1]:Click()")
    check(lua.eval("R2FCharDB.bags.lock") is True and lua.eval("BL[1]:GetChecked()") is True, "15.3 clicking Lock bags locks")
    lua.execute("R2FDB.settings.combatClose = false")
    T.combat = True
    T.fire("PLAYER_REGEN_DISABLED")
    check(lua.eval("BM[1]:IsEnabled()") is False and lua.eval("BL[1]:IsEnabled()") is False, "15.3 the two boxes grey out in combat")
    T.combat = False
    T.fire("PLAYER_REGEN_ENABLED")
    check(lua.eval("BM[1]:IsEnabled()") is True, "15.3 and come back after combat")
    lua, T = bag_runtime(False, False)
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('bags')")
    find_frames(lua, "f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.BAGS_MOVABLE", "BM")
    check(lua.eval("BM[1]:IsEnabled()") is False, "15.3 no bag windows found: the boxes are greyed out")


def reminder_runtime(token, preset=None):
    """Fresh runtime logged in as class `token` (WARRIOR / HUNTER / PRIEST), optional R2FDB preset."""
    lua = new_runtime()
    lua.execute("TEST.reset()")
    lua.execute("TEST.classToken = %r" % token)
    if preset:
        lua.execute("R2FDB = %s" % preset)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def border_of(lua, frame):
    return lua.eval("(function() local c = %s.border.__ctex return c and table.concat({ c[1], c[2], c[3] }, ',') end)()" % frame)


def test_reminders():
    """ADDON_PLAN 15.4: Reminders tab, stance moved out of Settings, Hunter ammo low."""
    # --- Tabs and class filter ------------------------------------------------------
    lua, T = reminder_runtime("WARRIOR")
    # The HUD slot colours come from the look's roles (Theme hudMissing).
    RED = lua.eval("(function() local c = R2F.Reminders.StateColor(\"missing\") return table.concat({ c[1], c[2], c[3] }, \",\") end)()")
    MW = lua.eval("R2F.MainWindow")
    keys = [lua.eval("R2F.MainWindow.TABS[%d]" % i) for i in range(1, 9)]
    check(keys == ["home", "talents", "training", "bizme", "pvp", "macros", "gameplay", "options"], "15.4/15.5/19 tab order: %s" % keys)
    lua.execute('SlashCmdList.R2F("reminders")')
    lua.execute('R2F.GameplayTab.ShowPage("icons")')
    check(MW.CurrentTab() == "gameplay", "15.4 /r2f reminders (the old name) opens the Gameplay tab")
    title = lua.eval("R2F.MainWindow.Title()")
    check(title == "Road to Forever: Tweaks", "15.4 Reminders title: %r" % title)
    check(lua.eval("R2FStanceFrame ~= nil") and lua.eval("R2FAmmoFrame == nil") and lua.eval("R2FAmmoScale == nil"),
          "15.4 Warrior: stance frame only, no ammo frame or ammo controls")
    # Reminders page (phase 7): one list; a reminder's options show once it is on and unfolded.
    check(lua.eval("R2F.RemindersTab.TotalHeight()") > 0, "reminders page: the list has rows")
    check(lua.eval("R2FStanceScale ~= nil and R2FStanceScale:IsVisible()") is False,
          "15.4 stance options stay folded until the reminder is on and unfolded")
    lua.execute("R2FDB.stance.shown = true R2F.RemindersTab.OpenGroups().stance = true R2F.GameplayTab.Refresh()")
    check(lua.eval("R2FStanceScale ~= nil and R2FStanceScale:IsVisible()") is True, "15.4 stance size slider is on the Reminders tab")
    find_frames(lua, "f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.REM_STANCE_TITLE", "SS")
    find_frames(lua, "f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.SETTINGS_STANCE_LOCK", "SL")
    check(lua.eval("#SS") == 1 and lua.eval("#SL") == 1 and lua.eval("SS[1]:IsVisible()") is True, "15.4 stance Show / Lock boxes on the Reminders tab")
    lua.execute("SL[1]:Click()")   # the stance icon starts locked, so the click unlocks it
    check(lua.eval("R2FDB.stance.lock") is False and lua.eval("SL[1]:GetChecked()") is False, "15.4 stance Lock works from the new tab")
    lua.execute("SL[1]:Click() SS[1]:Click()")
    check(lua.eval("R2FDB.stance.shown") is False, "15.4 stance Show works from the new tab")
    lua.execute("SS[1]:Click() R2FStanceScale:Fire('OnValueChanged', 150)")
    check(lua.eval("R2FDB.stance.scale") == 1.5, "15.4 stance size slider works from the new tab")
    lua.execute("R2F.MainWindow.SelectTab('settings')")
    check(lua.eval("SS[1]:IsVisible()") is False and lua.eval("R2FStanceScale:IsVisible()") is False,
          "15.4 the stance options are no longer on the Settings tab")
    # Controls only write SavedVariables: still usable in combat.
    lua.execute("R2F.MainWindow.SelectTab('gameplay')")
    T.combat = True
    T.fire("PLAYER_REGEN_DISABLED")
    check(lua.eval("SS[1]:IsEnabled()") is True and lua.eval("SL[1]:IsEnabled()") is True, "15.4 Reminders controls stay enabled in combat")
    T.combat = False
    T.fire("PLAYER_REGEN_ENABLED")

    lua, T = reminder_runtime("HUNTER")
    check(lua.eval("R2FAmmoFrame ~= nil") and lua.eval("R2FStanceFrame == nil") and lua.eval("R2FStanceScale == nil"),
          "15.4 Hunter: ammo frame only")
    lua.execute("R2FDB.ammo.shown = true R2F.RemindersTab.OpenGroups().ammo = true R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('icons')")
    check(lua.eval("R2FAmmoScale:IsVisible() and R2FAmmoThreshold:IsVisible()") is True, "15.4 Hunter sees the ammo size + threshold sliders")
    # Rested XP (0.64.0): the bank as a percent of the level's bar; gold icon, hidden without rested XP once locked.
    lua.execute("TEST.bank = 450 TEST.need = 900 GetXPExhaustion = function() return TEST.bank end UnitXPMax = function() return TEST.need end")
    check(abs(lua.eval("R2F.Rested.Percent()") - 50) < 1e-9, "rested: 450 of a 900 bar = 50 percent")
    lua.execute("R2FDB.rested.shown = true R2F.Rested.SetLock(true)")
    check(lua.eval("R2FRestedFrame:IsShown()") is True and lua.eval("R2FRestedFrame.count.__text") == "50%", "rested: the icon says 50%")
    lua.execute("TEST.bank = nil R2F.Rested.Update()")
    check(lua.eval("R2FRestedFrame:IsShown()") is False, "rested: none left and locked: hidden")
    lua.execute("GetXPExhaustion = nil")
    check(lua.eval("R2F.Rested.Percent()") is None, "rested: no experience API: nothing")
    # Buff countdown (0.63.0): Walk on Air shows the seconds left on the buff, big, and nothing when it is off (locked).
    lua.execute("""TEST.now = 1000 TEST.aura = { name = 'Walking on Air', spellId = 1259417, expirationTime = 1007, icon = 'x' }
      GetTime = function() return TEST.now end
      C_UnitAuras = { GetUnitAuras = function() if TEST.aura then return { TEST.aura } end return {} end }""")
    check(abs(lua.eval("(R2F.Timers.Remaining(R2F.Timers.TRACK[1]))") - 7) < 1e-9, "timer: 7 seconds left on Walking on Air")
    lua.execute("R2FDB.timers.walkonair.shown = true R2F.Timers.TRACK[1].module.SetLock(true) R2F.Timers.TRACK[1].module.Apply()")
    check(lua.eval("R2FWalkonairFrame:IsShown()") is True and lua.eval("R2FWalkonairFrame.count.__text") == "7.0", "timer: the icon counts down: 7.0")
    lua.execute("TEST.now = 1002.5 R2F.Timers.TRACK[1].module.Apply()")
    check(lua.eval("R2FWalkonairFrame.count.__text") == "4.5", "timer: 4.5 a little later")
    lua.execute("TEST.aura = nil R2F.Timers.TRACK[1].module.Apply()")
    check(lua.eval("R2FWalkonairFrame:IsShown()") is False, "timer: no buff, locked: hidden")
    lua.execute("TEST.aura = { name = 'Walking on Air', spellId = 1259417, expirationTime = 1007 } C_UnitAuras.GetUnitAuras = function() return { { name = 'x', spellId = 1, expirationTime = 5 } } end")
    check(lua.eval("(R2F.Timers.Remaining(R2F.Timers.TRACK[1]))") is None, "timer: another buff only: nothing")
    lua.execute("issecretvalue = function() return true end")
    check(lua.eval("(R2F.Timers.Remaining(R2F.Timers.TRACK[1]))") is None, "timer: secret values: nothing shown, nothing guessed")
    lua.execute("issecretvalue = nil")
    # The section of a buff nobody has to learn (food) shows for everyone, also when the client has the spell API;
    # the Walk on Air one only for a character who knows the spell.
    lua.execute("IsPlayerSpell = function() return false end")
    check(lua.eval("R2F.Timers.Applies(R2F.Timers.TRACK[2])") is True and lua.eval("R2F.Timers.Applies(R2F.Timers.TRACK[1])") is False,
          "timers: food is for everyone, Walk on Air only with the spell")
    lua.execute("IsPlayerSpell = function(id) return id == 1259416 end")
    check(lua.eval("R2F.Timers.Applies(R2F.Timers.TRACK[1])") is True, "timers: Walk on Air with the spell known")
    lua.execute("IsPlayerSpell = nil")
    # Food buff (0.64.1): any "Well Fed" buff counts down in minutes; optional "No food" nag only when the auras were readable.
    lua.execute("""WF = R2F.Timers.TRACK[2] TEST.now = 2000
      C_UnitAuras = { GetUnitAuras = function() return { { name = 'Well Fed', spellId = 5, expirationTime = 2900, icon = 'f' } } end }
      R2FDB.timers.wellfed.shown = true WF.module.SetLock(true) WF.module.Apply()""")
    check(lua.eval("WF.key") == "wellfed" and lua.eval("R2FWellfedFrame:IsShown()") is False, "food: Well Fed on, locked: no icon, no timer")
    lua.execute("R2FDB.timers.wellfed.remindMissing = true WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame:IsShown()") is False, "food: Well Fed on, nag on: still nothing on screen")
    lua.execute("R2FDB.timers.wellfed.remindMissing = false WF.module.Apply()")
    lua.execute("C_UnitAuras.GetUnitAuras = function() return {} end WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame:IsShown()") is False, "food: no buff, nag off: hidden")
    lua.execute("R2FDB.timers.wellfed.remindMissing = true WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame:IsShown()") is True and lua.eval("R2FWellfedFrame.count.__text") == "No food", "food: nag on, no buff: No food")
    check(lua.eval("R2FWellfedFrame.icon:IsShown()") is False and lua.eval("R2FWellfedFrame.border:IsShown()") is False,
          "food: the No food nag is text only (no icon, no frame)")
    lua.execute("R2FDB.timers.wellfed.lock = false WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame.icon:IsShown()") is True, "food: unlocked to move it: the icon is back")
    lua.execute("R2FDB.timers.wellfed.lock = true WF.module.Apply()")
    # Quiet on a flight and in the capitals (the nag is still on, no buff).
    lua.execute("UnitOnTaxi = function() return true end WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame:IsShown()") is False, "food: on a flight: no nag")
    lua.execute("UnitOnTaxi = function() return false end WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame:IsShown()") is True, "food: flight over: the nag is back")
    for mid in (1453, 1454, 1455, 1456, 1457, 1458):
        lua.execute("C_Map = { GetBestMapForUnit = function() return %d end } WF.module.Apply()" % mid)
        check(lua.eval("R2FWellfedFrame:IsShown()") is False, "food: capital map %d: no nag" % mid)
    lua.execute("C_Map = { GetBestMapForUnit = function() return 1429 end } WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame:IsShown()") is True, "food: Elwynn Forest: nag shows")
    lua.execute("GetRealZoneText = function() return 'Orgrimmar' end WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame:IsShown()") is False, "food: zone name Orgrimmar: no nag")
    lua.execute("GetRealZoneText = nil C_Map = nil UnitOnTaxi = nil WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame:IsShown()") is True, "food: no location APIs: the nag shows as before")
    lua.execute("issecretvalue = function() return true end C_UnitAuras.GetUnitAuras = function() return { { name = 'x' } } end WF.module.Apply()")
    check(lua.eval("R2FWellfedFrame:IsShown()") is False, "food: auras unreadable: no nag")
    lua.execute("issecretvalue = nil R2FDB.timers.wellfed.remindMissing = false")
    # The version check was removed (review 2026-12-09, finding 6): see test_audit_fixes.
    # Pet reminder (0.62.0): Hunters and Warlocks only; missing / dead / unhappy, quiet when mounted or dead yourself.
    check(lua.eval("R2FPetFrame ~= nil") and lua.eval("R2FPetScale ~= nil"), "pet: the Hunter has the pet icon and its size slider")
    lua.execute("""TEST.pet = { exists = false, dead = false, happy = 3 } TEST.mounted = false TEST.selfDead = false
      UnitExists = function(u) if u == "pet" then return TEST.pet.exists end return true end
      UnitIsDead = function(u) return u == "pet" and TEST.pet.dead end
      UnitIsDeadOrGhost = function() return TEST.selfDead end
      IsMounted = function() return TEST.mounted end
      GetPetHappiness = function() return TEST.pet.happy end""")
    check(lua.eval("R2F.Pet.Problem()") == "missing", "pet: no pet out")
    lua.execute("TEST.pet.exists = true TEST.pet.dead = true")
    check(lua.eval("R2F.Pet.Problem()") == "dead", "pet: dead pet")
    lua.execute("TEST.pet.dead = false TEST.pet.happy = 1")
    check(lua.eval("R2F.Pet.Problem()") == "unhappy", "pet: unhappy Hunter pet")
    lua.execute("TEST.pet.happy = 3")
    check(lua.eval("R2F.Pet.Problem()") is None, "pet: a happy pet is fine")
    lua.execute("TEST.pet.exists = false TEST.mounted = true")
    check(lua.eval("R2F.Pet.Problem()") is None, "pet: no reminder while mounted")
    lua.execute("TEST.mounted = false TEST.selfDead = true")
    check(lua.eval("R2F.Pet.Problem()") is None, "pet: no reminder while you are dead")
    lua.execute("TEST.selfDead = false R2FDB.pet.shown = true R2F.Pet.SetLock(true) R2F.Pet.Update()")
    check(lua.eval("R2FPetFrame:IsShown()") is True and lua.eval("R2FPetFrame.count.__text") == "No pet", "pet: the icon says No pet")
    lua, T = reminder_runtime("PRIEST")
    check(lua.eval("R2FAmmoFrame == nil and R2FStanceFrame == nil and R2FAmmoScale == nil and R2FStanceScale == nil"),
          "15.4 Priest: no reminder frames or controls")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('icons')")
    check(font_text(lua, "^No reminders for your class") is None and font_text(lua, "^" + "Missing group buffs") is not None, "15.4 every class has the group-buff reminder, so the 'none yet' line is gone")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("ammo")')
    check(any("Hunters only" in c for c in lua_table_to_list(lua.eval("TEST.chat"))), "15.4 /r2f ammo on a Priest explains")
    # Repair reminder (0.62.0): the worst piece you wear, in percent; red under the threshold.
    lua.execute("""TEST.dur = { [1] = { 100, 100 }, [5] = { 20, 100 }, [10] = { 90, 100 } }
      GetInventoryItemDurability = function(slot) local d = TEST.dur[slot] if d then return d[1], d[2] end end""")
    check(abs(lua.eval("R2F.Repair.Worst()") - 20) < 1e-9, "repair: the worst piece is 20 percent")
    check(lua.eval("R2F.Repair.IsLow(R2F.Repair.Worst())") is True and lua.eval("R2F.Repair.IsLow(60)") is False, "repair: low under the 25 percent default")
    lua.execute("R2FDB.repair.shown = true R2F.Repair.Update()")
    check(lua.eval("R2FRepairFrame:IsShown()") is True and lua.eval("R2FRepairFrame.count.__text") == "20%", "repair: the icon shows 20%")
    lua.execute("TEST.dur[5] = { 95, 100 } R2F.Repair.SetLock(true)")
    check(lua.eval("R2FRepairFrame:IsShown()") is False, "repair: fine gear hides the icon")
    lua.execute("TEST.dur = {} GetInventoryItemDurability = nil")
    check(lua.eval("R2F.Repair.Worst()") is None, "repair: nothing that wears, nothing to show")

    # --- Ammo counting ----------------------------------------------------------------
    lua, T = reminder_runtime("HUNTER")
    check(lua.eval("(R2F.Ammo.Count())") == 0, "15.4 no ammo equipped counts as 0")
    lua.execute("TEST.ammoItem = 11285 TEST.ammoCount = 1500")
    check(lua.eval("(R2F.Ammo.Count())") == 1500, "15.4 equipped ammo: the slot's total count")
    lua.execute("TEST.ammoCount = 37")
    check(lua.eval("(R2F.Ammo.Count())") == 37, "15.4 count follows the item")
    lua.execute("local old = C_Container.GetContainerItemInfo C_Container.GetContainerItemInfo = function() error('boom') end "
                "COUNT_ERR = R2F.Ammo.Count() C_Container.GetContainerItemInfo = old")
    check(lua.eval("COUNT_ERR") is None, "15.4 a failing bag API is caught: nothing to count, no error")

    # --- v0.24.1: this client has NO ammo slot; count the ammunition the ranged weapon fires -------------------------
    lua, T = reminder_runtime("HUNTER")
    check(lua.eval("GetInventoryItemID('player', 0)") == 0 and lua.eval("GetInventoryItemCount('player', 0)") == 1,
          "15.4.1 (the stub answers like the real client's ammo slot: id 0, count 1)")
    lua.execute("TEST.ammoItem = nil")
    check(lua.eval("(R2F.Ammo.Count())") == 0, "15.4.1 slot 0's fake 'count 1' is not used: a bow and no arrows is 0, not 1")
    lua.execute("TEST.bagItems = { [0] = { { itemID = 2512, stackCount = 100 }, { itemID = 2589, stackCount = 5 }, { itemID = 2512, stackCount = 250 } },"
                " [1] = { { itemID = 2516, stackCount = 400 }, { itemID = 2512, stackCount = 50 } } }")
    check(lua.eval("(R2F.Ammo.Count())") == 400, "15.4.1 a bow counts arrows only, over all bags and stacks (100 + 250 + 50), not bullets or other items: %s" % lua.eval("(R2F.Ammo.Count())"))
    lua.execute("TEST.rangedItem = 2507")
    check(lua.eval("(R2F.Ammo.Count())") == 400, "15.4.1 a gun counts bullets only (400)")
    lua.execute("TEST.bagItems[1][1].stackCount = 123 TEST.rangedItem = 2508")
    check(lua.eval("(R2F.Ammo.Count())") == 400, "15.4.1 a crossbow counts arrows too (400)")
    lua.execute("TEST.rangedItem = 2515")
    check(lua.eval("(R2F.Ammo.Count())") is None, "15.4.1 a thrown weapon needs no ammunition: nothing to count")
    lua.execute("TEST.noRanged = true")
    check(lua.eval("(R2F.Ammo.Count())") is None, "15.4.1 no ranged weapon: nothing to count")
    lua.execute("R2F.Ammo.SetLock(true) R2F.Ammo.Update()")
    check(lua.eval("R2FAmmoFrame:IsShown()") is False, "15.4.1 no ranged weapon + locked: the icon stays hidden (no red 'low ammo' for a Hunter who isn't shooting)")
    lua.execute("R2FDB.ammo.shown = true R2F.Ammo.SetLock(false) R2F.Ammo.Update()")
    check(lua.eval("R2FAmmoFrame:IsShown()") is True and lua.eval("R2FAmmoFrame.count.__text") == "-", "15.4.1 unlocked with nothing to count: shown grey with '-' so it can be placed")
    lua.execute("TEST.noRanged = nil TEST.rangedItem = 2504 R2F.Ammo.Update()")
    check(lua.eval("R2FAmmoFrame.icon.__tex") == "Interface\\Icons\\INV_Ammo_Arrow_03", "15.4.1 the icon is the arrows' icon from the bags")

    # --- Threshold, hide when fine, colours ---------------------------------------------------
    lua, T = reminder_runtime("HUNTER")
    check(lua.eval("R2FDB.ammo.threshold") == 200 and lua.eval("R2FDB.ammo.shown") is True, "15.4 ammo: ticked profile, threshold 200")
    lua.execute("TEST.ammoItem = 11285 TEST.ammoCount = 1500 R2F.Ammo.SetLock(true)")
    check(lua.eval("R2FAmmoFrame:IsShown()") is False, "15.4 locked and ammo fine: hidden")
    lua.execute("TEST.ammoCount = 200 R2F.Ammo.Update()")
    check(lua.eval("R2FAmmoFrame:IsShown()") is False, "15.4 exactly at the threshold is still fine")
    lua.execute("TEST.ammoCount = 199 R2F.Ammo.Update()")
    check(lua.eval("R2FAmmoFrame:IsShown()") is True and border_of(lua, "R2FAmmoFrame") == RED, "15.4 under the threshold: shown with a red border")
    check(lua.eval("R2FAmmoFrame.count.__text") == "199", "15.4 the icon shows the count: %r" % lua.eval("R2FAmmoFrame.count.__text"))
    check(lua.eval("R2FAmmoFrame.count.__color[1]") == 1 and lua.eval("R2FAmmoFrame.count.__color[2]") < 0.5, "15.4 the count text turns red")
    check(lua.eval("R2FAmmoFrame.icon.__tex") == "Interface\\Icons\\INV_Ammo_Arrow_03", "15.4 icon is the equipped ammo's")
    lua.execute("TEST.ammoItem = nil TEST.ammoCount = nil R2F.Ammo.Update()")
    check(lua.eval("R2FAmmoFrame:IsShown()") is True and lua.eval("R2FAmmoFrame.count.__text") == "0"
          and lua.eval("R2FAmmoFrame.icon.__tex") == "Interface\\Icons\\INV_Ammo_Arrow_02", "15.4 no ammo at all: red 0 with the fallback icon")
    lua.execute("TEST.ammoItem = 11285 TEST.ammoCount = 1500 R2F.Ammo.SetLock(false)")
    check(lua.eval("R2FAmmoFrame:IsShown()") is True and border_of(lua, "R2FAmmoFrame") != RED,
          "15.4 unlocked and ammo fine: shown (grey) so it can be moved")
    lua.execute("R2F.Ammo.SetLock(true) R2F.Ammo.SetShown(false) TEST.ammoCount = 5 R2F.Ammo.Update()")
    check(lua.eval("R2FAmmoFrame:IsShown()") is False, "15.4 switched off: hidden even when ammo is low")
    lua.execute("R2F.Ammo.SetShown(true)")
    check(lua.eval("R2FAmmoFrame:IsShown()") is True, "15.4 switched on again: low ammo shows")
    # Threshold setting: steps of 50, clamped, and it changes what is low.
    lua.execute("TEST.ammoCount = 400 R2F.Ammo.Update()")
    check(lua.eval("R2FAmmoFrame:IsShown()") is False, "15.4 400 ammo with threshold 200: fine")
    lua.execute("R2F.Ammo.SetThreshold(500)")
    check(lua.eval("R2FDB.ammo.threshold") == 500 and lua.eval("R2FAmmoFrame:IsShown()") is True, "15.4 threshold 500: 400 ammo is low now")
    lua.execute("R2F.Ammo.SetThreshold(275)")
    check(lua.eval("R2FDB.ammo.threshold") == 300, "15.4 threshold rounds to the step (275 -> 300)")
    lua.execute("R2F.Ammo.SetThreshold(5)")
    check(lua.eval("R2FDB.ammo.threshold") == 50, "15.4 threshold minimum 50")
    lua.execute("R2F.Ammo.SetThreshold(99999)")
    check(lua.eval("R2FDB.ammo.threshold") == 1000, "15.4 threshold maximum 1000")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('icons') R2FAmmoThreshold:Fire('OnValueChanged', 650)")
    check(lua.eval("R2FDB.ammo.threshold") == 650, "15.4 the threshold slider sets it")
    check(font_text(lua, "^Turn red below: 650$") is not None, "15.4 the slider label shows the value")

    # --- Events and combat -------------------------------------------------------------------------
    lua, T = reminder_runtime("HUNTER")
    lua.execute("TEST.ammoItem = 11285 TEST.ammoCount = 1500 R2F.Ammo.SetLock(true)")
    for event in ("BAG_UPDATE_DELAYED", "UNIT_INVENTORY_CHANGED", "PLAYER_EQUIPMENT_CHANGED"):
        lua.execute("TEST.ammoCount = 1500 R2F.Ammo.Update()")
        lua.execute("TEST.ammoCount = 10")
        T.fire(event, "player")
        check(lua.eval("R2FAmmoFrame:IsShown()") is True, "15.4 %s updates the icon" % event)
    lua.execute("TEST.ammoCount = 1500 R2F.Ammo.Update() TEST.ammoCount = 10")
    T.fire("UNIT_INVENTORY_CHANGED", "party1")
    check(lua.eval("R2FAmmoFrame:IsShown()") is False, "15.4 a party member's inventory change doesn't recount your bags")
    T.combat = True
    T.errors = lua.table()
    lua.execute("TEST.ammoCount = 1500")
    T.fire("BAG_UPDATE_DELAYED")
    check(lua.eval("R2FAmmoFrame:IsShown()") is False and lua_table_to_list(lua.eval("TEST.errors")) == [],
          "15.4 works in combat: updates with no errors")
    lua.execute("TEST.ammoCount = 20")
    T.fire("BAG_UPDATE_DELAYED")
    check(lua.eval("R2FAmmoFrame:IsShown()") is True, "15.4 shows in combat when ammo runs low")
    T.combat = False

    # --- Slash commands -----------------------------------------------------------------------------
    lua, T = reminder_runtime("HUNTER")
    lua.execute('SlashCmdList.R2F("ammo lock")')
    check(lua.eval("R2FDB.ammo.lock") is True, "15.4 /r2f ammo lock locks")
    lua.execute('SlashCmdList.R2F("ammo")')
    check(lua.eval("R2FDB.ammo.shown") is False, "15.4 /r2f ammo hides")
    lua.execute('SlashCmdList.R2F("ammo")')
    check(lua.eval("R2FDB.ammo.shown") is True, "15.4 /r2f ammo shows again")

    # --- Saved positions and size ---------------------------------------------------------------------------
    lua, T = reminder_runtime("HUNTER")
    lua.execute("R2FAmmoFrame.__cx, R2FAmmoFrame.__cy = 111, -222 R2FAmmoFrame:Fire('OnDragStart') R2FAmmoFrame:Fire('OnDragStop')")
    check(lua.eval("R2FDB.ammo.x") == 111 and lua.eval("R2FDB.ammo.y") == -222, "15.4 dropping the ammo icon saves its position")
    lua.execute("MV = nil R2FAmmoFrame.StartMoving = function() MV = true end R2F.Ammo.SetLock(true) R2FAmmoFrame:Fire('OnDragStart')")
    check(lua.eval("MV") is None, "15.4 locked: a drag does not start")
    lua.execute("R2F.Ammo.SetLock(false) R2FAmmoFrame:Fire('OnDragStart')")
    check(lua.eval("MV") is True, "15.4 unlocked: a drag starts")
    lua.execute("R2FDB.ammo.x, R2FDB.ammo.y = 111, -222 R2F.Ammo.SetScale(2)")
    check(lua.eval("R2FDB.ammo.scale") == 2 and lua.eval("R2FAmmoFrame.__scale") == 2, "15.4 size applies to the frame")
    lua.execute("R2F.Ammo.SetScale(99)")
    check(lua.eval("R2FDB.ammo.scale") == 3, "15.4 size clamped to 300%")
    lua.execute("R2F.Ammo.SetScale(0.01)")
    check(lua.eval("R2FDB.ammo.scale") == 0.5, "15.4 size clamped to 50%")
    # Independent from the stance icon: a Warrior's position is untouched by this.
    lua, T = reminder_runtime("WARRIOR")
    lua.execute("R2FStanceFrame.__cx, R2FStanceFrame.__cy = 33, 44 R2FStanceFrame:Fire('OnDragStart') R2FStanceFrame:Fire('OnDragStop')")
    check(lua.eval("R2FDB.stance.x") == 33 and lua.eval("R2FDB.stance.y") == 44 and lua.eval("R2FDB.ammo.x") == 327,
          "15.4 each reminder keeps its own position")
    # Relog: saved settings come back.
    preset = "{ ammo = { shown = true, lock = true, scale = 1.5, x = 70, y = -80, threshold = 350 } }"
    lua, T = reminder_runtime("HUNTER", preset)
    check(lua.eval("R2FDB.ammo.threshold") == 350 and lua.eval("R2FDB.ammo.scale") == 1.5 and lua.eval("R2FDB.ammo.x") == 70,
          "15.4 relog: ammo settings persisted")
    pt = lua.eval("R2FAmmoFrame.__point")
    check(pt[1] == "CENTER" and pt[4] == 70 / 1.5 and pt[5] == -80 / 1.5, "15.4 relog: the icon is placed at the saved spot (%s, %s)" % (pt[4], pt[5]))
    # Bad saved values are repaired, not trusted.
    lua, T = reminder_runtime("HUNTER", "{ ammo = { threshold = 5, scale = 9, shown = 'yes' } }")
    check(lua.eval("R2FDB.ammo.threshold") == 200 and lua.eval("R2FDB.ammo.scale") == 1 and lua.eval("R2FDB.ammo.shown") is False,
          "15.4 invalid saved ammo values fall back to the defaults (off)")


PLAN_MAPS_LUA = """
  C_Map = {
    GetMapChildrenInfo = function(root, mapType, all)
      if root ~= 947 then return {} end
      return {
        { mapID = 1426, name = 'Dun Morogh', mapType = 3 },
        { mapID = 9999, name = 'Dun Morogh', mapType = 4 },
        { mapID = 1455, name = 'Ironforge', mapType = 3 },
        { mapID = 1428, name = 'Burning Steppes', mapType = 3 },
      }
    end,
    GetMapInfo = function(id)
      local names = { [947] = 'Azeroth', [1426] = 'Dun Morogh', [9999] = 'Dun Morogh', [1455] = 'Ironforge' }
      if names[id] then return { mapID = id, name = names[id], mapType = 3 } end
    end,
    GetBestMapForUnit = function() return TEST.hereMap end,
    GetPlayerMapPosition = function(id, unit)
      if TEST.herePos then return { GetXY = function() return TEST.herePos[1], TEST.herePos[2] end } end
    end,
  }
"""

PLAN_SEP = chr(30)


# BiZNav world stub: Dun Morogh (1426) is a 1000 x 1000 yard square on continent 0 with the
# game's axes (world x = north, world y = west); Ironforge (1455) is on continent 1 so it
# counts as "another continent"; 9999 has no world position.
NAV_WORLD_LUA = """
  function CreateVector2D(x, y) return { x = x, y = y, GetXY = function(v) return v.x, v.y end } end
  C_Map.GetWorldPosFromMapPos = function(mapID, v)
    if mapID == 1426 then return 0, CreateVector2D(1000 * (1 - v.y), 1000 * (1 - v.x)) end
    if mapID == 1455 then return 1, CreateVector2D(1000 * (1 - v.y), 1000 * (1 - v.x)) end
  end
  C_Map.GetMapPosFromWorldPos = function(cont, v, mapID)
    if cont == 0 and mapID == 1426 then return 1426, CreateVector2D(1 - v.y / 1000, 1 - v.x / 1000) end
    return nil
  end
  TEST.facing = 0
  function GetPlayerFacing() return TEST.facing end
"""


def waypoint_runtime(templates=True, maps=True, nav=False, preset=None):
    lua = new_runtime(templates)
    lua.execute("TEST.reset()")
    if not templates:
        lua.execute("TEST.templates.UIPanelScrollFrameTemplate = nil")
    if maps:
        lua.execute(PLAN_MAPS_LUA)
    if nav:
        lua.execute(NAV_WORLD_LUA)
    if preset:
        lua.execute("R2FCharDB = %s" % preset)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def chat_all(lua):
    return "\n".join(lua.eval("TEST.chat[%d]" % n) for n in range(1, lua.eval("#TEST.chat") + 1))


RANK_SPELLBOOK_LUA = """
  -- A fake spellbook for ADDON_PLAN 16. Unranked "Charge" is Forever's top rank (1240289),
  -- which a level-18 Warrior doesn't know; "Rend" resolves to a spell the Warrior knows.
  SPELLS = {
    ['Charge'] = 1240289, ['Charge(Rank 1)'] = 100, ['Charge(Rank 2)'] = 101, ['Charge(Rank 3)'] = 102,
    ['Rend'] = 500, ['Rend(Rank 1)'] = 500, ['Rend(Rank 2)'] = 501,
    ['Hamstring'] = 700,
  }
  KNOWN = { [100] = true, [500] = true, [700] = true }
  C_Spell.GetSpellInfo = function(name)
    local id = SPELLS[name]
    if not id then
      for k, v in pairs(SPELLS) do if k:lower() == name:lower() then id = v name = k end end
    end
    if id then return { name = name, spellID = id } end
  end
  IsPlayerSpell = function(id) return KNOWN[id] == true end
"""


def rank_runtime(known_extra=""):
    lua = new_runtime()
    lua.execute("TEST.reset() R2FDB = nil R2FCharDB = nil")
    lua.execute(RANK_SPELLBOOK_LUA)
    if known_extra:
        lua.execute(known_extra)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def rank_add(lua, short, body, class_="WARRIOR"):
    lua.globals().RS_SHORT, lua.globals().RS_BODY, lua.globals().RS_CLASS = short, body, class_
    lua.execute("R2F.Library.Apply({ { id = RS_CLASS .. '/' .. RS_SHORT, class = RS_CLASS, section = 'General', "
                "group = 'Damage / offensive', name = RS_SHORT, short = RS_SHORT, body = RS_BODY } }, 1)")
    return class_ + "/" + short


def rewrite(lua, body):
    lua.globals().RB = body
    return lua.eval("(R2F.Ranks.Rewrite(RB))")


def test_ranks():
    """ADDON_PLAN 16: rank-aware game macros (library bodies stay unranked)."""
    lua, T = rank_runtime()
    R1 = "Charge(Rank 1)"
    # --- Rewrite: the section 16 cases ----------------------------------------------------------
    check(rewrite(lua, "#showtooltip Charge\n/cast [harm] Charge") == "#showtooltip Charge(Rank 1)\n/cast [harm] Charge(Rank 1)",
          "16 unranked Charge resolves to an unknown spell -> Rank 1 in #showtooltip and /cast: %r" % rewrite(lua, "#showtooltip Charge\n/cast [harm] Charge"))
    check(rewrite(lua, "/cast Rend") == "/cast Rend", "16 Rend resolves to a known spell: left alone")
    check(rewrite(lua, "/cast Shoot") == "/cast Shoot", "16 a spell the client doesn't know at all: left alone")
    check(rewrite(lua, "/cast Hamstring") == "/cast Hamstring", "16 another known spell: left alone")
    lua.execute("KNOWN[101] = true")
    check(rewrite(lua, "/cast Charge") == "/cast Charge(Rank 2)", "16 Rank 1 and 2 known -> the highest known rank (2)")
    lua.execute("KNOWN[102] = true")
    check(rewrite(lua, "/cast Charge") == "/cast Charge(Rank 3)", "16 Rank 3 known too -> 3")
    lua.execute("KNOWN[100], KNOWN[101], KNOWN[102] = nil, nil, nil")
    check(rewrite(lua, "/cast Charge") == "/cast Charge", "16 no rank known (not learned yet): left alone")
    lua.execute("KNOWN[100] = true")
    # Pinned ranks (the site's Charge(Rank 1) stopgap).
    check(rewrite(lua, "#showtooltip Charge(Rank 1)\n/cast Charge(Rank 1)") == "#showtooltip Charge(Rank 1)\n/cast Charge(Rank 1)",
          "16 a pinned rank with nothing higher known: unchanged")
    lua.execute("KNOWN[101] = true")
    check(rewrite(lua, "/cast Charge(Rank 1)") == "/cast Charge(Rank 2)", "16 a pinned Rank 1 is raised once Rank 2 is known")
    check(rewrite(lua, "/cast Charge(Rank 3)") == "/cast Charge(Rank 3)", "16 a pinned higher rank is never lowered")
    check(rewrite(lua, "/cast Charge ( rank 1 )") == "/cast Charge(Rank 2)", "16 odd spacing / case in the pinned rank is understood")
    lua.execute("KNOWN[101] = nil")
    # Syntax around the name.
    check(rewrite(lua, "/cast [@mouseover,harm][harm] Charge; [help] Rend") == "/cast [@mouseover,harm][harm] Charge(Rank 1); [help] Rend",
          "16 conditionals and ;-clauses are kept")
    check(rewrite(lua, "/cast !Charge") == "/cast !Charge(Rank 1)", "16 the ! prefix is kept")
    check(rewrite(lua, "/CAST Charge") == "/CAST Charge(Rank 1)", "16 /CAST in capitals")
    check(rewrite(lua, "/castsequence reset=5 Charge, Rend") == "/castsequence reset=5 Charge(Rank 1), Rend", "16 /castsequence with reset=")
    check(rewrite(lua, "/castsequence [harm] reset=target Charge, Hamstring, Charge") ==
          "/castsequence [harm] reset=target Charge(Rank 1), Hamstring, Charge(Rank 1)", "16 /castsequence with conditions, repeats")
    check(rewrite(lua, "#showtooltip\n/cast Charge") == "#showtooltip\n/cast Charge(Rank 1)", "16 bare #showtooltip is left alone")
    check(rewrite(lua, "#showtooltip [harm] Charge; Rend") == "#showtooltip [harm] Charge(Rank 1); Rend", "16 #showtooltip with conditionals")
    check(rewrite(lua, "/use Charge\n/startattack\n/say Charge") == "/use Charge\n/startattack\n/say Charge", "16 other commands are never touched")
    check(rewrite(lua, "/cast   [harm]   Charge  ") == "/cast   [harm]   Charge(Rank 1)  ", "16 spacing is preserved")
    # 255-character limit: the ranked text must fit.
    long_body = "/cast Charge\n" + "/say " + "x" * 235
    check(len(long_body) <= 255 and len(long_body.replace("Charge", "Charge(Rank 1)")) > 255, "16 (test body is near the limit)")
    lua.globals().RB = long_body
    r, tooLong = lua.eval("R2F.Ranks.Rewrite(RB)")
    check(r == long_body and tooLong is True, "16 a ranked body over 255 characters is not used (original kept, flagged)")
    # No C_Spell.GetSpellInfo -> nothing happens (the old GetSpellInfo global doesn't exist on this client).
    lua.execute("SAVED_GSI = C_Spell.GetSpellInfo C_Spell.GetSpellInfo = nil")
    check(rewrite(lua, "/cast Charge") == "/cast Charge", "16 without C_Spell.GetSpellInfo nothing is rewritten")
    lua.execute("C_Spell.GetSpellInfo = SAVED_GSI")

    # --- Game macros: create, library untouched, stable on login ------------------------------------
    lua, T = rank_runtime()
    cid = rank_add(lua, "Charge", "#showtooltip Charge\n/cast [harm] Charge")
    rid = rank_add(lua, "Rend", "#showtooltip Rend\n/cast [harm] Rend")
    lua.execute("R2F.Macros.Ensure(%r) R2F.Macros.Ensure(%r)" % (cid, rid))
    check(T.bodyOf("Charge") == "#showtooltip Charge(Rank 1)\n/cast [harm] Charge(Rank 1)", "16 the dragged Charge macro is created with Rank 1: %r" % T.bodyOf("Charge"))
    check(T.bodyOf("Rend") == "#showtooltip Rend\n/cast [harm] Rend", "16 Rend is created exactly as the site has it")
    check(lua.eval("R2F.Library.Get(%r).body" % cid) == "#showtooltip Charge\n/cast [harm] Charge", "16 the library body stays unranked")
    check(lua.eval("R2F.Macros.Classify(%r, R2F.Library.Get(%r))" % (cid, cid)) == "unchanged", "16 a ranked macro counts as up to date, not edited")
    check("Charge" in names_of(lua.eval("R2F.Macros.TidyCandidates()")), "16 the ranked macro is still 'ours, unedited' (Tidy up sees it)")
    T.calls = lua.table()
    n = lua.eval("R2F.Macros.SyncOnLogin()")
    check(n == 0 and lua_table_to_list(lua.eval("TEST.calls")) == [], "16 login sync leaves ranked macros alone (no EditMacro): %s" % lua_table_to_list(lua.eval("TEST.calls")))
    # Import of the same site text: no update planned.
    lua.execute("local e = R2F.Library.Get(%r) PLAN = R2F.Macros.PlanUpdates({ { id = %r, body = e.body, icon = e.icon } }, R2F.Library.db.library)" % (cid, cid))
    plan_n = lua.eval("#PLAN.update")
    check(plan_n == 0, "16 re-importing the same text plans no update for a ranked macro")

    # --- Learning a rank raises the macro ----------------------------------------------------------------
    T.chat = lua.table()
    T.calls = lua.table()
    lua.execute("KNOWN[101] = true")
    T.fire("LEARNED_SPELL_IN_TAB")
    T.runTimers()
    check(T.bodyOf("Charge") == "#showtooltip Charge(Rank 2)\n/cast [harm] Charge(Rank 2)", "16 learning Rank 2 raises the macro: %r" % T.bodyOf("Charge"))
    check(T.bodyOf("Rend") == "#showtooltip Rend\n/cast [harm] Rend" and lua_table_to_list(lua.eval("TEST.calls")) == ["edit:Charge"],
          "16 only the macro that needed it was edited: %s" % lua_table_to_list(lua.eval("TEST.calls")))
    check("raised spell ranks in 1 macro." in chat_all(lua), "16 chat says it")
    check(lua.eval("R2F.Macros.SyncRanks()") == 0, "16 after raising, the macro is up to date again (not 'edited')")
    lua.execute("KNOWN[102] = true")
    T.fire("SPELLS_CHANGED")
    T.runTimers()
    check("Rank 3" in T.bodyOf("Charge"), "16 SPELLS_CHANGED works too (Rank 3)")

    # --- Combat: queued, then applied -----------------------------------------------------------------------------
    lua, T = rank_runtime()
    cid = rank_add(lua, "Charge", "#showtooltip Charge\n/cast [harm] Charge")
    lua.execute("R2F.Macros.Ensure(%r)" % cid)
    T.calls = lua.table()
    T.chat = lua.table()
    T.combat = True
    lua.execute("KNOWN[101] = true")
    T.fire("LEARNED_SPELL_IN_TAB")
    T.runTimers()
    check("Rank 1" in T.bodyOf("Charge") and lua_table_to_list(lua.eval("TEST.calls")) == [] and lua.eval("R2F.Macros.QueueSize()") == 1,
          "16 in combat nothing is edited; the update is queued")
    check("when combat ends" in chat_all(lua), "16 combat: the player is told")
    T.combat = False
    lua.execute("R2F.Macros.RunQueue()")
    check("Rank 2" in T.bodyOf("Charge") and lua.eval("R2F.Macros.QueueSize()") == 0, "16 after combat the rank is raised")

    # --- Edited by the player: never touched ---------------------------------------------------------------------------
    lua, T = rank_runtime()
    cid = rank_add(lua, "Charge", "#showtooltip Charge\n/cast [harm] Charge")
    lua.execute("R2F.Macros.Ensure(%r)" % cid)
    lua.execute("TEST.setBody('Charge', '/cast Charge(Rank 1)\\n/say my own')")
    lua.execute("KNOWN[101] = true")
    T.calls = lua.table()
    T.fire("LEARNED_SPELL_IN_TAB")
    T.runTimers()
    check(T.bodyOf("Charge") == "/cast Charge(Rank 1)\n/say my own" and lua_table_to_list(lua.eval("TEST.calls")) == [],
          "16 a macro the player edited is never touched")
    check(lua.eval("R2F.Macros.Classify(%r, R2F.Library.Get(%r))" % (cid, cid)) == "edited", "16 ... and still counts as edited")

    # --- Pinned site macro, update and replace paths ----------------------------------------------------------------------
    lua, T = rank_runtime("KNOWN[101] = true")
    pid = rank_add(lua, "ChargeP", "#showtooltip Charge(Rank 1)\n/cast [harm] Charge(Rank 1)")
    lua.execute("R2F.Macros.Ensure(%r)" % pid)
    check("Charge(Rank 2)" in T.bodyOf("ChargeP") and "Charge(Rank 1)" not in T.bodyOf("ChargeP"),
          "16 the site's pinned Charge(Rank 1) is created at the highest known rank (2)")
    # A site change to the body: the update is written ranked too.
    lua.globals().NEWBODY = "#showtooltip Charge\n/cast [harm] Charge\n/startattack"
    lua.execute("R2F.Library.Apply({ { id = %r, class = 'WARRIOR', section = 'General', group = 'Damage / offensive', name = 'ChargeP', "
                "short = 'ChargeP', body = NEWBODY } }, 2) R2F.Macros.Update(%r)" % (pid, pid))
    check(T.bodyOf("ChargeP") == "#showtooltip Charge(Rank 2)\n/cast [harm] Charge(Rank 2)\n/startattack", "16 a site update is written with ranks: %r" % T.bodyOf("ChargeP"))
    # Replace: another macro with the same name is overwritten with the ranked text.
    lua.execute("TEST.addMacro('Hamstringer', '/say hi', true)")
    hid = rank_add(lua, "Hamstringer", "/cast Charge")
    lua.execute("R2F.Macros.Replace(%r)" % hid)
    check(T.bodyOf("Hamstringer") == "/cast Charge(Rank 2)", "16 Replace writes the ranked body")

    # --- /r2f ranks ----------------------------------------------------------------------------------------------------------
    lua, T = rank_runtime()
    cid = rank_add(lua, "Charge", "#showtooltip Charge\n/cast [harm] Charge")
    cid2 = rank_add(lua, "Charge+Rend", "/cast Charge\n/cast Rend")
    rid = rank_add(lua, "Rend", "/cast Rend")
    lua.execute("R2F.Macros.Ensure(%r) R2F.Macros.Ensure(%r) R2F.Macros.Ensure(%r)" % (cid, cid2, rid))
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("ranks")')
    txt = chat_all(lua)
    check("Charge -> Charge(Rank 1) (in Charge, Charge+Rend)" in txt and "Rend ->" not in txt and "Hamstring" not in txt,
          "16 /r2f ranks lists Charge with the rank used and the macros, and not Rend: %r" % txt)
    lua.execute("KNOWN[101] = true")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("ranks")')
    check("Charge -> Charge(Rank 2)" in chat_all(lua), "16 /r2f ranks follows the learned rank")
    lua.execute("KNOWN[100], KNOWN[101] = nil, nil")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("ranks")')
    check("you know no rank of it yet" in chat_all(lua), "16 /r2f ranks: spell with no known rank says so")
    lua.execute("KNOWN[1240289] = true")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("ranks")')
    check("resolves to a spell you know" in chat_all(lua), "16 /r2f ranks: nothing to report when every plain name is known")
    lua.execute("KNOWN[1240289] = nil KNOWN[100] = true SAVED_GSI = C_Spell.GetSpellInfo C_Spell.GetSpellInfo = nil")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("ranks")')
    check("no C_Spell.GetSpellInfo" in chat_all(lua), "16 /r2f ranks without the API says so")
    lua.execute("C_Spell.GetSpellInfo = SAVED_GSI")
    longid = rank_add(lua, "Longone", "/cast Charge\n/say " + "x" * 235)
    lua.execute("R2F.Macros.Ensure(%r)" % longid)
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("ranks")')
    check("kept without ranks" in chat_all(lua) and "Longone" in chat_all(lua), "16 /r2f ranks names macros kept unranked because of the 255 limit")
    check(T.bodyOf("Longone") == "/cast Charge\n/say " + "x" * 235, "16 ... and that game macro really is the unranked text")

    # --- Spellbook scan: the rank is found even when the spell-id checks all say "unknown" ------------------
    lua, T = rank_runtime()
    lua.execute("KNOWN = {}")   # IsPlayerSpell says no to everything, like a client whose rank ids differ
    check(rewrite(lua, "/cast Charge") == "/cast Charge", "16.1 no id check and no spellbook: left alone")
    lua.execute('''BOOK = { { name = 'Charge', subName = 'Rank 1', spellID = 555 }, { name = 'Rend', subName = 'Rank 1' },
                    { name = 'Hamstring', subName = '' } }
      C_SpellBook = {
        GetNumSpellBookSkillLines = function() return 1 end,
        GetSpellBookSkillLineInfo = function(i) return { itemIndexOffset = 0, numSpellBookItems = #BOOK } end,
        GetSpellBookItemInfo = function(i, bank) return BOOK[i] end,
      }''')
    check(rewrite(lua, "#showtooltip Charge\n/cast Charge") == "#showtooltip Charge(Rank 1)\n/cast Charge(Rank 1)",
          "16.1 modern spellbook lists Charge, Rank 1 -> Rank 1 even though every spell-id check says no")
    lua.execute("BOOK[1].subName = 'Rank 2'")
    check(rewrite(lua, "/cast Charge(Rank 1)") == "/cast Charge(Rank 2)", "16.1 the spellbook's higher rank raises a pinned Rank 1")
    lua.execute("KNOWN[100] = true")   # id-based says Rank 1; the book says 2 -> the higher one wins
    check(rewrite(lua, "/cast Charge") == "/cast Charge(Rank 2)", "16.1 the higher of the two answers wins")
    lua.execute("BOOK[1].subName = ''")
    check(rewrite(lua, "/cast Charge") == "/cast Charge(Rank 1)", "16.1 a book entry without a rank text falls back to the id answer")
    # Classic tab functions instead of C_SpellBook.
    lua.execute('''C_SpellBook = nil KNOWN = {}
      BOOK2 = { { 'Charge', 'Rank 1' }, { 'Rend', 'Rank 1' } }
      GetNumSpellTabs = function() return 1 end
      GetSpellTabInfo = function(t) return 'General', nil, 0, #BOOK2 end
      GetSpellBookItemName = function(i, kind) local e = BOOK2[i] if e then return e[1], e[2] end end''')
    check(rewrite(lua, "/cast Charge") == "/cast Charge(Rank 1)", "16.1 classic spellbook tab functions work too")
    lua.execute("GetNumSpellTabs, GetSpellTabInfo, GetSpellBookItemName = nil, nil, nil")
    # /r2f ranks uses the book as well.
    lua.execute('''BOOK = { { name = 'Charge', subName = 'Rank 1', spellID = 555 } }
      C_SpellBook = {
        GetNumSpellBookSkillLines = function() return 1 end,
        GetSpellBookSkillLineInfo = function(i) return { itemIndexOffset = 0, numSpellBookItems = #BOOK } end,
        GetSpellBookItemInfo = function(i, bank) return BOOK[i] end,
      }''')
    cid = rank_add(lua, "Charge", "/cast Charge")
    lua.execute("R2F.Macros.Ensure(%r)" % cid)
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("ranks")')
    check("Charge -> Charge(Rank 1)" in chat_all(lua), "16.1 /r2f ranks reports the rank found in the spellbook: %r" % chat_all(lua))

    # --- /r2f rankdebug -------------------------------------------------------------------------------------------------
    lua, T = rank_runtime()
    lua.execute("KNOWN[100] = true")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("rankdebug charge")')
    txt = chat_all(lua)
    check("rankdebug Charge: plain name -> spellID 1240289" in txt and "IsPlayerSpell=no" in txt, "16.1 rankdebug shows the plain name's id and the known-checks: %r" % txt)
    check("(Rank 1) -> spellID 100" in txt and "IsPlayerSpell=yes" in txt and "(Rank 2) -> spellID 101" in txt, "16.1 rankdebug lists the ranks with their ids")
    check("spellbook: not listed under that name" in txt and "the addon would use: Charge(Rank 1)" in txt, "16.1 rankdebug: spellbook line and the rank the addon would use")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("rankdebug")')
    check("usage: /r2f debug rank Charge" in chat_all(lua), "16.1 rankdebug without a spell name prints the usage")


GAMEPLAY_API_LUA = """
  -- A fake vendor, bags, duel and error frame (ADDON_PLAN 17).
  REPAIRS, SOLD, DUELS_CANCELED, POPUPS, MONEY = {}, {}, 0, {}, 100000
  REPAIR_COST, CAN_REPAIR = 1250, true
  CanMerchantRepair = function() return CAN_REPAIR end
  GetRepairAllCost = function() return REPAIR_COST, REPAIR_COST > 0 end
  GetMoney = function() return MONEY end
  RepairAllItems = function(guild) table.insert(REPAIRS, guild == nil and 'own gold' or 'guild') end
  BAGS = {
    [0] = {
      { quality = 0, hasNoValue = false, stackCount = 3, hyperlink = 'gray1' },    -- sells, 25c x 3
      { quality = 1, hasNoValue = false, stackCount = 1, hyperlink = 'white' },    -- never
      { quality = 0, hasNoValue = true,  stackCount = 1, hyperlink = 'novalue' },  -- never (no vendor value)
      { quality = 0, hasNoValue = false, stackCount = 1, hyperlink = 'zero' },     -- price 0: skipped
    },
    [1] = { { quality = 0, hasNoValue = false, stackCount = 1, hyperlink = 'gray2' } },   -- sells, 100c
  }
  PRICES = { gray1 = 25, gray2 = 100, zero = 0, white = 50 }
  C_Container = {
    GetContainerNumSlots = function(bag) return BAGS[bag] and #BAGS[bag] or 0 end,
    GetContainerItemInfo = function(bag, slot) local it = BAGS[bag] and BAGS[bag][slot] if it and not it.sold then return it end end,
    UseContainerItem = function(bag, slot) table.insert(SOLD, bag .. ':' .. slot) BAGS[bag][slot].sold = true end,
  }
  GetItemInfo = function(link)
    if PRICES[link] ~= nil then return link, link, 0, 0, 0, '', '', 1, '', 0, PRICES[link] end
  end
  CancelDuel = function() DUELS_CANCELED = DUELS_CANCELED + 1 end
  StaticPopup_Hide = function(which) table.insert(POPUPS, which) end
  ERR_OUT_OF_RAGE = 'Not enough rage'
  SPELL_FAILED_NOT_READY = 'Ability is not ready yet'
  SHOWN = {}
  UIErrorsFrame = CreateFrame('Frame', 'UIErrorsFrame', UIParent)
  UIErrorsFrame.AddMessage = function(self, msg) table.insert(SHOWN, msg) end
  ERRORS_ADDMESSAGE = UIErrorsFrame.AddMessage
  -- Blizzard's own frame shows UI_ERROR_MESSAGE itself.
  UIErrorsFrame:RegisterEvent('UI_ERROR_MESSAGE')
  UIErrorsFrame:SetScript('OnEvent', function(self, event, errorType, msg) self:AddMessage(msg) end)
  TEST.cvars.xpBarText = '0'
"""


def gameplay_runtime(preset=None, token=None, api=True):
    lua = new_runtime()
    lua.execute("TEST.reset()")
    if token:
        lua.execute("TEST.classToken = %r" % token)
    lua.execute("TEST.cvars.xpBarText = nil")
    if api:
        lua.execute(GAMEPLAY_API_LUA)
    else:
        lua.execute("UIErrorsFrame = nil")
    if preset:
        lua.execute("R2FDB = %s" % preset)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def test_alterac_valley():
    """The Alterac Valley counter: result and real reputation per match, per character."""
    lua, T = gameplay_runtime()
    lua.execute("""MAP, WINNER, REP = 0, nil, 1000
      UnitFactionGroup = function() return 'Alliance' end
      GetInstanceInfo = function() return 'x', 'pvp', 0, '', 0, 0, false, MAP end
      GetBattlefieldWinner = function() return WINNER end
      C_PvP, C_Reputation = nil, nil
      GetFactionInfoByID = function(id) assert(id == 730) return 'Stormpike', '', 4, 0, 3000, REP end""")
    check(lua.eval("R2FDB.gameplay.avcount") is not True, "av: ships off")
    lua.execute("R2F.Gameplay.SetOn('avcount', true)")

    def match(winner, gained):
        lua.execute("MAP, WINNER = 30, nil")
        T.fire("PLAYER_ENTERING_WORLD")
        lua.execute("WINNER = %s" % winner)
        T.fire("UPDATE_BATTLEFIELD_SCORE")
        T.fire("UPDATE_BATTLEFIELD_SCORE")
        lua.execute("REP = REP + %d MAP = 0" % gained)
        T.fire("PLAYER_ENTERING_WORLD")

    match(1, 1200)
    match(0, 800)
    got = [lua.eval("R2FCharDB.av." + k) for k in ("wins", "losses", "winRep", "lossRep")]
    check(got == [1, 1, 1200, 800], "av: one win and one loss with the reputation each gave: %s" % got)
    lines = " | ".join(lua.eval("R2F.AlteracValley.Lines()[%d]" % i) for i in range(1, 4))
    check("1 wins, 1 losses (2 matches)" in lines and "39000 reputation, about 39 more matches" in lines,
          "av: totals and the matches left at your own average: %s" % lines)
    # Walking out before the end counts nothing.
    lua.execute("MAP, WINNER = 30, nil")
    T.fire("PLAYER_ENTERING_WORLD")
    lua.execute("MAP = 0")
    T.fire("PLAYER_ENTERING_WORLD")
    check(lua.eval("R2FCharDB.av.wins + R2FCharDB.av.losses") == 2, "av: leaving early is not counted")
    # The PvP tab: the match list, with your own scoreboard row.
    lua.execute("""UnitName = function() return 'Me' end
      GetNumBattlefieldScores = function() return 2 end
      GetBattlefieldScore = function(i) if i == 2 then return 'Me', 3, 17, 4 end return 'Other', 9, 9, 9 end""")
    match(1, 500)
    row = [lua.eval("R2FCharDB.av.log[1]." + k) for k in ("won", "rep", "kills", "hks", "deaths")]
    check(row == [True, 500, 3, 17, 4] and lua.eval("#R2FCharDB.av.log") == 3, "av: the match is listed: %s" % row)
    lua.execute("R2F.MainWindow.Show('pvp') R2F.PvPTab.ShowPage('av')")
    check(lua.eval("R2F.MainWindow.Title()") == "Road to Forever: PvP", "av: the PvP tab opens")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.PVP_WON", "WONS")
    check(lua.eval("#WONS") >= 2, "av: the tab lists the won matches")
    lua.execute('SlashCmdList.R2F("av reset")')
    check(lua.eval("#R2FCharDB.av.log") == 0, "av: reset empties the list")
    check(lua.eval("R2FCharDB.av.wins + R2FCharDB.av.losses + R2FCharDB.av.winRep") == 0, "av: /r2f av reset")


def test_honor_tracker():
    """The honor and rank tracker: each match's honor (by cause) and rank points, from the events the game sends."""
    lua, T = gameplay_runtime()
    lua.execute("""MAP, KIND, HONOR, EARNED, SIDE = 0, 'none', 9996, 970, 'Alliance'
      UnitFactionGroup = function() return SIDE end
      GetInstanceInfo = function() return MAP == 0 and 'Eastern Kingdoms' or 'Darkspear Islands', KIND, 0, '', 0, 0, false, MAP end
      C_CurrencyInfo = { GetCurrencyInfo = function(id) assert(id == 1792) return { quantity = HONOR, maxQuantity = 25000 } end }
      C_MajorFactions = {
        GetMajorFactionProgressionInfo = function(id) assert(id == 2800)
          return { renownLevel = 4, renownReputationEarned = EARNED, renownLevelThreshold = 1350, maxLevel = 14,
                   currentWeekProgressiveMaxLevel = 12, previousWeekProgressiveMaxLevel = 11, weekNumber = 7 } end,
        GetTotalReputationForRenownLevel = function(id, rank)
          return ({ 750, 1650, 2700, 3900, 5250, 6750, 8400, 10200, 12150, 14250, 16600, 19100, 21750, 24750 })[rank] end }
      C_DateAndTime = { GetSecondsUntilWeeklyReset = function() return 100000 end }
      C_PvP, GetBattlefieldWinner = nil, nil
      function gain(n, source) HONOR = HONOR + n TEST.fire('CURRENCY_DISPLAY_UPDATE', 1792, HONOR, n, source, 18) end
      function rank(n) EARNED = EARNED + n TEST.fire('UPDATE_FACTION') TEST.runShortTimers() end
      function enter() MAP, KIND = 1234, 'pvp' TEST.fire('PLAYER_ENTERING_WORLD') end
      function leave() MAP, KIND = 0, 'none' TEST.fire('PLAYER_ENTERING_WORLD') end""")
    check(lua.eval("R2FDB.gameplay.pvpcount") is False, "honor: ships off")
    lua.execute("R2F.Gameplay.SetOn('pvpcount', true)")

    # A loss, as the game sent it in Darkspear Islands: kills +1, a flag +28, then the end bonus +55 and 25 rank points.
    lua.execute("enter() gain(1, 6) gain(28, 49) TEST.fire('PVP_MATCH_COMPLETE', 0, 982) gain(55, 49) rank(25) leave()")
    row = lambda k: lua.eval("R2FCharDB.honor.log[1]." + k)
    check(row("won") is False and row("honor") == 84 and row("kill") == 1 and row("obj") == 28 and row("bonus") == 55,
          "honor: a loss is booked with its honor by cause")
    check(row("rp") == 25 and row("secs") == 982 and row("name") == "Darkspear Islands" and row("bg") == 1234,
          "honor: rank points, the match length from the event and the battleground")
    check(lua.eval("R2FCharDB.honor.week.honor") == 84 and lua.eval("R2FCharDB.honor.week.rp") == 25
          and lua.eval("R2FCharDB.honor.today.honor") == 84, "honor: the week and the day add up")
    check(lua.eval("R2FCharDB.honor.perBG['1234'].losses") == 1 and lua.eval("R2FCharDB.honor.perBG['1234'].lossRp") == 25,
          "honor: the battleground's totals")
    check(lua.eval("R2FCharDB.honor.changes[1].kind") == "match" and lua.eval("R2FCharDB.honor.changes[1].extra.rp") == 25,
          "honor: the match is the newest line of the changes list")
    check(lua.eval("R2FCharDB.honor.current") is None, "honor: nothing is left open after leaving")
    check(lua.eval("R2F.Honor.BGRows()[1].enough") is False and lua.eval("R2F.Honor.BGRows()[1].perHour") is None
          and lua.eval("R2F.Honor.BGRows()[1].lossHonor") == 84, "honor: no honor per hour before three matches")

    # A win; Horde would be 0, so the Alliance win is 1.
    lua.execute("enter() gain(2, 6) gain(30, 49) TEST.fire('PVP_MATCH_COMPLETE', 1, 600) gain(120, 49) rank(100) leave()")
    check(row("won") is True and row("honor") == 152 and row("rp") == 100 and row("secs") == 600, "honor: a win")
    lua.execute("SIDE = 'Horde' enter() TEST.fire('PVP_MATCH_COMPLETE', 1, 500) leave() SIDE = 'Alliance'")
    check(row("won") is False, "honor: the same winner is a loss for the other side")

    # Leaving before the end counts no match, but the honor is still honor.
    before = lua.eval("#R2FCharDB.honor.log")
    lua.execute("enter() gain(5, 6) leave()")
    check(lua.eval("#R2FCharDB.honor.log") == before and lua.eval("R2FCharDB.honor.earned") == 84 + 152 + 5,
          "honor: leaving early books no match, the honor still counts")

    # Outside a match: a world kill, and a weekly turn-in (honor and rank points credited to the quest).
    lua.execute("gain(1, 6)")
    check(lua.eval("R2FCharDB.honor.src.worldHonor") == 1, "honor: a kill in the world")
    lua.execute("""C_QuestLog = { GetTitleForQuestID = function() return 'Field of Honor: Week 5' end }
      TEST.fire('QUEST_TURNED_IN', 96916) gain(300, 49) rank(750)""")
    check(lua.eval("R2FCharDB.honor.src.questHonor") == 300 and lua.eval("R2FCharDB.honor.src.questRp") == 750
          and lua.eval("R2FCharDB.honor.changes[1].cause") == "Field of Honor: Week 5", "honor: a weekly turn-in")

    # The summary: points, the cap, room, and averages only once there are enough matches.
    s = lambda k: lua.eval("R2F.Honor.Summary()." + k)
    check(s("rank") == 4 and s("points") == 3900 + 970 + 25 + 100 + 750 and s("capRank") == 12 and s("capPoints") == 19100,
          "honor: summary has the rank, the points and the weekly cap in points")
    check(s("room") == 19100 - s("points") and s("atCap") is False, "honor: room under the weekly cap")
    lua.execute("enter() gain(40, 49) TEST.fire('PVP_MATCH_COMPLETE', 1, 900) gain(100, 49) rank(100) leave()")
    row1 = lambda k: lua.eval("R2F.Honor.BGRows()[1]." + k)
    check(row1("enough") is True and row1("perHour") is not None and row1("best") is True and row1("winHonor") is not None,
          "honor: averages and honor per hour from three matches")

    # The weekly cap, and the line saying what to do.
    lua.execute("EARNED = 1350 + 1000 TEST.fire('UPDATE_FACTION')")
    check(isinstance(lua.eval("R2F.Honor.Next()"), str) and lua.eval("R2F.Honor.Next()") != "", "honor: there is always a next line")

    # The PvP tab and the commands.
    lua.execute('SlashCmdList.R2F("honor")')
    check(any("Rank 4" in c for c in chat_lines(lua)), "honor: /r2f honor prints a summary")
    # /r2f honor fix <n>: takes rank points off the counters and the "something else" line, keeps the matches.
    lua.execute("""local d = R2FCharDB.honor
      d.today.rp, d.week.rp, d.src.otherRp = 1425, 1425, 1350
      table.insert(d.changes, 1, { when = 1, kind = "rp", amount = 1350, cause = "other" })""")
    matches = lua.eval("#R2FCharDB.honor.log")
    lua.execute('SlashCmdList.R2F("honor fix 600")')
    check(lua.eval("R2FCharDB.honor.today.rp") == 825 and lua.eval("R2FCharDB.honor.week.rp") == 825,
          "honor: fix takes the points off today and this week")
    check(lua.eval("R2FCharDB.honor.changes[1].amount") == 750, "honor: fix corrects the something-else line")
    check(lua.eval("#R2FCharDB.honor.log") == matches, "honor: fix keeps the matches")
    lua.execute('SlashCmdList.R2F("honor fix")')
    check(any("honor fix and a number" in c for c in chat_lines(lua)), "honor: fix without a number says how to use it")
    lua.execute('SlashCmdList.R2F("honor reset")')
    check(lua.eval("#R2FCharDB.honor.log") == 0 and lua.eval("R2FCharDB.honor.earned") == 0, "honor: /r2f honor reset")

    # A profile that had the Alterac Valley counter on gets the tracker on once.
    lua2, _ = gameplay_runtime(preset="{ gameplay = { avcount = true } }")
    check(lua2.eval("R2FDB.gameplay.pvpcount") is True, "honor: the old counter's setting carries over")
    check(lua2.eval("R2FDB.gameplay.avcount") is False, "honor: the old counter is switched off so a match prints once")

    # The scoreboard: the record by GUID, then the old rows with a realm on the name.
    lua.execute("""UnitGUID = function() return 'Player-1-A' end
      UnitName = function() return 'Me' end
      C_PvP = { GetScoreInfoByPlayerGuid = function(g) assert(g == 'Player-1-A')
        return { killingBlows = 7, honorableKills = 41, deaths = 3 } end }""")
    lua.execute("enter() gain(1, 6) TEST.fire('PVP_MATCH_COMPLETE', 1, 600) gain(55, 49) rank(25) leave()")
    check(lua.eval("R2FCharDB.honor.log[1].kb") == 7 and lua.eval("R2FCharDB.honor.log[1].deaths") == 3,
          "honor: killing blows and deaths come from the scoreboard record")
    lua.execute("""C_PvP = nil
      GetNumBattlefieldScores = function() return 2 end
      GetBattlefieldScore = function(i) if i == 1 then return 'Other-Realm', 1, 1, 1 end return 'Me-Realm', 9, 50, 4 end""")
    lua.execute("enter() gain(1, 6) TEST.fire('PVP_MATCH_COMPLETE', 1, 600) gain(55, 49) rank(25) leave()")
    check(lua.eval("R2FCharDB.honor.log[1].kb") == 9 and lua.eval("R2FCharDB.honor.log[1].deaths") == 4,
          "honor: the old scoreboard rows work with the realm on the name")
    lua.execute("GetNumBattlefieldScores, GetBattlefieldScore, UnitGUID, UnitName = nil, nil, nil, nil")

    # A match left early is listed, but not averaged.
    lua.execute("R2FCharDB.honor.changes = {}")
    n0 = lua.eval("#R2FCharDB.honor.log")
    lua.execute("enter() gain(40, 6) leave()")
    check(lua.eval("#R2FCharDB.honor.log") == n0 and lua.eval("R2FCharDB.honor.changes[1].kind") == "left"
          and lua.eval("R2FCharDB.honor.changes[1].amount") == 40, "honor: a match left early is listed, not averaged")

    # A quest turned in inside a battleground is the quest's, not the match's; a kill still is the match's.
    lua.execute("enter() TEST.fire('QUEST_TURNED_IN', 1234) gain(300, 5) gain(1, 6)")
    check(lua.eval("R2FCharDB.honor.current.otherHonor") == 0 and lua.eval("R2FCharDB.honor.current.killHonor") == 1
          and lua.eval("R2FCharDB.honor.src.questHonor") >= 300, "honor: quest honor inside a match goes to the quest")
    lua.execute("leave()")

    # Turning the tracker off and on does not book what happened in between.
    before = lua.eval("R2FCharDB.honor.week.rp")
    lua.execute("R2F.Gameplay.SetOn('pvpcount', false) EARNED = EARNED + 500 R2F.Gameplay.SetOn('pvpcount', true)")
    check(lua.eval("R2FCharDB.honor.week.rp") == before, "honor: rank points earned while it was off are not booked")

    # The estimate to rank 14 uses matches that paid rank points, three at least.
    lua.execute("R2FCharDB.honor.log = { { rp = 0 }, { rp = 25 }, { rp = 25 } }")
    check(lua.eval("R2F.Honor.Summary().perMatchRp") is None, "honor: two paying matches are not enough for an estimate")
    lua.execute("R2FCharDB.honor.log = { { rp = 0 }, { rp = 25 }, { rp = 25 }, { rp = 100 } }")
    check(lua.eval("R2F.Honor.Summary().perMatchRp") == 50, "honor: the estimate averages the matches that paid")
    check(lua.eval("R2F.Honor.Summary().opensWeek") == 9, "honor: the week the cap reaches rank 14")

    # A finished weekly can lift you over a rank: rank 4 at 4,995 points plus 750 reaches rank 5, 495 into the next.
    lua.execute("RS = { weekly = { done = true, rp = 750 }, points = 4995, rank = 4 }")
    check(lua.eval("select('#', R2F.Honor.Rankup(RS))") == 3 and lua.eval("(R2F.Honor.Rankup(RS))") == 5
          and lua.eval("(select(2, R2F.Honor.Rankup(RS)))") == 495 and lua.eval("(select(3, R2F.Honor.Rankup(RS)))") == 1500,
          "honor: the weekly turn-in that ranks you up says how far into the next rank it leaves you")
    lua.execute("RS.weekly.rp = 100")
    check(lua.eval("R2F.Honor.Rankup(RS)") is None, "honor: no rank-up line when the weekly stays inside the rank")

    # Passing a rank: the game first reports the new rank with the old points, so the total reads too high for a moment.
    w0 = lua.eval("R2FCharDB.honor.week.rp")
    lua.execute("EARNED = EARNED + 600 TEST.fire('UPDATE_FACTION') EARNED = EARNED - 600 + 750 TEST.runShortTimers()")
    check(lua.eval("R2FCharDB.honor.week.rp") == w0 + 750, "honor: a rank passed books the settled total, not the moment between")


def test_gameplay():
    """ADDON_PLAN 17 step 1: Gameplay tab with repair, sell grey, block duels, error filter, XP bar text."""
    lua, T = gameplay_runtime()
    G = "R2FDB.gameplay."
    # --- Defaults and the tab ---------------------------------------------------------------------
    check(all(lua.eval(G + k) is False for k in ("repair", "sellgray", "duels", "errorfilter", "xpbar")),
          "17 every gameplay feature ships OFF")
    lua.execute('SlashCmdList.R2F("gameplay")')
    check(lua.eval("R2F.MainWindow.CurrentTab()") == "gameplay" and lua.eval("R2F.MainWindow.Title()") == "Road to Forever: Tweaks",
          "17 /r2f gameplay opens the Gameplay tab")
    find_frames(lua, "f.__kind == 'CheckButton' and f.r2fLabel", "GB")
    labels = {lua.eval("GB[%d].r2fLabel.__text" % i): i for i in range(1, lua.eval("#GB") + 1)}
    wanted = [lua.eval("R2F.L.%s" % k) for k in ("GP_REPAIR", "GP_SELLGRAY", "GP_DUELS", "GP_ERRORFILTER", "GP_XPBAR")]
    check(all(w in labels for w in wanted), "17 the tab has one box per feature")
    pages = [lua.eval("R2F.GameplayTab.PAGES[%d].key" % i) for i in range(1, 9)]
    check(pages == ["quests", "vendors", "screen", "bags", "alerts", "arrow", "icons", "bars"], "17.1 the tab has eight pages: %s" % pages)
    # Phase 3: alert text size/outline, reset page, changed dot.
    lua.execute("R2F.GameplayTab.ShowPage('alerts') R2F.GameplayTab.ResetPage()")
    check(lua.eval("R2F.GameplayTab.PAGES[5].key") == "alerts" and lua.eval("R2FDB.fct.textScale") == 1 and lua.eval("R2FDB.fct.outline") == "none",
          "alerts page defaults: size 100%, no outline")
    lua.execute("R2F.Gameplay.SetOn('reactalert', true) R2FDB.fct.textScale = 1.5 R2FDB.fct.outline = 'thick' R2F.Gameplay.ApplyAlertStyle() R2F.GameplayTab.Refresh()")
    check(lua.eval("R2FDB.fct.textScale") == 1.5, "alert text scale stored")
    lua.execute("R2F.GameplayTab.ResetPage()")
    check(lua.eval("R2F.Gameplay.IsOn('reactalert')") is False and lua.eval("R2FDB.fct.textScale") == 1 and lua.eval("R2FDB.fct.outline") == "none",
          "Reset page turns the page's boxes off and restores the alert text style")
    lua.execute("R2FDB.fct.textScale = 9 R2FDB.fct.outline = 'bogus' R2F.Library.Init()")
    check(lua.eval("R2FDB.fct.textScale") == 1 and lua.eval("R2FDB.fct.outline") == "thick", "bad alert style values are reset")
    # Group buffs (phase 7): a grid, one column per class with a buff, the buffs as icon toggles.
    lua.execute("R2F.GameplayTab.ShowPage('icons')")
    find_frames(lua, "f.__kind == 'Button' and f.buffKey == 'spirit'", "PRS")
    check(lua.eval("#PRS") == 1 and lua.eval("PRS[1]:IsVisible()") is False, "group buffs: the grid is folded while the reminder is off")
    lua.execute("R2FDB.buffs.shown = true R2F.RemindersTab.OpenGroups().buffs = true R2F.GameplayTab.Refresh()")
    check(lua.eval("PRS[1]:IsVisible()") is True, "group buffs: unfolding the reminder shows Divine Spirit as an icon toggle")
    lua.execute("local was = R2FDB.buffs.spirit PRS[1]:Click() TEST.was = was")
    check(lua.eval("R2FDB.buffs.spirit") == (not lua.eval("TEST.was")), "group buffs: clicking the icon toggles the buff")
    lua.execute("R2FDB.buffs.shown = false R2F.RemindersTab.OpenGroups().buffs = nil R2F.GameplayTab.Refresh()")
    lua.execute("R2F.GameplayTab.ShowPage('quests')")
    check(all(font_text(lua, "^$") is None or True for _ in [0]) and
          lua.eval("(function() local n = 0 for _, f in ipairs(TEST.allFrames) do if f.__kind == 'Button' and f.pageKey and f.r2fText and (f.r2fText == R2F.L.GP_PAGE_QUESTS or f.r2fText == R2F.L.GP_PAGE_VENDORS or f.r2fText == R2F.L.GP_PAGE_SCREEN or f.r2fText == R2F.L.GP_PAGE_ALERTS) then n = n + 1 end end return n end)()") == 4,
          "17.1 the rail lists the categories")
    check(lua.eval("R2F.GameplayTab.CurrentPage()") == "quests", "17.1 the first page is Quests")
    boxvis = lambda lbl: lua.eval("(function() for _, f in ipairs(TEST.allFrames) do if f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.%s then return f:IsVisible() end end end)()" % lbl)
    check(boxvis("GP_QACCEPT") is True and boxvis("GP_REPAIR") is False, "17.1 only the page you are on shows its boxes")
    pagebtn = lambda lbl: "(function() for _, f in ipairs(TEST.allFrames) do if f.__kind == 'Button' and f.pageKey and f.r2fText == R2F.L.%s then return f end end end)()" % lbl
    check(lua.eval("%s:IsEnabled()" % pagebtn("GP_PAGE_QUESTS")) is True and lua.eval("%s.mark.__shown" % pagebtn("GP_PAGE_QUESTS")) is True
          and lua.eval("%s.mark.__shown" % pagebtn("GP_PAGE_VENDORS")) is False,
          "17.1 the active page button stays enabled (not greyed) and carries the gold bar; the others don't")
    lua.execute("R2F.GameplayTab.ShowPage('vendors')")
    check(lua.eval("%s:IsEnabled()" % pagebtn("GP_PAGE_VENDORS")) is True and lua.eval("%s.mark.__shown" % pagebtn("GP_PAGE_VENDORS")) is True
          and lua.eval("%s.mark.__shown" % pagebtn("GP_PAGE_QUESTS")) is False, "17.1 the gold bar follows the page")
    lua.execute("UnitName = function() return 'Thorin' end UnitFullName = function() return 'Thorin', 'Realm' end GetRealmName = function() return 'Realm' end TEST.chat = {} R2F.Gameplay.PrintWho()")
    check(lua.eval("#TEST.chat") >= 1, "17.1 /r2f who prints the ways the client names the character, without error")
    check(boxvis("GP_QACCEPT") is False and boxvis("GP_REPAIR") is True and lua.eval("R2FDB.settings.gameplayPage") == "vendors", "17.1 switching pages swaps the boxes and is remembered")
    lua.execute("R2FDB.stance.shown = true R2F.RemindersTab.OpenGroups().stance = true R2F.GameplayTab.ShowPage('icons')")
    check(lua.eval("R2FStanceScale ~= nil and R2FStanceScale:IsVisible()") is True, "17 the Warrior's stance options are on the Reminders page")
    lua.execute("R2F.GameplayTab.ShowPage('quests')")
    check(lua.eval("R2FStanceScale:IsVisible()") is False, "17.1 ... and not on the other pages")
    lua.execute("R2F.GameplayTab.ShowPage('nope')")
    check(lua.eval("R2F.GameplayTab.CurrentPage()") == "quests", "17.1 an unknown page falls back to Quests")
    box = lambda key: "GB[%d]" % labels[lua.eval("R2F.L.%s" % key)]
    # --- Repair ---------------------------------------------------------------------------------------
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#REPAIRS") == 0, "17 repair off: nothing happens at a vendor")
    lua.execute(box("GP_REPAIR") + ":Click()")
    check(lua.eval(G + "repair") is True, "17 ticking the box turns the feature on")
    T.chat = lua.table()
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#REPAIRS") == 1 and lua.eval("REPAIRS[1]") == "own gold", "17 repair on: repairs with your own gold (no guild bank)")
    check("repaired your gear for 12s 50c." in chat_all(lua), "17 repair says the cost: %r" % chat_all(lua))
    lua.execute("MONEY = 100 REPAIRS = {}")
    T.chat = lua.table()
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#REPAIRS") == 0 and "more than you have" in chat_all(lua), "17 can't afford it: nothing repaired, says so")
    lua.execute("MONEY = 100000 REPAIR_COST = 0")
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#REPAIRS") == 0, "17 nothing to repair: nothing done")
    lua.execute("REPAIR_COST = 1250 CAN_REPAIR = false")
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#REPAIRS") == 0, "17 a vendor that can't repair: nothing done")
    lua.execute("CAN_REPAIR = true")
    # --- Sell grey items --------------------------------------------------------------------------------------
    lua.execute("SOLD = {}")
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#SOLD") == 0, "17 sell grey off: nothing is sold")
    lua.execute(box("GP_SELLGRAY") + ":Click()")
    T.chat = lua.table()
    lua.execute("REPAIRS = {}")
    T.fire("MERCHANT_SHOW")
    T.runTimers()   # it sells a few at a time and checks again
    sold = lua_table_to_list(lua.eval("SOLD"))
    check(sold == ["0:1", "1:1"], "17 sell grey: only grey items with a vendor price are sold (not white, not 'no value', not 0c): %s" % sold)
    check("sold 2 grey items for 1g" not in chat_all(lua) and "sold 2 grey items for 1s 75c." in chat_all(lua), "17 sell grey says count and total (3 x 25c + 100c = 1s 75c): %r" % chat_all(lua))
    check(lua.eval("#REPAIRS") == 1, "17 both features run on the same vendor visit")
    lua.execute("SOLD = {}")
    T.fire("MERCHANT_CLOSED")
    lua.execute("BAGS[0][1].quality = 0 BAGS[0][1].sold = nil BAGS[1][1].sold = nil")
    T.fire("MERCHANT_SHOW")
    T.runTimers()
    check(lua.eval("#SOLD") == 2, "17 a second vendor visit sells again (state comes from the events)")
    # --- Block duels -------------------------------------------------------------------------------------------
    T.fire("DUEL_REQUESTED", "Bob")
    check(lua.eval("DUELS_CANCELED") == 0, "17 block duels off: the request is left alone")
    lua.execute(box("GP_DUELS") + ":Click()")
    T.chat = lua.table()
    T.fire("DUEL_REQUESTED", "Bob")
    check(lua.eval("DUELS_CANCELED") == 1 and lua.eval("POPUPS[1]") == "DUEL_REQUESTED" and "declined a duel from Bob." in chat_all(lua),
          "17 block duels on: declined, popup closed, says who")
    # --- Error filter ---------------------------------------------------------------------------------------------
    T.fire("UI_ERROR_MESSAGE", 51, "Not enough rage")
    check(lua_table_to_list(lua.eval("SHOWN")) == ["Not enough rage"], "17 error filter off: the message shows")
    lua.execute("SHOWN = {}" + " " + box("GP_ERRORFILTER") + ":Click()")
    for m in ("Not enough rage", "Ability is not ready yet", "You are being attacked"):
        T.fire("UI_ERROR_MESSAGE", 51, m)
    check(lua_table_to_list(lua.eval("SHOWN")) == ["You are being attacked"], "17 error filter on: the spam is hidden, other messages pass once: %s" % lua_table_to_list(lua.eval("SHOWN")))
    check(lua.eval("rawequal(UIErrorsFrame.AddMessage, ERRORS_ADDMESSAGE)") is True, "17 error filter never replaces Blizzard's AddMessage")
    check(lua.eval("UIErrorsFrame.__events.UI_ERROR_MESSAGE") is None, "17 error filter on: Blizzard's frame has handed the event to ours")
    lua.execute("SHOWN = {}" + " " + box("GP_ERRORFILTER") + ":Click()")
    T.fire("UI_ERROR_MESSAGE", 51, "Not enough rage")
    check(lua_table_to_list(lua.eval("SHOWN")) == ["Not enough rage"], "17 error filter off again: Blizzard's frame shows it again, once")
    # --- XP bar text ---------------------------------------------------------------------------------------------------
    lua2, T2 = gameplay_runtime()
    lua2.execute("TEST.cvars.xpBarText = '0'")
    lua2.execute("R2F.Gameplay.SetOn('xpbar', true)")
    check(lua2.eval("TEST.cvars.xpBarText") == "1" and lua2.eval("R2FDB.gameplayXpWas") == "0", "17 XP bar text on: the game's setting is set, the old value remembered")
    lua2.execute("R2F.Gameplay.SetOn('xpbar', false)")
    check(lua2.eval("TEST.cvars.xpBarText") == "0" and lua2.eval("R2FDB.gameplayXpWas") is None, "17 off: the player's old value is put back")
    lua2.execute("TEST.cvars.xpBarText = '1' R2F.Gameplay.SetOn('xpbar', true) R2F.Gameplay.SetOn('xpbar', false)")
    check(lua2.eval("TEST.cvars.xpBarText") == "1", "17 a player who already had it on keeps it on after unticking")
    T2.combat = True
    check(lua2.eval("R2F.Gameplay.SetOn('xpbar', true)") is False and lua2.eval("R2FDB.gameplay.xpbar") is False,
          "17 XP bar text can't be changed in combat (a game setting)")
    T2.combat = False

    # --- Persistence across login: on-state is applied again -----------------------------------------------------------------
    lua3, T3 = gameplay_runtime(preset="{ gameplay = { errorfilter = true, xpbar = true, repair = true }, gameplayXpWas = '0' }")
    T3.fire("UI_ERROR_MESSAGE", 51, "Not enough rage")
    check(lua_table_to_list(lua3.eval("SHOWN")) == [], "17 relog: the error filter is active again without opening the tab")
    check(lua3.eval("TEST.cvars.xpBarText") == "1", "17 relog: the XP bar setting is applied again")
    check(lua3.eval("R2FDB.gameplay.sellgray") is False, "17 relog: missing flags are filled in as off")
    lua4, T4 = gameplay_runtime(preset="{ gameplay = { repair = 'yes', duels = 5 } }")
    check(lua4.eval("R2FDB.gameplay.repair") is False and lua4.eval("R2FDB.gameplay.duels") is False, "17 invalid saved values are repaired to off")

    # --- Features the client can't do ----------------------------------------------------------------------------------------------
    lua5, T5 = gameplay_runtime(api=False)
    lua5.execute("R2F.MainWindow.Show('gameplay')")
    check(lua5.eval("R2F.Gameplay.SetOn('errorfilter', true)") is False and lua5.eval("R2FDB.gameplay.errorfilter") is False,
          "17 no UIErrorsFrame: the error filter can't be switched on")
    check(lua5.eval("R2F.Gameplay.SetOn('xpbar', true)") is False, "17 no xpBarText setting: XP bar text can't be switched on")
    find_frames(lua5, "f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.GP_XPBAR", "XB")
    check(lua5.eval("XB[1]:IsEnabled()") is False, "17 ... and its box is greyed out")

    # --- One feature failing never stops the others ------------------------------------------------------------------------------------
    lua6, T6 = gameplay_runtime()
    lua6.execute("R2F.Gameplay.SetOn('repair', true) R2F.Gameplay.SetOn('sellgray', true) CanMerchantRepair = function() error('boom') end")
    T6.chat = lua6.table()
    T6.fire("MERCHANT_SHOW")
    check(lua6.eval("#SOLD") == 2 and "gameplay feature repair hit an error" in chat_all(lua6), "17 a failing feature is reported and the others still run")
    T6.chat = lua6.table()
    T6.fire("MERCHANT_SHOW")
    check("hit an error" not in chat_all(lua6), "17 the error is reported once per session")

    # --- Combat: the tab's boxes stay usable ------------------------------------------------------------------------------------------------
    lua7, T7 = gameplay_runtime()
    lua7.execute("R2F.MainWindow.Show('gameplay')")
    T7.combat = True
    T7.fire("PLAYER_REGEN_DISABLED")
    find_frames(lua7, "f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.GP_REPAIR", "RB")
    check(lua7.eval("RB[1]:IsEnabled()") is True, "17 the Automatic boxes stay enabled in combat")
    T7.combat = False

    # --- Money text ------------------------------------------------------------------------------------------------------------------------------
    m = lambda c: lua.eval("R2F.Gameplay.Money(%d)" % c)
    check([m(0), m(5), m(100), m(1250), m(10000), m(123456)] == ["0c", "5c", "1s", "12s 50c", "1g", "12g 34s 56c"], "17 money text")

    # --- Other classes: no reminder column content for a Priest -------------------------------------------------------------------------------------
    lua8, T8 = gameplay_runtime(token="PRIEST")
    lua8.execute("R2F.MainWindow.Show('gameplay')")
    check(font_text(lua8, "^No reminders for your class") is None and lua8.eval("R2FStanceScale == nil and R2FAmmoScale == nil"),
          "17 a Priest has no stance/ammo controls, only the group-buff reminder")
    # --- Missing group buffs (Buffs.lua) ----------------------------------------------------------------------------------------------------
    lua8.execute("""
      GRP = { party1 = 'DRUID', party2 = 'PALADIN', party3 = 'MAGE' }
      AUR = {}
      IsInGroup = function() return GRP ~= false end
      IsInRaid = function() return false end
      UnitExists = function(u) return u == 'player' or (GRP and GRP[u] ~= nil) end
      local oldClass = UnitClass
      UnitClass = function(u) if u == 'player' then return 'Priest', 'PRIEST' end return GRP[u], GRP[u] end
      UnitIsDeadOrGhost = function() return false end
      C_UnitAuras = { GetUnitAuras = function() local t = {} for _, n in ipairs(AUR) do t[#t+1] = { name = n } end return t end }
      R2F.Buffs.Update()
    """)
    names = lambda: [lua8.eval("R2F.Buffs.Missing()[%d].key" % i) for i in range(1, lua8.eval("#R2F.Buffs.Missing()") + 1)]
    check(names() == ["fortitude", "motw", "intellect", "blessing"],
          "17.5 a Priest, Druid, Paladin and Mage group: Fortitude, Mark of the Wild, Intellect, a Blessing (Thorns is off by default) are all missing: %r" % names())
    check(lua8.eval("R2FGroupBuffFrame:IsShown()") is True, "17.5 the reminder shows")
    lua8.execute("AUR = { 'Power Word: Fortitude', 'Gift of the Wild', 'Greater Blessing of Kings' } R2F.Buffs.Update()")
    check(names() == ["intellect"], "17.5 Fortitude, Gift of the Wild (counts as Mark) and a Greater Blessing are recognised: %r" % names())
    lua8.execute("R2FDB.buffs.thorns = false R2F.Buffs.Update()")
    check(names() == ["intellect"], "17.5 a buff you switched off is not asked for")
    lua8.execute("AUR = { 'Power Word: Fortitude', 'Gift of the Wild', 'Blessing of Might', 'Arcane Intellect' } R2F.Buffs.Update()")
    check(names() == [] and lua8.eval("R2FGroupBuffFrame:IsShown()") is False, "17.5 nothing missing: the reminder is gone")
    lua8.execute("GRP = { party1 = 'ROGUE' } AUR = {} R2FDB.buffs.thorns = true R2F.Buffs.Update()")
    check(names() == ["fortitude"], "17.5 only buffs of classes in the group count (you are the Priest: Fortitude): %r" % names())
    lua8.execute("GRP = false R2F.Buffs.Update()")
    check(names() == [] and lua8.eval("R2FGroupBuffFrame:IsShown()") is False, "17.5 alone and locked: no reminder")
    lua8.execute("R2FDB.buffs.lock = false R2F.Buffs.Update()")
    check(lua8.eval("R2FGroupBuffFrame:IsShown()") is True, "17.5 alone and unlocked: a sample icon to drag into place")
    lua8.execute("GRP = { party1 = 'DRUID' } AUR = { 'Power Word: Fortitude', 'Mark of the Wild', 'Thorns' } R2F.Buffs.Update()")
    check(lua8.eval("R2FGroupBuffFrame:IsShown()") is True and lua8.eval("R2FGroupBuffFrame.icon.__desat") is True,
          "17.5 in a group with nothing missing, unlocked: still shown (dimmed) so it can be moved")
    lua8.execute("R2FDB.buffs.lock = true GRP = { party1 = 'DRUID' } issecretvalue = function(v) return v == 'SECRET' end AUR = { 'SECRET' } R2F.Buffs.Update()")
    check(names() == [], "17.5 hidden (secret) auras: it says nothing instead of guessing")



GAMEPLAY2_LUA = """
  GetRealmName = function() return 'Realm' end
  GetNormalizedRealmName = function() return 'RealmNorm' end
  UnitName = function(unit) return 'Thorin' end
  UnitFactionGroup = function() return 'Alliance' end
  UnitLevel = function() return TEST.level or 18 end
  RAID_CLASS_COLORS = { WARRIOR = { r = 0.78, g = 0.61, b = 0.43 }, HUNTER = { r = 0.67, g = 0.83, b = 0.45 } }
  SendMailFrame = CreateFrame('Frame', 'SendMailFrame', UIParent)
  SendMailNameEditBox = CreateFrame('EditBox', 'SendMailNameEditBox', SendMailFrame)
  MainMenuBarBackpackButton = CreateFrame('Button', 'MainMenuBarBackpackButton', UIParent)
  FREE = { [0] = 4, [1] = 6, [2] = 2, [3] = 0, [4] = 9 }
  BAGTYPE = { [0] = 0, [1] = 0, [2] = 0, [3] = 0, [4] = 1 }   -- bag 4 is a quiver: not counted
  C_Container = C_Container or {}
  C_Container.GetContainerNumFreeSlots = function(bag) return FREE[bag] or 0, BAGTYPE[bag] or 0 end
  LOOTED, LOOT_ITEMS = {}, 3
  GetNumLootItems = function() return LOOT_ITEMS end
  LootSlot = function(i) table.insert(LOOTED, i) end
  AUTOLOOT = true
  GetCVarBool = function(name) return name == 'autoLootDefault' and AUTOLOOT end
  TOGGLE_HELD = false
  IsModifiedClick = function(which) return which == 'AUTOLOOTTOGGLE' and TOGGLE_HELD end
  MENU = nil
  R2F.UI.ContextMenu = function(items) MENU = items end
"""


def gameplay2_runtime(preset=None, backpack=True):
    lua = new_runtime()
    lua.execute("TEST.reset()")
    lua.execute(GAMEPLAY2_LUA)
    if not backpack:
        lua.execute("MainMenuBarBackpackButton = nil")
    if preset:
        lua.execute("R2FDB = %s" % preset)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def test_gameplay_extras():
    """ADDON_PLAN 17 step 2: own characters in mail, free bag slots, fast loot."""
    # --- Characters are remembered ---------------------------------------------------------------------
    lua, T = gameplay2_runtime(preset="{ chars = { Realm = { Alice = { class = 'HUNTER', level = 30, faction = 'Alliance' }, "
                               "Bob = { class = 'MAGE', level = 5, faction = 'Horde' } }, Other = { Carl = { class = 'WARRIOR', level = 9, faction = 'Alliance' } } } }")
    check(lua.eval("R2FDB.chars.Realm.Thorin.class") == "WARRIOR" and lua.eval("R2FDB.chars.Realm.Thorin.level") == 18
          and lua.eval("R2FDB.chars.Realm.Thorin.faction") == "Alliance", "17.2 this character is remembered at login")
    others = [lua.eval("R2F.Gameplay.OtherCharacters()[%d].name" % i) for i in range(1, lua.eval("#R2F.Gameplay.OtherCharacters()") + 1)]
    check(others == ["Alice"], "17.2 other characters: same realm and faction only, not yourself: %s" % others)
    lua.execute("TEST.level = 19")
    T.fire("PLAYER_LEVEL_UP")
    check(lua.eval("R2FDB.chars.Realm.Thorin.level") == 19, "17.2 the level is updated on level-up")
    # --- Mail ----------------------------------------------------------------------------------------------
    T.fire("MAIL_SHOW")
    check(lua.eval("R2FMailAltsButton == nil"), "17.2 mail off: no button")
    lua.execute("R2F.Gameplay.SetOn('mailalts', true)")
    T.fire("MAIL_SHOW")
    check(lua.eval("R2FMailAltsButton ~= nil and R2FMailAltsButton:IsShown()"), "17.2 mail on: a button after the recipient field")
    lua.execute("R2FMailAltsButton:Click()")
    items = lua.eval("MENU")
    check(lua.eval("#MENU") == 4 and lua.eval("MENU[1].kind") == "title", "17.2 the menu: a title, one character, a divider and the foot note")
    txt = lua.eval("MENU[2].text")
    check("Alice" in txt and "30" in txt and "|cffabd473" in txt, "17.2 the entry shows name, level and the class colour: %r" % txt)
    lua.execute("MENU[2].func()")
    check(lua.eval("SendMailNameEditBox:GetText()") == "Alice-RealmNorm", "17.2 clicking a character fills in the FULL name, Name-Realm (a bare name does not arrive on this client)")
    lua.execute("UnitName = function() return 'Zed' end GetUnitName = function() return 'Zed Stormborn' end R2F.Gameplay.RememberCharacter() UnitName = function() return 'Me' end")
    check(lua.eval("R2FDB.chars[GetRealmName()]['Zed Stormborn'].full") == "Zed Stormborn", "17.2 the character's full in-game name is remembered for mail (and is the key)")
    # Two characters sharing a first name (Venom Oathbreaker / Venom Madstorm) don't overwrite each other.
    lua.execute("UnitName = function() return 'Zed' end GetUnitName = function() return 'Zed Other' end R2F.Gameplay.RememberCharacter()")
    check(lua.eval("R2FDB.chars[GetRealmName()]['Zed Stormborn'] ~= nil and R2FDB.chars[GetRealmName()]['Zed Other'] ~= nil"),
          "17.2 same first name, different full names: both kept")
    lua.execute("GetUnitName = function() return 'Zed Stormborn' end")
    check(any(lua.eval("R2F.Gameplay.OtherCharacters()[%d].full" % i) == "Zed Other" for i in range(1, lua.eval("#R2F.Gameplay.OtherCharacters()") + 1)),
          "17.2 the same-first-name twin shows in the mail list")
    lua.execute("R2FDB.chars[GetRealmName()]['Zed Other'] = nil UnitName = function() return 'Me' end GetUnitName = function() return 'Me Full' end")
    check(any(lua.eval("R2F.Gameplay.OtherCharacters()[%d].full" % i) == "Zed Stormborn" for i in range(1, lua.eval("#R2F.Gameplay.OtherCharacters()") + 1)),
          "17.2 the mail list uses the full in-game name (Zed Stormborn), not Name-Realm")
    lua.execute("GetUnitName = nil UnitName = function() return 'Me' end")
    lua.execute("GetNormalizedRealmName = nil R2F.Gameplay.OtherCharacters()")
    check(lua.eval("R2F.Gameplay.OtherCharacters()[1].full") == "Alice-Realm", "17.2 without a normalised realm name the realm name is used")
    lua.execute("GetRealmName = function() return 'Mad Fury' end")
    check(lua.eval("R2F.Gameplay.OtherCharacters()") is not None, "17.2 realm names with spaces do not break the list")
    lua.execute("GetRealmName = function() return 'Realm' end R2FMailAltsButton:Click()")
    before = lua.eval("#R2F.Gameplay.OtherCharacters()")
    lua.execute("MENU[2].onRemove()")
    check(lua.eval("#R2F.Gameplay.OtherCharacters()") == before - 1 and lua.eval("R2F.Gameplay.HiddenFromMail()") == 1,
          "17.2 the X takes a character off the mail list")
    check(lua.eval("(function() for _, i in ipairs(MENU) do if i.text == 'Show removed (1)' then RESTORE = i return true end end return false end)()"),
          "17.2 the menu offers to show removed characters")
    lua.execute("RESTORE.func()")
    check(lua.eval("#R2F.Gameplay.OtherCharacters()") == before and lua.eval("R2F.Gameplay.HiddenFromMail()") == 0,
          "17.2 Show removed brings them all back")
    lua.execute("GetRealmName = function() return 'Mad Fury' end R2FDB.chars.Realm.Alice = nil R2FMailAltsButton:Click()")
    check(lua.eval("#MENU") == 4 and "No other characters" in lua.eval("MENU[2].text"), "17.2 no other characters: the menu says so")
    lua.execute("R2F.Gameplay.SetOn('mailalts', false)")
    check(lua.eval("R2FMailAltsButton:IsShown()") is False, "17.2 mail off again: the button goes")
    # --- Bag slots --------------------------------------------------------------------------------------------------
    lua.execute("R2F.Gameplay.SetOn('bagslots', true)")
    check(font_text(lua, "^12$") == "12", "17.2 free slots: general bags only (4 + 6 + 2 + 0 = 12, the quiver isn't counted)")
    lua.execute("FREE[0], FREE[1], FREE[2] = 1, 1, 1")
    T.fire("BAG_UPDATE_DELAYED")
    check(font_text(lua, "^3$") == "3", "17.2 BAG_UPDATE_DELAYED refreshes the number")
    lua.execute("""for _, f in ipairs(TEST.allFrames) do if f.__kind == 'FontString' and f.__text == '3' then BS = f end end""")
    check(lua.eval("BS.__color[1]") == 1 and lua.eval("BS.__color[2]") < 0.5, "17.2 3 or fewer free slots: red")
    lua.execute("R2F.Gameplay.SetOn('bagslots', false)")
    check(lua.eval("BS.__shown") is False, "17.2 off: the number is hidden")
    lua3, T3 = gameplay2_runtime(backpack=False)
    check(lua3.eval("R2F.Gameplay.SetOn('bagslots', true)") is False and lua3.eval("R2FDB.gameplay.bagslots") is False,
          "17.2 no backpack button on this client: can't be switched on")
    # --- Keep 5 Ankhs -----------------------------------------------------------------------------------------------
    lua.execute("""BOUGHT = {} ANKHS = 2 MONEY = 100000
      R2F.playerClass = 'SHAMAN' IsPlayerSpell = function(id) return id == 20608 end
      C_Item = C_Item or {} C_Item.GetItemCount = function() return ANKHS end
      GetMoney = function() return MONEY end
      GetMerchantNumItems = function() return 2 end
      GetMerchantItemID = function(i) return i == 2 and 17030 or 1 end
      C_MerchantFrame = { GetItemInfo = function() return { price = 2000, stackCount = 1, numAvailable = -1 } end }
      BuyMerchantItem = function(i, n) BOUGHT[#BOUGHT + 1] = i .. ':' .. n end""")
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#BOUGHT") == 0, "ankhs: nothing bought while the switch is off")
    lua.execute("R2F.Gameplay.SetOn('ankhs', true)")
    T.fire("MERCHANT_SHOW")
    check(lua.eval("table.concat(BOUGHT, ',')") == "2:3", "ankhs: tops 2 up to 5 from the vendor's Ankh row")
    lua.execute("BOUGHT = {} ANKHS = 5")
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#BOUGHT") == 0, "ankhs: already 5, nothing bought")
    lua.execute("ANKHS = 0 MONEY = 4500")
    T.fire("MERCHANT_SHOW")
    check(lua.eval("table.concat(BOUGHT, ',')") == "2:2", "ankhs: only as many as the gold covers")
    lua.execute("BOUGHT = {} IsPlayerSpell = function() return false end")
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#BOUGHT") == 0, "ankhs: no Reincarnation, nothing bought")
    lua.execute("R2F.Gameplay.SetOn('ankhs', false)")
    # --- Hide the bag bar -------------------------------------------------------------------------------------------
    lua.execute("""BAR = CreateFrame('Frame', 'BagsBar') BAR:Show()
      HOOKS = {}
      hooksecurefunc = function(f, name, fn) local orig = f[name] f[name] = function(...) orig(...) fn(...) end end""")
    # Every switch must have a box on some Tweaks page, or nobody can reach it.
    missing = lua.eval("""(function()
      local listed, out = {}, {}
      for _, pg in ipairs(R2F.GameplayTab.PAGES) do for _, k in ipairs(pg.features) do listed[k] = true end end
      for _, def in ipairs(R2F.Gameplay.FEATURES) do if not listed[def.key] then out[#out + 1] = def.key end end
      return table.concat(out, ",") end)()""")
    check(missing == "arrow3d", "every gameplay switch has a box on a Tweaks page (arrow3d is set by the arrow style buttons): " + missing)
    lua.execute("R2F.Gameplay.SetOn('hidebagbar', true)")
    check(lua.eval("BAR:IsShown()") is False, "hidebagbar: the bag bar is hidden")
    lua.execute("BAR:Show()")
    check(lua.eval("BAR:IsShown()") is False, "hidebagbar: the game showing it again hides it again")
    lua.execute("R2F.Gameplay.SetOn('hidebagbar', false)")
    check(lua.eval("BAR:IsShown()") is True, "hidebagbar: untick brings the bar back")
    lua.execute("BAR:Hide() R2F.Gameplay.SetOn('hidebagbar', true) R2F.Gameplay.SetOn('hidebagbar', false)")
    check(lua.eval("BAR:IsShown()") is False, "hidebagbar: a bar the game had hidden itself stays hidden")
    # --- Sort button -----------------------------------------------------------------------------------------------
    lua.execute("SORTED = 0 C_Container.SortBags = function() SORTED = SORTED + 1 end ContainerFrame1 = CreateFrame('Frame', nil, UIParent) ContainerFrame1.GetID = function() return 0 end ContainerFrame2 = CreateFrame('Frame', nil, UIParent) ContainerFrame2.GetID = function() return 1 end")
    btn = "(function() for _, f in ipairs(TEST.allFrames) do if f.__kind == 'Button' and f.__text == R2F.L.GP_SORT_BUTTON and f.__parent == %s then return f end end end)()"
    check(lua.eval("R2F.Gameplay.SetOn('bagsort', true)") is True, "17.2 sort button switches on")
    check(lua.eval(btn % "ContainerFrame1" + ":IsShown()") is True and lua.eval(btn % "ContainerFrame2" + ":IsShown()") is False,
          "17.2 the Sort button is on the backpack window only")
    lua.execute((btn % "ContainerFrame1") + ":Click()")
    check(lua.eval("SORTED") == 1, "17.2 clicking Sort runs the game's bag clean-up")
    T.combat = True
    lua.execute((btn % "ContainerFrame1") + ":Click()")
    check(lua.eval("SORTED") == 1, "17.2 no sorting in combat")
    T.combat = False
    lua.execute("R2F.Gameplay.SetOn('bagsort', false)")
    check(lua.eval(btn % "ContainerFrame1" + ":IsShown()") is False, "17.2 sort off: the button is gone")
    # --- Fast loot ----------------------------------------------------------------------------------------------------------
    lua.execute("LOOTED = {}")
    T.fire("LOOT_READY", True)
    check(lua.eval("#LOOTED") == 0, "17.2 fast loot off: nothing is looted for you")
    lua.execute("R2F.Gameplay.SetOn('fastloot', true)")
    T.fire("LOOT_READY", True)
    check(lua_table_to_list(lua.eval("LOOTED")) == [3, 2, 1], "17.2 fast loot on: every slot at once, last to first: %s" % lua_table_to_list(lua.eval("LOOTED")))
    lua.execute("LOOTED = {} AUTOLOOT = false")
    T.fire("LOOT_READY")
    check(lua.eval("#LOOTED") == 0, "17.2 the game's auto-loot is off: nothing happens")
    lua.execute("TOGGLE_HELD = true")
    T.fire("LOOT_READY")
    check(lua.eval("#LOOTED") == 3, "17.2 the auto-loot key flips it (held with auto-loot off: loots)")
    lua.execute("LOOTED = {} AUTOLOOT = true")
    T.fire("LOOT_READY")
    check(lua.eval("#LOOTED") == 0, "17.2 the auto-loot key held with auto-loot on: does not loot")
    lua.execute("TOGGLE_HELD = false LOOTED = {}")
    T.fire("LOOT_READY", False)
    check(lua.eval("#LOOTED") == 0, "17.2 LOOT_READY's own auto-loot flag false: nothing")
    # --- Tab ---------------------------------------------------------------------------------------------------------------------
    lua.execute("R2F.MainWindow.Show('gameplay')")
    find_frames(lua, "f.__kind == 'CheckButton' and f.r2fLabel", "GB2")
    labels = [lua.eval("GB2[%d].r2fLabel.__text" % i) for i in range(1, lua.eval("#GB2") + 1)]
    for k in ("GP_MAIL", "GP_BAGSLOTS", "GP_FASTLOOT"):
        check(lua.eval("R2F.L.%s" % k) in labels, "17.2 the Gameplay tab has the %s box" % k)
    check(all(lua.eval("R2FDB.gameplay.%s" % k) is not None for k in ("mailalts", "bagslots", "fastloot")), "17.2 the new switches have saved flags")


GAMEPLAY3_LUA = """
  ACCEPTED, COMPLETED, REWARDS, SEL_AVAIL, SEL_ACTIVE, GREET_AVAIL, GREET_ACTIVE = 0, 0, {}, {}, {}, {}, {}
  AUTOACC, COMPLETABLE, CHOICES = false, true, 0
  MONEY_TO_GET, QUEST_ITEMS = 0, 0
  GetQuestMoneyToGet = function() return MONEY_TO_GET end
  GetNumQuestItems = function() return QUEST_ITEMS end
  AVAIL, ACTIVE = {}, {}
  AcceptQuest = function() ACCEPTED = ACCEPTED + 1 end
  QuestGetAutoAccept = function() return AUTOACC end
  CompleteQuest = function() COMPLETED = COMPLETED + 1 end
  IsQuestCompletable = function() return COMPLETABLE end
  GetNumQuestChoices = function() return CHOICES end
  GetQuestReward = function(i) table.insert(REWARDS, i) end
  C_GossipInfo = {
    GetAvailableQuests = function() return AVAIL end,
    GetActiveQuests = function() return ACTIVE end,
    SelectAvailableQuest = function(id) table.insert(SEL_AVAIL, id) end,
    SelectActiveQuest = function(id) table.insert(SEL_ACTIVE, id) end,
  }
  GetNumAvailableQuests = function() return GREET_N or 0 end
  SelectAvailableQuest = function(i) table.insert(GREET_AVAIL, i) end
  GetNumActiveQuests = function() return 2 end
  GetActiveTitle = function(i) return 'T' .. i, i == 2 end
  SelectActiveQuest = function(i) table.insert(GREET_ACTIVE, i) end
  GetQuestItemLink = function(kind, i) return ({ 'a', 'b', 'c' })[i] end
  PRICES3 = { a = 100, b = 500, c = 0 }
  GetItemInfo = function(link) if PRICES3[link] ~= nil then return link, link, 1, 0, 0, '', '', 1, '', 0, PRICES3[link] end end
  for i = 1, 3 do CreateFrame('Button', 'QuestInfoRewardsFrameQuestInfoItem' .. i, UIParent) end
"""


def gameplay3_runtime(rewards_api=True):
    lua = new_runtime()
    lua.execute("TEST.reset()")
    lua.execute(GAMEPLAY3_LUA)
    if not rewards_api:
        lua.execute("GetNumQuestChoices = nil")
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def test_gameplay_quests():
    """ADDON_PLAN 17 step 3: accept quests, hand in quests (never picks a reward), reward values."""
    lua, T = gameplay3_runtime()
    check(all(lua.eval("R2FDB.gameplay.%s" % k) is False for k in ("questaccept", "questturnin", "rewardvalue")), "17.3 all three ship OFF")
    # --- off: nothing happens ----------------------------------------------------------------------------
    lua.execute("AVAIL = { { questID = 11 } } ACTIVE = { { questID = 6, isComplete = true } } CHOICES = 0")
    for ev in ("QUEST_DETAIL", "GOSSIP_SHOW", "QUEST_PROGRESS", "QUEST_COMPLETE"):
        T.fire(ev)
    check(lua.eval("ACCEPTED + COMPLETED + #REWARDS + #SEL_AVAIL + #SEL_ACTIVE") == 0, "17.3 off: no quest event does anything")
    # --- accept ----------------------------------------------------------------------------------------------
    lua.execute("R2F.Gameplay.SetOn('questaccept', true)")
    T.fire("QUEST_DETAIL")
    check(lua.eval("ACCEPTED") == 1, "17.3 accept on: the quest window is accepted")
    lua.execute("AUTOACC = true")
    T.fire("QUEST_DETAIL")
    check(lua.eval("ACCEPTED") == 1, "17.3 a quest the game accepted by itself is left alone")
    lua.execute("AUTOACC = false TEST.shift = true")
    T.fire("QUEST_DETAIL")
    check(lua.eval("ACCEPTED") == 1, "17.3 Shift pauses accepting")
    lua.execute("TEST.shift = false ACTIVE = {} AVAIL = { { questID = 11 }, { questID = 12 } }")
    T.fire("GOSSIP_SHOW")
    check(lua_table_to_list(lua.eval("SEL_AVAIL")) == [11], "17.3 gossip: the first available quest is picked: %s" % lua_table_to_list(lua.eval("SEL_AVAIL")))
    lua.execute("GREET_N = 2")
    T.fire("QUEST_GREETING")
    check(lua_table_to_list(lua.eval("GREET_AVAIL")) == [1], "17.3 quest greeting: the first quest is picked")
    # --- hand in -----------------------------------------------------------------------------------------------------
    T.fire("QUEST_PROGRESS")
    check(lua.eval("COMPLETED") == 0, "17.3 hand-in off: a finished quest isn't completed")
    lua.execute("R2F.Gameplay.SetOn('questturnin', true) ACTIVE = { { questID = 5, isComplete = false }, { questID = 6, isComplete = true } } AVAIL = { { questID = 12 } } SEL_AVAIL = {}")
    T.fire("GOSSIP_SHOW")
    check(lua_table_to_list(lua.eval("SEL_ACTIVE")) == [6], "17.3 gossip: the finished quest is picked, not the unfinished one")
    check(lua.eval("#SEL_AVAIL") == 0, "17.3 with both on, a finished quest is handed in before a new one is picked")
    lua.execute("ACTIVE = { { questID = 5, isComplete = false } } SEL_ACTIVE = {}")
    T.fire("GOSSIP_SHOW")
    check(lua.eval("#SEL_ACTIVE") == 0 and lua_table_to_list(lua.eval("SEL_AVAIL")) == [12], "17.3 nothing finished here: the new quest is picked instead")
    T.fire("QUEST_GREETING")
    check(lua_table_to_list(lua.eval("GREET_ACTIVE")) == [2], "17.3 quest greeting: the finished quest (the 2nd) is picked")
    T.fire("QUEST_PROGRESS")
    check(lua.eval("COMPLETED") == 1, "17.3 a completable quest is completed")
    lua.execute("COMPLETABLE = false")
    T.fire("QUEST_PROGRESS")
    check(lua.eval("COMPLETED") == 1, "17.3 not completable: nothing")
    # review finding 1: a quest that costs gold is never handed in by itself
    lua.execute("COMPLETABLE = true MONEY_TO_GET = 500")
    T.fire("QUEST_PROGRESS")
    check(lua.eval("COMPLETED") == 1, "review 1: a quest that costs gold is left for you")
    lua.execute("MONEY_TO_GET = 0 QUEST_ITEMS = 2")
    T.fire("QUEST_PROGRESS")
    check(lua.eval("COMPLETED") == 2, "review 1: a quest that takes items is handed in as usual")
    lua.execute("QUEST_ITEMS = 0")
    T.fire("QUEST_PROGRESS")
    check(lua.eval("COMPLETED") == 3, "review 1: a quest with no cost is still handed in")
    lua.execute("SAVED_M, SAVED_I = GetQuestMoneyToGet, GetNumQuestItems GetQuestMoneyToGet, GetNumQuestItems = nil, nil")
    T.fire("QUEST_PROGRESS")
    check(lua.eval("COMPLETED") == 3, "review 1: no way to see the cost: nothing is handed in")
    lua.execute("GetQuestMoneyToGet, GetNumQuestItems = SAVED_M, SAVED_I COMPLETED = 1")
    lua.execute("CHOICES = 0")
    T.fire("QUEST_COMPLETE")
    check(lua_table_to_list(lua.eval("REWARDS")) == [1], "17.3 no reward choice: the quest is turned in")
    lua.execute("REWARDS = {} CHOICES = 1")
    T.fire("QUEST_COMPLETE")
    check(lua_table_to_list(lua.eval("REWARDS")) == [1], "17.3 exactly one reward: nothing to choose between, the quest is turned in")
    lua.execute("REWARDS = {} CHOICES = 2")
    T.fire("QUEST_COMPLETE")
    check(lua.eval("#REWARDS") == 0, "17.3 NEVER picks between rewards: two choices are left for you")
    lua.execute("CHOICES = 3")
    T.fire("QUEST_COMPLETE")
    check(lua.eval("#REWARDS") == 0, "17.3 several choices: left for you")
    lua.execute("SAVED_GNC = GetNumQuestChoices GetNumQuestChoices = nil")
    T.fire("QUEST_COMPLETE")
    check(lua.eval("#REWARDS") == 0, "17.3 no way to count the choices: nothing is turned in")
    lua.execute("GetNumQuestChoices = SAVED_GNC")
    lua.execute("CHOICES = 0 TEST.shift = true")
    T.fire("QUEST_COMPLETE")
    check(lua.eval("#REWARDS") == 0, "17.3 Shift pauses handing in")
    lua.execute("TEST.shift = false")
    # --- classic gossip fallback ----------------------------------------------------------------------------------------------
    lua.execute("""C_GossipInfo = nil
      GetNumGossipAvailableQuests = function() return 1 end
      SelectGossipAvailableQuest = function(i) table.insert(SEL_AVAIL, 'classic' .. i) end
      GetNumGossipActiveQuests = function() return 2 end
      GetGossipActiveQuests = function() return 'A', 1, false, false, false, false, 'B', 1, false, true, false, false end
      SelectGossipActiveQuest = function(i) table.insert(SEL_ACTIVE, 'classic' .. i) end
      SEL_AVAIL, SEL_ACTIVE = {}, {}""")
    T.fire("GOSSIP_SHOW")
    check(lua_table_to_list(lua.eval("SEL_ACTIVE")) == ["classic2"], "17.3 classic gossip functions: the finished quest (2nd) is handed in")
    lua.execute("R2F.Gameplay.SetOn('questturnin', false) SEL_AVAIL = {}")
    T.fire("GOSSIP_SHOW")
    check(lua_table_to_list(lua.eval("SEL_AVAIL")) == ["classic1"], "17.3 classic gossip functions: a quest is accepted")
    # --- reward values ---------------------------------------------------------------------------------------------------------------
    lua2, T2 = gameplay3_runtime()
    lua2.execute("CHOICES = 3")
    T2.fire("QUEST_COMPLETE")
    T2.runTimers()
    check(font_text(lua2, "^1s$") is None, "17.3 reward values off: no numbers")
    lua2.execute("R2F.Gameplay.SetOn('rewardvalue', true)")
    T2.fire("QUEST_COMPLETE")
    T2.runTimers()
    check(font_text(lua2, "^1s$") == "1s" and font_text(lua2, "^5s$") == "5s", "17.3 reward values: 100c = 1s and 500c = 5s on the buttons")
    lua2.execute("""for _, f in ipairs(TEST.allFrames) do if f.__kind == 'FontString' and f.__text == '5s' then BEST = f end if f.__kind == 'FontString' and f.__text == '1s' then OTHER = f end end""")
    check(lua2.eval("BEST.__color[1]") < 0.5 and lua2.eval("BEST.__color[2]") == 1 and lua2.eval("OTHER.__color[1]") == 1 and lua2.eval("OTHER.__color[3]") == 1,
          "17.3 the best vendor price is green, the others white")
    lua2.execute("CHOICES = 1")
    T2.fire("QUEST_COMPLETE")
    T2.runTimers()
    lua2.execute("""for _, f in ipairs(TEST.allFrames) do if f.__kind == 'FontString' and f.__text == '1s' then ONLY = f end end""")
    check(lua2.eval("ONLY.__color[1]") == 1, "17.3 a single choice isn't marked best")
    lua2.execute("R2F.Gameplay.SetOn('rewardvalue', false)")
    check(lua2.eval("BEST.__shown") is False, "17.3 reward values off again: the numbers go")
    lua3, T3 = gameplay3_runtime(rewards_api=False)
    check(lua3.eval("R2F.Gameplay.SetOn('rewardvalue', true)") is False, "17.3 no quest reward API: reward values can't be switched on")
    # --- tab ---------------------------------------------------------------------------------------------------------------------------------------
    lua3.execute("R2F.MainWindow.Show('gameplay')")
    find_frames(lua3, "f.__kind == 'CheckButton' and f.r2fLabel", "GB3")
    labels = [lua3.eval("GB3[%d].r2fLabel.__text" % i) for i in range(1, lua3.eval("#GB3") + 1)]
    for k in ("GP_QACCEPT", "GP_QTURNIN", "GP_QVALUE"):
        check(lua3.eval("R2F.L.%s" % k) in labels, "17.3 the Gameplay tab has the %s box" % k)


COPYCHAT_LUA = """
  NUM_CHAT_WINDOWS = 3
  local function mkchat(i, lines)
    local f = CreateFrame('Frame', 'ChatFrame' .. i, UIParent)
    f.GetNumMessages = function() return #lines end
    f.GetMessageInfo = function(self, n) return lines[n] end
    return f
  end
  CHAT1 = {}
  for n = 1, 250 do CHAT1[n] = 'line ' .. n end
  CHAT1[250] = '|cffff0000Red|r |Hitem:1234:0|h[Sword]|h and |TInterface\\\\Icons\\\\X:16|t done ||'
  mkchat(1, CHAT1)
  mkchat(3, { 'third window' })
"""


def copychat_runtime(chat=True):
    lua = new_runtime()
    lua.execute("TEST.reset()")
    if chat:
        lua.execute(COPYCHAT_LUA)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def test_copychat():
    """ADDON_PLAN 17.2: copy chat text (replaces Prat 3.0 for copying)."""
    lua, T = copychat_runtime()
    # --- plain text -----------------------------------------------------------------------------
    plain = lua.eval("R2F.CopyChat.Plain(CHAT1[250])")
    check(plain == "Red [Sword] and  done |", "17.2 plain text drops colours, links keep their text, textures go: %r" % plain)
    # --- the window ----------------------------------------------------------------------------------
    lua.execute('SlashCmdList.R2F("copychat")')
    check(lua.eval("R2FCopyChat ~= nil and R2FCopyChat:IsShown()") is True, "17.2 /r2f copychat opens the window")
    text = lua.eval("R2FCopyChatScroll.EditBox and R2FCopyChatScroll.EditBox:GetText() or ''")
    lua.execute("""for _, f in ipairs(TEST.allFrames) do if f.__kind == 'EditBox' and f.__parent and f.__parent.__name == 'R2FCopyChatScroll' then CCE = f end end
      if not CCE then for _, f in ipairs(TEST.allFrames) do if f.__kind == 'EditBox' and f.__text and f.__text:find('line 51') then CCE = f end end end""")
    shown = lua.eval("CCE and CCE:GetText() or ''")
    lines = shown.split("\n")
    check(len(lines) == 200, "17.2 the newest 200 of the 250 lines are shown (%d)" % len(lines))
    check(lines[0] == "line 51" and lines[-2] == "line 249", "17.2 oldest first, newest at the bottom: %r ... %r" % (lines[0], lines[-2]))
    check(lines[-1] == "Red [Sword] and  done |", "17.2 plain text is on by default: %r" % lines[-1])
    check(font_text(lua, "^200 lines$") == "200 lines", "17.2 the window says how many lines")
    check("R2FCopyChat" in lua_table_to_list(lua.eval("UISpecialFrames")), "17.2 Esc closes it")
    lua.execute("""for _, f in ipairs(TEST.allFrames) do if f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.CC_PLAIN then PB = f end end
      PB:SetChecked(false) PB:Click()""")
    raw = lua.eval("CCE:GetText()").split("\n")[-1]
    check("|cffff0000Red|r" in raw, "17.2 plain text unticked: the raw line with its colour codes: %r" % raw)
    lua.execute('R2FCopyChat:Hide() SlashCmdList.R2F("copychat 3")')
    check(lua.eval("CCE:GetText()") == "third window", "17.2 /r2f copychat 3 shows chat window 3")
    lua.execute('SlashCmdList.R2F("copychat 9")')
    check(lua.eval("R2FCopyChat:IsShown()") is True, "17.2 an unknown window number falls back to a window that exists")
    # --- the corner buttons ---------------------------------------------------------------------------------
    check(lua.eval("R2FCopyChatButton1 == nil"), "17.2 button off: no corner buttons")
    lua.execute("R2F.Gameplay.SetOn('copychat', true)")
    check(lua.eval("R2FCopyChatButton1 ~= nil and R2FCopyChatButton1:IsShown()") is True and lua.eval("R2FCopyChatButton3 ~= nil"),
          "17.2 button on: one in every chat window's corner")
    lua.execute("R2FCopyChat:Hide() R2FCopyChatButton3:Click()")
    check(lua.eval("R2FCopyChat:IsShown()") is True and lua.eval("CCE:GetText()") == "third window", "17.2 a corner button opens that window's text")
    lua.execute("R2F.Gameplay.SetOn('copychat', false)")
    check(lua.eval("R2FCopyChatButton1:IsShown()") is False, "17.2 off again: the buttons go")
    # --- no readable chat -----------------------------------------------------------------------------------------------
    lua2, T2 = copychat_runtime(chat=False)
    lua2.execute("ChatFrame1 = nil ChatFrame2 = nil ChatFrame3 = nil")
    T2.chat = lua2.table()
    lua2.execute('SlashCmdList.R2F("copychat")')
    check("no chat window whose text can be read" in chat_all(lua2), "17.2 no readable chat window: says so")
    check(lua2.eval("R2F.Gameplay.SetOn('copychat', true)") is False, "17.2 ... and the button feature can't be switched on")


QZONE_LUA = """
  ENTRIES = { { isHeader = true }, { questID = 11 }, { questID = 12 }, { isHeader = true }, { questID = 21 } }
  WATCH = {}
  C_QuestLog = {
    GetNumQuestLogEntries = function() return #ENTRIES end,
    GetInfo = function(i) return ENTRIES[i] end,
    GetQuestWatchType = function(id) if WATCH[id] then return 0 end end,
    AddQuestWatch = function(id) WATCH[id] = true end,
    RemoveQuestWatch = function(id) WATCH[id] = nil end,
  }
  HEAD1 = CreateFrame('Button', nil, UIParent) HEAD1.questLogIndex = 1
  HEAD2 = CreateFrame('Button', nil, UIParent) HEAD2.questLogIndex = 4
  HEAD2.CollapseButton = CreateFrame('Button', nil, HEAD2)
  ACTIVE = { [HEAD1] = true, [HEAD2] = true }
  QuestScrollFrame = { headerFramePool = { EnumerateActive = function() return pairs(ACTIVE) end } }
  QUESTLOG_UPDATES = 0
  function QuestLogQuests_Update() QUESTLOG_UPDATES = QUESTLOG_UPDATES + 1 end
"""


def test_questzone():
    """ADDON_PLAN 17 step 3b: a track-all box on every quest-log zone header."""
    lua = new_runtime()
    lua.execute("TEST.reset()")
    lua.execute(QZONE_LUA)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    box = lambda h: "(function() for _, f in ipairs(TEST.allFrames) do if f.__kind == 'CheckButton' and f.__parent == %s then return f end end end)()" % h
    check(lua.eval("R2FDB.gameplay.questzone") is False, "17.3b ships OFF")
    check(lua.eval(box("HEAD1")) is None, "17.3b off: no boxes on the headers")
    check(lua.eval("R2F.Gameplay.SetOn('questzone', true)") is True, "17.3b switched on")
    check(lua.eval(box("HEAD1")) is not None and lua.eval(box("HEAD2")) is not None, "17.3b a box on every zone header")
    check(lua.eval("%s:GetChecked()" % box("HEAD1")) is False, "17.3b nothing tracked: unticked")
    check(lua.eval("%s.__point[2] == HEAD2.CollapseButton and %s.__point[3] == 'LEFT'" % (box("HEAD2"), box("HEAD2"))) is True,
          "17.3b the box sits to the LEFT of the game's collapse button (not on top of it)")
    check(lua.eval("%s.__point[2] == HEAD1 and %s.__point[4] < -10" % (box("HEAD1"), box("HEAD1"))) is True,
          "17.3b a header without that button: the box keeps clear of the right edge")
    lua.execute("%s:Click()" % box("HEAD1"))
    check(lua.eval("WATCH[11] == true and WATCH[12] == true and WATCH[21] == nil"), "17.3b ticking tracks every quest under that header only")
    check(lua.eval("%s:GetChecked()" % box("HEAD1")) is True, "17.3b the box is ticked")
    lua.execute("%s:Click()" % box("HEAD1"))
    check(lua.eval("WATCH[11] == nil and WATCH[12] == nil"), "17.3b unticking untracks them all")
    lua.execute("WATCH[11] = true")
    lua.execute("QuestLogQuests_Update()")
    check(lua.eval("%s:GetChecked()" % box("HEAD1")) is False, "17.3b only some tracked: unticked (and redrawn after the game redraws its list)")
    lua.execute("%s:Click()" % box("HEAD1"))
    check(lua.eval("WATCH[11] == true and WATCH[12] == true"), "17.3b with only some tracked a click tracks the rest (not untrack)")
    lua.execute("WATCH[21] = true QuestLogQuests_Update()")
    check(lua.eval("%s:GetChecked()" % box("HEAD2")) is True, "17.3b the second header is ticked when its one quest is tracked")
    lua.execute("R2F.Gameplay.SetOn('questzone', false)")
    check(lua.eval(box("HEAD1")).__shown is False if False else lua.eval("%s.__shown" % box("HEAD1")) is False, "17.3b off again: the boxes go")
    lua.execute("ENTRIES = { { isHeader = true } }")
    lua.execute("R2F.Gameplay.SetOn('questzone', true) QuestLogQuests_Update()")
    check(lua.eval("%s:GetChecked()" % box("HEAD1")) is False, "17.3b an empty zone is never ticked")
    lua2 = new_runtime()
    lua2.execute("TEST.reset()")
    lua2.execute(QZONE_LUA + " QuestScrollFrame = nil")
    T2 = lua2.eval("TEST")
    T2.fire("ADDON_LOADED", "RoadToForever")
    T2.fire("PLAYER_LOGIN")
    check(lua2.eval("R2F.Gameplay.SetOn('questzone', true)") is False, "17.3b no quest log frame on this client: can't be switched on")


def test_reactalert():
    """17.3c: our own movable reactive-ability alert (replaces the 0.27.0 combat-text shift that tainted the game)."""
    lua = new_runtime()
    lua.execute("TEST.reset()")
    lua.execute("TEST.cvars.floatingCombatTextReactives_v2 = '1'")
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    shown = lambda: lua.eval("(function() for _, f in ipairs(TEST.allFrames) do if f.__kind == 'FontString' and f.__text and (f.__text:find('^<') or f.__text == 'Ability ready') and f.__shown then return f.__text end end end)()")
    check(all(lua.eval("R2FDB.gameplay.%s" % k) is False for k in ("reactalert", "reactlock", "reactblizz")) and lua.eval("R2FReactAlertAnchor == nil"),
          "17.3c all three ship OFF, no marker")
    T.fire("COMBAT_TEXT_UPDATE", "SPELL_ACTIVE", "Revenge")
    check(shown() is None, "17.3c off: nothing is shown")
    check(lua.eval("R2F.Gameplay.SetOn('reactalert', true)") is True and lua.eval("R2FReactAlertAnchor:IsShown()") is True, "17.3c on: the marker shows")
    T.fire("COMBAT_TEXT_UPDATE", "SPELL_ACTIVE", "Revenge")
    check(shown() == "<Revenge>", "17.3c a reactive ability announcement shows <Revenge> in our own text: %r" % shown())
    T.runTimers()
    check(shown() is None, "17.3c ... and it goes away after a couple of seconds")
    # no bar glow on this client: the name comes from the reactive spell that just became usable
    lua.execute("TEST.t = 0 GetTime = function() return TEST.t end")
    lua.execute("local u = {} TEST.usable = u C_Spell = C_Spell or {} C_Spell.IsSpellUsable = function(n) return u[n] == true end")
    lua.execute("issecretvalue = function() return false end")
    T.fire("SPELL_UPDATE_USABLE")
    lua.execute("TEST.usable.Revenge = true")
    T.fire("SPELL_UPDATE_USABLE")
    T.fire("COMBAT_TEXT_UPDATE", "SPELL_ACTIVE", None)
    check(shown() == "<Revenge>", "17.3c a hidden announcement name is filled in from the spell that just became usable: %r" % shown())
    T.runTimers()
    lua.execute("TEST.t = 10")
    lua.execute("TEST.usable.Revenge = nil")
    T.fire("SPELL_UPDATE_USABLE")
    T.fire("COMBAT_TEXT_UPDATE", "DAMAGE", "Revenge")
    check(shown() is None, "17.3c other combat text messages are ignored")
    lua.execute("issecretvalue = function(v) return v == 'SECRET' end")
    T.fire("COMBAT_TEXT_UPDATE", "SPELL_ACTIVE", "SECRET")
    check(shown() == "Ability ready", "17.3c a secret spell name falls back to 'Ability ready' (no error)")
    T.runTimers()
    # the real name from the glow event (spell id), whichever of the two announcements comes first
    lua.execute("GetTime = function() return TEST.time or 0 end TEST.spellNames[6572] = 'Revenge' TEST.time = 100")
    T.fire("SPELL_ACTIVATION_OVERLAY_GLOW_SHOW", 6572)
    check(shown() is None, "17.3c a glow alone doesn't show the alert")
    T.fire("COMBAT_TEXT_UPDATE", "SPELL_ACTIVE", "SECRET")
    check(shown() == "<Revenge>", "17.3c the glow announced a moment before names the hidden spell: %r" % shown())
    T.runTimers()
    lua.execute("TEST.time = 105")
    T.fire("COMBAT_TEXT_UPDATE", "SPELL_ACTIVE", "SECRET")
    check(shown() == "Ability ready", "17.3c a glow from five seconds ago is not used")
    lua.execute("TEST.time = 105.4")
    T.fire("SPELL_ACTIVATION_OVERLAY_GLOW_SHOW", 6572)
    check(shown() == "<Revenge>", "17.3c a glow that comes just after the announcement upgrades the text to the name: %r" % shown())
    T.runTimers()
    lua.execute("TEST.time = 200")
    T.fire("SPELL_ACTIVATION_OVERLAY_GLOW_SHOW", 6572)
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("reactlog")')
    check("GLOW_SHOW 6572 Revenge" in chat_all(lua) and "SPELL_ACTIVE (name hidden)" in chat_all(lua), "17.3c /r2f reactlog lists what the alert saw: %r" % chat_all(lua))
    # two alerts in a row: the older timer must not hide the newer text
    T.fire("COMBAT_TEXT_UPDATE", "SPELL_ACTIVE", "Revenge")
    T.fire("COMBAT_TEXT_UPDATE", "SPELL_ACTIVE", "Overpower")
    lua.execute("local first = table.remove(TEST.timers, 1) first()")
    check(shown() == "<Overpower>", "17.3c an older timer doesn't hide a newer alert")
    T.runTimers()
    # marker: drag, lock
    lua.execute("R2FReactAlertAnchor.__cx, R2FReactAlertAnchor.__cy = 80, 120 R2FReactAlertAnchor:Fire('OnDragStart') R2FReactAlertAnchor:Fire('OnDragStop')")
    check(lua.eval("R2FDB.fct.x") == 80 and lua.eval("R2FDB.fct.y") == 120, "17.3c dropping the marker saves its place")
    lua.execute("R2F.Gameplay.SetOn('reactlock', true)")
    check(lua.eval("R2FReactAlertAnchor:IsShown()") is False and lua.eval("R2FDB.fct.lock") is True, "17.3c locked: marker hidden, place kept")
    T.fire("COMBAT_TEXT_UPDATE", "SPELL_ACTIVE", "Revenge")
    check(shown() == "<Revenge>", "17.3c a locked alert still shows")
    lua.execute("R2F.Gameplay.SetOn('reactlock', false)")
    check(lua.eval("R2FReactAlertAnchor:IsShown()") is True, "17.3c unlocked: marker back")
    lua.execute("R2F.Gameplay.SetOn('reactalert', false)")
    check(lua.eval("R2FReactAlertAnchor:IsShown()") is False, "17.3c off: marker gone")
    # hide the game's own text
    check(lua.eval("R2F.Gameplay.SetOn('reactblizz', true)") is True and lua.eval("TEST.cvars.floatingCombatTextReactives_v2") == "0"
          and lua.eval("R2FDB.reactWas") == "1", "17.3c hide the game's own reactive text: its setting goes to 0, the old value is remembered")
    lua.execute("R2F.Gameplay.SetOn('reactblizz', false)")
    check(lua.eval("TEST.cvars.floatingCombatTextReactives_v2") == "1" and lua.eval("R2FDB.reactWas") is None, "17.3c untick: the player's value is back")
    T.chat = lua.table()
    lua.execute("R2F.Gameplay.SetOn('reactblizz', true)")
    check("type /reload" in chat_all(lua), "17.3c switching it tells the player a /reload is needed (the game reads the setting when it loads)")
    # A login re-applies the saved choice (onToggle(true) with the game's setting already at 0): no second /reload line.
    T.chat = lua.table()
    lua.eval("R2F.Gameplay.FEATURES")
    lua.execute("for _, d in ipairs(R2F.Gameplay.FEATURES) do if d.key == 'reactblizz' then d.onToggle(true) end end")
    check("type /reload" not in chat_all(lua), "17.3c the setting is already off at login: nothing is said, nothing is written again")
    lua.execute("R2F.Gameplay.SetOn('reactblizz', false)")
    T.combat = True
    check(lua.eval("R2F.Gameplay.SetOn('reactblizz', true)") is False, "17.3c a game setting can't be changed in combat")
    T.combat = False
    lua2 = new_runtime()
    lua2.execute("TEST.reset()")
    T2 = lua2.eval("TEST")
    T2.fire("ADDON_LOADED", "RoadToForever")
    T2.fire("PLAYER_LOGIN")
    check(lua2.eval("R2F.Gameplay.SetOn('reactblizz', true)") is False, "17.3c no such game setting: can't be switched on")
    # THE REGRESSION GUARD: nothing in the addon writes into the game's combat text (0.27.0 tainted it)
    bad = []
    for dirpath, _, names in os.walk(ADDON):
        for nm in names:
            if nm.endswith(".lua"):
                code = "\n".join(l.split("--", 1)[0] for l in open(os.path.join(dirpath, nm), encoding="utf-8"))
                if re.search(r"textLocations\s*(\.\s*\w+\s*=[^=]|=[^=])", code) or re.search(r"CombatText\s*(\.\s*\w+\s*=[^=]|:\s*\w+\s*\()", code):
                    bad.append(nm)
    check(bad == [], "17.3c no file writes into the game's CombatText / textLocations (it taints the game's code): %s" % bad)


def test_gossipshop():
    """ADDON_PLAN 17 step 4: skip the single shop line at an NPC (icon whitelist)."""
    lua = new_runtime()
    lua.execute("TEST.reset()")
    lua.execute("""
      OPTS, AVAIL, ACTIVE, PICKED = {}, {}, {}, {}
      C_GossipInfo = {
        GetOptions = function() return OPTS end,
        GetAvailableQuests = function() return AVAIL end,
        GetActiveQuests = function() return ACTIVE end,
        SelectOption = function(id) table.insert(PICKED, id) end,
      }
      function opt(id, icon, status, name) return { gossipOptionID = id, icon = icon, status = status or 0, name = name or 'x', flags = 0 } end
    """)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    check(lua.eval("R2FDB.gameplay.gossipshop") is False, "17.4 ships OFF")
    lua.execute("OPTS = { opt(7, 132060) }")
    T.fire("GOSSIP_SHOW")
    check(lua.eval("#PICKED") == 0, "17.4 off: nothing is picked")
    lua.execute("R2F.Gameplay.SetOn('gossipshop', true)")
    T.fire("GOSSIP_SHOW")
    check(lua_table_to_list(lua.eval("PICKED")) == [7], "17.4 one vendor line: picked")
    for icon, name in ((132058, "trainer"), (132050, "bank"), (132057, "flights"), (528409, "auctions")):
        lua.execute("PICKED = {} OPTS = { opt(8, %d) }" % icon)
        T.fire("GOSSIP_SHOW")
        check(lua_table_to_list(lua.eval("PICKED")) == [8], "17.4 one %s line: picked" % name)
    lua.execute("PICKED = {} OPTS = { opt(9, 132052) }")
    T.fire("GOSSIP_SHOW")
    check(lua.eval("#PICKED") == 0, "17.4 the innkeeper's 'make this your home' icon is never picked")
    lua.execute("OPTS = { opt(9, 132053) }")
    T.fire("GOSSIP_SHOW")
    check(lua.eval("#PICKED") == 0, "17.4 a plain gossip line (could start an escort or a fight) is never picked")
    lua.execute("OPTS = { opt(7, 132060), opt(8, 132053) }")
    T.fire("GOSSIP_SHOW")
    check(lua.eval("#PICKED") == 0, "17.4 more than one line: left for the player")
    lua.execute("OPTS = { opt(7, 132060, 1) }")
    T.fire("GOSSIP_SHOW")
    check(lua.eval("#PICKED") == 0, "17.4 an unavailable line is not picked")
    lua.execute("OPTS = { opt(7, 132060) } AVAIL = { { questID = 5 } }")
    T.fire("GOSSIP_SHOW")
    check(lua.eval("#PICKED") == 0, "17.4 the NPC offers a quest: nothing is picked")
    lua.execute("AVAIL = {} ACTIVE = { { questID = 6, isComplete = false } }")
    T.fire("GOSSIP_SHOW")
    check(lua.eval("#PICKED") == 0, "17.4 the NPC has a quest of yours: nothing is picked")
    lua.execute("ACTIVE = {} TEST.shift = true")
    T.fire("GOSSIP_SHOW")
    check(lua.eval("#PICKED") == 0, "17.4 Shift pauses it")
    lua.execute("TEST.shift = false")
    T.fire("GOSSIP_SHOW")
    check(lua_table_to_list(lua.eval("PICKED")) == [7], "17.4 back to normal without Shift")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("gossip")')
    txt = chat_all(lua)
    check("gossip options (1):" in txt and "icon 132060 (shop)" in txt and "the addon would pick: x" in txt, "17.4 /r2f gossip lists the options with icon ids: %r" % txt)
    lua.execute("OPTS = {}")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("gossip")')
    check("no gossip options" in chat_all(lua), "17.4 /r2f gossip with no window says so")
    lua2 = new_runtime()
    lua2.execute("TEST.reset() C_GossipInfo = nil")
    T2 = lua2.eval("TEST")
    T2.fire("ADDON_LOADED", "RoadToForever")
    T2.fire("PLAYER_LOGIN")
    check(lua2.eval("R2F.Gameplay.SetOn('gossipshop', true)") is False, "17.4 no gossip API: can't be switched on")


TRACK_LUA = """
  TRACKS = {
    { name = 'Find Herbs', texture = 133939, active = false, type = 'spell', subType = 0, spellID = 2383 },
    { name = 'Find Minerals', texture = 136025, active = false, type = 'spell', subType = 0, spellID = 2580 },
    { name = 'Track Humanoids', texture = 133939, active = false, type = 'spell', subType = 0, spellID = 19883 },
  }
  C_Minimap = {
    GetNumTrackingTypes = function() return #TRACKS end,
    GetTrackingInfo = function(i) return TRACKS[i] end,
  }
"""


def tracking_runtime(token="PRIEST", tracks=True, preset=None):
    lua = new_runtime()
    lua.execute("TEST.reset()")
    lua.execute("TEST.classToken = %r" % token)
    if tracks:
        lua.execute(TRACK_LUA)
    if preset:
        lua.execute("R2FDB = %s" % preset)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def test_quiet_in_battlegrounds():
    """Upkeep reminders hide in a battleground, come back outside, and can be ticked back on."""
    lua, T = tracking_runtime()
    lua.execute("R2F.Tracking.SetShown(true)")
    shown = "return R2FTrackingFrame:IsShown()"
    check(lua.execute(shown) is True, "bg quiet: the tracking reminder shows in the world")
    lua.execute("IsInInstance = function() return true, 'pvp' end R2F.Tracking.Update()")
    check(lua.execute(shown) is False, "bg quiet: hidden in a battleground by default")
    lua.execute("R2FDB.remindersInBG = true R2F.Tracking.Update()")
    check(lua.execute(shown) is True, "bg quiet: ticked back on, it shows")
    lua.execute("R2FDB.remindersInBG = false IsInInstance = function() return true, 'party' end R2F.Tracking.Update()")
    check(lua.execute(shown) is True, "bg quiet: dungeons are not quiet")


def test_tracking():
    """ADDON_PLAN 17.1 step 5 (first cut): the minimap-tracking reminder (Find Minerals / Herbs / Treasure)."""
    lua, T = tracking_runtime()
    check(lua.eval("R2F.Tracking.Applies()") is True and lua.eval("R2FTrackingFrame ~= nil"), "17.5 a Priest who has Find Herbs / Minerals gets the tracking reminder (any class)")
    check(lua.eval("R2FDB.tracking.herbs") is True and lua.eval("R2FDB.tracking.minerals") is True and lua.eval("R2FDB.tracking.treasure") is True,
          "17.5 all three types are ticked by default")
    check(lua.eval("R2FTrackingFrame:IsShown()") is True and lua.eval("R2FTrackingFrame.border.__ctex[1]") > 0.9,
          "17.5 known and none active: shown with the attention colour")
    check(lua.eval("R2FTrackingFrame.icon.__tex") == 136025, "17.5 the icon is the first ticked tracking type's (minerals come first)")
    lua.execute("R2F.Tracking.SetLock(true)")
    check(lua.eval("R2FTrackingFrame:IsShown()") is True, "17.5 locked and needed: still shown")
    lua.execute("TRACKS[1].active = true") ; T.fire("MINIMAP_UPDATE_TRACKING")
    check(lua.eval("R2FTrackingFrame:IsShown()") is False, "17.5 one of them active: hidden (locked)")
    lua.execute("R2F.Tracking.SetLock(false)")
    check(lua.eval("R2FTrackingFrame:IsShown()") is False, "17.5 unlocked while tracking is on: still hidden (it is gone while you are tracking)")
    lua.execute("TRACKS[1].active = false TRACKS[2].active = true") ; T.fire("MINIMAP_UPDATE_TRACKING")
    lua.execute("R2F.Tracking.SetLock(true)")
    check(lua.eval("R2FTrackingFrame:IsShown()") is False, "17.5 the other type active also counts (only one tracking is on at a time)")
    lua.execute("TRACKS[2].active = false TRACKS[3].active = true") ; T.fire("MINIMAP_UPDATE_TRACKING")
    check(lua.eval("R2FTrackingFrame:IsShown()") is True, "17.5 an unrelated tracking (Track Humanoids) does not count as the ticked ones")
    lua.execute("R2F.Tracking.SetKind('herbs', false) R2F.Tracking.SetKind('minerals', false)")
    check(lua.eval("R2FTrackingFrame:IsShown()") is False, "17.5 no known type ticked: nothing to remind about")
    lua.execute("R2F.Tracking.SetKind('herbs', true)")
    check(lua.eval("R2FTrackingFrame:IsShown()") is True, "17.5 tick Herbs again: reminder is back")
    lua.execute("R2F.Tracking.SetShown(false)")
    check(lua.eval("R2FTrackingFrame:IsShown()") is False, "17.5 switched off: hidden")
    # persistence and the tab
    lua.execute("R2F.Tracking.SetShown(true) R2F.RemindersTab.OpenGroups().tracking = true R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('icons')")
    check(lua.eval("R2FTrackingScale ~= nil and R2FTrackingScale:IsVisible()") is True, "17.5 the section is on the Tweaks tab's Reminders page")
    find_frames(lua, "f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.TRACKING_HERBS", "TH")
    check(lua.eval("#TH") == 1 and lua.eval("TH[1]:GetChecked()") is True, "17.5 the 'remind about Find Herbs' box is ticked")
    lua.execute("TH[1]:Click()")
    check(lua.eval("R2FDB.tracking.herbs") is False and lua.eval("TH[1]:GetChecked()") is False, "17.5 clicking it unticks the type")
    # no tracking spell at all
    lua2, T2 = tracking_runtime(tracks=False)
    check(lua2.eval("R2F.Tracking.Applies()") is False and lua2.eval("R2FTrackingFrame:IsShown()") is False, "17.5 a character with no tracking spell: no icon (even unlocked)")
    lua2.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('icons')")
    check(lua2.eval("R2FTrackingScale == nil"), "17.5 ... and no section on the tab")
    # a Warrior still gets its own reminder next to it
    lua3, T3 = tracking_runtime(token="WARRIOR")
    lua3.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('icons')")
    check(lua3.eval("R2FStanceScale ~= nil and R2FTrackingScale ~= nil"), "17.5 class reminders and the tracking one live side by side")
    # bad saved values repaired
    lua4, T4 = tracking_runtime(preset="{ tracking = { scale = 9, herbs = 'x' } }")
    check(lua4.eval("R2FDB.tracking.scale") == 1 and lua4.eval("R2FDB.tracking.herbs") is True, "17.5 invalid saved values fall back to the defaults")


def test_aura_probe():
    """/r2f auras: a read-only probe of what the client lets an addon read."""
    lua = new_runtime()
    lua.execute("TEST.reset()")
    lua.execute("""
      UnitExists = function(u) return u == 'player' or u == 'party1' end
      IsInInstance = function() return false end
      C_Secrets = { HasSecretRestrictions = function() return true end, ShouldAurasBeSecret = function() return false end }
      C_UnitAuras = { GetUnitAuras = function(unit, filter)
        if unit == 'player' then return { { spellId = 1 }, { spellId = 2 }, { spellId = 3 } } end
        if unit == 'party1' then return { { spellId = 9 } } end
      end }
      issecretvalue = function(v) return v == 9 end
    """)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("auras")')
    txt = chat_all(lua)
    check("secret restrictions yes, auras secret no, in combat no, in an instance no" in txt, "aura probe header: %r" % txt)
    check("player: 3 buffs, 3 with a readable spell id" in txt, "aura probe: your own buffs are counted")
    check("party1: 1 buffs, 0 with a readable spell id" in txt, "aura probe: a secret spell id is not counted as readable")
    check("party2" not in txt, "aura probe: absent units are skipped")
    lua.execute("C_UnitAuras = nil")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("auras")')
    check("no C_UnitAuras.GetUnitAuras" in chat_all(lua), "aura probe without the API says so")
    lua.execute("C_UnitAuras = { GetUnitAuras = function() error('restricted') end }")
    T.chat = lua.table()
    lua.execute('SlashCmdList.R2F("auras")')
    check("reading failed" in chat_all(lua), "aura probe: a refused read is reported, not raised")


# ---------------------------------------------------------------------------
def test_ui_updates(fx):
    """Step 4 through the UI: preview line, green arrow on the slot, cleared by the first tooltip."""
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    recs = fx["warriorUniversal"]["records"]
    lua.execute('SlashCmdList.R2F("import")')
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'EditBox' and f.__parent == R2FImportScroll then EDIT = f end
        if f.__kind == 'Button' and f.__text == 'Import' and f.__parent == R2FImport then IMPORTBTN = f end
      end""")
    lua.eval("EDIT.SetText")(lua.eval("EDIT"), import_string(recs))
    T.runTimers()
    lua.execute("IMPORTBTN:Click()")
    general = [r for r in recs if r["section"] == "General"]
    first = general[0]
    lua.execute("""
      TABS = {} SLOTS = {}
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'CheckButton' and f.sec and f.__shown then table.insert(TABS, f) end
        if f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton then table.insert(SLOTS, f) end
      end
      TABS[2]:Click()""")
    lua.execute("SLOTS[1]:Fire('OnDragStart')")
    check(T.cursor == first["short"], "UI: macro created from the book")
    T.actions[7] = first["short"]
    check(lua.eval("SLOTS[1].arrow.__shown") is False, "UI: no arrow before any update")

    new_body = first["body"] + "\n/say v2"
    lua.execute('SlashCmdList.R2F("import")')
    lua.eval("EDIT.SetText")(lua.eval("EDIT"), import_string(modified(recs, {first["id"]: {"body": new_body}})))
    T.runTimers()
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:find(' new, ') then PREVIEW = f end
      end""")
    check(lua.eval("PREVIEW.__text").endswith("\n" + lua.eval("R2F.L.IMPORT_WILL_UPDATE_ONE")),
          "UI: preview says the macro in the game will be updated: %r" % lua.eval("PREVIEW.__text"))
    lua.execute("IMPORTBTN:Click()")
    check(T.bodyOf(first["short"]) == new_body, "UI: Import button updated the real macro")
    lua.execute("TABS[2]:Click()")
    check(lua.eval("SLOTS[1].entry.id") == first["id"] and lua.eval("SLOTS[1].arrow.__shown") is True,
          "UI: green Changed arrow shows on the updated macro")
    check(lua.eval("SLOTS[1].arrow.__vertex[2]") == 1 and lua.eval("SLOTS[2].arrow.__shown") is False,
          "UI: arrow is green and only on the changed slot")
    lua.execute("SLOTS[1]:Fire('OnEnter')")
    lines = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(lua.eval("R2F.L.TIP_CHANGED") in lines, "UI: first tooltip explains the change")
    check(lua.eval("SLOTS[1].arrow.__shown") is False and lua.eval("R2FCharDB.changed[%r]" % first["id"]) is None,
          "UI: hovering clears the arrow and the stored flag")
    lua.execute("SLOTS[1]:Fire('OnLeave') TABS[2]:Click() SLOTS[1]:Fire('OnEnter')")
    lines = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(lua.eval("R2F.L.TIP_CHANGED") not in lines and lua.eval("SLOTS[1].arrow.__shown") is False,
          "UI: stays cleared after a refresh and a second hover")

    # PLAYER_LOGIN runs the sync (an import on another character changed the shared library).
    alt_body = first["body"] + "\n/say from an alt"
    lua.execute('R2F.Library.db.library[%r].body = %r' % (first["id"], alt_body))
    T.fire("PLAYER_LOGIN")
    check(T.bodyOf(first["short"]) == alt_body, "UI: PLAYER_LOGIN brings an unedited macro up to the library")


def test_ui_smoke(templates, fx):
    """Load everything, fire the login events, drive the UI through a full import + drag."""
    lua = new_runtime(templates)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "SomeOtherAddon")
    check(lua.eval("R2FDB.library == nil and R2FDB.settings == nil"), "other addons' ADDON_LOADED is ignored")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    check(lua.eval("R2F.playerClass") == "WARRIOR", "class read on PLAYER_LOGIN")
    # Step 6: /r2f opens the main window on its last tab (Home the first
    # time); /r2f macros shows the Macro Book inside it.
    lua.execute('SlashCmdList.R2F("")')
    check(lua.eval("R2F.MainWindow.IsShown()") is True and lua.eval("R2F.MainWindow.CurrentTab()") == "home",
          "/r2f opens the main window on Home the first time")
    check(lua.eval("R2F.MacroBook.IsShown()") is False, "the book is not visible while Home is showing")
    lua.execute('SlashCmdList.R2F("macros")')
    check(lua.eval("R2F.MacroBook.IsShown()") is True, "/r2f macros shows the Macro Book")
    tag = "templates" if templates else "fallbacks"
    check(lua.eval("R2FMain ~= nil"), "%s: main window created (flat window, no Blizzard template)" % tag)

    lua.execute('SlashCmdList.R2F("import")')
    check(lua.eval("R2FImport:IsShown()") is True, "import window opens")
    edit = lua.eval("R2FImport and (R2FImportScroll and R2FImportScroll.EditBox or nil)") if templates else None
    # Find the edit box whichever path built it.
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'EditBox' and f.__scripts.OnTextChanged and f.__parent and
           (f.__parent == R2FImportScroll or f.__parent == R2FImportScrollPlain) then EDIT = f end
      end""")
    check(lua.eval("EDIT ~= nil"), "%s: import edit box found" % tag)
    lua.eval("EDIT.SetText")(lua.eval("EDIT"), fx["warriorUniversal"]["string"])
    T.runTimers()
    n = len(fx["warriorUniversal"]["records"])
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:find(' new, ') then PREVIEW = f end
        if f.__kind == 'Button' and f.__text == 'Import' and f.__parent == R2FImport then IMPORTBTN = f end
      end""")
    check(lua.eval("PREVIEW and PREVIEW.__text") == "%d macros: %d new, 0 updated, 0 unchanged." % (n, n), "%s: import preview line" % tag)
    check(lua.eval("IMPORTBTN.__enabled") is True, "Import button enabled for a valid string")
    lua.execute("IMPORTBTN:Click()")
    check(lua.eval("R2FImport:IsShown()") is False, "import window closes after import")
    check(lua.eval("R2F.Library.Count()") == n, "library filled")
    check(any("imported %d macros: %d new" % (n, n) in lua.eval("TEST.chat")[i] for i in range(1, len(lua.eval("TEST.chat")) + 1)), "chat confirms import")

    # Bad string shows the error and keeps Import disabled.
    lua.execute('SlashCmdList.R2F("import")')
    lua.eval("EDIT.SetText")(lua.eval("EDIT"), "nonsense")
    T.runTimers()
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'FontString' and f.__text == R2F.L.IMPORT_BAD then BADTEXT = f end
      end""")
    check(lua.eval("BADTEXT ~= nil") and lua.eval("IMPORTBTN.__enabled") is False, "bad string message, Import disabled")
    lua.execute("R2FImport:Hide()")

    # Tabs: Universal, General, Tank, DPS (Warrior + Universal import).
    lua.execute("""
      TABS = {} SLOTS = {}
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'CheckButton' and f.sec and f.__shown then table.insert(TABS, f) end
        if f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton then table.insert(SLOTS, f) end
      end""")
    secs = [lua.eval("TABS[%d].sec.section" % i) for i in range(1, lua.eval("#TABS") + 1)]
    check(secs == ["Universal", "General", "Arms", "Fury", "Protection"], "%s: tabs %s" % (tag, secs))
    check(lua.eval("#SLOTS") == 18, "18 macro slots per page (3 columns of 6)")
    check(lua.eval("TABS[1]:GetChecked()") is True, "import jumped to the first tab with new macros (Universal)")
    lua.execute("TABS[2]:Click()")
    check(lua.eval("TABS[2]:GetChecked()") is True, "clicking a tab selects it")
    general = [r for r in fx["warriorUniversal"]["records"] if r["section"] == "General"]
    check(lua.eval("SLOTS[1].entry.id") == general[0]["id"], "first slot = first General macro in site order")
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:match('^Page ') then PAGETEXT = f end
      end""")
    pages = -(-len(general) // 18)
    check(lua.eval("PAGETEXT.__text") == "Page 1 of %d" % pages, "page text (%s)" % lua.eval("PAGETEXT.__text"))

    # Tooltip lines (5.4).
    lua.execute("SLOTS[1]:Fire('OnEnter')")
    lines = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(lines[0] == general[0]["name"] and lines[1] == general[0]["short"] and lines[-1] == "Drag to an action bar.",
          "tooltip: name, short, ..., drag hint")

    # Drag creates + picks up; shift-click shares; right-click menu removes.
    lua.execute("SLOTS[1]:Fire('OnDragStart')")
    check(T.cursor == general[0]["short"], "%s: drag creates and picks up the macro" % tag)
    T.shift = True
    lua.execute("SLOTS[2]:Click('LeftButton')")
    check(lua.eval("TEST.chatInsert") is not None and "\n" not in lua.eval("TEST.chatInsert"), "shift-click puts a one-line body in chat")
    T.shift = False
    before = lua.eval("R2F.Library.Count()")
    lua.execute("""
      SLOTS[3]:Click('RightButton')
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'Button' and f.__text == R2F.L.MENU_REMOVE then f:Click() end
      end""")
    # v0.10.0: Remove from library asks first (ADDON_PLAN 5.10).
    check(lua.eval("R2F.Library.Count()") == before and lua.eval("R2FConfirm:IsShown()") is True,
          "right-click > Remove from library opens a confirm popup first")
    lua.execute("R2FConfirm.yes:Click()")
    check(lua.eval("R2F.Library.Count()") == before - 1, "right-click > Remove from library (confirmed)")

    # Combat: Import/Tidy greyed out, In combat shown, drag refused.
    # Real event order: PLAYER_REGEN_DISABLED is handled while InCombatLockdown()
    # is still false; the UI must grey out anyway.
    lua.execute("R2FDB.settings.combatClose = false")
    T.combat = False
    T.fire("PLAYER_REGEN_DISABLED")
    T.combat = True
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'Button' and f.__text == 'Tidy up' then TIDY = f end
        if f.__kind == 'Button' and f.__text == 'Import' and f.__parent ~= R2FImport then BOOKIMPORT = f end
      end""")
    check(lua.eval("TIDY.__enabled") is False and lua.eval("R2FMain.r2fBand:IsShown()") is True,
          "combat greys out Import/Tidy up and shows the combat band")
    T.cursor = None
    lua.execute("SLOTS[4]:Fire('OnDragStart')")
    check(T.cursor is None, "drag in combat does nothing")
    T.combat = False
    T.fire("PLAYER_REGEN_ENABLED")
    check(lua.eval("TIDY.__enabled") is True and lua.eval("R2FMain.r2fBand:IsShown()") is False, "combat end re-enables")

    # Tidy up through the UI: the dragged macro is not on a bar -> offered and deleted.
    lua.execute("TIDY:Click()")
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'Button' and f.__text == 'Delete' then f:Click() end
      end""")
    check(lua.eval("GetMacroIndexByName(%r)" % general[0]["short"]) == 0, "Tidy up via the book deletes the unused macro")

    # Events while open don't error.
    for ev in ("UPDATE_MACROS", "ACTIONBAR_SLOT_CHANGED", "LEARNED_SPELL_IN_TAB"):
        T.fire(ev)
    T.runTimers()
    check(lua.eval("R2F.MacroBook.IsShown()") is True, "refresh events while open")

    # 5.7 line: import a Paladin macro -> mentioned on the Universal tab.
    pal = next(r for r in fx["everything"]["records"] if r["class"] == "PALADIN")
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    res, _ = parse(fx["everything"]["string"])
    lua.eval("R2F.Library.Apply")(res.records, 5)
    lua.execute("TABS[1]:Click()")
    find_frames(lua, "f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:find('^You also have macros for') ~= nil", "OTHER")
    check(lua.eval("#OTHER") == 0, "the you-also-have-macros paragraph is gone (class button tooltips carry the counts)")

    # Esc support + the one-global audit.
    special = lua_table_to_list(lua.eval("UISpecialFrames"))
    check("R2FImport" in special and "R2FMain" in special, "windows close with Esc: %s" % special)
    new_globals = lua.eval("""(function()
      local out = {}
      for k in pairs(_G) do if not BEFORE[k] then table.insert(out, k) end end
      table.sort(out) return table.concat(out, ",") end)()""").split(",")
    allowed_exact = {"R2F", "R2FDB", "R2FCharDB", "SLASH_R2F1", "SLASH_R2FT1", "SLASH_R2FWAY1", "SLASH_R2FWAY2",
                     "TomTom"} | BINDING_GLOBALS  # TomTom = BiZNav's stand-in for Questie
    test_vars = {"EDIT", "PREVIEW", "IMPORTBTN", "BADTEXT", "TABS", "SLOTS", "PAGETEXT", "TIDY", "BOOKIMPORT",
                 "COMBATTEXT", "OTHER", "NS"}
    bad = [g for g in new_globals if g and g not in allowed_exact and g not in test_vars and not g.startswith("R2F")]
    check(not bad, "%s: no globals besides R2F, saved vars, SLASH_R2F1, binding labels and R2F* frame names: %s" % (tag, bad))
    print("  %s: new globals = %s" % (tag, [g for g in new_globals if g not in test_vars]))


BINDING_GLOBALS = {"BINDING_HEADER_ROADTOFOREVER", "BINDING_NAME_R2F_TOGGLE", "BINDING_NAME_R2F_MACROS",
                   "BINDING_NAME_R2F_TALENTS"}


def names_of(lua_list):
    return [lua_list[i].name for i in range(1, len(lua_list) + 1)]


def test_step5_logic(lua, fx):
    """Step 5: Tidy up rules across action slots, combat queueing, slotsFirst, Remove all."""
    lua.execute("TEST.reset() R2FDB = nil R2FCharDB = nil R2F.Library.Init() R2F.playerClass = 'WARRIOR'")
    lua.execute("CONFIRMS = {} R2F.UI.Confirm = function(text, a, b, fn) table.insert(CONFIRMS, {text=text, fn=fn}) end")
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    res, _ = parse(fx["warriorUniversal"]["string"])
    lua.eval("R2F.Library.Apply")(res.records, 1)
    M, T = lua.eval("R2F.Macros"), lua.eval("TEST")
    lib_count = lua.eval("R2F.Library.Count()")

    # --- Tidy up across a simulated set of action slots -------------------
    ids = ["WARRIOR/Ham", "WARRIOR/OP", "WARRIOR/Mock", "WARRIOR/Slam", "WARRIOR/Disarm", "WARRIOR/Exe"]
    for i in ids:
        M.Ensure(i)
    # VR on slot 1, Rend on the last standard slot (120), Sunder on a
    # stance/bonus-bar slot (73); HS edited by the player; Slam + Exe unused.
    lua.execute('TEST.actions[1] = "Ham" TEST.actions[120] = "Mock" TEST.actions[73] = "Disarm" TEST.setBody("OP", "/say mine")')
    T.addMacro("Mine", "/dance", True)
    T.actions[2] = "Mine"
    cands = M.TidyCandidates()
    check(names_of(cands) == ["Exe", "Slam"],
          "tidy: only unedited AND unused macros of ours (slots 1, 73, 120 seen as in use): %s" % names_of(cands))
    # Run-time re-check: the player puts Slam on a bar after the popup was built.
    T.actions[40] = "Slam"
    check(M.Tidy(cands) == 1 and T.bodyOf("Slam") is not None and T.bodyOf("Exe") is None,
          "tidy re-checks the bars when it runs: Slam (now on a bar) kept, Exe deleted")
    check(T.bodyOf("OP") == "/say mine" and T.bodyOf("Mine") == "/dance" and T.bodyOf("Ham") and T.bodyOf("Mock"),
          "tidy leaves edited, in-use and the player's own macros alone")
    T.actions[40] = None

    # Tidy up confirmed in combat -> queued (6.7 pattern), runs after combat.
    lua.execute('TEST.actions[73] = nil')  # Sunder now unused
    T.combat = True
    T.calls = lua.table()
    lua.execute("R2F.Macros.RunOrQueue(function() TIDIED = R2F.Macros.Tidy(R2F.Macros.TidyCandidates()) end)")
    check(M.QueueSize() == 1 and len(T.calls) == 0 and T.bodyOf("Disarm") is not None,
          "tidy accepted in combat is queued, nothing deleted in combat")
    T.combat = False
    M.RunQueue()
    check(lua.eval("TIDIED") == 2 and T.bodyOf("Disarm") is None and T.bodyOf("Slam") is None
          and T.bodyOf("Ham") and T.bodyOf("Mock") and M.QueueSize() == 0,
          "queued tidy runs after combat and deletes the now-unused macros (Sunder, Slam) only")
    T.errors = lua.table()
    T.combat = True
    check(M.Tidy(lua.eval('{ { id = "WARRIOR/Mock", name = "Mock" } }')) == 0 and T.bodyOf("Mock") is not None
          and lua.eval("TEST.errors[1]") == lua.eval("R2F.L.ERR_COMBAT"), "Tidy called directly in combat refuses (no write)")
    T.combat = False

    # --- slotsFirst decides CreateMacro's perCharacter ----------------------
    lua.execute("TEST.reset() R2FCharDB.created = {} R2FDB.createdAccount = {} R2FDB.settings.slotsFirst = 'account'")
    M.Ensure("WARRIOR/Ham")
    check(lua.eval("#TEST.macros.acc") == 1 and lua.eval("#TEST.macros.char") == 0
          and lua.eval('R2FDB.createdAccount["WARRIOR/Ham"] ~= nil'), "slotsFirst=account: CreateMacro goes to account slots")
    lua.execute("R2FDB.settings.slotsFirst = 'character'")
    M.Ensure("WARRIOR/OP")
    check(lua.eval("#TEST.macros.char") == 1 and lua.eval('R2FCharDB.created["WARRIOR/OP"] ~= nil'),
          "slotsFirst=character: the next CreateMacro goes to character slots")
    check(lua.eval('GetMacroIndexByName("Ham") <= 120'), "changing the setting does not move an existing macro")
    lua.execute("for i = 1, 120 do TEST.addMacro('a' .. i, 'x', false) end R2FDB.settings.slotsFirst = 'account'")
    M.Ensure("WARRIOR/Mock")
    check(lua.eval('GetMacroIndexByName("Mock") > 120'), "slotsFirst=account falls back to character slots when account is full")

    # --- Remove all ------------------------------------------------------------
    lua.execute("TEST.reset() R2FCharDB.created = {} R2FDB.createdAccount = {} R2FDB.settings.slotsFirst = 'character'")
    for i in ("WARRIOR/Ham", "WARRIOR/OP", "WARRIOR/Mock"):
        M.Ensure(i)                      # character slots
    lua.execute("R2FDB.settings.slotsFirst = 'account'")
    for i in ("WARRIOR/Slam", "WARRIOR/Exe"):
        M.Ensure(i)                      # account slots
    lua.execute("R2FDB.settings.slotsFirst = 'character'")
    lua.execute('TEST.actions[1] = "Ham" TEST.actions[2] = "Exe" TEST.setBody("OP", "/say my HS")')
    T.addMacro("Mine", "/dance", False)
    lua.execute('R2FCharDB.created["WARRIOR/Gone"] = { name = "Gone", hash = "0" }')  # macro deleted by hand
    lua.execute('R2F.Library.SetChanged("WARRIOR/Ham", "updated")')
    check(lua.eval("#TEST.macros.char") == 3 and lua.eval("#TEST.macros.acc") == 3, "setup: 3 character + 2 account + 1 own macro")
    plan = M.RemoveAllPlan()
    check(names_of(plan.delete) == ["Exe", "Ham", "Mock", "Slam"] and names_of(plan.keep) == ["OP"],
          "remove-all plan: every unedited one (on bars too, both scopes), edited kept: %s / %s"
          % (names_of(plan.delete), names_of(plan.keep)))
    check(len(T.calls) == 5 and all(c.startswith("create:") for c in lua_table_to_list(T.calls)),
          "remove-all plan writes nothing")

    # In combat: refused directly, queued through the confirm path.
    T.combat = True
    T.calls = lua.table()
    T.errors = lua.table()
    deleted, kept = M.RemoveAll()
    check((deleted, kept) == (0, 0) and len(T.calls) == 0 and lua.eval("TEST.errors[1]") == lua.eval("R2F.L.ERR_COMBAT"),
          "RemoveAll in combat refuses, no DeleteMacro (the fake client would raise)")
    check(lua.eval('R2FCharDB.created["WARRIOR/Ham"] ~= nil and R2FDB.createdAccount["WARRIOR/Slam"] ~= nil'),
          "RemoveAll in combat keeps the tracking")
    lua.execute("R2F.Macros.RunOrQueue(function() RA_DEL, RA_KEPT = R2F.Macros.RemoveAll() end)")
    check(M.QueueSize() == 1 and len(T.calls) == 0, "remove all accepted in combat is queued")
    T.combat = False
    M.RunQueue()
    check((lua.eval("RA_DEL"), lua.eval("RA_KEPT")) == (4, 1), "queued remove all ran after combat: 4 deleted, 1 kept")
    check(all(T.bodyOf(n) is None for n in ("Ham", "Mock", "Slam", "Exe")),
          "remove all deleted the unedited macros, including ones on bars and in account slots")
    check(T.bodyOf("OP") == "/say my HS" and T.bodyOf("Mine") == "/dance", "remove all kept the edited macro and the player's own")
    check(lua.eval("next(R2FCharDB.created) == nil and next(R2FDB.createdAccount) == nil"),
          "remove all cleared character AND account tracking (incl. the edited and stale records)")
    check(lua.eval("next(R2FCharDB.changed) == nil"), "remove all cleared the Changed flags")
    check(lua.eval("R2F.Library.Count()") == lib_count and lua.eval('R2F.Library.db.library["WARRIOR/Ham"] ~= nil'),
          "remove all leaves R2FDB.library untouched")
    check(M.Ensure("WARRIOR/Ham") is True and T.cursor == "Ham", "after remove all the macro can be dragged out again")
    # HS is no longer ours: dragging it from the book asks first (it's the player's macro now).
    n_confirms = lua.eval("#CONFIRMS")
    check(M.Ensure("WARRIOR/OP") is False and lua.eval("#CONFIRMS") == n_confirms + 1,
          "the kept edited macro is the player's now: Ensure asks Replace/Keep mine")

    # Name lists in popups are capped.
    nl = lua.eval("R2F.UI.NameList")
    check(nl(lua.eval("{'a','b','c'}")) == "a, b, c", "NameList joins names")
    check(nl(lua.eval("(function() local t = {} for i = 1, 25 do t[i] = 'm' .. i end return t end)()"), 3) == "m1, m2, m3 and 22 more",
          "NameList caps long lists")

    # Init fills a partial minimap table without touching set values.
    lua.execute("R2FDB.minimap = { hide = true } R2F.Library.Init()")
    check(lua.eval("R2FDB.minimap.hide == true and R2FDB.minimap.lock == false and R2FDB.minimap.minimapPos == 270"),
          "Init fills missing minimap fields (LibDBIcon format) and keeps hide")


def test_step5_ui(templates, fx):
    """Step 5 through the UI: Settings panel, Remove all popup, combat state, key bindings."""
    lua = new_runtime(templates)
    tag = "templates" if templates else "fallbacks"
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    res, _ = parse(fx["warriorUniversal"]["string"])
    lua.eval("R2F.Library.Apply")(res.records, 1)
    lib_count = lua.eval("R2F.Library.Count()")

    # Key bindings (repointed in step 6, ADDON_PLAN 6.9 / 6.10): Toggle = main
    # window on its last tab, Open Macros / Open Talents = that tab (toggling).
    lua.execute("R2F.Bindings.Toggle()")
    check(lua.eval("R2F.MainWindow.IsShown()") is True and lua.eval("R2F.MainWindow.CurrentTab()") == "home",
          "%s: binding Toggle opens the main window on its last tab (Home at first)" % tag)
    lua.execute("R2F.Bindings.Toggle()")
    check(lua.eval("R2F.MainWindow.IsShown()") is False, "binding Toggle closes it again")
    lua.execute("R2F.Bindings.OpenMacros()")
    check(lua.eval("R2F.MacroBook.IsShown()") is True, "binding Open Macros opens the Macro Book tab")
    lua.execute("R2F.Bindings.OpenTalents()")
    check(lua.eval("R2F.MainWindow.CurrentTab()") == "talents" and lua.eval("R2F.MacroBook.IsShown()") is False,
          "binding Open Talents switches to the Talents tab")
    lua.execute("R2F.Bindings.OpenTalents()")
    check(lua.eval("R2F.MainWindow.IsShown()") is False, "binding Open Talents on the Talents tab closes the window")
    lua.execute("R2F.Bindings.OpenMacros()")
    for g in BINDING_GLOBALS:
        check(isinstance(lua.eval(g), str) and lua.eval(g) != "", "binding label global %s is set" % g)

    # 15.2: the Macro Book has no Settings button any more; Settings is the 4th tab.
    lua.execute("""
      SETBTN = nil
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'Button' and f.__text == R2F.L.BTN_SETTINGS and not f.r2fKey then SETBTN = f end
      end""")
    check(lua.eval("SETBTN == nil"), "%s: no Settings button in the Macro Book (15.2)" % tag)
    lua.execute("R2F.Settings.Show()")
    check(lua.eval("R2F.MainWindow.CurrentTab()") == "options" and lua.eval("R2F.Settings.IsShown()") is True
          and lua.eval("R2FSettings == nil"), "%s: Settings opens the settings page" % tag)
    lua.execute("""
      CHECKS = {}
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'CheckButton' and f.r2fLabel then CHECKS[f.r2fLabel.__text] = f end
      end
      L = R2F.L""")
    rb = lambda key: "CHECKS[L.%s]" % key
    lua.execute("R2FDB.settings.slotsFirst = 'character' R2F.MacroBook.OptionsMenu() R2FMenu.rows[3]:Click()")
    check(lua.eval("R2FDB.settings.slotsFirst") == "account", "Options menu writes R2FDB.settings.slotsFirst")
    lua.execute('R2F.Macros.Ensure("WARRIOR/Ham")')
    check(lua.eval("#TEST.macros.acc") == 1 and lua.eval("#TEST.macros.char") == 0,
          "%s: after choosing Account first, a dragged macro is created in an account slot" % tag)
    lua.execute("R2F.MacroBook.OptionsMenu() R2FMenu.rows[2]:Click()")
    lua.execute('R2F.Macros.Ensure("WARRIOR/OP")')
    check(lua.eval("#TEST.macros.char") == 1 and lua.eval('GetMacroIndexByName("Ham") <= 120'),
          "back to Character first: next macro in a character slot, VR stays in its account slot")

    # Minimap checkboxes: stored in R2FDB.minimap (step 6 reads them).
    check(lua.eval(rb("SETTINGS_MINIMAP_SHOW") + ":GetChecked()") is True and lua.eval(rb("SETTINGS_MINIMAP_LOCK") + ":GetChecked()") is False,
          "Settings: minimap shown + unlocked by default")
    lua.execute("REAL_MM = R2F.Minimap APPLIED = 0 R2F.Minimap = { Apply = function() APPLIED = APPLIED + 1 end }")
    lua.execute(rb("SETTINGS_MINIMAP_SHOW") + ":Click() " + rb("SETTINGS_MINIMAP_LOCK") + ":Click()")
    check(lua.eval("R2FDB.minimap.hide") is True and lua.eval("R2FDB.minimap.lock") is True
          and lua.eval(rb("SETTINGS_MINIMAP_SHOW") + ":GetChecked()") is False and lua.eval(rb("SETTINGS_MINIMAP_LOCK") + ":GetChecked()") is True,
          "Settings: minimap checkboxes write R2FDB.minimap.hide / .lock")
    check(lua.eval("APPLIED") == 2, "Settings calls the step-6 hook R2F.Minimap.Apply after each minimap change")
    lua.execute(rb("SETTINGS_MINIMAP_SHOW") + ":Click() R2F.Minimap = REAL_MM")
    check(lua.eval("R2FDB.minimap.hide") is False, "Show minimap button toggles back")

    # Remove all through the real confirm dialog; accepted in combat -> queued.
    lua.execute('TEST.actions[1] = "Ham"')
    lua.execute("R2F.MacroBook.OptionsMenu() R2FMenu.rows[6]:Click()")
    check(lua.eval("R2FConfirm:IsShown()") is True, "Remove all asks first")
    text = lua.eval("R2FConfirm.text.__text")
    check(text.startswith("Delete 2 Road to Forever macros") and "Ham, OP" in text and "library stays" in text,
          "Remove all popup lists the macros and says the library stays: %r" % text)
    T.combat = True
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'Button' and f.__parent == R2FConfirm and f.__text == R2F.L.BTN_REMOVE then f:Click() end
      end""")
    check(T.bodyOf("Ham") is not None and lua.eval("R2F.Macros.QueueSize()") == 1, "%s: Remove all accepted in combat waits" % tag)
    T.combat = False
    T.chat = lua.table()
    T.fire("PLAYER_REGEN_ENABLED")
    check(T.bodyOf("Ham") is None and T.bodyOf("OP") is None, "%s: Remove all ran after combat" % tag)
    check(any("removed 2 Road to Forever macros." in c for c in chat_lines(lua)), "Remove all chat line")
    check(lua.eval("R2F.Library.Count()") == lib_count, "Remove all kept the library")
    T.chat = lua.table()
    lua.execute("R2F.MacroBook.OptionsMenu() R2FMenu.rows[6]:Click()")
    check(any(lua.eval("R2F.L.REMOVE_ALL_NONE") in c for c in chat_lines(lua)), "Remove all with nothing to remove just says so")

    # Esc closes the panel; one-global audit with Settings built.
    check("R2FMain" in lua_table_to_list(lua.eval("UISpecialFrames")),
          "Settings tab closes with Esc (it is part of the main window)")
    new_globals = lua.eval("""(function()
      local out = {}
      for k in pairs(_G) do if not BEFORE[k] then table.insert(out, k) end end
      table.sort(out) return table.concat(out, ",") end)()""").split(",")
    test_vars = {"SETBTN", "CHECKS", "REMOVEALL", "L", "APPLIED", "NS", "REAL_MM"}
    bad = [g for g in new_globals if g and g not in test_vars and g not in BINDING_GLOBALS
           and g not in ("SLASH_R2F1", "SLASH_R2FT1", "SLASH_R2FWAY1", "SLASH_R2FWAY2", "TomTom") and not g.startswith("R2F")]
    check(not bad, "%s: step 5 adds no globals besides R2F* frames and the binding labels: %s" % (tag, bad))


def test_bindings_xml(lua):
    """Bindings.xml: valid XML, not in the TOC, every binding has a label and calls a real function."""
    import xml.etree.ElementTree as ET
    path = os.path.join(ADDON, "Bindings.xml")
    root = ET.parse(path).getroot()
    check(root.tag == "Bindings", "Bindings.xml root is <Bindings>")
    check("Bindings.xml" not in toc_files(), "Bindings.xml is not listed in the TOC (the client loads it by itself)")
    names = []
    for b in root.findall("Binding"):
        name = b.get("name")
        names.append(name)
        check(isinstance(lua.eval("BINDING_NAME_" + name), str), "label BINDING_NAME_%s exists" % name)
        body = (b.text or "").strip()
        m = re.fullmatch(r"R2F\.Bindings\.(\w+)\(\)", body)
        check(m is not None and lua.eval("type(R2F.Bindings.%s)" % m.group(1)) == "function",
              "binding %s calls an existing R2F.Bindings function (%r)" % (name, body))
        if b.get("header"):
            check(isinstance(lua.eval("BINDING_HEADER_" + b.get("header")), str), "header label BINDING_HEADER_%s exists" % b.get("header"))
    check(names == ["R2F_TOGGLE", "R2F_MACROS", "R2F_TALENTS"], "the three bindings of ADDON_PLAN 6.1: %s" % names)
    check(root.find("Binding").get("header") == "ROADTOFOREVER", "first binding carries the header")


def find_frames(lua, cond, var):
    """Collect TEST.allFrames entries matching a Lua condition on `f` into global `var`."""
    lua.execute("%s = {} for _, f in ipairs(TEST.allFrames) do if %s then table.insert(%s, f) end end" % (var, cond, var))
    return lua.eval("#" + var)


# Danger (the only red button) is for destroying something. Every place that may use it, and nowhere else.
DANGER_SOURCES = {          # file -> lines of source that name the kind
    "UI/Gameplay.lua": 2,   # Reset page (the button and its question)
    "UI/Options.lua": 1,    # Remove all (the Macros page's own action, with its question)
    "UI/TalentPanel.lua": 2,  # Reset; the delete-loadout question
    "UI/MacroBook.lua": 4,  # Remove (menu item and its question), Tidy up and Remove all questions
    "UI/ImportFrame.lua": 1,  # Import while "replace my library" is ticked
    "Macros.lua": 1,        # replacing the player's edited macro
    "Reminders.lua": 1,     # Reset positions (its question; the bar button is secondary)
}


def check_shell(lua):
    """Overhaul phase 4: 680 x 560, a tab strip, the cog page, one content rectangle, the size clamp, combat."""
    lua.execute("R2FDB.settings.menuScale = 1 R2F.MainWindow.Show('home')")
    check(lua.eval("R2FMain:GetWidth()") == 680 and lua.eval("R2FMain:GetHeight()") == 560, "the window is 680 x 560")
    check(lua_table_to_list(lua.eval("R2F.MainWindow.STRIP")) == ["home", "talents", "training", "bizme", "pvp", "macros", "gameplay"],
          "the tab strip")
    check(lua.eval("""(function() for _, key in ipairs(R2F.MainWindow.TABS) do R2F.MainWindow.Show(key) end
      local n = 0 for _, f in ipairs(TEST.allFrames) do
        if f.__parent == R2FMain and f.__kind == 'Frame' and f.__w == R2F.UI.CONTENT.w and f.__h == R2F.UI.CONTENT.h then n = n + 1 end
      end return n end)()""") == 8, "every page is the one content rectangle")
    lua.execute("R2F.MainWindow.Show('home') R2FMain.r2fCog:Click()")
    check(lua.eval("R2F.MainWindow.CurrentTab()") == "options" and lua.eval("R2F.MainWindow.Title()") == "Road to Forever: Settings",
          "the cog opens the settings page")
    check(lua.eval("R2FMain.r2fSizeSlider:IsVisible() and R2FMain.r2fOpacitySlider:IsVisible() and R2FMain.r2fReload:IsVisible()"
                   " and R2F.Options.Controls().looks[1]:IsVisible()") is True, "look, size, opacity and Reload are there")
    # The size is lowered when the window would take more than 85% of the screen height.
    lua.execute("OH = UIParent.GetHeight UIParent.GetHeight = function() return 768 end R2FDB.settings.menuScale = 1.5 R2F.MainWindow.ApplyLook()")
    check(abs(lua.eval("R2FMain:GetScale()") - 0.85 * 768 / 560) < 1e-6 and lua.eval("R2FDB.settings.menuScale") == 1.5,
          "150% on a 768-high screen is clamped; the choice is kept")
    lua.execute("R2FDB.settings.menuScale = 1 R2F.MainWindow.ApplyLook()")
    check(lua.eval("R2FMain:GetScale()") == 1, "100% fits and is left alone")
    lua.execute("UIParent.GetHeight = OH")
    # Combat, default: the window closes and stays closed.
    check(lua.eval("R2FDB.settings.combatClose == true and R2FDB.settings.combatReopen == false") is True, "combat defaults")
    T = lua.eval("TEST")
    def fight(on):
        T.combat = on
        T.fire("PLAYER_REGEN_DISABLED" if on else "PLAYER_REGEN_ENABLED")
    lua.execute("R2F.MainWindow.Show('home')")
    fight(True)
    check(lua.eval("R2F.MainWindow.IsShown()") is False, "a fight closes the window")
    fight(False)
    check(lua.eval("R2F.MainWindow.IsShown()") is False, "it stays closed afterwards")
    # With "open it again".
    lua.execute("R2FDB.settings.combatReopen = true R2F.MainWindow.Show('training')")
    fight(True)
    check(lua.eval("R2F.MainWindow.IsShown()") is False, "closed for the fight")
    fight(False)
    check(lua.eval("R2F.MainWindow.CurrentTab()") == "training", "and opened again on the same page")
    lua.execute("R2F.MainWindow.Hide()")
    fight(True)
    fight(False)
    check(lua.eval("R2F.MainWindow.IsShown()") is False, "a window that was closed is not opened by a fight")
    # Opened during the fight, or kept open: the band.
    fight(True)
    lua.execute("R2F.MainWindow.Show('macros')")
    check(lua.eval("R2FMain:IsShown() and R2FMain.r2fBand:IsShown()") is True
          and lua.eval("R2FMain.r2fBandText:GetText()") == "In combat: changes are paused", "opened in a fight: the band")
    fight(False)
    check(lua.eval("R2FMain:IsShown() and not R2FMain.r2fBand:IsShown()") is True, "the band goes when the fight ends")
    lua.execute("R2FDB.settings.combatClose = false R2FDB.settings.menuAlpha = 1 R2F.MainWindow.Show('home')")
    fight(True)
    check(lua.eval("R2FMain:IsShown() and R2FMain.r2fBand:IsShown()") is True
          and abs(lua.eval("R2FMain.r2fDeco.stone:GetAlpha()") - 0.6) < 1e-6, "kept open: faded to 60% with the band")
    fight(False)
    check(abs(lua.eval("R2FMain.r2fDeco.stone:GetAlpha()") - 1) < 1e-6, "full again afterwards")
    lua.execute("R2FDB.settings.combatClose = true R2FDB.settings.combatReopen = false")
    # The one-time move off the old window spot never touches the HUD.
    lua.execute("R2FDB.settings.shellRev = nil R2FDB.settings.windowPos = { 'CENTER', 'CENTER', 5, 6 } R2FDB.nav.x = 40 "
                "R2F.Library.Init()")
    check(lua.eval("R2FDB.settings.windowPos == nil and R2FDB.settings.shellRev == 2 and R2FDB.nav.x == 40") is True,
          "the old window spot is dropped once, HUD places are kept")
    lua.execute("R2FDB.settings.windowPos = { 'CENTER', 'CENTER', 5, 6 } R2F.Library.Init()")
    check(lua.eval("R2FDB.settings.windowPos[3]") == 5, "a spot chosen after that is kept")


def test_welcome():
    """The first login of a new install opens Home once with a welcome; an upgrade never does."""
    def login(before):
        lua = new_runtime(before_load=before)
        T = lua.eval("TEST")
        T.fire("ADDON_LOADED", "RoadToForever")
        T.fire("PLAYER_LOGIN")
        return lua, T
    lua, T = login("R2FDB = nil")
    check(lua.eval("R2F.MainWindow.IsShown()") is True and lua.eval("R2F.MainWindow.CurrentTab()") == "home", "welcome: a new install opens Home")
    check(lua.eval("R2F.Home.Controls().plate.welcome:IsShown()") is True and lua.eval("R2FDB.settings.welcomed") is True, "welcome: the words, and remembered")
    check(sum(lua.eval("R2F.L.WELCOME_CHAT") in c for c in chat_lines(lua)) == 1, "welcome: one chat line")
    lua.execute("R2F.MainWindow.SelectTab('macros') R2F.MainWindow.SelectTab('home')")
    check(lua.eval("R2F.Home.Controls().plate.welcome:IsShown()") is False, "welcome: gone once the page was left")
    for before, why in (("R2FDB = { settings = {} }", "upgrade"), ("R2FDB = { settings = { welcomed = true } }", "second login")):
        lua, T = login(before)
        check(lua.eval("R2F.MainWindow.IsShown()") is False and not any(lua.eval("R2F.L.WELCOME_CHAT") in c for c in chat_lines(lua)),
              "welcome: nothing on an %s" % why)
    lua, T = login("R2FDB = nil TEST.combat = true")
    check(lua.eval("R2F.MainWindow.IsShown()") is False and lua.eval("R2FDB.settings.welcomed") is False, "welcome: waits when the first login is in a fight")
    # A new character's first seconds can close windows again: the welcome comes back once, without a second chat line.
    lua, T = login("R2FDB = nil")
    lua.execute("R2F.MainWindow.Hide() for _, fn in ipairs(TEST.timers) do fn() end")
    check(lua.eval("R2F.MainWindow.IsShown()") is True and lua.eval("R2F.MainWindow.CurrentTab()") == "home",
          "welcome: a window closed right after login is opened again")
    check(sum(lua.eval("R2F.L.WELCOME_CHAT") in c for c in chat_lines(lua)) == 1, "welcome: still only one chat line")
    lua, T = login("R2FDB = nil")
    lua.execute("for _, fn in ipairs(TEST.timers) do fn() R2F.MainWindow.SelectTab('macros') end")
    check(lua.eval("R2F.MainWindow.CurrentTab()") == "macros", "welcome: an open window is left alone by the second look")
    # /r2f welcome shows it again on request, any time.
    lua, T = login("R2FDB = { settings = { welcomed = true } }")
    lua.execute('SlashCmdList.R2F("welcome")')
    check(lua.eval("R2F.MainWindow.IsShown()") is True and lua.eval("R2F.Home.Controls().plate.welcome:IsShown()") is True,
          "welcome: /r2f welcome shows it on request")


def check_button_kinds(lua):
    import re as _re
    found = {}
    for path in glob.glob(os.path.join(ADDON, "**", "*.lua"), recursive=True):
        rel = os.path.relpath(path, ADDON).replace(os.sep, "/")
        if rel in ("UI/Deco.lua", "UI/Widgets.lua", "Theme.lua"):
            continue                              # the widgets themselves
        with open(path, encoding="utf-8") as fh:
            n = sum(1 for line in fh if _re.search(r'"danger"', line.split("--")[0]))
        if n:
            found[rel] = n
    check(found == DANGER_SOURCES, "the danger button is used only where listed: %s" % found)
    lua.execute("R2F.Theme.Set('codex') R2F.MainWindow.Show('talents') R2F.MainWindow.Show('gameplay')"
                " R2F.MainWindow.Show('home') R2F.ImportFrame.Show()")
    labels = lua_table_to_list(lua.eval("""(function() local out = {}
      for _, f in ipairs(TEST.allFrames) do
        if type(f.r2fSkin) == 'table' and f.r2fSkin.kind == 'danger' and f ~= (R2FConfirm and R2FConfirm.yes) then
          out[#out + 1] = f:GetText() or '' end end
      table.sort(out) return out end)()"""))
    allowed = {lua.eval("R2F.L.GP_RESET_PAGE"), lua.eval("R2F.L.BTN_RESET_TALENTS"), lua.eval("R2F.L.MENU_REMOVE"),
               lua.eval("R2F.L.OPT_REMOVE_ALL")}
    check(len(labels) >= 2 and set(labels) <= allowed, "no other button on screen is red: %s" % labels)
    check(lua.eval("(function() for _, f in ipairs(TEST.allFrames) do if type(f.r2fSkin) == 'table' and f.GetText and"
                   " (f:GetText() == R2F.L.MENU_RELOAD or f:GetText() == R2F.L.HOME_PROFS) and f.r2fSkin.kind ~= 'secondary'"
                   " then return false end end return true end)()") is True, "Reload UI and Export are secondary")
    lua.execute("R2FImport:Hide()")
    lua.execute("""CB = R2F.UI.CloseButton(UIParent) R2F.Deco.Refresh()""")
    check(lua.eval("CB.r2fClose.face:IsShown() and CB.r2fClose.face.__tex:find('codex_close') ~= nil") is True,
          "Codex: our own close button")
    lua.execute("R2F.Theme.Set('classic')")
    check(lua.eval("CB.r2fClose.face:IsShown()") is False, "Classic: the game's close button")
    lua.execute("R2F.Theme.Set('codex')")


def check_codex_colours():
    """The button faces, measured: primary bronze, secondary neutral stone and opaque, danger the only red one."""
    try:
        from PIL import Image
    except ImportError:
        print("  (button colour check skipped: no Pillow)")
        return
    def face(name):
        im = Image.open(os.path.join(ADDON, "media", "codex", "codex_btn_%s.tga" % name)).convert("RGBA")
        return im.getpixel((64, 16))
    for suffix in ("", "_hover"):
        p, s, d = face("primary" + suffix), face("secondary" + suffix), face("danger" + suffix)
        check(s[3] == 255 and s[0] - s[2] < 20 and s[0] < 90, "secondary%s is opaque dark stone: %s" % (suffix, s))
        check(p[1] > p[2] and p[1] >= p[0] * 0.65 and p[0] - p[2] >= 30, "primary%s is bronze: %s" % (suffix, p))
        check(d[1] < d[0] * 0.5, "danger%s is red: %s" % (suffix, d))


def check_skins(lua):
    """Overhaul phase 3: the two looks (Codex default, Classic), the widgets in both, textures and fonts."""
    check(lua.eval("R2FDB.settings.theme") == "codex" and lua.eval("R2FDB.settings.themeRev") == 2, "the look defaults to Codex")
    lua.execute("R2FDB.settings.theme = 'nope' R2F.Library.Init()")
    check(lua.eval("R2FDB.settings.theme") == "codex", "an unknown look falls back to Codex")
    check(lua_table_to_list(lua.eval("(function() local k = {} for i, t in ipairs(R2F.Theme.LIST) do k[i] = t.key end return k end)()"))
          == ["codex", "classic"], "two looks: Codex and Classic")
    for key in ("azeroth", "obsidian", "forge", "arcane", "scribe", "gnomish", "bogus"):
        check(lua.eval("R2F.Theme.Set('%s')" % key) is False and lua.eval("R2FDB.settings.theme") == "codex",
              "the look %s cannot be set" % key)
    for key in ("classic", "codex"):
        check(lua.eval("R2F.Theme.Set('%s')" % key) is True and lua.eval("R2FDB.settings.theme") == key, "look %s applies and is saved" % key)
    # Classic's roles are EXACTLY the values the pages used to hardcode, and the game's own font colours.
    OLD = {"heading": (1, 0.82, 0), "body": (1, 1, 1), "dim": (0.5, 0.5, 0.5), "note": (0.7, 0.7, 0.7),
           "tagline": (0.75, 0.75, 0.75), "sub": (0.6, 0.6, 0.6), "group": (0.6, 0.6, 0.65)}
    OLD_TEX = {"accentTex": (1, 0.82, 0, 1), "thumb": (1, 1, 1, 1), "tick": (0.75, 0.75, 0.78, 0.8),
               "menu": (0, 0, 0, 0.9), "edit": (0, 0, 0, 0.8), "highlight": (1, 1, 1, 1)}
    for role, want in list(OLD.items()) + list(OLD_TEX.items()):
        got = [lua.eval("R2F.Theme.Role(R2F.Theme.Get('classic'), '%s')[%d]" % (role, i + 1)) for i in range(len(want))]
        check(all(abs(g - w) < 1e-9 for g, w in zip(got, want)), "classic role %s equals the old hardcoded value %s: %s" % (role, want, got))
    check(lua.eval("""(function() for role in pairs(R2F.Theme.CLASSIC_ROLES) do
        if not R2F.Theme.Role(R2F.Theme.Get('codex'), role) then return role end end return true end)()""") is True,
          "Codex defines every role Classic has")
    lua.execute("R2F.Theme.Set('classic')")
    for font, role in (("R2FHeading", "heading"), ("R2FBody", "body"), ("R2FDim", "dim"), ("R2FHeadingLarge", "heading"),
                       ("R2FBodySmall", "body"), ("R2FDimSmall", "dim"), ("R2FHeadingSmall", "heading")):
        col = [lua.eval("%s.__color[%d]" % (font, i)) for i in (1, 2, 3)]
        check(all(abs(c - w) < 1e-9 for c, w in zip(col, OLD[role])), "classic font %s has the game's colour %s" % (font, OLD[role]))
    lua.execute("""PT = CreateFrame('Frame'):CreateFontString() PTX = CreateFrame('Frame'):CreateTexture()
      R2F.Theme.PaintText(PT, 'note') R2F.Theme.PaintTex(PTX, 'menu')""")
    check(abs(lua.eval("PT.__color[1]") - 0.7) < 1e-9, "painted text starts in Classic's value")
    lua.execute("R2F.Theme.Set('codex')")
    check(abs(lua.eval("R2FBody.__color[1]") - 0xE9 / 255) < 1e-6 and abs(lua.eval("R2FHeading.__color[1]") - 0xE8 / 255) < 1e-6
          and abs(lua.eval("PT.__color[1]") - 0xA8 / 255) < 1e-6 and abs(lua.eval("R2FTitle.__color[3]")) < 1e-6,
          "Codex: vellum body, bronze-gold headings, dim vellum notes, quest gold title")
    lua.execute("R2F.Theme.Set('classic')")
    check(abs(lua.eval("PT.__color[1]") - 0.7) < 1e-9 and abs(lua.eval("R2FHeading.__color[2]") - 0.82) < 1e-9,
          "back to Classic restores the old values")

    # A nine-slice cell is pinned by corner points only. A side point (LEFT, TOP ...) would also pin the middle of the
    # other axis and stretch a corner over half the frame.
    lua.execute("""NS = CreateFrame('Frame') NSP = {} local made = NS.CreateTexture
      NS.CreateTexture = function(self, ...) local t = made(self, ...) local set = t.SetPoint
        t.SetPoint = function(s2, point, ...) NSP[#NSP + 1] = point return set(s2, point, ...) end return t end
      R2F.Deco.NineSlice(NS, NS, 16, 0.25, 'BORDER')""")
    points = lua_table_to_list(lua.eval("NSP"))
    check(len(points) == 16 and all(p.startswith(("TOP", "BOTTOM")) and p.endswith(("LEFT", "RIGHT")) for p in points),
          "nine-slice cells use corner points only: %s" % sorted(set(points)))

    # Codex hides the game's art under our buttons and tabs, and keeps it hidden through hover, press and repaint.
    lua.execute("""R2F.Theme.Set('codex')
      SB = R2F.UI.Button(UIParent, 'secondary', 'x')
      if not SB.Left then SB = CreateFrame('Button', nil, UIParent) SB.Left = SB:CreateTexture() SB.Middle = SB:CreateTexture()
        SB.Right = SB:CreateTexture() R2F.Deco.Button(SB, 'secondary') end
      R2F.Deco.Refresh()""")
    check(lua.eval("SB.Left:GetAlpha() == 0 and SB.Middle:GetAlpha() == 0 and SB.Right:GetAlpha() == 0") is True,
          "Codex: the stock button art is hidden")
    lua.execute("R2F.Theme.Set('classic')")
    check(lua.eval("SB.Left:GetAlpha() == 1") is True,
          "Classic: the stock button art is back")
    lua.execute("R2F.Theme.Set('codex')")

    check_shell(lua)
    check_button_kinds(lua)
    check_codex_colours()

    # No page may go back to a hardcoded text colour, a font that ignores the look, or a button of its own making.
    import re as _re
    ui_dir = os.path.join(ADDON, "UI")
    bad = []
    for fname in sorted(os.listdir(ui_dir)):
        if not fname.endswith(".lua"):
            continue
        src = open(os.path.join(ui_dir, fname), encoding="utf-8").read()
        for m in _re.finditer(r":SetTextColor\((?:1, 0\.82, 0|1, 1, 1|0\.5, 0\.5, 0\.5|0\.7, 0\.7, 0\.7|0\.75, 0\.75, 0\.75|0\.6, 0\.6, 0\.6|0\.6, 0\.6, 0\.65)\)", src):
            bad.append("%s: %s" % (fname, m.group(0)))
        for m in _re.finditer(r"\"(GameFont(?:Normal|Highlight|Disable)[A-Za-z]*)\"", src):
            bad.append("%s: %s" % (fname, m.group(0)))
        if fname != "Widgets.lua":
            for m in _re.finditer(r"\"(UIPanelButtonTemplate|UIPanelCloseButton)\"", src):
                bad.append("%s: %s (use UI.Button / UI.CloseButton)" % (fname, m.group(1)))
        if fname == "Deco.lua":
            for m in _re.finditer(r"Set(?:ColorTexture|VertexColor|TextColor)\(\s*[0-9][^)]*\)", src):
                bad.append("%s: literal colour %s" % (fname, m.group(0)))
    check(not bad, "UI/*.lua: colours, fonts and buttons all go through the look: %s" % bad[:5])

    # Build every page, then look at the widgets in both looks.
    for tab in ("training", "options", "macros", "gameplay", "talents", "home"):
        lua.execute("R2F.MainWindow.Show('%s')" % tab)
    SHAPE = """(function() local out = {} for _, f in ipairs(TEST.allFrames) do
        if f.__kind ~= 'Texture' and f.__kind ~= 'FontString' and f.__kind ~= 'Font' then
          out[#out + 1] = table.concat({ f.__kind, tostring(f.__w), tostring(f.__h), tostring(f.__point and f.__point[4]),
            tostring(f.__point and f.__point[5]) }, ':') end end return table.concat(out, ';') end)()"""
    lua.execute("R2F.Theme.Set('codex')")
    codex_shape = lua.eval(SHAPE)
    lua.execute("R2F.Theme.Set('classic')")
    check(lua.eval(SHAPE) == codex_shape and lua.eval("R2FMain:GetWidth()") == 680 and lua.eval("R2FMain:GetHeight()") == 560,
          "a look changes no widget's size or place, and adds or removes none")
    lua.execute("R2F.Theme.Set('codex')")

    find_frames(lua, "f.__template == 'UIPanelButtonTemplate' and f.__parent and not f.r2fSkin "
                     "and tostring(f.__parent.__name or ''):find('ContainerFrame') == nil", "RAW")
    check(lua.eval("#RAW") == 0, "no stock button is left undressed after every page is built (%d)" % lua.eval("#RAW"))

    def button(label_key, var):
        n = find_frames(lua, "f.r2fSkin and f.__text == R2F.L.%s" % label_key, var)
        check(n >= 1, "button %s exists" % label_key)

    button("BTN_LEARN", "BL")
    button("BTN_RESET_TALENTS", "BR")
    button("BTN_COPY_LINK", "BC")
    for var, kind in (("BL", "primary"), ("BR", "danger"), ("BC", "secondary")):
        b = var + "[1]"
        check(lua.eval(b + ".r2fSkin.kind") == kind
              and lua.eval(b + ".r2fSkin.bar.parts[2].__tex").endswith("codex_btn_" + kind)
              and lua.eval(b + ".r2fSkin.bar.parts[2].__shown") is True,
              "Codex: %s button drawn from our %s art" % (var, kind))
        check(lua.eval("(function() for _, r in ipairs(%s.r2fSkin.art) do if r.__alpha ~= 0 then return false end end return true end)()" % b),
              "Codex: the game's red art of %s is hidden" % var)
    lua.execute("R2F.Theme.Set('classic')")
    for var in ("BL", "BR", "BC"):
        check(lua.eval(var + "[1].r2fSkin.bar.parts[2].__shown") is False
              and lua.eval("(function() for _, r in ipairs(%s[1].r2fSkin.art) do if r.__alpha ~= 1 then return false end end return true end)()" % var),
              "Classic: %s shows the game's button art again" % var)
    check(lua.eval("(function() local r = BC[1].r2fSkin.art[1] return r == nil or r.__desat == true end)()")
          and lua.eval("(function() local r = BL[1].r2fSkin.art[1] return r == nil or r.__desat == false end)()"),
          "Classic: a secondary button is greyed, the primary stays red")
    lua.execute("R2F.Theme.Set('codex')")

    # Tabs: the Tweaks pages and the window's strip. (A category the client cannot serve is off the rail: give the bags one.)
    lua.execute("C_Container = C_Container or {} C_Container.SortBags = C_Container.SortBags or function() end")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('bags')")
    find_frames(lua, "f.pageKey and f.__kind == 'Button'", "TABS")
    check(lua.eval("#TABS") == 9, "the nine Tweaks categories are a text rail, not buttons (%d)" % lua.eval("#TABS"))
    check(lua.eval("""(function() local on = 0 for _, b in ipairs(TABS) do
        local sel = b.pageKey == 'bags'
        if b.mark.__shown ~= sel then return false end
        if b.r2fSkin then return false end
        if sel then on = on + 1 end end return on == 1 end)()"""), "Codex: only the chosen category carries the mark, and none is a skinned button")
    check(lua.eval("MTABS[4].mark.__shown and MTABS[4].mark.__tex:find('tab_mark') ~= nil and not MTABS[1].mark.__shown") is True
          and lua.eval("MTABS[4].r2fSkin.bar.parts[2].__shown") is True,
          "Codex: the strip's chosen tab is raised and marked")
    lua.execute("R2F.Theme.Set('classic')")
    check(lua.eval("MTABS[4].mark.__shown and not MTABS[1].mark.__shown") is True
          and lua.eval("MTABS[4].r2fSkin.bar.parts[2].__shown") is False, "Classic: the gold bar marks the chosen tab")
    check(lua.eval("(function() for _, b in ipairs(TABS) do if b.mark.__shown ~= (b.pageKey == 'bags') then return false end end return true end)()"),
          "Classic: the rail carries the mark on the chosen category too")

    # The look switch on the cog page: a two-way segment.
    lua.execute("R2F.MainWindow.Show('options')")
    find_frames(lua, "f.r2fLook ~= nil", "LOOK")
    lua.execute("BYLOOK = {} for _, f in ipairs(LOOK) do BYLOOK[f.r2fLook] = f end")
    check(lua.eval("#LOOK") == 2 and lua.eval("BYLOOK.classic.__text") == "Classic" and lua.eval("BYLOOK.codex.__text") == "Codex",
          "settings page: a two-way look choice, Codex and Classic")
    lua.execute("BYLOOK.codex:Click()")
    check(lua.eval("R2FDB.settings.theme") == "codex" and lua.eval("BYLOOK.codex.mark.__shown") is True
          and lua.eval("BYLOOK.classic.mark.__shown") is False
          and lua.eval("BYLOOK.codex.r2fSkin.bar.parts[2].__tex").endswith("btn_primary")
          and lua.eval("BYLOOK.classic.r2fSkin.bar.parts[2].__tex").endswith("btn_secondary"),
          "the chosen segment is filled and underlined")

    # Window chrome and the close button (one widget in both looks).
    D = "R2FMain.r2fDeco"
    check(lua.eval(D + ".stone.__shown") is True and lua.eval(D + ".leather.__shown") is True
          and lua.eval(D + ".frame.parts[1].__shown") is True and lua.eval("R2FMain.r2fBgTex:IsShown()") is False
          and lua.eval("R2FMain.r2fRimLines[1]:IsShown()") is False, "Codex: stone, leather and our frame; no flat fill, no rim line")
    check(lua.eval("R2FMain.CloseButton.r2fClose.face.__shown") is True and lua.eval("R2FMain.r2fClose") is None,
          "Codex: the one close button wears our plate")
    lua.execute("R2FMain.CloseButton:Click()")
    lua.execute("R2F.MainWindow.Show('options') BYLOOK.classic:Click()")
    check(lua.eval(D + ".stone.__shown") is False and lua.eval(D + ".frame.parts[1].__shown") is False
          and lua.eval("R2FMain.r2fBgTex:IsShown()") is True and lua.eval("R2FMain.CloseButton.r2fClose.face.__shown") is False,
          "Classic: the original window")

    # Check box, text field, slider, icon slot: Classic as before, ours in Codex.
    lua.execute("R2F.MainWindow.Show('talents') find = nil")
    find_frames(lua, "f.r2fBox ~= nil", "SW")
    find_frames(lua, "f.r2fInput ~= nil", "IN")
    lua.execute("SL = R2FMain.r2fSizeSlider")
    check(lua.eval("SW[1].r2fBox.__shown") is False and lua.eval("IN[1].r2fInput.bar.parts[2].__shown") is False
          and lua.eval("SL.r2fSlider.track.parts[2].__shown") is False and lua.eval("SL.r2fTicks[1].__shown") is True,
          "Classic: pill switch, the game's text field and slider with ticks")
    lua.execute("R2F.Theme.Set('codex') SW[1]:SetChecked(true)")
    check(lua.eval("SW[1].r2fBox.__shown") is True and lua.eval("SW[1].r2fBox.__tex").endswith("check_on")
          and lua.eval("SW[1].r2fTrack.parts[1].__shown") is False and lua.eval("SW[1].r2fKnob.__shown") is False,
          "Codex: a framed square with a tick instead of the pill")
    lua.execute("SW[1]:SetChecked(false)")
    check(lua.eval("SW[1].r2fBox.__tex").endswith("check_off"), "Codex: unticked square")
    lua.execute("TLINK = R2FTalentLink or R2FTalentLinkPlain")
    check(lua.eval("TLINK.r2fInput.bar.parts[2].__shown") is True and lua.eval("TLINK.r2fInput.focus[1].__shown") is False,
          "Codex: the link box is a recessed plate")
    lua.execute("TLINK:Fire('OnEditFocusGained')")
    check(lua.eval("TLINK.r2fInput.focus[1].__shown") is True, "Codex: a blue line round the field that has the keyboard")
    lua.execute("TLINK:Fire('OnEditFocusLost')")
    check(lua.eval("TLINK.r2fInput.focus[1].__shown") is False, "Codex: the focus line goes with the focus")
    check(lua.eval("SL.r2fSlider.track.parts[2].__shown") is True and lua.eval("SL.r2fTicks[1].__shown") is False
          and lua.eval("SL:GetThumbTexture().__tex").endswith("slider_knob"), "Codex: our slider track and knob, no ticks")
    lua.execute("R2F.MainWindow.Show('home')")
    find_frames(lua, "f.r2fSlot ~= nil", "SLOTS")
    check(lua.eval("#SLOTS") >= 1 and lua.eval("SLOTS[1].r2fSlot.__shown") is True, "Codex: icons sit in our slot frame")

    # The three frame tiers.
    lua.execute("""HOST = CreateFrame('Frame')
      T1 = R2F.Deco.Panel(HOST, 'hairline', 0, 0, 100, 40) T2 = R2F.Deco.Panel(HOST, 'panel', 0, 0, 100, 40)
      T3 = R2F.Deco.Panel(HOST, 'relic', 0, 0, 100, 40)""")
    check(lua.eval("#T1.parts") == 4 and lua.eval("#T2.parts") == 9 and lua.eval("#T3.parts") == 10 and lua.eval("T3.gem.__shown") is True
          and lua.eval("T2.parts[1].__tex").endswith("frame_panel") and lua.eval("T3.parts[1].__tex").endswith("frame_relic"),
          "three frame tiers: hairline, panel, relic with its gem")
    lua.execute("T2.show(false)")
    check(lua.eval("T2.parts[1].__shown") is False, "a panel can be switched off")
    lua.execute("R2F.Theme.Set('classic')")
    check(lua.eval("T1.parts[1].__shown") is False and lua.eval("T3.parts[1].__shown") is False, "Classic draws no panels")
    lua.execute("R2F.Theme.Set('codex')")

    # Confirm dialog: primary unless the question removes something. The quest log box is never skinned.
    lua.execute("R2F.UI.Confirm('q', 'a', 'b', function() end, 'danger')")
    find_frames(lua, "f.__parent == R2FConfirm and f.r2fSkin", "CF")
    lua.execute("YES = R2FConfirm.yes")
    check(lua.eval("YES.r2fSkin.kind") == "danger", "a removing question has a danger button")
    lua.execute("R2F.UI.Confirm('q', 'a', 'b', function() end)")
    check(lua.eval("YES.r2fSkin.kind") == "primary", "the next question is primary again")
    lua.execute("R2FConfirm:Hide() BB = R2F.UI.BlackBox(CreateFrame('Frame'), 16) BB:SetChecked(true)")
    check(lua.eval("BB.r2fBox") is None and lua.eval("BB.r2fSkin") is None
          and abs(lua.eval("BB.r2fTick.__ctex[2]") - 0.52) < 1e-6, "the quest log box keeps Classic's colours in Codex")

    # Textures: everything the code names exists, is a TGA with power-of-two sides, and matches the generator.
    deco_src = open(os.path.join(ui_dir, "Deco.lua"), encoding="utf-8").read()
    names = {"stone", "leather", "frame_panel", "frame_relic", "gem", "tab_on", "tab_off", "tab_mark", "check_on", "check_off",
             "input", "slot", "slider_track", "slider_knob", "divider"}
    names |= {"btn_%s%s" % (k, h) for k in ("primary", "secondary", "danger") for h in ("", "_hover")}
    named = [n for n in sorted(names) if n.split("_")[0] != "btn" and ('"%s"' % n) not in deco_src]
    check(not named, "every listed texture is used by the skin: %s" % named)
    media = os.path.join(ADDON, "media", "codex")
    sources = os.path.join(ROOT, "addon", "art", "sources", "codex")
    bad = []
    for n in sorted(names | {"glow"}):
        tga = os.path.join(media, "codex_%s.tga" % n)
        if not os.path.isfile(tga) or not os.path.isfile(os.path.join(sources, "codex_%s.png" % n)):
            bad.append(n + " missing")
            continue
        head = open(tga, "rb").read(18)
        w, h = head[12] + 256 * head[13], head[14] + 256 * head[15]
        if w & (w - 1) or h & (h - 1) or head[2] not in (2, 10) or head[16] not in (24, 32):
            bad.append("%s %dx%d type %d" % (n, w, h, head[2]))
    check(not bad, "Codex textures: true-color TGA (plain or RLE), power-of-two sides, with PNG sources: %s" % bad)
    try:
        from PIL import Image, ImageChops
    except ImportError:
        print("note: Pillow is not installed, the texture sources were not compared with the generator")
    else:
        sys.path.insert(0, os.path.join(ROOT, "addon", "art"))
        import make_codex
        stale = []
        for n, im in make_codex.textures().items():
            have = Image.open(os.path.join(sources, n + ".png")).convert("RGBA")
            if have.size != im.size or max(hi for _, hi in ImageChops.difference(have, im).getextrema()) > 3:
                stale.append(n)
            made = Image.open(os.path.join(media, n + ".tga")).convert("RGBA")
            if made.size != im.size or ImageChops.difference(made.split()[3], have.split()[3]).getbbox():
                stale.append(n + ".tga")
        check(not stale, "texture sources and TGAs are what make_codex.py draws: %s" % stale)

    # Fonts: Codex swaps the face and size of OUR font objects only; a refused file puts the game's font back.
    lua.execute("""R2F.Theme.Set('classic') FONTCALLS = {} FONTOK = true
      for _, n in ipairs({ 'GameFontNormal', 'GameFontNormalLarge', 'GameFontNormalSmall', 'GameFontHighlight', 'GameFontHighlightSmall',
                           'GameFontDisable', 'GameFontDisableSmall' }) do _G[n].GetFont = function() return 'GAME.ttf', 10, '' end end
      for n in pairs(R2F.Theme.FONTS) do
        if _G[n] then
          _G[n].SetFont = function(self, file, size, flags) FONTCALLS[n] = { file, size } return FONTOK end
          _G[n].SetFontObject = function() end     -- as in the game: inheriting again does not undo a SetFont
        end
      end
      R2F.Theme.Set('codex')""")
    for name, face, size in (("R2FTitle", "Cinzel-SemiBold", 17), ("R2FHeadingLarge", "MarcellusSC", 14),
                             ("R2FBody", "AlegreyaSans-Regular", 13), ("R2FDimSmall", "AlegreyaSans-Regular", 12),
                             ("R2FButton", "AlegreyaSans-Bold", 12)):
        check(face in lua.eval("FONTCALLS.%s[1]" % name) and lua.eval("FONTCALLS.%s[2]" % name) == size,
              "Codex: %s is %s at %d" % (name, face, size))
    check(lua.eval("(function() for n, s in pairs(R2F.Theme.FONTS) do if s[4] and s[4] < 12 then return n end end return true end)()") is True,
          "nothing in Codex is smaller than 12")
    lua.execute("FONTOK = false FONTCALLS = {} R2F.Theme.Set('codex')")
    check(lua.eval("FONTCALLS.R2FBody[1]") == "GAME.ttf", "a font file the game refuses falls back to the game's own font")
    lua.execute("FONTOK = true FONTCALLS = {} R2F.Theme.Set('classic')")
    check(lua.eval("FONTCALLS.R2FBody[1]") == "GAME.ttf" and lua.eval("FONTCALLS.R2FBody[2]") == 10, "Classic puts the game's fonts back")
    fonts = os.path.join(ADDON, "media", "fonts")
    check(sorted(os.listdir(fonts)) == ["AlegreyaSans-Bold.ttf", "AlegreyaSans-Regular.ttf", "Cinzel-SemiBold.ttf",
                                        "MarcellusSC-Regular.ttf", "OFL-AlegreyaSans.txt", "OFL-Cinzel.txt", "OFL-MarcellusSC.txt"],
          "four fonts ship, with their licences: %s" % sorted(os.listdir(fonts)))
    check(b"fvar" not in open(os.path.join(fonts, "Cinzel-SemiBold.ttf"), "rb").read(4096), "Cinzel is a static instance")

    # Without the exported textures everything stays Classic art, and Theme is safe before the library exists.
    lua.execute("R2F.Theme.Set('codex') R2F.Images.codex = false R2F.MainWindow.ApplyLook() R2F.Deco.Refresh()")
    check(lua.eval(D + ".stone.__shown") is False and lua.eval("R2FMain.r2fRimLines[1]:IsShown()") is True,
          "without the textures the window keeps flat colours and a thin rim")
    lua.execute("R2F.Images.codex = true R2F.Theme.Set('codex')")
    lua.execute("SAVED = R2F.Library.db R2F.Library.db = nil")
    check(lua.eval("R2F.Theme.Get().key") == "codex" and lua.eval("R2F.Theme.Set('classic')") is False,
          "Theme.Get falls back to Codex and Set is refused before the library has loaded")
    lua.execute("R2F.Library.db = SAVED R2F.Theme.Set('codex') R2F.MainWindow.Show('home')")


# Saved files from before the Codex look: every one of them carries a theme, chosen or not, and no themeRev.
OLD_DB_0_92 = """R2FDB = {
  settings = { theme = %r, %s lastTab = "home", menuScale = 1.1, menuAlpha = 0.9,
               windowPos = { "CENTER", "CENTER", 111, -22 } },
  nav = { x = 40, y = 250, size = "large", style = "gilded" },
  gameplay = { arrow3d = false },
}"""


def test_codex_migration():
    """Overhaul phase 3 (review 6.3): a save without themeRev gets Codex once and is told how to go back."""
    def login(saved):
        lua = new_runtime()
        lua.execute(saved)
        T = lua.eval("TEST")
        T.fire("ADDON_LOADED", "RoadToForever")
        T.fire("PLAYER_LOGIN")
        return lua

    def notices(lua):
        return lua.eval("(function() local n = 0 for _, m in ipairs(TEST.chat) do "
                        "if m:find(R2F.L.THEME_NEW_LOOK, 1, true) then n = n + 1 end end return n end)()")

    for saved in ("classic", "azeroth"):
        lua = login(OLD_DB_0_92 % (saved, ""))
        check(lua.eval("R2FDB.settings.theme") == "codex" and lua.eval("R2FDB.settings.themeRev") == 2,
              "migration: a %s save without themeRev gets Codex" % saved)
        check(notices(lua) == 1, "migration (%s): one chat line about the new look (%d)" % (saved, notices(lua)))
        check(lua.eval("R2FDB.settings.windowPos == nil and R2FDB.settings.menuScale == 1.1 and R2FDB.nav.y == 250 "
                       "and R2F.Nav.Style() == 'flat'") is True, "migration (%s): places, sizes and the arrow are kept" % saved)
        lua.execute("R2F.Theme.Set('classic') TEST.chat = {} R2F.Library.Init()")
        lua.eval("TEST").fire("PLAYER_LOGIN")
        check(lua.eval("R2FDB.settings.theme") == "classic" and notices(lua) == 0,
              "migration (%s): Classic chosen afterwards stays, and the line is not repeated" % saved)
    for saved, want in (("classic", "classic"), ("codex", "codex"), ("azeroth", "codex"), ("junk", "codex")):
        lua = login(OLD_DB_0_92 % (saved, "themeRev = 2,"))
        check(lua.eval("R2FDB.settings.theme") == want and notices(lua) == 0,
              "a migrated save with %s loads as %s, without the line" % (saved, want))
    lua = login("R2FDB = nil")
    check(lua.eval("R2FDB.settings.theme") == "codex" and lua.eval("R2FDB.settings.themeRev") == 2 and notices(lua) == 0,
          "a new install gets Codex and no line about a new look")


def test_step6_ui(templates, fx):
    """Step 6: main window + tabs, Home counts, reparented Macro Book, minimap button + menu, slash commands."""
    lua = new_runtime(templates)
    tag = "templates" if templates else "fallbacks"
    T = lua.eval("TEST")
    L = lua.eval("R2F.L")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    MW = lua.eval("R2F.MainWindow")
    win = "R2FMain"

    # ---- Minimap button: own backend, R2F.Minimap.Apply -------------------
    check(lua.eval("R2F.Minimap.backend") == "own", "%s: no LibDBIcon loaded -> own minimap button" % tag)
    check(lua.eval("R2FMinimapButton ~= nil and R2FMinimapButton.__parent == Minimap"), "minimap button is a child of Minimap")
    check(lua.eval("R2FMinimapButton.icon.__tex") in ("Interface\\AddOns\\RoadToForever\\media\\logo64", "Interface\\AddOns\\RoadToForever\\media\\logo64dot"),
          "minimap icon = media/logo64 (or its dot variant)")
    pt = lua_table_to_list(lua.eval("R2FMinimapButton.__point"))
    import math
    want = (75 * math.cos(math.radians(270)), 75 * math.sin(math.radians(270)))
    check(pt[0] == "CENTER" and abs(pt[3] - want[0]) < 1e-6 and abs(pt[4] - want[1]) < 1e-6,
          "default minimapPos 270 puts the button on the rim (round minimap): %s" % pt)
    lua.execute("R2FDB.minimap.hide = true R2F.Minimap.Apply()")
    check(lua.eval("R2FMinimapButton:IsShown()") is False, "Apply: hide = true hides the button")
    lua.execute("R2FDB.minimap.hide = false R2F.Minimap.Apply()")
    check(lua.eval("R2FMinimapButton:IsShown()") is True, "Apply: hide = false shows it again")
    lua.execute("R2FDB.minimap.minimapPos = 90 R2F.Minimap.Apply()")
    pt = lua_table_to_list(lua.eval("R2FMinimapButton.__point"))
    check(abs(pt[3]) < 1e-6 and abs(pt[4] - 75) < 1e-6, "Apply: minimapPos 90 = top of the minimap")
    lua.execute("function GetMinimapShape() return 'SQUARE' end")
    x, y = lua.eval("R2F.Minimap.Offset")(45)
    check(abs(x - 75) < 1e-6 and abs(y - 75) < 1e-6, "square minimap: 45 degrees = the corner (%s, %s)" % (x, y))
    x, y = lua.eval("R2F.Minimap.Offset")(30)
    check(abs(x - 75) < 1e-6 and 0 < y < 75, "square minimap: 30 degrees follows the right edge")
    lua.execute("GetMinimapShape = nil")

    # Drag: locked = nothing; unlocked = follows the cursor, saves minimapPos.
    lua.execute("R2FDB.minimap.lock = true R2F.Minimap.Apply() R2FMinimapButton:Fire('OnDragStart')")
    check(lua.eval("R2FMinimapButton.__scripts.OnUpdate") is None, "locked: dragging does nothing")
    lua.execute("R2FDB.minimap.lock = false R2FMinimapButton:Fire('OnDragStart')")
    check(lua.eval("R2FMinimapButton.__scripts.OnUpdate ~= nil"), "unlocked: drag starts an OnUpdate")
    T.cursorX, T.cursorY = 1000, 700          # straight above the centre (1000, 600)
    lua.execute("R2FMinimapButton:Fire('OnUpdate')")
    check(abs(lua.eval("R2FDB.minimap.minimapPos") - 90) < 1e-6, "drag: cursor above the minimap -> 90 degrees")
    T.cursorX, T.cursorY = 900, 600           # left of it
    lua.execute("R2FMinimapButton:Fire('OnUpdate') R2FMinimapButton:Fire('OnDragStop')")
    check(abs(lua.eval("R2FDB.minimap.minimapPos") - 180) < 1e-6 and lua.eval("R2FMinimapButton.__scripts.OnUpdate") is None,
          "drag stop saves 180 degrees and removes the OnUpdate")
    T.cursorX, T.cursorY = None, None

    # Tooltip (12.2).
    lua.execute("R2FMinimapButton:Fire('OnEnter')")
    lines = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check([l for l in lines if not l.startswith("Train now: ")] == ["Road to Forever", "0 macros in your library", L.MM_LEFT, L.MM_RIGHT, L.MM_DRAG],
          "minimap tooltip lines: %s" % lines)
    T.talentPoints = 5
    lua.execute("R2FDB.minimap.lock = true R2FMinimapButton:Fire('OnEnter')")
    lines = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check("5 free talent points" in lines and L.MM_DRAG not in lines,
          "tooltip: free talent points when > 0, no drag hint when locked: %s" % lines)
    lua.execute("R2FDB.minimap.lock = false")
    T.talentPoints = 0

    # Left-click toggles the main window on its last tab.
    lua.execute("R2FMinimapButton:Click('LeftButton')")
    check(MW.IsShown() is True and MW.CurrentTab() == "home", "minimap left-click opens the main window (Home first)")
    lua.execute("R2FMinimapButton:Click('LeftButton')")
    check(MW.IsShown() is False, "minimap left-click closes it again")

    # ---- Right-click menu (MenuUtil on the template run, own menu on fallbacks)
    lua.execute("R2FMinimapButton:Click('RightButton')")
    expected = [("title", "Road to Forever"), ("button", L.MENU_OPEN), ("divider", None), ("button", L.MENU_RELOAD)]
    if templates:
        menu = lua.eval("TEST.menu")
        got = [(menu[i].kind, menu[i].text) for i in range(1, len(menu) + 1)]
        check(got == expected, "MenuUtil menu = Open, Reload (no setup here, no meters): %s" % got)
        click = lambda i: lua.execute("TEST.menu[%d].func()" % i)
    else:
        check(lua.eval("R2FMenu ~= nil and R2FMenu:IsShown()") is True, "no MenuUtil -> own menu frame opens")
        rows = lua.eval("R2FMenu.rows")
        got = [(rows[i].item.kind, rows[i].item.text) for i in range(1, len(expected) + 1)]
        check(got == expected, "own menu rows = Open, Reload: %s" % got)
        check(lua.eval("R2FMenu.rows[1].__enabled") is False and lua.eval("R2FMenu.rows[3].__enabled") is False,
              "own menu: title and divider are not clickable")
        check("R2FMenu" in lua_table_to_list(lua.eval("UISpecialFrames")), "own menu closes with Esc")

        def click(i):
            lua.execute("R2F.UI.ContextMenu(R2F.Minimap.MenuItems()) R2FMenu.rows[%d]:Click()" % i)
    click(2)
    check(MW.IsShown() is True, "%s: menu > Open Road to Forever opens the main window" % tag)
    # The entries that left the menu (macros, talents, lock, hide, undo, general settings) are not offered any more.
    check(lua.eval("(function() local n = 0 for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.kind ~= 'divider' then n = n + 1 end end return n end)()") == 3,
          "menu: only title, Open and Reload for a character with no setup and no meters")
    for key in ("MENU_GENERAL_SAVE", "MENU_GENERAL_APPLY", "MENU_SETUP_UNDO"):
        check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == R2F.L.%s then return true end end return false end)()" % key) is False,
              "menu: no %s entry" % key)
    lua.execute("R2F.Settings.Show()")
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.SETTINGS_MINIMAP_LOCK then LOCKBOX = f end
        if f.__kind == 'CheckButton' and f.r2fLabel and f.r2fLabel.__text == R2F.L.SETTINGS_MINIMAP_SHOW then SHOWBOX = f end
      end""")
    # Lock and Hide are on the settings page; the functions stay for it and for /r2f minimap.
    lua.execute("R2F.Minimap.ToggleLock()")
    check(lua.eval("R2FDB.minimap.lock") is True and lua.eval("LOCKBOX:GetChecked()") is True, "ToggleLock locks and the Settings panel follows")
    # Damage meter toggle (0.63.1): only when the client has the damageMeterEnabled setting; it flips that CVar.
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == R2F.L.MENU_DAMAGEMETER then return true end end return false end)()") is False,
          "menu: no damage meter entry when the client has no such setting")
    lua.execute("""TEST.dm = '0' OLDGET, OLDSET = GetCVar, SetCVar
      GetCVar = function(n) if n == 'damageMeterEnabled' then return TEST.dm end return OLDGET and OLDGET(n) end
      SetCVar = function(n, v) if n == 'damageMeterEnabled' then TEST.dm = v return end if OLDSET then return OLDSET(n, v) end end""")
    lua.execute("DMI = nil for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == R2F.L.MENU_DAMAGEMETER then DMI = it end end")
    check(lua.eval("DMI ~= nil and DMI.kind == 'check' and DMI.isChecked() == false"), "menu: a damage meter check item, unchecked while the meter is off")
    lua.execute("DMI.func()")
    check(lua.eval("TEST.dm") == "1" and lua.eval("DMI.isChecked()") is True, "menu: ticking it switches the game's damage meter on")
    lua.execute("DMI.func()")
    check(lua.eval("TEST.dm") == "0", "menu: and off again")
    lua.execute("GetCVar, SetCVar = OLDGET, OLDSET")
    # Tracking foldout: the character's "Track ..." types from the game's list; a click flips one through C_Minimap.SetTracking
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.kind == 'submenu' then return true end end return false end)()") is False,
          "menu: no tracking foldout without tracking spells")
    lua.execute("""OLDCM = C_Minimap TEST.tr = { { name = 'Track Beasts', active = false }, { name = 'Find Herbs', active = false }, { name = 'Track Undead', active = true } }
      C_Minimap = { GetNumTrackingTypes = function() return #TEST.tr end, GetTrackingInfo = function(i) return TEST.tr[i] end,
        SetTracking = function(i, on) for j, t in ipairs(TEST.tr) do t.active = (j == i) and on end end }
      TRK = nil for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.kind == 'submenu' then TRK = it end end""")
    check(lua.eval("TRK ~= nil and #TRK.items") == 2, "menu: the tracking foldout lists only the Track spells")
    check(lua.eval("TRK.items[2].isChecked()") is True and lua.eval("TRK.items[1].isChecked()") is False, "menu: the active tracking is ticked")
    lua.execute("TRK.items[1].func()")
    check(lua.eval("TRK.items[1].isChecked()") is True and lua.eval("TRK.items[2].isChecked()") is False, "menu: a click switches tracking")
    lua.execute("TRK.items[1].func()")
    check(lua.eval("TRK.items[1].isChecked()") is False, "menu: a second click switches it off")
    lua.execute("C_Minimap = OLDCM")
    # ThreatMaster toggle: only when its /tm command exists; it calls that command with no argument (what typing /tm does).
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == R2F.L.MENU_THREATMASTER then return true end end return false end)()") is False,
          "menu: no ThreatMaster entry when the addon is not there")
    lua.execute("""TMCALLS = {} ThreatMasterDB = { shown = true }
      SlashCmdList.THREATMASTER = function(msg) TMCALLS[#TMCALLS + 1] = msg ThreatMasterDB.shown = not ThreatMasterDB.shown end""")
    lua.execute("TMI = nil for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == R2F.L.MENU_THREATMASTER then TMI = it end end")
    check(lua.eval("TMI ~= nil and TMI.kind == 'check' and TMI.isChecked() == true"), "menu: a ThreatMaster check item, ticked while its window is shown")
    lua.execute("TMI.func()")
    check(lua.eval("#TMCALLS") == 1 and lua.eval("TMCALLS[1]") == "" and lua.eval("TMI.isChecked()") is False,
          "menu: ticking it runs /tm (no argument) and the tick follows")
    lua.execute("SlashCmdList.THREATMASTER = nil ThreatMasterDB = nil")
    lua.execute("R2F.Minimap.ToggleLock()")
    check(lua.eval("R2FDB.minimap.lock") is False, "Lock again unlocks")
    T.chat = lua.table()
    lua.execute("R2F.Minimap.SetHidden(true)")
    check(lua.eval("R2FDB.minimap.hide") is True and lua.eval("R2FMinimapButton:IsShown()") is False,
          "SetHidden(true) hides the minimap button")
    T.reloaded = 0
    click(4)
    check(T.reloaded == 1 and lua.eval("TEST.reloaded") == 1, "menu > Reload UI calls ReloadUI")
    check(any("minimap button hidden. Type /r2f minimap to show it again." in c for c in chat_lines(lua)),
          "hiding prints how to get it back (12.2)")
    check(lua.eval("SHOWBOX:GetChecked()") is False, "Settings' Show box follows the hide")
    lua.execute("R2F.Settings.Toggle()")

    # ---- Slash commands (12.3) ---------------------------------------------
    slash = lambda m: lua.execute('SlashCmdList.R2F(%r)' % m)
    T.chat = lua.table()
    slash("minimap")
    check(lua.eval("R2FDB.minimap.hide") is False and lua.eval("R2FMinimapButton:IsShown()") is True
          and any(L.MM_SHOWN in c for c in chat_lines(lua)), "/r2f minimap shows the hidden button")
    slash("minimap")
    check(lua.eval("R2FDB.minimap.hide") is True and lua.eval("R2FMinimapButton:IsShown()") is False, "/r2f minimap toggles")
    slash("minimap")
    T.chat = lua.table()
    slash("help")
    help_lines = [h for h in lua_table_to_list(L.HELP_LINES) if not h.startswith("/r2f setup")]   # shown only where a setup is available
    chat = chat_lines(lua)
    check(len(chat) == len(help_lines) and all(c.endswith(h) for c, h in zip(chat, help_lines)), "/r2f help prints the list")
    for cmd in ("/r2f macros", "/r2ft", "/r2f talents", "/r2f minimap", "/r2f help"):
        check(any(h.startswith(cmd) or ("or " + cmd) in h for h in help_lines), "help lists " + cmd)
    check(not any(w in " ".join(help_lines) for w in ("rankdebug", "gossip", "reactlog", "auras", "profdebug", "/r2f who")),
          "/r2f help lists player commands only (troubleshooting tools are under /r2f debug)")
    T.chat = lua.table()
    slash("debug")
    debug_lines = lua_table_to_list(L.DEBUG_LINES)
    check(len(chat_lines(lua)) == len(debug_lines), "/r2f debug prints the troubleshooting list")
    T.chat = lua.table()
    slash("debug nosuchtool")
    check(any('unknown debug tool "nosuchtool"' in c for c in chat_lines(lua)), "/r2f debug with an unknown tool says so")
    T.chat = lua.table()
    slash("debug bags")
    bags_new = chat_lines(lua)
    T.chat = lua.table()
    slash("bags")
    check(bags_new != [] and chat_lines(lua) == bags_new, "/r2f debug bags and the old /r2f bags print the same")
    T.chat = lua.table()
    slash("honorprobe")
    probe_chat = " ".join(chat_lines(lua))
    check("honorprobe: start" in probe_chat and "honorprobe: done" in probe_chat,
          "/r2f honorprobe runs to the end even where the honor and rank APIs are missing")
    T.chat = lua.table()
    slash("debug honorprobe watch")
    slash("debug honorprobe watch")
    check("watching" in " ".join(chat_lines(lua)) and "stopped watching" in " ".join(chat_lines(lua)),
          "/r2f honorprobe watch starts and stops the event log")
    lua.execute("R2F.MainWindow.Hide()")
    slash("  MACROS ")
    check(MW.IsShown() is True and MW.CurrentTab() == "macros" and lua.eval("R2F.MacroBook.IsShown()") is True,
          "/r2f macros (any case/spaces) opens the Macros tab")
    slash("macros")
    check(MW.IsShown() is True, "/r2f macros on the Macros tab keeps it open (opens, doesn't toggle)")
    lua.execute("SlashCmdList.R2FT('')")
    check(MW.CurrentTab() == "talents" and lua.eval("SLASH_R2FT1") == "/r2ft", "/r2ft opens the Talents tab")
    slash("home")
    check(any('unknown command "home"' in c for c in chat_lines(lua)), "unknown command says so")
    slash("")
    check(MW.IsShown() is False, "/r2f toggles the window closed")
    slash("")
    check(MW.CurrentTab() == "talents", "/r2f reopens on the last tab used")
    slash("talents")
    check(MW.CurrentTab() == "talents", "/r2f talents opens the Talents tab")
    slash("import")
    check(MW.CurrentTab() == "macros" and lua.eval("R2FImport:IsShown()") is True, "/r2f import still works (Macros + Import)")
    lua.execute("R2FImport:Hide()")

    # ---- Main window tabs ----------------------------------------------------
    n = find_frames(lua, "f.r2fKey ~= nil", "MTABS")
    check(n == 7, "seven tabs on the strip")
    lua.execute("NAV = {} for _, f in ipairs(MTABS) do NAV[f.r2fKey] = f end "
                "MTABS = {NAV.home, NAV.macros, NAV.talents, NAV.gameplay, NAV.training}")
    labels = [lua.eval("MTABS[%d]:GetText()" % i) for i in range(1, 6)]
    check(labels == ["Home", "Macros", "Talents", "Tweaks", "Training"], "tab labels %s" % labels)
    lua.execute("MTABS[1]:Click()")
    check(MW.CurrentTab() == "home" and lua.eval("MTABS[1].r2fSkin.selected") is True and lua.eval("MTABS[2].r2fSkin.selected") is False,
          "clicking Home selects it (the selected entry only)")
    check(lua.eval("R2FDB.settings.lastTab") == "home", "last tab saved in R2FDB.settings.lastTab")
    title = lua.eval("R2F.MainWindow.Title()")
    check(title == "Road to Forever", "Home title: %r" % title)
    lua.execute("MTABS[2]:Click()")
    title = lua.eval("R2F.MainWindow.Title()")
    check(MW.CurrentTab() == "macros" and title == "Road to Forever: Macros", "Macros tab + title")
    check(lua.eval("R2FDB.settings.lastTab") == "macros", "switching tabs saves lastTab")
    # Top bar: Reload UI, size and opacity sliders (apply on release, saved, clamped).
    lua.execute("R2F.MainWindow.Frame().r2fReload:Click()")
    check(lua.eval("TEST.reloaded") == 2, "top bar Reload UI button reloads")
    lua.execute("local sl = R2F.MainWindow.Frame().r2fSizeSlider sl:Fire('OnMouseDown') sl:SetValue(120) sl:Fire('OnValueChanged', 120) sl:Fire('OnMouseUp')")
    check(lua.eval("R2FDB.settings.menuScale") == 1.2 and lua.eval("R2FMain.__scale") == 1.2, "size slider sets the window scale")
    lua.execute("local sl = R2F.MainWindow.Frame().r2fOpacitySlider sl:Fire('OnMouseDown') sl:SetValue(80) sl:Fire('OnValueChanged', 80)")
    check(lua.eval("R2FDB.settings.menuAlpha") == 1, "opacity does not change while the thumb is held")
    lua.execute("local sl = R2F.MainWindow.Frame().r2fOpacitySlider sl:Fire('OnMouseUp')")
    check(lua.eval("R2FDB.settings.menuAlpha") == 0.8, "opacity applies on release")
    # A press away from the thumb is undone; the window never changes size.
    T.thumbOver = False
    lua.execute("local sl = R2F.MainWindow.Frame().r2fSizeSlider sl:Fire('OnMouseDown') sl:SetValue(130) sl:Fire('OnValueChanged', 130)")
    T.mouseDown = False
    lua.execute("R2F.MainWindow.Frame().r2fSizeSlider:Fire('OnUpdate', 0.1)")
    check(lua.eval("R2FDB.settings.menuScale") == 1.2 and lua.eval("R2F.MainWindow.Frame().r2fSizeSlider:GetValue()") == 120,
          "pressing the bar away from the thumb changes nothing")
    T.thumbOver = True
    # Real-client geometry: the thumb sits at left + 8 + 144 * fraction; a press 40 px away is ignored.
    cur = lua.eval("R2FDB.settings.menuScale") * 100
    thumb_x = 100 + 8 + 124 * (cur - 70) / 60
    lua.execute("R2F.MainWindow.Frame().r2fSizeSlider.__left = 100")
    for dx, expect in ((40, False), (3, True)):
        T.cursorX = thumb_x + dx
        T.mouseDown = True
        lua.execute("local sl = R2F.MainWindow.Frame().r2fSizeSlider sl:Fire('OnMouseDown') sl:SetValue(70) sl:Fire('OnValueChanged', 70)")
        check(lua.eval("R2F.MainWindow.Frame().r2fSizeSlider.r2fBlock") is (not expect), "press %+d px from the thumb %s" % (dx, "drags" if expect else "is ignored"))
        T.mouseDown = False
        lua.execute("R2F.MainWindow.Frame().r2fSizeSlider:Fire('OnUpdate', 0.1)")
        check((lua.eval("R2FDB.settings.menuScale") == cur / 100) is (not expect), "release: %s" % ("applied" if expect else "unchanged"))
        lua.execute("R2FDB.settings.menuScale = %s R2F.MainWindow.Frame().r2fSizeSlider:SetValue(%s)" % (cur / 100, cur))
    lua.execute("R2F.MainWindow.Frame().r2fSizeSlider.__left = nil")
    T.cursorX = None
    # Held thumb + cursor leaves the bar (no OnMouseUp): applied once the button is up, never while held.
    lua.execute("local sl = R2F.MainWindow.Frame().r2fSizeSlider sl:Fire('OnMouseDown') sl:SetValue(80) sl:Fire('OnValueChanged', 80)")
    T.mouseDown = True
    lua.execute("R2F.MainWindow.Frame().r2fSizeSlider:Fire('OnUpdate', 0.1)")
    check(lua.eval("R2FDB.settings.menuScale") == 1.2, "size does not change while the mouse button is held")
    T.mouseDown = False
    lua.execute("R2F.MainWindow.Frame().r2fSizeSlider:Fire('OnUpdate', 0.1)")
    check(lua.eval("R2FDB.settings.menuScale") == 0.8, "size applies once when the button is released outside the bar")
    lua.execute("R2FDB.settings.menuScale = 9 R2FDB.settings.menuAlpha = 0 R2F.Library.Init()")
    check(lua.eval("R2FDB.settings.menuScale") == 1.3 and lua.eval("R2FDB.settings.menuAlpha") == 0.7, "values outside the ranges move to the nearest end")
    lua.execute("R2FDB.settings.menuScale = 0.5 R2FDB.settings.menuAlpha = 0.3 R2F.Library.Init()")
    check(lua.eval("R2FDB.settings.menuScale") == 0.7 and lua.eval("R2FDB.settings.menuAlpha") == 0.7, "an old save's smaller window and fainter background are raised")
    lua.execute("R2FDB.settings.menuScale = 'x' R2FDB.settings.menuAlpha = nil R2F.Library.Init()")
    check(lua.eval("R2FDB.settings.menuScale") == 1 and lua.eval("R2FDB.settings.menuAlpha") == 1, "bad values are reset")
    lua.execute("R2F.MainWindow.ApplyLook()")
    check_skins(lua)
    lua.execute("MTABS[3]:Click()")
    check(MW.CurrentTab() == "talents" and lua.eval("R2F.MacroBook.IsShown()") is False, "Talents tab hides the book")
    # Step 9 replaced the placeholder with the real tab (tested in test_talent_preview).
    check(find_frames(lua, "f.__kind == 'Button' and f.__text == R2F.L.BTN_LOAD_LINK", "TT") == 1
          and lua.eval("R2F.L.TALENTS_TAB_LATER") is None, "Talents tab has its Load button, no placeholder")
    check(lua.eval("R2FMain.r2fLogo.__tex") == "Interface\\AddOns\\RoadToForever\\media\\logo128",
          "top bar logo = media/logo128")
    check(win in lua_table_to_list(lua.eval("UISpecialFrames")), "main window closes with Esc (UISpecialFrames)")
    check(lua.eval("R2FMacroBook == nil and R2FMacroBookPlain == nil"), "no separate Macro Book window any more")
    lua.execute("R2F.MainWindow.Hide() R2FDB.settings.lastTab = 'bogus' R2F.Library.Init()")
    check(lua.eval("R2FDB.settings.lastTab") == "home", "Init resets an unknown lastTab to home")

    # ---- Home counts -----------------------------------------------------------
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    res, _ = parse(fx["everything"]["string"])
    lua.eval("R2F.Library.Apply")(res.records, 1)
    total = len(fx["everything"]["records"])
    for i in ("WARRIOR/Ham", "WARRIOR/OP", "WARRIOR/Mock"):
        lua.execute('R2F.Macros.Ensure(%r)' % i)
    lua.execute('TEST.actions[1] = "Ham" TEST.actions[80] = "Mock" TEST.addMacro("Mine", "/dance", true) TEST.actions[2] = "Mine"')
    inlib, onbars = lua.eval("R2F.Home.Counts")()
    check((inlib, onbars) == (total, 2), "Home counts: whole library, our macros on bars only (%s, %s)" % (inlib, onbars))
    lua.execute("R2F.MainWindow.Show('home')")
    short = "R2F.Home.Controls().shortcuts.macros.__text"
    check(lua.eval(short) == "Macros: 2 on bars", "Home macro shortcut: %r" % lua.eval(short))
    T.talentPoints = 5
    lua.execute("R2F.Home.Refresh()")
    points = "R2F.Home.Controls().talent.points:GetText()"
    check(lua.eval(points) == "5 talent points waiting", "talent card: 5 points waiting")
    check(lua.eval("R2F.Home.Controls().talent.isRelic") is True, "free points: the talent card gets the gold frame")
    T.talentPoints = 1
    lua.execute("R2F.Home.Refresh()")
    check(lua.eval(points) == "1 talent point waiting", "talent card: 1 point waiting")
    T.talentPoints = 0
    lua.execute("R2F.Home.Refresh()")
    check(lua.eval(points) == "" and lua.eval("R2F.Home.Controls().talent.isRelic") is False, "no free points: no line, no gold frame")
    lua.execute("R2F.MainWindow.SelectTab('talents') R2F.TalentPanel.Refresh()")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.TALENT_LEDGER:format(0, 0, 0, 0, 51)", "TPTS")
    check(lua.eval("#TPTS") >= 1, "the Talents page shows the sandbox points line")
    lua.execute("R2F.MainWindow.SelectTab('home') TEST.actions[80] = nil")
    T.fire("ACTIONBAR_SLOT_CHANGED")
    T.runTimers()
    check(lua.eval(short) == "Macros: 1 on bars", "macro count follows ACTIONBAR_SLOT_CHANGED")
    lua.execute("R2F.Home.Controls().shortcuts.macros:Click()")
    check(MW.CurrentTab() == "macros", "clicking the macro shortcut switches to the Macros tab")

    # ---- Home footer: version/author (12.4.2) ----------------------------------
    # The footer is built once with the page (same as every other Home widget),
    # so each metadata scenario needs its own fresh runtime, not a hide/show
    # cycle on this one. Matched by r2fFooterHit, not by text, since the window
    # title ("Road to Forever") would otherwise also match a loose text pattern.
    lua.execute("R2F.MainWindow.SelectTab('home')")
    find_frames(lua, "f.r2fFooterHit", "FOOTERHIT")
    check(lua.eval("#FOOTERHIT") == 1, "%s: footer has exactly one hover hit-frame" % tag)
    lua.execute("FOOTER = { R2F.Home.Controls().footer }")
    check(lua.eval("#FOOTER") == 1 and lua.eval("FOOTER[1].__text") ==
          "Road to Forever v0.10.1 · by nobody174 · nobody174.github.io/wow-forever",
          "%s: footer reads the TOC's real version/author: %r" % (tag, lua.eval("FOOTER[1].__text")))
    lua.execute("FOOTERHIT[1]:Fire('OnEnter')")
    lines = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(lines == [lua.eval("R2F.L.HOME_FOOTER_TIP")],
          "%s: hovering the footer shows the why-it-exists tooltip: %r" % (tag, lines))
    lua.execute("FOOTERHIT[1]:Fire('OnLeave')")
    check(lua.eval("GameTooltip:IsShown()") is False, "%s: leaving the footer hides the tooltip" % tag)

    # Neither metadata API exists on this client -> plain fallback line, no error.
    lua2 = new_runtime(templates)
    lua2.execute("C_AddOns = nil GetAddOnMetadata = nil")
    lua2.execute("TEST.fire('ADDON_LOADED', 'RoadToForever') TEST.fire('PLAYER_LOGIN') R2F.MainWindow.Show('home')")
    find_frames(lua2, "f.__kind == 'FontString' and f.__text and f.__text:find('github.io/wow%-forever')", "FOOTER2")
    check(lua2.eval("FOOTER2[1].__text") == "Road to Forever · nobody174.github.io/wow-forever",
          "%s: no metadata API -> plain fallback line, not an error: %r" % (tag, lua2.eval("FOOTER2[1].__text")))

    # Only the legacy global exists (an older client) -> still reads the real values.
    lua3 = new_runtime(templates)
    lua3.execute("C_AddOns = nil")
    lua3.execute("TEST.fire('ADDON_LOADED', 'RoadToForever') TEST.fire('PLAYER_LOGIN') R2F.MainWindow.Show('home')")
    find_frames(lua3, "f.__kind == 'FontString' and f.__text and f.__text:find('github.io/wow%-forever')", "FOOTER3")
    check(lua3.eval("FOOTER3[1].__text") ==
          "Road to Forever v0.10.1 · by nobody174 · nobody174.github.io/wow-forever",
          "%s: legacy-only GetAddOnMetadata still reads the real values: %r" % (tag, lua3.eval("FOOTER3[1].__text")))

    # ---- Macro Book reparented: refresh, tabs, drag, tooltip, paging, menu ------
    lua.execute("R2F.MainWindow.SelectTab('home') R2F.MacroBook.Refresh()")
    find_frames(lua, "f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton", "SLOTS")
    check(lua.eval("#SLOTS") == 18 and lua.eval("SLOTS[1].__parent.__parent:GetName()") == win,
          "the book's 18 slots live in a page of the main window")
    check(lua.eval("R2F.MacroBook.IsShown()") is False, "book not 'shown' while Home is the tab")
    lua.execute("R2F.MacroBook.ShowSection('WARRIOR', 'General')")
    check(MW.CurrentTab() == "macros" and lua.eval("R2F.MacroBook.IsShown()") is True, "ShowSection opens the Macros tab")
    general = [r for r in fx["everything"]["records"] if r["class"] == "WARRIOR" and r["section"] == "General"]
    check(lua.eval("SLOTS[1].entry.id") == general[0]["id"], "book shows the requested section after reparenting")
    lua.execute("SLOTS[1]:Fire('OnEnter')")
    lines = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(lines[0] == general[0]["name"] and lines[-1] == "Drag to an action bar.", "slot tooltip still works")
    T.cursor = None
    lua.execute("SLOTS[2]:Fire('OnDragStart')")
    check(T.cursor == lua.eval("SLOTS[2].entry.short") and T.cursor in [g["short"] for g in general],
          "dragging from the reparented book still creates + picks up")
    pages = -(-len(general) // 18)
    find_frames(lua, "f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:match('^Page ')", "PAGETEXT")
    find_frames(lua, "f.__normal and f.__normal.__tex == 'Interface\\\\Buttons\\\\UI-SpellbookIcon-NextPage-Up'", "NEXT")
    check(lua.eval("PAGETEXT[1].__text") == "Page 1 of %d" % pages, "paging text in the reparented book")
    if pages > 1:
        lua.execute("NEXT[1]:Click()")
        # Entries for spells not learned yet sort last, so page 2 is not simply the site's 19th macro.
        check(lua.eval("PAGETEXT[1].__text") == "Page 2 of %d" % pages and lua.eval("SLOTS[1].entry.id") != general[0]["id"],
              "next page works in the reparented book")
    lua.execute("SLOTS[1]:Click('RightButton')")
    find_frames(lua, "f.__kind == 'Button' and f.__text == R2F.L.MENU_REMOVE", "RM")
    menu_frame = "RM[1].__parent"
    check(lua.eval(menu_frame + ":IsShown()") is True, "slot right-click menu opens")
    lua.execute("R2F.MainWindow.Hide()")
    check(lua.eval(menu_frame + ":IsShown()") is False, "closing the main window closes the slot menu")
    check(lua.eval("R2F.MacroBook.IsShown()") is False, "book is not 'shown' with the window closed")
    lua.execute("R2F.MacroBook.Toggle()")
    check(lua.eval("R2F.MacroBook.IsShown()") is True and MW.CurrentTab() == "macros", "MacroBook.Toggle opens the Macros tab")
    lua.execute("R2F.MacroBook.Toggle()")
    check(MW.IsShown() is False, "MacroBook.Toggle on the Macros tab closes the window")
    # Refresh while hidden must not touch anything (no error, nothing shown).
    for ev in ("UPDATE_MACROS", "ACTIONBAR_SLOT_CHANGED", "LEARNED_SPELL_IN_TAB", "PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED"):
        T.fire(ev)
    T.runTimers()
    check(MW.IsShown() is False, "events with the window closed don't open it")


def test_minimap_libdbicon(fx):
    """Step 6: when another addon has loaded LibDataBroker + LibDBIcon, use that copy (6.10)."""
    lua = new_runtime()
    T = lua.eval("TEST")
    lua.execute("""
      DBI = { calls = {} }
      LDB = { objects = {} }
      function LDB:NewDataObject(name, obj) self.objects[name] = obj return obj end
      for _, m in ipairs({ 'Register', 'Show', 'Hide', 'Lock', 'Unlock' }) do
        DBI[m] = function(self, name, a, b)
          table.insert(self.calls, m .. ':' .. name)
          if m == 'Register' then self.obj, self.db = a, b end
        end
      end
      LibStub = { GetLibrary = function(self, major, silent)
        if major == 'LibDataBroker-1.1' then return LDB end
        if major == 'LibDBIcon-1.0' then return DBI end
      end }""")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    check(lua.eval("R2F.Minimap.backend") == "libdbicon", "LibDBIcon from another addon -> used")
    check(lua.eval("DBI.calls[1]") == "Register:RoadToForever" and lua.eval("DBI.db == R2FDB.minimap"),
          "Register gets R2FDB.minimap as-is (6.3/6.9)")
    check(lua.eval("R2FMinimapButton") is None, "no second, own button")
    obj = lua.eval("LDB.objects.RoadToForever")
    check(obj.type == "launcher" and obj.icon in ("Interface\\AddOns\\RoadToForever\\media\\logo64", "Interface\\AddOns\\RoadToForever\\media\\logo64dot"), "LDB launcher object")
    lua.execute("DBI.calls = {} R2FDB.minimap.hide = true R2FDB.minimap.lock = true R2F.Minimap.Apply()")
    check(lua_table_to_list(lua.eval("DBI.calls")) == ["Hide:RoadToForever", "Lock:RoadToForever"], "Apply -> Hide + Lock")
    lua.execute("DBI.calls = {} R2FDB.minimap.hide = false R2FDB.minimap.lock = false R2F.Minimap.Apply()")
    check(lua_table_to_list(lua.eval("DBI.calls")) == ["Show:RoadToForever", "Unlock:RoadToForever"], "Apply -> Show + Unlock")
    lua.execute("LDB.objects.RoadToForever.OnClick(UIParent, 'LeftButton')")
    check(lua.eval("R2F.MainWindow.IsShown()") is True, "LDB OnClick left = open the main window")
    lua.execute("LDB.objects.RoadToForever.OnClick(UIParent, 'RightButton')")
    check(lua.eval("TEST.menu ~= nil and #TEST.menu == 4"), "LDB OnClick right = the menu")
    lua.execute("GameTooltip:SetOwner() LDB.objects.RoadToForever.OnTooltipShow(GameTooltip)")
    check(lua_table_to_list(lua.eval("GameTooltip.lines"))[0] == "Road to Forever", "LDB tooltip filled by FillTooltip")

    # A broken copy (Register errors) -> our own button instead, no error.
    lua2 = new_runtime()
    lua2.execute("LibStub = { GetLibrary = function(_, major) return { NewDataObject = function() return {} end,"
                 " Register = function() error('old copy') end } end }")
    lua2.eval("TEST").fire("ADDON_LOADED", "RoadToForever")
    lua2.eval("TEST").fire("PLAYER_LOGIN")
    check(lua2.eval("R2F.Minimap.backend") == "own" and lua2.eval("R2FMinimapButton ~= nil"),
          "broken LibDBIcon copy -> falls back to our own button")
    # lastTab survives a reload: saved data from an earlier session decides /r2f's tab.
    lua4 = new_runtime()
    lua4.execute("R2FDB = { settings = { shellRev = 2, lastTab = 'talents', windowPos = { 'TOPLEFT', 'TOPLEFT', 30, -40 } } }")
    lua4.eval("TEST").fire("ADDON_LOADED", "RoadToForever")
    lua4.eval("TEST").fire("PLAYER_LOGIN")
    lua4.execute("SlashCmdList.R2F('')")
    check(lua4.eval("R2F.MainWindow.CurrentTab()") == "talents", "after a reload /r2f opens the saved last tab")
    pt = lua_table_to_list(lua4.eval("R2FMain.__point"))
    check(pt[0] == "TOPLEFT" and pt[3:] == [30, -40], "main window opens at the saved windowPos: %s" % pt)
    # No Minimap frame at all -> no button, no error.
    lua3 = new_runtime()
    lua3.execute("Minimap = nil")
    lua3.eval("TEST").fire("ADDON_LOADED", "RoadToForever")
    lua3.eval("TEST").fire("PLAYER_LOGIN")
    check(lua3.eval("R2F.Minimap.backend") == "none", "no Minimap frame -> no button, no error")
    lua3.execute("R2F.Minimap.Apply() SlashCmdList.R2F('minimap')")
    check(lua3.eval("R2FDB.minimap.hide") is True, "/r2f minimap still stores the setting without a button")


def test_media():
    """Step 6 logo (12.1): both TGAs exist, 32-bit with alpha, power-of-two, transparent outside the circle."""
    import struct
    check(os.path.exists(os.path.join(ROOT, "addon", "art", "logo.svg")), "addon/art/logo.svg exists")
    for size in (64, 128):
        path = os.path.join(ADDON, "media", "logo%d.tga" % size)
        check(os.path.exists(path), "media/logo%d.tga exists" % size)
        if not os.path.exists(path):
            continue
        data = open(path, "rb").read()
        id_len, cmap, kind = data[0], data[1], data[2]
        w, h = struct.unpack("<HH", data[12:16])
        bpp, desc = data[16], data[17]
        check(kind in (2, 10) and cmap == 0, "logo%d: true-color TGA (plain or RLE)" % size)
        check((w, h) == (size, size) and size & (size - 1) == 0, "logo%d: %dx%d, power of two" % (size, w, h))
        check(bpp == 32 and desc & 0x0F == 8, "logo%d: 32 bpp with 8 alpha bits" % size)
        from PIL import Image
        img = Image.open(path).convert("RGBA")
        check(img.size == (w, h), "logo%d: full pixel data" % size)
        alpha = lambda x, y: img.getpixel((x, y))[3]
        check(all(alpha(x, y) == 0 for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))),
              "logo%d: transparent corners" % size)
        check(alpha(w // 2, h // 2) == 255, "logo%d: opaque centre" % size)
    check(not os.path.exists(os.path.join(ADDON, "libs")), "no libs folder shipped (6.10: nothing vendored)")
    # A lone backslash before a letter in a Lua string is silently dropped by Lua 5.1 ("Interface\Icons" with one
    # backslash becomes "InterfaceIcons", a missing texture). Every path must use "\\".
    bad = []
    for root, _, files in os.walk(ADDON):
        for fn in files:
            if fn.endswith(".lua"):
                with open(os.path.join(root, fn), encoding="utf-8") as fh:
                    for no, line in enumerate(fh, 1):
                        code = line.split("--", 1)[0]
                        for lit in re.findall(r'"((?:[^"\\]|\\.)*)"', code):
                            if any(c not in "abfnrtv\\\"'0123456789" for c in re.findall(r"\\(.)", lit)):
                                bad.append("%s:%d" % (fn, no))
    check(bad == [], "no single-backslash escapes in Lua strings (paths need \\\\): %s" % bad)


TALENT_FIXTURE = os.path.join(HERE, "talent_fixture.json")
SITE_TALENTS = "https://nobody174.github.io/wow-forever/talents.html#"


def ref_talent_hash(text):
    """Third, independent implementation of the 13.3 hash (Python), on UTF-8 bytes."""
    h = 5381
    for b in text.encode("utf-8"):
        h = (h * 33 + b) % 2**32
    v, out = h % 36**4, ""
    for _ in range(4):
        out = "0123456789abcdefghijklmnopqrstuvwxyz"[v % 36] + out
        v //= 36
    return out


def talent_js(fixture_path=TALENT_FIXTURE):
    """Run the real talentcalc.js (Node) on a talent fixture."""
    out = subprocess.run(["node", os.path.join(HERE, "talent_link_check.js"), fixture_path],
                         capture_output=True, check=True, cwd=ROOT)
    return json.loads(out.stdout.decode("utf-8"))


def set_game_talents(lua, raw, tree_ids, ranks, order="name"):
    """Fill the fake client's talents (C_Traits view, wow_stubs.lua) from
    Wowhead-format data: one pane per tree id, talents in a client order that
    is NOT row/col (by name, or reversed). A tree with no talents can only be
    expressed with one trait tree per pane (an empty pane has no position to
    be found by in a single tree; a real tree never has one), so then the
    stub's "perPane" layout is used, otherwise the real single-tree one."""
    lua.execute("TEST.talentTabs = {}")
    empty = any(not (raw.get(str(tid)) or {}) for tid in tree_ids)
    lua.execute("TEST.traitLayout = %r" % ("perPane" if empty else "single"))
    add = lua.eval("function(t, n, tier, col, rank, mx, ptier, pcol) TEST.talentTabs[t] = TEST.talentTabs[t] or {}"
                   " table.insert(TEST.talentTabs[t], { name = n, tier = tier, column = col, rank = rank, maxRank = mx,"
                   " prereq = ptier and { ptier, pcol } or nil }) end")
    for t, tid in enumerate(tree_ids, start=1):
        lua.execute("TEST.talentTabs[%d] = {}" % t)
        tree = raw.get(str(tid)) or {}
        by_id = {x["id"]: x for x in tree.values()}
        talents = list(tree.values())
        talents.sort(key=lambda x: x["name"], reverse=(order == "reverse"))
        for x in talents:
            # Step 10: Wowhead's requires[{id}] -> the prerequisite's tier/column
            # (GetTalentPrereqs and the fake server's rule).
            req = by_id.get((x.get("requires") or [{}])[0].get("id"))
            add(t, x["name"], x["row"] + 1, x["col"] + 1, ranks.get(x["name"], 0), len(x["ranks"]),
                req and req["row"] + 1, req and req["col"] + 1)


def use_fixture_data(lua, raw, cls="warrior"):
    """Replace the addon's bundled trees for `cls` with the small test fixture (Wowhead's format), so the sandbox board,
    the ~hash and the link digits match the fake game's talents."""
    sys.path.insert(0, os.path.join(ROOT, "addon", "tools"))
    import gen_talent_data as G
    entry = [c for c in G.CLASSES if c[0] == cls][0]
    lua.execute("R2F.TalentData.classes.%s = { token = %r, trees = {\n%s\n} }"
                % (cls, entry[1], "\n".join(G.trees_lua(raw, entry[2]))))


def test_talents(templates):
    """Step 8: Talents.lua (read, encode, ~hash, Copy my build) cross-checked
    against the real talentcalc.js on the same fixture (ADDON_PLAN 13.3)."""
    tag = "templates" if templates else "fallbacks"
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    raw = fxt["talents"]
    js = talent_js()
    lua = new_runtime(templates)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    TL = lua.eval("R2F.Talents")
    read = lua.eval("function() return R2F.Talents.ReadTrees() end")

    # ---- 13.10: talents come from C_Traits, nothing is loaded on demand ------
    # (13.9 force-loaded Blizzard_TalentUI; on WoW Forever that answers
    # false, "MISSING" and the Classic globals never appear.)
    set_game_talents(lua, raw, js["classes"]["warrior"], {})
    T.loadAddOnCalls = lua.table()
    trees = read()
    check(trees is not None and len(trees) == 3, "%s: ReadTrees() reads 3 panes from C_Traits on the first call" % tag)
    check(len(lua_table_to_list(T.loadAddOnCalls)) == 0, "%s: ReadTrees() never calls LoadAddOn" % tag)
    check(lua.eval("GetNumTalentTabs == nil and GetNumTalents == nil") is True,
          "%s: the fake client has no Classic tab API at all (like WoW Forever)" % tag)
    check(lua.eval("select(2, LoadAddOn('Blizzard_TalentUI'))") == "MISSING",
          "%s: the fake client answers Blizzard_TalentUI with MISSING, like the real one" % tag)
    # Config not ready yet (right after login): nil, then fine once it is.
    T.traitsReady = False
    check(read() is None, "%s: no combat config yet -> ReadTrees() nil, no error" % tag)
    T.traitsReady = True
    check(read() is not None, "%s: config ready -> ReadTrees() works" % tag)
    # Each missing / failing piece of the chain: nil, never a Lua error.
    for setup in ("C_Traits = nil", "C_SpecializationInfo = nil",
                  "C_SpecializationInfo.GetActiveSpecGroup = nil",
                  "C_SpecializationInfo.GetCombatConfigIDForSpecGroup = function() error('boom') end",
                  "C_Traits.GetConfigInfo = function() return nil end",
                  "C_Traits.GetConfigInfo = function() return { treeIDs = {} } end",
                  "C_Traits.GetTreeNodes = function() error('boom') end",
                  "C_Traits.GetNodeInfo = function() error('boom') end",
                  "C_Traits.GetDefinitionInfo = function() return nil end",
                  "C_Spell.GetSpellName = function() return nil end GetSpellInfo = nil"):
        lua_x = new_runtime(templates)
        lua_x.execute("TEST.fire('ADDON_LOADED', 'RoadToForever') TEST.fire('PLAYER_LOGIN')")
        set_game_talents(lua_x, raw, js["classes"]["warrior"], {})
        lua_x.execute(setup)
        check(lua_x.eval("R2F.Talents.ReadTrees()") is None, "%s: %s -> ReadTrees() nil, no error" % (tag, setup))
    # GetSpellInfo fallback when C_Spell has no GetSpellName.
    lua_x = new_runtime(templates)
    lua_x.execute("TEST.fire('ADDON_LOADED', 'RoadToForever') TEST.fire('PLAYER_LOGIN')")
    set_game_talents(lua_x, raw, js["classes"]["warrior"], {})
    lua_x.execute("C_Spell = nil GetSpellInfo = function(id) return TEST.spellNames[id] end")
    check(lua_x.eval("R2F.Talents.Hash(R2F.Talents.ReadTrees())") == js["hashes"]["warrior"],
          "%s: names via GetSpellInfo when C_Spell is missing" % tag)

    # ---- The hash: Lua == JS == Python, per class, on the same names -----------
    check(TL.HashText("") == ref_talent_hash("") == "045h", "%s: hash of '' = 5381 -> '045h'" % tag)
    for s in ("Deflection", "Ünbridled Wrath", "a,b;c", "x" * 300):
        check(TL.HashText(s) == ref_talent_hash(s), "%s: Lua HashText == Python reference for %r" % (tag, s[:20]))
    # A class with no data at all (Paladin isn't in the fixture): the site hashes
    # ";;"; the addon never makes a link from that (no talents -> can't read).
    check(TL.HashText(";;") == js["hashes"]["paladin"], "%s: empty-class hash agrees (';;')" % tag)
    for cls in ("warrior", "hunter"):
        set_game_talents(lua, raw, js["classes"][cls], {})
        lua_hash = TL.Hash(read())
        names = ";".join(",".join(x["name"] for x in sorted((raw.get(str(tid)) or {}).values(),
                                                             key=lambda x: (x["row"], x["col"])))
                         for tid in js["classes"][cls])
        check(lua_hash == js["hashes"][cls] == ref_talent_hash(names),
              "%s: %s ~hash identical in Talents.lua (%s), talentcalc.js (%s) and Python (%s)"
              % (tag, cls, lua_hash, js["hashes"][cls], ref_talent_hash(names)))
    # Client index order must not matter (the sort is what makes it link order).
    set_game_talents(lua, raw, js["classes"]["warrior"], {}, order="reverse")
    check(TL.Hash(read()) == js["hashes"]["warrior"], "%s: hash independent of GetTalentInfo index order" % tag)

    # ---- Reading: sorted by tier, then column -----------------------------------
    set_game_talents(lua, raw, js["classes"]["warrior"], {"Deflection": 5})
    trees = read()
    arms = [trees[1][i].name for i in range(1, len(trees[1]) + 1)]
    want = [x["name"] for x in sorted(raw["161"].values(), key=lambda x: (x["row"], x["col"]))]
    check(arms == want, "%s: ReadTrees sorts by tier then column: %s" % (tag, arms))
    check(len(trees) == 3 and trees[1][2].rank == 5 and trees[1][2].maxRank == 5, "%s: ranks and max ranks read" % tag)

    # ---- Encoder + full link, every scenario: hand-made == JS == Lua ------------
    for sc, jsc in zip(fxt["scenarios"], js["scenarios"]):
        lua.execute("TEST.classToken = %r" % sc["cls"].upper())
        set_game_talents(lua, raw, js["classes"][sc["cls"]], sc["ranks"])
        trees = read()
        code = TL.Encode(trees)
        body = TL.LinkBody(TL.ClassId(), trees)
        want_body = "%s/%s~%s" % (sc["cls"], sc["code"], js["hashes"][sc["cls"]])
        check(jsc["total"] == jsc["points"], "%s: %s: fixture build is valid on the site" % (tag, sc["name"]))
        check(code == sc["code"], "%s: %s: Lua code %r == hand-worked %r" % (tag, sc["name"], code, sc["code"]))
        check(body == jsc["link"] == want_body, "%s: %s: Lua link %r == talentcalc.js link %r" % (tag, sc["name"], body, jsc["link"]))
        check(jsc["reread"] == jsc["rereadBare"] == jsc["rereadSetCode"] == jsc["encode"],
              "%s: %s: site reads the link with and without ~hash to the same build" % (tag, sc["name"]))
        check(TL.MyBuildLink() == SITE_TALENTS + body, "%s: %s: full link = site URL + body" % (tag, sc["name"]))
    lua.execute("TEST.classToken = nil")
    check(TL.SITE_URL == SITE_TALENTS, "%s: SITE_URL" % tag)
    check(js["clean"] == {"05302": "05302", "05302~abcd": "05302", "--53041~0000": "--53041", "~abcd": "",
                          "": "", "3-0502~": "3-0502", "a~b~c": "a"}, "%s: cleanCode drops everything from ~" % tag)
    want_read = {"35~111": "warrior/35", "35~111-5": "warrior/35", "--53041~1z9k": "warrior/--53041", "3-0502~00": "warrior/3-0502"}
    for k, v in want_read.items():
        check(js["readHashed"][k] == [v, v], "%s: site reads %r as %r (got %s)" % (tag, k, v, js["readHashed"][k]))
    check(js["hashForBefore"] == "" and js["hashForAfterMount"] == js["hashes"]["warrior"]
          and js["hashForUnknownClass"] == "", "%s: hashFor only once data is loaded" % tag)

    # ---- The hash catches what it's for -------------------------------------------
    base = js["hashes"]["warrior"]
    def variant(mutate):
        r = json.loads(json.dumps(raw))
        mutate(r)
        set_game_talents(lua, r, js["classes"]["warrior"], {})
        return TL.Hash(read())
    check(variant(lambda r: r["161"]["3"].update(name="Deflectio")) != base, "%s: renamed talent -> different hash" % tag)
    check(variant(lambda r: r["163"].pop("33")) != base, "%s: missing talent (like Crusade) -> different hash" % tag)
    check(variant(lambda r: (r["161"]["9"].update(col=2), r["161"]["7"].update(col=0))) != base,
          "%s: two talents swapped -> different hash" % tag)
    set_game_talents(lua, raw, [163, 164, 161], {})
    check(TL.Hash(read()) != base, "%s: tabs in another order -> different hash" % tag)
    r2 = json.loads(json.dumps(raw))
    r2["163"]["33"]["row"] = 3   # Improved Bloodrage moves below Iron Will: same names, new link order
    set_game_talents(lua, r2, js["classes"]["warrior"], {})
    check(TL.Hash(read()) != base, "%s: talent moved to another tier -> different hash" % tag)

    # ---- Copy my build: /r2f copybuild, popup with the link selected ------------
    set_game_talents(lua, raw, js["classes"]["warrior"], fxt["scenarios"][1]["ranks"])
    link = SITE_TALENTS + "warrior/%s~%s" % (fxt["scenarios"][1]["code"], base)
    T.calls = lua.table()
    lua.execute("SlashCmdList.R2F('copybuild')")
    check(lua.eval("R2FCopy ~= nil and R2FCopy:IsShown()") is True, "%s: /r2f copybuild opens the copy box" % tag)
    check(lua.eval("R2FCopy.edit:GetText()") == link, "%s: copy box holds the link: %r" % (tag, lua.eval("R2FCopy.edit:GetText()")))
    check(lua.eval("R2FCopy.hint.__text") == lua.eval("R2F.L.TALENT_COPY_HINT")
          == "Press Ctrl+C, then paste it in your browser or Discord.", "%s: copy hint per 13.4" % tag)
    # Typing into the box puts the link back (the copy box's own rule).
    lua.execute("R2FCopy.edit.__text = 'x' R2FCopy.edit.__scripts.OnTextChanged(R2FCopy.edit, true)")
    check(lua.eval("R2FCopy.edit:GetText()") == link, "%s: typing can't change the link" % tag)
    # Read-only: works in combat, no macro or talent writes at all.
    lua.execute("R2FCopy:Hide()")
    T.combat = True
    T.fire("PLAYER_REGEN_DISABLED")
    got = lua.eval("R2F.Talents.CopyMyBuild()")
    check(got == link and lua.eval("R2FCopy:IsShown()") is True, "%s: Copy my build works in combat (read-only)" % tag)
    check(len(lua_table_to_list(T.calls)) == 0, "%s: Copy my build makes no macro API calls" % tag)
    T.combat = False
    T.fire("PLAYER_REGEN_ENABLED")
    # The macro book's Copy text still gets its own hint afterwards.
    lua.execute("R2F.UI.ShowCopy('/cast x')")
    check(lua.eval("R2FCopy.hint.__text") == lua.eval("R2F.L.COPY_HINT"), "%s: default copy hint restored for Copy text" % tag)
    lua.execute("R2FCopy:Hide()")
    # No talent data yet / no talent API: a chat line, no popup, no error.
    lua.execute("TEST.talentTabs = {} TEST.chat = {}")
    check(lua.eval("R2F.Talents.CopyMyBuild()") is None and lua.eval("R2FCopy:IsShown()") is False
          and any(lua.eval("R2F.L.TALENT_READ_FAILED") in c for c in chat_lines(lua)),
          "%s: no talent tabs -> chat line, no popup" % tag)
    lua.execute("TEST.talentTabs = { {}, {}, {} }")
    check(lua.eval("R2F.Talents.CopyMyBuild()") is None and lua.eval("R2FCopy:IsShown()") is False,
          "%s: tabs without talents (data not loaded) -> no link" % tag)
    lua.execute("C_Traits = nil")
    check(lua.eval("R2F.Talents.CopyMyBuild()") is None, "%s: no talent API (C_Traits) -> nil, no error" % tag)
    help_lines = lua_table_to_list(lua.eval("R2F.L.HELP_LINES"))
    check(any(h.startswith("/r2f copybuild") for h in help_lines), "%s: help lists /r2f copybuild" % tag)


def lua_states(plan):
    """{talent name: (state, planned, now, later)} from a Talents.Plan result."""
    out = {}
    for t in range(1, len(plan.trees) + 1):
        tree = plan.trees[t]
        for k in range(1, len(tree.talents) + 1):
            e = tree.talents[k]
            out[e.name] = (e.state, e.planned, e.now, e.later)
    return out


def test_talent_preview(templates):
    """Step 9: link parsing (13.2), the ~hash check on import (13.3), sanity
    checks, the plan/summary (13.4) and the Talents tab UI. Links come from the
    REAL talentcalc.js (Node) on the step-8 fixture, so parsing is checked
    against what the site actually hands out, and the hash compared is step 8's
    unchanged Talents.Hash."""
    tag = "templates" if templates else "fallbacks"
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    raw = fxt["talents"]
    js = talent_js()
    lua = new_runtime(templates)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    use_fixture_data(lua, raw, "warrior")
    TL = lua.eval("R2F.Talents")
    L = lua.eval("R2F.L")
    parse = lua.eval("function(s) return R2F.Talents.ParseLink(s) end")
    prev = lua.eval("function(s) return R2F.Talents.Preview(s) end")
    W = js["classes"]["warrior"]
    wh = js["hashes"]["warrior"]
    lua.execute("TEST.tabNames = { 'Arms', 'Fury', 'Protection' }")

    def game(ranks, points, cls="warrior"):
        lua.execute("TEST.classToken = %r" % cls.upper())
        set_game_talents(lua, raw, js["classes"][cls], ranks)
        T.talentPoints = points

    # ---- 13.2: the four accepted forms (+ what a paste can add) -------------
    def parsed(s):
        r = parse(s)
        if r is None:
            return None
        return (r["class"], r.code, r.hash, lua_table_to_list(r.codes))
    forms = {
        SITE_TALENTS + "warrior/05302~" + wh: ("warrior", "05302", wh, ["05302"]),
        "talents.html#warrior/3-0502~" + wh: ("warrior", "3-0502", wh, ["3", "0502"]),
        "#warrior/--53041": ("warrior", "--53041", None, ["", "", "53041"]),
        "warrior/05302": ("warrior", "05302", None, ["05302"]),
        "  <%sWarrior/05302~%s>  " % (SITE_TALENTS, wh.upper()): ("warrior", "05302", wh, ["05302"]),
        "warrior/": ("warrior", "", None, [""]),
        "warrior/~" + wh: ("warrior", "", wh, [""]),
        "warrior/3-0502~": ("warrior", "3-0502", None, ["3", "0502"]),
        "druid/5": ("druid", "5", None, ["5"]),
    }
    for s, want in forms.items():
        check(parsed(s) == want, "%s: ParseLink(%r) = %s, want %s" % (tag, s, parsed(s), want))
    for s in ("", "   ", "hello", "warrior", "foo/123", "warrior/32a", "warrior/32~ab~c", "warrior/3 2",
              "https://nobody174.github.io/wow-forever/talents.html", "https://github.io/x"):
        check(parse(s) is None, "%s: ParseLink(%r) refused" % (tag, s))
    check(parse(None) is None and lua.eval("R2F.Talents.ParseLink(42)") is None, "%s: non-string -> nil" % tag)
    # Every link the real site makes, bare and as a full URL, parses back to it.
    for jsc in js["scenarios"]:
        cls, rest = jsc["link"].split("/", 1)
        code, h = rest.split("~")
        for s in (jsc["link"], SITE_TALENTS + jsc["link"], "talents.html#" + jsc["link"], "#" + jsc["link"]):
            p = parsed(s)
            check(p is not None and p[:3] == (cls, code, h), "%s: site link %r parses to (%s, %s, %s): %s"
                  % (tag, s, cls, code, h, p))

    # ---- Class must match (13.2) -------------------------------------------------
    game({}, 10)
    r = prev("paladin/5~abcd")
    check(r.error == "This is a Paladin build. You're playing a Warrior." and r.plan is None,
          "%s: wrong class -> 13.2's message exactly: %r" % (tag, r.error))
    game({}, 10, cls="hunter")
    r = prev(SITE_TALENTS + "warrior/05302~" + wh)
    check(r.error == "This is a Warrior build. You're playing a Hunter.", "%s: wrong class (hunter): %r" % (tag, r.error))
    r = prev("not a link")
    check(r.error == L.TALENT_BAD_LINK and r.plan is None, "%s: junk -> bad-link message" % tag)

    # ---- Decoding == the site's encoding: each real site link previews as its build
    for sc, jsc in zip(fxt["scenarios"], js["scenarios"]):
        game({}, 51, cls=sc["cls"])
        r = prev(SITE_TALENTS + jsc["link"])
        got = {n: v[1] for n, v in lua_states(r.plan).items() if v[1]} if r.plan else None
        check(r.error is None and r.caution is None and got == sc["ranks"],
              "%s: %s: site link previews as exactly its build: %s (error %s)" % (tag, sc["name"], got, r.error))
        # The same character after learning it: nothing left to do.
        game(sc["ranks"], 0, cls=sc["cls"])
        r = prev(jsc["link"])
        want = L.TALENT_SUMMARY_EMPTY if not sc["ranks"] else L.TALENT_SUMMARY_DONE
        check(r.plan is not None and r.plan.summary == want and r.plan.learnable is False,
              "%s: %s: own build -> %r: %r" % (tag, sc["name"], want, r.plan and r.plan.summary))
    # Client index order doesn't matter (ReadTrees' sort is reused, not redone).
    lua.execute("TEST.classToken = 'WARRIOR'")
    set_game_talents(lua, raw, W, {}, order="reverse")
    T.talentPoints = 51
    r = prev("warrior/05302~" + wh)
    check({n: v[1] for n, v in lua_states(r.plan).items() if v[1]} == fxt["scenarios"][1]["ranks"],
          "%s: mapping independent of GetTalentInfo index order" % tag)

    # ---- 13.3: the ~hash on import -----------------------------------------------
    game({}, 10)
    r = prev("warrior/05302~" + wh)
    check(r.plan is not None and r.error is None and r.caution is None, "%s: matching hash -> preview, no warning" % tag)
    r = prev("warrior/05302~zzzz")
    want_mismatch = ("This link was made with different talent trees than your game has. Nothing was learned. "
                     "Make a new link on the site or wait for the site to update.")
    check(r.error == want_mismatch and r.plan is None, "%s: different hash -> stop, 13.3's text exactly" % tag)
    # The real case: the game is missing a talent the site has (like Crusade).
    r2 = json.loads(json.dumps(raw))
    r2["163"].pop("33")
    set_game_talents(lua, r2, W, {})
    r = prev("warrior/05302~" + wh)
    check(r.error == want_mismatch and r.plan is None, "%s: game missing a talent -> site's hash refused" % tag)
    game({}, 10)
    r = prev("warrior/05302")
    check(r.error is None and r.plan is not None and r.caution == "Older link: can't check it against your talent trees.",
          "%s: no hash -> allowed with 13.3's yellow line" % tag)
    T.locale = "deDE"
    r = prev("warrior/05302~zzzz")
    check(r.error is None and r.plan is not None and r.caution == L.TALENT_HASH_LOCALE,
          "%s: non-English client: mismatch -> 'can't check' caution, not a stop (13.6/13.7)" % tag)
    r = prev("warrior/05302~" + wh)
    check(r.caution is None, "%s: non-English client with a matching hash: no caution" % tag)
    T.locale = "enGB"
    check(prev("warrior/05302~zzzz").error == want_mismatch, "%s: enGB counts as English (strict)" % tag)
    T.locale = None
    lua.execute("local g = GetLocale GetLocale = nil R2F_T = R2F.Talents.Preview('warrior/05302~zzzz') GetLocale = g")
    check(lua.eval("R2F_T.error") == want_mismatch, "%s: no GetLocale -> strict" % tag)
    lua.execute("R2F_T = nil")

    # ---- Sanity checks (always, even with a matching hash) ------------------------
    r = prev("warrior/4~" + wh)
    st = lua_states(r.plan)
    check(r.plan.kind == "conflict" and st["Improved Heroic Strike"][0] == "overmax" and r.plan.learnable is False
          and r.plan.summary == "The link puts 4 points in Improved Heroic Strike, which has only 3 ranks in your game. "
          "Make a new link on the site or wait for the site to update.",
          "%s: rank above max -> red conflict: %r" % (tag, r.plan.summary))
    r = prev("warrior/-00001~" + wh)
    check(r.plan.kind == "conflict" and r.plan.conflicts[1].kind == "nospot" and "your Fury tree" in r.plan.summary,
          "%s: point past the tree's last talent -> conflict: %r" % (tag, r.plan.summary))
    r = prev("warrior/-00000~" + wh)
    check(r.plan.kind != "conflict" and len(r.plan.conflicts) == 0, "%s: zeros past the end are harmless" % tag)
    r = prev("warrior/--5-1~" + wh)
    check(r.plan.kind == "conflict" and r.plan.conflicts[1].kind == "notree", "%s: a 4th tree with points -> conflict" % tag)
    r = prev("warrior/--5--0")
    check(len(r.plan.conflicts) == 0, "%s: empty extra trees are harmless" % tag)

    # ---- The summary line (13.4), every variant ----------------------------------
    prot21 = "warrior/--55155~" + wh            # 5+5+1+5+5 = 21 in Protection
    game({}, 21)
    r = prev(prot21)
    check(r.plan.summary == "This build uses 21 points. You have 21 free. All 21 will be learned."
          and r.plan.kind == "all" and r.plan.learnable is True, "%s: summary 'all' = 13.4 exactly: %r" % (tag, r.plan.summary))
    game({}, 16)
    r = prev(prot21)
    check(r.plan.summary == "This build uses 21 points. You have 16 free: 16 will be learned now, 5 later."
          and r.plan.kind == "partial", "%s: summary 'partial' = 13.4 exactly: %r" % (tag, r.plan.summary))
    game({"Improved Rend": 2}, 21)
    r = prev(prot21)
    check(r.plan.summary == "You already have 2 points in Improved Rend, which this build doesn't use. "
          "Reset your talents at a trainer first." and r.plan.kind == "conflict" and r.plan.learnable is False,
          "%s: summary 'conflict' = 13.4 exactly: %r" % (tag, r.plan.summary))
    game({}, 0)
    r = prev(prot21)
    check(r.plan.summary == "No free talent points." and r.plan.learnable is False, "%s: summary 'no free points'" % tag)
    game({"Shield Specialization": 5}, 0)
    check(prev(prot21).plan.summary == "No free talent points.", "%s: no free points, part learned" % tag)
    game({"Deflection": 5}, 2)
    r = prev("warrior/03302~" + wh)
    check(r.plan.summary == "You have 5 points in Deflection, but this build only uses 3. Reset your talents at a trainer first.",
          "%s: conflict, fewer points than you have: %r" % (tag, r.plan.summary))
    game({"Deflection": 5}, 5)
    r = prev("warrior/05302~" + wh)
    check(r.plan.summary == "This build uses 10 points, 5 of them already learned. You have 5 free. All 5 will be learned.",
          "%s: part of the build already learned: %r" % (tag, r.plan.summary))
    game({"Deflection": 5}, 3)
    check(prev("warrior/05302~" + wh).plan.summary
          == "This build uses 10 points, 5 of them already learned. You have 3 free: 3 will be learned now, 2 later.",
          "%s: part learned + not enough points" % tag)
    game({}, 4)
    check(prev("warrior/1~" + wh).plan.summary == "This build uses 1 point. You have 4 free. It will be learned.",
          "%s: singular wording" % tag)
    check(prev("warrior/~" + wh).plan.summary == "This link has no talent points in it.", "%s: empty build" % tag)
    # Several conflicts: a link problem is named before your own extra points.
    game({"Deflection": 1}, 10)
    r = prev("warrior/4000000002~" + wh)   # IHS 4 > max 3, a 10th Arms talent, Deflection unused
    check(len(r.plan.conflicts) == 3 and r.plan.conflicts[1].kind == "overmax"
          and r.plan.conflicts[3].kind == "unused", "%s: link problems listed first" % tag)

    # ---- Per-talent states (the mini trees) -------------------------------------
    # Game: Improved Heroic Strike 2 (not in build), Deflection 5 (= build),
    # Improved Charge 1 (build 2). Build "05302" + Charge 2 + Fury Cruelty 5,
    # 4 free points: learning order = tier 1 (Arms Rend 3, Fury Cruelty...).
    game({"Improved Heroic Strike": 2, "Deflection": 5, "Improved Charge": 1}, 4)
    r = prev("warrior/05322-05~" + wh)
    st = lua_states(r.plan)
    check(st["Improved Heroic Strike"][0] == "conflict", "%s: points the build doesn't use -> conflict" % tag)
    check(st["Deflection"][0] == "learned", "%s: already learned -> learned" % tag)
    # Tier 1 first: Rend (Arms, col 3) 3, then Cruelty (Fury, col 3) gets 1 of 5.
    check(st["Improved Rend"][:4] == ("now", 3, 3, 0), "%s: Improved Rend all now: %s" % (tag, st["Improved Rend"]))
    check(st["Cruelty"][:4] == ("now", 5, 1, 4), "%s: Cruelty part now, part later: %s" % (tag, st["Cruelty"]))
    check(st["Improved Charge"][:4] == ("later", 2, 0, 1) and st["Tactical Mastery"][:4] == ("later", 2, 0, 2),
          "%s: tier 2 waits (no points left): %s %s" % (tag, st["Improved Charge"], st["Tactical Mastery"]))
    check(st["Booming Voice"][0] == "off" and st["Iron Will"][0] == "off", "%s: not in build -> off" % tag)
    check((r.plan.trees[1].current, r.plan.trees[1].planned, r.plan.trees[2].planned) == (8, 12, 5),
          "%s: tree current -> planned counts" % tag)
    order = lua.eval("function(p) local o = {} for i, e in ipairs(R2F.Talents.LearnOrder(p)) do o[i] = e.name end return o end")
    check(lua_table_to_list(order(r.plan)) == ["Improved Rend", "Cruelty", "Improved Charge", "Tactical Mastery"],
          "%s: learning order tier, then tree, then column (13.5)" % tag)

    # ---- Tree names (GetTalentTabInfo's shapes) -----------------------------------
    names = lambda: [lua.eval("R2F.Talents.TreeName(%d)" % i) for i in (1, 2, 3)]
    check(names() == ["Arms", "Fury", "Protection"], "%s: tree names, Classic shape" % tag)
    T.tabInfoShape = "new"
    check(names() == ["Arms", "Fury", "Protection"], "%s: tree names, id-first shape" % tag)
    T.tabInfoShape = "error"
    check(names() == ["Arms", "Fury", "Protection"], "%s: GetTalentTabInfo error -> our own tree names (15.2)" % tag)
    T.tabInfoShape = None
    lua.execute("R2F_G = GetTalentTabInfo GetTalentTabInfo = nil")
    check(names() == ["Arms", "Fury", "Protection"], "%s: no GetTalentTabInfo -> our own tree names (15.2)" % tag)
    check(lua.eval("R2F.Talents.TreeName(1, 'NOPE')") == "Tree 1", "%s: unknown class -> Tree N" % tag)
    lua.execute("GetTalentTabInfo = R2F_G R2F_G = nil")

    # ---- The Talents tab (sandbox board) ----------------------------------------------
    T.calls = lua.table()
    T.talentWrites = 0
    game({"Improved Heroic Strike": 2, "Deflection": 5, "Improved Charge": 1}, 4)
    lua.execute("R2F.MainWindow.Show('talents')")
    P = lua.eval("R2F.TalentPanel")
    edit = "R2FTalentLink" if templates else "R2FTalentLinkPlain"
    check(lua.eval("%s ~= nil" % edit) is True, "%s: link box %s (template chain)" % (tag, edit))
    find_frames(lua, "f.__kind == 'Button' and f.__text ~= nil and f.__text ~= ''", "TBTN")
    btn = {}
    for i in range(1, lua.eval("#TBTN") + 1):
        btn[lua.eval("TBTN[%d].__text" % i)] = "TBTN[%d]" % i
    for label in ("Load", "Copy link", "Learn this build", "Reset", "Loadouts", "Recommended", "Share"):
        check(label in btn, "%s: Talents tab has %r" % (tag, label))
    check("Preview" not in btn and "Copy my build" not in btn, "%s: the old Preview / Copy my build buttons are gone" % tag)
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.TALENT_LINK_PLACEHOLDER:format('warrior')", "PH")
    check(lua.eval("#PH") == 1 and lua.eval("PH[1].__shown") is True, "%s: placeholder talents.html#warrior/... shown" % tag)
    check(lua.eval(btn["Learn this build"] + ".__enabled") is False, "%s: empty board: Learn disabled" % tag)
    c = lambda t, row, col: "R2F.TalentPanel.Cell(%d, %d, %d)" % (t, row, col)
    # The board is a sandbox: your real talents (Deflection 5 ...) are NOT shown on it.
    check(lua.eval(c(1, 1, 2) + ".__shown") is True and lua.eval(c(1, 1, 2) + ".badge.__shown") is False,
          "%s: the board starts empty, your real talents are not mirrored" % tag)
    check(lua.eval(c(2, 3, 1) + ".__shown") is False, "%s: empty grid cells hidden" % tag)
    check(lua.eval("R2F.TalentPanel.Class()") == "warrior", "%s: the board starts on your own class" % tag)
    total = "R2F.TalentCalc.Total(R2F.TalentPanel.Calc())"
    # Click: +1, right-click -1.
    lua.execute(c(1, 1, 2) + ".__scripts.OnClick(" + c(1, 1, 2) + ", 'LeftButton')")
    check(lua.eval(c(1, 1, 2) + ".rank.__text") == "1" and lua.eval(total) == 1, "%s: left-click adds a point" % tag)
    find_frames(lua, "f.__kind == 'FontString' and tostring(f.__text):find('1 spent, 50 left') ~= nil", "SUM1")
    check(lua.eval("#SUM1") == 1, "%s: summary counts the sandbox points" % tag)
    lua.execute(c(1, 1, 2) + ".__scripts.OnClick(" + c(1, 1, 2) + ", 'RightButton')")
    check(lua.eval(total) == 0, "%s: right-click takes it away" % tag)
    check(lua.eval("TEST.talentWrites") == 0, "%s: clicking never touches your real talents" % tag)
    # Tooltip: our own text (any class), name + rank.
    lua.execute(c(1, 1, 2) + ":Fire('OnEnter')")
    lines = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(lines[0] == "Deflection" and "Rank 0 / 5" in lines, "%s: tooltip: name and rank: %s" % (tag, lines))
    check(lua.eval("GameTooltip.spellArgs") is None, "%s: tooltip does not need the game's spell data" % tag)
    # Load a link built on the site (same hash as the fixture's trees).
    game({}, 21)
    lua.execute("%s:SetText(%r) %s.__scripts.OnEnterPressed(%s)" % (edit, prot21, edit, edit))
    check(lua.eval(total) == 21, "%s: Enter loads the link onto the board (21 points)" % tag)
    res = P.Result()
    check(res.plan.learnable is True and lua.eval(btn["Learn this build"] + ".__enabled") is True,
          "%s: learnable build -> Learn this build enabled" % tag)
    find_frames(lua, "f.__kind == 'FontString' and f.__text == 'This build uses 21 points. You have 21 free. All 21 will be learned.'", "S21")
    check(lua.eval("#S21") == 1 and lua.eval("S21[1].__color[1] == R2F.Theme.Role(R2F.Theme.Get(), 'body')[1]") is True
          and lua.eval("S21[1].__color[2] == R2F.Theme.Role(R2F.Theme.Get(), 'body')[2]") is True,
          "%s: learn line is white when there is no conflict" % tag)
    lua.execute(btn["Learn this build"] + ".__scripts.OnEnter(%s)" % btn["Learn this build"])
    check(lua_table_to_list(lua.eval("GameTooltip.lines")) == [L.TALENT_LEARN_TIP], "%s: Learn tooltip explains it" % tag)
    # Points spent elsewhere: the learn line follows CHARACTER_POINTS_CHANGED.
    game({"Shield Specialization": 5}, 16)
    T.fire("CHARACTER_POINTS_CHANGED")
    T.runTimers()
    check(P.Result().plan.summary == "This build uses 21 points, 5 of them already learned. You have 16 free. All 16 will be learned.",
          "%s: learn line re-read on CHARACTER_POINTS_CHANGED: %r" % (tag, P.Result().plan.summary))
    # A conflict (you have points the board doesn't use): red, Learn disabled.
    game({"Deflection": 5}, 4)
    T.fire("CHARACTER_POINTS_CHANGED")
    T.runTimers()
    find_frames(lua, "f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:find('^You already have 5 points')", "CON")
    check(lua.eval("#CON") == 1 and lua.eval("CON[1].__color[2]") < 0.2 and lua.eval(btn["Learn this build"] + ".__enabled") is False,
          "%s: conflict: red line, Learn disabled" % tag)
    # Bad links: shown in red on the tab, the board is kept.
    lua.execute("%s:SetText('garbage') %s:Click()" % (edit, btn["Load"]))
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.TALENT_BAD_LINK", "BAD")
    check(lua.eval("#BAD") == 1 and lua.eval("BAD[1].__color[2]") < 0.2 and lua.eval(total) == 21,
          "%s: junk: red message, board kept" % tag)
    lua.execute("%s:SetText('warrior/--55155~zzzz') %s:Click()" % (edit, btn["Load"]))
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.TALENT_HASH_MISMATCH_SB", "ERR")
    check(lua.eval("#ERR") == 1, "%s: a link made with other trees is refused (the digits could mean other talents)" % tag)
    lua.execute("%s:SetText('warrior/9~%s') %s:Click()" % (edit, wh, btn["Load"]))
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.TALENT_LINK_INVALID", "INV")
    check(lua.eval("#INV") == 1, "%s: an invalid build (rank past the maximum) is refused" % tag)
    lua.execute("%s:SetText('warrior/--55155') %s:Click()" % (edit, btn["Load"]))
    check(lua.eval(total) == 21, "%s: an old link without a hash still loads" % tag)
    # Another class: the board switches, learning is for your own class only.
    lua.execute("R2F.TalentPanel.SelectClass('mage')")
    check(lua.eval("R2F.TalentPanel.Class()") == "mage" and lua.eval(btn["Learn this build"] + ".__enabled") is False,
          "%s: a class circle opens that class's trees; Learn is off" % tag)
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.TALENT_PREVIEW_ONLY:format('Mage')", "PO")
    check(lua.eval("#PO") == 1, "%s: other class: 'Preview only' line" % tag)
    lua.execute("R2F.TalentPanel.SelectClass('warrior')")
    # Reset empties the board, Copy link opens the copy box with the board's link.
    lua.execute(btn["Reset"] + ":Click()")
    check(lua.eval(total) == 0, "%s: Reset empties the board" % tag)
    lua.execute(btn["Copy link"] + ":Click()")
    check(lua.eval("R2FCopy:IsShown()") is True and lua.eval("R2FCopy.edit:GetText()").startswith(SITE_TALENTS + "warrior/~"),
          "%s: Copy link opens the copy box with the board's link" % tag)
    lua.execute("R2FCopy:Hide()")

    # ---- The sandbox works in combat (it is only a calculator) -----------------------
    lua.execute("R2FDB.settings.combatClose = false")
    T.combat = True
    T.fire("PLAYER_REGEN_DISABLED")
    lua.execute(c(1, 1, 2) + ".__scripts.OnClick(" + c(1, 1, 2) + ", 'LeftButton')")
    check(lua.eval(total) == 1, "%s: clicking works in combat" % tag)
    check(lua.eval(btn["Load"] + ".__enabled") is True, "%s: Load not greyed out in combat (read-only)" % tag)
    game({}, 21)
    lua.execute("%s:SetText(%r) %s:Click()" % (edit, prot21, btn["Load"]))
    check(P.Result() is not None and P.Result().plan is not None and lua.eval(btn["Learn this build"] + ".__enabled") is False,
          "%s: Load works in combat, Learn does not" % tag)
    T.combat = False
    T.fire("PLAYER_REGEN_ENABLED")
    check(lua.eval("TEST.talentWrites") == 0, "%s: the Talents tab never calls LearnTalent or the preview API" % tag)
    check(len(lua_table_to_list(T.calls)) == 0, "%s: no macro API writes from the Talents tab" % tag)
    # Tab switch lets go of the keyboard.
    lua.execute("R2F.MainWindow.SelectTab('home')")
    check(lua.eval("R2F.MainWindow.CurrentTab()") == "home", "%s: leaving the Talents tab works" % tag)

    # ---- Globals ---------------------------------------------------------------------
    new_globals = lua.eval("""(function()
      local out = {}
      for k in pairs(_G) do if not BEFORE[k] then table.insert(out, k) end end
      table.sort(out) return table.concat(out, ",") end)()""").split(",")
    test_vars = {"NS", "TBTN", "PH", "SUM1", "S21", "CON", "BAD", "ERR", "INV", "PO"}
    bad = [g for g in new_globals if g and g not in test_vars and g not in BINDING_GLOBALS
           and g not in ("SLASH_R2F1", "SLASH_R2FT1", "SLASH_R2FWAY1", "SLASH_R2FWAY2", "TomTom") and not g.startswith("R2F")]
    check(not bad, "%s: step 9 adds no globals besides R2F* frames: %s" % (tag, bad))

    # ---- The last board comes back in a new session (lastTalentLink) -------------------
    lua2 = new_runtime(templates)
    lua2.execute("R2FCharDB = { lastTalentLink = %r }" % prot21)
    T2 = lua2.eval("TEST")
    T2.fire("ADDON_LOADED", "RoadToForever")
    T2.fire("PLAYER_LOGIN")
    use_fixture_data(lua2, raw, "warrior")
    lua2.execute("TEST.tabNames = { 'Arms', 'Fury', 'Protection' }")
    set_game_talents(lua2, raw, W, {})
    T2.talentPoints = 21
    lua2.execute("R2F.MainWindow.Show('talents')")
    check(lua2.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())") == 21
          and lua2.eval("R2F.TalentPanel.Result().plan.summary") == "This build uses 21 points. You have 21 free. All 21 will be learned.",
          "%s: last board restored after a reload" % tag)
    lua2.execute("R2FCharDB.lastTalentLink = 42 R2F.Library.Init()")
    check(lua2.eval("R2FCharDB.lastTalentLink") is None, "%s: Init drops a non-string lastTalentLink" % tag)


class LearnCtx:
    """One fresh client + the Talents tab, for the step-10 learning tests."""

    def __init__(self, templates, ranks, points, link, raw, warrior, setup=None):
        self.lua = lua = new_runtime(templates)
        if setup:
            lua.execute(setup)
        self.T = T = lua.eval("TEST")
        T.fire("ADDON_LOADED", "RoadToForever")
        T.fire("PLAYER_LOGIN")
        use_fixture_data(lua, raw, "warrior")
        lua.execute("TEST.tabNames = { 'Arms', 'Fury', 'Protection' }")
        set_game_talents(lua, raw, warrior, ranks)
        T.talentPoints = points
        lua.execute("R2FDB.settings.combatClose = false R2F.MainWindow.Show('talents')")   # the tab is watched through fights
        self.edit = "R2FTalentLink" if templates else "R2FTalentLinkPlain"
        find_frames(lua, "f.__kind == 'Button' and f.__text ~= nil and f.__text ~= ''", "LBTN")
        self.btn = {}
        for i in range(1, lua.eval("#LBTN") + 1):
            self.btn.setdefault(lua.eval("LBTN[%d].__text" % i), "LBTN[%d]" % i)
        self.learn, self.cancel = self.btn["Learn this build"], self.btn["Stop"]
        self.previewb, self.copy = self.btn["Load"], self.btn["Copy link"]
        find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.TALENT_TAB_HINT", "LHINT")
        if link:
            self.preview(link)

    def preview(self, link):
        """Put a build on the board without the validity checks (the fixture tree doesn't follow the real tier rules)."""
        m = re.search(r"(\w+)/([\d-]*)", link.split("#")[-1])
        self.lua.execute("R2F.TalentPanel.SetBoardUnchecked(%r, %r)" % (m.group(1), m.group(2)))

    def ev(self, expr):
        return self.lua.eval(expr)

    def enabled(self, b):
        return self.ev(b + ".__enabled")

    def text(self, b):
        return self.ev(b + ".__text")

    def click(self, b):
        self.lua.execute(b + ":Click()")

    def popup(self):
        """Text of the confirm dialog if it's showing, else None."""
        if self.ev("R2FConfirm ~= nil and R2FConfirm:IsShown()"):
            return self.ev("R2FConfirm.text.__text")
        return None

    def accept(self):
        self.lua.execute("R2FConfirm.yes:Click()")

    def status(self):
        return self.ev("R2F.Talents.LearnStatus()")

    def calls(self):
        return [self.ev("(function() local t, i = TEST.learnCalls[%d]:match('(%%d+):(%%d+)')"
                        " return TEST.talentTabs[tonumber(t)][tonumber(i)].name end)()" % k)
                for k in range(1, self.ev("#TEST.learnCalls") + 1)]

    def rank(self, name):
        return self.ev("(function() for _, l in ipairs(TEST.talentTabs) do for _, x in ipairs(l) do "
                       "if x.name == %r then return x.rank end end end end)()" % name)

    def index_of(self, name):
        return self.ev("(function() for t, l in ipairs(TEST.talentTabs) do for i, x in ipairs(l) do "
                       "if x.name == %r then return i end end end end)()" % name)

    def chat(self):
        return chat_lines(self.lua)

    def said(self, text):
        return any(c.endswith(text) for c in self.chat())

    def status_line(self):
        n = find_frames(self.lua, "f.__kind == 'FontString' and f.__color ~= nil and type(f.__text) == 'string'"
                        " and (f.__text:find('^Stopped') or f.__text:find('^Learned') or f.__text:find('^The point')"
                        " or f.__text:find('^added'))", "LST")
        return [self.ev("LST[%d].__text" % i) for i in range(1, n + 1)]

    def combat(self, on):
        self.T.combat = on
        self.T.fire("PLAYER_REGEN_DISABLED" if on else "PLAYER_REGEN_ENABLED")


def test_talent_learning(templates):
    """Step 10: the learning engine (13.5) driven through the real Talents tab
    against a fake server (wow_stubs.lua: LearnTalent only sends; T.server()
    answers with Classic's rules and fires CHARACTER_POINTS_CHANGED)."""
    tag = "templates" if templates else "fallbacks"
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    raw = fxt["talents"]
    js = talent_js()
    W = js["classes"]["warrior"]
    wh = js["hashes"]["warrior"]
    deep = fxt["scenarios"][5]                 # Deflection 5, TM 5, AM 1, BV 5, SS 1 = 17
    link = "%swarrior/%s~%s" % (SITE_TALENTS, deep["code"], wh)
    order17 = (["Deflection"] * 5 + ["Booming Voice"] * 5 + ["Shield Specialization"]
               + ["Tactical Mastery"] * 5 + ["Anger Management"])
    ctx = lambda ranks, pts, lnk=link, setup=None: LearnCtx(templates, ranks, pts, lnk, raw, W, setup)
    STOP_COMBAT = "Stopped: you entered combat. %d of %d learned. Click Learn talents to continue."

    # ---- Order: exactly step 9's LearnOrder, expanded per point ---------------------
    c = ctx({}, 17)
    lp = c.ev("(function() local o = {} for i, p in ipairs(R2F.Talents.LearnPoints(R2F.TalentPanel.Result().plan))"
              " do o[i] = p.name .. '>' .. p.target end return o end)()")
    names = [s.split(">")[0] for s in lua_table_to_list(lp)]
    check(names == order17, "%s: learn points = tier, then tree, then column, one per point: %s" % (tag, names))
    via9 = c.ev("(function() local o = {} for _, e in ipairs(R2F.Talents.LearnOrder(R2F.TalentPanel.Result().plan))"
                " do for _ = 1, e.now do o[#o + 1] = e.name end end return o end)()")
    check(lua_table_to_list(via9) == names, "%s: the same list step 9's preview hands 'now' points from" % tag)
    # Independent Python derivation from the fixture (tier, then tab, then column).
    py = []
    for t, tid in enumerate(W, start=1):
        for x in raw[str(tid)].values():
            py += [(x["row"], t, x["col"], x["name"])] * deep["ranks"].get(x["name"], 0)
    check([p[3] for p in sorted(py)] == names, "%s: order matches an independent Python sort" % tag)
    check([s.split(">")[1] for s in lua_table_to_list(lp)][:5] == ["1", "2", "3", "4", "5"],
          "%s: targets count up per talent" % tag)

    # ---- Popup: the 13.4 text; Cancel learns nothing ----------------------------------
    check(c.enabled(c.learn) is True and c.text(c.learn) == "Learn this build", "%s: learnable -> Learn enabled" % tag)
    c.click(c.learn)
    check(c.popup() == "Learn 17 talent points? Only a trainer reset can undo this.",
          "%s: confirm popup text = 13.4: %r" % (tag, c.popup()))
    check(c.ev("R2FConfirm.yes.__text") == "Learn" and c.ev("R2FConfirm.no.__text") == "Cancel", "%s: [Learn] [Cancel]" % tag)
    c.lua.execute("R2FConfirm.no:Click()")
    check(c.ev("TEST.talentWrites") == 0 and c.status().phase == "idle", "%s: popup Cancel learns nothing" % tag)

    # ---- A full run, point by point --------------------------------------------------
    c.T.calls = c.lua.table()
    c.click(c.learn)
    c.accept()
    check(c.calls() == ["Deflection"] and c.status().phase == "learning", "%s: Learn -> exactly one point sent" % tag)
    check(c.text(c.learn) == "Learning 1 / 17" and c.enabled(c.learn) is False, "%s: label 'Learning 1 / 17'" % tag)
    check(c.enabled(c.previewb) is False and c.enabled(c.copy) is False and c.ev(c.edit + ".__enabled") is False,
          "%s: link box, Preview, Copy my build locked while learning" % tag)
    check(c.text(c.cancel) == "Stop" and c.enabled(c.cancel) is True, "%s: Cancel turns into Stop" % tag)
    first = c.ev("TEST.learnCalls[1]")
    check(first == "1:%d" % c.index_of("Deflection"), "%s: LearnTalent(tab, CLIENT index): %s" % (tag, first))
    c.T.server(1)
    check(c.calls() == ["Deflection"] * 2 and c.text(c.learn) == "Learning 2 / 17",
          "%s: next point only after the server's answer: %s" % (tag, c.text(c.learn)))
    labels = []
    while c.ev("#TEST.learnQueue") > 0:
        c.T.server(1)
        labels.append(c.text(c.learn))
    check(c.calls() == order17, "%s: the whole run sends the plan's points in order" % tag)
    check(labels[:3] == ["Learning 3 / 17", "Learning 4 / 17", "Learning 5 / 17"] and labels[-1] == "Learn this build",
          "%s: label counts up, back to 'Learn this build' at the end: %s" % (tag, labels[-3:]))
    check(all(c.rank(n) == v for n, v in deep["ranks"].items()) and c.ev("TEST.talentPoints") == 0,
          "%s: the game now has exactly the build" % tag)
    check(c.said("Learned 17 talent points.") and c.status().phase == "done", "%s: 'Learned 17 talent points.' in chat" % tag)
    check("Learned 17 talent points." in c.status_line(), "%s: done line on the tab" % tag)
    check(c.ev("R2F.TalentPanel.Cell(1, 3, 2).rank.__text") == "1", "%s: trees refreshed (Anger Management rank 1)" % tag)
    check(c.ev("R2F.TalentPanel.Result().plan.summary") == "You already have this whole build."
          and c.enabled(c.learn) is False, "%s: afterwards: whole build, Learn disabled" % tag)
    check(c.enabled(c.previewb) is True and c.ev(c.edit + ".__enabled") is True and c.ev(c.cancel + ".__shown") is False,
          "%s: tab unlocked after the run" % tag)
    nchat = len(c.chat())
    c.T.runTimers()
    check(len(c.chat()) == nchat and c.status().phase == "done", "%s: stale timeouts after success do nothing" % tag)
    check(len(lua_table_to_list(c.T.calls)) == 0, "%s: no macro API calls while learning talents" % tag)

    # ---- Fewer free points: only the 'now' points, then 'No free talent points.' ----------
    c = ctx({}, 12)
    c.click(c.learn)
    check(c.popup() == "Learn 12 talent points? Only a trainer reset can undo this.", "%s: popup counts the 'now' points" % tag)
    c.accept()
    c.T.server()
    check(c.calls() == order17[:12] and c.said("Learned 12 talent points."), "%s: partial build: first 12 in order" % tag)
    check(c.ev("R2F.TalentPanel.Result().plan.summary") == "No free talent points.", "%s: then no free points" % tag)
    # A level-up later: Learn again picks up the rest (new popup, new run).
    c.T.talentPoints = 5
    c.T.fire("PLAYER_LEVEL_UP")
    c.T.runTimers()
    check(c.enabled(c.learn) is True, "%s: level-up -> Learn enabled for the rest" % tag)
    c.click(c.learn)
    check(c.popup() == "Learn 5 talent points? Only a trainer reset can undo this.", "%s: second popup for the rest" % tag)
    c.accept()
    c.T.server()
    check(c.calls() == order17 and c.said("Learned 5 talent points."), "%s: the rest learned in order" % tag)
    c = ctx({}, 1, "warrior/1~" + wh)
    c.click(c.learn)
    check(c.popup() == "Learn 1 talent point? Only a trainer reset can undo this.", "%s: singular popup" % tag)
    c.accept()
    c.T.server()
    check(c.said("Learned 1 talent point."), "%s: singular done line" % tag)

    # ---- Learn only enabled with zero conflicts ---------------------------------------
    cases = [
        ({"Improved Rend": 2}, 17, link, False),                    # points the build doesn't use
        ({}, 17, "warrior/4~" + wh, False),                          # over max rank
        ({}, 17, "warrior/-00001~" + wh, False),                     # no such talent
        ({}, 0, link, False),                                        # no free points
        (deep["ranks"], 3, link, False),                             # whole build already learned
        ({}, 17, "warrior/~" + wh, False),                           # empty link
        ({}, 17, link, True),
        ({"Deflection": 5}, 2, link, True),                          # part learned, part free
    ]
    for ranks, pts, lnk, want in cases:
        c = ctx(ranks, pts, lnk)
        res = c.ev("R2F.TalentPanel.Result()")
        plan = res.plan if res is not None else None
        zero = plan is not None and len(plan.conflicts) == 0
        check(c.enabled(c.learn) is want and (not want or zero),
              "%s: Learn enabled=%s for %s / %s free (conflicts: %s)" % (tag, want, lnk, pts, None if plan is None else len(plan.conflicts)))
        if not want:
            c.lua.execute("R2F.TalentPanel.Learn()")       # even called directly
            check(c.popup() is None and c.ev("TEST.talentWrites") == 0, "%s: no popup, no write for %s" % (tag, lnk))

    # ---- A refused point: stop at once, the exact message, nothing after it ----------
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(3)
    c.T.serverRejects = True
    c.T.server()
    c.T.runTimers()
    want = "Stopped at Deflection: the game didn't accept the point. 3 of 17 learned."
    check(c.status().phase == "stopped" and c.said(want), "%s: refused point -> 13.5's message: %s" % (tag, c.chat()[-1:]))
    check(want in c.status_line(), "%s: stop line on the tab (red)" % tag)
    check(len(c.calls()) == 4, "%s: nothing sent past the refused point" % tag)
    c.T.fire("CHARACTER_POINTS_CHANGED")
    c.T.runTimers()
    check(len(c.calls()) == 4, "%s: stays stopped on later events / timers" % tag)
    check(c.ev("R2F.Talents.LearnMode()") == "direct", "%s: LearnTalent worked earlier -> LearnMode stays direct" % tag)
    check(c.text(c.learn) == "Learn this build" and c.enabled(c.learn) is True and c.enabled(c.previewb) is True,
          "%s: stopped: tab unlocked, Learn enabled" % tag)
    check(c.ev("R2F.Talents.CanResume(%r)" % link) is True and c.ev("R2F.Talents.CanResume('warrior/05~%s')" % wh) is False,
          "%s: a stopped run only resumes for its own link" % tag)
    c.T.serverRejects = False
    c.click(c.learn)
    check(c.popup() is None and c.text(c.learn) == "Learning 4 / 17", "%s: Learn continues the stopped run, no popup" % tag)
    check(len(c.calls()) == 4, "%s: the refused point isn't re-sent before its wait is over" % tag)
    c.T.runTimersOnce()
    check(len(c.calls()) == 5, "%s: ... then sent again once" % tag)
    c.T.server()
    check(c.calls() == order17[:3] + ["Deflection"] + order17[3:] and c.said("Learned 17 talent points."),
          "%s: resumed run finishes: 17 of 17" % tag)
    # LearnTalent raising (an error inside the client call) = refused too.
    c = ctx({}, 17)
    c.T.learnError = "some client error"
    c.click(c.learn)
    c.accept()
    check(c.said("Stopped at Deflection: the game didn't accept the point. 0 of 17 learned. "
                 + c.ev("R2F.L.TALENT_BLOCKED_HINT")), "%s: LearnTalent error -> refused, blocked hint" % tag)

    # ---- Combat mid-run: stop at once, count the point in flight, resume ----------------
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(5)                                  # 5 landed, the 6th is on its way
    writes = c.ev("TEST.talentWrites")
    c.combat(True)
    check(c.said(STOP_COMBAT % (5, 17)) and c.status().phase == "stopped",
          "%s: combat -> 13.5's message at once: %s" % (tag, c.chat()[-1:]))
    check(c.enabled(c.learn) is False, "%s: Learn greyed out in combat" % tag)
    c.lua.execute("%s.__scripts.OnEnter(%s)" % (c.learn, c.learn))
    check(lua_table_to_list(c.ev("GameTooltip.lines")) == [c.ev("R2F.L.TALENT_LEARN_COMBAT")], "%s: combat tooltip" % tag)
    c.T.server()                                   # the 6th lands after all
    check(c.said(STOP_COMBAT % (6, 17)), "%s: the point in flight is counted when it lands" % tag)
    c.T.runTimers()
    c.lua.execute("R2F.TalentPanel.Learn()")
    check(c.ev("TEST.talentWrites") == writes and c.popup() is None, "%s: nothing sent in combat, Learn() refuses" % tag)
    c.combat(False)
    check(c.enabled(c.learn) is True, "%s: Learn back after combat" % tag)
    c.click(c.learn)
    check(c.popup() is None and c.text(c.learn) == "Learning 7 / 17", "%s: resume after combat from 7 / 17" % tag)
    c.T.server()
    check(c.calls() == order17 and c.said("Learned 17 talent points."), "%s: resumed run completes in order" % tag)
    # Combat starting between the answer and the next send: R2F.inCombat is set
    # before the event reaches us, and the stub raises if LearnTalent runs in combat.
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.lua.execute("R2F.inCombat = true")
    c.T.server(1)
    check(c.said(STOP_COMBAT % (1, 17)) and len(c.calls()) == 1, "%s: combat flag checked before every send" % tag)

    # ---- Popup accepted in combat: queued (RunOrQueue), starts after combat -----------
    c = ctx({}, 17)
    c.click(c.learn)
    c.combat(True)
    c.accept()
    check(c.ev("TEST.talentWrites") == 0 and c.status().phase == "queued" and c.said(c.ev("R2F.L.TALENT_LEARN_QUEUED")),
          "%s: accepted in combat -> queued, nothing sent" % tag)
    check(c.text(c.learn) == "After combat" and c.text(c.cancel) == "Stop", "%s: queued label" % tag)
    c.combat(False)
    check(c.calls() == ["Deflection"] and c.status().phase == "learning", "%s: starts on PLAYER_REGEN_ENABLED" % tag)
    c.T.server()
    check(c.said("Learned 17 talent points."), "%s: queued run completes" % tag)
    c = ctx({}, 17)
    c.click(c.learn)
    c.combat(True)
    c.accept()
    c.click(c.cancel)                              # Stop while queued
    c.combat(False)
    check(c.ev("TEST.talentWrites") == 0 and c.status().phase == "idle", "%s: Stop while queued -> nothing after combat" % tag)

    # ---- Stop button mid-run; late answer; resume -----------------------------------------
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(2)
    c.click(c.cancel)
    check(c.said("Stopped. 2 of 17 learned. Click Learn talents to continue."), "%s: Stop -> message" % tag)
    c.T.server()
    check(c.said("Stopped. 3 of 17 learned. Click Learn talents to continue.") and len(c.calls()) == 3,
          "%s: the point already sent is counted, nothing new sent" % tag)
    c.click(c.learn)
    c.T.server()
    check(c.calls() == order17 and c.said("Learned 17 talent points."), "%s: resume after Stop" % tag)
    # Stop with a point in flight, Learn clicked AT ONCE: the point must not be
    # sent twice (both could land: a rank more than the build, irreversible).
    # Shield Specialization is a 1-point talent in this build: a double send
    # would make it 2 / 1.
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(10)                                 # Shield Specialization (11th) is in flight
    check(c.calls()[-1] == "Shield Specialization", "%s: (setup) Shield Specialization in flight" % tag)
    c.click(c.cancel)
    c.click(c.learn)
    check(c.calls().count("Shield Specialization") == 1 and c.status().phase == "learning",
          "%s: resume right after Stop waits for the point in flight, doesn't resend it" % tag)
    c.T.server()                                   # it lands, then the rest follows
    c.T.runTimers()
    check(c.calls() == order17 and c.rank("Shield Specialization") == 1
          and all(c.rank(n) == v for n, v in deep["ranks"].items()) and c.said("Learned 17 talent points."),
          "%s: no double send: exactly the build, Shield Specialization 1 / 1" % tag)
    # Same, but the point really was lost: resent once after the wait.
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(10)
    c.click(c.cancel)
    c.lua.execute("TEST.learnQueue = {}")          # the request never reached the server
    c.click(c.learn)
    c.T.runTimersOnce()
    check(c.calls().count("Shield Specialization") == 2, "%s: a lost point is sent again after the wait" % tag)
    c.T.server()
    check(c.calls().count("Shield Specialization") == 2 and c.said("Learned 17 talent points.")
          and c.rank("Shield Specialization") == 1, "%s: ... and the run completes with the exact build" % tag)
    # Window closed mid-run: the run doesn't depend on the tab.
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.lua.execute("R2F.MainWindow.Hide()")
    c.T.server()
    check(c.said("Learned 17 talent points."), "%s: run finishes with the window closed" % tag)
    # Another link after a stop: the old run is dropped, Learn asks again.
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(2)
    c.click(c.cancel)
    c.T.server()
    c.preview("warrior/05~" + wh)
    check(c.status().phase == "idle" and c.status_line() == [], "%s: new link -> stopped run and its line dropped" % tag)
    c.click(c.learn)
    check(c.popup() == "Learn 2 talent points? Only a trainer reset can undo this.", "%s: new link -> new popup" % tag)
    c.lua.execute("R2FConfirm.no:Click()")
    c.lua.execute(c.cancel + ":Click()")
    check(c.status().phase == "idle", "%s: Cancel resets" % tag)
    # Popup open, link changed before accepting: nothing happens.
    c = ctx({}, 17)
    c.click(c.learn)
    c.preview("warrior/05~" + wh)
    c.accept()
    check(c.ev("TEST.talentWrites") == 0 and c.status().phase == "idle", "%s: link changed under the popup -> nothing" % tag)

    # ---- Re-verification before each point --------------------------------------------
    # Prerequisite not maxed (a link the site wouldn't make): stopped BEFORE the write.
    c = ctx({"Improved Heroic Strike": 2, "Deflection": 5, "Improved Rend": 3}, 1, "warrior/25300001~" + wh)
    check(c.enabled(c.learn) is True, "%s: AM without Tactical Mastery: plan itself is 'learnable'" % tag)
    c.click(c.learn)
    c.accept()
    check(c.said("Stopped at Anger Management: its tier or prerequisite isn't met in your game. 0 of 1 learned.")
          and c.ev("TEST.talentWrites") == 0, "%s: GetTalentPrereqs re-check stops before LearnTalent" % tag)
    c.click(c.learn)
    check(c.popup() is not None, "%s: a tier/prerequisite stop isn't resumable (new popup)" % tag)
    c.lua.execute("R2FConfirm.no:Click()")
    # Same without GetTalentPrereqs: the server refuses, the rank re-read stops it.
    c = ctx({"Improved Heroic Strike": 2, "Deflection": 5, "Improved Rend": 3}, 1, "warrior/25300001~" + wh,
            setup="GetTalentPrereqs = nil")
    c.click(c.learn)
    c.accept()
    c.T.server()
    c.T.runTimers()
    check(len(c.calls()) == 1 and c.said("Stopped at Anger Management: the game didn't accept the point. 0 of 1 learned. "
                                         + c.ev("R2F.L.TALENT_BLOCKED_HINT")),
          "%s: no GetTalentPrereqs -> server refusal caught by the rank re-read" % tag)
    # Tier requirement (Improved Charge, tier 2, no prerequisite, 0 points in Arms).
    c = ctx({}, 1, "warrior/0001~" + wh)
    c.click(c.learn)
    c.accept()
    check(c.said("Stopped at Improved Charge: its tier or prerequisite isn't met in your game. 0 of 1 learned.")
          and c.ev("TEST.talentWrites") == 0, "%s: tier re-check stops before LearnTalent" % tag)
    c = ctx({}, 1, "warrior/00000001~" + wh)
    c.click(c.learn)
    c.accept()
    check(c.said("Stopped at Anger Management: its tier or prerequisite isn't met in your game. 0 of 1 learned.")
          and c.ev("TEST.talentWrites") == 0, "%s: tier 3 + missing prerequisite stops before LearnTalent" % tag)
    # A prerequisite that changes MID-run (live GetTalentPrereqs, not the plan).
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(10)
    c.lua.execute("for _, x in ipairs(TEST.talentTabs[1]) do if x.name == 'Anger Management' then x.prereq = { 1, 1 } end end")
    c.T.server()
    check(c.said("Stopped at Anger Management: its tier or prerequisite isn't met in your game. 16 of 17 learned.")
          and len(c.calls()) == 16, "%s: prerequisite unmet mid-run -> stop before that point, no error" % tag)
    # Player spends a point elsewhere mid-run -> conflict -> stop.
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(3)
    c.T.playerLearn(1, c.index_of("Improved Heroic Strike"))
    c.T.server()
    check(c.said("Stopped: your talents changed while learning. 4 of 17 learned. Check the preview, then click Learn talents again."),
          "%s: a point outside the build mid-run -> stop: %s" % (tag, c.chat()[-1:]))
    check(c.enabled(c.learn) is False, "%s: ... and the conflict keeps Learn disabled" % tag)
    # Player spends a build point in Blizzard's window mid-run -> skipped, still 17.
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(3)
    c.T.playerLearn(3, c.index_of("Shield Specialization"))
    c.T.server()
    check(c.said("Learned 17 talent points.") and c.rank("Shield Specialization") == 1
          and len(c.calls()) == 16, "%s: a build point spent elsewhere is skipped, not learned twice" % tag)
    # Free points gone mid-run.
    c = ctx({}, 17)
    c.click(c.learn)
    c.accept()
    c.T.server(2)
    c.T.talentPoints = 1                           # e.g. spent elsewhere; the point in flight uses the last one
    c.T.server()
    check(c.said("Stopped: no free talent points left. 3 of 17 learned."), "%s: no free points left -> stop: %s" % (tag, c.chat()[-1:]))

    # ---- Timing: the 0.5 s timeout, a late answer, no C_Timer --------------------------
    c = ctx({}, 17)
    check(c.ev("R2F.Talents.LEARN_TIMEOUT") == 0.5, "%s: timeout 0.5 s (13.5)" % tag)
    c.click(c.learn)
    c.accept()
    c.T.fire("CHARACTER_POINTS_CHANGED")           # e.g. a level-up: rank unchanged
    check(c.status().phase == "learning", "%s: an unrelated CHARACTER_POINTS_CHANGED doesn't stop the run" % tag)
    c.T.runTimers()                                # timeout before the answer
    check(c.ev("R2F.Talents.LearnMode()") == "none", "%s: first point refused, never worked -> learning off" % tag)
    c.T.server()                                   # the answer was only slow
    check(c.said("The point in Deflection arrived late after all. 1 of 17 learned. Click Learn talents to continue.")
          and c.ev("R2F.Talents.LearnMode()") == "direct", "%s: late answer -> counted, back to direct mode" % tag)
    c.click(c.learn)
    c.T.server()
    check(c.said("Learned 17 talent points.") and len(c.calls()) == 17, "%s: resumes after the late answer" % tag)
    c = ctx({}, 17, setup="C_Timer = nil")
    c.click(c.learn)
    c.accept()
    c.T.server()
    check(c.said("Learned 17 talent points."), "%s: no C_Timer: event-driven run still completes" % tag)
    c = ctx({}, 17, setup="C_Timer = nil")
    c.click(c.learn)
    c.accept()
    c.T.serverRejects = True
    c.T.server()
    check(c.status().phase == "learning" and c.enabled(c.cancel) is True, "%s: no C_Timer, no answer: waiting, Stop available" % tag)
    c.T.fire("CHARACTER_POINTS_CHANGED")
    check(c.status().phase == "stopped" and c.said("Stopped at Deflection: the game didn't accept the point. 0 of 17 learned. "
                                                   + c.ev("R2F.L.TALENT_BLOCKED_HINT")),
          "%s: no C_Timer: the next event without the rank is final" % tag)

    # ---- Addon learning off ("none"): no write API, or this session saw it blocked -----------
    c = ctx({}, 17, setup="LearnTalent = nil")
    check(c.ev("R2F.Talents.LearnMode()") == "none", "%s: no LearnTalent -> mode none" % tag)
    c.click(c.learn)
    check(c.popup() is None and c.said(c.ev("R2F.L.TALENT_UNAVAILABLE")),
          "%s: mode none: no popup, chat says to use Blizzard's window" % tag)
    check(c.ev("TEST.talentWrites") == 0 and (c.ev("TEST.toggles") or 0) == 0 and c.status().phase == "idle",
          "%s: mode none: nothing written, Blizzard's window not touched, no run started" % tag)
    # Detection: first point refused -> hint -> the next Learn only says it is off.
    c = ctx({}, 17, setup="TEST.learnBlocked = true")
    c.click(c.learn)
    c.accept()
    c.T.runTimers()
    check(c.said("Stopped at Deflection: the game didn't accept the point. 0 of 17 learned. " + c.ev("R2F.L.TALENT_BLOCKED_HINT")),
          "%s: blocked LearnTalent -> stop + blocked hint" % tag)
    c.click(c.learn)
    check(c.popup() is None and c.ev("R2F.Talents.LearnMode()") == "none" and c.said(c.ev("R2F.L.TALENT_UNAVAILABLE")),
          "%s: next Learn -> off, says so, no popup" % tag)
    # ADDON_ACTION_FORBIDDEN for LearnTalent: stops at once, no timer needed.
    c = ctx({}, 17, setup="TEST.learnBlocked = true TEST.forbiddenEvent = true")
    c.click(c.learn)
    c.accept()
    check(c.status().phase == "stopped" and c.ev("R2F.Talents.LearnMode()") == "none",
          "%s: ADDON_ACTION_FORBIDDEN -> stop and learning off at once" % tag)
    c.T.fire("ADDON_ACTION_FORBIDDEN", "OtherAddon", "LearnTalent()")
    c.T.fire("ADDON_ACTION_BLOCKED", "RoadToForever", "CastSpellByName()")
    check(c.ev("R2F.Talents.LearnMode()") == "none", "%s: other addons' / other functions' events ignored" % tag)

    # ---- Blizzard's preview API (Wrath-style), when switched on --------------------------
    setup = ("GetCVarBool = function(n) return n == 'previewTalents' end "
             "PREV = {} AddPreviewTalentPoints = function(t, i, n) table.insert(PREV, t .. ':' .. i .. 'x' .. n) end")
    c = ctx({}, 17, setup=setup)
    check(c.ev("R2F.Talents.LearnMode()") == "preview", "%s: preview API + CVar on -> preview mode" % tag)
    c.click(c.learn)
    prev_calls = lua_table_to_list(c.ev("PREV"))
    want_prev = ["1:%dx5" % c.index_of("Deflection"), "2:%dx5" % c.index_of("Booming Voice"),
                 "3:%dx1" % c.index_of("Shield Specialization"), "1:%dx5" % c.index_of("Tactical Mastery"),
                 "1:%dx1" % c.index_of("Anger Management")]
    check(prev_calls == want_prev and c.popup() is None and c.ev("TEST.talentWrites") == 0,
          "%s: fills Blizzard's preview in learning order, no popup, no LearnTalent / commit: %s" % (tag, prev_calls))
    check(c.said(c.ev("R2F.L.TALENT_PREVIEW_FILLED").replace("%d", "17")) and (c.ev("TEST.toggles") or 0) == 0,
          "%s: the player is told to open the talent window for Blizzard's Learn button; we don't open it" % tag)
    c = ctx({}, 17, setup="GetCVarBool = function() return false end")
    check(c.ev("R2F.Talents.LearnMode()") == "direct", "%s: preview functions present but CVar off -> direct" % tag)

    # ---- Globals ------------------------------------------------------------------------
    new_globals = c.ev("""(function()
      local out = {}
      for k in pairs(_G) do if not BEFORE[k] then table.insert(out, k) end end
      table.sort(out) return table.concat(out, ",") end)()""").split(",")
    # TalentFrame* = the stub's fake Blizzard window; PREV / GetCVarBool = this test's setup.
    bad = [g for g in new_globals if g and g not in ("NS", "LBTN", "LHINT", "LST", "NOTE", "BZ", "PREV", "GetCVarBool")
           and not g.startswith("TalentFrame")
           and g not in BINDING_GLOBALS
           and g not in ("SLASH_R2F1", "SLASH_R2FT1", "SLASH_R2FWAY1", "SLASH_R2FWAY2", "TomTom") and not g.startswith("R2F")]
    check(not bad, "%s: step 10 adds no globals of its own: %s" % (tag, bad))


# The 8 Paladin Holy nodes dumped from a real WoW Forever client (tree 1100,
# /tdump, 2026-10-02; still in the user's saved chat log), with Wowhead's own
# row/col (0-based) for the same node ids. ADDON_PLAN 13.10.
#   node id: (posX, posY, name, maxRank, wowhead row, wowhead col)
REAL_HOLY_NODES = {
    105320: (1620, 5730, "Light's Vigil", 1, 6, 1),
    105321: (2220, 5130, "Holy Power", 5, 5, 2),
    105323: (1620, 4530, "Holy Shock", 1, 4, 1),
    105324: (1020, 4530, "Divine Precision", 3, 4, 0),
    105325: (2220, 3930, "Divine Favor", 1, 3, 2),
    105327: (2220, 3330, "Purifying Power", 2, 2, 2),
    105329: (1620, 3930, "Illumination", 5, 3, 1),
    105330: (1020, 3330, "Voice of Truth", 1, 2, 0),
}


def trait_tree_lua(tree_ids, trees):
    """Lua source for TEST.traitTree from {tree id: [(id, posX, posY, name, rank, maxRank)]}."""
    parts = []
    for tid in tree_ids:
        nodes = ", ".join("{ id = %d, posX = %s, posY = %s, name = %s, rank = %d, maxRank = %d, spellID = %d }"
                          % (i, x, y, lua_literal(n), r, m, 300000 + i) for i, x, y, n, r, m in trees[tid])
        parts.append("[%d] = { %s }" % (tid, nodes))
    return "TEST.traitTree = { treeIDs = { %s }, trees = { %s } }" % (", ".join(str(t) for t in tree_ids), ", ".join(parts))


def paladin_like_tree(transform=lambda x, y: (x, y)):
    """One tree (1100) = the 8 REAL Holy nodes + SYNTHESIZED filler: Holy's rows
    0/1 and column 3 (which the dump didn't print; their positions follow the
    verified 600-step grid) and Protection / Retribution panes at the
    screenshot-read pane offset. Only the 8 real nodes are asserted on."""
    nodes = [(i, x, y, n, 0, m) for i, (x, y, n, m, _, _) in REAL_HOLY_NODES.items()]
    synth = [(1, 1, 0), (1, 2, 0), (1, 0, 1), (1, 1, 1), (1, 2, 1), (1, 3, 1), (1, 3, 3)]
    for p in (2, 3):
        synth += [(p, c, r) for r in range(7) for c in range(4) if (r + c + p) % 2 == 0]
    for k, (p, c, r) in enumerate(synth):
        nodes.append((900000 + k, 1020 + (p - 1) * 3930 + c * 600, 2130 + r * 600, "Synth %d" % k, 0, 1))
    nodes = [(i, *transform(x, y), n, r, m) for i, x, y, n, r, m in nodes]
    return trait_tree_lua([1100], {1100: nodes})


def test_talent_check(templates):
    """Track B: /r2f talentcheck compares the live tree with TalentData.lua (name, max rank, cell, prerequisites); the game wins.
    Also: nodes the game parks off the grid (10x coordinates, seen on the Hunter) are skipped by the reader, not fatal."""
    tag = "templates" if templates else "fallbacks"
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    raw = fxt["talents"]
    js = talent_js()
    lua = new_runtime(templates)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    set_game_talents(lua, raw, js["classes"]["warrior"], {})
    use_fixture_data(lua, raw, "warrior")

    def run():
        lua.execute("TEST.chat = {}")
        lua.execute("SlashCmdList.R2F('talentcheck')")
        return chat_lines(lua)

    lines = run()
    check(any("the game matches our data" in ln for ln in lines), "%s: talentcheck on identical data: matches: %s" % (tag, lines))
    pre = lua.eval("R2FDB.talentCheck.WARRIOR.prerequisites")
    check(pre is not None and pre > 0, "%s: the prerequisite arrows are compared (%s of them)" % (tag, pre))

    # one deliberate difference: a renamed talent
    lua.execute("TEST.talentTabs[1][1].name = 'Renamed Talent'")
    lines = run()
    check(any("difference" in ln for ln in lines) and any("the game has Renamed Talent" in ln for ln in lines),
          "%s: a renamed talent is reported with the game's name: %s" % (tag, lines))
    check(lua.eval("#R2FDB.talentCheck.WARRIOR.differences") >= 1, "%s: the differences are kept for a bug report" % tag)
    set_game_talents(lua, raw, js["classes"]["warrior"], {})

    # a different max rank
    lua.execute("TEST.talentTabs[1][1].maxRank = TEST.talentTabs[1][1].maxRank + 1")
    lines = run()
    check(any("max rank" in ln for ln in lines), "%s: a different max rank is reported: %s" % (tag, lines))
    set_game_talents(lua, raw, js["classes"]["warrior"], {})

    # a prerequisite the game does not have
    lua.execute("for _, x in ipairs(TEST.talentTabs[1]) do if x.prereq then x.prereq = nil break end end")
    lines = run()
    check(any("our data has the prerequisite" in ln for ln in lines), "%s: a missing prerequisite is reported: %s" % (tag, lines))
    set_game_talents(lua, raw, js["classes"]["warrior"], {})

    # an arrow listed backwards as well (both talents "need" each other): a note, not a difference
    lua.execute("""for _, x in ipairs(TEST.talentTabs[1]) do
      if x.prereq then
        for _, y in ipairs(TEST.talentTabs[1]) do
          if y.tier == x.prereq[1] and y.column == x.prereq[2] then y.prereq = { x.tier, x.column } return end
        end
      end
    end""")
    lines = run()
    check(any("the game matches our data" in ln for ln in lines) and any("not counted: 1 arrow" in ln for ln in lines),
          "%s: a reversed arrow is a note, not a difference: %s" % (tag, lines))
    set_game_talents(lua, raw, js["classes"]["warrior"], {})

    # a talent the game has and our data lacks
    lua.execute("table.insert(TEST.talentTabs[2], { name = 'Brand New', tier = 7, column = 4, rank = 0, maxRank = 1 })")
    lines = run()
    check(any("the game has Brand New" in ln for ln in lines) and any("talents in the game" in ln for ln in lines),
          "%s: an extra game talent is reported, with the shifted share-code digits: %s" % (tag, lines))
    set_game_talents(lua, raw, js["classes"]["warrior"], {})

    # a parked node (ten times a real row): skipped, named, the tree still reads
    lua.execute("table.insert(TEST.talentTabs[2], { name = 'Parked One', tier = 40, column = 1, rank = 0, maxRank = 5 })")
    lines = run()
    check(any("the game matches our data" in ln for ln in lines), "%s: a parked node does not break the read: %s" % (tag, lines))
    check(any("ignored 1 talent" in ln and "Parked One" in ln for ln in lines), "%s: the parked node is named: %s" % (tag, lines))
    set_game_talents(lua, raw, js["classes"]["warrior"], {})

    # not readable yet / no data
    lua.execute("TEST.traitsReady = false")
    check(any("can't read your talents" in ln for ln in run()), "%s: no config yet -> says so" % tag)
    lua.execute("TEST.traitsReady = true")
    lua.execute("TEST.classToken = 'NOCLASS'")
    check(any("no talent data of ours" in ln for ln in run()), "%s: a class without data -> says so" % tag)


def test_priest_parked_node():
    """The real Priest tree: one trait tree, columns from x 1020 / 5020 / 9080, rows 2130..5730, and a second Holy
    Specialization parked at y 21300 (only 5.4 times the median row). It made the whole tree unreadable."""
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    lua.execute("TEST.classToken, TEST.className = 'PRIEST', 'Priest'")
    T.fire("PLAYER_LOGIN")
    lua.execute("""
      local nodes, id = {}, 0
      for p, tree in ipairs(R2F.TalentData.classes.priest.trees) do
        for _, x in ipairs(tree.talents) do
          id = id + 1
          nodes[#nodes + 1] = { id = id, spellID = 900000 + id, name = x.n, rank = 0, maxRank = x.m,
                                posX = ({ 1020, 5020, 9080 })[p] + x.c * 600, posY = 2130 + x.r * 600 }
        end
      end
      nodes[#nodes + 1] = { id = 999, spellID = 900999, name = 'Holy Specialization', rank = 0, maxRank = 5,
                            posX = 9280, posY = 21300 }
      TEST.traitTree = { treeIDs = { 1114 }, trees = { [1114] = nodes } }
      READ = R2F.Talents.ReadTrees()
    """)
    check(lua.eval("READ ~= nil") is True, "priest: the tree with the stray node reads")
    if lua.eval("READ ~= nil"):
        check(lua.eval("#READ[1] + #READ[2] + #READ[3] == #TEST.traitTree.trees[1114] - 1") is True,
              "priest: every real talent is read, the stray one is not")
    check(lua.eval("#R2F.Talents.ParkedNodes() == 1 and R2F.Talents.ParkedNodes()[1].posY == 21300") is True,
          "priest: the stray node is the one skipped")


def test_parked_filter_all_classes():
    """The stray-node filter must never drop a real talent. All nine classes' trees, laid out as the client lays them
    out (columns from x 1020 / 5020 / 9080, rows from y 2130, step 600; the four real dumps in talent_positions.json
    prove that mapping), and those four dumps themselves, where exactly the known strays are skipped."""
    with open(os.path.join(HERE, "talent_positions.json"), encoding="utf-8") as fh:
        real = {k: v for k, v in json.load(fh).items() if not k.startswith("_")}
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    read = lua.eval("""function(list)
      local nodes = {}
      for i = 1, #list do
        local x = list[i]
        nodes[i] = { id = 700000 + i, spellID = 800000 + i, posX = x[1], posY = x[2], name = x[3], rank = 0, maxRank = 1 }
      end
      TEST.traitTree = { treeIDs = { 1 }, trees = { [1] = nodes } }
      local trees = R2F.Talents.ReadTrees()
      local names, parked = {}, {}
      for p = 1, 3 do for _, t in ipairs(trees and trees[p] or {}) do names[#names + 1] = t.name end end
      for _, n in ipairs(R2F.Talents.ParkedNodes()) do parked[#parked + 1] = n.name .. "@" .. n.posX .. "," .. n.posY end
      table.sort(names) table.sort(parked)
      return trees ~= nil, table.concat(names, ";"), table.concat(parked, ";")
    end""")

    def run(nodes):
        return read(lua.table_from([lua.table_from(list(n)) for n in nodes]))

    classes = lua.eval("(function() local s = {} for k in pairs(R2F.TalentData.classes) do s[#s + 1] = k end "
                       "table.sort(s) return table.concat(s, ',') end)()").split(",")
    check(len(classes) == 9, "parked filter: all nine classes in TalentData (%d)" % len(classes))
    grid = {}
    for cls in classes:
        nodes = []
        for p in (1, 2, 3):
            talents = lua.eval("R2F.TalentData.classes.%s.trees[%d].talents" % (cls, p))
            for x in talents.values():
                nodes.append(((1020, 5020, 9080)[p - 1] + x.c * 600, 2130 + x.r * 600, x.n))
        grid[cls] = nodes
        ok, names, parked = run(nodes)
        check(ok and parked == "" and names == ";".join(sorted(n[2] for n in nodes)),
              "parked filter: %s keeps every talent (parked: %s)" % (cls, parked or "none"))

    strays = {"HUNTER": ["Improved Serpent Sting@6820,39300", "Lightning Reflexes@102800,5740"],
              "PALADIN": [], "SHAMAN": [], "PRIEST": ["Holy Specialization@9280,21300"]}
    check(sorted(real) == sorted(strays), "parked filter: every real dump has its expected strays listed")
    for token, dump in sorted(real.items()):
        nodes = [tuple(n) for n in dump["nodes"]]
        for x, y, name in nodes:
            if "%s@%d,%d" % (name, x, y) not in strays[token]:
                check(any(n == name and abs(x - a) <= 10 and abs(y - b) <= 10 for a, b, n in grid[token.lower()]),
                      "parked filter: %s %s sits where the derived grid puts it" % (token, name))
        ok, names, parked = run(nodes)
        check(ok and parked == ";".join(strays[token]), "parked filter: %s real dump skips only %s: %s" % (token, strays[token], parked))
        check(names.count(";") + 1 == len(nodes) - len(strays[token]), "parked filter: %s real dump keeps the rest" % token)

    # Lopsided: most nodes in the top row, one talent in every row below. The median limit alone (3 x 2130) would not
    # reach row 7 (5730) by much; on a taller version it would, and the attached rows must still stay.
    top = [(1020 + c * 600 + pane, 2130, "top %d %d" % (pane, c)) for pane in (0, 4000, 8060) for c in range(4)]
    column = [(1620, 2130 + r * 600, "row %d" % (r + 1)) for r in range(1, 7)]
    low = [(x, y - 1500, n) for x, y, n in top + column]        # median 630, last row 4230 = 6.7 x the median
    ok, names, parked = run(low)
    check(ok and parked == "", "parked filter: a bottom row far past the median limit stays when attached: %s" % parked)
    ok, names, parked = run(low + [(1620, 21300, "stray")])
    check(ok and parked == "stray@1620,21300", "parked filter: the detached node is still skipped: %s" % parked)


def test_talent_dump(templates):
    """Track B: /r2f debug talentdump copies the live trait tree into R2FDB.talentDump (read-only, refuses in combat)."""
    tag = "templates" if templates else "fallbacks"
    lua = new_runtime(templates)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute(paladin_like_tree())
    lua.execute("TEST.classToken = 'PALADIN'")
    lua.execute("TEST.chat = {}")
    lua.execute("TEST.combat = true R2F.DEBUG.talentdump() TEST.combat = false")
    check(lua.eval("R2FDB.talentDump") is None, "%s: talentdump refuses in combat and saves nothing" % tag)
    check(any("not in combat" in ln for ln in chat_lines(lua)), "%s: talentdump says why it refused" % tag)
    lua.execute("TEST.chat = {}")
    lua.execute("R2F.DEBUG.talentdump()")
    n = lua.eval("R2FDB.talentDump.PALADIN and #R2FDB.talentDump.PALADIN.nodes")
    check(n == 43, "%s: talentdump saved all 43 nodes of the tree (got %s)" % (tag, n))
    check(lua.eval("R2FDB.talentDump.PALADIN.class") == "PALADIN" and lua.eval("#R2FDB.talentDump.PALADIN.treeIDs") == 1,
          "%s: talentdump keeps class and tree ids" % tag)
    first = lua.eval("R2FDB.talentDump.PALADIN.nodes[1]")
    check(first.posX is not None and first.posY is not None and first.maxRanks is not None,
          "%s: a node keeps position and max ranks" % tag)
    check(first.entries[1].spellName is not None and lua.eval("R2FDB.talentDump.PALADIN.nodes[1].entries[1].def.spellID") is not None,
          "%s: the entry carries its definition's spell id and name" % tag)
    check("maxRanks" in lua.eval("R2FDB.talentDump.PALADIN.fields.node") and "spellID" in lua.eval("R2FDB.talentDump.PALADIN.fields.definition"),
          "%s: the field lists name what the game exposes" % tag)
    lines = chat_lines(lua)
    check(any("talent dump saved for PALADIN" in ln for ln in lines) and any("node fields:" in ln for ln in lines),
          "%s: talentdump prints the counts and the field names: %s" % (tag, lines[:3]))
    # a second class is added next to the first, not over it
    lua.execute("TEST.classToken = 'MAGE' R2F.DEBUG.talentdump()")
    check(lua.eval("R2FDB.talentDump.PALADIN ~= nil and R2FDB.talentDump.MAGE ~= nil"), "%s: one dump per class" % tag)
    # no config yet (login) -> nothing saved, a reason printed
    lua.execute("R2FDB.talentDump = nil TEST.traitsReady = false TEST.chat = {} R2F.DEBUG.talentdump()")
    check(lua.eval("R2FDB.talentDump") is None and any("no talent config" in ln for ln in chat_lines(lua)),
          "%s: no config -> no dump, says so" % tag)
    # secret values are skipped, not stored
    lua.execute("TEST.traitsReady = true issecretvalue = function(v) return v == 'SECRETSPELL' end "
                "TEST.talentDumpSecret = true")
    check(lua.eval("R2F.Diag.BuildTalentDump({ GetConfigInfo = function() return { treeIDs = { 1 } } end, "
                   "GetTreeNodes = function() return { 5 } end, "
                   "GetNodeInfo = function() return { ID = 5, label = 'SECRETSPELL', maxRanks = 3, entryIDs = {}, conditionIDs = {} } end }, 9).nodes[1].label") is None,
          "%s: a secret value is not copied" % tag)
    lua.execute("issecretvalue = nil")


def test_talent_traits(templates):
    """13.10: reading talents through C_Traits. The position -> row/column
    conversion is checked against REAL dumped node data, the pane split and its
    refusals, and the realistic WoW Forever client (no Classic talent API at
    all: reading works, learning is off and writes nothing)."""
    tag = "templates" if templates else "fallbacks"
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    raw = fxt["talents"]
    js = talent_js()
    lua = new_runtime(templates)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    TL = lua.eval("R2F.Talents")
    read = lua.eval("function() return R2F.Talents.ReadTrees() end")

    def by_node(trees):
        out = {}
        for t in range(1, len(trees) + 1):
            for k in range(1, len(trees[t]) + 1):
                e = trees[t][k]
                out[e.nodeID] = (t, e.tier, e.column, e.name, k)
        return out

    # ---- Real data, nothing synthesized: the rank conversion alone ---------
    # Ranks of the 8 real nodes' distinct posX / posY, compared with Wowhead's
    # row/col for the same node ids. Only Wowhead rows 2..6 and cols 0..2 are
    # in the dump, so absolute values need an offset here; what this proves
    # from real data alone is the DIRECTION and the strict order of both axes
    # (posY grows with the row, posX with the column), i.e. exactly the
    # (row, column) sort that the link digits, the hash and the learn order use.
    lua.execute("REALN = { %s }" % ", ".join("{ posX = %d, posY = %d }" % (v[0], v[1]) for v in REAL_HOLY_NODES.values()))
    colr = lua.eval("(R2F.Talents.GridRanks(REALN, 'posX'))")
    rowr = lua.eval("(R2F.Talents.GridRanks(REALN, 'posY'))")
    min_row = min(v[4] for v in REAL_HOLY_NODES.values())
    min_col = min(v[5] for v in REAL_HOLY_NODES.values())
    for nid, (x, y, name, _, row, col) in REAL_HOLY_NODES.items():
        check(rowr[y] - 1 == row - min_row and colr[x] - 1 == col - min_col,
              "%s: real node %d %s: ranks (%d, %d) == Wowhead (row %d, col %d) minus the dump's offset"
              % (tag, nid, name, rowr[y], colr[x], row, col))
    ours = sorted(REAL_HOLY_NODES, key=lambda n: (rowr[REAL_HOLY_NODES[n][1]], colr[REAL_HOLY_NODES[n][0]]))
    wh = sorted(REAL_HOLY_NODES, key=lambda n: (REAL_HOLY_NODES[n][4], REAL_HOLY_NODES[n][5]))
    check(ours == wh, "%s: real nodes sorted by our (tier, column) == Wowhead (row, col) order: %s" % (tag, ours))
    rev = sorted(REAL_HOLY_NODES, key=lambda n: (-REAL_HOLY_NODES[n][1], REAL_HOLY_NODES[n][0]))
    check(rev != wh, "%s: sanity: treating posY as decreasing with the row would NOT match Wowhead" % tag)

    # ---- Real nodes inside a full tree: absolute tier/column -----------------
    lua.execute(paladin_like_tree())
    trees = read()
    check(trees is not None and len(trees) == 3, "%s: Paladin-like single tree (1100) splits into 3 panes" % tag)
    got = by_node(trees)
    for nid, (x, y, name, _, row, col) in REAL_HOLY_NODES.items():
        t, tier, column, nm, _ = got.get(nid, (None,) * 5)
        check(t == 1 and tier == row + 1 and column == col + 1 and nm == name,
              "%s: real node %d %s -> pane %s tier %s column %s (Wowhead row %d col %d, +1)"
              % (tag, nid, name, t, tier, column, row, col))
    check(len(trees[1]) == 15 and len(trees[2]) == 14 and len(trees[3]) == 14,
          "%s: every node lands in its own pane (15/14/14)" % tag)
    # Scale and offset of the coordinates don't matter (ranks, not arithmetic).
    base = {k: v[:3] for k, v in got.items()}
    lua.execute(paladin_like_tree(lambda x, y: (x * 0.5 + 77, y * 2 - 13)))
    check({k: v[:3] for k, v in by_node(read()).items()} == base, "%s: scaled/offset coordinates -> same result" % tag)
    lua.execute(paladin_like_tree(lambda x, y: (x / 10.0, y / 10.0)))
    check({k: v[:3] for k, v in by_node(read()).items()} == base, "%s: posX/10 (UI units) -> same result" % tag)

    # ---- Refusals: nil rather than a wrong mapping ---------------------------
    lua.execute("TEST.traitTree = nil")
    set_game_talents(lua, raw, js["classes"]["warrior"], {})
    lua.execute("TEST.traitLayout = 'single' table.remove(TEST.talentTabs[3], 1)")
    check(read() is not None, "%s: sanity: warrior single tree reads" % tag)
    lua.execute("TEST.talentTabs[3] = {}")
    check(read() is None, "%s: single tree with an empty pane -> nil (2 groups can't be 3 panes)" % tag)
    set_game_talents(lua, raw, js["classes"]["warrior"], {})
    T.traitPaneOffset = 1800          # panes touching: every gap is one grid step, no clear split
    check(read() is None, "%s: pane gutter no wider than a column gap -> nil" % tag)
    T.traitPaneOffset = 3930
    lua.execute("for k = 1, 8 do TEST.talentTabs[1][k].tier = k end")
    check(read() is None, "%s: more than 7 distinct rows -> nil" % tag)
    set_game_talents(lua, raw, js["classes"]["warrior"], {})
    lua.execute(trait_tree_lua([1100], {1100: [(1 + i, 1020 + i * 600, 2130, "C%d" % i, 0, 1) for i in range(5)]
                                         + [(10, 9000, 2130, "P2", 0, 1), (11, 15000, 2130, "P3", 0, 1)]}))
    check(read() is None, "%s: more than 4 columns in a pane -> nil" % tag)
    lua.execute("TEST.traitTree = nil")
    # Two-tree configs: neither 1 (observed) nor 3 (one per pane) -> nil.
    lua.execute(trait_tree_lua([1, 2], {1: [(1, 0, 0, "A", 0, 1)], 2: [(2, 0, 0, "B", 0, 1)]}))
    check(read() is None, "%s: a 2-tree config -> nil" % tag)
    lua.execute("TEST.traitTree = nil")

    # ---- One tree per pane (never seen; supported) == single tree ----------
    for sc in fxt["scenarios"][:3]:
        lua.execute("TEST.classToken = %r" % sc["cls"].upper())
        set_game_talents(lua, raw, js["classes"][sc["cls"]], sc["ranks"])
        single = TL.LinkBody(TL.ClassId(), read()) if lua.eval("TEST.traitLayout") == "single" else None
        lua.execute("TEST.traitLayout = 'perPane'")
        per = TL.LinkBody(TL.ClassId(), read())
        want = "%s/%s~%s" % (sc["cls"], sc["code"], js["hashes"][sc["cls"]])
        check(per == want and single in (None, want), "%s: %s: per-pane layout link %r == site %r" % (tag, sc["name"], per, want))
    lua.execute("TEST.classToken = nil")

    # ---- Live ranks: a point learned shows up on the next read --------------
    set_game_talents(lua, raw, js["classes"]["warrior"], {})
    lua.execute("for _, x in ipairs(TEST.talentTabs[1]) do if x.name == 'Deflection' then x.rank = 3 end end")
    check(any(e.name == "Deflection" and e.rank == 3 for e in (read()[1][k] for k in range(1, len(read()[1]) + 1))),
          "%s: activeRank read live" % tag)

    # ---- TRAIT_CONFIG_UPDATED drives the same refresh as CHARACTER_POINTS_CHANGED
    check(lua.eval("(function() for _, f in ipairs(TEST.allFrames) do if f.__events and f.__events.TRAIT_CONFIG_UPDATED"
                   " and f.__events.CHARACTER_POINTS_CHANGED then return true end end return false end)()") is True,
          "%s: Core registers TRAIT_CONFIG_UPDATED next to CHARACTER_POINTS_CHANGED" % tag)

    # ---- The realistic WoW Forever client: no Classic talent API at all -----
    fv = new_runtime(templates, before_load="GetTalentInfo = nil LearnTalent = nil GetTalentPrereqs = nil "
                     "GetTalentTabInfo = nil AddPreviewTalentPoints = nil LearnPreviewTalents = nil")
    F = fv.eval("TEST")
    F.fire("ADDON_LOADED", "RoadToForever")
    F.fire("PLAYER_LOGIN")
    sc = fxt["scenarios"][1]
    fv.execute("TEST.classToken = %r" % sc["cls"].upper())
    set_game_talents(fv, raw, js["classes"][sc["cls"]], sc["ranks"])
    want = "%s/%s~%s" % (sc["cls"], sc["code"], js["hashes"][sc["cls"]])
    check(fv.eval("R2F.Talents.MyBuildLink()") == SITE_TALENTS + want,
          "%s: Forever client: Copy my build link == talentcalc.js's (%s)" % (tag, want))
    # A learnable build on that client.
    set_game_talents(fv, raw, js["classes"]["warrior"], {})
    fv.execute("TEST.classToken = 'WARRIOR'")
    F.talentPoints = 10
    link = "warrior/05~" + js["hashes"]["warrior"]
    res = fv.eval("R2F.Talents.Preview(%s)" % lua_literal(link))
    check(res.plan is not None and res.plan.learnable is True and res.error is None,
          "%s: Forever client: Preview works and the plan is learnable" % tag)
    check(fv.eval("R2F.Talents.TreeName(1)") == "Arms",
          "%s: Forever client: no GetTalentTabInfo -> our own tree name (15.2)" % tag)
    check(fv.eval("R2F.Talents.LearnMode()") == "none",
          "%s: Forever client without C_Traits writes (13.12 adds them): addon learning is off" % tag)
    # Even if a LearnTalent (and a switched-on preview API) existed there: no
    # Classic GetTalentInfo = no way to confirm a (tab, index) address -> none.
    fv.execute("LearnTalent = function() error('must not be called') end "
               "AddPreviewTalentPoints = LearnTalent LearnPreviewTalents = LearnTalent "
               "GetCVarBool = function() return true end")
    check(fv.eval("R2F.Talents.LearnMode()") == "none",
          "%s: Forever client with a stray LearnTalent / preview API: still none" % tag)
    fv.execute("LearnTalent = nil AddPreviewTalentPoints = nil LearnPreviewTalents = nil GetCVarBool = nil")
    fv.execute("R2F.Talents.StartLearn(%s, R2F.Talents.LearnPoints(R2F.Talents.Preview(%s).plan))"
               % (lua_literal(link), lua_literal(link)))
    F.runTimers()
    st = fv.eval("R2F.Talents.LearnStatus()")
    check(st.phase == "stopped" and fv.eval("R2F.Talents.LearnMode()") == "none",
          "%s: Forever client: the run stops at once, learning is off" % tag)
    check(F.talentWrites == 0, "%s: Forever client: nothing written" % tag)

    # ---- A Classic-API client whose address names another talent: no write --
    set_game_talents(lua, raw, js["classes"]["warrior"], {})
    lua.execute("TEST.classToken = 'WARRIOR' R2F.Talents.ResetSession()")
    T.talentPoints = 10
    lua.execute("REAL_GTI = GetTalentInfo GetTalentInfo = function(tab, i) local n, a, b, c, d, e = REAL_GTI(tab, i)"
                " return n and ('Not ' .. n), a, b, c, d, e end")
    T.learnCalls = lua.table()
    check(lua.eval("R2F.Talents.LearnMode()") == "direct", "%s: sanity: Classic API present -> direct mode" % tag)
    lua.execute("R2F.Talents.StartLearn(%s, R2F.Talents.LearnPoints(R2F.Talents.Preview(%s).plan))"
                % (lua_literal(link), lua_literal(link)))
    T.runTimers()
    check(len(lua_table_to_list(T.learnCalls)) == 0 and lua.eval("R2F.Talents.LearnStatus().phase") == "stopped",
          "%s: Classic address doesn't name the talent -> stopped before LearnTalent, nothing sent" % tag)
    lua.execute("GetTalentInfo = REAL_GTI")


# 13.11: the 13 distinct posX values of Paladin's WHOLE trait tree 1100 (all
# 50 nodes), from the live /tdump of 2026-10-03. Real data. Protection's first
# column comes as both 5020 and 5030 (Blizzard's own jitter; the gap list is
# 600 600 600 | 2200 | 10 590 600 600 | 2260 | 600 600 600).
REAL_PALADIN_X = [1020, 1620, 2220, 2820, 5020, 5030, 5620, 6220, 6820, 9080, 9680, 10280, 10880]
PALADIN_PANE_X = [[1020, 1620, 2220, 2820], [5020, 5620, 6220, 6820], [9080, 9680, 10280, 10880]]
PALADIN_JITTER_X = 5030
# Paladin's cell layout per pane (Wowhead's Forever data, site tree order Holy
# 382 / Protection 383 / Retribution 381): (node id, row, col, max rank). Only
# the SHAPE is kept here (Wowhead's talent data isn't stored in the repo, 13.10);
# names are placeholders except the 8 real Holy nodes already above. posY is
# 2130 + row * 600, the grid verified on the real Holy nodes (Protection's and
# Retribution's posY were not in the 13-value report: synthesized on that grid).
PALADIN_LAYOUT = [
    [(105639, 0, 1, 5), (105332, 0, 2, 5), (105333, 1, 0, 3), (105335, 1, 1, 2), (105334, 1, 2, 3),
     (105331, 1, 3, 2), (105330, 2, 0, 1), (110871, 2, 1, 3), (105327, 2, 2, 2), (110873, 3, 0, 2),
     (105329, 3, 1, 5), (105325, 3, 2, 1), (105324, 4, 0, 3), (105323, 4, 1, 1), (110872, 4, 2, 2),
     (105321, 5, 2, 5), (105320, 6, 1, 1)],
    [(105630, 0, 1, 5), (105626, 0, 2, 5), (105638, 1, 0, 3), (105637, 1, 1, 2), (105636, 1, 3, 5),
     (110875, 2, 0, 1), (105634, 2, 1, 3), (110874, 2, 2, 3), (105632, 2, 3, 2), (110878, 3, 0, 1),
     (105629, 3, 1, 3), (105633, 3, 2, 3), (105625, 4, 1, 1), (105627, 4, 2, 5), (110879, 5, 2, 5),
     (105628, 6, 1, 1)],
    [(105707, 0, 1, 5), (105706, 0, 2, 5), (105705, 1, 0, 2), (105704, 1, 1, 2), (105703, 1, 2, 5),
     (105702, 2, 0, 3), (105701, 2, 1, 3), (105696, 2, 2, 1), (105699, 2, 3, 2), (105698, 3, 0, 2),
     (105700, 3, 2, 1), (105697, 4, 0, 3), (105693, 4, 1, 3), (105694, 4, 2, 1), (110882, 5, 1, 3),
     (110880, 5, 2, 2), (105692, 6, 1, 1)],
]
PALADIN_TREES = (382, 383, 381)
PROT_COL0 = [i for i, r, c, m in PALADIN_LAYOUT[1] if c == 0]   # the 3 nodes that can carry 5030


def paladin_name(pane, nid, row, col):
    if nid in REAL_HOLY_NODES:
        return REAL_HOLY_NODES[nid][2]
    return "%s r%dc%d" % (("Holy", "Prot", "Ret")[pane], row, col)


def paladin_tree(jitter_ids=(PROT_COL0[0],), ranks=None, nudge=None, pane_x=None, transform=lambda x, y: (x, y)):
    """The 50-node Paladin tree 1100 on the REAL posX values. jitter_ids = the
    Protection column-0 nodes at 5030 (the rest at 5020; the report doesn't
    say which node had which, so tests try every choice). nudge = {id: (dx, dy)}
    synthetic extra jitter; pane_x = synthetic column X values per pane."""
    ranks, nudge, pane_x = ranks or {}, nudge or {}, pane_x or PALADIN_PANE_X
    nodes = []
    for p, layout in enumerate(PALADIN_LAYOUT):
        for nid, row, col, mx in layout:
            x = pane_x[p][col]
            if p == 1 and col == 0 and nid in jitter_ids:
                x = PALADIN_JITTER_X
            y = 2130 + row * 600
            dx, dy = nudge.get(nid, (0, 0))
            x, y = transform(x + dx, y + dy)
            name = paladin_name(p, nid, row, col)
            nodes.append((nid, x, y, name, ranks.get(name, 0), mx))
    # The client's order is not row/col order: interleave by id.
    nodes.sort(key=lambda n: (n[0] * 7919) % 1000)
    return trait_tree_lua([1100], {1100: nodes})


def paladin_wowhead_fixture(scenarios):
    """The same layout in Wowhead's format, for the real talentcalc.js."""
    talents = {}
    for p, layout in enumerate(PALADIN_LAYOUT):
        tree = {}
        for nid, row, col, mx in layout:
            tree[str(nid)] = {"id": nid, "row": row, "col": col, "icon": "inv_misc_questionmark",
                              "name": paladin_name(p, nid, row, col), "ranks": list(range(1, mx + 1))}
        talents[str(PALADIN_TREES[p])] = tree
    return {"talents": talents, "scenarios": scenarios}


def test_talent_grid_jitter(templates):
    """13.11: tolerance for Blizzard's few-unit jitter in node positions. The
    real 13 posX values of Paladin's whole tree must read as 4 / 4 / 4 columns
    (raw ranking saw 5 in Protection and refused), and the tolerance must be
    relative (any grid step), work on Y too, and NOT merge real columns."""
    tag = "templates" if templates else "fallbacks"
    lua = new_runtime(templates)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    TL = lua.eval("R2F.Talents")
    read = lua.eval("function() return R2F.Talents.ReadTrees() end")
    snap_lua = lua.eval("function(vals) local n = {} for i = 1, #vals do n[i] = { v = vals[i] } end"
                        " return R2F.Talents.GridSnap(n, 'v') end")

    def snap(vals):
        m = snap_lua(lua.table(*vals))
        return {v: m[v] for v in vals}

    def distinct_after(vals):
        return len(set(snap(vals).values()))

    def layout_of(trees):
        """{node id: (pane, tier, column)} from ReadTrees output."""
        out = {}
        for t in range(1, len(trees) + 1):
            for k in range(1, len(trees[t]) + 1):
                e = trees[t][k]
                out[e.nodeID] = (t, e.tier, e.column)
        return out

    want = {nid: (p + 1, row + 1, col + 1) for p, layout in enumerate(PALADIN_LAYOUT) for nid, row, col, _ in layout}

    def cols_per_pane(trees):
        return [len({trees[t][k].column for k in range(1, len(trees[t]) + 1)}) for t in (1, 2, 3)]

    # ---- The real values, re-derived -----------------------------------------
    gaps = [b - a for a, b in zip(REAL_PALADIN_X, REAL_PALADIN_X[1:])]
    check(gaps == [600, 600, 600, 2200, 10, 590, 600, 600, 2260, 600, 600, 600],
          "%s: real Paladin posX gaps re-derived: %s" % (tag, gaps))
    s = snap(REAL_PALADIN_X)
    check(s[5030] == 5020 and all(s[v] == v for v in REAL_PALADIN_X if v != 5030),
          "%s: real 13 X values: only 5030 snaps (onto 5020), every other value is its own grid line" % tag)
    xs = sorted(set(s.values()))
    sg = sorted(((b - a, i) for i, (a, b) in enumerate(zip(xs, xs[1:]))), reverse=True)
    check(len(xs) == 12 and [g for g, _ in sg[:3]] == [2260, 2200, 600]
          and sorted(i for _, i in sg[:2]) == [3, 7],
          "%s: gutters on the SNAPPED values: 2260 / 2200 after the 4th and 8th line, next gap 600 (clear split)" % tag)

    # ---- The bug, reproduced on the raw values -------------------------------
    lua.execute(paladin_tree())
    raw_prot = lua.eval("(function() local n = {} for _, v in ipairs({5020, 5030, 5620, 6220, 6820}) do"
                        " n[#n + 1] = { posX = v } end return select(2, R2F.Talents.GridRanks(n, 'posX')) end)()")
    check(raw_prot == 5, "%s: raw ranking counts 5 Protection columns (the bug)" % tag)
    FRACTION = TL.SNAP_FRACTION   # the shipped value; restored after each sanity flip
    TL.SNAP_FRACTION = 0
    check(read() is None, "%s: sanity: tolerance off -> the real tree reads nil (reproduces the live failure)" % tag)
    TL.SNAP_FRACTION = FRACTION

    # ---- The real tree, every possible placement of the jitter --------------
    variants = [(i,) for i in PROT_COL0] + [tuple(PROT_COL0[:k] + PROT_COL0[k + 1:]) for k in range(3)]
    for jit in variants:
        lua.execute(paladin_tree(jitter_ids=jit))
        trees = read()
        ok = trees is not None and len(trees) == 3
        check(ok, "%s: real Paladin tree, 5030 on %s: ReadTrees succeeds" % (tag, jit))
        if not ok:
            continue
        check([len(trees[t]) for t in (1, 2, 3)] == [17, 16, 17] and cols_per_pane(trees) == [4, 4, 4],
              "%s: 5030 on %s: 17/16/17 talents, 4/4/4 columns (got %s)" % (tag, jit, cols_per_pane(trees)))
        check(layout_of(trees) == want, "%s: 5030 on %s: all 50 nodes at Wowhead's pane/row/col" % (tag, jit))

    # ---- End to end: link + hash == the site's talentcalc.js ---------------
    jit_name = paladin_name(1, PROT_COL0[0], 1, 0)       # Protection row 1 col 0, at 5030
    scen = [{"name": "none", "cls": "paladin", "ranks": {}},
            {"name": "jittered node", "cls": "paladin",
             "ranks": {"Prot r0c1": 5, jit_name: 3, "Holy r0c2": 2, "Ret r0c1": 4}}]
    tmp = os.path.join(tempfile.mkdtemp(), "paladin_fixture.json")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(paladin_wowhead_fixture(scen), f)
    js = talent_js(tmp)
    lua.execute("TEST.classToken = 'PALADIN'")
    for sc, out in zip(scen, js["scenarios"]):
        lua.execute(paladin_tree(ranks=sc["ranks"]))
        check(out["points"] == out["total"], "%s: sanity: talentcalc.js took every preset point (%s)" % (tag, sc["name"]))
        link = TL.LinkBody(TL.ClassId(), read())
        check(link == out["link"], "%s: real Paladin tree, %s: link %r == talentcalc.js %r" % (tag, sc["name"], link, out["link"]))
        check(lua.eval("R2F.Talents.MyBuildLink()") == SITE_TALENTS + out["link"],
              "%s: %s: Copy my build link == the site's" % (tag, sc["name"]))
    check(js["scenarios"][1]["link"].startswith("paladin/02-503-4~"),
          "%s: sanity: the jittered node's 3 points are Protection's digit 3 (row 1 col 0, after row 0's two)" % tag)
    lua.execute("TEST.classToken = nil")

    # ---- Holy unchanged: no jitter -> snapping is a no-op -------------------
    lua.execute(paladin_like_tree())
    lua.execute("NOJIT = {} for _, t in ipairs(TEST.traitTree.trees[1100]) do NOJIT[#NOJIT + 1] = t end")
    check(lua.eval("(function() for _, key in ipairs({'posX', 'posY'}) do local m = R2F.Talents.GridSnap(NOJIT, key)"
                   " for v, s in pairs(m) do if v ~= s then return false end end end return true end)()") is True,
          "%s: no jitter (the 13.10 tree with the 8 real Holy nodes): every value snaps to itself (no-op)" % tag)
    real8 = [v[0] for v in REAL_HOLY_NODES.values()] + [v[1] for v in REAL_HOLY_NODES.values()]
    check(all(k == v for k, v in snap(real8).items()), "%s: the 8 real Holy nodes' X/Y: no-op" % tag)

    # ---- Synthetic: jitter in Y (never seen; defensive) ----------------------
    nudge_y = {105698: (0, 7), 105694: (0, -9)}            # Ret row 3 down 7, Ret row 4 up 9
    lua.execute(paladin_tree(nudge=nudge_y))
    trees = read()
    check(trees is not None and layout_of(trees) == want,
          "%s: synthetic Y jitter (+7 / -9 on two rows): still 7 tiers, every node in place" % tag)
    TL.SNAP_FRACTION = 0
    check(read() is None, "%s: sanity: that Y jitter without tolerance = 9 tiers -> nil" % tag)
    TL.SNAP_FRACTION = FRACTION

    # ---- Synthetic: several jitter pairs, both directions, both axes --------
    nudge_multi = {105327: (-6, 0), 105699: (12, 0), 105705: (0, 4), 105625: (-3, -3)}
    lua.execute(paladin_tree(jitter_ids=(PROT_COL0[1],), nudge=nudge_multi))
    trees = read()
    check(trees is not None and layout_of(trees) == want and cols_per_pane(trees) == [4, 4, 4],
          "%s: synthetic: 5 jitter pairs (X and Y, + and -, all three panes): 4/4/4, every node in place" % tag)

    # ---- Synthetic: other grid steps (the tolerance is relative) ------------
    for k, desc in ((0.1, "step 60 (a fixed 100-unit threshold would merge real columns)"),
                    (10, "step 6000, jitter 100 (a fixed small threshold would miss it)"),
                    (0.37, "step 222, odd offset")):
        lua.execute(paladin_tree(transform=lambda x, y, k=k: (x * k + 13, y * k - 5)))
        trees = read()
        check(trees is not None and layout_of(trees) == want, "%s: synthetic %s: every node in place" % (tag, desc))
    check(snap([0, 300, 6000, 12000, 18000])[300] == 0, "%s: step 6000: jitter of 300 (5%%) snaps" % tag)
    check(distinct_after([0, 60, 120, 180, 1]) == 4, "%s: step 60: jitter of 1 snaps, the 4 columns stay" % tag)

    # ---- Not too aggressive: real columns closer than usual stay apart ------
    # A pane whose columns 2 and 3 are only a third of a step apart (200 vs
    # 600). Intentional layout, NOT jitter: it must read as 4 columns. This
    # fails if the tolerance were raised to a third of a step or more.
    tight = [PALADIN_PANE_X[0], PALADIN_PANE_X[1], [9080, 9680, 9880, 10480]]
    lua.execute(paladin_tree(pane_x=tight))
    trees = read()
    check(trees is not None and layout_of(trees) == want and cols_per_pane(trees) == [4, 4, 4],
          "%s: real columns 200 apart (1/3 step) are NOT merged: Retribution keeps 4 columns" % tag)
    check(distinct_after([0, 600, 800, 1400, 2000]) == 5, "%s: GridSnap keeps a 1/3-step gap" % tag)
    check(distinct_after([0, 600, 750, 1350, 1950]) == 5, "%s: GridSnap keeps a 1/4-step gap" % tag)
    TL.SNAP_FRACTION = 0.4
    t2 = read()
    check(t2 is None or layout_of(t2) != want,
          "%s: sanity: with a too-aggressive tolerance (0.4) the tight tree no longer reads right" % tag)
    TL.SNAP_FRACTION = FRACTION

    # ---- Fail-safe: jitter on most gaps -> nothing merges -> nil, not a guess
    check(distinct_after([0, 10, 600, 610, 1200, 1210, 1800, 1810]) == 8,
          "%s: jitter on every column (median gap = jitter): nothing snaps" % tag)
    # Every column split in two (odd rows +10): exactly half the X gaps (11 of
    # 22) are jitter. The UPPER median still lands on a real step: reads right.
    half = {nid: (10, 0) for layout in PALADIN_LAYOUT for nid, r, _, _ in layout if r % 2 == 1}
    lua.execute(paladin_tree(nudge=half))
    t3 = read()
    check(t3 is not None and layout_of(t3) == want, "%s: half the X gaps are jitter: upper median, still right" % tag)
    # Every column split in three (+0 / +10 / +20 by row): jitter is the
    # majority, the median is a jitter gap, nothing snaps -> more than 4
    # columns -> refused.
    most = {nid: (10 * (r % 3), 0) for layout in PALADIN_LAYOUT for nid, r, _, _ in layout}
    lua.execute(paladin_tree(nudge=most))
    check(read() is None, "%s: jitter on most X gaps: refused (nil), not guessed" % tag)
    # Chaining: small gaps in a row don't pull separate lines into one cluster.
    check(distinct_after([0, 600, 1200, 1800, 2400, 3000, 50, 100, 150]) == 7,
          "%s: a run of 50-unit steps is measured from the cluster's first value (no chaining)" % tag)
    lua.execute("TEST.traitTree = nil")


# 13.12: the realistic WoW Forever client for the "traits" learning tests: no
# Classic talent API at all, plus the C_Traits write stubs in the given model.
def forever_setup(model="staged", extra=""):
    return ("GetTalentInfo = nil LearnTalent = nil GetTalentPrereqs = nil AddPreviewTalentPoints = nil "
            "LearnPreviewTalents = nil TEST.installTraitWrites(%r) %s" % (model, extra))


def trait_calls(c):
    return lua_table_to_list(c.ev("TEST.traitCalls"))


def purchases(c):
    return [x[len("purchase:"):] for x in trait_calls(c) if x.startswith("purchase:")]


def commits(c):
    return trait_calls(c).count("commit")


def staged_of(c, name):
    return c.ev("(function() for _, l in ipairs(TEST.talentTabs) do for _, x in ipairs(l) do "
                "if x.name == %r then return x.staged or 0 end end end end)()" % name)


def test_talent_traits_learning(templates):
    """13.12: the "traits" learning mode (C_Traits.PurchaseRank + CommitConfig,
    one point at a time, two-way read-back, guided fallback) driven through the
    real Talents tab on a WoW Forever-like client, against fake trait servers
    (wow_stubs.lua T.installTraitWrites): staged + commit, immediate, async,
    staged without a commit, and every failure switch."""
    tag = "templates" if templates else "fallbacks"
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    raw = fxt["talents"]
    js = talent_js()
    W = js["classes"]["warrior"]
    wh = js["hashes"]["warrior"]
    deep = fxt["scenarios"][5]                 # 17 points, the step-10 build
    link = "%swarrior/%s~%s" % (SITE_TALENTS, deep["code"], wh)
    order17 = (["Deflection"] * 5 + ["Booming Voice"] * 5 + ["Shield Specialization"]
               + ["Tactical Mastery"] * 5 + ["Anger Management"])
    STOP_COMBAT = "Stopped: you entered combat. %d of %d learned. Click Learn talents to continue."
    HINT = None

    def ctx(model="staged", ranks=None, pts=17, lnk=link, extra=""):
        return LearnCtx(templates, ranks or {}, pts, lnk, raw, W, forever_setup(model, extra))

    def drain(c):
        while c.ev("#TEST.traitQueue") > 0:
            c.T.traitServer(1)

    def exact_build(c):
        return all(c.rank(n) == v for n, v in deep["ranks"].items())

    # ---- Mode detection ------------------------------------------------------------
    c = ctx()
    HINT = c.ev("R2F.L.TALENT_BLOCKED_HINT")
    check(c.ev("R2F.Talents.LearnMode()") == "traits", "%s: Forever client + C_Traits.PurchaseRank -> 'traits' mode" % tag)
    d = LearnCtx(templates, {}, 17, link, raw, W, "TEST.installTraitWrites('staged')")
    check(d.ev("R2F.Talents.LearnMode()") == "direct",
          "%s: Classic API present too -> still 'direct' (Classic path unchanged, traits only as its alternative)" % tag)
    d = ctx(extra="C_Traits.GetNodeInfo = nil")
    check(d.ev("R2F.Talents.LearnMode()") == "none", "%s: C_Traits without GetNodeInfo -> none" % tag)
    d = ctx(extra="C_Traits.PurchaseRank = 'not a function'")
    check(d.ev("R2F.Talents.LearnMode()") == "none", "%s: PurchaseRank not a function -> none" % tag)

    # ---- Order: the shared plan, untouched; points carry their node id --------------
    lp = c.ev("(function() local o = {} for i, p in ipairs(R2F.Talents.LearnPoints(R2F.TalentPanel.Result().plan))"
              " do o[i] = p.name .. '>' .. p.target .. '>' .. tostring(p.nodeID) end return o end)()")
    lp = lua_table_to_list(lp)
    check([s.split(">")[0] for s in lp] == order17, "%s: traits mode learns in the same tier/tree/column order" % tag)
    check(all(s.split(">")[2] != "nil" for s in lp), "%s: every point carries its trait node id" % tag)
    nid = c.ev("(function() for _, t in ipairs(R2F.Talents.ReadTrees()) do for _, x in ipairs(t) do"
               " if x.name == 'Deflection' then return x.nodeID end end end end)()")
    check(lp[0].split(">")[2] == str(nid), "%s: the node id is the reader's own (ReadTrees) for that talent" % tag)

    # ---- Popup; Cancel writes nothing -------------------------------------------------
    check(c.enabled(c.learn) is True, "%s: traits: learnable -> Learn enabled" % tag)
    c.click(c.learn)
    check(c.popup() == "Learn 17 talent points? Only a trainer reset can undo this.", "%s: traits: same 13.4 popup" % tag)
    c.lua.execute("R2FConfirm.no:Click()")
    check(c.ev("TEST.talentWrites") == 0 and trait_calls(c) == [] and c.status().phase == "idle",
          "%s: traits: popup Cancel writes nothing" % tag)

    # ---- Full run, staged model (retail-like): purchase, commit, wait, verify -------
    c.T.calls = c.lua.table()
    c.click(c.learn)
    c.accept()
    check(trait_calls(c) == ["purchase:Deflection", "commit"] and c.status().phase == "learning"
          and c.status().mode == "traits", "%s: Learn -> one purchase + one commit, then waits: %s" % (tag, trait_calls(c)))
    check(staged_of(c, "Deflection") == 1 and c.rank("Deflection") == 0,
          "%s: (stub) the point is staged, not applied, until the server answers" % tag)
    check(c.text(c.learn) == "Learning 1 / 17" and c.enabled(c.learn) is False and c.text(c.cancel) == "Stop"
          and c.enabled(c.previewb) is False and c.ev(c.edit + ".__enabled") is False,
          "%s: traits: 'Learning 1 / 17', tab locked, Stop" % tag)
    c.T.fire("TRAIT_TREE_CURRENCY_INFO_UPDATED", 1100)
    c.T.fire("CHARACTER_POINTS_CHANGED")
    check(len(purchases(c)) == 1 and c.status().phase == "learning",
          "%s: events without the applied point don't advance or stop the run" % tag)
    c.T.traitServer(1)
    check(purchases(c) == ["Deflection"] * 2 and commits(c) == 2 and c.text(c.learn) == "Learning 2 / 17",
          "%s: next point only after TRAIT_CONFIG_UPDATED + read-back: %s" % (tag, c.text(c.learn)))
    labels = []
    while c.ev("#TEST.traitQueue") > 0:
        c.T.traitServer(1)
        labels.append(c.text(c.learn))
    check(purchases(c) == order17 and commits(c) == 17, "%s: whole run: 17 purchases in order, 17 commits" % tag)
    check(labels[:2] == ["Learning 3 / 17", "Learning 4 / 17"] and labels[-1] == "Learn this build",
          "%s: traits: label counts up, back to 'Learn this build'" % tag)
    check(exact_build(c) and c.ev("TEST.talentPoints") == 0 and all(staged_of(c, n) == 0 for n in deep["ranks"]),
          "%s: traits: the game has exactly the build, nothing left staged" % tag)
    check(c.said("Learned 17 talent points.") and c.status().phase == "done" and "Learned 17 talent points." in c.status_line(),
          "%s: traits: 'Learned 17 talent points.' in chat and on the tab" % tag)
    check(c.ev("TEST.talentWrites") == 34, "%s: traits: exactly 34 writes (17 x purchase + commit)" % tag)
    nchat = len(c.chat())
    c.T.runTimers()
    check(len(c.chat()) == nchat and c.status().phase == "done" and len(purchases(c)) == 17,
          "%s: traits: stale timeouts after success do nothing" % tag)
    check(len(lua_table_to_list(c.T.calls)) == 0, "%s: traits: no macro API calls" % tag)
    check(c.ev("R2F.TalentPanel.Result().plan.summary") == "You already have this whole build.",
          "%s: traits: afterwards the preview shows the whole build" % tag)
    # Fewer points: only the 'now' points; singular.
    c = ctx(pts=12)
    c.click(c.learn)
    check(c.popup() == "Learn 12 talent points? Only a trainer reset can undo this.", "%s: traits: popup counts 'now' points" % tag)
    c.accept()
    drain(c)
    check(purchases(c) == order17[:12] and c.said("Learned 12 talent points."), "%s: traits: partial build, first 12 in order" % tag)
    c = ctx(pts=1, lnk="warrior/1~" + wh)
    c.click(c.learn)
    c.accept()
    drain(c)
    check(c.said("Learned 1 talent point.") and purchases(c) == ["Improved Heroic Strike"], "%s: traits: single point" % tag)

    # ---- Immediate model (no commit): event-driven, and timeout-only ----------------
    c = ctx("immediate")
    c.click(c.learn)
    c.accept()
    check(trait_calls(c) == ["purchase:Deflection"], "%s: immediate: no CommitConfig on this client -> purchase only" % tag)
    drain(c)
    check(purchases(c) == order17 and exact_build(c) and c.said("Learned 17 talent points."),
          "%s: immediate: full run on TRAIT_CONFIG_UPDATED" % tag)
    c = ctx("immediate")
    c.click(c.learn)
    c.accept()
    c.lua.execute("TEST.traitQueue = {}")      # never any event: only the timeouts' read-backs
    for _ in range(17):
        c.T.runTimersOnce()
        c.lua.execute("TEST.traitQueue = {}")
    check(purchases(c) == order17 and exact_build(c) and c.said("Learned 17 talent points."),
          "%s: immediate: no events at all -> each timeout's read-back confirms (rank AND free points)" % tag)

    # ---- Async model (delayed TRAIT_CONFIG_UPDATED, server applies later) --------------
    c = ctx("async")
    c.click(c.learn)
    c.accept()
    check(c.rank("Deflection") == 0 and c.status().phase == "learning", "%s: async: sent, nothing applied yet" % tag)
    drain(c)
    check(purchases(c) == order17 and exact_build(c) and c.said("Learned 17 talent points.")
          and c.ev("R2F.Talents.LearnMode()") == "traits", "%s: async: full run, stays in traits mode" % tag)

    # ---- A rejected purchase mid-run: stop, learning off, nothing more fired --------
    c = ctx()
    c.click(c.learn)
    c.accept()
    c.T.traitServer(3)                          # 3 applied; the 4th is in flight
    c.T.purchaseRejects = True
    c.T.traitServer(1)                          # 4th applied -> 5th purchase refused
    want = "Stopped at Deflection: the game didn't accept the point. 4 of 17 learned. " + HINT
    check(c.status().phase == "stopped" and c.said(want), "%s: refused purchase -> stop + blocked hint: %s" % (tag, c.chat()[-1:]))
    check(want in c.status_line(), "%s: refused purchase: red line on the tab" % tag)
    check(purchases(c) == ["Deflection"] * 5 and commits(c) == 4, "%s: the refused purchase isn't committed" % tag)
    check(c.ev("R2F.Talents.LearnMode()") == "none", "%s: anything unexpected -> off for the session" % tag)
    writes = c.ev("TEST.talentWrites")
    c.T.purchaseRejects = False
    c.T.fire("TRAIT_CONFIG_UPDATED", 7001)
    c.T.runTimers()
    check(c.ev("TEST.talentWrites") == writes, "%s: stays stopped on later events / timers" % tag)
    c.click(c.learn)
    check(c.popup() is None and c.said(c.ev("R2F.L.TALENT_UNAVAILABLE")) and c.ev("TEST.talentWrites") == writes,
          "%s: Learn now only says addon learning is off: no popup, no C_Traits write" % tag)
    c.lua.execute("R2F.Talents.ResetSession()")
    check(c.ev("R2F.Talents.LearnMode()") == "traits", "%s: a new session (/reload) tries traits again" % tag)
    # PurchaseRank raising.
    c = ctx(extra="TEST.purchaseError = 'some client error'")
    c.click(c.learn)
    c.accept()
    check(c.said("Stopped at Deflection: the game didn't accept the point. 0 of 17 learned. " + HINT)
          and commits(c) == 0 and c.ev("R2F.Talents.LearnMode()") == "none", "%s: PurchaseRank error -> refused, off" % tag)
    # CanEditConfig says no: nothing purchased at all.
    c = ctx(extra="C_Traits.CanEditConfig = function() return false, 'nope' end")
    c.click(c.learn)
    c.accept()
    check(c.ev("TEST.talentWrites") == 0 and c.status().phase == "stopped" and c.ev("R2F.Talents.LearnMode()") == "none",
          "%s: CanEditConfig false -> stopped before any purchase, off" % tag)
    # The node's own canPurchaseRank = false: tier/prerequisite stop, nothing sent.
    c = ctx(extra="TEST.canPurchaseRank = false")
    c.click(c.learn)
    c.accept()
    check(c.said("Stopped at Deflection: its tier or prerequisite isn't met in your game. 0 of 17 learned.")
          and c.ev("TEST.talentWrites") == 0, "%s: canPurchaseRank false -> 'locked' stop, nothing sent" % tag)
    # Shared re-verification still runs first (tier rule on live ranks).
    c = ctx(pts=1, lnk="warrior/0001~" + wh)
    c.click(c.learn)
    c.accept()
    check(c.said("Stopped at Improved Charge: its tier or prerequisite isn't met in your game. 0 of 1 learned.")
          and c.ev("TEST.talentWrites") == 0, "%s: traits: tier re-check stops before PurchaseRank" % tag)
    # ADDON_ACTION_FORBIDDEN for PurchaseRank: stopped at once.
    c = ctx(extra="TEST.purchaseForbidden = true")
    c.click(c.learn)
    c.accept()
    check(c.status().phase == "stopped" and commits(c) == 0 and c.ev("R2F.Talents.LearnMode()") == "none"
          and c.said("Stopped at Deflection: the game didn't accept the point. 0 of 17 learned. " + HINT),
          "%s: ADDON_ACTION_FORBIDDEN on PurchaseRank -> stop, no commit, off" % tag)
    c = ctx()
    c.T.fire("ADDON_ACTION_FORBIDDEN", "OtherAddon", "C_Traits.PurchaseRank()")
    c.T.fire("ADDON_ACTION_BLOCKED", "RoadToForever", "CastSpellByName()")
    check(c.ev("R2F.Talents.LearnMode()") == "traits", "%s: other addons' / other functions' events ignored" % tag)
    c.T.fire("ADDON_ACTION_BLOCKED", "RoadToForever", "LearnTalent()")
    check(c.ev("R2F.Talents.LearnMode()") == "traits", "%s: a LearnTalent block says nothing about C_Traits" % tag)

    # ---- Read-back catches a false success ------------------------------------------
    c = ctx(extra="TEST.purchaseLies = true")
    c.click(c.learn)
    c.accept()
    check(trait_calls(c) == ["purchase:Deflection"] and c.status().phase == "learning",
          "%s: 'true' that changed nothing: nothing to commit, waiting" % tag)
    c.T.fire("TRAIT_CONFIG_UPDATED", 7001)
    check(c.status().phase == "learning", "%s: an event alone proves nothing" % tag)
    c.T.runTimers()
    check(c.said("Stopped at Deflection: the game didn't accept the point. 0 of 17 learned. " + HINT)
          and c.rank("Deflection") == 0 and len(purchases(c)) == 1 and c.ev("R2F.Talents.LearnMode()") == "none",
          "%s: false success caught by the read-back at the timeout; off" % tag)
    # activeRank that counts STAGED ranks (field semantics differ) + no commit
    # function: the rank alone would say "learned"; the free points don't.
    c = ctx("stagedNoCommit", extra="TEST.activeIncludesStaged = true")
    c.click(c.learn)
    c.accept()
    c.T.fire("TRAIT_TREE_CURRENCY_INFO_UPDATED", 1100)
    check(c.status().phase == "learning", "%s: activeRank includes staged: rank says yes, free points say no -> still waiting" % tag)
    c.T.runTimers()
    staged_msg = ("Stopped at Deflection: the point is waiting in Blizzard's talent window but wasn't applied. "
                  "Click Apply Changes there to keep it, or undo it there. 0 of 17 learned. " + HINT)
    check(c.said(staged_msg) and c.status().done == 0 and len(purchases(c)) == 1,
          "%s: ... never counted as learned; 'waiting in Blizzard's window' stop: %s" % (tag, c.chat()[-1:]))
    c.T.playerApply()
    check(c.said("The point in Deflection arrived late after all. 1 of 17 learned. Click Learn talents to continue.")
          and c.ev("R2F.Talents.LearnMode()") == "none",
          "%s: player's Apply Changes -> counted late; the session stays off" % tag)
    # The same semantics WITH CommitConfig: committed, then really confirmed.
    c = ctx(extra="TEST.activeIncludesStaged = true")
    c.click(c.learn)
    c.accept()
    drain(c)
    check(c.said("Learned 17 talent points.") and exact_build(c) and commits(c) == 17,
          "%s: activeRank-includes-staged client with CommitConfig: every point committed and confirmed" % tag)
    # Staged, no CommitConfig (normal fields): handed to the player's Apply Changes.
    c = ctx("stagedNoCommit")
    c.click(c.learn)
    c.accept()
    check(staged_of(c, "Deflection") == 1 and commits(c) == 0, "%s: no CommitConfig: the point stays staged" % tag)
    c.T.runTimers()
    check(c.said(staged_msg) and c.ev("R2F.Talents.LearnMode()") == "none", "%s: no CommitConfig -> 'Apply Changes' stop, off" % tag)
    c.click(c.learn)
    check(c.popup() is None and c.said(c.ev("R2F.L.TALENT_UNAVAILABLE")) and c.ev("TEST.talentWrites") == 1,
          "%s: ... Learn only says it is off, nothing more written" % tag)

    # ---- Commit failures --------------------------------------------------------------
    c = ctx(extra="TEST.commitRejects = true")
    c.click(c.learn)
    c.accept()
    c.T.runTimers()
    check(c.said(staged_msg) and c.status().phase == "stopped" and c.ev("R2F.Talents.LearnMode()") == "none",
          "%s: CommitConfig keeps returning false -> retried, then stop ('waiting in Blizzard's window'), off" % tag)
    # A commit that answers false once or twice (still busy with the last one) is asked again and the run goes on.
    c = ctx(extra="TEST.commitRejectsTimes = 2")
    c.click(c.learn)
    c.accept()
    for _ in range(80):
        c.T.runShortTimers()
        drain(c)
    check(c.said("Learned 17 talent points.") and exact_build(c) and c.ev("R2F.Talents.LearnMode()") == "traits",
          "%s: CommitConfig false twice, then fine -> the retries carry the run to the end" % tag)
    c = ctx(extra="TEST.commitError = 'boom'")
    c.click(c.learn)
    c.accept()
    check(c.said(staged_msg), "%s: CommitConfig raising -> same stop" % tag)
    c = ctx(extra="TEST.commitServerFails = true")
    c.click(c.learn)
    c.accept()
    c.T.fire("CONFIG_COMMIT_FAILED", 9999)
    check(c.status().phase == "learning", "%s: CONFIG_COMMIT_FAILED for another config is ignored" % tag)
    c.T.traitServer()
    check(c.said(staged_msg) and c.status().phase == "stopped" and len(lua_table_to_list(c.T.timers)) >= 1,
          "%s: CONFIG_COMMIT_FAILED -> stop at once, without waiting for the timeout" % tag)
    c = ctx(extra="TEST.serverRejects = true")
    c.click(c.learn)
    c.accept()
    c.T.traitServer()
    c.T.runTimers()
    check(c.said(staged_msg) and c.rank("Deflection") == 0, "%s: server silently applies nothing -> timeout stop" % tag)

    # ---- Combat mid-run ---------------------------------------------------------------
    c = ctx()
    c.click(c.learn)
    c.accept()
    c.T.traitServer(5)                          # 5 applied; the 6th purchased + committed
    writes = c.ev("TEST.talentWrites")
    c.combat(True)
    check(c.said(STOP_COMBAT % (5, 17)) and c.status().phase == "stopped", "%s: traits: combat -> stop at once" % tag)
    check(c.enabled(c.learn) is False, "%s: traits: Learn greyed out in combat" % tag)
    c.T.traitServer()                           # the commit in flight lands anyway
    check(c.said(STOP_COMBAT % (6, 17)), "%s: traits: the point in flight is counted when it lands" % tag)
    c.T.runTimers()
    c.lua.execute("R2F.TalentPanel.Learn()")
    check(c.ev("TEST.talentWrites") == writes and c.popup() is None, "%s: traits: nothing written in combat" % tag)
    c.combat(False)
    c.click(c.learn)
    check(c.popup() is None and c.text(c.learn) == "Learning 7 / 17" and c.status().mode == "traits",
          "%s: traits: resume after combat from 7 / 17, still traits" % tag)
    drain(c)
    check(purchases(c) == order17 and exact_build(c) and c.said("Learned 17 talent points."),
          "%s: traits: resumed run completes, exactly the build" % tag)
    c = ctx()
    c.click(c.learn)
    c.accept()
    c.lua.execute("R2F.inCombat = true")
    c.T.traitServer(1)
    check(c.said(STOP_COMBAT % (1, 17)) and len(purchases(c)) == 1, "%s: traits: combat flag checked before every purchase" % tag)
    # Popup accepted in combat: queued, starts after.
    c = ctx()
    c.click(c.learn)
    c.combat(True)
    c.accept()
    check(c.ev("TEST.talentWrites") == 0 and c.status().phase == "queued" and c.text(c.learn) == "After combat",
          "%s: traits: accepted in combat -> queued, nothing written" % tag)
    c.combat(False)
    check(purchases(c) == ["Deflection"] and c.status().mode == "traits", "%s: traits: starts on PLAYER_REGEN_ENABLED" % tag)
    drain(c)
    check(c.said("Learned 17 talent points."), "%s: traits: queued run completes" % tag)

    # ---- No double send ----------------------------------------------------------------
    c = ctx()
    c.click(c.learn)
    c.accept()
    c.T.traitServer(10)                         # Shield Specialization (11th, 1 rank) in flight
    check(purchases(c)[-1] == "Shield Specialization", "%s: (setup) Shield Specialization in flight" % tag)
    c.click(c.cancel)
    c.click(c.learn)
    check(purchases(c).count("Shield Specialization") == 1 and c.status().phase == "learning",
          "%s: traits: Stop + Learn at once waits for the point in flight" % tag)
    drain(c)
    c.T.runTimers()
    check(purchases(c) == order17 and c.rank("Shield Specialization") == 1 and exact_build(c)
          and c.said("Learned 17 talent points."), "%s: traits: no double send, Shield Specialization 1 / 1" % tag)
    # The commit got lost: in traits mode it is NEVER re-sent (a second purchase
    # could stack on an invisible one); it's reported, learning goes off.
    c = ctx()
    c.click(c.learn)
    c.accept()
    c.T.traitServer(10)
    c.click(c.cancel)
    c.lua.execute("TEST.traitQueue = {}")
    c.click(c.learn)
    c.T.runTimersOnce()
    check(purchases(c).count("Shield Specialization") == 1 and c.status().phase == "stopped"
          and c.said(staged_msg.replace("Deflection", "Shield Specialization").replace("0 of 17", "10 of 17")),
          "%s: traits: a lost commit is not re-sent; stop says it's waiting in Blizzard's window: %s" % (tag, c.chat()[-1:]))
    c.T.playerApply()
    check(c.rank("Shield Specialization") == 1 and c.said("The point in Shield Specialization arrived late after all. "
                                                          "11 of 17 learned. Click Learn talents to continue."),
          "%s: ... the player's Apply Changes lands it once, counted late" % tag)
    # Player's own un-applied changes in Blizzard's window: never committed by us.
    c = ctx()
    c.T.playerStage(1, c.index_of("Improved Heroic Strike"))
    c.click(c.learn)
    c.accept()
    pend = ("Stopped: Blizzard's talent window has changes that aren't applied yet. Apply or undo them there first. "
            "0 of 17 learned. Click Learn talents to continue.")
    check(c.said(pend) and c.ev("TEST.talentWrites") == 0, "%s: staged changes of the player's -> stop before any write" % tag)
    check(c.ev("R2F.Talents.LearnMode()") == "traits", "%s: ... no switch-off for that (nothing was sent)" % tag)
    c.lua.execute("for _, x in ipairs(TEST.talentTabs[1]) do x.staged = 0 end")    # player undoes it
    c.click(c.learn)
    check(c.popup() is None and purchases(c) == ["Deflection"], "%s: ... undone -> Learn continues, no popup" % tag)
    drain(c)
    check(c.said("Learned 17 talent points.") and c.rank("Improved Heroic Strike") == 0,
          "%s: ... and the run never applied the player's staged talent" % tag)
    # Same, on a client whose node fields can't show staging (activeRank counts
    # staged ranks): only the currency (with vs without staged) reveals it.
    # (A build talent, so the preview, which then sees it as applied, stays learnable.)
    c = ctx(extra="TEST.activeIncludesStaged = true")
    c.T.playerStage(1, c.index_of("Deflection"))
    c.preview(link)
    c.click(c.learn)
    c.accept()
    check(c.said(pend.replace("0 of 17", "0 of 16")) and c.ev("TEST.talentWrites") == 0,
          "%s: player's staged change invisible in node fields -> caught by the currency, nothing written" % tag)
    # Something staged appears between the purchase and the commit: no commit.
    c = ctx(extra="local P = C_Traits.PurchaseRank C_Traits.PurchaseRank = function(...) local r = P(...)"
                  " TEST.playerStage(1, 1) return r end")
    c.click(c.learn)
    c.accept()
    check(commits(c) == 0 and c.said(staged_msg), "%s: other staged changes right before the commit -> no commit" % tag)
    # Window closed mid-run; Stop + late answer.
    c = ctx()
    c.click(c.learn)
    c.accept()
    c.lua.execute("R2F.MainWindow.Hide()")
    drain(c)
    check(c.said("Learned 17 talent points."), "%s: traits: run finishes with the window closed" % tag)
    c = ctx()
    c.click(c.learn)
    c.accept()
    c.T.traitServer(2)
    c.click(c.cancel)
    check(c.said("Stopped. 2 of 17 learned. Click Learn talents to continue."), "%s: traits: Stop" % tag)
    c.T.traitServer()
    check(c.said("Stopped. 3 of 17 learned. Click Learn talents to continue.") and len(purchases(c)) == 3,
          "%s: traits: the point already sent is counted, nothing new sent" % tag)
    c.click(c.learn)
    drain(c)
    check(purchases(c) == order17 and c.said("Learned 17 talent points."), "%s: traits: resume after Stop" % tag)
    # A point spent elsewhere mid-run -> conflict -> stop (shared verify).
    c = ctx()
    c.click(c.learn)
    c.accept()
    c.T.traitServer(2)
    c.T.playerLearn(1, c.index_of("Improved Heroic Strike"))
    c.T.traitServer()
    check(c.said("Stopped: your talents changed while learning. 3 of 17 learned. Check the preview, then click Learn talents again."),
          "%s: traits: a point outside the build mid-run -> stop" % tag)

    # ---- Globals -----------------------------------------------------------------------
    new_globals = c.ev("""(function()
      local out = {}
      for k in pairs(_G) do if not BEFORE[k] then table.insert(out, k) end end
      table.sort(out) return table.concat(out, ",") end)()""").split(",")
    bad = [g for g in new_globals if g and g not in ("NS", "LBTN", "LHINT", "LST")
           and not g.startswith("TalentFrame") and g not in BINDING_GLOBALS
           and g not in ("SLASH_R2F1", "SLASH_R2FT1", "SLASH_R2FWAY1", "SLASH_R2FWAY2", "TomTom") and not g.startswith("R2F")]
    check(not bad, "%s: traits mode adds no globals: %s" % (tag, bad))


def test_free_points(templates):
    """13.12: unspent talent points. WoW Forever: C_Traits' tree currency (the
    real screenshot: 'Unspent Talents: 17' while the addon said 0). Classic:
    UnitCharacterPoints, unchanged. Neither: 'unknown', never a guessed 0."""
    tag = "templates" if templates else "fallbacks"
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    raw = fxt["talents"]
    js = talent_js()
    W = js["classes"]["warrior"]
    wh = js["hashes"]["warrior"]
    deep = fxt["scenarios"][5]
    link = "%swarrior/%s~%s" % (SITE_TALENTS, deep["code"], wh)

    def home(lua):
        lua.execute("R2F.MainWindow.Show('home') R2F.Home.Refresh()")
        return lua.eval("R2F.Home.Controls().talent.points:GetText()")

    # The screenshot's case: talents reset, 17 unspent; the legacy call says 0.
    c = LearnCtx(templates, {}, 17, link, raw, W, forever_setup("staged", "UnitCharacterPoints = function() return 0 end"))
    n, src = c.ev("R2F.Talents.FreePointsInfo()")
    check(n == 17 and src == "traits", "%s: Forever: 17 unspent from C_Traits' tree currency (legacy call says 0): %s %s" % (tag, n, src))
    check(c.ev("R2F.Minimap.FreeTalentPoints()") == 17 and c.ev("R2F.Talents.FreePoints()") == 17,
          "%s: Forever: minimap tooltip and the engine read the same 17" % tag)
    check(c.ev("R2F.TalentPanel.Result().plan.summary") == "This build uses 17 points. You have 17 free. All 17 will be learned."
          and c.enabled(c.learn) is True, "%s: Forever: the Talents tab sees the 17 points and Learn is enabled" % tag)
    check(home(c.lua) == "17 talent points waiting", "%s: Forever: Home says 17 talent points waiting" % tag)
    c.lua.execute("GameTooltip:SetOwner() R2F.Minimap.FillTooltip(GameTooltip)")
    check("17 free talent points" in lua_table_to_list(c.ev("GameTooltip.lines")), "%s: Forever: minimap tooltip line" % tag)
    # The applied amount: staged changes in Blizzard's window don't count yet.
    c.T.playerStage(1, c.index_of("Deflection"))
    check(c.ev("R2F.Talents.FreePoints()") == 17, "%s: staged (un-applied) changes don't lower the free points" % tag)
    args = c.ev("(function() local real = C_Traits.GetTreeCurrencyInfo local seen"
                " C_Traits.GetTreeCurrencyInfo = function(cfg, tree, ex) seen = { cfg, tree, tostring(ex) } return real(cfg, tree, ex) end"
                " R2F.Talents.FreePoints() C_Traits.GetTreeCurrencyInfo = real return seen end)()")
    check(lua_table_to_list(args) == [7001, 1100, "true"], "%s: called as (configID, treeID, excludeStagedChanges=true): %s"
          % (tag, lua_table_to_list(args)))
    # Odd answers -> unknown, never a guess.
    lua = c.lua
    lua.execute("REAL_TCI = C_Traits.GetTreeCurrencyInfo UnitCharacterPoints = nil")
    cases = [
        ("function() return { { traitCurrencyID = 1, quantity = 17 }, { traitCurrencyID = 2, quantity = 3 } } end", None),
        ("function() return { { traitCurrencyID = 1, quantity = 9 }, { traitCurrencyID = 2, quantity = 9 } } end", 9),
        ("function() return {} end", None),
        ("function() return { { traitCurrencyID = 1, quantity = -1 } } end", None),
        ("function() return { { traitCurrencyID = 1, quantity = 'x' } } end", None),
        ("function() return { { traitCurrencyID = 1 } } end", None),
        ("function() return nil end", None),
        ("function() error('boom') end", None),
        ("function() return { { quantity = 4 } } end", 4),
    ]
    for fn, want in cases:
        lua.execute("C_Traits.GetTreeCurrencyInfo = " + fn)
        check(lua.eval("(R2F.Talents.FreePointsInfo())") == want, "%s: currency answer %s -> %s" % (tag, fn, want))
    lua.execute("C_Traits.GetTreeCurrencyInfo = REAL_TCI")
    # One tree per pane sharing one currency: counted once, not three times.
    lua.execute("TEST.traitLayout = 'perPane'")
    check(lua.eval("(R2F.Talents.FreePointsInfo())") == 17, "%s: per-pane trees sharing a currency -> 17, not 51" % tag)
    lua.execute("TEST.traitLayout = 'single'")
    # No currency API on a trait client: the legacy call's 0 there is the bug
    # itself, so it's 'unknown'; a positive legacy answer is believed.
    lua.execute("C_Traits.GetTreeCurrencyInfo = nil UnitCharacterPoints = function() return 0 end")
    check(lua.eval("R2F.Talents.FreePointsInfo()") is None, "%s: trait client, no currency API, legacy 0 -> unknown" % tag)
    lua.execute("UnitCharacterPoints = function() return 4 end")
    n, src = lua.eval("R2F.Talents.FreePointsInfo()")
    check(n == 4 and src == "classic", "%s: trait client, no currency API, legacy 4 -> 4" % tag)
    # Neither works: unknown, said as such, Learn stays off.
    lua.execute("UnitCharacterPoints = nil")
    c.lua.execute("for _, l in ipairs(TEST.talentTabs) do for _, x in ipairs(l) do x.staged = 0 end end")
    c.lua.execute("R2F.MainWindow.Show('talents')")          # home() above switched tabs
    c.preview(link)
    plan = c.ev("R2F.TalentPanel.Result().plan")
    check(plan.freeKnown is False and plan.free == 0 and plan.learnable is False
          and plan.summary == c.ev("R2F.L.TALENT_SUMMARY_POINTS_UNKNOWN"),
          "%s: no usable answer -> 'couldn't read your free talent points', not 'No free talent points.'" % tag)
    check(c.enabled(c.learn) is False, "%s: unknown free points -> Learn disabled" % tag)
    c.lua.execute("R2F.TalentPanel.Learn()")
    check(c.popup() is None and c.ev("TEST.talentWrites") == 0, "%s: unknown free points -> Learn() refuses, nothing written" % tag)
    check(home(c.lua) == "Free talent points: couldn't read them", "%s: Home says it couldn't read them" % tag)
    check(c.ev("R2F.Minimap.FreeTalentPoints()") == 0, "%s: minimap: unknown counts as 0 (no tooltip line)" % tag)

    # Classic-era client (no trait config at all): UnitCharacterPoints, unchanged.
    cl = new_runtime(templates, before_load="C_Traits = nil C_SpecializationInfo = nil")
    T = cl.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    T.talentPoints = 5
    n, src = cl.eval("R2F.Talents.FreePointsInfo()")
    check(n == 5 and src == "classic" and cl.eval("R2F.Minimap.FreeTalentPoints()") == 5,
          "%s: Classic: UnitCharacterPoints('player') = 5 -> 5" % tag)
    check(home(cl) == "5 talent points waiting", "%s: Classic: Home line" % tag)
    T.talentPoints = 0
    n, src = cl.eval("R2F.Talents.FreePointsInfo()")
    check(n == 0 and src == "classic" and home(cl) == "",
          "%s: Classic: a real 0 shows no points line" % tag)
    cl.execute("UnitCharacterPoints = function() return nil end")
    check(cl.eval("R2F.Talents.FreePointsInfo()") is None, "%s: Classic: a non-number answer -> unknown" % tag)
    cl.execute("UnitCharacterPoints = nil")
    check(cl.eval("R2F.Talents.FreePointsInfo()") is None and cl.eval("R2F.Minimap.FreeTalentPoints()") == 0
          and home(cl) == "Free talent points: couldn't read them", "%s: no API at all -> unknown, no error" % tag)
    # Trait config not ready yet (right after login): the legacy call is used as on Classic.
    lua2 = new_runtime(templates)
    T2 = lua2.eval("TEST")
    T2.fire("ADDON_LOADED", "RoadToForever")
    T2.fire("PLAYER_LOGIN")
    T2.traitsReady = False
    T2.talentPoints = 3
    check(lua2.eval("(R2F.Talents.FreePointsInfo())") == 3, "%s: no trait config yet -> legacy call" % tag)


def test_talent_calc():
    """The sandbox calculator (TalentCalc.lua + the generated TalentData.lua): the real bundled trees of all nine
    classes, the site's rules, the share code and ~hash, the recommended builds, and (with the small fixture)
    the same digits and hash as the site's talentcalc.js."""
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("TC = R2F.TalentCalc TD = R2F.TalentData")
    classes = lua_table_to_list(lua.eval("TC.ORDER"))
    check(len(classes) == 9 and all(lua.eval("TC.Class(%r) ~= nil" % c) for c in classes), "calc: all nine classes are bundled")
    # Data shape: 3 trees, a 4 x 7 grid, talents in row/column order, sane prerequisites, a description per rank.
    check_fn = lua.eval("""function(c) local bad = {}
      for t, tree in ipairs(TC.Trees(c)) do
        local prev
        for k, x in ipairs(tree.talents) do
          if x.r < 0 or x.r > 6 or x.c < 0 or x.c > 3 then bad[#bad + 1] = x.n .. ' off the grid' end
          if prev and (x.r < prev.r or (x.r == prev.r and x.c <= prev.c)) then bad[#bad + 1] = x.n .. ' out of order' end
          if #x.d ~= x.m or x.m < 1 or x.m > 5 then bad[#bad + 1] = x.n .. ' ranks' end
          for _, q in ipairs(x.q) do if q[1] == k or q[1] < 1 or q[1] > #tree.talents or q[2] > tree.talents[q[1]].m then bad[#bad + 1] = x.n .. ' prerequisite' end end
          prev = x
        end
      end
      return table.concat(bad, '; ') end""")
    problems = []
    for cid in classes:
        n = lua.eval("#TC.Trees(%r)" % cid)
        if n != 3:
            problems.append("%s has %d trees" % (cid, n))
        out = check_fn(cid)
        if out:
            problems.append("%s: %s" % (cid, out))
    check(not problems, "calc: bundled trees are well-formed: %s" % problems)
    check(lua.eval("TC.Class('warrior').trees[1].name") == "Arms" and lua.eval("TC.Class('priest').trees[3].name") == "Shadow",
          "calc: tree names and order (Arms / Fury / Protection, Discipline / Holy / Shadow)")
    # Hash: the same algorithm as the site, over the names in link order (independent Python check).
    names_fn = lua.eval("""function(c) local o = {} for t, tree in ipairs(TC.Trees(c)) do local n = {}
      for k, x in ipairs(tree.talents) do n[k] = x.n end o[t] = table.concat(n, ',') end return table.concat(o, ';') end""")
    for cid in ("warrior", "priest", "mage"):
        check(lua.eval("TC.Hash(%r)" % cid) == ref_talent_hash(names_fn(cid)), "calc: ~hash of %s matches the reference" % cid)
    # Rules on real Warrior data.
    lua.execute("W = TC.New('warrior')")
    check(lua.eval("TC.Total(W)") == 0 and lua.eval("TC.Code(W)") == "", "calc: a new board is empty, code ''")
    check(lua.eval("TC.AddBlock(W, 1, 1)") is None, "calc: a row-1 talent can be taken")
    deep = lua.eval("(function() for k, x in ipairs(TC.Trees('warrior')[1].talents) do if x.r >= 2 then return k end end end)()")
    check(lua.eval("TC.AddBlock(W, 1, %d)" % deep) == "tier", "calc: a talent below row 1 needs points above it (tier)")
    check(lua.eval("TC.Add(W, 1, 1, true)") is True and lua.eval("TC.Rank(W, 1, 1)") == lua.eval("TC.Trees('warrior')[1].talents[1].m"),
          "calc: Shift adds up to the maximum rank")
    check(lua.eval("TC.AddBlock(W, 1, 1)") == "max", "calc: at the maximum rank: 'max'")
    check(lua.eval("TC.Remove(W, 1, 1, true)") is True and lua.eval("TC.Total(W)") == 0, "calc: remove all the way down")
    # A prerequisite blocks a talent until its ranks are there, and can't be removed while it is needed.
    pre = lua.eval("""(function() for t, tree in ipairs(TC.Trees('warrior')) do for k, x in ipairs(tree.talents) do
      if #x.q > 0 then return {t, k, x.q[1][1], x.q[1][2], x.r} end end end end)()""")
    if pre is not None:
        t, k, pk, pq, row = pre[1], pre[2], pre[3], pre[4], pre[5]
        lua.execute("""P = TC.New('warrior')
          local tree = TC.Trees('warrior')[%d]
          -- 5 points per row above, filled from the first talents, so only the prerequisite is missing
          for r = 0, %d - 1 do
            for j, x in ipairs(tree.talents) do if x.r == r and j ~= %d then TC.Add(P, %d, j, true) end end
          end""" % (t, row, pk, t))
        if lua.eval("TC.TierMet(P, %d, %d)" % (t, k)):
            check(lua.eval("TC.AddBlock(P, %d, %d)" % (t, k)) == "prereq", "calc: a talent without its prerequisite is blocked ('prereq')")
            lua.execute("for _ = 1, %d do TC.Add(P, %d, %d) end" % (pq, t, pk))
            lua.execute("TC.Add(P, %d, %d)" % (t, k))
            check(lua.eval("TC.Rank(P, %d, %d)" % (t, k)) == 1, "calc: with the prerequisite the talent can be taken")
            check(lua.eval("TC.CanRemove(P, %d, %d)" % (t, pk)) is False, "calc: the prerequisite can't be removed while it is needed")
    # Every recommended build respects the rules, and its code round-trips.
    builds = lua.eval("#TD.builds")
    check(builds >= 30, "calc: %d recommended builds bundled" % builds)
    bad = []
    for i in range(1, builds + 1):
        cls, lvl, role, name, code = [lua.eval("TD.builds[%d][%d]" % (i, j)) for j in range(1, 6)]
        total = lua.eval("(function() local c, ok = TC.FromCode(%r, %r) if not ok then return nil end return TC.Total(c) end)()" % (cls, code))
        if total is None:
            bad.append("%s %s %s" % (cls, name, code))
        elif total > 51:
            bad.append("%s %s has %s points" % (cls, name, total))
        elif lua.eval("(function() local c = TC.FromCode(%r, %r) return TC.Code(c) end)()" % (cls, code)) != code:
            bad.append("%s %s: code does not round-trip" % (cls, name))
    check(not bad, "calc: every recommended build is valid and round-trips: %s" % bad)
    # Wowhead's point order: every bundled one is followed, point for point, by the build order and by learning
    # (from nothing, and from a half-learned character with only some points free).
    lua.execute("""function GUIDECHECK(cls, code)
      local calc = TC.FromCode(cls, code)
      local guide, order = TC.GuideOrder(code), TC.Order(calc)
      if #guide ~= TC.Total(calc) or #order ~= #guide then return "length" end
      for i, p in ipairs(guide) do if order[i][1] ~= p[1] or order[i][2] ~= p[2] then return "build order " .. i end end
      for _, have in ipairs({ 0, 7 }) do
        local trees, codes = {}, {}
        for t, tree in ipairs(TC.Trees(cls)) do
          trees[t], codes[t] = {}, table.concat(calc.ranks[t])
          for k, x in ipairs(tree.talents) do
            trees[t][k] = { name = x.n, icon = x.i, tier = x.r + 1, column = x.c + 1, rank = 0, maxRank = x.m, index = k }
          end
        end
        for i = 1, have do local e = trees[guide[i][1]][guide[i][2]] e.rank = e.rank + 1 end
        local plan = R2F.Talents.Plan(trees, codes, 5)
        local points = R2F.Talents.LearnPoints(plan)
        if plan.learnNow ~= 5 or #points ~= 5 then return "count after " .. have end
        for i, p in ipairs(points) do
          if p.tab ~= guide[have + i][1] or p.index ~= guide[have + i][2] then return "learning " .. (have + i) end
        end
      end
      return true
    end""")
    guided, wrong = 0, []
    for i in range(1, builds + 1):
        cls, code = lua.eval("TD.builds[%d][1]" % i), lua.eval("TD.builds[%d][5]" % i)
        if lua.eval("TD.orders[%r] ~= nil" % code):
            guided += 1
            got = lua.eval("GUIDECHECK(%r, %r)" % (cls, code))
            if got is not True:
                wrong.append("%s %s: %s" % (cls, code, got))
    check(guided >= 40, "calc: %d recommended builds carry Wowhead's order" % guided)
    check(not wrong, "calc: Wowhead's order is legal and followed: %s" % wrong[:5])
    # Cap: filling greedily stops at exactly 51 and stays valid; then the reason is 'cap'.
    lua.execute("""G = TC.New('warrior')
      for _ = 1, 80 do
        for t = 1, 3 do for k = 1, #TC.Trees('warrior')[t].talents do TC.Add(G, t, k, true) end end
      end""")
    check(lua.eval("TC.Total(G)") == 51 and lua.eval("TC.Valid(G)") is True, "calc: greedy fill stops at 51 points and stays valid")
    check(lua.eval("""(function() for t, tree in ipairs(TC.Trees('warrior')) do for k = 1, #tree.talents do
      if TC.Rank(G, t, k) < tree.talents[k].m and TC.AddBlock(G, t, k) == 'cap' then return true end end end end)()""") is True,
          "calc: at 51 points the reason is 'cap'")
    # Invalid codes leave an empty board, like the site.
    check(lua.eval("(function() local c, ok = TC.FromCode('warrior', '9') return ok == false and TC.Total(c) == 0 end)()"),
          "calc: a rank past the maximum is refused")
    check(lua.eval("(function() local c, ok = TC.FromCode('warrior', '---5') return ok == false end)()"),
          "calc: points in a fourth tree are refused")
    check(lua.eval("TC.FromCode('nope', '1')") is None, "calc: unknown class -> nil")
    # Recommended: Tank, DPS, Healer order, level 60 first inside a role.
    rec = lua_table_to_list(lua.eval("(function() local o = {} for i, b in ipairs(TC.Recommended('paladin')) do o[i] = b.role .. b.level end return o end)()"))
    check(rec[:1] == ["Tank60"] and rec[-1] == "Healer60", "calc: recommended Paladin builds are ordered Tank, DPS, Healer: %s" % rec)

    # Same digits and hash as the site's talentcalc.js, on the small fixture (Wowhead's format).
    fxt = json.load(open(TALENT_FIXTURE, encoding="utf-8"))
    js = talent_js()
    use_fixture_data(lua, fxt["talents"], "warrior")
    check(lua.eval("TC.Hash('warrior')") == js["hashes"]["warrior"], "calc: the ~hash equals talentcalc.js's on the fixture")
    for sc in fxt["scenarios"]:
        if sc["cls"] != "warrior":
            continue
        lua.execute("S = TC.New('warrior')")
        for name, rank in sc["ranks"].items():
            lua.execute("""for t, tree in ipairs(TC.Trees('warrior')) do for k, x in ipairs(tree.talents) do
              if x.n == %r then S.ranks[t][k] = %d end end end""" % (name, rank))
        check(lua.eval("TC.Code(S)") == sc["code"], "calc: code for '%s' equals the site's (%r)" % (sc["name"], sc["code"]))


def test_talent_sandbox_ui(templates):
    """The Talents tab on the real bundled data: class circles, any class's trees, tooltips, sharing, recommended builds."""
    tag = "templates" if templates else "fallbacks"
    lua = new_runtime(templates)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("R2F.MainWindow.Show('talents')")
    find_frames(lua, "f.__kind == 'CheckButton' and f.talentClass ~= nil", "CIR")
    check(lua.eval("#CIR") == 9, "%s: nine class circles" % tag)
    # Priest on a Warrior: the Priest trees, with real names and tooltips; nothing changes for the character.
    lua.execute("R2F.TalentPanel.SelectClass('priest')")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == 'Discipline'", "DIS")
    check(lua.eval("#DIS") >= 1 and lua.eval("R2F.TalentPanel.Class()") == "priest", "%s: another class's trees open" % tag)
    check(lua.eval("""(function() local on = 0 for _, f in ipairs(CIR) do
      if f.r2fCheckRing and f.r2fCheckRing:IsShown() then on = on + 1 end end return on end)()""") == 1,
          "%s: exactly the selected class circle has the gold ring" % tag)
    cell = "R2F.TalentPanel.Cell(1, 1, 2)"
    check(lua.eval(cell + ".__shown") is True and lua.eval(cell + ".entry.name") != "", "%s: a Priest talent is drawn at row 1" % tag)
    lua.execute(cell + ":Fire('OnEnter')")
    lines = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(len(lines) >= 3 and lines[1].startswith("Rank 0 / "),
          "%s: tooltip has name, rank and text for a class you don't play: %s" % (tag, lines))
    lua.execute(cell + ".__scripts.OnClick(" + cell + ", 'LeftButton')")
    check(lua.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())") == 1 and lua.eval("TEST.talentWrites") == 0,
          "%s: clicking a Priest talent costs the Warrior nothing" % tag)
    # Recommended menu: DPS / Healer entries for Priest put a build on the board.
    lua.execute("R2F.UI.ContextMenu = function(items) MENU = items end R2F.TalentPanel.RecommendedMenu()")
    texts = lua_table_to_list(lua.eval("(function() local o = {} for i, it in ipairs(MENU) do o[i] = it.kind .. ':' .. it.text end return o end)()"))
    check(any(t.startswith("title:DPS") for t in texts) and any(t.startswith("title:Healer") for t in texts)
          and any("Shadow - Raid" in t for t in texts), "%s: recommended menu groups by role: %s" % (tag, texts))
    lua.execute("for _, it in ipairs(MENU) do if it.kind == 'button' and it.text:find('Shadow %- Raid') then it.func() break end end")
    check(lua.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())") > 20, "%s: picking a recommended build fills the board" % tag)
    # Build in order (0.56.0): every recommended build's order is legal point by point and adds up to the build.
    bad = lua.eval("""(function()
      local TC, bad, n = R2F.TalentCalc, {}, 0
      for _, id in ipairs(TC.ORDER) do
        for _, b in ipairs(TC.Recommended(id)) do
          local calc = TC.FromCode(id, b.code)
          local order = TC.Order(calc)
          n = n + 1
          local walk = TC.New(id)
          for i, p in ipairs(order) do
            if TC.AddBlock(walk, p[1], p[2]) then bad[#bad + 1] = id .. ' ' .. b.name .. ' point ' .. i break end
            walk.ranks[p[1]][p[2]] = walk.ranks[p[1]][p[2]] + 1
          end
          if TC.Code(walk) ~= TC.Code(calc) then bad[#bad + 1] = id .. ' ' .. b.name .. ' differs' end
          if TC.Code(TC.Prefix(calc, #order)) ~= TC.Code(calc) or TC.Total(TC.Prefix(calc, 3)) ~= math.min(3, #order) then
            bad[#bad + 1] = id .. ' ' .. b.name .. ' prefix' end
        end
      end
      return n .. ':' .. table.concat(bad, ';')
    end)()""")
    check(bad.endswith(":") and int(bad.split(":")[0]) > 25, "%s: build order is legal for every recommended build: %s" % (tag, bad))
    # Next point (0.56.2): nothing taken -> the build's first point; everything taken -> nil; the Home line follows the board.
    chk = lua.eval("""(function()
      local TC = R2F.TalentCalc
      local calc = TC.FromCode('priest', '02--305022012013')
      local name, i = TC.NextPoint(calc, {})
      local full = {}
      for t = 1, #calc.ranks do
        full[t] = { talents = {} }
        for k = 1, #calc.ranks[t] do full[t].talents[k] = { rank = calc.ranks[t][k] } end
      end
      return tostring(name) .. ':' .. tostring(i) .. ':' .. tostring(TC.NextPoint(calc, full))
    end)()""")
    check(chk.endswith(":1:nil") and not chk.startswith("nil"), "%s: next point = first point of the order, none when all taken: %s" % (tag, chk))
    check(lua.eval("R2F.Talents.NextPointLine() == nil or type(R2F.Talents.NextPointLine()) == 'string'"), "%s: Home next-point line is text or nothing" % tag)
    # Loadouts menu starts with "My current talents" (the character's own build on the board).
    lua.execute("R2F.TalentPanel.LoadoutsMenu()")
    check(lua.eval("MENU[1].text") == lua.eval("R2F.L.TALENT_LOAD_MINE") and lua.eval("MENU[1].kind") == "button", "%s: loadouts menu offers my current talents first" % tag)
    # Pick order (0.63.0, owner rule): deepest first, the main tree first, a dip into another tree last.
    chk = lua.eval("""(function()
      local TC = R2F.TalentCalc
      local calc = TC.FromCode('priest', '02--305022012013')   -- Shadow, with 2 points in Discipline
      local o = TC.Order(calc)
      local last = o[#o]
      local depth = 0
      for i = 1, 10 do
        local x = TC.Trees('priest')[o[i][1]].talents[o[i][2]]
        if o[i][1] ~= 3 then return 'dip too early at ' .. i end
        depth = math.max(depth, x.r)
      end
      return (o[1][1] == 3 and last[1] == 1 and o[#o - 1][1] == 1) and 'ok' or 'wrong end'
    end)()""")
    check(chk == "ok", "%s: pick order: the main tree first, the dip last: %s" % (tag, chk))
    # Group picks (0.62.1): the owner's picks baked into TalentData show under the Recommended menu.
    lua.execute("R2F.TalentData.groupBuilds = { { 'priest', 'Raid healer', 'Venom', '003-0321510303' }, { 'mage', 'Not mine', '', '25' } }")
    check(lua.eval("#R2F.TalentCalc.GroupPicks('priest')") == 1 and lua.eval("R2F.TalentCalc.GroupPicks('priest')[1].by") == "Venom", "%s: group picks per class" % tag)
    lua.execute("R2F.TalentPanel.RecommendedMenu()")
    texts = lua_table_to_list(lua.eval("(function() local o = {} for i, it in ipairs(MENU) do o[i] = it.kind .. ':' .. (it.text or '') end return o end)()"))
    check("title:Group picks" in texts and any("Raid healer" in t for t in texts), "%s: the Recommended menu lists the group picks: %s" % (tag, texts))
    lua.execute("for _, it in ipairs(MENU) do if it.text and it.text:find('Raid healer') then it.func() end end")
    check(lua.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())") > 5, "%s: picking a group pick fills the board" % tag)
    lua.execute("R2F.TalentData.groupBuilds = {}")
    t0 = lua.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())")
    lua.execute("R2F.TalentPanel.Step(-1)")
    check(lua.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())") == t0 - 1, "%s: stepper back = one point less" % tag)
    lua.execute("R2F.TalentPanel.Step(1)")
    check(lua.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())") == t0, "%s: stepper forward = the build again" % tag)
    # Share to the party: any class, the same R2FT message; a teammate's addon saves it as a loadout.
    lua.execute("TEST.addonSent = {} R2F.TalentPanel.ShareMenu()")
    lua.execute("for _, it in ipairs(MENU) do if it.kind == 'button' and it.text == R2F.L.TALENT_SHARE_PARTY then it.func() end end")
    sent = lua.eval("TEST.addonSent[1] and TEST.addonSent[1][2]")
    check(lua.eval("#TEST.addonSent") == 1 and sent.startswith("L\t") and "priest/" in sent, "%s: sharing a Priest build sends one message" % tag)
    lua.execute("MSG = TEST.addonSent[1][2] R2F.Talents.OnAddonMessage('R2FT', MSG, 'PARTY', 'Thorin-Realm')")
    check(lua.eval("#R2F.Talents.Loadouts('priest')") == 1 and lua.eval("R2F.Talents.Loadouts('priest')[1].by") == "Thorin",
          "%s: a teammate's build is saved under Loadouts (class priest)" % tag)
    # Link round trip: take the board's link, switch class, load the link: back on the Priest board.
    lua.execute("LK = R2F.Talents.SITE_URL .. R2F.TalentCalc.Body(R2F.TalentPanel.Calc()) R2F.TalentPanel.SelectClass('mage')")
    check(lua.eval("R2F.TalentPanel.Class()") == "mage" and lua.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())") == 0,
          "%s: a class circle opens an empty board" % tag)
    lua.execute("R2F.TalentPanel.SetLink(LK)")
    # The followed build, through the real board (it was never saved since 0.56.2, so no next point ever showed).
    lua.execute("""R2FCharDB.followLink = nil
      local mine = R2F.Talents.ClassId()
      local b = R2F.TalentCalc.Recommended(mine)[1]
      FL = R2F.Talents.SITE_URL .. mine .. '/' .. b.code .. '~' .. R2F.TalentCalc.Hash(mine)
      R2F.TalentPanel.SetLink(FL)""")
    check(lua.eval("R2FCharDB.followLink ~= nil and R2FCharDB.followLink == R2FCharDB.lastTalentLink") is True,
          "%s: a build on your own board is the one you follow" % tag)
    lua.execute("FOLLOWED = R2FCharDB.followLink R2F.TalentPanel.SelectClass('priest') R2F.TalentPanel.SelectClass(R2F.Talents.ClassId())")
    check(lua.eval("R2FCharDB.followLink == FOLLOWED") is True, "%s: another class or an empty board keeps it" % tag)
    lua.execute("""OP = R2F.Talents.Preview
      R2F.Talents.Preview = function() return { plan = { trees = {}, conflicts = {} } } end""")
    check(lua.eval("(R2F.Talents.NextPoint() or {}).point") == 1 and lua.eval("type(R2F.Talents.NextPointLine())") == "string",
          "%s: the followed build gives a next point" % tag)
    lua.execute("R2F.Talents.Preview = function() return { plan = { trees = {}, conflicts = { { kind = 'unused' } } } } end")
    check(lua.eval("select(2, R2F.Talents.NextPoint())") == "differs", "%s: talents outside the build: no next point" % tag)
    lua.execute("R2F.MainWindow.Show('home') R2F.Home.Refresh()")
    check(lua.eval("R2F.Home.Controls().talent.line:GetText() == R2F.L.HOME_TALENT_DIFFERS") is True,
          "%s: and Home says why" % tag)
    lua.execute("R2F.Talents.Preview = OP R2F.MainWindow.Show('talents') R2F.TalentPanel.SetLink(LK)")
    check(lua.eval("R2F.TalentPanel.Class()") == "priest" and lua.eval("R2F.TalentCalc.Total(R2F.TalentPanel.Calc())") > 0,
          "%s: loading a link switches to its class" % tag)
    check("priest/" in lua.eval("R2FCharDB.lastTalentLink"), "%s: the board is remembered" % tag)


def test_talent_data_fresh():
    """TalentData.lua's recommended builds match builds.html (rerun addon/tools/gen_talent_data.py if not)."""
    r = subprocess.run([sys.executable, os.path.join(ROOT, "addon", "tools", "gen_talent_data.py"), "--check"],
                       capture_output=True, cwd=ROOT)
    check(r.returncode == 0, "TalentData.lua is current with builds.html: %s" % r.stdout.decode("utf-8", "replace").strip())


def test_open_command():
    """/r2f open only opens the window (0.55.1); /r2f toggles; an unknown word still says so."""
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("SlashCmdList.R2F('open')")
    check(lua.eval("R2F.MainWindow.IsShown()") is True, "open: /r2f open opens the window")
    lua.execute("SlashCmdList.R2F('open')")
    check(lua.eval("R2F.MainWindow.IsShown()") is True, "open: /r2f open never closes it")
    lua.execute("SlashCmdList.R2F('')")
    check(lua.eval("R2F.MainWindow.IsShown()") is False, "open: /r2f alone toggles it shut")
    lua.execute("SlashCmdList.R2F('nonsense')")
    check(any("unknown command \"nonsense\"" in c for c in chat_lines(lua)), "open: an unknown word says unknown command")
    check("Options, then Import" in lua.eval("R2F.L.EMPTY_LIBRARY"), "open: the empty-library text points at Options > Import")


def test_sell_batches_and_chat_secret():
    """0.55.2: selling many grey items goes a few at a time until the bags are clean; copy chat skips lines the
    game keeps secret instead of coming up blank; the selected class circle gets a gold ring."""
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("""
      SOLD = {}
      BAGS = { [0] = {} }
      for i = 1, 11 do BAGS[0][i] = { quality = 0, hasNoValue = false, stackCount = 1, hyperlink = 'g' .. i, itemID = i } end
      C_Container = { GetContainerNumSlots = function(b) return b == 0 and #BAGS[0] or 0 end,
        GetContainerItemInfo = function(b, s) local it = BAGS[b] and BAGS[b][s] if it and not it.sold then return it end end,
        UseContainerItem = function(b, s) table.insert(SOLD, b .. ':' .. s) BAGS[b][s].sold = true end }
      GetItemInfo = function(link) return link, link, 0, 0, 0, '', '', 1, '', 0, 10 end
      R2F.Gameplay.SetOn('sellgray', true)
    """)
    T.chat = lua.table()
    T.fire("MERCHANT_SHOW")
    check(lua.eval("#SOLD") <= 4, "sell batches: the first visit sends at most 4 at once (%s)" % lua.eval("#SOLD"))
    for _ in range(12):
        T.runTimers()
    check(lua.eval("#SOLD") == 11, "sell batches: all 11 grey items are sold without talking to the vendor again (%s)" % lua.eval("#SOLD"))
    check("sold 11 grey items for 1s 10c." in chat_all(lua), "sell batches: one summary line: %r" % chat_all(lua))
    # An item the game refuses to sell is tried twice, then left alone (no endless loop).
    lua.execute("""
      SOLD = {} BAGS = { [0] = { { quality = 0, hasNoValue = false, stackCount = 1, hyperlink = 'stuck', itemID = 99 } } }
      C_Container.UseContainerItem = function(b, s) table.insert(SOLD, b .. ':' .. s) end
    """)
    T.fire("MERCHANT_CLOSED")
    T.fire("MERCHANT_SHOW")
    for _ in range(6):
        T.runTimers()
    check(lua.eval("#SOLD") == 2, "sell batches: an item that will not sell is tried twice, then skipped (%s)" % lua.eval("#SOLD"))

    # Copy chat with a line the game keeps secret.
    lua2, T2 = copychat_runtime()
    lua2.execute("issecretvalue = function(v) return v == 'line 100' end")
    lua2.execute("CCF = R2F.CopyChat.Frames()[1].frame CCT, CCN, CCH = R2F.CopyChat.Text(CCF, true, 200)")
    check(lua2.eval("CCH") == 1 and lua2.eval("CCN") == 199 and "line 100" not in lua2.eval("CCT"),
          "copy chat: a secret line is skipped and counted (%s read, %s hidden)" % (lua2.eval("CCN"), lua2.eval("CCH")))
    lua2.execute("issecretvalue = function() return true end")
    lua2.execute('SlashCmdList.R2F("copychat")')
    lua2.execute("""for _, f in ipairs(TEST.allFrames) do if f.__kind == 'EditBox' and f.__parent and f.__parent.__name == 'R2FCopyChatScroll' then CCE2 = f end end""")
    check("does not let addons read" in lua2.eval("CCE2 and CCE2:GetText() or ''"), "copy chat: when nothing is readable the window says why instead of staying blank")


def test_talent_source_traits():
    """13.12's write discipline on the source: PurchaseRank and CommitConfig are
    called in exactly one function (purchasePoint, Talents.lua), after its
    combat check; the refund / reset / bulk C_Traits writes are never touched;
    the shared plan/order code is byte-identical to the last release."""
    calls = []
    for dirpath, _, names in os.walk(ADDON):
        for n in names:
            if n.endswith(".lua"):
                for i, line in enumerate(open(os.path.join(dirpath, n), encoding="utf-8"), 1):
                    code = line.split("--", 1)[0]
                    for api in ("PurchaseRank", "CommitConfig", "RefundRank", "RollbackConfig", "ResetTree",
                                "PurchaseAllRanks", "TryPurchaseAllRanks", "TryPurchaseToNode",
                                "CascadeRepurchaseRanks", "StageConfig"):
                        if re.search(r"\b%s\b" % api, code):
                            calls.append((n, api, code.strip()))
    used = sorted({(n, a) for n, a, _ in calls})
    check(used == [("Talents.lua", "CommitConfig"), ("Talents.lua", "PurchaseRank")],
          "only PurchaseRank and CommitConfig, only in Talents.lua; no refund/reset/bulk writes: %s" % used)
    src = open(os.path.join(ADDON, "Talents.lua"), encoding="utf-8").read().replace("\r\n", "\n")
    body = src[src.index("local function purchasePoint(r, p)"):]
    body = body[:body.index("\nend\n")]
    rest = src.replace(body, "")
    check(not re.search(r"C_Traits\.(PurchaseRank|CommitConfig)\s*,|C_Traits\.(PurchaseRank|CommitConfig)\s*\(",
                        "\n".join(l.split("--", 1)[0] for l in rest.splitlines())),
          "PurchaseRank / CommitConfig are only called inside purchasePoint")
    check(body.index("R2F.InCombat()") < body.index("C_Traits.PurchaseRank"), "purchasePoint checks combat before PurchaseRank")
    check(body.index("pendingElsewhere(configID, nil)") < body.index("C_Traits.PurchaseRank")
          and body.index("x.name ~= p.name") < body.index("C_Traits.PurchaseRank"),
          "purchasePoint checks the node's name and staged changes before PurchaseRank")
    check(body.count("pcall(C_Traits.PurchaseRank") == 1 and body.count("pcall(C_Traits.CommitConfig") == 2,
          "both writes are pcall-wrapped (CommitConfig twice: the first ask and the retry)")
    # The shared plan / order code is untouched (byte for byte vs the v0.10.5 tag).
    try:
        old = subprocess.run(["git", "show", "r2f-v0.10.5:addon/RoadToForever/Talents.lua"], capture_output=True,
                             check=True, cwd=ROOT).stdout.decode("utf-8").replace("\r\n", "\n")
    except (subprocess.CalledProcessError, OSError):
        old = None
    if old is not None:
        def fn(text, head):
            t = text[text.index(head):]
            return t[:t.index("\nend\n")]
        for head in ("function Talents.LearnOrder(plan)", "local function verify(r, p)",
                     "function Talents.Encode(trees)", "function Talents.Hash(trees)"):
            check(fn(src, head) == fn(old, head), "unchanged since v0.10.5: %s" % head)
        lp_new = fn(src, "function Talents.LearnPoints(plan)")
        check("Talents.LearnList(plan)" in lp_new and "plan.learnNow" in lp_new,
              "LearnPoints hands out the same list and the same count as the preview")


def test_talent_source_writes():
    """Step 10's write discipline (ADDON_PLAN 13.8), on the source itself:
    LearnTalent is CALLED in exactly one place (learnPoint in Talents.lua, right
    after its combat check); AddPreviewTalentPoints only in FillPreview;
    LearnPreviewTalents (Blizzard's commit) is never called, only detected; no
    talent API in any other file; the addon never writes to Blizzard frames."""
    calls, refs = [], []
    for dirpath, _, names in os.walk(ADDON):
        for n in names:
            if n.endswith(".lua"):
                for i, line in enumerate(open(os.path.join(dirpath, n), encoding="utf-8"), 1):
                    code = line.split("--", 1)[0]
                    for api in ("LearnTalent", "LearnPreviewTalents", "AddPreviewTalentPoints"):
                        if re.search(r"\b%s\b" % api, code):
                            refs.append((n, i, api, code.strip()))
                            if re.search(r"(\b%s\s*\(|pcall\(\s*%s\b)" % (api, api), code):
                                calls.append((n, api))
    check(calls == [("Talents.lua", "LearnTalent"), ("Talents.lua", "AddPreviewTalentPoints")],
          "LearnTalent called once and AddPreviewTalentPoints once, both in Talents.lua; "
          "LearnPreviewTalents never: %s" % calls)
    check(all(n == "Talents.lua" for n, _, _, _ in refs), "talent write API only referenced in Talents.lua: %s" % refs)
    src = open(os.path.join(ADDON, "Talents.lua"), encoding="utf-8").read()
    body = src[src.index("local function learnPoint(p)"):]
    body = body[:body.index("\nend\n")]
    check(body.index("R2F.InCombat()") < body.index("LearnTalent"), "learnPoint checks combat before LearnTalent")
    # 13.10: and confirms the Classic address names this very talent first.
    check(body.index("legacyMatches(") < body.index("LearnTalent"), "learnPoint checks the Classic address before LearnTalent")
    fill = src[src.index("function Talents.FillPreview(plan)"):]
    fill = fill[:fill.index("\nend\n")]
    check(fill.index("legacyMatches(") < fill.index("AddPreviewTalentPoints"),
          "FillPreview checks the Classic address before AddPreviewTalentPoints")
    code = "\n".join(l.split("--", 1)[0] for l in src.splitlines())
    check(not re.search(r"\b(GetNumTalentTabs|GetNumTalents|LoadAddOn|IsAddOnLoaded|Blizzard_TalentUI)\b", code),
          "Talents.lua no longer touches the Classic tab API or LoadAddOn (13.10)")
    toc = open(os.path.join(ADDON, "RoadToForever.toc"), encoding="utf-8").read()
    check("UI\\TalentPanel.lua" in toc and "TalentGuide" not in toc, "TalentPanel.lua in the TOC, TalentGuide gone")
    check(not os.path.exists(os.path.join(ADDON, "UI", "TalentGuide.lua")), "UI/TalentGuide.lua is deleted")
    check(re.search(r"^## Version: \d+\.\d+\.\d+$", toc, re.M) is not None, "TOC has a x.y.z version")


def test_quick_settings(templates, fx):
    """Quick settings (ADDON_PLAN 12.4.1): Home check boxes read GetCVar, write SetCVar
    (GetCVarDefault for the zoom's off value), refuse in combat, and the Macro Book
    hides exactly ANY/Zoom, ANY/HideGuild, ANY/HidePvP."""
    lua = new_runtime(templates)
    tag = "templates" if templates else "fallbacks"
    T = lua.eval("TEST")
    L = lua.eval("R2F.L")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    QS = lua.eval("R2F.QuickSettings")
    writes = lambda: lua_table_to_list(lua.eval("TEST.cvarWrites"))
    errors = lambda: lua_table_to_list(lua.eval("TEST.errors"))
    clear = lambda: lua.execute("TEST.cvarWrites = {} TEST.errors = {}")

    # ---- The three items match data.py's macros exactly (via macros.html) -----
    html = open(os.path.join(ROOT, "macros.html"), encoding="utf-8").read()
    data = json.loads(re.search(r"^const D = (.*);$", html, re.M).group(1))
    site = {"ANY/" + m["short"]: m for s in data["universal"]["sections"] for g in s["groups"] for m in g["macros"]
            if m.get("short")}
    items = [(lua.eval("R2F.QuickSettings.ITEMS[%d].macro" % i), lua.eval("R2F.QuickSettings.ITEMS[%d].cvar" % i),
              lua.eval("R2F.QuickSettings.ITEMS[%d].on" % i), lua.eval("R2F.QuickSettings.ITEMS[%d].off" % i))
             for i in range(1, lua.eval("#R2F.QuickSettings.ITEMS") + 1)]
    check([i[0] for i in items] == ["ANY/Zoom", "ANY/HideGuild", "ANY/HidePvP", None, None, None],
          "the three macro ids, then the 24-hour clock and the weather box with no site macro: %s" % items)
    check(items[3][1:] == ("timeMgrUseMilitaryTime", "1", "0"), "24-hour clock = timeMgrUseMilitaryTime 1 / 0")
    check(lua.eval("R2F.QuickSettings.HidesMacro(nil)") in (None, False), "an item with no macro hides no macro")
    lua.execute("TEST.cvars.timeMgrUseMilitaryTime = '0'")
    clear()
    lua.execute("R2F.QuickSettings.Toggle(R2F.QuickSettings.ITEMS[4])")
    check(lua.eval("TEST.cvars.timeMgrUseMilitaryTime") == "1" and lua.eval("R2F.QuickSettings.IsOn(R2F.QuickSettings.ITEMS[4])") is True,
          "24-hour clock box turns the game clock to 24 hours: %s" % writes())
    lua.execute("R2F.QuickSettings.Toggle(R2F.QuickSettings.ITEMS[4])")
    check(lua.eval("TEST.cvars.timeMgrUseMilitaryTime") == "0", "and back to 12 hours")
    check(items[5][1:] == ("ffxDeath", "0", "1"), "keep colour as a ghost = ffxDeath 0, off = 1 (the game's death desaturation)")
    check(items[4][1:] == ("weatherDensity", "0", None), "no weather = weatherDensity 0, off = the game's own default")
    clear()
    lua.execute("R2F.QuickSettings.Toggle(R2F.QuickSettings.ITEMS[5])")
    check(lua.eval("TEST.cvars.weatherDensity") == "0" and lua.eval("R2F.QuickSettings.IsOn(R2F.QuickSettings.ITEMS[5])") is True,
          "no weather box sets weatherDensity 0: %s" % writes())
    lua.execute("R2F.QuickSettings.Toggle(R2F.QuickSettings.ITEMS[5])")
    check(lua.eval("TEST.cvars.weatherDensity") == "3", "and unticking gives the game's own default back")
    clear()
    items = items[:3]
    for mid, cvar, on, _ in items:
        check(mid in site and site[mid]["code"] == "/console %s %s" % (cvar, on),
              "%s is data.py's '/console %s %s' macro" % (mid, cvar, on))
    check([(i[1], i[2], i[3]) for i in items] == [("cameraDistanceMaxZoomFactor", "4", None),
                                                  ("UnitNamePlayerGuild", "0", "1"), ("UnitNamePlayerPVPTitle", "0", "1")],
          "CVar values as BACKLOG specifies (zoom off = game default, not a constant)")
    zoom_ref = re.search(r"cameraDistanceMaxZoomFactor\", on = \"4\", off = nil", open(
        os.path.join(ADDON, "QuickSettings.lua"), encoding="utf-8").read())
    check(zoom_ref is not None, "zoom's off value is nil in the source (no hardcoded default)")

    # Import everything, as a player who picked every macro on the site would.
    parse = lua.eval("function(s) local a, b = R2F.Import.Parse(s) return a, b end")
    res, _ = parse(fx["everything"]["string"])
    lua.eval("R2F.Library.Apply")(res.records, 1)
    total = len(fx["everything"]["records"])

    # ---- The Game page opens: the boxes show the LIVE values --------------------
    # Set by "someone else" (a /console, another addon) before the page is opened.
    lua.execute("TEST.cvars.UnitNamePlayerGuild = '0' TEST.cvars.cameraDistanceMaxZoomFactor = '4.000000'")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('game')")
    n = find_frames(lua, "f.qsItem ~= nil", "QSB")
    check(n == 6, "%s: six Quick settings boxes on the Settings tab (%d)" % (tag, n))
    check([lua.eval("QSB[%d].qsItem.key" % i) for i in (1, 2, 3)] == ["zoom", "guild", "pvp"], "boxes in item order")
    check([lua.eval("QSB[%d].r2fLabel.__text" % i) for i in (1, 2, 3)] == [L.QS_ZOOM, L.QS_GUILD, L.QS_PVP],
          "box labels: %s / %s / %s" % (L.QS_ZOOM, L.QS_GUILD, L.QS_PVP))
    check(lua.eval("QSB[1]:IsVisible() and QSB[3]:IsVisible()") is True, "boxes live on the visible Game page")
    checked = lambda: [lua.eval("QSB[%d]:GetChecked()" % i) is True for i in (1, 2, 3)]
    enabled = lambda: [lua.eval("QSB[%d]:IsEnabled()" % i) is True for i in (1, 2, 3)]
    check(checked() == [True, True, False], "Settings open reads GetCVar: zoom 4.000000 + guild 0 set elsewhere -> ticked; "
          "pvp 1 -> unticked: %s" % checked())
    check(writes() == [], "opening Settings writes no CVar")
    check(enabled() == [True, True, True], "boxes enabled out of combat")
    check(find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.QS_TITLE", "QT") == 1 and
          find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.QS_NOTE", "QN") == 1,
          "Quick settings heading + note line on the Settings tab")

    # Changed elsewhere while Settings is showing: CVAR_UPDATE redraws (throttled).
    lua.execute("TEST.cvars.UnitNamePlayerPVPTitle = '0'")
    T.fire("CVAR_UPDATE", "UnitNamePlayerPVPTitle", "0")
    T.runTimers()
    check(checked() == [True, True, True], "CVAR_UPDATE from elsewhere ticks the pvp box")
    # Changed while another tab shows, no event: re-read when Home opens again.
    lua.execute("R2F.MainWindow.SelectTab('macros') TEST.cvars.UnitNamePlayerPVPTitle = '1' "
                "TEST.cvars.cameraDistanceMaxZoomFactor = '2.2' R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('game')")
    check(checked() == [False, True, False], "switching back to Settings re-reads every CVar (zoom 2.2 = not max)")

    # ---- Ticking / unticking writes exactly the right values -------------------
    clear()
    lua.execute("QSB[1]:Click()")
    check(writes() == ["cameraDistanceMaxZoomFactor=4"] and checked()[0], "tick zoom -> SetCVar(cameraDistanceMaxZoomFactor, 4)")
    clear()
    lua.execute("QSB[1]:Click()")
    check(writes() == ["cameraDistanceMaxZoomFactor=1.7"] and not checked()[0],
          "untick zoom -> the GetCVarDefault value (1.7): %s" % writes())
    # A different default in another client: still read, never assumed.
    lua.execute("TEST.cvarDefaults.cameraDistanceMaxZoomFactor = '2.6' TEST.cvars.cameraDistanceMaxZoomFactor = '4'"
                " R2F.Settings.Refresh()")
    clear()
    lua.execute("QSB[1]:Click()")
    check(writes() == ["cameraDistanceMaxZoomFactor=2.6"], "untick zoom follows GetCVarDefault (2.6): %s" % writes())
    clear()
    lua.execute("QSB[2]:Click()")
    check(writes() == ["UnitNamePlayerGuild=1"] and not checked()[1], "untick guild -> UnitNamePlayerGuild 1")
    clear()
    lua.execute("QSB[2]:Click()")
    check(writes() == ["UnitNamePlayerGuild=0"] and checked()[1], "tick guild -> UnitNamePlayerGuild 0")
    clear()
    lua.execute("QSB[3]:Click()")
    check(writes() == ["UnitNamePlayerPVPTitle=0"] and checked()[2], "tick pvp -> UnitNamePlayerPVPTitle 0")
    clear()
    lua.execute("QSB[3]:Click()")
    check(writes() == ["UnitNamePlayerPVPTitle=1"] and not checked()[2], "untick pvp -> UnitNamePlayerPVPTitle 1")
    check(errors() == [], "no errors on normal clicks: %s" % errors())
    # The flip is from the live value, not the button's own toggle.
    lua.execute("TEST.cvars.UnitNamePlayerPVPTitle = '0'")   # changed elsewhere, no event, box still unticked
    clear()
    lua.execute("QSB[3]:Click()")
    check(writes() == ["UnitNamePlayerPVPTitle=1"] and not checked()[2],
          "a click flips the LIVE value (0 -> 1), even when the box was stale")

    # No GetCVarDefault: zoom can't be unticked (no guessing); C_CVar fallback works.
    lua.execute("TEST.cvars.cameraDistanceMaxZoomFactor = '4' SAVED_DEF = GetCVarDefault GetCVarDefault = nil"
                " R2F.Settings.Refresh()")
    clear()
    lua.execute("QSB[1]:Click()")
    check(writes() == [] and errors() == [L.QS_NO_DEFAULT] and checked()[0],
          "no GetCVarDefault: untick refused with a message, nothing written, box stays ticked")
    check(lua.eval("R2F.QuickSettings.OffValue(R2F.QuickSettings.ITEMS[2])") == "1",
          "guild/pvp off value is the fixed 1 (no default needed)")
    lua.execute("C_CVar = { GetCVarDefault = function(n) return '1.9' end }")
    clear()
    lua.execute("QSB[1]:Click()")
    check(writes() == ["cameraDistanceMaxZoomFactor=1.9"], "C_CVar.GetCVarDefault used when the global is missing")
    lua.execute("GetCVarDefault = SAVED_DEF C_CVar = nil")

    # ---- Combat gate ------------------------------------------------------------
    lua.execute("R2FDB.settings.combatClose = false")
    T.fire("PLAYER_REGEN_DISABLED")       # flag set; InCombatLockdown() still false here
    check(enabled() == [False, False, False], "boxes greyed out in combat")
    check(lua.eval("QSB[1].r2fLabel.__color[1] == R2F.Theme.Role(R2F.Theme.Get(), 'disabled')[1]") is True, "labels grey while disabled")
    clear()
    lua.execute("QSB[2]:Fire('OnClick')")  # a click that lands anyway (between event and redraw)
    check(writes() == [] and errors() == [L.QS_COMBAT], "combat (event flag): click refused, nothing written: %s" % errors())
    T.combat = True
    clear()
    for i in (1, 2, 3):
        lua.execute("QSB[%d]:Fire('OnClick')" % i)
        check(lua.eval("R2F.QuickSettings.Set(R2F.QuickSettings.ITEMS[%d], true)" % i) is False,
              "Set refused in combat (item %d)" % i)
    check(writes() == [], "no SetCVar in combat at all (the stub would raise)")
    check(checked() == [False, True, False], "boxes still show the live values in combat")
    lua.execute("QSB[1]:Fire('OnEnter')")
    check(L.QS_TIP_COMBAT in lua_table_to_list(lua.eval("GameTooltip.lines")), "tooltip says why in combat")
    lua.execute("R2F.inCombat = false")    # lockdown only, no flag: still refused
    clear()
    lua.execute("R2F.QuickSettings.Toggle(R2F.QuickSettings.ITEMS[1])")
    check(writes() == [] and errors() == [L.QS_COMBAT], "InCombatLockdown alone also refuses")
    T.combat = False
    T.fire("PLAYER_REGEN_ENABLED")
    check(enabled() == [True, True, True], "boxes enabled again after combat")
    clear()
    lua.execute("QSB[2]:Click()")
    check(writes() == ["UnitNamePlayerGuild=1"], "after combat a click works (nothing was queued meanwhile)")
    lua.execute("QSB[1]:Fire('OnEnter')")
    tip = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(tip[0] == L.QS_ZOOM and tip[1] == L.QS_ZOOM_TIP and L.QS_TIP_COMBAT not in tip, "tooltip out of combat: %s" % tip)

    # ---- The game refusing or clamping ------------------------------------------
    lua.execute("TEST.cvarClamp.cameraDistanceMaxZoomFactor = '3.4'")
    clear()
    lua.execute("QSB[1]:Click()")
    check(writes() == ["cameraDistanceMaxZoomFactor=4"] and errors() == [L.QS_NOT_ACCEPTED] and not checked()[0],
          "a clamped value is reported and the box shows the live 3.4 (unticked)")
    lua.execute("TEST.cvarClamp = {} TEST.cvarError = 'boom'")
    clear()
    lua.execute("QSB[3]:Click()")
    check(errors() == [L.QS_NOT_ACCEPTED], "SetCVar raising is caught (pcall) and reported")
    lua.execute("TEST.cvarError = nil")

    # ---- Macro Book: exactly the three ids hidden ------------------------------
    # A few look-alikes the filter must NOT catch (exact ids only).
    lua.execute("""R2F.Library.Apply({
      { id = 'ANY/ZoomIn', class = 'ANY', section = 'Universal', group = 'Misc / UI', name = 'Zoom in', short = 'ZoomIn',
        body = '/console cameraDistanceMaxZoomFactor 2' },
      { id = 'ANY/HideGuilds', class = 'ANY', section = 'Universal', group = 'Misc / UI', name = 'x', short = 'HideGuilds',
        body = '/console UnitNamePlayerGuild 0' },
      { id = 'WARRIOR/Zoom', class = 'WARRIOR', section = 'General', group = 'Class QoL', name = 'x', short = 'Zoom',
        body = '/console cameraDistanceMaxZoomFactor 4' },
    }, 2)""")
    for mid in ("ANY/ZoomIn", "ANY/HideGuilds", "WARRIOR/Zoom", "ANY/zoom", "ANY/Zoom ", "ANY/HidePvP2", "Zoom", ""):
        check(QS.HidesMacro(mid) is False, "look-alike id %r is not hidden" % mid)
    for mid in ("ANY/Zoom", "ANY/HideGuild", "ANY/HidePvP"):
        check(QS.HidesMacro(mid) is True, "%s hidden while its box works" % mid)

    def book_ids(section="Universal", cls="ANY"):
        lua.execute("R2F.MacroBook.ShowSection('%s', '%s')" % (cls, section))
        find_frames(lua, "f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton", "BS")
        find_frames(lua, "f.__kind == 'Button' and f.__normal and f.__normal.__tex and "
                    "f.__normal.__tex:find('NextPage%-Up')", "NEXTB")
        ids = []
        for _ in range(20):
            ids += [lua.eval("BS[%d].entry.id" % i) for i in range(1, 13) if lua.eval("BS[%d]:IsShown()" % i)]
            if not lua.eval("NEXTB[1]:IsEnabled()"):
                break
            lua.execute("NEXTB[1]:Click()")
        return ids

    universal = [r["id"] for r in fx["everything"]["records"] if r["class"] == "ANY"]
    for mid in ("ANY/Zoom", "ANY/HideGuild", "ANY/HidePvP"):
        check(mid in universal, "fixture (site import) contains %s" % mid)
    shown = book_ids()
    expected = [i for i in universal if i not in ("ANY/Zoom", "ANY/HideGuild", "ANY/HidePvP")]
    check(not {"ANY/Zoom", "ANY/HideGuild", "ANY/HidePvP"} & set(shown), "%s: Universal tab hides the three" % tag)
    check(set(expected) <= set(shown) and {"ANY/ZoomIn", "ANY/HideGuilds"} <= set(shown)
          and len(shown) == len(expected) + 2,
          "every other Universal macro (and both look-alikes) still shows: %d of %d" % (len(shown), len(expected) + 2))
    find_frames(lua, "f.__kind == 'CheckButton' and f.sec and f.__shown and f.sec.class == 'ANY'", "UT")
    lua.execute("UT[1]:Fire('OnEnter')")
    tip = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(tip[1] == "%d macros" % (len(expected) + 2), "Universal tab tooltip counts the visible macros: %s" % tip)
    check(find_frames(lua, "f.__kind == 'FontString' and type(f.__text) == 'string' and "
                      "f.__text:find(R2F.L.BOOK_QUICK_SETTINGS, 1, true)", "QNOTE") == 1,
          "Universal tab says where the three went")
    check("WARRIOR/Zoom" in book_ids("General", "WARRIOR"), "a class macro with short Zoom still shows (id differs)")
    check(lua.eval("R2F.Library.Get('ANY/Zoom') ~= nil and R2F.Library.Get('ANY/HidePvP') ~= nil"),
          "the three stay in the library (only the grid hides them)")
    check(lua.eval("R2F.Home.Counts()")[0] == total + 3,
          "the library count still counts the whole library")

    # A box that can't work keeps its macro visible.
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('game') TEST.cvars.UnitNamePlayerPVPTitle = nil R2F.Settings.Refresh()")
    check(enabled() == [True, True, False] and checked()[2] is False, "unknown CVar: that box disabled + unticked")
    clear()
    lua.execute("QSB[3]:Fire('OnClick')")
    check(writes() == [] and errors() == [L.QS_UNAVAILABLE], "unknown CVar: click refused with a message")
    lua.execute("QSB[3]:Fire('OnEnter')")
    check(L.QS_UNAVAILABLE in lua_table_to_list(lua.eval("GameTooltip.lines")), "unknown CVar: tooltip says so")
    shown = book_ids()
    check("ANY/HidePvP" in shown and "ANY/Zoom" not in shown and "ANY/HideGuild" not in shown,
          "unknown CVar: only that macro comes back to the book")
    lua.execute("TEST.cvars.UnitNamePlayerPVPTitle = '1' SAVED_SET = SetCVar SetCVar = nil")
    shown = book_ids()
    check({"ANY/Zoom", "ANY/HideGuild", "ANY/HidePvP"} <= set(shown), "no SetCVar: all three macros show again")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('game')")
    check(enabled() == [False, False, False], "no SetCVar: every box disabled")
    lua.execute("C_CVar = { SetCVar = SAVED_SET }")
    check(QS.HidesMacro("ANY/Zoom") is True, "C_CVar.SetCVar counts as available")
    lua.execute("SetCVar = SAVED_SET C_CVar = nil")

    # Library with only the hidden three: no Universal tab, but the note.
    lua.execute("R2F.Library.db.library = {}")
    lua.eval("R2F.Library.Apply")(lua.eval("""(function(recs)
      local out = {}
      for i = 1, #recs do local r = recs[i]
        if r.id == 'ANY/Zoom' or r.id == 'ANY/HideGuild' or r.id == 'ANY/HidePvP' then out[#out + 1] = r end
      end
      return out end)""")(res.records), 3)
    book_ids()
    check(find_frames(lua, "f.__kind == 'CheckButton' and f.sec and f.__shown", "VT") == 0,
          "only hidden macros: no tab")
    check(find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.EMPTY_CLASS", "EC") == 1 and
          find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.BOOK_QUICK_SETTINGS", "QN2") == 1,
          "only hidden macros: the empty-class text plus the Quick settings note")

    # ---- Nothing saved, no new globals, SetCVar only in QuickSettings.lua -------
    check(lua.eval("R2FDB.quick == nil and R2FDB.settings.quick == nil and R2FCharDB.quick == nil"),
          "Quick settings store nothing in SavedVariables")
    lua.execute("NEWG = {} for k in pairs(_G) do if not BEFORE[k] then NEWG[#NEWG + 1] = k end end")
    newg = set(lua_table_to_list(lua.eval("NEWG")))
    check(not any("Quick" in g or g.startswith("build") for g in newg), "%s: no Quick-settings globals: %s" % (tag, sorted(newg)))
    users = []
    for dirpath, _, names in os.walk(ADDON):
        for nm in names:
            if nm.endswith(".lua"):
                code = "\n".join(l.split("--", 1)[0] for l in open(os.path.join(dirpath, nm), encoding="utf-8"))
                if re.search(r"\b(SetCVar|GetCVar|GetCVarDefault)\b", code):
                    users.append(nm)
    check(users == ["QuickSettings.lua"], "CVar API only in QuickSettings.lua: %s" % users)
    src = open(os.path.join(ADDON, "QuickSettings.lua"), encoding="utf-8").read()
    body = src[src.index("function QuickSettings.Set("):]
    body = body[:body.index("\nend\n")]
    check(body.index("R2F.InCombat()") < body.index("pcall(set"), "Set checks combat before SetCVar")


def lua_literal(v):
    """Python view of a Lua value (lupa table / scalar) -> Lua source, to carry
    SavedVariables over into a fresh runtime (a simulated relog)."""
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return json.dumps(v)  # JSON string escapes are valid Lua for our ASCII/UTF-8 data
    items = ", ".join("[%s] = %s" % (lua_literal(k), lua_literal(v[k])) for k in list(v.keys()))
    return "{" + items + "}"


def login(templates, cls, saved=None):
    """Fresh client logged in as class token `cls`; `saved` = (R2FDB, R2FCharDB) source."""
    lua = new_runtime(templates)
    T = lua.eval("TEST")
    lua.execute("TEST.classToken = %r TEST.className = %r" % (cls, cls.capitalize()))
    if saved:
        lua.execute("R2FDB = %s R2FCharDB = %s" % saved)
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    return lua, T


def apply_classes(lua, fx, classes, now=1):
    """Store the site's records of the given classes (as an import would)."""
    lua.eval("""function(recs, keep, now)
      local out = {}
      for i = 1, #recs do if keep[recs[i].class] then out[#out + 1] = recs[i] end end
      R2F.Library.Apply(out, now) end""")(
        lua.eval("function(s) return (R2F.Import.Parse(s)).records end")(fx["everything"]["string"]),
        lua.table_from({c: True for c in classes}), now)


def book_state(lua):
    """Visible side tabs, picker buttons, slots and the bottom note of the Macro Book."""
    find_frames(lua, "f.__kind == 'CheckButton' and f.sec and f.__shown", "BTABS")
    find_frames(lua, "f.__kind == 'CheckButton' and f.cls and f.__shown", "PICKS")
    find_frames(lua, "f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton", "BSLOTS")
    tabs = [(lua.eval("BTABS[%d].sec.class" % i), lua.eval("BTABS[%d].sec.section" % i)) for i in range(1, lua.eval("#BTABS") + 1)]
    picks = [lua.eval("PICKS[%d].cls" % i) for i in range(1, lua.eval("#PICKS") + 1)]
    checked = [lua.eval("PICKS[%d]:GetChecked()" % i) is True for i in range(1, lua.eval("#PICKS") + 1)]
    return tabs, picks, checked


def font_text(lua, pattern):
    """Text of the first FontString whose text matches a Lua pattern (or None)."""
    lua.execute("FT = nil for _, f in ipairs(TEST.allFrames) do if f.__kind == 'FontString' and type(f.__text) == 'string'"
                " and f.__shown and f.__text:find(%s) then FT = f end end" % json.dumps(pattern))
    return lua.eval("FT and FT.__text")


def test_class_picker(templates, fx):
    """v0.10.0 (ADDON_PLAN 5.10): browse any class in the library from the Macro Book,
    read-only for classes other than your own; counters/checks stay this character's."""
    WARRIOR_N = sum(1 for r in fx["warriorUniversal"]["records"] if r["id"].startswith("WARRIOR/"))
    PALADIN_N = sum(1 for r in fx["everything"]["records"] if r["id"].startswith("PALADIN/"))
    tag = "templates" if templates else "fallbacks"
    lua, T = login(templates, "PALADIN")
    L = lua.eval("R2F.L")
    MB = lua.eval("R2F.MacroBook")
    errors = lambda: lua_table_to_list(lua.eval("TEST.errors"))
    calls = lambda: lua_table_to_list(lua.eval("TEST.calls"))
    check(lua.eval("R2F.playerClass") == "PALADIN", "%s: logged in as a Paladin" % tag)

    # ---- Only your own class + Universal: no picker, the book looks as before ----
    apply_classes(lua, fx, {"ANY", "PALADIN"})
    lua.execute("R2F.MacroBook.Show()")
    tabs, picks, _ = book_state(lua)
    check(picks == [], "%s: no other class in the library -> no picker at all: %s" % (tag, picks))
    check(tabs == [("ANY", "Universal"), ("PALADIN", "General"), ("PALADIN", "Holy"), ("PALADIN", "Protection"),
                   ("PALADIN", "Retribution")], "own view: Universal + Paladin tabs: %s" % tabs)
    check(font_text(lua, "^Paladin %(") is None, "no picker label without a picker")

    # ---- The real-game report: import Warrior macros while on a Paladin ---------
    lua.execute('SlashCmdList.R2F("import")')
    lua.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'EditBox' and f.__scripts.OnTextChanged and f.__parent and
           (f.__parent == R2FImportScroll or f.__parent == R2FImportScrollPlain) then EDIT = f end
        if f.__kind == 'Button' and f.__text == 'Import' and f.__parent == R2FImport then IMPORTBTN = f end
      end""")
    lua.eval("EDIT.SetText")(lua.eval("EDIT"), fx["warriorUniversal"]["string"])
    T.runTimers()
    lua.execute("IMPORTBTN:Click()")
    check(lua.eval("R2F.Library.ClassCounts().WARRIOR") == WARRIOR_N, "the Warrior import landed in the library (%d)" % WARRIOR_N)
    check(MB.BrowsedClass() == "WARRIOR" and MB.IsShown() is True,
          "%s: after importing only Warrior macros the book opens on the Warrior preview" % tag)
    tabs, picks, checked = book_state(lua)
    check(tabs == [("ANY", "Universal"), ("WARRIOR", "General"), ("WARRIOR", "Arms"), ("WARRIOR", "Fury"), ("WARRIOR", "Protection")],
          "%s: Warrior preview = Universal + Warrior tabs: %s" % (tag, tabs))
    check(picks == ["PALADIN", "WARRIOR"] and checked == [False, True],
          "picker lists your class first, then Warrior; Warrior selected: %s %s" % (picks, checked))
    check(font_text(lua, "^Warrior %(preview%)$") == "Warrior (preview)", "picker label says preview")
    check(lua.eval("BTABS[2]:GetChecked()") is True, "the preview opens on the class's first new section (General)")

    # ---- Read-only: drag / click never makes a real macro -----------------------
    warrior_general = [r for r in fx["warriorUniversal"]["records"] if r["section"] == "General"]
    check(lua.eval("BSLOTS[1].entry.id") == warrior_general[0]["id"], "grid shows the Warrior's General macros")
    lua.execute("TEST.errors = {} TEST.calls = {} TEST.cursor = nil")
    lua.execute("BSLOTS[1]:Fire('OnDragStart')")
    msg = lua.eval("R2F.L.OTHER_CLASS_USE:format('Warrior')")
    check(T.cursor is None and calls() == [] and errors() == [msg],
          "%s: dragging a Warrior macro on a Paladin is refused, nothing created: %s %s" % (tag, calls(), errors()))
    lua.execute("TEST.errors = {} BSLOTS[2]:Click('LeftButton')")
    check(T.cursor is None and calls() == [] and errors() == [msg], "left-click refused the same way")
    # The book refuses before Macros is even asked (two independent layers).
    lua.execute("ENSURES = 0 local orig = R2F.Macros.Ensure R2F.Macros.Ensure = function(...) ENSURES = ENSURES + 1"
                " return orig(...) end TEST.errors = {} BSLOTS[1]:Fire('OnDragStart') BSLOTS[1]:Click('LeftButton')"
                " R2F.Macros.Ensure = orig")
    check(lua.eval("ENSURES") == 0 and errors() == [msg, msg], "the book's own guard: Macros.Ensure never called for a preview")
    for fn in ("Ensure", "Create", "Replace"):
        lua.execute("TEST.errors = {}")
        check(lua.eval("R2F.Macros.%s(%r)" % (fn, warrior_general[0]["id"])) is False and errors() == [msg] and calls() == [],
              "Macros.%s refuses another class's macro on its own (the real gate)" % fn)
    # A Paladin macro called like the Warrior's: still no Replace popup for it.
    lua.execute("TEST.addMacro(%r, '/say mine', true) CONFIRMSHOWN = R2FConfirm and R2FConfirm:IsShown()"
                % warrior_general[0]["short"])
    lua.execute("TEST.errors = {}")
    lua.eval("R2F.Macros.Ensure")(warrior_general[0]["id"])
    check(lua.eval("not (R2FConfirm and R2FConfirm:IsShown())") is True and T.bodyOf(warrior_general[0]["short"]) == "/say mine",
          "no Replace popup for another class's macro, the player's own macro untouched")
    lua.execute("BSLOTS[1]:Fire('OnEnter')")
    tip = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(tip[-2:] == [msg, L.TIP_SHARE] and L.TIP_DRAG not in tip,
          "read-only tooltip: why + Shift-click hint, no drag hint: %s" % tip[-2:])
    shown = [i for i in range(1, 13) if lua.eval("BSLOTS[%d].__shown" % i)]
    subs = [lua.eval("BSLOTS[%d].sub.__text" % i) for i in shown]
    check(all(lua.eval("BSLOTS[%d].icon.__desat" % i) is True for i in shown) and L.LEARN_LATER not in subs
          and len(shown) == 12, "read-only icons are grey, subtext is the group (never Learn later): %s" % subs)
    # Same macros on a Warrior: some are "Learn later" (spell unknown), proving the check above means something.
    lua.execute("R2F.playerClass = 'WARRIOR' R2F.MacroBook.Refresh()")
    check(L.LEARN_LATER in [lua.eval("BSLOTS[%d].sub.__text" % i) for i in shown],
          "(control: the same page on a Warrior does show Learn later)")
    lua.execute("R2F.playerClass = 'PALADIN' R2F.MacroBook.Browse('WARRIOR')")
    check(lua.eval("BSLOTS[1].readOnly") is True, "back on the Paladin, previewing Warrior again")
    T.shift = True
    lua.execute("TEST.chatInsert = nil BSLOTS[1]:Click('LeftButton')")
    T.shift = False
    check(lua.eval("TEST.chatInsert") is not None and calls() == [], "Shift-click still shares a previewed macro in chat")

    # ---- Universal stays usable while previewing --------------------------------
    lua.execute("BTABS[1]:Click()")
    check(lua.eval("BSLOTS[1].entry.class") == "ANY" and lua.eval("BSLOTS[1].readOnly") is False,
          "Universal entries are not read-only in the Warrior preview")
    lua.execute("TEST.cursor = nil TEST.errors = {} BSLOTS[1]:Fire('OnDragStart')")
    check(T.cursor == lua.eval("BSLOTS[1].entry.short") and errors() == [], "dragging a Universal macro works while previewing")
    note = font_text(lua, "^Previewing ")
    check(note is not None and note.startswith(lua.eval("R2F.L.BROWSE_NOTE:format('Warrior')")),
          "Universal tab in preview: the read-only / this-character note: %r" % note)
    check(font_text(lua, "You also have macros for") is None, "5.7's line is left out while previewing")

    # ---- Counters and gold checks = the character you're playing ----------------
    check(font_text(lua, "^Character %d+ /") == "Character 1 / 30" and font_text(lua, "^Account %d+ /") == "Account 0 / 120",
          "slot counters count this character's real macros while previewing: %s / %s"
          % (font_text(lua, "^Character %d+ /"), font_text(lua, "^Account %d+ /")))
    # An account-slot macro made from a Warrior entry on another character, and on
    # THIS character's bar: the check shows (real state), the others don't.
    hs = warrior_general[1]
    lua.eval("""function(id, short, body)
      TEST.addMacro(short, body, false)
      R2F.Library.SetCreated(id, { name = short, hash = R2F.Library.Hash(body), account = true })
      TEST.actions[7] = short end""")(hs["id"], hs["short"], hs["body"])
    lua.execute("BTABS[2]:Click()")
    find_frames(lua, "f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton", "BSLOTS")
    check(lua.eval("BSLOTS[2].entry.id") == hs["id"] and lua.eval("BSLOTS[2].check.__shown") is True
          and lua.eval("BSLOTS[3].check.__shown") is False,
          "gold check in preview = on THIS character's bars (account macro on slot 7)")
    check(font_text(lua, "^Account %d+ /") == "Account 1 / 120", "account counter follows the live macro list")
    check(note is not None and font_text(lua, "^Previewing ") is not None, "class tab in preview carries the note too")
    lua.execute("TEST.actions[7] = nil")
    T.fire("ACTIONBAR_SLOT_CHANGED")
    T.runTimers()
    check(lua.eval("BSLOTS[2].check.__shown") is False, "taking it off the bar clears the check (live, while previewing)")
    lua.execute("BSLOTS[2]:Fire('OnEnter')")
    check(L.TIP_ON_BARS not in lua_table_to_list(lua.eval("GameTooltip.lines")), "no on-bars tooltip line once it's off")

    # ---- Back to your own class: full interaction --------------------------------
    lua.execute("PICKS[1]:Click()")
    tabs, picks, checked = book_state(lua)
    check(MB.BrowsedClass() == "PALADIN" and checked == [True, False] and tabs[1][0] == "PALADIN",
          "%s: clicking your class returns to the Paladin view: %s" % (tag, tabs))
    check(lua.eval("BTABS[2]:GetChecked()") is True, "picking a class opens its first section")
    check(font_text(lua, "^Paladin %(your class%)$") == "Paladin (your class)", "picker label marks your own class")
    check(font_text(lua, "^Previewing ") is None, "no preview note in your own view")
    lua.execute("TEST.cursor = nil TEST.errors = {} TEST.calls = {}")
    find_frames(lua, "f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton", "BSLOTS")
    lua.execute("BSLOTS[1]:Fire('OnDragStart')")
    check(T.cursor == lua.eval("BSLOTS[1].entry.short") and calls() == ["create:" + T.cursor] and errors() == [],
          "%s: dragging your own class's macro creates + picks it up as before" % tag)
    lua.execute("BTABS[1]:Click()")
    check(font_text(lua, "^You also have macros for") is None, "no paragraph about other classes in your own view")

    # Picker tooltips.
    lua.execute("PICKS[1]:Fire('OnEnter')")
    check(lua_table_to_list(lua.eval("GameTooltip.lines")) == ["Paladin", "%d macros" % PALADIN_N, L.PICKER_TIP_YOURS],
          "own class button tooltip")
    lua.execute("PICKS[2]:Fire('OnEnter')")
    check(lua_table_to_list(lua.eval("GameTooltip.lines")) == ["Warrior", "%d macros" % WARRIOR_N,
                                                               lua.eval("R2F.L.PICKER_TIP_OTHER:format('Warrior')")],
          "other class button tooltip says preview only")
    check(lua.eval("PICKS[1].__normal.__tex") == "Interface\\TargetingFrame\\UI-Classes-Circles",
          "class button = the class circle texture")

    # ---- Remembered for the session: close / reopen / other tabs ----------------
    lua.execute("PICKS[2]:Click()")
    lua.execute("R2F.MainWindow.Hide() R2F.MacroBook.Show()")
    check(MB.BrowsedClass() == "WARRIOR" and book_state(lua)[1:] == (["PALADIN", "WARRIOR"], [False, True]),
          "%s: closing and reopening the window keeps the browsed class" % tag)
    lua.execute("R2F.MainWindow.SelectTab('home') R2F.MainWindow.SelectTab('macros')")
    check(MB.BrowsedClass() == "WARRIOR", "switching to Home and back keeps it too")
    check(lua.eval("R2FDB.settings.browse == nil and R2FCharDB.browse == nil"), "the browsed class is not saved")
    saved = (lua_literal(lua.eval("R2FDB")), lua_literal(lua.eval("R2FCharDB")))
    check("WARRIOR" not in saved[1] and "browse" not in saved[0] + saved[1],
          "nothing about browsing in SavedVariables")

    # ---- A fresh login (relog / reload) starts on your own class -----------------
    lua2, T2 = login(templates, "PALADIN", saved)
    check(lua2.eval("R2F.Library.ClassCounts().WARRIOR") == WARRIOR_N, "relog: the library came back from SavedVariables")
    lua2.execute("R2F.MacroBook.Show()")
    tabs2, picks2, checked2 = book_state(lua2)
    check(lua2.eval("R2F.MacroBook.BrowsedClass()") == "PALADIN" and checked2 == [True, False]
          and tabs2[1][0] == "PALADIN", "%s: after a relog the book opens on your own class: %s" % (tag, tabs2))

    # ---- The browsed class emptied -> back to your own ---------------------------
    lua.execute("PICKS[2]:Click()")
    lua.execute("for id, e in pairs(R2F.Library.db.library) do if e.class == 'WARRIOR' then R2F.Library.Remove(id) end end"
                " R2F.MacroBook.Refresh()")
    tabs, picks, _ = book_state(lua)
    check(MB.BrowsedClass() == "PALADIN" and picks == [] and tabs[0] == ("ANY", "Universal")
          and all(c in ("ANY", "PALADIN") for c, _ in tabs) and len(tabs) == 5,
          "%s: removing every Warrior macro falls back to your class, picker gone" % tag)

    # ---- Every class: only classes with macros, roster order, own first -----------
    apply_classes(lua, fx, {"ANY", "PRIEST", "WARLOCK", "MAGE", "ROGUE", "SHAMAN", "HUNTER", "PALADIN", "WARRIOR"}, 2)
    lua.execute("R2F.MacroBook.Refresh()")
    tabs, picks, _ = book_state(lua)
    check(picks == ["PALADIN", "PRIEST", "WARLOCK", "MAGE", "ROGUE", "SHAMAN", "HUNTER", "WARRIOR"],
          "picker: your class, then every class with macros in roster order, no Druid: %s" % picks)
    check(lua.eval("PICKS[2].__normal.__tex") == "Interface\\Icons\\INV_Misc_QuestionMark",
          "a class without CLASS_ICON_TCOORDS gets the question mark, not a wrong slice")
    lua.execute("PICKS[2]:Click()")
    tabs, _, _ = book_state(lua)
    check(tabs == [("ANY", "Universal"), ("PRIEST", "General"), ("PRIEST", "Discipline"), ("PRIEST", "Holy"),
                   ("PRIEST", "Shadow")], "browsing Priest shows Universal + Priest tabs: %s" % tabs)

    # ---- Import lands on your own class when it brought something new for it ----
    lua.execute("R2F.Library.db.library = {}")
    apply_classes(lua, fx, {"ANY"})
    d = lua.eval("function(s) local p = R2F.Import.Parse(s) return R2F.Import.Diff(p, R2F.Library.db.library, 'PALADIN') end")(
        fx["everything"]["string"])
    check(d.firstNew["class"] == "PRIEST" and d.firstNewOwn["class"] == "PALADIN",
          "mixed import: firstNew is the Priest's, firstNewOwn the Paladin's (%s / %s)"
          % (d.firstNew["class"], d.firstNewOwn["class"]))
    apply_classes(lua, fx, {"ANY", "PRIEST", "PALADIN"}, 3)
    lua.execute("R2F.MacroBook.ShowSection(%r, %r)" % ("PRIEST", "General"))
    check(MB.BrowsedClass() == "PRIEST", "ShowSection on another class opens its preview")
    lua.execute("R2F.MacroBook.ShowSection('ANY', 'Universal')")
    check(MB.BrowsedClass() == "PALADIN", "ShowSection on Universal returns to your own view")

    # ---- A second character, a Mage -------------------------------------------
    lua3, T3 = login(templates, "MAGE")
    # Mixed import through the Import window (Universal already in the library,
    # so the first NEW record is a Priest's): the book opens on your own class.
    apply_classes(lua3, fx, {"ANY"})
    lua3.execute('SlashCmdList.R2F("import")')
    lua3.execute("""
      for _, f in ipairs(TEST.allFrames) do
        if f.__kind == 'EditBox' and f.__scripts.OnTextChanged and f.__parent and
           (f.__parent == R2FImportScroll or f.__parent == R2FImportScrollPlain) then EDIT = f end
        if f.__kind == 'Button' and f.__text == 'Import' and f.__parent == R2FImport then IMPORTBTN = f end
      end""")
    lua3.eval("EDIT.SetText")(lua3.eval("EDIT"), fx["everything"]["string"])
    T3.runTimers()
    lua3.execute("IMPORTBTN:Click()")
    check(lua3.eval("R2F.MacroBook.BrowsedClass()") == "MAGE"
          and lua3.eval("R2F.MacroBook.IsShown()") is True,
          "%s: an import with new macros for your class opens your own view, not the first class in it" % tag)
    # ---- No new globals -----------------------------------------------------------
    lua.execute("NEWG = {} for k in pairs(_G) do if not BEFORE[k] then NEWG[#NEWG + 1] = k end end")
    test_vars = {"EDIT", "IMPORTBTN", "BTABS", "PICKS", "BSLOTS", "FT", "NS", "NEWG", "CONFIRMSHOWN", "ENSURES"}
    bad = [g for g in lua_table_to_list(lua.eval("NEWG")) if g not in test_vars and not g.startswith("R2F")
           and g not in ("SLASH_R2F1", "SLASH_R2FT1", "SLASH_R2FWAY1", "SLASH_R2FWAY2", "TomTom") and g not in BINDING_GLOBALS]
    check(not bad, "%s: the class picker adds no globals: %s" % (tag, bad))


def test_remove_from_library(templates, fx):
    """v0.10.0: right-click > Remove from library asks first, removes the library entry
    only (never the real macro), and a later import counts it as new again.
    Plus the Tidy up tooltip."""
    tag = "templates" if templates else "fallbacks"
    lua, T = login(templates, "PALADIN")
    L = lua.eval("R2F.L")
    calls = lambda: lua_table_to_list(lua.eval("TEST.calls"))
    apply_classes(lua, fx, {"ANY", "PALADIN"})
    lua.execute("R2F.MacroBook.ShowSection('PALADIN', 'General')")
    find_frames(lua, "f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton", "BSLOTS")
    rec = lua.eval("BSLOTS[1].entry")
    mid, short, name, body = rec.id, rec.short, rec.name, rec.body
    # A real macro made from it, on a bar.
    lua.execute("BSLOTS[1]:Fire('OnDragStart')")
    lua.execute("TEST.actions[3] = %r" % short)
    check(lua.eval("GetMacroIndexByName(%r)" % short) > 0, "real macro made from %s" % mid)
    lua.execute("TEST.calls = {}")

    def open_remove(slot=1):
        lua.execute("BSLOTS[%d]:Click('RightButton')" % slot)
        find_frames(lua, "f.__kind == 'Button' and f.__text == R2F.L.MENU_REMOVE", "RMB")
        lua.execute("RMB[1]:Click()")

    open_remove()
    check(lua.eval("R2FConfirm:IsShown()") is True and lua.eval("R2F.Library.Get(%r) ~= nil" % mid),
          "%s: Remove from library opens the confirm popup and removes nothing yet" % tag)
    text = lua.eval("R2FConfirm.text.__text")
    check(text == lua.eval("R2F.L.REMOVE_CONFIRM:format(%s, %s)" % (json.dumps(name), json.dumps(short))),
          "confirm names the macro and says the real macro stays: %r" % text)
    check(lua.eval("R2FConfirm.yes.__text") == L.BTN_REMOVE and lua.eval("R2FConfirm.no.__text") == L.BTN_CANCEL,
          "confirm buttons: Remove / Cancel")
    lua.execute("R2FConfirm.no:Click()")
    check(lua.eval("R2F.Library.Get(%r) ~= nil" % mid) and lua.eval("BSLOTS[1].entry.id") == mid,
          "Cancel keeps it in the library and the grid")
    open_remove()
    T.chat = lua.table()
    lua.execute("R2FConfirm.yes:Click()")
    check(lua.eval("R2F.Library.Get(%r) == nil" % mid), "%s: Remove confirmed: gone from the library" % tag)
    find_frames(lua, "f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton and f.__shown", "VIS")
    shown_ids = [lua.eval("VIS[%d].entry.id" % i) for i in range(1, lua.eval("#VIS") + 1)]
    check(mid not in shown_ids, "and gone from the grid")
    check(calls() == [] and T.bodyOf(short) == body and lua.eval("TEST.actions[3]") == short,
          "the real macro is untouched: no delete/edit, same body, still on the bar")
    check(lua.eval("R2F.Library.Created(%r) ~= nil" % mid), "its created record stays (Tidy up / Remove all still know it)")
    check(any(("removed %s from the library." % short) in c for c in chat_lines(lua)),
          "chat confirms the removal")
    lua.execute("TEST.actions[3] = nil")
    cands = [c.id for c in lua_table_to_list(lua.eval("R2F.Macros.TidyCandidates()"))]
    check(mid in cands, "Tidy up can still delete the real macro once it's off the bar")
    lua.execute("TEST.actions[3] = %r" % short)

    # Re-import: counted as new (not updated), and back in the book.
    d = lua.eval("function(s) local p = R2F.Import.Parse(s) return R2F.Import.Diff(p, R2F.Library.db.library, 'PALADIN') end")(
        fx["everything"]["string"])
    check(d.status[mid] == "new", "%s: re-importing a removed macro counts it as new (%s)" % (tag, d.status[mid]))
    other_status = d.status[lua.eval("BSLOTS[2].entry.id")]
    check(other_status == "unchanged", "the macros that stayed are unchanged (%s)" % other_status)
    lua.eval("function(s) R2F.Import.Commit(R2F.Import.Parse(s), 'PALADIN', 9) end")(fx["everything"]["string"])
    lua.execute("R2F.MacroBook.ShowSection('PALADIN', 'General')")
    check(lua.eval("BSLOTS[1].entry.id") == mid and lua.eval("BSLOTS[1].check.__shown") is True,
          "re-imported: back in the grid, and its real macro on the bar is recognised again")

    # Popup accepted after the entry already went away: nothing happens, no error.
    open_remove()
    lua.execute("R2F.Library.Remove(%r)" % mid)
    T.chat = lua.table()
    lua.execute("R2FConfirm.yes:Click()")
    check(chat_lines(lua) == [], "accepting after the entry is already gone does nothing")

    # Another class's macro while previewing: allowed (library only, no game macro).
    lua.execute("R2F.MacroBook.Browse('WARRIOR')")
    find_frames(lua, "f.__kind == 'Button' and f.__scripts.OnDragStart and f ~= R2FMinimapButton", "BSLOTS")
    wid = lua.eval("BSLOTS[1].entry.id")
    check(wid.startswith("WARRIOR/") and lua.eval("BSLOTS[1].readOnly") is True, "previewing Warrior")
    lua.execute("TEST.calls = {}")
    open_remove()
    check(lua.eval("R2FConfirm:IsShown()") is True, "%s: Remove from library is offered for a previewed class too" % tag)
    lua.execute("R2FConfirm.yes:Click()")
    check(lua.eval("R2F.Library.Get(%r) == nil" % wid) and calls() == [],
          "removing a previewed class's macro only touches the library")
    # Copy text works read-only too.
    lua.execute("BSLOTS[1]:Click('RightButton')")
    find_frames(lua, "f.__kind == 'Button' and f.__text == R2F.L.MENU_COPY", "CPB")
    lua.execute("CPB[1]:Click()")
    check(lua.eval("R2FCopy:IsShown()") is True and lua.eval("R2FCopy.text") == lua.eval("BSLOTS[1].entry.body"),
          "Copy text works on a previewed macro")

    # ---- Tidy up tooltip -----------------------------------------------------------
    find_frames(lua, "f.__kind == 'Button' and f.__text == R2F.L.BTN_TIDY", "TIDYB")
    lua.execute("TIDYB[1]:Fire('OnEnter')")
    tip = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(tip == [L.BTN_TIDY, L.TIDY_TIP, L.TIDY_TIP_LIBRARY], "%s: Tidy up tooltip: %s" % (tag, tip))
    check("aren't on any action bar" in L.TIDY_TIP and "haven't edited" in L.TIDY_TIP
          and "Remove from library" in L.TIDY_TIP_LIBRARY, "Tidy up tooltip explains it and contrasts Remove from library")
    lua.execute("R2FDB.settings.combatClose = false")
    T.fire("PLAYER_REGEN_DISABLED")
    lua.execute("TIDYB[1]:Fire('OnEnter')")
    tip = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(lua.eval("TIDYB[1].__enabled") is False and tip[-1] == L.TIDY_TIP_COMBAT,
          "in combat Tidy up is greyed out and its tooltip says why")
    T.fire("PLAYER_REGEN_ENABLED")


def test_hud():
    """Overhaul phase 8: the HUD. Safe new-install defaults, never-moved saved positions, edit mode, one slot style."""
    # --- A new install: everything off, sounds off, nothing stacked or off screen ---------------------------------
    lua, T = reminder_runtime("SHAMAN", "nil")   # no saved data at all: a new install
    pieces = ["stance", "aspect", "imbue", "pet", "ammo", "repair", "rested", "tracking", "buffs", "maelstrom", "clearcasting"]
    check(all(lua.eval("R2FDB.%s.shown" % k) is False for k in pieces), "phase 8: a new install has every reminder off")
    check(lua.eval("R2FDB.maelstrom.sound") is False and lua.eval("R2FDB.clearcasting.sound") is False, "phase 8: new install: sounds off")
    check(all(lua.eval("R2FDB.timers.%s.shown" % k) is False for k in ("walkonair", "wellfed", "seal", "sliceanddice")),
          "phase 8: new install: the countdown reminders are off too")
    pos = {}
    for k in pieces + ["timers.walkonair", "timers.wellfed", "timers.seal", "timers.sliceanddice"]:
        pos[k] = (lua.eval("R2FDB.%s.x" % k), lua.eval("R2FDB.%s.y" % k))
    check(all(abs(x) <= 300 and -400 < y < 400 for x, y in pos.values()), "phase 8: every default is on screen %s" % pos)
    row = [pos[k] for k in ("pet", "ammo", "repair", "rested", "tracking", "buffs", "timers.walkonair", "timers.wellfed")]
    check(len(set(row)) == len(row) and all(y == -140 for _, y in row), "phase 8: the row sits below the character, nothing stacked")
    check(pos["maelstrom"][1] > 0 and pos["clearcasting"][1] > 0 and pos["maelstrom"] != pos["clearcasting"],
          "phase 8: the procs are stacked above the centre")
    # --- An existing profile keeps its places and its choices -------------------------------------------------------
    preset = ("{ version = 1, stance = { shown = true, lock = false, scale = 1.25, x = 111, y = 222 }, "
              "maelstrom = { shown = true, lock = true, sound = true, scale = 1.5, x = 7, y = 8 } }")
    lua, T = reminder_runtime("SHAMAN", preset)
    check(lua.eval("R2FDB.stance.x") == 111 and lua.eval("R2FDB.stance.y") == 222 and lua.eval("R2FDB.stance.shown") is True,
          "phase 8: a saved stance position and switch stay")
    check(lua.eval("R2FDB.maelstrom.x") == 7 and lua.eval("R2FDB.maelstrom.sound") is True, "phase 8: a saved proc keeps its place and sound")
    # --- Edit mode ----------------------------------------------------------------------------------------------------
    lua, T = reminder_runtime("WARRIOR")
    lua.execute("R2F.Stance.SetShown(true) R2F.Stance.SetLock(true) R2FDB.stance.x = 100 R2FDB.stance.y = -140")
    lua.execute("TEST.combat = false")
    check(lua.eval("R2F.Reminders.EditStart()") is True and lua.eval("R2F.Reminders.IsEditing()") is True, "phase 8: edit mode starts")
    check(lua.eval("R2FDB.stance.lock") is False and lua.eval("R2FStanceFrame.nameText:IsShown()") is True
          and lua.eval("R2FHudEditBar:IsShown()") is True, "phase 8: the piece unlocks and shows its name; the bar is up")
    lua.execute("R2FStanceFrame.__cx = 203 R2FStanceFrame.__cy = -131 R2FStanceFrame:GetScript('OnDragStop')(R2FStanceFrame)")
    check(lua.eval("R2FDB.stance.x") % 8 == 0 and lua.eval("R2FDB.stance.y") % 8 == 0, "phase 8: a dropped piece snaps to the 8 px grid")
    lua.execute("R2F.Reminders.EditEnd(false)")
    check(lua.eval("R2FDB.stance.x") == 100 and lua.eval("R2FDB.stance.y") == -140 and lua.eval("R2FDB.stance.lock") is True
          and lua.eval("R2FHudEditBar:IsShown()") is False, "phase 8: Revert puts the place back and locks")
    lua.execute("R2F.Reminders.EditStart() R2FStanceFrame.__cx = 203 R2FStanceFrame.__cy = -131 "
                "R2FStanceFrame:GetScript('OnDragStop')(R2FStanceFrame) R2F.Reminders.EditEnd(true)")
    check(lua.eval("R2FDB.stance.x") != 100 and lua.eval("R2FDB.stance.lock") is True, "phase 8: Done keeps the place and locks")
    lua.execute("R2F.Reminders.EditStart() R2F.Reminders.ResetPositions()")
    check(lua.eval("R2FDB.stance.x") == lua.eval("(R2F.Library.HudPos('stance'))") and lua.eval("R2FDB.stance.y") == -140,
          "phase 8: Reset positions restores the default")
    lua.execute("TEST.combat = true")
    T.fire("PLAYER_REGEN_DISABLED")
    check(lua.eval("R2F.Reminders.IsEditing()") is False, "phase 8: combat ends edit mode by itself")
    lua.execute("TEST.combat = true")
    check(lua.eval("R2F.Reminders.EditStart()") is False, "phase 8: edit mode does not start in combat")
    lua.execute("TEST.combat = false")
    # --- One slot style, from the look's roles -----------------------------------------------------------------------
    check(lua.eval("R2FStanceFrame:GetWidth()") == 40, "phase 8: the slot is 40 px")
    lua.execute("R2F.Theme.Set('codex')")
    codex = lua.eval("table.concat(R2F.Reminders.StateColor('missing'), ',')")
    lua.execute("R2F.Theme.Set('classic')")
    check(codex != lua.eval("table.concat(R2F.Reminders.StateColor('missing'), ',')"), "phase 8: a skin changes the slot colours")
    lua.execute("R2F.Theme.Set('codex')")
    # --- The Move button on the Reminders page; the arrow's hint says itself three times ------------------------------
    lua, T = gameplay_runtime()
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('icons')")
    find_frames(lua, "f.__kind == 'Button' and f.__text == R2F.L.HUD_MOVE", "MV")
    check(lua.eval("#MV") >= 1, "phase 8: the Reminders page has a Move reminders button")
    lua, T = waypoint_runtime(nav=True)
    lua.execute("TEST.hereMap = 1426 TEST.herePos = { 0.5, 0.5 } R2F.Library.db.nav.hintCount = nil")
    for _ in range(4):
        lua.execute("R2F.Nav.SetTarget(1426, 50, 50, 'Spot', 'Dun Morogh')")
    check(lua.eval("R2F.Library.db.nav.hintCount") == 4 and lua.eval("R2FNavFrame.hint.__text") == "", "phase 8: the arrow counts its waypoints for the hint")


def test_tweaks_rail():
    """Overhaul phase 7: the Tweaks rail, full-width rows, unfolding options, reminders list, arrow preview."""
    lua, T = gameplay_runtime()
    lua.execute("C_Container = C_Container or {} C_Container.SortBags = C_Container.SortBags or function() end")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.Theme.Set('codex')")
    order = [lua.eval("R2F.GameplayTab.RAIL_ORDER[%d]" % i) for i in range(1, 10)]
    check(order == ["quests", "vendors", "screen", "bags", "bars", "alerts", "icons", "arrow", "game"], "phase 7: rail order %s" % order)
    names = {k: lua.eval("R2F.L.GP_PAGE_" + k.upper()) for k in ("VENDORS", "SCREEN", "ICONS", "ARROW")}
    check(names == {"VENDORS": "Vendors and mail", "SCREEN": "Chat and screen", "ICONS": "Reminders", "ARROW": "Arrow"},
          "phase 7: plain category names %s" % names)
    # The rail shows an "on" count per category.
    lua.execute("R2F.Gameplay.SetOn('questaccept', true) R2F.Gameplay.SetOn('questturnin', true) R2F.GameplayTab.ShowPage('quests')")
    find_frames(lua, "f.pageKey == 'quests' and f.__kind == 'Button'", "RQ")
    check(lua.eval("RQ[1].count.__text") == "2" and lua.eval("RQ[1].label.__text") == "Quests", "phase 7: the rail counts what is on (Quests 2)")
    # Rows are as wide as the page, the hint sits under the name.
    check(lua.eval("(function() for _, f in ipairs(TEST.allFrames) do if f.__kind == 'FontString' and f.__text == R2F.L.GP_QACCEPT_HINT then return f.__w end end end)()") >= 380,
          "phase 7: a hint runs the full width of the row")
    # Options unfold only while the feature is on and opened.
    lua.execute("R2F.Gameplay.SetOn('reactalert', false) R2F.RemindersTab.OpenGroups().reactalert = nil R2F.GameplayTab.ShowPage('alerts')")
    check(lua.eval("R2F.GameplayTab.Frames().chevrons.reactalert:IsShown()") is False, "phase 7: no chevron while the feature is off")
    check(lua.eval("R2F.GameplayTab.Frames().alertOpts:IsShown()") is False, "phase 7: the alert options are not visible while it is off")
    lua.execute("R2F.Gameplay.SetOn('reactalert', true)")
    check(lua.eval("R2F.GameplayTab.Frames().chevrons.reactalert:IsShown()") is True
          and lua.eval("R2F.GameplayTab.Frames().alertOpts:IsShown()") is False, "phase 7: on, but folded: chevron only")
    lua.execute("R2F.GameplayTab.Frames().chevrons.reactalert:Click()")
    check(lua.eval("R2F.GameplayTab.Frames().alertOpts:IsShown()") is True and lua.eval("R2FDB.settings.hudOpen.reactalert") is True,
          "phase 7: the chevron unfolds the size and outline, and it is remembered")
    lua.execute("R2F.GameplayTab.Frames().chevrons.reactalert:Click() R2F.Gameplay.SetOn('reactalert', false)")
    # Reset page asks first.
    lua.execute("R2F.Gameplay.SetOn('reactalert', true) R2F.GameplayTab.Frames().resetButton:Click()")
    check(lua.eval("R2F.Gameplay.IsOn('reactalert')") is True, "phase 7: Reset page does nothing until it is confirmed")
    lua.execute("R2F.GameplayTab.Frames().chevrons.reactalert:Click()")
    check(lua.eval("R2FDB.settings.hudOpen.reactalert") is True, "phase 7: the alert options are unfolded before the reset")
    lua.execute("R2F.GameplayTab.ResetPage()")
    check(lua.eval("R2F.Gameplay.IsOn('reactalert')") is False, "phase 7: confirmed, the page is reset")
    check(lua.eval("R2FDB.settings.hudOpen.reactalert") is None, "phase 7: a reset page has its options folded again")
    lua.execute("R2F.Gameplay.SetOn('reactalert', true)")
    check(lua.eval("R2F.GameplayTab.Frames().alertOpts:IsShown()") is False, "phase 7: ticking the feature again shows it folded")
    lua.execute("R2F.Gameplay.SetOn('reactalert', false)")
    lua.execute("R2F.GameplayTab.ShowPage('game')")
    check(lua.eval("R2F.GameplayTab.Frames().resetButton:IsShown()") is False, "phase 7: no Reset page on the Game page")
    # A category that nothing can serve is left off the rail and cannot be opened.
    lua.execute("R2F.GameplayTab.ShowPage('bars')")
    lua.execute("local d = R2F.Gameplay.FEATURES for _, def in ipairs(d) do if def.group == 'bars' then def.available = function() return false end end end "
                "R2F.GameplayTab.LayoutRail()")
    check(lua.eval("R2F.GameplayTab.Frames().rail.bars:IsShown()") is False, "phase 7: a category with nothing available leaves the rail")
    lua.execute("R2F.GameplayTab.ShowPage('bars')")
    check(lua.eval("R2F.GameplayTab.CurrentPage()") == "quests", "phase 7: an unavailable category falls back to Quests")
    # Arrow: size, look and a live preview.
    lua.execute("R2F.GameplayTab.ShowPage('arrow') R2F.Nav.SetStyle('flat')")
    pv = lua.eval("R2F.GameplayTab.Frames().preview.tex.__tex")
    lua.execute("R2F.Nav.SetStyle('gilded') R2F.GameplayTab.Refresh()")
    check(lua.eval("R2F.GameplayTab.Frames().preview.tex.__tex") != pv, "phase 7: the preview follows the chosen look")
    check(lua.eval("R2F.GameplayTab.Frames().preview.label.__text") == "Preview", "phase 7: the preview is labelled")
    # Reminders: one list, status text, options folded until on and unfolded.
    lua, T = reminder_runtime("WARRIOR")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('icons')")
    lua.execute("for _, d in ipairs(R2F.Reminders.ForPlayer()) do d.module.Db().shown = false end R2F.GameplayTab.Refresh()")
    check(lua.eval("R2F.RemindersTab.OnCount()") == 0, "phase 7: the count is 0 with every reminder off")
    lua.execute("R2FDB.stance.shown = true R2F.GameplayTab.Refresh()")
    check(lua.eval("R2F.RemindersTab.OnCount()") >= 1, "phase 7: the count follows what is shown")
    lua.execute("R2F.GameplayTab.ShowPage('quests')")
    find_frames(lua, "f.pageKey == 'icons' and f.__kind == 'Button'", "RI")
    check(lua.eval("tonumber(RI[1].count.__text) >= 1"), "phase 7: the Reminders entry on the rail shows the count")
    lua.execute("R2F.RemindersTab.OpenGroups().stance = true R2F.GameplayTab.ShowPage('icons') R2F.GameplayTab.ResetPage()")
    check(lua.eval("R2F.RemindersTab.OnCount()") == 0 and lua.eval("R2F.RemindersTab.OpenGroups().stance") is None,
          "phase 7: Reset page on Reminders switches them off and folds them")


def test_textures_shipped():
    """Every shipped TGA is a power-of-two true-color file (plain type 2 or RLE type 10) and the media folder stays in budget."""
    media = os.path.join(ADDON, "media")
    bad, total, rle = [], 0, 0
    for d, _, files in os.walk(media):
        for name in files:
            path = os.path.join(d, name)
            total += os.path.getsize(path)
            if not name.lower().endswith(".tga"):
                continue
            head = open(path, "rb").read(18)
            w, h = head[12] | head[13] << 8, head[14] | head[15] << 8
            rle += head[2] == 10
            if (w & (w - 1) or h & (h - 1) or not w or not h or head[2] not in (2, 10) or head[1] != 0
                    or head[16] not in (24, 32)):
                bad.append("%s %dx%d type %d %dbit" % (os.path.relpath(path, media), w, h, head[2], head[16]))
    check(not bad, "shipped TGAs: power-of-two, true-color, plain or RLE: %s" % bad)
    check(rle > 0, "shipped TGAs: the big ones are RLE-compressed (run python addon/art/tga_rle.py)")
    check(total <= MEDIA_BUDGET_BYTES, "media folder %.2f MB is within its %.2f MB budget (MEDIA_BUDGET_BYTES in run_tests.py)"
          % (total / 1e6, MEDIA_BUDGET_BYTES / 1e6))
    big = [n for n in ("arrow3d_gilded.tga",) if os.path.getsize(os.path.join(media, n)) > 1_000_000]
    check(not big, "the 1024 x 1024 arrow sheet is RLE-compressed: %s" % big)


def test_spec_identity():
    """Overhaul phase 6: spec paintings, sigils and hues; the leading tree stands out; ledger and button row."""
    sys.path.insert(0, os.path.join(ROOT, "addon", "art"))
    import specs_css
    with open(os.path.join(ADDON, "SpecData.lua"), encoding="utf-8", newline="") as f:
        check(f.read().replace("\r\n", "\n") == specs_css.spec_data_lua(), "SpecData.lua matches specs.css (run python build.py)")
    for sp in specs_css.read():
        path = os.path.join(ADDON, "media", "codex", "art", sp["key"] + ".tga")
        head = open(path, "rb").read(18) if os.path.isfile(path) else b""
        check(len(head) == 18 and head[2] in (2, 10) and head[12:17] == bytes((0, 1, 0, 1, 24)),
              "spec art %s: true-color 256 x 256, 24-bit" % sp["key"])
    with open(os.path.join(ADDON, "media", "codex", "codex_sigils.tga"), "rb") as f:
        check(f.read(18)[12:17] == bytes((0, 2, 0, 1, 32)), "the sigil atlas is 512 x 256, 32-bit")
    test_textures_shipped()
    lua = new_runtime()
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    names = lua.eval("""(function() local bad = {}
      for _, id in ipairs(R2F.TalentCalc.ORDER) do
        for t, tree in ipairs(R2F.TalentCalc.Trees(id)) do
          local want = id .. '-' .. tree.name:lower():gsub(' ', '-')
          local info = R2F.Spec.Info(id, t)
          if not info or info.key ~= want then bad[#bad + 1] = want end
        end
      end
      return table.concat(bad, ' ') end)()""")
    check(names == "", "every tree of the talent data has its own spec, in tree order: %s" % names)
    check(lua.eval("R2F.Spec.Dominant({ 0, 0, 0 }) == nil and R2F.Spec.Dominant({ 3, 5, 5 }) == 2 and R2F.Spec.Dominant({ 1 }) == 1") is True,
          "the leading tree: most points, the first of equals, none while empty")
    lua.execute("R2F.MainWindow.Show('talents') R2F.TalentPanel.SelectClass('mage') R2F.TalentPanel.SelectClass('priest')")
    def lead():
        return lua.eval("R2F.TalentPanel.lead")
    find_frames(lua, "f.__kind == 'Texture' and type(f.__tex) == 'string' and f.__tex:find('media\\\\codex\\\\art\\\\') ~= nil and f.__shown", "SART")
    check(lead() is None and lua.eval("#SART") == 3, "an empty board: no tree leads, three paintings (%d)" % lua.eval("#SART"))
    first = "(function() local c = R2F.TalentCalc.Recommended('priest') for _, b in ipairs(c) do if b.name:find('Shadow') then return b.code end end end)()"
    lua.execute("R2F.TalentPanel.SetLink(R2F.Talents.SITE_URL .. 'priest/' .. %s .. '~' .. R2F.TalentCalc.Hash('priest'))" % first)
    find_frames(lua, "f.__kind == 'Texture' and type(f.__tex) == 'string' and f.__tex:find('priest%-shadow') ~= nil", "SH")
    check(lead() == 3 and lua.eval("#SH") >= 1 and lua.eval("SH[1].__vertex[1]") == 1, "a Shadow build: the third tree leads at full brightness")
    find_frames(lua, "f.__kind == 'Texture' and type(f.__tex) == 'string' and f.__tex:find('priest%-holy') ~= nil", "HO")
    check(abs(lua.eval("HO[1].__vertex[1]") - 0.7) < 1e-6, "the other trees are dimmed")
    find_frames(lua, "f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:find(' spent, ') ~= nil", "LED")
    check(lua.eval("#LED") == 1 and "level" in lua.eval("LED[1].__text") and " / " in lua.eval("LED[1].__text"),
          "one ledger line: tree points, spent, left, level")
    lua.execute("R2F.TalentPanel.Clear()")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.TALENT_LEARN_EMPTY", "WHY")
    check(lead() is None, "Reset: no tree leads")
    lua.execute("R2F.TalentPanel.SelectClass(R2F.Talents.ClassId())")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.TALENT_LEARN_EMPTY", "WHY")
    check(lua.eval("#WHY") == 1, "your own empty board says why Learn is greyed")
    lua.execute("R2F.UI.ContextMenu = function(items) MENU = items end R2F.TalentPanel.LoadoutsMenu()")
    check(lua.eval("MENU[2].text == R2F.L.TALENT_SAVE_CURRENT") is True and lua.eval("R2F.L.BTN_SAVE_LOADOUT") is None,
          "saving is in the Loadouts menu")
    # Title bar: your leading spec's sigil, the logo while nothing is spent.
    lua.execute("R2F.Talents.ReadTrees = function() return { { { rank = 0 } }, { { rank = 0 } }, { { rank = 0 } } } end "
                "R2F.MainWindow.UpdateIdentity()")
    check(lua.eval("R2FMain.r2fLogo.__tex").endswith("logo128"), "nothing spent: the addon's logo")
    lua.execute("R2F.Talents.ReadTrees = function() return { { { rank = 0 } }, { { rank = 9 } }, { { rank = 2 } } } end "
                "R2F.MainWindow.UpdateIdentity() R2F.MainWindow.Show('home') R2F.Home.Refresh()")
    cls = lua.eval("R2F.Talents.ClassId()")
    check(lua.eval("R2FMain.r2fLogo.__tex").endswith("logo128"), "spent points: the title bar still wears the logo")
    check(lua.eval("R2F.Home.Controls().plate.art.__shown") is True
          and lua.eval("R2F.Home.Controls().plate.art.__tex").endswith(lua.eval("R2F.Spec.Info('%s', 2).key" % cls)),
          "the Home plate wears that spec's painting")
    # Classic: same widgets, the game's own art.
    lua.execute("R2F.Theme.Set('classic') R2F.Home.Refresh() R2F.MainWindow.Show('talents')")
    find_frames(lua, "f.__kind == 'Texture' and type(f.__tex) == 'string' and f.__tex:find('media\\\\codex\\\\art\\\\') ~= nil and f.__shown", "SART")
    check(lua.eval("#SART") == 0 and lua.eval("R2F.Home.Controls().plate.art.__shown") is False, "Classic: no spec paintings")


def main():
    fx = fixtures()
    lua = new_runtime()
    test_base64(lua, fx)
    test_import_parse(lua, fx)
    test_diff_and_library(lua, fx)
    test_site_cross_check(lua, fx)
    test_macros(new_runtime(), fx)
    test_updates(new_runtime(), fx)
    test_ui_updates(fx)
    test_stance()
    test_import_replaces(fx)
    test_settings_tab(True, fx)
    test_settings_tab(False, fx)
    test_tree_names()
    test_unknown_events()
    test_bundle(fx)
    test_planner()
    test_talent_cache_and_clear()
    test_waypoint()
    test_dungeon_entrances()
    test_corpse_arrow()
    test_arrow_3d()
    test_removed_looks()
    test_codex_migration()
    test_talented_perk()
    test_welcome()
    test_repair_layout()
    test_repair_talent_retry()
    test_bags()
    test_reminders()
    test_ranks()
    test_gameplay()
    test_gameplay_extras()
    test_alterac_valley()
    test_honor_tracker()
    test_combat_banner()
    test_setup()
    test_general()
    test_action_bars()
    test_gameplay_quests()
    test_copychat()
    test_questzone()
    test_reactalert()
    test_gossipshop()
    test_quiet_in_battlegrounds()
    test_tracking()
    test_aura_probe()
    test_ui_smoke(True, fx)
    test_ui_smoke(False, fx)
    test_step5_logic(new_runtime(), fx)
    test_step5_ui(True, fx)
    test_step5_ui(False, fx)
    test_bindings_xml(new_runtime())
    test_step6_ui(True, fx)
    test_step6_ui(False, fx)
    test_minimap_libdbicon(fx)
    test_media()
    test_talents(True)
    test_talents(False)
    test_talent_preview(True)
    test_talent_preview(False)
    test_talent_calc()
    test_talent_data_fresh()
    test_open_command()
    test_sell_batches_and_chat_secret()
    test_spec_identity()
    test_tweaks_rail()
    test_hud()
    test_talent_sandbox_ui(True)
    test_talent_sandbox_ui(False)
    test_talent_learning(True)
    test_talent_learning(False)
    test_talent_traits(True)
    test_talent_traits(False)
    test_priest_parked_node()
    test_parked_filter_all_classes()
    test_talent_dump(True)
    test_talent_dump(False)
    test_talent_check(True)
    test_talent_check(False)
    test_talent_grid_jitter(True)
    test_talent_grid_jitter(False)
    test_talent_source_writes()
    test_talent_traits_learning(True)
    test_talent_traits_learning(False)
    test_free_points(True)
    test_free_points(False)
    test_talent_source_traits()
    test_quick_settings(True, fx)
    test_quick_settings(False, fx)
    test_class_picker(True, fx)
    test_class_picker(False, fx)
    test_remove_from_library(True, fx)
    test_remove_from_library(False, fx)
    test_training()
    test_training_tab()
    test_training_shipped()
    test_dialog_skin()
    test_polish()
    test_talent_game_art()
    test_hunter_aspect()
    test_audit_fixes()
    test_start_states()
    test_shaman_maelstrom()
    test_combat_banner_pet()
    test_class_timers()
    test_timers_in_combat()
    test_training_forever_shape()
    test_item_api_modern()
    test_bizme_fmb()
    test_bizme_tab()
    test_bizme_route()
    test_bizme_prices()
    print("%d checks passed, %d failed" % (PASSES, len(FAILS)))
    sys.exit(1 if FAILS else 0)


def test_training_forever_shape():
    """Forever's trainer API (Blizzard's own trainer window, blizzard_trainerui): GetTrainerServiceInfo returns
    name, serviceType ('available' | 'unavailable' | 'used'), texture, reqLevel, subText (the rank), category.
    There is no GetTrainerServiceLevelReq. The level must come from the 4th return, the rank from the 5th."""
    lua = new_runtime(True)
    lua.execute("TEST.reset()")
    lua.execute("""
      TEST.level = 20
      TEST.trainer = {
        { 'Corruption', 'available', 'tex1', 14, 'Rank 2', 'Affliction', 600 },
        { 'Curse of Doom', 'unavailable', 'tex2', 60, '', 'Affliction', 90000 },
        { 'Shadow Bolt', 'unavailable', 'tex3', 22, 'Rank 4', 'Shadow', 1500 },
        { 'Siphon Life', 'unavailable', 'tex5', 22, 'Rank 1', 'Affliction', 2200 },
        { 'Fear', 'unavailable', 'tex6', 22, 'Rank 2', 'Fear', 1800 },
        { 'Drain Soul', 'unavailable', 'tex7', 22, 'Rank 2', 'Affliction', 1700 },
        { 'Immolate', 'used', 'tex4', 1, 'Rank 1', 'Fire', 50 },
      }
      GetNumTrainerServices = function() return #TEST.trainer end
      GetTrainerServiceInfo = function(i) local t = TEST.trainer[i] return t[1], t[2], t[3], t[4], t[5], t[6] end
      GetTrainerServiceLevelReq = nil
      GetTrainerServiceCost = function(i) return TEST.trainer[i][7], false end
      IsTradeskillTrainer = function() return false end
    """)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("R2F.TrainingData = nil")   # these tests are about what the trainer window showed
    T.fire("TRAINER_SHOW")
    check(lua.eval("#R2FCharDB.training.spells") == 7, "train (Forever API): all seven services are saved")
    check(lua.eval("R2FCharDB.training.spells[1].lvl") == 14 and lua.eval("R2FCharDB.training.spells[1].r") == "Rank 2"
          and lua.eval("R2FCharDB.training.spells[1].s") == "available",
          "train (Forever API): level from the 4th return, rank from the 5th, state from the 2nd")
    a, b = lua.eval("R2F.Training.Lines()")
    check(a.startswith("Train now: 1 spell") and "Corruption (Rank 2)" in a, "train (Forever API): level 14 spell is trainable at 20: %r" % a)
    check(b.startswith("Next: level 22: ") and all(n in b for n in ("Drain Soul (Rank 2)", "Fear (Rank 2)", "Shadow Bolt (Rank 4)", "Siphon Life (Rank 1)"))
          and "more" not in b, "train (Forever API): next lists every spell of the next level, no 'and N more': %r" % b)
    # An older saved line without a rank next to the ranked one (the trainer names "Rank 2" only once rank 1 is known)
    # must not show twice, neither on Home nor after the next trainer visit.
    lua.execute("table.insert(R2FCharDB.training.spells, { n = 'Fear', r = '', lvl = 22, cost = 0, s = 'unavailable' })")
    _, b2 = lua.eval("R2F.Training.Lines()")
    check(b2.count("Fear") == 1, "train: an older rank-less copy of a spell is not listed twice on Home: %r" % b2)
    T.fire("TRAINER_SHOW")
    check(lua.eval("#R2FCharDB.training.spells") == 7, "train: a trainer visit drops the older rank-less copy")


def test_class_timers():
    """Seal timer (Paladin) and Slice and Dice timer (Rogue): the seconds left on the buff, the buff's own icon, gone when
    the buff is off (locked), only for that class."""
    for token, key, frame, aura, other in (("PALADIN", "seal", "R2FSealFrame", "Seal of Command", "R2FSliceanddiceFrame"),
                                           ("ROGUE", "sliceanddice", "R2FSliceanddiceFrame", "Slice and Dice", "R2FSealFrame")):
        lua, T = reminder_runtime(token)
        lua.execute("""TEST.now = 500 TEST.aura = { name = '%s', spellId = 77, expirationTime = 520, icon = 'buffIcon' }
          GetTime = function() return TEST.now end
          C_UnitAuras = { GetUnitAuras = function() if TEST.aura then return { TEST.aura } end return {} end }
          for _, d in ipairs(R2F.Timers.TRACK) do if d.key == '%s' then TD = d end end
          TD.module.SetLock(true) TD.module.Apply()""" % (aura, key))
        check(lua.eval("%s ~= nil" % frame) and lua.eval("%s == nil" % other), "%s timer: only this class gets the icon" % key)
        check(lua.eval("%s:IsShown()" % frame) is True and lua.eval("%s.count.__text" % frame) == "20", "%s timer: 20 seconds left" % key)
        check(lua.eval("%s.icon.__tex" % frame) == "buffIcon", "%s timer: the buff's own icon" % key)
        lua.execute("TEST.aura = nil TD.module.Apply()")
        check(lua.eval("%s:IsShown()" % frame) is False, "%s timer: buff off, locked: hidden" % key)
        lua.execute("TD.module.SetLock(false)")
        check(lua.eval("%s:IsShown()" % frame) is True, "%s timer: unlocked it shows so it can be moved" % key)
        lua.execute("TD.module.SetShown(false)")
        check(lua.eval("%s:IsShown()" % frame) is False, "%s timer: switched off" % key)
        names = lua.eval("(function() local t = {} for _, d in ipairs(R2F.Reminders.ForPlayer()) do t[#t + 1] = d.key end return table.concat(t, ',') end)()")
        check(key in names.split(","), "%s timer: its section is on the Class icons page: %s" % (key, names))
    lua, T = reminder_runtime("MAGE")
    names = lua.eval("(function() local t = {} for _, d in ipairs(R2F.Reminders.ForPlayer()) do t[#t + 1] = d.key end return table.concat(t, ',') end)()")
    check("seal" not in names.split(",") and "sliceanddice" not in names.split(","), "class timers: not for a Mage")


def test_timers_in_combat():
    """The seal / Slice and Dice timers keep going in a fight when the game hides auras (2026-10-16): another hidden aura
    does not hide ours, a hidden buff of ours is counted down from the last readable look with a "~", a recast restarts the
    estimate, and a readable list without the buff clears it."""
    lua, T = reminder_runtime("PALADIN")
    lua.execute("""TEST.now = 500 SECRET = {}
      issecretvalue = function(v) return v == 'SECRET' end
      GetTime = function() return TEST.now end
      TEST.auras = { { name = 'Seal of Command', spellId = 77, expirationTime = 2300, duration = 1800, icon = 'sealIcon' } }
      C_UnitAuras = { GetUnitAuras = function() return TEST.auras end }
      C_Spell = { GetSpellName = function(id) if id == 77 then return 'Seal of Command' end end }
      for _, d in ipairs(R2F.Timers.TRACK) do if d.key == 'seal' then TD = d end end
      TD.module.SetLock(true) TD.module.Apply()""")
    check(lua.eval("R2FSealFrame.count.__text") == "1800", "combat timer: readable out of combat: 1800 s")
    # Another aura is hidden by the game, ours is still readable further down the list.
    lua.execute("TEST.auras = { { name = 'SECRET', spellId = 'SECRET', expirationTime = 'SECRET' }, "
                "{ name = 'Seal of Command', spellId = 77, expirationTime = 2300, duration = 1800, icon = 'sealIcon' } } TD.module.Apply()")
    check(lua.eval("R2FSealFrame:IsShown()") is True and lua.eval("R2FSealFrame.count.__text") == "1800",
          "combat timer: a hidden aura elsewhere in the list does not hide ours")
    # Ours is hidden too: count down from the last look, marked with ~.
    lua.execute("TEST.auras = { { name = 'Seal of Command', spellId = 77, expirationTime = 'SECRET', icon = 'x' } } TEST.now = 520 TD.module.Apply()")
    check(lua.eval("R2FSealFrame:IsShown()") is True and lua.eval("R2FSealFrame.count.__text") == "~1780",
          "combat timer: hidden buff: counts down from the last look, marked ~: %r" % lua.eval("R2FSealFrame.count.__text"))
    check(lua.eval("R2FSealFrame.icon.__tex") == "sealIcon", "combat timer: the estimate keeps the seal's icon")
    # Recast in the fight (a new seal): the estimate restarts from the last full duration.
    lua.execute("TEST.now = 600 R2F.Timers.OnCast(77) TD.module.Apply()")
    check(lua.eval("R2FSealFrame.count.__text") == "~30", "combat timer: casting the seal again restarts the estimate")
    lua.execute("R2F.Timers.OnCast(999) TD.module.Apply()")
    check(lua.eval("R2FSealFrame.count.__text") == "~30", "combat timer: another spell changes nothing")
    # The estimate runs out: nothing is shown.
    lua.execute("TEST.now = 2500 TD.module.Apply()")
    check(lua.eval("R2FSealFrame:IsShown()") is False, "combat timer: estimate past its end: hidden")
    # Out of combat again, list readable, buff not on you: cleared (a later hidden look has nothing to count from).
    lua.execute("TEST.now = 600 TEST.auras = {} TD.module.Apply()")
    lua.execute("TEST.auras = { { name = 'Seal of Command', spellId = 77, expirationTime = 'SECRET' } } TD.module.Apply()")
    check(lua.eval("R2FSealFrame:IsShown()") is False, "combat timer: buff gone while readable: no old estimate comes back")
    # The whole aura call fails in the fight: same estimate from the last look.
    lua.execute("TEST.now = 600 TEST.auras = { { name = 'Seal of Command', spellId = 77, expirationTime = 2300, duration = 1800 } } "
                "TD.module.Apply() TEST.now = 610 C_UnitAuras.GetUnitAuras = function() error('restricted') end TD.module.Apply()")
    check(lua.eval("R2FSealFrame.count.__text") == "~1690", "combat timer: the aura call failing: still counts from the last look: %r" % lua.eval("R2FSealFrame.count.__text"))
    # A seal swapped in the fight shows the NEW seal's icon and a fresh 30 seconds, even when the first one was never seen
    # (the aura is hidden): the timer must not stay on the first seal.
    lua.execute("""TEST.now = 700 TEST.auras = { { name = 'SECRET', spellId = 'SECRET', expirationTime = 'SECRET' } }
      C_Spell.GetSpellName = function(id) return ({ [77] = 'Seal of Command', [78] = 'Seal of Righteousness' })[id] end
      C_Spell.GetSpellTexture = function(id) return 'tex' .. id end
      R2F.playerClass = 'PALADIN'
      R2F.Timers.OnCast(77) TD.module.Apply()""")
    check(lua.eval("R2FSealFrame.icon.__tex") == "tex77" and lua.eval("R2FSealFrame.count.__text") == "~30",
          "combat timer: first seal cast in the fight, never seen: icon and 30 seconds")
    lua.execute("TEST.now = 705 R2F.Timers.OnCast(78) TD.module.Apply()")
    check(lua.eval("R2FSealFrame.icon.__tex") == "tex78" and lua.eval("R2FSealFrame.count.__text") == "~30",
          "combat timer: the next seal replaces the first one's icon and time: %r" % lua.eval("R2FSealFrame.icon.__tex"))
    # Nothing ever seen and everything hidden: nothing shown (never a guess).
    lua2, _ = reminder_runtime("ROGUE")
    lua2.execute("""issecretvalue = function(v) return v == 'SECRET' end GetTime = function() return 10 end
      C_UnitAuras = { GetUnitAuras = function() return { { name = 'SECRET', spellId = 'SECRET' } } end }
      for _, d in ipairs(R2F.Timers.TRACK) do if d.key == 'sliceanddice' then SD = d end end
      SD.module.SetLock(true) SD.module.Apply()""")
    check(lua2.eval("R2FSliceanddiceFrame:IsShown()") is False, "combat timer: nothing seen before and all hidden: nothing shown")
    # Slice and Dice cast in the fight with 3 combo points: 6 + 3 x 3 = 15 seconds, its own icon.
    lua2.execute("""C_Spell = { GetSpellName = function(id) if id == 5171 then return 'Slice and Dice' end end,
        GetSpellTexture = function() return 'sndTex' end }
      GetComboPoints = function() return 3 end
      R2F.playerClass = 'ROGUE'
      R2F.Timers.OnSent() R2F.Timers.OnCast(5171) SD.module.Apply()""")
    check(lua2.eval("R2FSliceanddiceFrame:IsShown()") is True and lua2.eval("R2FSliceanddiceFrame.count.__text") == "~15"
          and lua2.eval("R2FSliceanddiceFrame.icon.__tex") == "sndTex",
          "combat timer: Slice and Dice cast in a fight with 3 points: ~15 s and its icon: %r" % lua2.eval("R2FSliceanddiceFrame.count.__text"))
    # The debug tool reports what is readable.
    T2 = lua2.eval("TEST")
    T2.chat = lua2.table()
    lua2.execute("R2F.DEBUG.timers()")
    check("1 hidden by the game" in chat_all(lua2) or "hidden by the game" in chat_all(lua2), "combat timer: /r2f debug timers prints the hidden count")


def test_general():
    """General settings: save this character's game and chat settings on the account, apply them to another character."""
    lua, T = reminder_runtime("PALADIN")
    lua.execute("""
      CVARS = { autoLootDefault = '1', cameraDistanceMaxZoomFactor = '4', nameplateShowClassColor = '1', occludedSilhouettePlayer = '1' }
      GetCVar = function(n) return CVARS[n] end
      SetCVar = function(n, v) CVARS[n] = v end
      TOG = { false, true, true, true, true, true, false }
      GetActionBarToggles = function() return unpack(TOG) end
      SetActionBarToggles = function(...) TOG = { ... } end
      NUM_CHAT_WINDOWS = 10
      WIN = { { 'General', 14, 0, 0, 0, 0.4, true, true, 1 }, { 'Combat Log', 14, 0, 0, 0, 0.4, true, true, 2 },
              { 'Whispers', 12, 0.1, 0.1, 0.1, 0.5, true, false, 0 }, { '' } }
      GetChatWindowInfo = function(i) if WIN[i] then return unpack(WIN[i]) end return '' end
      MSG = { [1] = { 'SAY', 'PARTY', 'GUILD' }, [3] = { 'WHISPER' } }
      GetChatWindowMessages = function(i) return unpack(MSG[i] or {}) end
      GetChatWindowChannels = function(i) if i == 1 then return 'Trade', 2 end end
      ChatTypeInfo = { SAY = { colorNameByClass = true }, YELL = { colorNameByClass = false }, GUILD = { colorNameByClass = true } }
      CALLS = {}
      local function rec(n) return function(...) CALLS[#CALLS + 1] = n return ... end end
      FCF_SetChatWindowFontSize = rec('size') FCF_SetWindowColor = rec('color') FCF_SetWindowAlpha = rec('alpha')
      ChatFrame_RemoveAllMessageGroups = rec('clearGroups') ChatFrame_RemoveAllChannels = rec('clearChannels')
      ChatFrame_AddMessageGroup = function(f, g) CALLS[#CALLS + 1] = 'group:' .. g end
      ChatFrame_AddChannel = function(f, c) CALLS[#CALLS + 1] = 'channel:' .. c end
      FCF_SetLocked = rec('lock')
      ToggleChatColorNamesByClassGroup = function(on, k) CALLS[#CALLS + 1] = 'class:' .. k end
      NEWWIN = {}
      FCF_OpenNewWindow = function(name) NEWWIN[#NEWWIN + 1] = name return { GetID = function() return 4 end } end
      for i = 1, 10 do _G['ChatFrame' .. i] = { GetID = function() return i end } end
    """)
    check(lua.eval("R2F.General.Has()") is False, "general: nothing saved at first")
    lua.execute("TEST.chat = {} R2F.General.Command('')")
    check(any("no general settings saved yet" in c for c in chat_lines(lua)), "general: /r2f general says nothing is saved")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == R2F.L.MENU_GENERAL_APPLY then return true end end return false end)()") is False,
          "general: no Apply entry on the menu before saving")
    lua.execute("""CVARS.enableSwingTimer = '1'
      C_Console = { GetAllCommands = function() return { { command = 'enableSwingTimer', commandType = 0 }, { command = 'swingCmd', commandType = 1 } } end }""")
    lua.execute("TEST.chat = {} R2F.General.Command('swing')")
    check(any("enableSwingTimer = 1" in c for c in chat_lines(lua)), "general: /r2f general swing lists the swing settings")
    lua.execute("R2F.General.Save()")
    check(lua.eval("R2FDB.general.cvars.enableSwingTimer") == "1", "general: the swing timer setting is saved with the rest")
    check(lua.eval("R2F.General.Has()") is True, "general: saved")
    check(lua.eval("R2FDB.general.cvars.autoLootDefault") == "1" and lua.eval("R2FDB.general.cvars.nameplateShowClassColor") == "1",
          "general: game settings kept")
    check(lua.eval("R2FDB.general.cvars.cameraSmoothStyle") is None, "general: a CVar this client does not know is not kept")
    check(lua.eval("#R2FDB.general.chat.windows") == 2 and lua.eval("R2FDB.general.chat.windows[2].name") == "Whispers",
          "general: General and Whispers kept, the Combat Log and empty windows left out")
    check(lua.eval("R2FDB.general.chat.windows[1].groups[3]") == "GUILD" and lua.eval("R2FDB.general.chat.windows[1].channels[1]") == "Trade",
          "general: message types and channels kept")
    check(lua_table_to_list(lua.eval("R2FDB.general.chat.classNames")) == ["GUILD", "SAY"], "general: class-coloured names kept")
    check(lua.eval("R2FDB.general.bars[6]") is True and lua.eval("R2FDB.general.bars[1]") is False, "general: action bars kept")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == R2F.L.MENU_GENERAL_APPLY then return true end end return false end)()") is False,
          "general: the menu never offers Apply (it is on the Setup tab)")
    # Another character: other values, the Whispers window does not exist yet.
    lua.execute("""CVARS.autoLootDefault = '0' CVARS.nameplateShowClassColor = '0' TOG = { false, false, false, false, false, false, false }
      WIN = { { 'General', 14, 0, 0, 0, 0.4, true, false, 1 }, { 'Combat Log', 14, 0, 0, 0, 0.4, true, true, 2 } } CALLS = {}
      CONFIRMS = {} R2F.UI.Confirm = function(t, a, b, fn) table.insert(CONFIRMS, { text = t, fn = fn }) end
      R2F.General.Apply()""")
    check(lua.eval("#CONFIRMS") == 1 and "2 chat windows" in lua.eval("CONFIRMS[1].text"), "general: Apply lists what it will do and asks first")
    check(lua.eval("CVARS.autoLootDefault") == "0", "general: nothing changed before the yes")
    lua.execute("CONFIRMS[1].fn()")
    check(lua.eval("CVARS.autoLootDefault") == "1" and lua.eval("CVARS.nameplateShowClassColor") == "1", "general: game settings applied")
    check(lua.eval("TOG[2]") is True and lua.eval("TOG[6]") is True and lua.eval("TOG[1]") is False, "general: action bars applied")
    check(lua_table_to_list(lua.eval("NEWWIN")) == ["Whispers"], "general: the missing window is made, the existing one reused")
    calls = lua_table_to_list(lua.eval("CALLS"))
    check("group:SAY" in calls and "group:GUILD" in calls and "group:WHISPER" in calls and "channel:Trade" in calls,
          "general: message types and channels set: %s" % calls)
    check("class:SAY" in calls and "class:GUILD" in calls and "class:YELL" not in calls, "general: class colours on names applied")
    # Not in combat only.
    lua.execute("CVARS.autoLootDefault = '0' R2F.inCombat = true R2F.General.Execute() R2F.inCombat = false")
    check(lua.eval("CVARS.autoLootDefault") == "0", "general: nothing is written in combat")
    lua.execute("R2F.General.Command('clear')")
    check(lua.eval("R2F.General.Has()") is False, "general: clear forgets them")


def test_setup():
    """Setup Hunter: bars 2-6, auto loot, the Edit Mode layout, our macros on their buttons; skips filled buttons; undo."""
    lua, T = reminder_runtime("HUNTER")
    lua.execute("R2F.MacroData = NS.MacroDataReal R2F.Bundle.Run()")           # the macros that ship with the addon
    lua.execute("""
      TOG = { false, false, false, false, false, false, false }
      GetActionBarToggles = function() return unpack(TOG) end
      SetActionBarToggles = function(...) TOG = { ... } end
      ACTIONS = {}
      GetActionInfo = function(s) local a = ACTIONS[s] if a then return a.kind, 1 end end
      GetActionText = function(s) return ACTIONS[s] and ACTIONS[s].text end
      GetCursorInfo = function() if TEST.cursor then return 'macro', 1 end end
      ClearCursor = function() TEST.cursor = nil end
      PlaceAction = function(s) if TEST.cursor then ACTIONS[s] = { kind = 'macro', text = TEST.cursor } TEST.cursor = nil end end
      PickupAction = function(s) if ACTIONS[s] then TEST.cursor = ACTIONS[s].text ACTIONS[s] = nil end end
      BINDS = { ACTIONBUTTON3 = '2', MULTIACTIONBAR1BUTTON6 = 'E', MULTIACTIONBAR1BUTTON5 = 'Q' }
      GetBindingKey = function(cmd) return BINDS[cmd] end
      LAYOUTS = { { layoutName = 'Modern' }, { layoutName = 'Classic' }, { layoutName = 'Hunter' } }
      EditModeManagerFrame = { layoutInfo = { layouts = LAYOUTS, activeLayout = 1 } }
      SETLAYOUT = nil
      C_EditMode = { SetActiveLayout = function(i) SETLAYOUT = i EditModeManagerFrame.layoutInfo.activeLayout = i end }
      CVARS = { autoLootDefault = '0', raidFramesDisplayClassColor = '0', raidFramesDisplayPowerBars = '0', raidOptionDisplayPets = '0' }
      GetCVar = function(n) return CVARS[n] end
      SetCVar = function(n, v) CVARS[n] = v end
      function RUNTIMERS() local n = 0 while #TEST.timers > 0 and n < 400 do local l = TEST.timers TEST.timers = {} for _, f in ipairs(l) do f() end n = n + 1 end end
    """)
    check(lua.eval("R2F.Setup.Slot(1, 3)") == 3 and lua.eval("R2F.Setup.Slot(2, 6)") == 66 and lua.eval("R2F.Setup.Slot(5, 2)") == 38
          and lua.eval("R2F.Setup.Slot(3, 1)") == 49 and lua.eval("R2F.Setup.Slot(4, 1)") == 25 and lua.eval("R2F.Setup.Slot(6, 1)") == 145,
          "setup: bar and button to action slot (bar 2 = 61-72, bar 5 = 37-48, bar 6 = 145-156)")
    for k in ("Raptor+Clip", "AutoShot", "Serpent", "PetAtkMOTT", "PetFollow", "AspMonkey", "AspHawk"):
        check(lua.eval("R2F.Library.Get('HUNTER/%s') ~= nil" % k) is True, "setup: the library has the macro HUNTER/%s" % k)
    lua.execute("""CVARS.enableSwingTimer = '0' CVARS.swingOther = '5'
      C_Console = { GetAllCommands = function() return { { command = 'enableSwingTimer', commandType = 0 },
        { command = 'swingOther', commandType = 0 }, { command = 'swingCommand', commandType = 1 } } end }""")
    lua.execute("R2F.Setup.Execute(R2F.Setup.LIST.hunter) RUNTIMERS()")
    check(lua.eval("CVARS.enableSwingTimer") == "1" and lua.eval("CVARS.swingOther") == "5",
          "setup: the swing timer switch is turned on, a swing setting that is not 0/1 is left alone")
    check(all(lua.eval("TOG[%d]" % i) is True for i in (1, 2, 3, 4, 5)) and lua.eval("TOG[6]") is False,
          "setup: Action Bars 2 to 6 are on, 7 and 8 untouched")
    check(lua.eval("CVARS.autoLootDefault") == "1", "setup: auto loot is on")
    check(all(lua.eval("CVARS.%s" % c) == "1" for c in ("raidFramesDisplayClassColor", "raidFramesDisplayPowerBars", "raidOptionDisplayPets")),
          "setup: raid frames show class colours, power bars and pets")
    check(lua.eval("SETLAYOUT") == 3, "setup: the Edit Mode layout 'Hunter' (third in the game's list after Modern and Classic) is made active")
    want = {3: "Raptor+Clip", 66: "AutoShot", 65: "Serpent", 63: "PetAtkMOTT", 69: "PetFollow", 38: "AspMonkey", 39: "AspHawk"}
    for slot, name in want.items():
        check(lua.eval("ACTIONS[%d] ~= nil and ACTIONS[%d].text" % (slot, slot)) == name, "setup: slot %d holds the macro %s" % (slot, name))
    check("placed (macros" in chat_all(lua), "setup: the chat says how many buttons were filled")
    check("should be on the key" not in chat_all(lua), "setup: no key warning when the keys are as listed")
    # Undo puts everything back.
    lua.execute("R2F.Setup.Undo()")
    check(lua.eval("CVARS.enableSwingTimer") == "0", "setup: undo turns the swing timer back off")
    check(all(lua.eval("TOG[%d]" % i) is False for i in range(1, 8)) and lua.eval("CVARS.autoLootDefault") == "0" and lua.eval("CVARS.raidOptionDisplayPets") == "0"
          and lua.eval("SETLAYOUT") == 1 and lua.eval("next(ACTIONS)") is None, "setup: undo restores the bars, auto loot, layout and empties the buttons it filled")
    # A button that holds something is left alone; a wrong key is reported; a missing layout is reported.
    lua.execute("""ACTIONS[3] = { kind = 'item', text = 'Mine' } BINDS.MULTIACTIONBAR1BUTTON6 = 'F' LAYOUTS[3].layoutName = 'Other' TEST.chat = {}
      R2F.Setup.LIST.hunter.clearAll = false R2F.Setup.Execute(R2F.Setup.LIST.hunter) RUNTIMERS() R2F.Setup.LIST.hunter.clearAll = true""")
    check(lua.eval("ACTIONS[3].text") == "Mine" and "not empty" in chat_all(lua), "setup: a filled button is left alone and reported")
    # A starting spell on a target button is lifted off and put back by Undo.
    lua.execute("""R2F.Setup.Undo() ACTIONS = { [3] = { kind = 'spell', text = 'Start' } } R2F.Setup.Execute(R2F.Setup.LIST.hunter) RUNTIMERS()""")
    check(lua.eval("ACTIONS[3] ~= nil and ACTIONS[3].text") == "Raptor+Clip", "setup: a spell on a target button is cleared and the macro goes there")
    # Clear-all: every button is emptied first, even one holding a non-spell.
    lua.execute("""R2F.Setup.Undo() ACTIONS = { [3] = { kind = 'item', text = 'Mine' }, [150] = { kind = 'item', text = 'Far' } } R2F.Setup.Execute(R2F.Setup.LIST.hunter) RUNTIMERS()""")
    check(lua.eval("ACTIONS[3].text") == "Raptor+Clip" and lua.eval("ACTIONS[150]") is None, "setup: every button is emptied first, then the macros go on")
    lua.execute("""R2F.Setup.Undo() RELOADED = false CONFIRMS = {} R2F.UI.Confirm = function(t, a, b, fn) table.insert(CONFIRMS, {text=t, fn=fn}) end
      ReloadUI = function() RELOADED = true end CHATOPENED = nil ChatFrame_OpenChat = function(t) CHATOPENED = t end R2F.Setup.Execute(R2F.Setup.LIST.hunter) RUNTIMERS()""")
    check(lua.eval("#CONFIRMS") == 1 and lua.eval("RELOADED") is False, "setup: when done it offers a reload and does not reload by itself")
    lua.execute("CONFIRMS[1].fn()")
    check(lua.eval("CHATOPENED") == "/reload" and lua.eval("RELOADED") is False,
          "setup: the reload button puts /reload in the chat line (Enter runs it with the game's own code)")
    lua.execute("R2F.Setup.Undo()")
    check("should be on the key E" in chat_all(lua), "setup: a key that differs is reported, not changed")
    check("no Edit Mode layout called" in chat_all(lua), "setup: a missing layout is reported")
    # Setup Druid, and the spell / item / General macro rows both setups share.
    lua.execute("""
      TEST.chat = {} R2F.playerClass = 'DRUID' ACTIONS = {} TEST.cursor = nil
      R2F.Ranks.Book = function() return { ['walk on air'] = { ids = { 1001 } }, ['read ley line'] = { ids = { 1002 } },
                                           ['teleport: moonglade'] = { ids = { 1003 } } } end
      GetActionInfo = function(s) local a = ACTIONS[s] if a then return a.kind, a.id or 1 end end
      GetCursorInfo = function() if TEST.cursor then return 'macro', 1 end return TEST.ckind, TEST.cid end
      ClearCursor = function() TEST.cursor = nil TEST.ckind = nil TEST.cid = nil TEST.ctext = nil end
      PlaceAction = function(s)
        if TEST.cursor then ACTIONS[s] = { kind = 'macro', text = TEST.cursor } TEST.cursor = nil
        elseif TEST.ckind then ACTIONS[s] = { kind = TEST.ckind, id = TEST.cid, text = TEST.ctext } ClearCursor() end
      end
      PickupAction = function(s) local a = ACTIONS[s] if a then TEST.ckind, TEST.cid, TEST.ctext = a.kind, a.id, a.text ACTIONS[s] = nil end end
      PickupSpell = function(id) TEST.ckind = 'spell' TEST.cid = id end
      PickupItem = function(id) TEST.ckind = 'item' TEST.cid = id end
      GetItemCount = function(id) return id == 6948 and 1 or 0 end
      TEST.addMacro('Sit', '/sit') TEST.addMacro('Mark1', '/m1') TEST.addMacro('Mark2', '/m2') TEST.addMacro('atk', '/startattack')
      KEYS = { Q = 'MULTIACTIONBAR1BUTTON5', F = 'MULTIACTIONBAR1BUTTON2' } SAVEDSET = nil
      GetBindingAction = function(k) return KEYS[k] or '' end
      SetBinding = function(k, c) KEYS[k] = c return true end
      SaveBindings = function(w) SAVEDSET = w end
      GetCurrentBindingSet = function() return 1 end
      TEST.classToken = 'DRUID'
    """)
    for k in ("HTouch", "Regrowth", "Rejuv", "Moonfire", "Wrath", "CatBear", "MotW", "Thorns"):
        check(lua.eval("R2F.Library.Get('DRUID/%s') ~= nil" % k) is True, "setup druid: the library has the macro DRUID/%s" % k)
    check(lua.eval("R2F.Setup.LIST.druid.layout") == "Warrior/Druid" and lua.eval("#R2F.Setup.LIST.druid.bars") == 5,
          "setup druid: the Warrior/Druid layout and Action Bars 2 to 6")
    lua.execute("R2F.Setup.Execute(R2F.Setup.LIST.druid) RUNTIMERS()")
    macros = {8: "HTouch", 9: "Regrowth", 10: "Rejuv", 11: "Moonfire", 12: "Wrath", 29: "CatBear", 40: "MotW", 39: "Thorns",
              145: "Sit", 146: "Mark1", 147: "Mark2"}
    for slot, name in macros.items():
        check(lua.eval("ACTIONS[%d] ~= nil and ACTIONS[%d].kind == 'macro' and ACTIONS[%d].text" % (slot, slot, slot)) == name,
              "setup druid: slot %d holds the macro %s" % (slot, name))
    spells = {67: 1001, 70: 1002, 52: 1003}
    for slot, sid in spells.items():
        check(lua.eval("ACTIONS[%d] ~= nil and ACTIONS[%d].kind == 'spell' and ACTIONS[%d].id" % (slot, slot, slot)) == sid,
              "setup druid: slot %d holds the spell %d" % (slot, sid))
    check(lua.eval("ACTIONS[156] ~= nil and ACTIONS[156].kind == 'item' and ACTIONS[156].id") == 6948,
          "setup druid: the Hearthstone is on bar 6 button 12")
    check(lua.eval("ACTIONS[2] ~= nil and ACTIONS[2].text") == "atk", "setup druid: the General macro atk is on the main bar button 2")
    check(lua.eval("KEYS.Q") == "ACTIONBUTTON11" and lua.eval("KEYS.F") == "ACTIONBUTTON8" and lua.eval("KEYS['1']") == "ACTIONBUTTON2"
          and lua.eval("KEYS['6']") is None and lua.eval("SAVEDSET") == 2,
          "setup druid: the Druid key bindings are set and saved for this character (set 2), NONE unbinds")
    lua.execute("R2F.Setup.Undo()")
    check(lua.eval("next(ACTIONS)") is None, "setup druid: undo empties the macros, spells and the item it placed")
    check(lua.eval("KEYS.Q") == "MULTIACTIONBAR1BUTTON5" and lua.eval("SAVEDSET") == 1,
          "setup druid: undo puts the old key bindings back and returns to the account's set")
    # The hunter gets the same racials, Hearthstone and General macros.
    lua.execute("TEST.chat = {} TEST.classToken = 'HUNTER' R2F.playerClass = 'HUNTER' R2F.Setup.Execute(R2F.Setup.LIST.hunter) RUNTIMERS()")
    check(lua.eval("ACTIONS[67] ~= nil and ACTIONS[67].id") == 1001 and lua.eval("ACTIONS[70] ~= nil and ACTIONS[70].id") == 1002
          and lua.eval("ACTIONS[156] ~= nil and ACTIONS[156].id") == 6948 and lua.eval("ACTIONS[146] ~= nil and ACTIONS[146].text") == "Mark1",
          "setup hunter: Walk on Air, Read Ley Line, the Hearthstone and Mark1 are on the same buttons")
    lua.execute("R2F.Setup.Undo() R2F.playerClass = 'HUNTER'")
    # Combat and class guards.
    lua.execute("TEST.chat = {} R2F.inCombat = true R2F.Setup.Run('hunter') R2F.inCombat = false")
    check("not in combat" in chat_all(lua), "setup: nothing runs in combat")
    lua.execute("TEST.chat = {} R2F.playerClass = 'MAGE' R2F.Setup.Run('hunter')")
    check("hunter; log in" in chat_all(lua), "setup: another class is told to log in on a hunter")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == 'Setup Hunter' then return true end end return false end)()") is False,
          "setup: no menu entry for a Mage")
    lua.execute("R2F.playerClass = 'HUNTER' LAYOUTS[3].layoutName = 'Other'")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == 'Setup Hunter' then return true end end return false end)()") is False,
          "setup: a Hunter without the Edit Mode layout 'Hunter' is not offered the setup (it is for the owner's characters)")
    lua.execute("TEST.chat = {} R2F.Setup.Run('hunter')")
    check("no Edit Mode layout called" in chat_all(lua), "setup: the command says the layout is missing, before asking anything")
    # /r2f setup show: the layout cannot be copied from the beta by file (the game keeps layouts on the server), so the owner can
    # switch the setup on without it; it stays off for everyone else and can be switched off again.
    menu_has = "(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == 'Setup Hunter' then return true end end return false end)()"
    lua.execute("TEST.chat = {} R2F.Setup.ToggleShow()")
    check(lua.eval("R2FDB.setupShow") is True and "now offered without the Edit Mode layout" in chat_all(lua), "setup show: switched on and said so")
    check(lua.eval(menu_has) is True, "setup show: the menu offers 'Setup Hunter' although the layout is missing")
    lua.execute("TEST.chat = {} R2F.Setup.Run('hunter')")
    check("no Edit Mode layout called" not in chat_all(lua), "setup show: the command goes on to the confirmation without the layout")
    lua.execute("TEST.chat = {} R2F.Setup.ToggleShow()")
    check(lua.eval("R2FDB.setupShow") is None and lua.eval(menu_has) is False and "only to characters that have" in chat_all(lua),
          "setup show: switched off again, the menu entry goes away")
    lua.execute("LAYOUTS[3].layoutName = 'Hunter'")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == 'Setup Hunter' then return true end end return false end)()") is True,
          "setup: the minimap menu offers 'Setup Hunter' to a Hunter")

    # ---- Per character (0.86.0): the undo data and the "done" flag live in R2FCharDB, never in the account's R2FDB ----------------
    lua.execute("R2FDB.setupUndo = { toggles = { true } } R2F.Library.Init()")
    check(lua.eval("R2FDB.setupUndo") is None, "setup: an old account-wide undo record is dropped silently (it cannot be attributed)")
    check(lua.eval("R2F.Setup.IsDone()") is False and lua.eval("R2F.Setup.CanUndo()") is False,
          "setup: a fresh character has not run the setup and has nothing to undo")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == 'Setup Hunter' then return true end end return false end)()") is True,
          "setup: the menu offers 'Setup Hunter' before it has run")
    lua.execute("TEST.chat = {} R2F.Setup.Execute(R2F.Setup.LIST.hunter) RUNTIMERS()")
    check(lua.eval("R2FCharDB.setupDone") is True and lua.eval("type(R2FCharDB.setupUndo)") == "table",
          "setup: a run stores its undo data and the done flag per character")
    check(lua.eval("R2FDB.setupUndo") is None, "setup: nothing about the undo is written to the account's R2FDB")
    check(lua.eval("R2F.Setup.IsDone()") is True and lua.eval("R2F.Setup.CanUndo()") is True, "setup: IsDone and CanUndo follow")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == 'Setup Hunter' then return true end end return false end)()") is False,
          "setup: the menu entry is gone once the setup has run")
    # Another character on the same account: its own CharDB, so no done flag and nothing to undo.
    lua.execute("SAVEDCHAR = R2FCharDB R2FCharDB = nil R2F.Library.Init()")
    check(lua.eval("R2F.Setup.IsDone()") is False and lua.eval("R2F.Setup.CanUndo()") is False,
          "setup: a second character on the account cannot undo the first one's setup")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == 'Setup Hunter' then return true end end return false end)()") is True,
          "setup: the menu offers it again on the second character")
    lua.execute("TEST.chat = {} R2F.Setup.Undo()")
    check("nothing to undo" in chat_all(lua), "setup: Undo on the second character finds nothing")
    lua.execute("R2FCharDB = SAVEDCHAR R2F.Library.Init()")
    check(lua.eval("R2F.Setup.IsDone()") is True, "setup: back on the first character the flag is still set")
    lua.execute("TEST.chat = {} R2F.Setup.Undo()")
    check(lua.eval("R2F.Setup.IsDone()") is False and lua.eval("R2F.Setup.CanUndo()") is False,
          "setup: Undo clears the undo data and the done flag")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == 'Setup Hunter' then return true end end return false end)()") is True,
          "setup: after Undo the menu entry comes back")
    # No setup for other classes: no entry, whatever the flag says.
    lua.execute("R2F.playerClass = 'MAGE'")
    check(lua.eval("(function() for _, it in ipairs(R2F.Minimap.MenuItems()) do if it.text == 'Setup Hunter' then return true end end return false end)()") is False,
          "setup: no menu entry for a class without a setup")
    # Dividers: never a leading, trailing or doubled one, with and without the optional entries.
    def divider_ok():
        kinds = lua_table_to_list(lua.eval("(function() local t = {} for i, it in ipairs(R2F.Minimap.MenuItems()) do t[i] = it.kind end return t end)()"))
        return kinds[0] == "title" and kinds[-1] != "divider" and all(not (a == b == "divider") for a, b in zip(kinds, kinds[1:]))
    check(divider_ok(), "menu: no leading, trailing or doubled divider for a Mage with no meters")
    lua.execute("""TEST.dm = '0' OLDGET2, OLDSET2 = GetCVar, SetCVar
      GetCVar = function(n) if n == 'damageMeterEnabled' then return TEST.dm end return OLDGET2 and OLDGET2(n) end""")
    check(divider_ok(), "menu: dividers stay clean with the damage meter present")
    lua.execute("GetCVar, SetCVar = OLDGET2, OLDSET2 R2F.playerClass = 'HUNTER'")

    # ---- The class setup block on the settings page ----------------------------------------------------------------------------------------------------------
    LL = lambda k: lua.eval("R2F.L." + k)
    lua.execute("R2F.SetupTab.BuildInto(CreateFrame('Frame', nil, UIParent), 0, 0, 300) UI_ = R2F.SetupTab.Controls()")
    lua.execute("R2F.SetupTab.Refresh()")
    check(lua.eval("UI_.setupBtn.__text") == "Setup Hunter" and lua.eval("UI_.setupBtn.__enabled") is not False,
          "setup tab: the Setup Hunter button is there and enabled")
    check(lua.eval("UI_.undoBtn.__enabled") is False, "setup tab: Undo is greyed out with nothing to undo")
    check(lua.eval("UI_.status.__text") == LL("SETUP_TAB_NOT_RUN"), "setup tab: status says not run yet")
    check(lua.eval("UI_.applyBtn.__enabled") is False and lua.eval("UI_.saveBtn.__enabled") is not False,
          "setup tab: Save is enabled, Apply is greyed out until something is saved")
    lua.execute("TEST.chat = {} R2F.Setup.Execute(R2F.Setup.LIST.hunter) RUNTIMERS()")
    check(lua.eval("UI_.undoBtn.__enabled") is not False and lua.eval("UI_.status.__text") == LL("SETUP_TAB_DONE"),
          "setup tab: after a run Undo is enabled and the status says done")
    lua.execute("R2F.General.Save()")
    check(lua.eval("UI_.applyBtn.__enabled") is not False and lua.eval("UI_.generalStatus.__text") == LL("SETUP_TAB_GENERAL_SAVED"),
          "setup tab: after Save, Apply is enabled")
    lua.execute("R2F.inCombat = true R2F.SetupTab.Refresh()")
    check(all(lua.eval("UI_.%s.__enabled" % b) is False for b in ("setupBtn", "undoBtn", "saveBtn", "applyBtn")),
          "setup tab: every button is greyed out in combat")
    lua.execute("R2F.inCombat = false R2F.SetupTab.Refresh()")
    lua.execute("TEST.chat = {} UI_.undoBtn:Click()")
    check(lua.eval("R2F.Setup.IsDone()") is False and lua.eval("UI_.undoBtn.__enabled") is False,
          "setup tab: the Undo button undoes and greys itself out")
    lua.execute("R2F.playerClass = 'MAGE' R2F.SetupTab.Refresh()")
    check(lua.eval("UI_.setupBtn:IsShown() or UI_.undoBtn:IsShown() or UI_.head2:IsShown() or UI_.status:IsShown()") is False
          and lua.eval("UI_.saveBtn:IsShown()") is True, "setup block: hidden for a class without a setup, Alts stay")
    lua.execute("R2F.playerClass = 'HUNTER'")


def test_action_bars():
    """Tweaks > Action bars: a red veil out of range or without resources, cooldown numbers; our own child frames only."""
    lua, T = reminder_runtime("HUNTER")
    lua.execute("""
      BTN = CreateFrame('Button', 'ActionButton1', UIParent)
      BTN:SetSize(36, 36)
      BTN.action = 1
      BTN.icon = BTN:CreateTexture(nil, 'ARTWORK')
      BTN2 = CreateFrame('Button', 'MultiBarBottomLeftButton1', UIParent)
      BTN2:SetSize(36, 36)
      BTN2.action = 61
      HAS = { [1] = true, [61] = true }
      HasAction = function(s) return HAS[s] end
      RANGE = {} NORES = {} CD = {}
      IsActionInRange = function(s) return RANGE[s] end
      IsUsableAction = function(s) return true, NORES[s] end
      GetActionCooldown = function(s) local c = CD[s] if c then return c[1], c[2], 1 end return 0, 0, 1 end
      GetTime = function() return 100 end
    """)
    OV = "R2F.ActionBars.Overlay(BTN)"
    check(lua.eval("R2F.Gameplay.SetOn('barrange', true)") is True, "bars: the range box can be ticked")
    check(lua.eval("%s ~= nil" % OV) is True and lua.eval("%s.tint:IsShown()" % OV) is False, "bars: our own frame is made, the veil hidden while in range / no range")
    lua.execute("RANGE[1] = false R2F.ActionBars.Refresh()")
    check(lua.eval("%s.tint:IsShown()" % OV) is True, "bars: out of range shows the red veil")
    lua.execute("RANGE[1] = true R2F.ActionBars.Refresh()")
    check(lua.eval("%s.tint:IsShown()" % OV) is False, "bars: back in range hides it")
    lua.execute("NORES[1] = true R2F.ActionBars.Refresh()")
    check(lua.eval("%s.tint:IsShown()" % OV) is False, "bars: no resource veil while that box is off")
    lua.execute("R2F.Gameplay.SetOn('barresource', true) R2F.ActionBars.Refresh()")
    check(lua.eval("%s.tint:IsShown()" % OV) is True, "bars: not enough mana / rage / energy shows the red veil")
    lua.execute("NORES[1] = nil RANGE[61] = false R2F.ActionBars.Refresh()")
    check(lua.eval("R2F.ActionBars.Overlay(BTN2).tint:IsShown()") is True and lua.eval("%s.tint:IsShown()" % OV) is False,
          "bars: every bar's buttons are handled on their own")
    lua.execute("HAS[61] = nil R2F.ActionBars.Refresh()")
    check(lua.eval("R2F.ActionBars.Overlay(BTN2).tint:IsShown()") is False, "bars: an empty button shows nothing")
    # cooldown numbers
    lua.execute("CD[1] = { 95, 30 } R2F.ActionBars.Refresh()")
    check(lua.eval("%s.text:IsShown()" % OV) is False, "bars: no number while that box is off")
    lua.execute("R2F.Gameplay.SetOn('barcd', true) R2F.ActionBars.Refresh()")
    check(lua.eval("%s.text:IsShown()" % OV) is True and lua.eval("%s.text.__text" % OV) == "25", "bars: 25 seconds left shows 25")
    lua.execute("CD[1] = { 98, 8 } R2F.ActionBars.Refresh()")
    check(lua.eval("%s.text.__text" % OV) == "6.0", "bars: under ten seconds shows a decimal")
    lua.execute("CD[1] = { 90, 1.5 } R2F.ActionBars.Refresh()")
    check(lua.eval("%s.text:IsShown()" % OV) is False, "bars: the global cooldown gets no number")
    lua.execute("CD[1] = { 50, 350 } R2F.ActionBars.Refresh()")
    check(lua.eval("%s.text.__text" % OV) == "5m", "bars: minutes show as 5m")
    check(lua.eval("R2F.ActionBars.Format(7200)") == "2h" and lua.eval("R2F.ActionBars.Format(59)") == "59", "bars: hours and seconds format")
    lua.execute("R2F.Gameplay.SetOn('barcd', false) R2F.Gameplay.SetOn('barrange', false) R2F.Gameplay.SetOn('barresource', false)")
    check(lua.eval("%s.text:IsShown()" % OV) is False and lua.eval("%s.tint:IsShown()" % OV) is False, "bars: everything hides when the boxes are off")
    # no game table is written to: the button keeps only the fields the game gave it
    check(lua.eval("BTN.R2Foverlay") is None, "bars: nothing of ours is written onto the game's button")
    # A client with the game's own cooldown numbers setting: the box turns it on (works in combat) and our own numbers stay out.
    lua.execute("""
      CV = { countdownForCooldowns = '0' }
      GetCVar = function(n) return CV[n] end
      SetCVar = function(n, v) CV[n] = v end
      CD[1] = { 95, 30 } RANGE[1] = nil HAS[1] = true
    """)
    lua.execute("R2F.Gameplay.SetOn('barcd', true) R2F.ActionBars.Refresh()")
    check(lua.eval("CV.countdownForCooldowns") == "1", "bars: the box turns the game's own cooldown numbers on")
    check(lua.eval("%s.text:IsShown()" % OV) is False, "bars: our own numbers stay out then, so nothing shows twice")
    lua.execute("R2F.Gameplay.SetOn('barcd', false)")
    check(lua.eval("CV.countdownForCooldowns") == "0", "bars: unticking puts the game's setting back as it was")
    lua.execute("TEST.chat = {} R2F.ActionBars.Debug()")
    check("buttons found" in chat_all(lua), "bars: /r2f debug bars reports")


def test_combat_banner():
    """Combat banner (Class icons page): off until ticked; then "Entering Combat" / "Leaving Combat" appear in our own text
    for a moment and go away by themselves; the position can be unlocked and dragged, the size is a slider."""
    lua, T = reminder_runtime("MAGE")
    banner = "R2F.CombatBanner.Frame()"
    T.fire("PLAYER_REGEN_DISABLED")
    check(lua.eval("%s:IsShown()" % banner) is False, "combat banner: off by default, nothing shows")
    lua.execute("R2F.CombatBanner.SetShown(true)")
    check(lua.eval("%s:IsShown()" % banner) is False, "combat banner: on and locked: nothing until combat")
    T.fire("PLAYER_REGEN_DISABLED")
    check(lua.eval("%s:IsShown()" % banner) is True and lua.eval("%s.text.__text" % banner) == "Entering Combat",
          "combat banner: Entering Combat shows")
    check(lua.eval("%s.icon:IsShown()" % banner) is False and lua.eval("%s.border:IsShown()" % banner) is False,
          "combat banner: locked, it is text only (no icon, no frame)")
    T.fire("PLAYER_REGEN_ENABLED")
    check(lua.eval("%s.text.__text" % banner) == "Leaving Combat", "combat banner: Leaving Combat replaces it")
    T.runTimers()
    check(lua.eval("%s:IsShown()" % banner) is False, "combat banner: it goes away after a moment")
    # Unlocked: a marker to drag, always there; the text still flashes on events.
    lua.execute("R2F.CombatBanner.SetLock(false)")
    check(lua.eval("%s:IsShown()" % banner) is True and lua.eval("%s.icon:IsShown()" % banner) is True
          and lua.eval("%s.count.__text" % banner) == "Banner", "combat banner: unlocked: a marker to move it")
    lua.execute("R2F.CombatBanner.Db().x = 40 R2F.CombatBanner.Db().y = 100 R2F.CombatBanner.Apply()")
    check(lua.eval("R2F.Library.db.banner.x") == 40, "combat banner: its position is stored")
    # Size.
    lua.execute("R2F.CombatBanner.SetScale(2)")
    check(lua.eval("%s.__scale" % banner) == 2 and lua.eval("R2F.Library.db.banner.scale") == 2, "combat banner: the size slider scales it")
    lua.execute("R2F.CombatBanner.SetLock(true)")
    check(lua.eval("%s:IsShown()" % banner) is False, "combat banner: locked again: hidden until combat")
    lua.execute("R2F.CombatBanner.SetShown(false)")
    T.fire("PLAYER_REGEN_DISABLED")
    check(lua.eval("%s:IsShown()" % banner) is False, "combat banner: switched off")
    names = lua.eval("(function() local t = {} for _, d in ipairs(R2F.Reminders.ForPlayer()) do t[#t + 1] = d.key end return table.concat(t, ',') end)()")
    check("combatbanner" in names.split(","), "combat banner: it has its section on the Class icons page: %s" % names)
    # The 0.66.4 switch (Gameplay combatbanner) moves over.
    lua2, _ = reminder_runtime("MAGE", preset="{ gameplay = { combatbanner = true } }")
    check(lua2.eval("R2F.Library.db.banner.shown") is True and lua2.eval("R2F.Library.db.gameplay.combatbanner") is None,
          "combat banner: the earlier Alerts-page switch carries over")


def test_item_api_modern():
    """Forever has no global GetItemInfo / GetItemInfoInstant (Blizzard's own UI only calls C_Item.*). Everything
    that needs an item's required level, slot or class must work through C_Item alone."""
    lua = new_runtime(True)
    lua.execute("TEST.reset()")
    lua.execute("""
      GetItemInfo = nil
      GetItemInfoInstant = nil
      C_Item = C_Item or {}
      C_Item.GetItemInfo = function(id)
        if id == 252512 then return 'Biz Blade', 'link', 3, 30, 40, 'Weapon', 'Swords', 1, 'INVTYPE_WEAPON' end
        if id == 6720 then return 'Old Helm', 'link', 2, 20, 10, 'Armor', 'Cloth', 1, 'INVTYPE_HEAD' end
      end
      C_Item.GetItemInfoInstant = function(id)
        if id == 777 then return 777, 'Armor', 'Plate', 'INVTYPE_CHEST', 12345, 4, 4 end
        if id == 778 then return 778, 'Armor', 'Cloth', 'INVTYPE_CHEST', 12346, 4, 1 end
      end
    """)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    check(lua.eval("R2F.Item.Available()") is True, "item api: available through C_Item alone")
    check(lua.eval("(select(5, R2F.Item.Info(252512)))") == 40, "item api: the required level comes from C_Item.GetItemInfo")
    check(lua.eval("(select(4, R2F.Item.Instant(777)))") == "INVTYPE_CHEST", "item api: the equip slot comes from C_Item.GetItemInfoInstant")


def test_training():
    """What to train next: read from the class trainer window, Home lines, level-up reminder."""
    lua = new_runtime(True)
    lua.execute("TEST.reset()")
    lua.execute("""
      TEST.level = 20
      TEST.trainer = {
        { 'Class Skills', '', 'header', 0, 0 },
        { 'Arcane Shot', 'Rank 3', 'available', 20, 1200 },
        { 'Serpent Sting', 'Rank 3', 'available', 18, 900 },
        { 'Aspect of the Cheetah', '', 'unavailable', 22, 2000 },
        { 'Multi-Shot', 'Rank 2', 'unavailable', 22, 2200 },
        { 'Raptor Strike', 'Rank 4', 'unavailable', 24, 3000 },
        { 'Track Beasts', '', 'used', 4, 100 },
      }
      GetNumTrainerServices = function() return #TEST.trainer end
      GetTrainerServiceInfo = function(i) local t = TEST.trainer[i] return t[1], t[2], t[3] end
      GetTrainerServiceLevelReq = function(i) return TEST.trainer[i][4] end
      GetTrainerServiceCost = function(i) return TEST.trainer[i][5] end
      TEST.profTrainer = false
      IsTradeskillTrainer = function() return TEST.profTrainer end
    """)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("R2F.TrainingData = nil")   # these tests are about what the trainer window showed
    a, b = lua.eval("R2F.Training.Lines()")
    check(a.startswith("Open your class trainer once") and b is None, "train: before a trainer visit Home says to open it: %r" % a)
    lua.execute("TEST.profTrainer = true")
    T.fire("TRAINER_SHOW")
    check(lua.eval("#R2FCharDB.training.spells") == 0, "train: a profession trainer is not read")
    lua.execute("TEST.profTrainer = false")
    T.fire("TRAINER_SHOW")
    check(lua.eval("#R2FCharDB.training.spells") == 6, "train: the class trainer's spells are saved, headers skipped")
    a, b = lua.eval("R2F.Training.Lines()")
    check(a == "Train now: 2 spells, 21s (Serpent Sting (Rank 3), Arcane Shot (Rank 3))",
          "train: 'Train now' with count, total cost and names, by level: %r" % a)
    check(b == "Next: level 22: Aspect of the Cheetah, Multi-Shot (Rank 2)", "train: 'Next' = the next level with spells: %r" % b)
    # Re-read with "Unavailable" hidden and Serpent Sting learned (gone from the list): later spells are kept,
    # the learned one goes.
    lua.execute("TEST.saved = TEST.trainer TEST.trainer = { TEST.saved[2] }")
    T.fire("TRAINER_UPDATE")
    names = sorted(lua.eval("R2FCharDB.training.spells[%d].n" % i) for i in range(1, lua.eval("#R2FCharDB.training.spells") + 1))
    check(names == ["Arcane Shot", "Aspect of the Cheetah", "Multi-Shot", "Raptor Strike"],
          "train: a filtered re-read keeps hidden later spells, drops a learned one: %s" % names)
    lua.execute("TEST.trainer = TEST.saved")
    T.fire("TRAINER_SHOW")
    lua.execute("R2F.Training.MarkLearned('Arcane Shot', 'Rank 3')")
    a, _ = lua.eval("R2F.Training.Lines()")
    check(a == "Train now: 1 spell, 9s (Serpent Sting (Rank 3))", "train: a learned spell leaves the list: %r" % a)
    lua.execute("TEST.level = 24")
    _, b = lua.eval("R2F.Training.Lines(24)")
    check(b.startswith("Nothing later known"), "train: nothing above your level known -> hint about Unavailable: %r" % b)
    # Level-up line (only with the Tweaks switch on)
    T.chat = lua.table()
    T.fire("PLAYER_LEVEL_UP", 22)
    check(chat_all(lua) == "", "train: no level-up line while Training reminder is off")
    lua.execute("R2F.Gameplay.SetOn('training', true)")
    T.fire("PLAYER_LEVEL_UP", 22)
    txt = chat_all(lua)
    check("level 22: new at your class trainer: Aspect of the Cheetah, Multi-Shot (Rank 2)" in txt, "train: level-up names the new spells: %r" % txt)
    T.chat = lua.table()
    T.fire("PLAYER_LEVEL_UP", 23)
    check(chat_all(lua) == "", "train: a level with nothing new says nothing")
    # Home shows the lines
    lua.execute("TEST.level = 20 R2F.MainWindow.Show('home') R2F.Home.Refresh()")
    train = "R2F.Home.Controls().train"
    check(lua.eval(train + ".line:GetText()").startswith("1 spell") and lua.eval(train + ".nextLabel:GetText()") == "Next at level 22:"
          and lua.eval(train + ".now[1]:IsShown() and not " + train + ".now[2]:IsShown()") is True,
          "train: the Home card shows what to train now and next")
    lua.execute(train + ".now[1]:Fire('OnEnter')")
    tip = lua_table_to_list(lua.eval("GameTooltip.lines"))
    check(len(tip) > 1 and tip[1].startswith("Requires level "), "train: an icon's tooltip names the level: %s" % tip)
    lua.execute("GameTooltip:SetOwner() R2F.Minimap.FillTooltip(GameTooltip)")
    check(any(l.startswith("Train now: 1 spell") for l in lua_table_to_list(lua.eval("GameTooltip.lines"))), "train: minimap tooltip line")
    check(lua.eval("(function() for _, p in ipairs(R2F.GameplayTab.PAGES) do if p.key == 'alerts' then for _, k in ipairs(p.features) do if k == 'training' then return true end end end end end)()") is True,
          "train: the reminder switch is on Tweaks > Alerts")


# A saved file as 0.90 left it: a player who ticked the Warrior stance icon, moved it, and still carries the retired
# recorder and Mr.BiZ data. It has none of the keys added since (Clearcasting, Maelstrom, Aspect, the timers...).
OLD_PROFILE_0_90 = """{
  version = 1,
  settings = { welcomed = true, theme = "codex", shellRev = 2, lastTab = "pvp", menuScale = 1.1 },
  stance = { shown = true, lock = false, scale = 1.5, x = 10, y = 20 },
  nav = { x = 40, y = 250, size = "large" },
  gameplay = { questturnin = true },
  recorder = { loot = { { 1, 2 } } }, bizQuality = {}, bizProbe = {},
}"""
R2F_DB_VERSION = 2   # the saved-file version Library.lua writes
CLASSES = ("PRIEST", "WARLOCK", "MAGE", "ROGUE", "DRUID", "SHAMAN", "HUNTER", "PALADIN", "WARRIOR")


def test_start_states():
    """Review 2026-12-09, finding 10: the three profiles a player can really start from, not just the used one the other
    tests use. A new install (no saved file), a frozen 0.90 file and an install that has been used since."""
    states = (("new install", "nil", {"WARRIOR": 0, "MAGE": 0, "HUNTER": 0}),
              ("0.90 profile", OLD_PROFILE_0_90, {"WARRIOR": 1, "MAGE": 0, "HUNTER": 0}),
              ("used install", USED_DB.replace("R2FDB = ", "", 1), None))
    for name, preset, reminders in states:
        for cls in ("WARRIOR", "MAGE", "HUNTER"):
            lua, T = reminder_runtime(cls, preset)
            tag = "start states: %s as %s" % (name, cls)
            check(lua.eval("type(R2FDB) == 'table' and type(R2FDB.settings) == 'table' and type(R2FDB.library) == 'table'"), tag + ": a saved table with settings and library")
            check(lua.eval("R2FDB.version") == R2F_DB_VERSION, tag + ": saved version is current")
            check(lua.eval("R2FDB.nav ~= nil and R2FDB.nav.x ~= nil"), tag + ": the minimap/nav place is set")
            lua.execute("R2F.MainWindow.Show('home') R2F.Home.Refresh()")
            on = lua.eval("R2F.Home.RemindersOn()")
            if reminders is not None:
                check(on == reminders[cls], tag + ": %d reminders on (got %s)" % (reminders[cls], on))
            check(lua.eval("R2FDB.gameplay.corpsearrow == false and R2FDB.gameplay.tomtomshim == false"), tag + ": corpse arrow and stand-in off")
    # --- finding 4: the first real migration. The retired recorder and Mr.BiZ data go, everything else stays. ---------------
    lua, T = reminder_runtime("MAGE", OLD_PROFILE_0_90)
    check(lua.eval("R2FDB.recorder == nil and R2FDB.bizQuality == nil and R2FDB.bizProbe == nil"), "migration 2: recorder and Mr.BiZ data are gone")
    check(lua.eval("R2FDB.version") == 2, "migration 2: the file is marked version 2")
    check(lua.eval("R2FDB.settings.theme == 'codex' and R2FDB.settings.menuScale == 1.1 and R2FDB.settings.lastTab == 'pvp' and R2FDB.stance.x == 10 "
                   "and R2FDB.nav.size == 'large' and R2FDB.gameplay.questturnin == true and type(R2FDB.library) == 'table'"),
          "migration 2: every setting and place is kept")
    lua.execute("R2FDB.recorder = { 1 } R2F.Library.Init()")
    check(lua.eval("R2FDB.recorder ~= nil"), "migration 2: runs once; a version-2 file is not touched again")
    # the one-shot talent dump: kept for a week, then dropped, per class
    lua, T = reminder_runtime("MAGE", OLD_PROFILE_0_90.replace("recorder =", "talentDump = { MAGE = { time = os.time() - 3600 }, OLD = { time = os.time() - 8 * 86400 }, NOTIME = {} }, recorder ="))
    check(lua.eval("R2FDB.talentDump ~= nil and R2FDB.talentDump.MAGE ~= nil and R2FDB.talentDump.OLD == nil and R2FDB.talentDump.NOTIME == nil"),
          "talent dump: a fresh one is kept, one older than a week and one without a time are dropped")
    lua.execute("R2FDB.talentDump.MAGE.time = os.time() - 8 * 86400 R2F.Library.Init()")
    check(lua.eval("R2FDB.talentDump") is None, "talent dump: nothing left, the key is gone")


def test_audit_fixes():
    """Outside review 2026-12-09, findings 2, 3, 5, 6, 7 (lastTab), 8 and 9."""
    # --- 2: an existing profile never gets a reminder (or a sound) it did not tick -------------------------------------
    for cls in CLASSES:
        lua, T = reminder_runtime(cls, OLD_PROFILE_0_90)
        want = 1 if cls == "WARRIOR" else 0      # the stance icon is the one thing this profile ticked
        check(lua.eval("R2F.Home.RemindersOn()") == want, "audit 2: old profile as %s: %d reminders on" % (cls, want))
        check(lua.eval("R2FDB.stance.shown and R2FDB.stance.x == 10 and R2FDB.stance.y == 20 and R2FDB.stance.scale == 1.5"),
              "audit 2: old profile as %s: its own stance choices are kept" % cls)
        check(lua.eval("R2FDB.clearcasting.sound == false and R2FDB.maelstrom.sound == false and R2FDB.clearcasting.shown == false "
                       "and R2FDB.aspect.shown == false and R2FDB.timers.walkonair.shown == false and R2FDB.timers.seal.shown == false"),
              "audit 2: old profile as %s: the reminders added since are off and silent" % cls)
        check(lua.eval("R2FDB.nav.x == 40 and R2FDB.nav.size == 'large' and R2FDB.gameplay.questturnin == true"),
              "audit 2: old profile as %s: other saved choices are kept" % cls)
    # --- 7: a window left on the PvP tab reopens there --------------------------------------------------------------------
    check(lua.eval("R2FDB.settings.lastTab") == "pvp", "audit 7: lastTab = pvp survives Library.Init")
    # --- 6: no version notice, no version message in or out ---------------------------------------------------------------
    lua, T = reminder_runtime("MAGE", OLD_PROFILE_0_90.replace("gameplay = {", "newerVersion = '9.0.0', gameplay = {"))
    check(lua.eval("R2F.Version") is None and lua.eval("R2FDB.newerVersion") is None, "audit 6: no Version module, the saved heard version is dropped")
    lua.execute("""SENT = 0 C_ChatInfo = C_ChatInfo or {} C_ChatInfo.SendAddonMessage = function() SENT = SENT + 1 end
      IsInGuild = function() return true end TEST.chat = {}""")
    T.fire("GROUP_ROSTER_UPDATE")
    T.runTimers()
    lua.execute("TEST.fire('CHAT_MSG_ADDON', 'R2FV', 'V	9.9.9', 'GUILD', 'Joker-Realm') R2F.Home.Refresh()")
    check(lua.eval("SENT") == 0 and "new version" not in chat_all(lua), "audit 6: nothing sent, a guild message shows no notice")
    check(lua.eval("R2F.Gameplay.IsOn('updatecheck')") is False, "audit 6: the old switch is gone from the registry")
    # --- 9: corpse arrow and TomTom stand-in are off until ticked; saved values never change -------------------------------
    lua, T = reminder_runtime("MAGE", "nil")
    check(lua.eval("R2FDB.gameplay.corpsearrow == false and R2FDB.gameplay.tomtomshim == false and TomTom == nil"),
          "audit 9: a new install: corpse arrow off, stand-in off and not installed")
    lua, T = reminder_runtime("MAGE", OLD_PROFILE_0_90)
    check(lua.eval("R2FDB.gameplay.corpsearrow == false and R2FDB.gameplay.tomtomshim == false and TomTom == nil"),
          "audit 9: an old profile that never saved them gets off")
    old_on = OLD_PROFILE_0_90.replace("gameplay = { questturnin = true }", "gameplay = { questturnin = true, corpsearrow = true, tomtomshim = true, updatecheck = true }")
    lua, T = reminder_runtime("MAGE", old_on)
    check(lua.eval("R2FDB.gameplay.corpsearrow == true and R2FDB.gameplay.tomtomshim == true and R2FDB.gameplay.updatecheck == true"),
          "audit 9: saved true values are kept")
    check(lua.eval("TomTom == R2F.Nav.TomTomShim"), "audit 9: ticked stand-in is installed at login")
    lua.execute("R2F.Gameplay.SetOn('tomtomshim', false)")
    check(lua.eval("TomTom") is None, "audit 9: unticking removes our stand-in")
    old_off = OLD_PROFILE_0_90.replace("gameplay = { questturnin = true }", "gameplay = { corpsearrow = false }")
    lua, T = reminder_runtime("MAGE", old_off)
    check(lua.eval("R2FDB.gameplay.corpsearrow == false"), "audit 9: saved false is kept")
    lua.execute("REAL = {} TomTom = REAL R2F.Gameplay.SetOn('tomtomshim', true) R2F.Gameplay.SetOn('tomtomshim', false)")
    check(lua.eval("TomTom == REAL"), "audit 9: another addon's TomTom is never touched")
    lua.execute("TomTom = nil")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('arrow')")
    check(lua.eval("(function() for _, p in ipairs(R2F.GameplayTab.PAGES) do if p.key == 'arrow' then local n = 0 for _, k in ipairs(p.features) do if k == 'corpsearrow' or k == 'tomtomshim' then n = n + 1 end end return n end end end)()") == 2,
          "audit 9: both switches are on Tweaks > Arrow")
    # --- 8: the Cheetah / Pack daze warning shows in a battleground; the "no aspect" nag does not ---------------------------
    lua, T = reminder_runtime("HUNTER")
    lua.execute("""TEST.auras = { 'Aspect of the Cheetah' } TEST.fight = true TEST.mounted = false TEST.selfDead = false TEST.known = true
      TEST.inst = { true, 'pvp' }
      C_UnitAuras = { GetUnitAuras = function() local t = {} for _, n in ipairs(TEST.auras) do t[#t + 1] = { name = n } end return t end }
      UnitIsDeadOrGhost = function() return TEST.selfDead end
      IsMounted = function() return TEST.mounted end
      UnitAffectingCombat = function() return TEST.fight end
      IsPlayerSpell = function() return TEST.known end
      IsInInstance = function() return TEST.inst[1], TEST.inst[2] end
      C_Spell = { GetSpellInfo = function() return { spellID = 13165 } end }""")
    shown = "(function() R2F.Aspect.Update() return R2FAspectFrame:IsShown() end)()"
    check(lua.eval(shown) is True, "audit 8: Cheetah up in combat in a battleground: the warning shows")
    lua.execute("TEST.auras = { 'Aspect of the Pack' }")
    check(lua.eval(shown) is True, "audit 8: Pack too")
    lua.execute("TEST.auras = {}")
    check(lua.eval(shown) is False, "audit 8: no aspect at all in a battleground: still quiet")
    lua.execute("TEST.inst = { false, 'none' } TEST.auras = {}")
    check(lua.eval(shown) is True, "audit 8: no aspect outside a battleground: the nag shows")
    # --- 5: switched-off Shaman procs read nothing and run no ticker --------------------------------------------------------
    lua, T = reminder_runtime("SHAMAN", OLD_PROFILE_0_90)
    lua.execute("""CALLS = 0
      local cc, mw = R2F.Clearcasting.Up, R2F.Maelstrom.Stacks
      R2F.Clearcasting.Up = function() CALLS = CALLS + 1 return cc() end
      R2F.Maelstrom.Stacks = function() CALLS = CALLS + 1 return mw() end""")
    def live():
        return sum(1 for t in lua.eval("TEST.tickers").values() if t.interval == 0.25 and not t.cancelled)
    check(live() == 0, "audit 5: both procs off: no 0.25 s ticker running (%d)" % live())
    lua.execute("R2F.Clearcasting.Update() R2F.Maelstrom.Update() TEST.fire('UNIT_AURA', 'player')")
    check(lua.eval("CALLS") == 0, "audit 5: both procs off: no reader runs (%s calls)" % lua.eval("CALLS"))
    lua.execute("R2F.Clearcasting.SetShown(true) R2F.Maelstrom.SetShown(true)")
    check(live() == 2 and lua.eval("CALLS") > 0, "audit 5: ticked on: the tickers run and read (%d)" % live())
    lua.execute("R2F.Clearcasting.SetShown(false) R2F.Maelstrom.SetShown(false) CALLS = 0")
    for t in lua.eval("TEST.tickers").values():
        if not t.cancelled and t.interval == 0.25:
            t.fn()
    check(live() == 0 and lua.eval("CALLS") == 0, "audit 5: ticked off again: tickers cancelled, nothing read")
    # --- 3: opening a profession window leaves the player's filter alone; Export clears it, once, on request --------------------
    lua, T = reminder_runtime("MAGE")
    lua.execute("""FILTERS = 0 OPENED = false
      TradeSkillFrame = { IsShown = function() return OPENED end }
      TradeSkillOnlyShowMakeable = function() FILTERS = FILTERS + 1 end
      SetTradeSkillItemNameFilter = function() FILTERS = FILTERS + 1 end
      ExpandTradeSkillSubClass = function() FILTERS = FILTERS + 1 end
      GetTradeSkillLine = function() return 'Tailoring', 150, 300 end
      GetNumTradeSkills = function() return 1 end
      GetTradeSkillInfo = function() return 'Bolt of Linen Cloth', 'optimal', 5, true end
      GetTradeSkillItemLink = function() return '|cff|Hitem:2996::::|h[Bolt]|h|r' end
      GetTradeSkillNumReagents = function() return 0 end
      COPIED = nil UnitFactionGroup = function() return 'Alliance' end
      R2F.UI.ShowCopy = function(str) COPIED = str end""")
    lua.execute("OPENED = true TEST.fire('TRADE_SKILL_SHOW') TEST.fire('TRADE_SKILL_UPDATE') TEST.fire('TRADE_SKILL_LIST_UPDATE')")
    T.runTimers()
    check(lua.eval("FILTERS") == 0, "audit 3: opening the window touches no filter, search or header (%s)" % lua.eval("FILTERS"))
    check(lua.eval("next(R2FCharDB.professions) == nil"), "audit 3: opening the window saves nothing")
    lua.execute("R2F.Professions.Export()")
    T.runTimers()
    check(lua.eval("FILTERS") == 3, "audit 3: Export prepares the window (%s calls)" % lua.eval("FILTERS"))
    check(lua.eval("R2FCharDB.professions.Tailoring ~= nil and #R2FCharDB.professions.Tailoring.recipes == 1") is True
          and lua.eval("COPIED ~= nil and COPIED:find('^R2FP1:') ~= nil") is True, "audit 3: Export reads the window and opens the copy box")
    lua.execute("OPENED = false FILTERS = 0 COPIED = nil R2F.Professions.Export()")
    check(lua.eval("FILTERS") == 0 and lua.eval("COPIED ~= nil") is True, "audit 3: no window open: exports what is saved, touches nothing")


def test_hunter_aspect():
    """Aspect reminder (Hunters only): shows when no aspect is up, and when Cheetah / Pack is up in combat."""
    lua, T = reminder_runtime("HUNTER")
    lua.execute("R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage('icons')")
    check(lua.eval("R2FAspectFrame ~= nil") and lua.eval("R2FAspectScale ~= nil"), "aspect: the Hunter has the icon and its size slider")
    lua.execute("""TEST.auras = {} TEST.fight = false TEST.mounted = false TEST.selfDead = false TEST.known = true
      C_UnitAuras = { GetUnitAuras = function() local t = {} for _, n in ipairs(TEST.auras) do t[#t + 1] = { name = n } end return t end }
      UnitIsDeadOrGhost = function() return TEST.selfDead end
      IsMounted = function() return TEST.mounted end
      UnitAffectingCombat = function() return TEST.fight end
      IsPlayerSpell = function() return TEST.known end
      C_Spell = { GetSpellInfo = function() return { spellID = 13165 } end }""")
    check(lua.eval("R2F.Aspect.Problem()") == "none", "aspect: no aspect up -> reminder")
    lua.execute("TEST.auras = { 'Aspect of the Hawk' }")
    check(lua.eval("R2F.Aspect.Problem()") is None, "aspect: Hawk up -> quiet")
    lua.execute("TEST.auras = { 'Aspect of the Cheetah' }")
    check(lua.eval("R2F.Aspect.Problem()") is None, "aspect: Cheetah out of combat is fine")
    lua.execute("TEST.fight = true")
    check(lua.eval("R2F.Aspect.Problem()") == "cheetah", "aspect: Cheetah in combat -> swap to Hawk")
    lua.execute("TEST.auras = { 'Aspect of the Pack' }")
    check(lua.eval("R2F.Aspect.Problem()") == "cheetah", "aspect: Pack in combat -> swap too")
    lua.execute("TEST.auras = { 'Aspect of the Hawk' }")
    check(lua.eval("R2F.Aspect.Problem()") is None, "aspect: Hawk in combat is right")
    lua.execute("TEST.auras = {} TEST.mounted = true")
    check(lua.eval("R2F.Aspect.Problem()") is None, "aspect: mounted -> quiet")
    lua.execute("TEST.mounted = false TEST.known = false")
    check(lua.eval("R2F.Aspect.Problem()") is None, "aspect: no aspect learned yet -> quiet")
    lua.execute("TEST.known = true TEST.auras = { 'Feign Death' }")
    check(lua.eval("R2F.Aspect.Problem()") is None, "aspect: feigning death -> quiet")
    lua.execute("TEST.auras = {} C_UnitAuras.GetUnitAuras = function() return nil end")
    check(lua.eval("R2F.Aspect.Problem()") is None, "aspect: unreadable auras -> say nothing")
    lua2, _ = reminder_runtime("MAGE")
    check(lua2.eval("R2FAspectFrame == nil"), "aspect: no frame for other classes")


def test_shaman_maelstrom():
    """Maelstrom Weapon warning (Shamans only): shows at 5 stacks, quiet below or when unreadable."""
    lua, T = reminder_runtime("SHAMAN")
    lua.execute("""TEST.stacks = 4
      C_UnitAuras = { GetUnitAuras = function() return { { name = 'Maelstrom Weapon', applications = TEST.stacks } } end }""")
    shown = "(function() R2F.Maelstrom.Update() return R2FMaelstromFrame:IsShown() end)()"
    lua.execute("TEST.sounds = 0 SOUNDKIT = { RAID_WARNING = 8959 } PlaySound = function() TEST.sounds = TEST.sounds + 1 end")
    lua.execute("R2FDB.maelstrom.count = false")
    check(not lua.eval(shown), "maelstrom: 4 stacks, counting off -> quiet")
    lua.execute("R2FDB.maelstrom.count = true")
    check(lua.eval(shown) and lua.eval("R2FMaelstromFrame.count:GetText()") == "4/5", "maelstrom: 4 stacks -> the count 4/5")
    lua.execute("TEST.stacks = 0")
    check(not lua.eval(shown), "maelstrom: 0 stacks -> quiet")
    lua.execute("TEST.stacks = 4")
    lua.execute("TEST.stacks = 5")
    check(lua.eval(shown), "maelstrom: 5 stacks -> warning")
    lua.eval(shown)
    check(lua.eval("TEST.sounds") == 1, "maelstrom: the sound plays once, not on every aura change")
    lua.execute("TEST.stacks = nil")
    check(not lua.eval(shown), "maelstrom: unreadable stacks -> quiet")
    lua.execute("C_UnitAuras.GetUnitAuras = function() return {} end")
    check(lua.eval("(R2F.Maelstrom.Stacks())") == 0 and not lua.eval(shown), "maelstrom: no buff -> quiet")
    lua.execute("R2F.Maelstrom.SetLock(false)")
    check(lua.eval(shown), "maelstrom: unlocked -> shown so it can be moved")
    lua.execute("R2F.Maelstrom.SetLock(true)")
    # The cast-time stand-in cannot count: a 0 from it must never show as a count.
    lua.execute("C_UnitAuras = nil UnitBuff = nil AuraUtil = nil C_Spell = { GetSpellInfo = function() return { castTime = 1500 } end } R2FDB.maelstrom.base = nil")
    n, exact = lua.eval("(R2F.Maelstrom.Stacks())"), lua.eval("(select(2, R2F.Maelstrom.Stacks()))")
    check(n == 0 and not exact and not lua.eval(shown), "maelstrom: cast-time stand-in is not a count -> quiet below 5")
    # Combat: the aura is hidden, the cast time still says the count (base learned out of combat).
    lua.execute("""InCombatLockdown = function() return false end
      TEST.ct = 1500 C_Spell.GetSpellInfo = function() return { castTime = TEST.ct } end
      R2FDB.maelstrom.base = nil R2FDB.maelstrom.curve = nil
      C_UnitAuras = { GetUnitAuras = function() return {} end }
      R2F.Maelstrom.Update()""")
    check(lua.eval("R2FDB.maelstrom.base") == 1500, "maelstrom: base cast time learned out of combat at 0 stacks")
    lua.execute("""C_UnitAuras = nil InCombatLockdown = function() return true end TEST.ct = 900""")
    check(lua.eval(shown) and lua.eval("R2FMaelstromFrame.count:GetText()") == "2/5", "maelstrom: in combat, a 40% shorter cast = 2/5")
    lua.execute("TEST.ct = 1500")
    check(not lua.eval(shown), "maelstrom: in combat, the normal cast time = no stacks, quiet")
    lua.execute("TEST.ct = 1000")
    check(not lua.eval(shown), "maelstrom: a cast time that fits no stack count is not guessed")
    lua.execute("R2FDB.maelstrom.curve = { [2] = 0.5 } TEST.ct = 750")
    check(lua.eval(shown) and lua.eval("R2FMaelstromFrame.count:GetText()") == "2/5", "maelstrom: a learned ratio replaces the 20% guess")
    lua.execute("R2FDB.maelstrom.base = nil TEST.ct = 900")
    check(not lua.eval(shown), "maelstrom: no known base -> nothing guessed in combat")
    lua.execute("InCombatLockdown = function() return false end")
    lua.execute("C_Spell.GetSpellInfo = function() return { castTime = 0 } end")
    check(lua.eval(shown) and lua.eval("R2FMaelstromFrame.count:GetText()"), "maelstrom: stand-in still warns at 5")
    lua2, _ = reminder_runtime("MAGE")
    check(lua2.eval("R2FMaelstromFrame == nil"), "maelstrom: no frame for other classes")


def test_combat_banner_pet():
    """Combat banner with a pet out waits until the fight is real (target in combat, something targets you, health drops)."""
    lua, T = reminder_runtime("HUNTER", preset="{ banner = { shown = true, lock = true } }")
    banner = "R2F.CombatBanner.Frame()"
    lua.execute("""TEST.petOut = true TEST.targetFight = false
      UnitExists = function(u) if u == "pet" then return TEST.petOut end return false end
      UnitAffectingCombat = function(u) return u == "target" and TEST.targetFight end
      UnitCanAttack = function() return true end""")
    T.fire("PLAYER_REGEN_DISABLED")
    check(lua.eval("%s:IsShown()" % banner) is False, "banner+pet: sending the pet in shows nothing yet")
    lua.execute("TEST.targetFight = true")
    T.runTimersOnce()
    check(lua.eval("%s:IsShown()" % banner) is True and lua.eval("%s.text.__text" % banner) == "Entering Combat",
          "banner+pet: Entering Combat once the target is really in combat")
    T.fire("PLAYER_REGEN_ENABLED")
    check(lua.eval("%s.text.__text" % banner) == "Leaving Combat", "banner+pet: Leaving Combat as usual")
    T.runTimers()
    # A flag that ends before anything happened shows neither line.
    lua.execute("TEST.targetFight = false")
    T.fire("PLAYER_REGEN_DISABLED")
    T.fire("PLAYER_REGEN_ENABLED")
    T.runTimers()
    check(lua.eval("%s:IsShown()" % banner) is False, "banner+pet: a flag that ended unannounced shows nothing")
    # Never engaged by our checks: it still announces after the wait.
    T.fire("PLAYER_REGEN_DISABLED")
    T.runTimers()
    T.runTimers()
    check(lua.eval("%s.text.__text" % banner) == "Entering Combat", "banner+pet: announces after the wait if nothing else confirmed it")


def test_training_tab():
    """Training tab: every saved trainer spell up to 60 as spellbook slots, split Train now / Next level / Later."""
    lua = new_runtime(True)
    lua.execute("TEST.reset()")
    lua.execute("""TEST.level = 20""")
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("R2F.TrainingData = nil")   # these tests are about what the trainer window showed
    lua.execute("""R2FCharDB.training.spells = {
      { n = 'Arcane Shot', r = 'Rank 3', lvl = 20, cost = 1200, s = 'available', ic = 'Interface\Icons\Ability_ImpalingBolt',
        tip = { { l = 'Arcane Shot' }, { l = 'Rank 3', r = '36 mana' }, { l = 'An instant shot that causes arcane damage to the target.' } } },
      { n = 'Multi-Shot', r = 'Rank 2', lvl = 22, cost = 2200, s = 'unavailable' },
      { n = 'Aspect of the Cheetah', r = '', lvl = 22, cost = 2000, s = 'unavailable' },
      { n = 'Raptor Strike', r = 'Rank 4', lvl = 30, cost = 3000, s = 'unavailable' },
      { n = 'Rapid Fire', r = '', lvl = 26, cost = 100, s = 'used' },
      { n = 'Far Spell', r = '', lvl = 58, cost = 9000, s = 'unavailable' } }
      R2FCharDB.training.when = 1 R2FCharDB.training.level = 20""")
    now, nxt, nl, later, known = lua.eval("R2F.Training.Upcoming(20)")
    check(lua.eval("#({R2F.Training.Upcoming(20)})[1]") == 1 and lua.eval("({R2F.Training.Upcoming(20)})[3]") == 22
          and lua.eval("#({R2F.Training.Upcoming(20)})[2]") == 2, "train tab: now = 1, next level 22 has 2 spells")
    check(lua.eval("#({R2F.Training.Upcoming(20)})[4]") == 2 and lua.eval("({R2F.Training.Upcoming(20)})[4][1].lvl") == 30
          and lua.eval("({R2F.Training.Upcoming(20)})[4][2].lvl") == 58, "train tab: later levels grouped, learned spells left out")
    lua.execute("R2F.MainWindow.Show('training')")
    check(lua.eval("R2F.MainWindow.CurrentTab()") == "training" and lua.eval("R2F.MainWindow.Title()") == "Road to Forever: Training",
          "train tab: opens with its own title")
    find_frames(lua, "f.entry ~= nil and f:IsShown()", "TSL")
    check(lua.eval("#TSL") == 3, "train tab: Later is folded: only Train now and Next level show (%s)" % lua.eval("#TSL"))
    lua.execute("TSL[1]:GetScript('OnEnter')(TSL[1])")
    check(lua.eval("GameTooltip:IsShown()") is True, "train tab: hovering a spell shows its tooltip")
    # The Later heading unfolds the rest.
    find_frames(lua, "f.text and f.text.__text and f.text.__text:find('Later') ~= nil", "LATB")
    check(lua.eval("#LATB") == 1 and "(2 spells)" in lua.eval("LATB[1].text.__text"), "train tab: the Later heading counts its spells")
    lua.execute("LATB[1]:GetScript('OnClick')(LATB[1])")
    find_frames(lua, "f.entry ~= nil and f:IsShown()", "TSL")
    check(lua.eval("#TSL") == 5, "train tab: Later unfolded: one slot per spell (%s)" % lua.eval("#TSL"))
    # Header plate: what can be trained now and the money you hold.
    find_frames(lua, "f.__kind == 'FontString' and f.__text and f.__text:find('to train now') ~= nil", "HEAD")
    check(lua.eval("#HEAD") == 1 and "1 spell to train now" in lua.eval("HEAD[1].__text"), "train tab: header plate says what can be trained now")
    # Hiding a spell takes it out of the page, the counts and the minimap line; the toggle brings it back.
    lua.execute("R2F.Training.SetHidden(R2F.Training.All()[1], true) R2F.TrainingTab.Refresh()")
    check(lua.eval("#({R2F.Training.Upcoming(20)})[1]") == 0 and lua.eval("R2F.Training.Summary(20)") is None,
          "train tab: a hidden spell leaves the page and the Home and minimap counts")
    check(lua.eval("R2F.Training.HiddenCount()") == 1, "train tab: the hidden spell is counted")
    check(lua.eval("#({R2F.Training.Upcoming(20, true)})[1]") == 1 and lua.eval("({R2F.Training.Upcoming(20, true)})[1][1].hidden") is True,
          "train tab: showing hidden brings it back, marked")
    lua.execute("R2F.Training.SetHidden({ n = 'Arcane Shot', r = 'Rank 3' }, false)")
    check(lua.eval("R2F.Training.HiddenCount()") == 0, "train tab: unhiding clears it")
    # Hiding every spell: no error, the plate says there is nothing to train, Home says something sensible.
    lua.execute("""for _, e in ipairs(R2F.Training.AllRaw()) do R2F.Training.SetHidden(e, true) end
      R2F.TrainingTab.Refresh() R2F.MainWindow.SelectTab('home') R2F.Home.Refresh() R2F.MainWindow.SelectTab('training')""")
    find_frames(lua, "f.__kind == 'FontString' and f.__text and f.__text:find('Nothing new to train') ~= nil", "NONE")
    check(lua.eval("#NONE") >= 1, "train tab: with every spell hidden the plate and Home say nothing is left to train")
    check(lua.eval("R2F.Training.HiddenCount()") > 0 and lua.eval("#({R2F.Training.Upcoming(20)})[1]") == 0,
          "train tab: every spell hidden gives empty lists, not an error")
    lua.execute("for _, e in ipairs(R2F.Training.AllRaw()) do R2F.Training.SetHidden(e, false) end R2F.TrainingTab.Refresh()")
    # The Hide all button hides every spell in one click.
    find_frames(lua, "f.GetText and f:GetText() == 'Hide all' and f:IsShown()", "HA")
    check(lua.eval("#HA") == 1, "train tab: a Hide all button shows while spells are listed")
    lua.execute("HA[1]:GetScript('OnClick')(HA[1])")
    check(lua.eval("#({R2F.Training.Upcoming(20)})[1]") == 0 and lua.eval("R2F.Training.HiddenCount()") > 0, "train tab: Hide all hides every listed spell")
    find_frames(lua, "f.GetText and f:GetText() == 'Hide all' and f:IsShown()", "HA")
    check(lua.eval("#HA") == 0, "train tab: no Hide all button once the list is empty")
    lua.execute("for _, e in ipairs(R2F.Training.AllRaw()) do R2F.Training.SetHidden(e, false) end R2F.TrainingTab.Refresh()")
    # The pinned heading names the block at the top of the view, and is gone at the top of the list.
    lua.execute("""R2F.TrainingTab.Refresh()
      local sc = R2FTrainingScroll or R2FTrainingScrollPlain
      sc:SetVerticalScroll(0) R2F.TrainingTab.Refresh()
      STICKY0 = R2F.TrainingTab.PinnedTitle()
      sc:SetVerticalScroll(80) STICKY80 = R2F.TrainingTab.PinnedTitle()""")
    check(lua.eval("STICKY0") is None, "train tab: no pinned heading at the top of the list")
    lua.execute("R2FCharDB.training.spells = {} R2F.TrainingTab.Refresh()")
    check(lua.eval("#R2F.Training.Upcoming(20) == 0") is True, "train tab: nothing saved -> empty list")


def test_dialog_skin():
    """Phase 9: every dialog of ours is dressed by Deco.Dialog (stone and panel frame in Codex, the game's backdrop in Classic)."""
    lua = new_runtime(True)
    lua.execute("TEST.reset()")
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("""R2F.Theme.Set('codex')
      R2F.UI.Confirm('Sure?', 'Yes', 'No', function() end)
      R2F.UI.Prompt('Name', '', 'Save', 'Cancel', function() end)
      R2F.UI.ShowCopy('text')
      R2F.ImportFrame.Show()
      R2F.UI.ContextMenu({ { kind = 'button', text = 'One', func = function() end } })""")
    for name in ("R2FConfirm", "R2FPrompt", "R2FCopy", "R2FImport", "R2FMenu"):
        check(lua.eval("_G.%s ~= nil and _G.%s.r2fDialog ~= nil" % (name, name)) is True, "dialog skin: %s is dressed" % name)
    check(lua.eval("R2FConfirm.r2fDialog.stone:IsShown()") is True, "dialog skin: Codex draws the stone")
    lua.execute("R2F.Theme.Set('classic')")
    check(lua.eval("R2FConfirm.r2fDialog.stone:IsShown()") is False, "dialog skin: Classic keeps the game's backdrop")
    # The multi-line boxes carry the Codex plate too.
    check(lua.eval("R2FImportScroll == nil or R2FImportScroll.r2fBox ~= nil or R2FImportScrollPlain == nil or R2FImportScrollPlain.r2fBox ~= nil") is True,
          "dialog skin: the paste box is dressed")
    # No window of ours builds a bare DialogFrame any more (the main window shell and the legacy fallbacks are the exceptions).
    import re, pathlib
    root = pathlib.Path(__file__).resolve().parent.parent / "RoadToForever"
    bare = []
    for f in root.rglob("*.lua"):
        if f.name == "Widgets.lua":
            continue
        if re.search(r"DialogFrame\(", f.read_text(encoding="utf-8")):
            bare.append(f.name)
    check(not bare, "dialog skin: no bare DialogFrame outside Widgets.lua: %s" % bare)


def test_polish():
    """Phase 10: interface sounds (off on a new install, one a second), reduce motion, fades and the HUD pulse."""
    def login(before):
        lua = new_runtime(before_load=before)
        T = lua.eval("TEST")
        T.fire("ADDON_LOADED", "RoadToForever")
        T.fire("PLAYER_LOGIN")
        lua.execute("TEST.sounds = 0 SOUNDKIT = { IG_SPELLBOOK_OPEN = 1, IG_CHARACTER_INFO_TAB = 2 } "
                    "PlaySound = function() TEST.sounds = TEST.sounds + 1 end")
        return lua, T
    lua, T = login("R2FDB = nil")
    check(lua.eval("R2FDB.settings.sounds") is False and lua.eval("R2FDB.settings.reduceMotion") is False,
          "polish: a new install has sounds off and motion on")
    lua.execute("R2F.UI.PlaySound('IG_SPELLBOOK_OPEN')")
    check(lua.eval("TEST.sounds") == 0, "polish: no interface sound while sounds are off")
    lua.execute("R2FDB.settings.sounds = true R2F.UI.PlaySound('IG_SPELLBOOK_OPEN') R2F.UI.PlaySound('IG_CHARACTER_INFO_TAB')")
    check(lua.eval("TEST.sounds") == 1, "polish: never more than one sound a second")
    lua2, _ = login("R2FDB = { settings = { welcomed = true } }")
    check(lua2.eval("R2FDB.settings.sounds") is True, "polish: a profile that already exists keeps its sounds")
    # Motion: a fade runs in steps and ends at its target; with Reduce motion it jumps.
    lua.execute("FR = CreateFrame('Frame') R2F.UI.Fade(FR, 0.2, 0, 1)")
    check(lua.eval("FR:GetAlpha()") == 0, "polish: a fade starts from its first value")
    lua.execute("R2F.UI.Motion.Step(0.1)")
    check(abs(lua.eval("FR:GetAlpha()") - 0.5) < 1e-6, "polish: halfway after half the time")
    lua.execute("R2F.UI.Motion.Step(0.2)")
    check(lua.eval("FR:GetAlpha()") == 1, "polish: the fade ends at its target")
    lua.execute("R2FDB.settings.reduceMotion = true FR:SetAlpha(0) R2F.UI.Fade(FR, 0.2, 0, 1)")
    check(lua.eval("FR:GetAlpha()") == 1, "polish: Reduce motion jumps to the end")
    lua.execute("R2FDB.settings.reduceMotion = false")
    # The window fades in, and a fade never leaves it dim.
    lua.execute("R2F.MainWindow.Hide() R2F.MainWindow.Show('home')")
    check(lua.eval("R2F.MainWindow.Frame():GetAlpha()") == 0, "polish: the window starts transparent and fades in")
    lua.execute("R2F.UI.Motion.Step(1)")
    check(lua.eval("R2F.MainWindow.Frame():GetAlpha()") == 1, "polish: the window ends fully visible")
    lua.execute("R2F.MainWindow.Hide() R2F.MainWindow.Show('home') R2F.MainWindow.Hide()")
    check(lua.eval("R2F.MainWindow.Frame():GetAlpha()") == 1, "polish: closing mid-fade resets the alpha")
    # The arrow starts inside the screen on a new install; a saved position is never moved.
    check(lua.eval("R2FDB.nav.y") == 260, "polish: a new install puts the arrow at y 260")
    lua3, _ = login("R2FDB = { settings = { welcomed = true }, nav = { x = 5, y = 369 } }")
    check(lua3.eval("R2FDB.nav.y") == 369 and lua3.eval("R2FDB.nav.x") == 5, "polish: a saved arrow position stays")
    # The minimap logo carries a gold dot while a talent point or a spell waits (own button and LibDBIcon object alike).
    lua.execute("R2F.Minimap.FreeTalentPoints = function() return 2 end R2F.Minimap.UpdateDot()")
    check(lua.eval("R2F.Minimap.waiting") is True, "polish: the minimap remembers that something waits")
    if lua.eval("R2F.Minimap.Button() ~= nil"):
        check(lua.eval("R2F.Minimap.Button().icon.__tex") == lua.eval("R2F.Minimap.ICON_DOT"), "polish: the minimap logo gets the dot variant")
        lua.execute("R2F.Minimap.FreeTalentPoints = function() return 0 end R2F.Training.Summary = function() return nil end R2F.Minimap.UpdateDot()")
        check(lua.eval("R2F.Minimap.Button().icon.__tex") == lua.eval("R2F.Minimap.ICON"), "polish: and the plain logo when nothing waits")
    lua.execute("R2F.Minimap.obj = { icon = 'x' } R2F.Minimap.FreeTalentPoints = function() return 1 end R2F.Minimap.UpdateDot()")
    check(lua.eval("R2F.Minimap.obj.icon") == lua.eval("R2F.Minimap.ICON_DOT"), "polish: a LibDBIcon data object gets the dot variant too")
    lua.execute("R2F.Minimap.obj = nil")
    # Readability: no Codex text below 12, and the background never below 70 % opaque.
    small = lua.eval("(function() local n = {} for name, def in pairs(R2F.Theme.FONTS) do if def[4] and def[4] < 12 then n[#n + 1] = name end end return table.concat(n, ',') end)()")
    check(small == "", "polish: no Codex font under 12 (%s)" % small)
    check(lua.eval("R2F.Library.ALPHA_MIN") >= 0.7, "polish: the opacity floor is 70 %")
    # Reminders pulse once on appearing.
    lua.execute("ICON = R2F.Reminders.ICONS[1].frame ICON:Hide() ICON:Show()")
    check(lua.eval("ICON:GetAlpha()") < 1, "polish: a reminder starts its pulse when it appears")
    lua.execute("R2F.UI.Motion.Step(1)")
    check(lua.eval("ICON:GetAlpha()") == 1, "polish: and ends fully visible")


def test_talent_game_art():
    """Talent board with the game's own art (atlases present): node frames by state, arrows, row note, next-point glow."""
    lua = new_runtime(True)
    lua.execute("TEST.reset() TEST.classToken = 'WARRIOR' TEST.level = 30")
    lua.execute("C_Texture = { GetAtlasInfo = function(n) return { width = 32, height = 32 } end }")
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("R2F.MainWindow.Show('talents') R2F.TalentPanel.SelectClass('priest')")
    cell = "R2F.TalentPanel.Cell(1, 1, 2)"
    check(lua.eval(cell + ".frame ~= nil and " + cell + ".nextGlow ~= nil"), "talent art: cells use the game's node frame")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == 'all rows open'", "RO")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == 'next row in 5'", "RN")
    check(lua.eval("#RN") == 3 and lua.eval("#RO") == 0, "talent art: every empty tree says 'next row in 5'")
    lua.execute(cell + ":Fire('OnEnter')")
    check(lua.eval("GameTooltip:IsShown()") is True, "talent art: hover still gives the tooltip and lights the chain without error")
    lua.execute(cell + ":Fire('OnLeave')")


def test_training_shipped():
    """The shipped trainer list (TrainingData.lua) fills the Training tab before any trainer visit."""
    lua = new_runtime(True)
    lua.execute("TEST.reset() TEST.classToken = 'HUNTER' TEST.level = 20")
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("""R2F.playerClass = 'HUNTER'
      R2F.TrainingData = { HUNTER = {
        { 3044, 6, 1, 100, 'Arcane Shot' }, { 14281, 20, 2, 1200, 'Arcane Shot' }, { 20909, 42, 3, 1263, 'Counterattack' },
        { 5118, 20, 0, 2315, 'Aspect of the Cheetah' }, { 99999, 58, 0, 9000, 'Far Spell' } } }
      KNOWN = { [3044] = true }
      IsPlayerSpell = function(id) return KNOWN[id] == true end""")
    now, nxt, nl, later, known = lua.eval("R2F.Training.Upcoming(20)")
    names = lua.eval("(function() local t = {} for _, e in ipairs(({R2F.Training.Upcoming(20)})[1]) do t[#t + 1] = e.n .. e.r end table.sort(t) return table.concat(t, ',') end)()")
    check(names == "Arcane ShotRank 2,Aspect of the Cheetah", "shipped: train now = the unlearned spells up to your level: %s" % names)
    check(lua.eval("({R2F.Training.Upcoming(20)})[3]") == 42 and lua.eval("#({R2F.Training.Upcoming(20)})[4]") == 1,
          "shipped: next level 42, later 58")
    check(lua.eval("R2F.Training.All()[2].estimate") is True and lua.eval("R2F.Training.All()[2].cost") == 1200,
          "shipped: the price is an estimate before a trainer visit")
    # A higher rank known: the lower rank leaves the list even when the book no longer holds it.
    lua.execute("KNOWN = { [14281] = true }")
    check(lua.eval("R2F.Training.All()[1].s") == "used", "shipped: a lower rank of a known higher rank counts as learned")
    # A trainer visit puts the real price in.
    lua.execute("R2FCharDB.training.spells = { { n = 'Arcane Shot', r = 'Rank 2', lvl = 20, cost = 999, s = 'available', ic = 'x' } }")
    check(lua.eval("R2F.Training.All()[2].cost") == 999 and lua.eval("R2F.Training.All()[2].estimate") is False,
          "shipped: the trainer's real price replaces the estimate")
    # The tab shows it, hover goes to the game's own spell tooltip.
    lua.execute("R2F.MainWindow.Show('training')")
    find_frames(lua, "f.entry ~= nil and f:IsShown()", "TS2")
    check(lua.eval("#TS2") == 2, "shipped: the tab lists %s spells (Later is folded)" % lua.eval("#TS2"))
    lua.execute("""SPELLTIP = nil GameTooltip.SetSpellByID = function(self, id) SPELLTIP = id end
      TS2[1]:GetScript('OnEnter')(TS2[1])""")
    check(lua.eval("SPELLTIP") is not None, "shipped: hover asks the game for the spell's own tooltip")
    # No shipped list for another class: only what the trainer showed.
    lua.execute("R2F.playerClass = 'MAGE'")
    check(lua.eval("#R2F.Training.All()") == 1, "shipped: a class with no list falls back to the trainer's data")
    # Quest spells: on the tab, never in the train-now count; race-bound ones only for that race.
    lua.execute("""R2F.playerClass = 'PRIEST' KNOWN = {} R2FCharDB.training.spells = {}
      UnitRace = function() return 'Dwarf', 'Dwarf', 3 end
      R2F.TrainingData = { PRIEST = { { 1, 10, 1, 100, 'Sold' }, { 13908, 10, 1, 0, 'Desperate Prayer', quest = true, races = { 3 } },
        { 2652, 10, 1, 0, 'Touch of Weakness', quest = true, races = { 5 } } } }""")
    check(lua.eval("#R2F.Training.All()") == 2, "quest: another race's spell is left out")
    check(lua.eval("#({R2F.Training.Upcoming(20)})[1]") == 2, "quest: listed on the Training tab")
    check(lua.eval("#R2F.Training.Status(20)") == 1 and lua.eval("#R2F.Training.NewAt(9, 10)") == 1,
          "quest: not counted as something to train")
    check(lua.eval("R2F.Training.All()[2].quest") is True and lua.eval("R2F.Training.All()[2].estimate") is False,
          "quest: marked, with no estimated price")


def install_item_stubs(lua):
    """Fake item info keyed by 'item:<id>' links (the Plan tab asks for items by link): stats, equip location, worn gear."""
    lua.execute("""
      TEST.gsItems = TEST.gsItems or {}
      TEST.worn = TEST.worn or {}
      TEST.requested = {}
      GetItemStats = function(link) local it = TEST.gsItems[link] return it and it.stats end
      GetItemInfoInstant = function(x)
        local it = TEST.gsItems[type(x) == 'number' and ('item:' .. x) or x]
        if it then return 1, '', '', it.loc, '', it.cls, it.sub end
      end
      GetInventoryItemLink = function(unit, slot) return TEST.worn[slot] end
      C_Item = C_Item or {}
      C_Item.RequestLoadItemDataByID = function(id) TEST.requested[#TEST.requested + 1] = id end
    """)



def test_bizme_fmb():
    """BiZMe! Phase 1: the ForeverMyBIS adapter (detect, version gate, guarded reads, read only) and the effort
    ranking (docs/plans/bizme-tab-plan.md), against tests/fmb_sample.lua (FMB 0.2.75's shapes)."""
    sample = os.path.join(HERE, "fmb_sample.lua").replace("\\", "/")
    lua = new_runtime(True)
    lua.execute("TEST.reset()")
    lua.execute('assert(loadfile("%s"))()' % sample)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    detect = lua.eval("function() local s, v = R2F.Fmb.Detect() return s, v end")
    # without FMB
    check(detect()[0] == "missing", "bizme: no FMB global and not installed -> missing")
    lua.execute("C_AddOns.GetAddOnInfo = function(n) if n == 'ForeverMyBis' then return 'ForeverMyBis', 'ForeverMyBIS', '', false, 'DISABLED' end end")
    check(detect()[0] == "disabled", "bizme: installed but not loaded -> disabled")
    check(lua.eval("R2F.BiZMe.Build().status") == "disabled", "bizme: Build reports disabled, no list")
    lua.execute("C_AddOns.GetAddOnInfo = nil")
    # with FMB
    lua.execute("FMB_SAMPLE()")
    s, v = detect()
    check(s == "ok" and v == "0.2.75", "bizme: FMB 0.2.75 detected as ok")
    check(lua.eval("R2F.Fmb.MajorMinor('0.2.75')") == "0.2" and lua.eval("R2F.Fmb.MajorMinor('x')") is None,
          "bizme: major.minor parse")
    lua.execute("ForeverMyBis.VERSION = '0.3.0'")
    check(detect()[0] == "unsupported", "bizme: an unknown FMB version -> unsupported")
    lua.execute("ForeverMyBis.VERSION = '0.2.75'; local i = ForeverMyBis.items; ForeverMyBis.items = nil; _ITEMS = i")
    check(detect()[0] == "unsupported", "bizme: a missing data table -> unsupported")
    lua.execute("ForeverMyBis.items = _ITEMS")
    # read only: any new key in FMB's tables is an error
    lua.execute("""
      local function lock(t) setmetatable(t, { __newindex = function(_, k) error('BiZMe wrote into FMB: ' .. tostring(k)) end }) end
      lock(ForeverMyBis); lock(ForeverMyBis.items); lock(ForeverMyBis.state); lock(ForeverMyBis.dungeons)
      C_Map = C_Map or {}
      C_Map.GetBestMapForUnit = function() return 1435 end
      C_QuestLog = C_QuestLog or {}
      C_QuestLog.IsQuestFlaggedCompleted = function(q) return false end
      GetMoney = function() return 1000000 end
    """)
    lua.execute("R = R2F.BiZMe.Build(); BY = {} for _, s in ipairs(R.slots or {}) do BY[s.key] = s end")
    check(lua.eval("R.status") == "ok" and lua.eval("#R.slots") == 6, "bizme: Build ranks every FMB slot")
    check(lua.eval("ForeverMyBis.calls[1][1]") == "druid-feral" and lua.eval("ForeverMyBis.calls[1][4]") == 48,
          "bizme: FMB asked with its own spec and the player's level")
    check(lua.eval("R.ctx.specSource") == "talents", "bizme: the spec source is kept for the header")
    check(lua.eval("BY.head.suggestion.id") == 90004 and lua.eval("BY.head.suggestion.tier") == 1,
          "bizme: head -> the quest whose giver is in my zone (tier 1) beats better-ranked harder items")
    check(lua.eval("#BY.head.rows") == 2 and lua.eval("BY.head.rows[2].id") == 90003 and lua.eval("BY.head.rows[2].tier") == 2,
          "bizme: head -> dungeon quest next; raid, rep and too-high items hidden; worse than worn left out")
    check(lua.eval("BY.head.best") == 90001, "bizme: FMB's best stays as the reference line, even when hidden")
    check(lua.eval("BY.wrist.suggestion.id") == 10800 and lua.eval("BY.wrist.suggestion.tier") == 3,
          "bizme: wrist -> Sunken Temple drop is tier 3")
    check(lua.eval("BY.back.done") is True and lua.eval("#BY.back.rows") == 0, "bizme: back -> wearing FMB's best, nothing to do")
    check(lua.eval("BY.hands.suggestion.id") == 90007 and lua.eval("BY.hands.suggestion.tier") == 5,
          "bizme: hands -> without prices a BoE world drop is 'other' (tier 5), FMB order inside the tier")
    check(lua.eval("#BY.trinket1.rows") == 0, "bizme: trinket1 -> other-faction pick left out, worse than worn dropped")
    check(lua.eval("BY.trinket2.suggestion.id") == 90008 and lua.eval("BY.trinket2.suggestion.tier") == 0,
          "bizme: trinket2 -> skips the trinket worn in the other slot; an item in the bags is tier 0")
    # quests: in the log counts anywhere, a done quest does not count
    lua.execute("C_Map.GetBestMapForUnit = function() return 1 end")
    check(lua.eval("R2F.BiZMe.Build().slots[1].suggestion.id") == 90003, "bizme: giver elsewhere -> the dungeon quest wins")
    lua.execute("C_QuestLog.GetNumQuestLogEntries = function() return 2 end;"
                "C_QuestLog.GetInfo = function(i) if i == 1 then return { isHeader = true } end return { questID = 9004 } end")
    check(lua.eval("R2F.BiZMe.Build().slots[1].suggestion.id") == 90004, "bizme: quest in the log -> on route anywhere")
    lua.execute("C_QuestLog.GetNumQuestLogEntries = function() return 0 end;"
                "C_Map.GetBestMapForUnit = function() return 1435 end;"
                "C_QuestLog.IsQuestFlaggedCompleted = function(q) return q == 9004 or q == 9003 end")
    check(lua.eval("R2F.BiZMe.Build().slots[1].suggestion") is None, "bizme: done quests are not suggested")
    # cheap AH: both caps
    lua.execute("C_QuestLog.IsQuestFlaggedCompleted = function() return false end;"
                "R2F.BiZMe.Price = function(id) if id == 90007 then return 50000 end end")
    lua.execute("R = R2F.BiZMe.Build()")
    check(lua.eval("R.slots[4].suggestion.tier") == 4 and lua.eval("R.slots[4].suggestion.src.unaffordable") is False,
          "bizme: a 5g BoE with 100g carried is cheap AH (tier 4)")
    lua.execute("GetMoney = function() return 100000 end; R = R2F.BiZMe.Build()")
    check(lua.eval("R.slots[4].suggestion.src.unaffordable") is True, "bizme: 5g with 10g carried -> greyed (over 25%)")
    verdict = lua.eval("function(p, m) return R2F.BiZMe.AhVerdict(p, { money = m }) end")
    check(verdict(100001, 10 ** 9) is None and verdict(None, 10 ** 9) is None and verdict(100000, 400000) == "cheap",
          "bizme: over the 10g cap or no price -> not AH; exactly 25% is still cheap")
    lua.execute("R2F.BiZMe.Price = function() return nil end")
    # combat and a throwing FMB
    lua.execute("TEST.combat = true")
    check(lua.eval("R2F.BiZMe.Build().status") == "combat", "bizme: refuses in combat")
    lua.execute("TEST.combat = false")
    lua.execute("rawset(ForeverMyBis, 'SlotEntry', function() error('boom') end)")
    check(lua.eval("R2F.BiZMe.Build().status") == "unsupported", "bizme: an FMB error turns the tab unsupported, no error")
    check("boom" in (lua.eval("R2F.Fmb.Broken()") or ""), "bizme: the reason is kept for debug")
    check(detect()[0] == "unsupported", "bizme: stays unsupported for the session")



def test_bizme_tab():
    """BiZMe! Phase 2: the tab. Empty states without FMB, one row per slot with FMB, filters, Pin -> the arrow."""
    sample = os.path.join(HERE, "fmb_sample.lua").replace("\\", "/")
    lua = new_runtime(True)
    lua.execute("TEST.reset()")
    lua.execute('assert(loadfile("%s"))()' % sample)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("R2F.MainWindow.Show('bizme')")
    check(lua.eval("R2F.MainWindow.CurrentTab()") == "bizme", "bizme tab: opens")
    check(lua.eval("R2F.MainWindow.Title()") == "Road to Forever: BiZMe!", "bizme tab: title")
    check(lua.eval("R2F.BiZMeTab.Last().status") == "missing", "bizme tab: without FMB -> missing")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.BIZME_MISSING and f.__shown ~= false", "MISS")
    check(lua.eval("#MISS") == 1, "bizme tab: says 'Install ForeverMyBIS to use this tab'")
    lua.execute("""
      FMB_SAMPLE()
      C_Map = C_Map or {}; C_Map.GetBestMapForUnit = function() return 1435 end
      C_QuestLog = C_QuestLog or {}; C_QuestLog.IsQuestFlaggedCompleted = function() return false end
      GetMoney = function() return 1000000 end
      NAVCALLS = {}
      R2F.Nav.SetTarget = function(m, x, y, label) NAVCALLS[#NAVCALLS + 1] = { m, x, y, label } return true end
    """)
    lua.execute("R2F.BiZMeTab.Refresh()")
    check(lua.eval("R2F.BiZMeTab.Last().status") == "ok", "bizme tab: with FMB -> ok")
    find_frames(lua, "f.__kind == 'Button' and f.r2fRow ~= nil and f.__shown ~= false", "BROWS")
    check(lua.eval("#BROWS") == 4, "bizme tab: a suggestion on the four slots that have one")
    find_frames(lua, "f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:find(\"FMB's best for this slot\")", "BEST")
    check(lua.eval("#BEST") >= 5, "bizme tab: the reference line on every slot that has an FMB best")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.BIZME_DONE", "DONE")
    check(lua.eval("#DONE") == 1, "bizme tab: back says you wear FMB's best")
    lua.execute("HEAD = nil for _, b in ipairs(BROWS) do if b.r2fRow.id == 90004 then HEAD = b end end")
    check(lua.eval("HEAD ~= nil and HEAD.pin.r2fTarget ~= nil") is True, "bizme tab: the route quest row can be pinned")
    lua.execute("HEAD.pin:Click()")
    check(lua.eval("#NAVCALLS") == 1 and lua.eval("NAVCALLS[1][1]") == 1435 and lua.eval("NAVCALLS[1][4]") == "Someone",
          "bizme tab: Pin points the arrow at the quest giver")
    lua.execute("TEST.combat = true; HEAD.pin:Click(); TEST.combat = false")
    check(lua.eval("#NAVCALLS") == 1, "bizme tab: Pin refuses in combat")
    lua.execute("""
      local tab = R2F.BiZMeTab
      local before = tab.Last()
      TEST.combat = true; tab.Request(); TEST.combat = false
      BIZ_KEPT = tab.Last() == before and before.status == "ok"
    """)
    check(lua.eval("BIZ_KEPT") is True, "bizme tab: an event in combat keeps the list (no swap to the combat line)")
    # item links: Shift-click -> chat, Ctrl-click -> dressing room, the "FMB's best" line too
    lua.execute("""
      C_Item = C_Item or {}
      C_Item.GetItemInfo = function(id) if id == 90004 or id == 90001 then return 'Helm ' .. id, '|Hitem:' .. id .. '|h[Helm]|h' end end
      DRESSED = nil; DressUpItemLink = function(l) DRESSED = l end
      IsModifiedClick = nil
      CTRL = false; IsControlKeyDown = function() return CTRL end
      TEST.chatInsert = nil
    """)
    lua.execute("TEST.shift = true; HEAD:Click(); TEST.shift = false")
    check(lua.eval("TEST.chatInsert") == "|Hitem:90004|h[Helm]|h", "bizme link: Shift-click puts the item link in chat")
    lua.execute("TEST.chatInsert = nil; HEAD:Click()")
    check(lua.eval("TEST.chatInsert") is None and lua.eval("DRESSED") is None, "bizme link: a plain click does nothing")
    lua.execute("CTRL = true; HEAD:Click(); CTRL = false")
    check(lua.eval("DRESSED") == "|Hitem:90004|h[Helm]|h", "bizme link: Ctrl-click tries it on")
    lua.execute("TEST.shift = true; HEAD.bestHit:Click(); TEST.shift = false")
    check(lua.eval("TEST.chatInsert") == "|Hitem:90001|h[Helm]|h", "bizme link: Shift-click on the FMB's best line links that item")
    check(lua.eval("R2F.BiZMeTab.ItemClick(12345, nil)") is False, "bizme link: no modifier -> not handled")
    lua.execute("TEST.shift = true; OK_ = R2F.BiZMeTab.ItemClick(12345, nil); TEST.shift = false")
    check(lua.eval("OK_") is True and lua.eval("TEST.chatInsert") == "|Hitem:90001|h[Helm]|h",
          "bizme link: an item the game has not loaded yet is not linked (a chat note instead)")
    lua.execute("R2F.BiZMeTab.SetFilter('quest', false); R2F.BiZMeTab.Refresh()")
    check(lua.eval("R2F.BiZMe.Pick(R2F.BiZMeTab.Last().slots[1], { quest = false })") is None,
          "bizme tab: quests off -> the head slot has nothing left")
    lua.execute("R2F.BiZMeTab.SetFilter('quest', true)")
    lua.execute("ForeverMyBis.VERSION = '9.0.0'; R2F.BiZMeTab.Refresh()")
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.BIZME_UNSUPPORTED and f.__shown ~= false", "UNS")
    check(lua.eval("#UNS") == 1, "bizme tab: an unknown FMB version says 'not supported yet'")



def test_bizme_route():
    """BiZMe! Phase 3: why a quest is on your route (log / zone), the carry rule (FMB drops it soon -> sorts last),
    and two rings or trinkets never suggesting the same item."""
    sample = os.path.join(HERE, "fmb_sample.lua").replace("\\", "/")
    lua = new_runtime(True)
    lua.execute("TEST.reset()")
    lua.execute('assert(loadfile("%s"))()' % sample)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    lua.execute("""
      FMB_SAMPLE()
      C_Map = C_Map or {}; C_Map.GetBestMapForUnit = function() return 1435 end
      C_QuestLog = C_QuestLog or {}; C_QuestLog.IsQuestFlaggedCompleted = function() return false end
      C_QuestLog.GetNumQuestLogEntries = function() return 0 end
      GetMoney = function() return 1000000 end
    """)
    lua.execute("R = R2F.BiZMe.Build()")
    check(lua.eval("R.slots[1].suggestion.src.why") == "zone", "bizme route: giver in my zone -> why = zone")
    check(lua.eval("R.slots[1].suggestion.shortLived") is None, "bizme route: no later lists -> nothing short-lived")
    lua.execute("C_QuestLog.GetNumQuestLogEntries = function() return 1 end;"
                "C_QuestLog.GetInfo = function() return { questID = 9004 } end")
    check(lua.eval("R2F.BiZMe.Build().slots[1].suggestion.src.why") == "log", "bizme route: quest in the log -> why = log")
    lua.execute("C_QuestLog.GetNumQuestLogEntries = function() return 0 end")
    # carry: at 53 (48 + CARRY_ROUTE) FMB's head list no longer has the route quest helm
    lua.execute("ForeverMyBis.future = { [53] = { head = { p = 90001, c = { { 90001, 40 }, { 90003, 25 } } } } }")
    lua.execute("R = R2F.BiZMe.Build()")
    check(lua.eval("R.slots[1].suggestion.id") == 90004 and lua.eval("R.slots[1].suggestion.shortLived") is True
          and lua.eval("R.slots[1].suggestion.until_") == 53,
          "bizme carry: a route quest FMB drops within 5 levels is marked, but easier still wins over a harder tier")
    lua.execute("""
      CR = { rows = { { id = 1, tier = 3, rank = 1 }, { id = 2, tier = 3, rank = 2 }, { id = 3, tier = 2, rank = 3 } } }
      R2F.BiZMe.ApplyCarry(CR, 30, 60, function(at) return { [2] = true, [3] = true } end)
    """)
    check(lua.eval("CR.rows[1].id") == 3 and lua.eval("CR.rows[2].id") == 2 and lua.eval("CR.rows[3].id") == 1
          and lua.eval("CR.rows[3].shortLived") is True,
          "bizme carry: inside a tier the item FMB keeps longer comes first; tiers stay in order")
    calls = lua.eval("(function() local n = 0 for _, c in ipairs(ForeverMyBis.calls) do if c[4] == 58 then n = n + 1 end end return n end)()")
    check(calls > 0, "bizme carry: trips (dungeon, group quest) look 10 levels ahead")
    lua.execute("ForeverMyBis.state.level = 59; ForeverMyBis.calls = {}; R = R2F.BiZMe.Build()")
    over = lua.eval("(function() for _, c in ipairs(ForeverMyBis.calls) do if c[4] > 60 then return true end end return false end)()")
    check(over is False, "bizme carry: never looks past the level cap")
    lua.execute("ForeverMyBis.state.level = 48; ForeverMyBis.future = nil")
    # pairs: both trinket slots would suggest the bag trinket; the second takes its next row
    lua.execute("ForeverMyBis.worn.trinket1 = nil")
    lua.execute("R2F.MainWindow.Show('bizme'); R2F.BiZMeTab.Refresh()")
    find_frames(lua, "f.__kind == 'Button' and f.r2fRow ~= nil and f.__shown ~= false", "BROWS")
    ids = lua.eval("(function() local t = {} for _, b in ipairs(BROWS) do t[#t + 1] = b.r2fRow.id end return table.concat(t, ',') end)()")
    check(ids.split(",").count("90008") == 1 and "744" in ids.split(","), "bizme pairs: one bag trinket, the other slot shows the next item (%s)" % ids)
    find_frames(lua, "f.__kind == 'FontString' and f.__text == R2F.L.BIZME_CHIP_ROUTE", "CHIPS")
    check(lua.eval("#CHIPS") == 1, "bizme route: the chip says On your route")



def test_bizme_prices():
    """BiZMe! Phase 4: the dated AHledger price table (PriceData.lua), the market by region and faction, the two caps
    as settings, the price line on the tab (AHledger credit)."""
    sample = os.path.join(HERE, "fmb_sample.lua").replace("\\", "/")
    lua = new_runtime(True)
    lua.execute("TEST.reset()")
    lua.execute('assert(loadfile("%s"))()' % sample)
    T = lua.eval("TEST")
    T.fire("ADDON_LOADED", "RoadToForever")
    T.fire("PLAYER_LOGIN")
    shipped = lua.eval("type(R2F.PriceData) == 'table' and type(R2F.PriceData.markets) == 'table' and type(R2F.PriceData.date) == 'string'")
    check(shipped is True, "bizme prices: PriceData.lua ships a dated table")
    check(lua.eval("R2F.PriceData.markets['eu.alliance'] ~= nil and R2F.PriceData.markets['us.horde'] ~= nil") is True,
          "bizme prices: EU and US markets for both factions")
    check(lua.eval("R2F.BiZMe.MarketKey(3, 'alliance')") == "eu.alliance" and lua.eval("R2F.BiZMe.MarketKey(1, 'horde')") == "us.horde"
          and lua.eval("R2F.BiZMe.MarketKey(2, 'horde')") is None, "bizme prices: market key from region and faction")
    check(lua.eval("R2FDB.settings.bizmeAhCap") == 10 and lua.eval("R2FDB.settings.bizmeAhShare") == 25,
          "bizme prices: caps default to 10 gold and 25%")
    lua.execute("""
      FMB_SAMPLE()
      C_Map = C_Map or {}; C_Map.GetBestMapForUnit = function() return 1435 end
      C_QuestLog = C_QuestLog or {}; C_QuestLog.IsQuestFlaggedCompleted = function() return false end
      GetMoney = function() return 1000000 end
      GetCurrentRegion = function() return 3 end
      UnitFactionGroup = function() return 'Alliance', 'Alliance' end
      R2F.PriceData = { date = '2026-12-10', markets = {
        ['eu.alliance'] = { label = 'Normal Alliance EU', p = { [90007] = 50000 } },
        ['eu.horde'] = { label = 'Normal Horde EU', p = { [90007] = 999 } } } }
    """)
    check(lua.eval("R2F.BiZMe.Price(90007)") == 50000, "bizme prices: my region and faction's price")
    lua.execute("""
      local keep = R2F.PriceData
      R2F.PriceData = { date = '2026-12-10', markets = { ['eu.alliance'] = keep.markets['eu.alliance'],
        ['eu.horde'] = keep.markets['eu.horde'], ['us.alliance'] = { label = 'x', p = {} } } }
      R2F.BiZMe.KeepOwnMarket()
      local n = 0; for _ in pairs(R2F.PriceData.markets) do n = n + 1 end
      BIZ_PRUNED = n == 1 and R2F.BiZMe.Price(90007) == 50000
      local saved = GetCurrentRegion; GetCurrentRegion = function() return 2 end
      R2F.PriceData.markets['eu.horde'] = keep.markets['eu.horde']
      R2F.BiZMe.KeepOwnMarket()
      n = 0; for _ in pairs(R2F.PriceData.markets) do n = n + 1 end
      BIZ_UNKNOWN_KEPT = n == 2
      GetCurrentRegion = saved
      R2F.PriceData = keep
    """)
    check(lua.eval("BIZ_PRUNED") is True, "bizme prices: login keeps only my market, its prices still read")
    check(lua.eval("BIZ_UNKNOWN_KEPT") is True, "bizme prices: an unknown region keeps every market")
    lua.execute("UnitFactionGroup = function() return 'Horde', 'Horde' end")
    check(lua.eval("R2F.BiZMe.Price(90007)") == 999, "bizme prices: the other faction reads its own market")
    lua.execute("UnitFactionGroup = function() return 'Alliance', 'Alliance' end; GetCurrentRegion = function() return 2 end")
    check(lua.eval("R2F.BiZMe.Price(90007)") is None and lua.eval("R2F.BiZMe.PriceInfo()") is None,
          "bizme prices: no market for other regions")
    lua.execute("GetCurrentRegion = function() return 3 end")
    lua.execute("R = R2F.BiZMe.Build()")
    check(lua.eval("R.slots[4].suggestion.id") == 90007 and lua.eval("R.slots[4].suggestion.tier") == 4,
          "bizme prices: a 5g BoE from the table is cheap AH")
    lua.execute("R2FDB.settings.bizmeAhCap = 4; R = R2F.BiZMe.Build()")
    check(lua.eval("R.slots[4].suggestion.tier") == 5, "bizme prices: over the gold cap -> not AH")
    lua.execute("R2FDB.settings.bizmeAhCap = 10; GetMoney = function() return 100000 end; R = R2F.BiZMe.Build()")
    check(lua.eval("R.slots[4].suggestion.src.unaffordable") is True, "bizme prices: over 25% of 10g carried -> greyed")
    lua.execute("R2FDB.settings.bizmeAhShare = 50; R = R2F.BiZMe.Build()")
    check(lua.eval("R.slots[4].suggestion.src.unaffordable") is False, "bizme prices: share 50% -> 5g of 10g is fine")
    check(lua.eval("R2F.BiZMe.DaysBetween('2026-11-01', '2026-12-10')") == 39, "bizme prices: day count")
    lua.execute("date = date or os.date; R2F.PriceData.date = '2026-01-01'")
    check(lua.eval("R2F.BiZMe.PriceInfo().stale") is True, "bizme prices: a table older than 30 days is stale")
    lua.execute("R2F.PriceData.date = date('%Y-%m-%d')")
    check(lua.eval("R2F.BiZMe.PriceInfo().stale") is False and lua.eval("R2F.BiZMe.PriceInfo().label") == "Normal Alliance EU",
          "bizme prices: today's table is fresh, with its market label")
    lua.execute("R2F.MainWindow.Show('bizme'); R2F.BiZMeTab.Refresh()")
    find_frames(lua, "f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:find('Prices from AHledger')", "AHL")
    check(lua.eval("#AHL") == 1, "bizme prices: the tab credits AHledger with market and date")
    find_frames(lua, "f.__kind == 'FontString' and type(f.__text) == 'string' and f.__text:find('at most 10 gold')", "CAP")
    check(lua.eval("#CAP") == 1, "bizme prices: the gold cap slider says its value")
    # settings are clamped on load
    lua.execute("R2FDB.settings.bizmeAhCap = 5000; R2FDB.settings.bizmeAhShare = 2; R2F.Library.Init()")
    check(lua.eval("R2FDB.settings.bizmeAhCap") == 100 and lua.eval("R2FDB.settings.bizmeAhShare") == 5,
          "bizme prices: caps clamped to 1-100 gold and 5-100%")


if __name__ == "__main__":
    main()

