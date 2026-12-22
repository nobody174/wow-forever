-- Library.lua: SavedVariables access, ids, hashes.
--
-- R2FDB (account) holds the macro library: every imported macro of every
-- class, keyed by its stable id "<CLASS>/<short>". No slot limit here;
-- real macros are only made when one is dragged out (Macros.lua).
-- R2FCharDB (per character) records the real macros this addon created in
-- character slots; account-slot ones are in R2FDB.createdAccount. It also
-- holds the per-character "Changed" markers (R2FCharDB.changed).

local _, R2F = ...

local Library = {}
R2F.Library = Library

-- Shared output helpers. Calling AddMessage on Blizzard's frames is a plain
-- method call (no hook, no taint); errors go to UIErrorsFrame in red.
function R2F.Print(msg)
  if DEFAULT_CHAT_FRAME then DEFAULT_CHAT_FRAME:AddMessage(R2F.L.CHAT_PREFIX .. msg) end
end

-- For the UI's combat state (greyed-out buttons, "In combat"). WoW quirk:
-- InCombatLockdown() still returns false while PLAYER_REGEN_DISABLED is being
-- handled (the lockdown starts right after), so Core.lua also keeps a flag
-- from the events. Real macro writes check InCombatLockdown() itself, which
-- is what the game enforces.
function R2F.InCombat()
  return R2F.inCombat or InCombatLockdown()
end

function R2F.Error(msg)
  if UIErrorsFrame then
    UIErrorsFrame:AddMessage(msg, 1.0, 0.1, 0.1, 1.0)
  else
    R2F.Print(msg)
  end
end

local DB_VERSION = 2

local DAY = 86400

-- Section order per class, mirroring data.py. The import string only
-- carries section names, not their order, so the tabs are sorted by
-- this table; unknown sections (added on the site later) follow in the order
-- they were first imported. addon/tests/run_tests.py checks this table against
-- data.py so it can't silently drift.
Library.SECTION_ORDER = {
  ANY     = { "Universal" },
  PRIEST  = { "General", "Discipline", "Holy", "Shadow" },
  WARLOCK = { "General", "Affliction", "Demonology", "Destruction" },
  MAGE    = { "General", "Arcane", "Fire", "Frost" },
  ROGUE   = { "General", "Assassination", "Combat", "Subtlety" },
  DRUID   = { "General", "Balance", "Feral", "Restoration" },
  SHAMAN  = { "General", "Elemental", "Enhancement", "Restoration" },
  HUNTER  = { "General", "Beast Mastery", "Marksmanship", "Survival" },
  PALADIN = { "General", "Holy", "Protection", "Retribution" },
  WARRIOR = { "General", "Arms", "Fury", "Protection" },
}

-- Group order inside a section = data.py's ORDER (build.py). Same drift check.
Library.GROUP_ORDER = {
  "Damage / offensive", "Mouseover healing / utility", "Cleanse / dispel",
  "Wand / auto-attack", "Buffs", "Panic / defensive", "Targeting helpers",
  "Class QoL", "Focus", "Misc / UI",
}

-- Every class token UnitClass can return in a Classic client, plus ANY for
-- Universal (7: "class is a known token or ANY").
Library.KNOWN_CLASSES = {
  ANY = true, WARRIOR = true, PALADIN = true, HUNTER = true, ROGUE = true,
  PRIEST = true, SHAMAN = true, MAGE = true, WARLOCK = true, DRUID = true,
}

local GROUP_RANK = {}
for i, g in ipairs(Library.GROUP_ORDER) do GROUP_RANK[g] = i end

-- djb2 over the bytes, as 8 hex digits. Used to tell "the macro is exactly
-- what we wrote" from "the player edited it". Lua 5.1 has no bit ops,
-- so the 32-bit wrap is done with % 2^32; h * 33 + 255 stays below 2^53.
function Library.Hash(s)
  local h = 5381
  for i = 1, #s do
    h = (h * 33 + s:byte(i)) % 4294967296
  end
  return string.format("%08x", h)
end

