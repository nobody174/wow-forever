-- Timers.lua: "buff countdown" reminders, an on-screen timer for a buff you set off yourself.
--
-- A framed icon (the same look as the stance, ammo, repair and pet icons, Reminders.lua) with the seconds left on a buff
-- of yours, big enough to read at a glance: for example the Skyborne racial Walk on Air (a short glide, the game shows the
-- buff only as a tiny icon). Hidden while the buff is not on you, unless the icon is unlocked so it can be moved.
--
-- One entry of Timers.TRACK = one reminder (icon, Class icons page section, saved settings). Add a line there for another
-- buff: `names` are the aura names to match (English), `spells` the aura / spell ids, `learned` spell ids that tell the
-- section is for you. Auras are read like Buffs.lua does: if the game hands out secret values (in combat, in an instance)
-- nothing is shown rather than guessed.
--
-- Read-only: only aura getters, no protected calls. Settings live in R2FDB.timers[key]: shown, lock, scale, x, y.

local _, R2F = ...
local L = R2F.L

local Timers = {}
R2F.Timers = Timers

Timers.TRACK = {
  { key = "walkonair", names = { "Walking on Air", "Walk on Air" }, spells = { 1259417, 1259416, 1308663 },
    learned = { 1259416, 1308663 }, icon = "Interface\\Icons\\inv_elemental_primal_air",
    title = "REM_WALKAIR_TITLE", show = "TIMER_SHOW", lock = "TIMER_LOCK", size = "TIMER_SIZE" },
  -- Every food that gives a stat also gives +5% experience from kills ("you become well fed"): the aura is "Well Fed".
  -- `missing`: an optional nag (off by default) when you have none; `nagOnly`: show nothing while the buff is on (no icon,
-- no timer), only the "No food" nag once it is gone; `clock`: show minutes (the buff lasts 15 minutes).
  { key = "wellfed", names = {}, spells = {}, like = { "^Well Fed" }, missing = true, nagOnly = true, clock = true,
    icon = "Interface\\Icons\\INV_Misc_Food_15",
    title = "REM_WELLFED_TITLE", show = "TIMER_SHOW", lock = "TIMER_LOCK", size = "TIMER_SIZE" },
  -- `class`: only that class gets the icon and the Class icons section. The Paladin's active seal (whichever one, the
  -- icon is the seal's own) and the Rogue's Slice and Dice, with the seconds left.
  -- `fixed`: the buff always lasts this many seconds; `perCombo`: { base, per point }, the length depends on your combo
  -- points when you cast it. Used when you cast it in a fight and the game hides the aura, so there was no look to copy.
  { key = "seal", class = "PALADIN", names = {}, spells = {}, like = { "^Seal of" }, fixed = 30,
    icon = "Interface\\Icons\\Spell_Holy_SealOfMight",
    title = "REM_SEAL_TITLE", show = "TIMER_SHOW", lock = "TIMER_LOCK", size = "TIMER_SIZE" },
  { key = "sliceanddice", class = "ROGUE", names = { "Slice and Dice" }, spells = {}, perCombo = { 6, 3 },
    icon = "Interface\\Icons\\Ability_Rogue_SliceDice",
    title = "REM_SND_TITLE", show = "TIMER_SHOW", lock = "TIMER_LOCK", size = "TIMER_SIZE" },
}

Timers.MIN_SCALE, Timers.MAX_SCALE = R2F.Reminders.MIN_SCALE, R2F.Reminders.MAX_SCALE

local frames = {}     -- key -> icon frame
local active = {}     -- key -> true while the throttled countdown loop runs
local THROTTLE = 0.1

local isSecret = R2F.Util.isSecret

local function settings(def)
  local t = R2F.Library.db.timers
  return t and t[def.key]
end

-- What the last readable look at each tracked buff saw: { expires, duration, icon }. In a fight the game may hide your
-- auras (secret values); the timer then keeps counting from this and shows "~" instead of vanishing.
local seen = {}

