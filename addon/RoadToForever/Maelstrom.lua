-- Maelstrom.lua: Shaman warning when Maelstrom Weapon reaches 5 stacks.
--
-- A framed icon with big text under it, shown only while your Maelstrom Weapon buff is at Maelstrom.STACKS. Hidden
-- otherwise, unless the icon is unlocked so it can be moved. Shamans only; the frame is never made for other classes.
--
-- Read-only: your own aura list, no protected calls. The aura is matched by its English name. If the game hides it
-- (secret values) nothing is shown rather than guessed.
-- While the stacks build (1 to 4) the icon shows a small count such as "3/5", if the game lets the addon read them and the
-- option is on; the cast-time stand-in cannot count, so it stays quiet below 5.
-- Settings live in R2FDB.maelstrom: shown, lock, sound, count, scale, x, y. Changed from the Tweaks tab or /r2f maelstrom [lock].

local _, R2F = ...
local L = R2F.L

local Maelstrom = {}
R2F.Maelstrom = Maelstrom

local AURA = "Maelstrom Weapon"
local ICON = "Interface\\Icons\\Spell_Shaman_MaelstromWeapon"
Maelstrom.STACKS = 5

Maelstrom.MIN_SCALE, Maelstrom.MAX_SCALE = R2F.Reminders.MIN_SCALE, R2F.Reminders.MAX_SCALE

local frame
local ticker                  -- the 0.25 s backstop; runs only while the reminder is switched on
local wasReady = false     -- the sound plays once, when the stacks arrive
local isSecret = R2F.Util.isSecret

local function db()
  return R2F.Library.db.maelstrom
end
Maelstrom.Db = db

function Maelstrom.Applies()
  return R2F.playerClass == "SHAMAN"
end

-- The stacks on you: 0 when the buff is not there, nil when the game will not say. A hidden aura elsewhere in the list
-- is skipped, so ours is still found when it is readable.
local function stacksFromList()
  local ns = _G.C_UnitAuras
  if not (ns and ns.GetUnitAuras) then return nil end
  local ok, list = pcall(ns.GetUnitAuras, "player", "HELPFUL")
  if not ok or type(list) ~= "table" then return nil end
  local hidden = false
  for _, aura in ipairs(list) do
    if type(aura) ~= "table" or isSecret(aura.name) then
      hidden = true
    elseif aura.name == AURA then
      local n = aura.applications
      if isSecret(n) or type(n) ~= "number" then return nil end
      return n
    end
  end
  if hidden then return nil end
  return 0
end

-- The older readers (UnitBuff, then the name lookup) often still answer in combat when the list call is refused.
local function stacksByIndex()
  if type(_G.UnitBuff) ~= "function" then return nil end
  for i = 1, 40 do
    local ok, name, _, count = pcall(_G.UnitBuff, "player", i)
    if not ok then return nil end
    if name == nil then return 0 end
    if isSecret(name) then return nil end
    if name == AURA then
      if isSecret(count) or type(count) ~= "number" then return nil end
      return count
    end
  end
  return 0
end

local function stacksByName()
  local au = _G.AuraUtil
  if not (au and au.FindAuraByName) then return nil end
  local ok, name, _, count = pcall(au.FindAuraByName, AURA, "player", "HELPFUL")
  if not ok or name == nil then return nil end   -- not found is no proof here: stay quiet rather than guess
  if isSecret(count) or type(count) ~= "number" then return nil end
  return count
end

-- By spell id: the one lookup the game most often leaves open in combat. The id comes from the spell book by name.
local function stacksBySpellId()
  local ns = _G.C_UnitAuras
  local fn = ns and (ns.GetPlayerAuraBySpellID or ns.GetUnitAuraBySpellID)
  if not fn then return nil end
  local id
  if _G.C_Spell and _G.C_Spell.GetSpellInfo then
    local ok, info = pcall(_G.C_Spell.GetSpellInfo, AURA)
    id = ok and type(info) == "table" and info.spellID or nil
  elseif _G.GetSpellInfo then
    local ok, _, _, _, _, _, _, spellId = pcall(_G.GetSpellInfo, AURA)
    id = ok and spellId or nil
  end
  if not id then return nil end
  local ok, aura
  if ns.GetPlayerAuraBySpellID then ok, aura = pcall(ns.GetPlayerAuraBySpellID, id)
  else ok, aura = pcall(ns.GetUnitAuraBySpellID, "player", id) end
  if not ok then return nil end
  if aura == nil then return nil end   -- not found is no proof here: stay quiet rather than guess
  local n = type(aura) == "table" and aura.applications or nil
  if isSecret(n) or type(n) ~= "number" then return nil end
  return n
end