-- ADDON_LOADED (own name): SavedVariables are loaded by now. Create missing
-- tables and migrate older layouts. Never wipe data we don't understand.
-- The ranges of the window's size and background opacity (the sliders on the settings page).
Library.SCALE_MIN, Library.SCALE_MAX, Library.ALPHA_MIN = 0.7, 1.3, 0.7

-- Where each reminder starts on a NEW install (UIParent units from the screen centre): a centred row below the character
-- (y -140, 52 apart, classes that never meet share a slot) and the Shaman procs stacked above the centre. Only a fresh
-- install gets these; a saved position is never moved. "Reset positions" in the HUD edit mode uses the same table.
local HUD_Y, HUD_STEP = -140, 52
local HUD_SLOT = { stance = 0, aspect = 0, imbue = 0, seal = 0, sliceanddice = 0, pet = 1, ammo = 2, repair = 3,
  rested = 4, tracking = 5, buffs = 6, walkonair = 7, wellfed = 8 }
local HUD_FIXED = { maelstrom = { 0, 190 }, clearcasting = { 0, 120 } }
function Library.HudPos(key)
  if HUD_FIXED[key] then return HUD_FIXED[key][1], HUD_FIXED[key][2] end
  if HUD_SLOT[key] then return (HUD_SLOT[key] - 4) * HUD_STEP, HUD_Y end
end

-- A new install: every reminder off and locked, every sound off, the pieces in their places. The ordinary defaults below
-- keep whatever is already there, so this has to run first and only when there is no saved data at all.
local function seedHud(db)
  local function piece(key)
    local x, y = Library.HudPos(key)
    return { shown = false, lock = true, x = x, y = y }
  end
  for _, key in ipairs({ "stance", "aspect", "imbue", "pet", "ammo", "repair", "rested", "tracking", "buffs", "maelstrom",
    "clearcasting" }) do
    db[key] = piece(key)
  end
  db.maelstrom.sound = false
  db.clearcasting.sound = false
  db.nav = { y = 260 }   -- the arrow sits well inside the screen (the old 369 touched the top edge at UI scale 1.0)
  db.timers = {}
  for _, key in ipairs({ "walkonair", "wellfed", "seal", "sliceanddice" }) do db.timers[key] = piece(key) end
  db.banner = { shown = false, lock = true }
end

-- The honor tracker's saved data (Honor.lua), per character: every field present and the right type.
local function honorDefaults(cdb)
  if type(cdb.honor) ~= "table" then cdb.honor = {} end
  local h = cdb.honor
  if type(h.earned) ~= "number" then h.earned = 0 end
  if type(h.week) ~= "table" then h.week = { id = 0, honor = 0, rp = 0 } end
  if type(h.today) ~= "table" then h.today = { day = "", honor = 0, rp = 0 } end
  if type(h.src) ~= "table" then h.src = {} end
  for _, key in ipairs({ "matchHonor", "worldHonor", "questHonor", "otherHonor", "matchRp", "questRp", "otherRp" }) do
    if type(h.src[key]) ~= "number" then h.src[key] = 0 end
  end
  for _, key in ipairs({ "perBG", "log", "changes", "last" }) do
    if type(h[key]) ~= "table" then h[key] = {} end
  end
  if type(h.current) ~= "table" then h.current = nil end
end

function Library.InitHonor()
  honorDefaults(Library.cdb)
end