local function matches(def, name, id)
  for _, n in ipairs(def.names) do if name == n then return true end end
  for _, sid in ipairs(def.spells) do if id == sid then return true end end
  for _, pat in ipairs(def.like or {}) do if type(name) == "string" and name:find(pat) then return true end end
  return false
end

-- Seconds left on the buff, its icon, whether the auras could be read at all, and whether the number is an estimate:
-- (nil, nil, false) when the game hides them and there is nothing to count from, (nil, nil, true) when they were read and
-- the buff is simply not on you. An aura whose fields are secret is skipped, not fatal: our buff may be further down the
-- list and readable. If our buff cannot be read but was seen earlier, the countdown continues from that (estimate = true).
function Timers.Remaining(def)
  local ns = _G.C_UnitAuras
  if not (ns and ns.GetUnitAuras) then return nil, nil, false end
  local ok, list = pcall(ns.GetUnitAuras, "player", "HELPFUL")
  local now = GetTime and GetTime() or 0
  -- The whole list is hidden (the call fails or returns something else): count on from the last look, if any.
  if not ok or type(list) ~= "table" then
    local last = seen[def.key]
    if last and last.expires > now then return last.expires - now, last.icon, true, true end
    return nil, nil, false
  end
  local hidden = false          -- something in the list could not be read
  for _, aura in ipairs(list) do
    if type(aura) ~= "table" then
      hidden = true
    else
      local name, id, expires = aura.name, aura.spellId, aura.expirationTime
      if isSecret(name) or isSecret(id) then
        hidden = true
      elseif matches(def, name, id) then
        if isSecret(expires) or type(expires) ~= "number" or expires <= 0 then
          hidden = true
        else
          local duration = type(aura.duration) == "number" and not isSecret(aura.duration) and aura.duration or nil
          seen[def.key] = { expires = expires, duration = duration or (seen[def.key] and seen[def.key].duration),
                            icon = aura.icon }
          return math.max(0, expires - now), aura.icon, true, false
        end
      end
    end
  end
  if not hidden then
    seen[def.key] = nil
    return nil, nil, true
  end
  local last = seen[def.key]
  if last and last.expires > now then return last.expires - now, last.icon, true, true end
  return nil, nil, false
end

-- Combo points just before a cast (the cast uses them up): UNIT_SPELLCAST_SENT of the player.
local comboBefore
function Timers.OnSent()
  comboBefore = nil
  if type(_G.GetComboPoints) ~= "function" then return end
  local ok, n = pcall(_G.GetComboPoints, "player", "target")
  if ok and type(n) == "number" and not isSecret(n) and n > 0 then comboBefore = n end
end

-- You cast the buff's spell (a new seal, Slice and Dice again): start the estimate from now, with the buff's own icon, so
-- it also works when the game hides your auras and there was never a readable look (a seal swapped in a fight). A
-- readable aura overrides it at the next look. Called for UNIT_SPELLCAST_SUCCEEDED of the player.
function Timers.OnCast(spellID)
  if type(spellID) ~= "number" or isSecret(spellID) then return end
  local get = _G.C_Spell and _G.C_Spell.GetSpellName
  local ok, name = pcall(get or function() end, spellID)
  if not ok or type(name) ~= "string" or isSecret(name) then return end
  local now = GetTime and GetTime() or 0
  for _, def in ipairs(Timers.TRACK) do
    if def.class and def.class == R2F.playerClass and matches(def, name, spellID) then
      local last = seen[def.key]
      local duration = def.fixed
      if not duration and def.perCombo and comboBefore then duration = def.perCombo[1] + def.perCombo[2] * comboBefore end
      duration = duration or (last and last.duration)
      if duration then
        local icon = last and last.icon
        local tex = _G.C_Spell and _G.C_Spell.GetSpellTexture
        if tex then
          local okT, t = pcall(tex, spellID)
          if okT and t and not isSecret(t) then icon = t end
        end
        seen[def.key] = { expires = now + duration, duration = duration, icon = icon }
      end
    end
  end
end