-- The game hides your buffs in combat, but not spell data: at 5 stacks Lightning Bolt (or Chain Lightning, Healing Wave)
-- is instant. Gives STACKS when it is instant, 0 when it has a cast time, nil when it cannot be read. It cannot tell
-- the stacks apart below 5, and Nature's Swiftness looks the same, which is fine for a "ready" warning.
-- That 0 is not a count, so this reader is marked inexact below.
local CAST_SPELLS = { "Lightning Bolt", "Chain Lightning", "Healing Wave" }

local function castTimeOf(name)
  if _G.C_Spell and _G.C_Spell.GetSpellInfo then
    local ok, info = pcall(_G.C_Spell.GetSpellInfo, name)
    if ok and type(info) == "table" then return info.castTime end
    return nil
  end
  if _G.GetSpellInfo then
    local ok, _, _, _, castTime = pcall(_G.GetSpellInfo, name)
    if ok then return castTime end
  end
  return nil
end

local function stacksByCastTime()
  for _, name in ipairs(CAST_SPELLS) do
    local ct = castTimeOf(name)
    if type(ct) == "number" and not isSecret(ct) then
      if ct <= 0 then return Maelstrom.STACKS end
      return 0
    end
  end
  return nil
end

-- Counting in combat. The aura is hidden then, but the spell data is not, and each stack shortens Lightning Bolt's cast
-- time (about 20% per stack; the stand-in above relies on it being instant at 5). So the cast time, compared with the
-- cast time seen with no stacks out of combat, tells the stack count. The base is remembered (R2FDB.maelstrom.base,
-- with the spell name), and every readable count out of combat also teaches the real ratio (R2FDB.maelstrom.curve), so
-- a different step than 20% corrects itself. If no base is known yet, nothing is guessed.
local STEP = 0.2
local TOLERANCE = 0.05

local function firstCastTime()
  for _, name in ipairs(CAST_SPELLS) do
    local ct = castTimeOf(name)
    if type(ct) == "number" and not isSecret(ct) then return name, ct end
  end
  return nil
end

local function inCombat()
  return InCombatLockdown and InCombatLockdown() or false
end

-- Out of combat with a readable count: remember what the cast time looked like at this count.
local function learn(stacks)
  if inCombat() or type(stacks) ~= "number" or stacks > Maelstrom.STACKS then return end
  local d = db()
  local name, ct = firstCastTime()
  if not name or ct <= 0 then return end
  if stacks == 0 then
    d.base, d.baseSpell = ct, name
  elseif d.base and d.baseSpell == name and stacks < Maelstrom.STACKS then
    if type(d.curve) ~= "table" then d.curve = {} end
    d.curve[stacks] = ct / d.base
  end
end

local function stacksByCastTimeCurve()
  local d = db()
  if type(d.base) ~= "number" or d.base <= 0 then return nil end
  local name, ct = firstCastTime()
  if not name or name ~= d.baseSpell or ct <= 0 then return nil end   -- instant is the 5-stack reader's job
  local ratio = ct / d.base
  local curve = type(d.curve) == "table" and d.curve or {}
  for s = 0, Maelstrom.STACKS - 1 do
    local expect = s == 0 and 1 or curve[s] or (1 - STEP * s)
    if type(expect) == "number" and math.abs(ratio - expect) <= TOLERANCE then return s end
  end
  return nil
end

local READERS = { { "list", stacksFromList, true }, { "index", stacksByIndex, true }, { "name", stacksByName, true },
                  { "spell id", stacksBySpellId, true },
                  { "cast time curve", stacksByCastTimeCurve, true },
                  { "cast time", stacksByCastTime, false } }

-- The stacks, whether the number is a real count (aura readers and the cast-time curve) or only "5 or not" (the plain
-- cast-time stand-in), and which reader answered.
function Maelstrom.Stacks()
  for _, r in ipairs(READERS) do
    local n = r[2]()
    if n ~= nil then return n, r[3], r[1] end
  end
  return nil
end

local function playWarning()
  if PlaySound and _G.SOUNDKIT and _G.SOUNDKIT.RAID_WARNING then pcall(PlaySound, _G.SOUNDKIT.RAID_WARNING) end
end