function Library.Init()
  local fresh = type(_G.R2FDB) ~= "table"
  local db = _G.R2FDB
  if type(db) ~= "table" then db = {} end
  if fresh then seedHud(db) end
  -- Migrations. 2: the loot/vendor recorder (0.67 to 0.90) and the Mr.BiZ probes were retired and nothing reads them; the
  -- parked code is in git tag archive/mr-biz. Everything else in the file is kept.
  if (tonumber(db.version) or 1) < 2 then
    db.recorder, db.bizQuality, db.bizProbe = nil, nil, nil
  end
  db.version = DB_VERSION
  -- /r2f debug talentdump output is meant to be sent once: a week after it was taken it is dropped.
  if type(db.talentDump) == "table" then
    local now = time and time() or 0
    for class, dump in pairs(db.talentDump) do
      if type(dump) ~= "table" or type(dump.time) ~= "number" or now - dump.time > 7 * DAY then db.talentDump[class] = nil end
    end
    if next(db.talentDump) == nil then db.talentDump = nil end
  end
  if type(db.library) ~= "table" then db.library = {} end
  if type(db.settings) ~= "table" then db.settings = {} end
  if type(db.createdAccount) ~= "table" then db.createdAccount = {} end
  if type(db.sectionSeen) ~= "table" then db.sectionSeen = {} end
  -- LibDBIcon's own format. Minimap.lua reads it for our own
  -- button, or hands it to LibDBIcon:Register as-is when another addon has
  -- loaded LibDBIcon. Settings writes hide/lock, so fill each field
  -- separately rather than only when the whole table is missing.
  if type(db.minimap) ~= "table" then db.minimap = {} end
  local mm = db.minimap
  if type(mm.hide) ~= "boolean" then mm.hide = false end
  if type(mm.lock) ~= "boolean" then mm.lock = false end
  if type(mm.minimapPos) ~= "number" then mm.minimapPos = 270 end
  -- Warrior stance indicator (Stance.lua).
  if type(db.stance) ~= "table" then db.stance = {} end
  local st = db.stance
  if type(st.shown) ~= "boolean" then st.shown = false end
  if type(st.lock) ~= "boolean" then st.lock = true end
  if type(st.scale) ~= "number" or st.scale < 0.5 or st.scale > 3 then st.scale = 1.25 end
  if type(st.x) ~= "number" then st.x = -2 end
  if type(st.y) ~= "number" then st.y = 498 end
  -- Reminder defaults below are all OFF (shown and sound): a missing key means the feature is new to this profile,
  -- never that the player chose it. Keys already saved are never touched.
  -- Gameplay features (Gameplay.lua): one true / false per feature, all OFF until ticked.
  if type(db.gameplay) ~= "table" then db.gameplay = {} end
  for _, key in ipairs({ "ankhs", "repair", "sellgray", "duels", "errorfilter", "xpbar", "mailalts", "bagslots", "hidebagbar",
    "bagsort", "fastloot",
    "questaccept", "questturnin", "rewardvalue", "copychat", "questzone", "reactalert", "reactlock",
    "reactblizz", "gossipshop", "flighttimer", "rarefinder" }) do
    if type(db.gameplay[key]) ~= "boolean" then db.gameplay[key] = false end
  end
  -- "Arrow to corpse when you die" and "Let other addons use this arrow" (Nav.lua): off until ticked. Only a profile that
  -- never saved the key gets this; a saved true or false stays as it is.
  for _, key in ipairs({ "corpsearrow", "tomtomshim" }) do
    if type(db.gameplay[key]) ~= "boolean" then db.gameplay[key] = false end
  end
  -- The honor tracker replaces the Alterac Valley counter's box on the PvP tab: whoever had that on gets this on once.
  if type(db.gameplay.pvpcount) ~= "boolean" then
    db.gameplay.pvpcount = db.gameplay.avcount == true
    db.gameplay.avcount = false      -- both on would print every Alterac Valley match twice
  end
  -- The 3D arrow (Nav.lua) starts ON; switching it off gives the flat dart.
  if db.gameplay.arrow3d == nil then db.gameplay.arrow3d = true end
  -- Where the floating combat text starts (GameplayExtras.lua): offset from the screen centre, UIParent units.
  if type(db.loadouts) ~= "table" then db.loadouts = {} end
  -- Waypoint arrow position (Nav.lua): offset from the screen centre, UIParent units.
  if type(db.nav) ~= "table" then db.nav = {} end
  if type(db.nav.x) ~= "number" then db.nav.x = -6 end
  if type(db.nav.y) ~= "number" then db.nav.y = 369 end
  if db.nav.size ~= "small" and db.nav.size ~= "medium" and db.nav.size ~= "large" then db.nav.size = "small" end
  -- The arrow's 3D look. Only "gilded" is left (the flat dart is the arrow3d switch off): the cut ones
  -- (dart, arrow, block, needle, plate, slab) and anything unknown become it.
  if db.nav.style ~= "gilded" then db.nav.style = "gilded" end
  if type(db.fct) ~= "table" then db.fct = {} end
  local fc = db.fct
  if type(fc.x) ~= "number" then fc.x = -3 end
  if type(fc.y) ~= "number" then fc.y = 459 end
  if type(fc.scale) ~= "number" or fc.scale < 0.5 or fc.scale > 3 then fc.scale = 1 end
  if type(fc.lock) ~= "boolean" then fc.lock = true end
  if type(fc.textScale) ~= "number" or fc.textScale < 0.5 or fc.textScale > 2.5 then fc.textScale = 1 end
  if fc.outline ~= "none" and fc.outline ~= "thin" and fc.outline ~= "thick" then fc.outline = "thick" end
  -- Tracking reminder (Tracking.lua): any class that has Find Minerals / Herbs / Treasure.
  if type(db.tracking) ~= "table" then db.tracking = {} end
  local tr = db.tracking
  if type(tr.shown) ~= "boolean" then tr.shown = false end
  if type(tr.lock) ~= "boolean" then tr.lock = true end
  if type(tr.scale) ~= "number" or tr.scale < 0.5 or tr.scale > 3 then tr.scale = 1 end
  if type(tr.x) ~= "number" then tr.x = 83 end
  if type(tr.y) ~= "number" then tr.y = 501 end
  for _, kind in ipairs({ "minerals", "herbs", "treasure" }) do
    if type(tr[kind]) ~= "boolean" then tr[kind] = true end
  end
  -- Group buff reminder (Buffs.lua): on, locked (unlock to place it), one switch per buff.
  if type(db.buffs) ~= "table" then db.buffs = {} end
  local bf = db.buffs
  if type(bf.shown) ~= "boolean" then bf.shown = false end
  if type(bf.lock) ~= "boolean" then bf.lock = true end
  if type(bf.scale) ~= "number" or bf.scale < 0.5 or bf.scale > 3 then bf.scale = 1 end
  if type(bf.x) ~= "number" then bf.x = -20 end
  if type(bf.y) ~= "number" then bf.y = 428 end
  for key, default in pairs({ fortitude = true, motw = true, thorns = false, intellect = true, blessing = true,
    spirit = false, shadowprot = false, battleshout = false, trueshot = false,
    strengthearth = false, graceair = false, windfury = false, manaspring = false }) do
    if type(bf[key]) ~= "boolean" then bf[key] = default end
  end
  -- Hunter ammo reminder (Ammo.lua).
  if type(db.ammo) ~= "table" then db.ammo = {} end
  local am = db.ammo
  if type(am.shown) ~= "boolean" then am.shown = false end
  if type(am.lock) ~= "boolean" then am.lock = false end
  if type(am.scale) ~= "number" or am.scale < 0.5 or am.scale > 3 then am.scale = 1 end
  if type(am.x) ~= "number" then am.x = 327 end
  if type(am.y) ~= "number" then am.y = 550 end
  if type(am.threshold) ~= "number" or am.threshold < 50 or am.threshold > 1000 then am.threshold = 200 end
  -- Upkeep reminders in battlegrounds (Reminders.Quiet): off.
  if type(db.remindersInBG) ~= "boolean" then db.remindersInBG = false end
  -- Repair reminder (Repair.lua).
  if type(db.repair) ~= "table" then db.repair = {} end
  local rp = db.repair
  if type(rp.shown) ~= "boolean" then rp.shown = false end
  if type(rp.lock) ~= "boolean" then rp.lock = false end
  if type(rp.scale) ~= "number" or rp.scale < 0.5 or rp.scale > 3 then rp.scale = 1 end
  if type(rp.x) ~= "number" then rp.x = 387 end
  if type(rp.y) ~= "number" then rp.y = 509 end
  if type(rp.threshold) ~= "number" or rp.threshold < 5 or rp.threshold > 90 then rp.threshold = 25 end
  -- Pet reminder (Pet.lua).
  if type(db.pet) ~= "table" then db.pet = {} end
  local pt = db.pet
  if type(pt.shown) ~= "boolean" then pt.shown = false end
  if type(pt.lock) ~= "boolean" then pt.lock = false end
  if type(pt.scale) ~= "number" or pt.scale < 0.5 or pt.scale > 3 then pt.scale = 1 end
  if type(pt.x) ~= "number" then pt.x = 238 end
  if type(pt.y) ~= "number" then pt.y = 522 end
  -- Aspect reminder (Aspect.lua).
  if type(db.aspect) ~= "table" then db.aspect = {} end
  local ap = db.aspect
  if type(ap.shown) ~= "boolean" then ap.shown = false end
  if type(ap.lock) ~= "boolean" then ap.lock = false end
  if type(ap.scale) ~= "number" or ap.scale < 0.5 or ap.scale > 3 then ap.scale = 1 end
  if type(ap.x) ~= "number" then ap.x = 238 end
  if type(ap.y) ~= "number" then ap.y = 472 end
  -- Maelstrom Weapon warning (Maelstrom.lua).
  if type(db.maelstrom) ~= "table" then db.maelstrom = {} end
  local mw = db.maelstrom
  if type(mw.shown) ~= "boolean" then mw.shown = false end
  if type(mw.lock) ~= "boolean" then mw.lock = true end
  if type(mw.sound) ~= "boolean" then mw.sound = false end
  if type(mw.count) ~= "boolean" then mw.count = true end
  if type(mw.scale) ~= "number" or mw.scale < 0.5 or mw.scale > 3 then mw.scale = 1.5 end
  if type(mw.x) ~= "number" then mw.x = 0 end
  if type(mw.y) ~= "number" then mw.y = 150 end
  -- Clearcasting warning (Clearcasting.lua).
  if type(db.clearcasting) ~= "table" then db.clearcasting = {} end
  local cc = db.clearcasting
  if type(cc.shown) ~= "boolean" then cc.shown = false end
  if type(cc.lock) ~= "boolean" then cc.lock = true end
  if type(cc.sound) ~= "boolean" then cc.sound = false end
  if type(cc.scale) ~= "number" or cc.scale < 0.5 or cc.scale > 3 then cc.scale = 1.2 end
  if type(cc.x) ~= "number" then cc.x = 0 end
  if type(cc.y) ~= "number" then cc.y = 70 end
  -- Imbue reminder (Imbue.lua).
  if type(db.imbue) ~= "table" then db.imbue = {} end
  local ib = db.imbue
  if type(ib.shown) ~= "boolean" then ib.shown = false end
  if type(ib.lock) ~= "boolean" then ib.lock = true end
  if type(ib.scale) ~= "number" or ib.scale < 0.5 or ib.scale > 3 then ib.scale = 1 end
  if type(ib.x) ~= "number" then ib.x = 0 end
  if type(ib.y) ~= "number" then ib.y = 230 end
  db.newerVersion = nil   -- the retired version check (0.97) saved a heard version here
  -- Rested XP reminder (Rested.lua).
  if type(db.rested) ~= "table" then db.rested = {} end
  local rs = db.rested
  if type(rs.shown) ~= "boolean" then rs.shown = false end
  if type(rs.lock) ~= "boolean" then rs.lock = true end
  if type(rs.scale) ~= "number" or rs.scale < 0.5 or rs.scale > 3 then rs.scale = 1 end
  if type(rs.x) ~= "number" then rs.x = 326 end
  if type(rs.y) ~= "number" then rs.y = 552 end
  -- Combat banner (CombatBanner.lua). Off until ticked; y is filled in at login (a hand below the top edge).
  if type(db.banner) ~= "table" then db.banner = {} end
  local bn = db.banner
  if type(bn.shown) ~= "boolean" then bn.shown = (db.gameplay ~= nil and db.gameplay.combatbanner == true) end
  if db.gameplay then db.gameplay.combatbanner = nil end   -- the 0.66.4 switch on the Alerts page moved here
  if type(bn.lock) ~= "boolean" then bn.lock = true end
  if type(bn.scale) ~= "number" or bn.scale < 0.5 or bn.scale > 3 then bn.scale = 1 end
  if type(bn.x) ~= "number" then bn.x = 0 end
  -- Buff countdown reminders (Timers.lua): one table per tracked buff.
  if type(db.timers) ~= "table" then db.timers = {} end
  for key, pos in pairs({ walkonair = { 2, 462 }, wellfed = { 230, 515 }, seal = { -2, 498 }, sliceanddice = { -2, 498 } }) do
    if type(db.timers[key]) ~= "table" then db.timers[key] = {} end
    local tm = db.timers[key]
    if type(tm.shown) ~= "boolean" then tm.shown = false end
    if type(tm.lock) ~= "boolean" then tm.lock = true end
    if type(tm.scale) ~= "number" or tm.scale < 0.5 or tm.scale > 3 then tm.scale = 1.15 end
    if type(tm.x) ~= "number" then tm.x = pos[1] end
    if type(tm.y) ~= "number" then tm.y = pos[2] end
    if type(tm.remindMissing) ~= "boolean" then tm.remindMissing = false end
  end
  local s = db.settings
  -- The window shrank and changed shape (shell revision 2): a saved spot from the old one is dropped, once.
  -- HUD positions are not touched.
  if s.shellRev == nil then
    s.windowPos = nil
    s.shellRev = 2
  end
  if type(s.combatClose) ~= "boolean" then s.combatClose = true end
  if type(s.combatReopen) ~= "boolean" then s.combatReopen = false end
  -- BiZMe!: cheap AH caps (gold, and the share of the gold you carry in percent).
  if type(s.bizmeAhCap) ~= "number" then s.bizmeAhCap = 10 end
  if type(s.bizmeAhShare) ~= "number" then s.bizmeAhShare = 25 end
  s.bizmeAhCap = math.max(1, math.min(100, math.floor(s.bizmeAhCap + 0.5)))
  s.bizmeAhShare = math.max(5, math.min(100, math.floor(s.bizmeAhShare / 5 + 0.5) * 5))
  -- Main window size and opacity (behind the cog).
  -- Size 70 to 130 %, background opacity 70 to 100 %. A choice saved under the older, wider ranges moves to the
  -- nearest end of the new one.
  if type(s.menuScale) ~= "number" then s.menuScale = 1 end
  if type(s.menuAlpha) ~= "number" then s.menuAlpha = 1 end
  s.menuScale = math.max(Library.SCALE_MIN, math.min(Library.SCALE_MAX, s.menuScale))
  s.menuAlpha = math.max(Library.ALPHA_MIN, math.min(1, s.menuAlpha))
  -- Interface sounds (page turns, tab clicks, talent ticks) are off on a new install; a profile that already exists keeps the
  -- sounds it always had. Reduce motion switches the short fades and pulses off.
  if type(s.sounds) ~= "boolean" then s.sounds = not fresh end
  if type(s.reduceMotion) ~= "boolean" then s.reduceMotion = false end
  -- The first-login welcome: only a brand new install gets it, once (Core.lua sets it true when shown).
  if type(s.welcomed) ~= "boolean" then s.welcomed = not fresh end
  -- UI look (Theme.lua). Every save before the Codex look carries "classic" whether the player chose it or not, so a
  -- save without themeRev gets Codex once, and an existing one is told how to go back (Core.lua). A removed or unknown
  -- value is the default look.
  if s.themeRev == nil then
    if s.theme ~= nil then Library.newLookNotice = true end
    s.theme = R2F.Theme.DEFAULT
    s.themeRev = R2F.Theme.REVISION
  end
  s.theme = R2F.Theme.SavedKey(s.theme)
  if s.slotsFirst ~= "character" and s.slotsFirst ~= "account" then s.slotsFirst = "character" end
  -- Talents tab: show build levels as if the Talented legacy perk (+5 points) is on. Display only.
  if type(s.talented) ~= "boolean" then s.talented = true end
  -- The bundled macro set (MacroData.lua) that is installed in the library; Bundle.lua compares it.
  if type(s.bundleVersion) ~= "string" then s.bundleVersion = "" end
  -- Class icons page: which class groups of group buffs are folded open (class token -> true).
  if type(s.hudOpen) ~= "table" then s.hudOpen = {} end
  -- Main window: the tab /r2f reopens. Home on first use.
  -- windowPos (the window's saved spot) is written by UI.Window when moved.
  -- Any tab of the main window (MainWindow.TABS), so a window last left on
  -- Plan / Gameplay / Settings reopens there.
  local TABS = { home = true, macros = true, talents = true, gameplay = true, training = true, pvp = true, options = true }
  if s.lastTab == "setup" or s.lastTab == "settings" then s.lastTab = "options" end   -- both tabs moved to the settings page
  if not TABS[s.lastTab] then s.lastTab = "home" end   -- includes the retired "settings"
  -- The Setup undo data used to live here, account wide (another character could undo it). It cannot be attributed to a
  -- character now, so it is dropped; the per-character copy is R2FCharDB.setupUndo.
  db.setupUndo = nil
  _G.R2FDB = db

  local cdb = _G.R2FCharDB
  if type(cdb) ~= "table" then cdb = {} end
  if type(cdb.created) ~= "table" then cdb.created = {} end
  -- Setup <class> (Setup.lua): what it changed on THIS character (for Undo) and whether it has run here.
  if type(cdb.setupUndo) ~= "table" then cdb.setupUndo = nil end
  if type(cdb.setupDone) ~= "boolean" then cdb.setupDone = nil end
  if type(cdb.changed) ~= "table" then cdb.changed = {} end
  -- Talents tab: the last link previewed on this character,
  -- put back in the link box. Per character because a link is per class.
  if type(cdb.lastTalentLink) ~= "string" then cdb.lastTalentLink = nil end
  if type(cdb.followLink) ~= "string" then cdb.followLink = nil end
  -- Professions: what Professions.lua read from the profession
  -- windows, keyed by profession name. Rebuilt each time a window opens.
  if type(cdb.professions) ~= "table" then cdb.professions = {} end
  -- What the class trainer offers (Training.lua): read each time the trainer window opens.
  if type(cdb.av) ~= "table" then cdb.av = {} end
  for _, key in ipairs({ "wins", "losses", "winRep", "lossRep", "winRepN", "lossRepN" }) do
    if type(cdb.av[key]) ~= "number" then cdb.av[key] = 0 end
  end
  if type(cdb.av.log) ~= "table" then cdb.av.log = {} end
  if type(cdb.av.current) ~= "table" then cdb.av.current = nil end
  honorDefaults(cdb)
  if type(cdb.training) ~= "table" then cdb.training = {} end
  if type(cdb.training.spells) ~= "table" then cdb.training.spells = {} end
  -- Spells the player hid on the Training tab ("name|rank" -> true): out of the page, Home and the minimap alike.
  if type(cdb.training.hidden) ~= "table" then cdb.training.hidden = {} end
  -- Movable bags (Bags.lua): per character, because the bag windows
  -- are placed on THIS character's screen layout.
  if type(cdb.bags) ~= "table" then cdb.bags = {} end
  if type(cdb.bags.movable) ~= "boolean" then cdb.bags.movable = false end
  if type(cdb.bags.lock) ~= "boolean" then cdb.bags.lock = false end
  if type(cdb.bags.bags) ~= "table" then cdb.bags.bags = {} end
  if type(cdb.bags.combined) ~= "table" then cdb.bags.combined = nil end
  _G.R2FCharDB = cdb

  Library.db, Library.cdb = db, cdb
end

function Library.Get(id)
  return Library.db.library[id]
end

-- Remove from library only. A real macro made from it stays (the player may
-- have it on a bar); Tidy up can delete it later because it's still recorded.
-- A later import of the same id finds no library entry, so it counts as
-- "new" again (Import.Diff compares against the library only).
function Library.Remove(id)
  Library.db.library[id] = nil
  Library.SetChanged(id, nil) -- no slot left to hover, so it could never clear
end

-- "Changed" markers: id -> "updated" (an import rewrote the
-- real macro on your bars) or "edited" (the site changed it, your edited
-- macro was kept). Per character (R2FCharDB), not account-wide, because the
-- marker is about YOUR action bars, which are per character: an account-wide
-- flag would show on alts that don't have the macro on a bar, and hovering it
-- on one character would hide it on another that never saw the change.
-- A flag is cleared the first time its tooltip is shown (seen = done), when
-- the real macro or the library entry goes away, and on login if it can no
-- longer be shown (Macros.SyncOnLogin), so none can get stuck.
function Library.Changed(id)
  return Library.cdb.changed[id]
end

function Library.SetChanged(id, kind)
  Library.cdb.changed[id] = kind
end

-- Record a section name the first time it's seen for a class, so sections the
-- addon doesn't know yet still get a stable tab order (after the known ones).
local function noteSection(cls, section)
  local seen = Library.db.sectionSeen
  seen[cls] = seen[cls] or {}
  for _, s in ipairs(seen[cls]) do if s == section then return end end
  table.insert(seen[cls], section)
end

local function sectionRank(cls, section)
  local known = Library.SECTION_ORDER[cls] or {}
  for i, s in ipairs(known) do if s == section then return i end end
  local seen = Library.db.sectionSeen[cls] or {}
  for i, s in ipairs(seen) do if s == section then return 100 + i end end
  return 1000
end

-- Store validated import records (from Import.Parse). Returns the number stored.
-- `pos` = the record's place in the import string. The site writes records in
-- page order, and it remembers the selection, so a re-import is
-- normally a superset in the same order and re-stamps every pos consistently.
function Library.Apply(records, now)
  local lib = Library.db.library
  for i, r in ipairs(records) do
    lib[r.id] = {
      class = r.class, section = r.section, group = r.group, name = r.name,
      short = r.short, icon = r.icon, body = r.body, note = r.note,
      hash = Library.Hash(r.body), imported = now, pos = i,
    }
    noteSection(r.class, r.section)
  end
  return #records
end

local function entrySort(a, b)
  local ga, gb = GROUP_RANK[a.group] or 99, GROUP_RANK[b.group] or 99
  if ga ~= gb then return ga < gb end
  if (a.pos or 0) ~= (b.pos or 0) then return (a.pos or 0) < (b.pos or 0) end
  return a.id < b.id
end

-- Sections of one class that have macros, in tab order:
-- { { class=, section=, entries = { {id=, ...entry}, ... } }, ... }
function Library.Sections(cls)
  local by = {}
  for id, e in pairs(Library.db.library) do
    if e.class == cls then
      local list = by[e.section]
      if not list then list = {}; by[e.section] = list end
      local view = setmetatable({ id = id }, { __index = e })
      table.insert(list, view)
    end
  end
  local out = {}
  for section, entries in pairs(by) do
    table.sort(entries, entrySort)
    table.insert(out, { class = cls, section = section, entries = entries })
  end
  table.sort(out, function(a, b)
    local ra, rb = sectionRank(cls, a.section), sectionRank(cls, b.section)
    if ra ~= rb then return ra < rb end
    return a.section < b.section
  end)
  return out
end

-- Count library macros per class token, Universal (ANY) left out: token -> n.
-- Only classes that really have macros appear (the Macro Book's class
-- picker lists exactly these).
function Library.ClassCounts()
  local counts = {}
  for _, e in pairs(Library.db.library) do
    if e.class ~= "ANY" then
      counts[e.class] = (counts[e.class] or 0) + 1
    end
  end
  return counts
end

-- Count library macros per class other than `cls` and ANY.
function Library.OtherClassCounts(cls)
  local counts = Library.ClassCounts()
  counts[cls or ""] = nil
  return counts
end

function Library.Count()
  local n = 0
  for _ in pairs(Library.db.library) do n = n + 1 end
  return n
end

-- The record of a real macro this addon created for `id`, character slots
-- first (they win if both exist; the name lookup decides which is live).
function Library.Created(id)
  return Library.cdb.created[id] or Library.db.createdAccount[id]
end

function Library.SetCreated(id, rec)
  if rec and rec.account then
    Library.db.createdAccount[id] = rec
    Library.cdb.created[id] = nil
  elseif rec then
    Library.cdb.created[id] = rec
    Library.db.createdAccount[id] = nil
  else
    Library.cdb.created[id] = nil
    Library.db.createdAccount[id] = nil
    Library.SetChanged(id, nil) -- no real macro, nothing on a bar to mark
  end
end

-- All created records visible to this character: id -> record.
function Library.AllCreated()
  local out = {}
  for id, rec in pairs(Library.db.createdAccount) do out[id] = rec end
  for id, rec in pairs(Library.cdb.created) do out[id] = rec end
  return out
end