-- /r2f debug timers: what the timers can read right now (run it in a fight to see what the game hides).
function Timers.Debug()
  local ns = _G.C_UnitAuras
  R2F.Print(L.TIMERS_DEBUG_HEAD:format(tostring(InCombatLockdown and InCombatLockdown() or false)))
  if not (ns and ns.GetUnitAuras) then return R2F.Print(L.TIMERS_DEBUG_NOAPI) end
  local ok, list = pcall(ns.GetUnitAuras, "player", "HELPFUL")
  if not ok or type(list) ~= "table" then return R2F.Print(L.TIMERS_DEBUG_NOAPI) end
  local total, secretN = 0, 0
  for _, aura in ipairs(list) do
    total = total + 1
    if type(aura) ~= "table" or isSecret(aura.name) or isSecret(aura.spellId) then secretN = secretN + 1 end
  end
  R2F.Print(L.TIMERS_DEBUG_LIST:format(total, secretN))
  for _, def in ipairs(Timers.TRACK) do
    if def.class == nil or def.class == R2F.playerClass then
      local sec, _, readable, estimated = Timers.Remaining(def)
      R2F.Print(L.TIMERS_DEBUG_LINE:format(def.key, sec and ("%.0f"):format(sec) or "-", tostring(readable),
        tostring(estimated == true)))
    end
  end
end

-- Does this character have the buff's spell (so the section is for them)? Without the spell API: yes.
function Timers.Applies(def)
  if not def.learned then return true end   -- a buff for everyone (food): no spell to know
  if not (_G.IsPlayerSpell or _G.IsSpellKnown) then return true end
  for _, id in ipairs(def.learned or {}) do
    local ok, known = pcall(_G.IsPlayerSpell or _G.IsSpellKnown, id)
    if ok and known then return true end
  end
  return false
end

local function text(sec, clock)
  if clock and sec >= 60 then return ("%d:%02d"):format(math.floor(sec / 60), math.floor(sec % 60)) end
  if sec >= 10 then return tostring(math.floor(sec + 0.5)) end
  return ("%.1f"):format(sec)
end

-- Where the food nag keeps quiet: on a flight path and in the six capitals (nobody needs the reminder there).
-- Map ids are the classic city maps; the English zone names cover a client that numbers them differently.
local CAPITAL_MAPS = { [1453] = true, [1454] = true, [1455] = true, [1456] = true, [1457] = true, [1458] = true }
local CAPITAL_ZONES = { ["Stormwind City"] = true, ["Ironforge"] = true, ["Darnassus"] = true, ["Undercity"] = true,
                        ["Orgrimmar"] = true, ["Thunder Bluff"] = true }
function Timers.QuietSpot()
  if UnitOnTaxi and UnitOnTaxi("player") then return true end
  if C_Map and C_Map.GetBestMapForUnit then
    local ok, id = pcall(C_Map.GetBestMapForUnit, "player")
    if ok and CAPITAL_MAPS[id] then return true end
  end
  if GetRealZoneText then
    local ok, zone = pcall(GetRealZoneText)
    if ok and CAPITAL_ZONES[zone] then return true end
  end
  return false
end

-- The "you have no food buff" nag: only when the player turned it on, the auras were readable, you are alive,
-- and you are not on a flight or in a capital.
local function missingNag(def, d, sec, readable)
  if not (def.missing and d.remindMissing and sec == nil and readable) then return false end
  if UnitIsDeadOrGhost and UnitIsDeadOrGhost("player") then return false end
  return not (Timers.QuietSpot() or R2F.Reminders.Quiet())
end

local function update(def)
  local f = frames[def.key]
  if not f then return end
  local d = settings(def)
  local sec, icon, readable, estimated = Timers.Remaining(def)
  local nag = missingNag(def, d, sec, readable)
  local show = d.shown and (nag or (sec ~= nil and not def.nagOnly) or not d.lock)
  f:SetShown(show)
  active[def.key] = sec ~= nil
  if not show then return end
  -- A nag-only entry says it in plain red text: no icon, no frame (they come back while the icon is unlocked to move it).
  local plain = def.nagOnly and nag and d.lock
  f.border:SetShown(not plain)
  f.icon:SetShown(not plain)
  f.count:ClearAllPoints()
  if plain then
    f.count:SetPoint("CENTER", f, "CENTER", 0, 0)
  else
    f.count:SetPoint("BOTTOMRIGHT", -3, 3)   -- the icon frame's own corner (Reminders.NewIcon)
  end
  R2F.Reminders.SetState(f, nag and "missing" or (sec and "warn" or "idle"))
  f.icon:SetTexture(icon or def.icon)
  f.count:SetText(sec and ((estimated and "~" or "") .. text(sec, def.clock)) or (nag and L.TIMER_NOFOOD) or "-")
  f.count:SetTextColor(1, nag and 0.3 or 1, nag and 0.3 or 1)
  f:EnableMouse(not d.lock)
