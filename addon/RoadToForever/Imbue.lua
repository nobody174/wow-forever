-- Imbue.lua: Shaman reminder when your main-hand weapon has no imbue.
--
-- A framed icon with a label under it, shown while the main hand carries no weapon imbue (Windfury Weapon, Rockbiter
-- Weapon, Frostbrand Weapon or Flametongue Weapon), in or out of combat. Quiet when you are dead, mounted or have no
-- weapon. Hidden otherwise, unless the icon is unlocked so it can be moved. Shamans only.
--
-- Read-only: GetWeaponEnchantInfo, no protected calls. Any imbue counts, so it does not matter which one you chose.
-- Settings live in R2FDB.imbue: shown, lock, scale, x, y. Changed from the Reminders tab or /r2f imbue, /r2f imbue lock.

local _, R2F = ...
local L = R2F.L

local Imbue = {}
R2F.Imbue = Imbue

local ICON = "Interface\\Icons\\Spell_Nature_Cyclone"

Imbue.MIN_SCALE, Imbue.MAX_SCALE = R2F.Reminders.MIN_SCALE, R2F.Reminders.MAX_SCALE

local frame

local function db()
  return R2F.Library.db.imbue
end
Imbue.Db = db

function Imbue.Applies()
  return R2F.playerClass == "SHAMAN"
end

local function call(fn, ...)
  if not fn then return nil end
  local ok, a = pcall(fn, ...)
  if ok then return a end
  return nil
end

-- True when the main hand needs an imbue; false when it has one or there is nothing to say right now.
function Imbue.Missing()
  if call(_G.UnitIsDeadOrGhost, "player") or call(_G.IsMounted) then return false end
  if not _G.GetWeaponEnchantInfo then return false end
  if _G.GetInventoryItemID and not call(_G.GetInventoryItemID, "player", 16) then return false end   -- no weapon
  local ok, has = pcall(_G.GetWeaponEnchantInfo)
  if not ok or has == nil or R2F.Util.isSecret(has) then return false end
  return has ~= true and has ~= 1
end

function Imbue.Update()
  if not frame then return end
  local d = db()
  local missing = Imbue.Missing()
  local show = d.shown and (missing or not d.lock)
  frame:SetShown(show)
  if not show then return end
  frame.border:SetColorTexture(missing and 0.9 or 0.4, missing and 0.1 or 0.4, missing and 0.1 or 0.4, 1)
  frame.icon:SetTexture(ICON)
  frame.count:SetText(missing and L.IMBUE_MISSING or "-")
  if missing then frame.count:SetTextColor(1, 0.3, 0.3) else frame.count:SetTextColor(1, 1, 1) end
  frame:EnableMouse(not d.lock)
end

-- PLAYER_LOGIN (Core.lua).
function Imbue.Init()
  if not Imbue.Applies() or frame then return end
  frame = R2F.Reminders.NewIcon("R2FImbueFrame", db, "REM_DRAG_TIP")
  frame.count:ClearAllPoints()
  frame.count:SetPoint("TOP", frame, "BOTTOM", 0, -2)
  frame.count:SetFontObject("GameFontNormalSmall")
  frame.count:SetJustifyH("CENTER")
  frame:Place()
  local ev = CreateFrame("Frame")
  ev:SetScript("OnEvent", function() Imbue.Update() end)
  for _, e in ipairs({ "PLAYER_REGEN_DISABLED", "PLAYER_REGEN_ENABLED", "PLAYER_ENTERING_WORLD", "PLAYER_DEAD",
                       "PLAYER_ALIVE", "PLAYER_UNGHOST", "PLAYER_MOUNT_DISPLAY_CHANGED", "PLAYER_EQUIPMENT_CHANGED" }) do
    pcall(ev.RegisterEvent, ev, e)
  end
  -- The imbue runs out without any event: look again every second.
  if C_Timer and C_Timer.NewTicker then C_Timer.NewTicker(1, function() Imbue.Update() end) end
  Imbue.Update()
end

function Imbue.Apply()
  if not frame then return end
  frame:Place()
  Imbue.Update()
  R2F.Reminders.RefreshUI()
end

function Imbue.SetShown(on)
  db().shown = on and true or false
  Imbue.Apply()
end

function Imbue.SetLock(on)
  db().lock = on and true or false
  Imbue.Apply()
end

function Imbue.SetScale(v)
  db().scale = R2F.Reminders.ClampScale(v)
  Imbue.Apply()
end

-- /r2f imbue, /r2f imbue lock
function Imbue.ToggleShown()
  if not Imbue.Applies() then R2F.Print(L.IMBUE_ONLY) return end
  Imbue.SetShown(not db().shown)
  R2F.Print(db().shown and L.IMBUE_SHOWN or L.IMBUE_HIDDEN)
end

function Imbue.ToggleLock()
  if not Imbue.Applies() then R2F.Print(L.IMBUE_ONLY) return end
  Imbue.SetLock(not db().lock)
  R2F.Print(db().lock and L.IMBUE_LOCKED or L.IMBUE_UNLOCKED)
end

R2F.Reminders.Register({
  key = "imbue", class = "SHAMAN", module = Imbue,
  title = "REM_IMBUE_TITLE", show = "IMBUE_SHOW", lock = "IMBUE_LOCK", size = "IMBUE_SIZE",
})