function Maelstrom.Update()
  if not frame then return end
  local d = db()
  if not d.shown then
    -- Switched off: read nothing, stop the backstop.
    wasReady = false
    frame:Hide()
    if ticker then ticker:Cancel() ticker = nil end
    return
  end
  if not ticker and C_Timer and C_Timer.NewTicker then
    ticker = C_Timer.NewTicker(0.25, function() Maelstrom.Update() end)
  end
  local stacks, exact, source = Maelstrom.Stacks()
  -- Only a real aura reading teaches the cast-time curve, never the curve's own answer.
  if exact and stacks and source ~= "cast time curve" and not inCombat() then learn(stacks) end
  local ready = stacks ~= nil and stacks >= Maelstrom.STACKS
  local counting = d.count and exact and stacks ~= nil and stacks >= 1 and not ready
  if ready and not wasReady and d.shown and d.sound then playWarning() end
  -- Unreadable (nil) is not "gone": no second sound when the game shows the buff again.
  if stacks ~= nil then wasReady = ready end
  local show = d.shown and (ready or counting or not d.lock)
  frame:SetShown(show)
  if not show then return end
  R2F.Reminders.SetState(frame, ready and "ready" or "idle")
  frame.icon:SetTexture(ICON)
  frame.count:SetText(ready and L.MAELSTROM_READY:format(stacks)
    or counting and L.MAELSTROM_COUNT:format(stacks, Maelstrom.STACKS) or "-")
  if ready then frame.count:SetTextColor(0.3, 0.8, 1) else frame.count:SetTextColor(1, 1, 1) end
  frame:EnableMouse(not d.lock)
end

-- /r2f debug maelstrom: what each reader says right now (run it in a fight, with stacks up).
function Maelstrom.Debug()
  R2F.Print(L.MAELSTROM_DEBUG:format(tostring(InCombatLockdown and InCombatLockdown() or false),
    tostring(Maelstrom.Stacks() or L.MAELSTROM_UNREADABLE)))
  local name, ct = firstCastTime()
  R2F.Print("  cast time: " .. tostring(name) .. " " .. tostring(ct) .. ", base " .. tostring(db().base))
  for _, r in ipairs(READERS) do
    local ok, n = pcall(r[2])
    R2F.Print("  " .. r[1] .. ": " .. (ok and (n ~= nil and tostring(n) or L.MAELSTROM_UNREADABLE) or "error"))
  end
end

-- PLAYER_LOGIN (Core.lua).
function Maelstrom.Init()
  if not Maelstrom.Applies() or frame then return end
  frame = R2F.Reminders.NewIcon("R2FMaelstromFrame", db, "REM_DRAG_TIP")
  frame:SetFrameStrata("HIGH")
  frame.count:ClearAllPoints()
  frame.count:SetPoint("TOP", frame, "BOTTOM", 0, -4)
  frame.count:SetFontObject("GameFontNormalHuge")
  frame.count:SetJustifyH("CENTER")
  frame:Place()
  local ev = CreateFrame("Frame")
  ev:SetScript("OnEvent", function() Maelstrom.Update() end)
  -- Backstop (some clients send no aura events to addons in combat): Update starts the ticker while shown.
  for _, e in ipairs({ "PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED", "PLAYER_ENTERING_WORLD", "PLAYER_DEAD" }) do
    pcall(ev.RegisterEvent, ev, e)
  end
  if not pcall(ev.RegisterUnitEvent, ev, "UNIT_AURA", "player") then pcall(ev.RegisterEvent, ev, "UNIT_AURA") end
  Maelstrom.Update()
end

function Maelstrom.Apply()
  if not frame then return end
  frame:Place()
  Maelstrom.Update()
  R2F.Reminders.RefreshUI()
end

function Maelstrom.SetShown(on)
  db().shown = on and true or false
  Maelstrom.Apply()
end

function Maelstrom.SetLock(on)
  db().lock = on and true or false
  Maelstrom.Apply()
end

function Maelstrom.SetCount(on)
  db().count = on and true or false
  Maelstrom.Apply()
end

function Maelstrom.SetScale(v)
  db().scale = R2F.Reminders.ClampScale(v)
  Maelstrom.Apply()
end

function Maelstrom.SetSound(on)
  db().sound = on and true or false
  Maelstrom.Apply()
end

-- /r2f maelstrom, /r2f maelstrom lock
function Maelstrom.ToggleShown()
  if not Maelstrom.Applies() then R2F.Print(L.MAELSTROM_ONLY) return end
  Maelstrom.SetShown(not db().shown)
  R2F.Print(db().shown and L.MAELSTROM_ON or L.MAELSTROM_OFF)
end

function Maelstrom.ToggleLock()
  if not Maelstrom.Applies() then R2F.Print(L.MAELSTROM_ONLY) return end
  Maelstrom.SetLock(not db().lock)
  R2F.Print(db().lock and L.MAELSTROM_LOCKED or L.MAELSTROM_UNLOCKED)
end

R2F.Reminders.Register({
  key = "maelstrom", class = "SHAMAN", module = Maelstrom,
  title = "REM_MAELSTROM_TITLE", show = "MAELSTROM_SHOW", lock = "MAELSTROM_LOCK", size = "MAELSTROM_SIZE",
  checks = { { label = "MAELSTROM_SOUND", get = function() return db().sound end,
               set = function(on) Maelstrom.SetSound(on) end },
             { label = "MAELSTROM_COUNTUP", get = function() return db().count end,
               set = function(on) Maelstrom.SetCount(on) end } },
})