end

local function modules()
  for _, def in ipairs(Timers.TRACK) do
    local m = { def = def, MIN_SCALE = Timers.MIN_SCALE, MAX_SCALE = Timers.MAX_SCALE }
    function m.Db() return settings(def) end
    function m.Apply()
      local f = frames[def.key]
      if not f then return end
      f:Place()
      update(def)
      R2F.Reminders.RefreshUI()
    end
    function m.SetShown(on) settings(def).shown = on and true or false; m.Apply() end
    function m.SetLock(on) settings(def).lock = on and true or false; m.Apply() end
    function m.SetScale(v) settings(def).scale = R2F.Reminders.ClampScale(v); m.Apply() end
    def.module = m
    local checks
    if def.missing then
      checks = { { label = "TIMER_REMIND_FOOD", get = function() return settings(def).remindMissing == true end,
                   set = function(on) settings(def).remindMissing = on and true or false; m.Apply() end } }
    end
    R2F.Reminders.Register({
      key = def.key, general = true, class = def.class, applies = function() return Timers.Applies(def) end, module = m,
      title = def.title, show = def.show, lock = def.lock, size = def.size, checks = checks,
    })
  end
end
modules()

-- PLAYER_LOGIN (Core.lua).
function Timers.Init()
  for _, def in ipairs(Timers.TRACK) do
    if not frames[def.key] and (def.class == nil or def.class == R2F.playerClass) then
      local name = "R2F" .. def.key:sub(1, 1):upper() .. def.key:sub(2) .. "Frame"
      local f = R2F.Reminders.NewIcon(name, def.module.Db, "REM_DRAG_TIP")
      f:Place()
      pcall(f.count.SetFontObject, f.count, "NumberFontNormalHuge")
      frames[def.key] = f
      -- While the buff is on you, count down smoothly (a small throttled loop on the icon itself).
      local elapsed = 0
      f:SetScript("OnUpdate", function(_, dt)
        elapsed = elapsed + dt
        if elapsed < THROTTLE then return end
        elapsed = 0
        if active[def.key] then update(def) end
      end)
    end
  end
  local ev = CreateFrame("Frame")
  ev:SetScript("OnEvent", function(_, event, unit, _, spellID)
    if event == "UNIT_AURA" and unit ~= "player" then return end
    if event == "UNIT_SPELLCAST_SENT" then
      if unit == "player" then Timers.OnSent() end
      return
    end
    if event == "UNIT_SPELLCAST_SUCCEEDED" then
      if unit ~= "player" then return end
      Timers.OnCast(spellID)
    end
    for _, def in ipairs(Timers.TRACK) do update(def) end
  end)
  for _, e in ipairs({ "PLAYER_ENTERING_WORLD", "PLAYER_DEAD", "PLAYER_ALIVE", "ZONE_CHANGED_NEW_AREA",
                  "PLAYER_CONTROL_LOST", "PLAYER_CONTROL_GAINED", "UNIT_SPELLCAST_SUCCEEDED", "UNIT_SPELLCAST_SENT",
                  "PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED" }) do
    pcall(ev.RegisterEvent, ev, e)
  end
  -- Only the player's own aura changes (not every raid member's).
  if not pcall(ev.RegisterUnitEvent, ev, "UNIT_AURA", "player") then pcall(ev.RegisterEvent, ev, "UNIT_AURA") end
  for _, def in ipairs(Timers.TRACK) do update(def) end
end
