-- Clearcasting.lua: Shaman warning when Clearcasting (Elemental Focus) procs.
--
-- A framed icon with big text under it, shown while you have Clearcasting (your next spells cost less mana), in or out of
-- combat, with a raid warning sound once when it arrives. Hidden otherwise, unless the icon is unlocked so it can be moved.
-- Shamans only; the frame is never made for other classes.
--
-- Read-only. The game hides your buffs in combat (see Maelstrom.lua), so besides the aura readers there is a stand-in: the
-- mana cost of Earth Shock. Out of combat, while the buff is not there, the cost is remembered; in combat a cost clearly
-- below that means Clearcasting is up. UNTESTED on a real client (written before the talent was available):
-- /r2f debug clearcasting lists what each reader says, run it in a fight with the proc up.
-- Settings live in R2FDB.clearcasting: shown, lock, sound, scale, x, y. Set from the Reminders tab or /r2f clearcasting [lock].

local _, R2F = ...
local L = R2F.L

local Clearcasting = {}
R2F.Clearcasting = Clearcasting

local AURA = "Clearcasting"
local ICON = "Interface\\Icons\\Spell_Shadow_ManaBurn"
-- Not Lightning Bolt: Maelstrom Weapon cuts its cost by 20% per stack (seen in game), which looked like Clearcasting.
-- The shocks are not touched by Maelstrom Weapon.
local COST_SPELLS = { "Earth Shock", "Flame Shock", "Frost Shock" }
local COST_RATIO = 0.8        -- a cost under this share of the remembered one counts as Clearcasting

Clearcasting.MIN_SCALE, Clearcasting.MAX_SCALE = R2F.Reminders.MIN_SCALE, R2F.Reminders.MAX_SCALE

local frame
local ticker                  -- the 0.25 s backstop; runs only while the reminder is switched on
local wasUp = false           -- the sound plays once, when the proc arrives
local baseCost = {}           -- each shock's normal mana cost, learned while the buff is known to be absent
local isSecret = R2F.Util.isSecret

local function db()
  return R2F.Library.db.clearcasting
end
Clearcasting.Db = db

function Clearcasting.Applies()
  return R2F.playerClass == "SHAMAN"
end

-- Each reader gives true (up), false (not up) or nil (the game will not say).
local function byList()
  local ns = _G.C_UnitAuras
  if not (ns and ns.GetUnitAuras) then return nil end
  local ok, list = pcall(ns.GetUnitAuras, "player", "HELPFUL")
  if not ok or type(list) ~= "table" then return nil end
  local hidden = false
  for _, aura in ipairs(list) do
    if type(aura) ~= "table" or isSecret(aura.name) then
      hidden = true
    elseif aura.name == AURA then
      return true
    end
  end
  if hidden then return nil end
  return false
end

local function byIndex()
  if type(_G.UnitBuff) ~= "function" then return nil end
  for i = 1, 40 do
    local ok, name = pcall(_G.UnitBuff, "player", i)
    if not ok then return nil end
    if name == nil then return false end
    if isSecret(name) then return nil end
    if name == AURA then return true end
  end
  return false
end

local function byName()
  local au = _G.AuraUtil
  if not (au and au.FindAuraByName) then return nil end
  local ok, name = pcall(au.FindAuraByName, AURA, "player", "HELPFUL")
  if ok and name ~= nil and not isSecret(name) then return true end
  return nil   -- not found is no proof when the game may be hiding things
end

-- The mana cost of a spell now, or nil.
local function costOf(spell)
  local fn = (_G.C_Spell and _G.C_Spell.GetSpellPowerCost) or _G.GetSpellPowerCost
  if not fn then return nil end
  local ok, costs = pcall(fn, spell)
  if not ok or type(costs) ~= "table" then return nil end
  for _, c in ipairs(costs) do
    if type(c) == "table" and (c.type == 0 or c.type == nil) then
      local v = c.cost
      if type(v) == "number" and not isSecret(v) then return v end
    end
  end
  return nil
end

-- The first shock you know: its name and cost now (nil when none can be read).
local function currentCost()
  for _, spell in ipairs(COST_SPELLS) do
    local cost = costOf(spell)
    if cost then return spell, cost end
  end
  return nil
end

local function byCost()
  local spell, cost = currentCost()
  local base = spell and baseCost[spell]
  if not base or base <= 0 then return nil end
  return cost < base * COST_RATIO
end

local READERS = { { "list", byList }, { "index", byIndex }, { "name", byName }, { "mana cost", byCost } }

-- Is Clearcasting up: true / false, or nil when nothing can tell.
function Clearcasting.Up()
  local aura = byList()
  -- The aura list says "not up" for certain: that is the moment to learn the normal cost.
  if aura == false then
    local spell, cost = currentCost()
    if spell and cost > 0 then baseCost[spell] = cost end
    return false
  end
  if aura ~= nil then return aura end
  for i = 2, #READERS do
    local v = READERS[i][2]()
    if v ~= nil then return v end
  end
  return nil
end

local function playWarning()
  if PlaySound and _G.SOUNDKIT and _G.SOUNDKIT.RAID_WARNING then pcall(PlaySound, _G.SOUNDKIT.RAID_WARNING) end
end

function Clearcasting.Update()
  if not frame then return end
  local d = db()
  if not d.shown then
    -- Switched off: read nothing (the readers cost aura scans and spell cost lookups), stop the backstop.
    wasUp = false
    frame:Hide()
    if ticker then ticker:Cancel() ticker = nil end
    return
  end
  if not ticker and C_Timer and C_Timer.NewTicker then
    ticker = C_Timer.NewTicker(0.25, function() Clearcasting.Update() end)
  end
  local up = Clearcasting.Up()
  if up and not wasUp and d.shown and d.sound then playWarning() end
  if up ~= nil then wasUp = up end   -- unreadable is not "gone": no second sound when it can be read again
  local show = d.shown and (up == true or not d.lock)
  frame:SetShown(show)
  if not show then return end
  R2F.Reminders.SetState(frame, up and "ready" or "idle")
  frame.icon:SetTexture(ICON)
  frame.count:SetText(up and L.CLEARCASTING_READY or "-")
  if up then frame.count:SetTextColor(0.3, 0.8, 1) else frame.count:SetTextColor(1, 1, 1) end
  frame:EnableMouse(not d.lock)
end

-- /r2f debug clearcasting: what each reader says right now (run it in a fight with the proc up).
function Clearcasting.Debug()
  local function show(v)
    if v == nil then return L.CLEARCASTING_UNREADABLE end
    return tostring(v)
  end
  R2F.Print(L.CLEARCASTING_DEBUG:format(tostring(InCombatLockdown and InCombatLockdown() or false), show(Clearcasting.Up())))
  for _, r in ipairs(READERS) do
    local ok, v = pcall(r[2])
    R2F.Print("  " .. r[1] .. ": " .. (ok and show(v) or "error"))
  end
  local spell, cost = currentCost()
  R2F.Print(("  %s cost now = %s, normal cost remembered = %s"):format(
    tostring(spell), tostring(cost), tostring(spell and baseCost[spell])))
end

-- PLAYER_LOGIN (Core.lua).
function Clearcasting.Init()
  if not Clearcasting.Applies() or frame then return end
  frame = R2F.Reminders.NewIcon("R2FClearcastingFrame", db, "REM_DRAG_TIP")
  frame:SetFrameStrata("HIGH")
  frame.count:ClearAllPoints()
  frame.count:SetPoint("TOP", frame, "BOTTOM", 0, -4)
  frame.count:SetFontObject("GameFontNormalHuge")
  frame.count:SetJustifyH("CENTER")
  frame:Place()
  local ev = CreateFrame("Frame")
  ev:SetScript("OnEvent", function() Clearcasting.Update() end)
  for _, e in ipairs({ "PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED", "PLAYER_ENTERING_WORLD", "PLAYER_DEAD",
                       "SPELLS_CHANGED", "PLAYER_LEVEL_UP" }) do
    pcall(ev.RegisterEvent, ev, e)
  end
  if not pcall(ev.RegisterUnitEvent, ev, "UNIT_AURA", "player") then pcall(ev.RegisterEvent, ev, "UNIT_AURA") end
  -- A new spell rank or level changes the normal cost: learn it again.
  ev:HookScript("OnEvent", function(_, event)
    if event == "SPELLS_CHANGED" or event == "PLAYER_LEVEL_UP" then baseCost = {} end
  end)
  -- Backstop (some clients send no aura events to addons in combat): Update starts the ticker while shown.
  Clearcasting.Update()
end

function Clearcasting.Apply()
  if not frame then return end
  frame:Place()
  Clearcasting.Update()
  R2F.Reminders.RefreshUI()
end

function Clearcasting.SetShown(on)
  db().shown = on and true or false
  Clearcasting.Apply()
end

function Clearcasting.SetLock(on)
  db().lock = on and true or false
  Clearcasting.Apply()
end

function Clearcasting.SetScale(v)
  db().scale = R2F.Reminders.ClampScale(v)
  Clearcasting.Apply()
end

function Clearcasting.SetSound(on)
  db().sound = on and true or false
  Clearcasting.Apply()
end

-- /r2f clearcasting, /r2f clearcasting lock
function Clearcasting.ToggleShown()
  if not Clearcasting.Applies() then R2F.Print(L.CLEARCASTING_ONLY) return end
  Clearcasting.SetShown(not db().shown)
  R2F.Print(db().shown and L.CLEARCASTING_ON or L.CLEARCASTING_OFF)
end

function Clearcasting.ToggleLock()
  if not Clearcasting.Applies() then R2F.Print(L.CLEARCASTING_ONLY) return end
  Clearcasting.SetLock(not db().lock)
  R2F.Print(db().lock and L.CLEARCASTING_LOCKED or L.CLEARCASTING_UNLOCKED)
end

R2F.Reminders.Register({
  key = "clearcasting", class = "SHAMAN", module = Clearcasting,
  title = "REM_CLEARCASTING_TITLE", show = "CLEARCASTING_SHOW", lock = "CLEARCASTING_LOCK", size = "CLEARCASTING_SIZE",
  checks = { { label = "CLEARCASTING_SOUND", get = function() return db().sound end,
               set = function(on) Clearcasting.SetSound(on) end } },
})
