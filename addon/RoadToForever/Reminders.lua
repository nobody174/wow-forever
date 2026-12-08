-- Reminders.lua: what every reminder icon has in common. The Reminders tab (UI/Reminders.lua) lists the reminders that apply
-- to the player's class; each reminder is its own module (Stance.lua, Ammo.lua)
-- with its own on/off, lock and size, kept in R2FDB under its own key.
--
-- A reminder registers itself here with:
--   key        "stance" / "ammo": also the SavedVariables key (R2FDB[key]) and the
--              global name of its frame (R2F<Key>Frame) and size slider (R2F<Key>Scale)
--   class      the class token it is for ("WARRIOR"), or nil for every class; other classes never
--              see it on the Gameplay tab. `applies` (optional function) narrows it further
--   checks     optional extra check boxes under the sliders: { {label = L key, get =, set =}, ... }
--   module     the module table: needs Db(), SetShown(on), SetLock(on), SetScale(v),
--              MIN_SCALE / MAX_SCALE, and optionally `extra` (a second slider on the
--              tab, e.g. Ammo's threshold)
--   labels     L keys: title, show, lock, size (a %d% format)
--
-- All reminders are read-only: they look at game state and draw an icon. No
-- protected calls, so they keep working in combat (and the tab's controls stay
-- enabled in combat: they only write SavedVariables).
--
-- NewIcon builds the one shared look: a framed icon (coloured border, icon,
-- optional count text), draggable unless locked, position stored as the icon's
-- centre offset from the screen centre in UIParent units (so changing the size
-- keeps it in place), scale from the saved settings.

local _, R2F = ...
local L = R2F.L

local Reminders = {}
R2F.Reminders = Reminders

local SIZE = 40      -- the one HUD slot: 40 px, a 2 px frame in the state's colour
local BORDER = 2
local GRID = 8
Reminders.MIN_SCALE, Reminders.MAX_SCALE = 0.5, 3

Reminders.LIST = {}
Reminders.ICONS = {}      -- every icon made by NewIcon: { frame =, dbfn = }

-- The colour of a slot state (Theme roles hudMissing / hudWarn / hudReady / hudIdle).
function Reminders.StateColor(state)
  local T = R2F.Theme
  local c = T and T.Role and T.Role(T.Get(), "hud" .. state:sub(1, 1):upper() .. state:sub(2))
  return c or { 0.4, 0.4, 0.4 }
end

-- Paint a slot's frame in a state: "missing" (blood), "warn" (amber, running out), "ready" (gold, a proc), "idle".
function Reminders.SetState(f, state)
  local c = Reminders.StateColor(state)
  f.border:SetColorTexture(c[1], c[2], c[3], 1)
end

-- Upkeep reminders stay quiet in a battleground or arena (nobody re-buffs after every death), unless the player
-- ticked them back on (R2FDB.remindersInBG). Procs, stance and countdowns do not ask this.
function Reminders.Quiet()
  if R2F.Library.db.remindersInBG or not IsInInstance then return false end
  local _, kind = IsInInstance()
  return kind == "pvp" or kind == "arena"
end

function Reminders.Register(def)
  Reminders.LIST[#Reminders.LIST + 1] = def
end

-- The reminders that apply to this character, in registration order.
function Reminders.ForPlayer()
  local out = {}
  for _, def in ipairs(Reminders.LIST) do
    -- `class` = one class token, or nil for any class; `applies()` narrows it further (tracking
    -- reminders only for a character that has a tracking spell).
    if (def.class == nil or def.class == R2F.playerClass) and (def.applies == nil or def.applies()) then
      out[#out + 1] = def
    end
  end
  return out
end

-- Clamp a size to the slider's range.
function Reminders.ClampScale(v)
  return math.max(Reminders.MIN_SCALE, math.min(Reminders.MAX_SCALE, v))
end

-- A framed icon. `dbfn()` returns the reminder's settings table: scale, x, y,
-- lock. `tipKey` = the L key of the tooltip shown while it can be dragged.
-- The frame gets :Place() (apply scale + saved position), .border, .icon, .count.
function Reminders.NewIcon(name, dbfn, tipKey)
  local f = CreateFrame("Frame", name, UIParent)
  f:SetSize(SIZE, SIZE)
  f:SetFrameStrata("MEDIUM")
  f:SetClampedToScreen(true)
  f:SetMovable(true)
  f:RegisterForDrag("LeftButton")
  f.border = f:CreateTexture(nil, "BACKGROUND")
  f.border:SetAllPoints()
  f.icon = f:CreateTexture(nil, "ARTWORK")
  f.icon:SetPoint("TOPLEFT", BORDER, -BORDER)
  f.icon:SetPoint("BOTTOMRIGHT", -BORDER, BORDER)
  f.icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
  f.count = f:CreateFontString(nil, "OVERLAY", "R2FHudCount")
  -- Its name, shown only while the HUD is being arranged.
  f.nameText = f:CreateFontString(nil, "OVERLAY", "R2FHudPlace")
  f.nameText:SetPoint("TOP", f, "BOTTOM", 0, -2)
  f.nameText:Hide()
  Reminders.ICONS[#Reminders.ICONS + 1] = { frame = f, dbfn = dbfn }
  f.count:SetPoint("BOTTOMRIGHT", -BORDER, BORDER)

  function f:Place()
    local d = dbfn()
    local scale = d.scale
    self:SetScale(scale)
    self:ClearAllPoints()
    self:SetPoint("CENTER", UIParent, "CENTER", d.x / scale, d.y / scale)
  end

  -- Drag end: store the centre as an offset from the screen centre.
  local function savePosition(self)
    local cx, cy = self:GetCenter()
    local ux, uy = UIParent:GetCenter()
    if not (cx and ux) then return end
    local es, ues = self:GetEffectiveScale(), UIParent:GetEffectiveScale()
    local d = dbfn()
    d.x = (cx * es - ux * ues) / ues
    d.y = (cy * es - uy * ues) / ues
    if Reminders.IsEditing() then d.x, d.y = Reminders.Snap(d.x), Reminders.Snap(d.y) end
    self:Place()
    if self.onMoved then self.onMoved(self) end
  end

  f:SetScript("OnDragStart", function(self)
    if not dbfn().lock then self:StartMoving() end
  end)
  f:SetScript("OnDragStop", function(self)
    self:StopMovingOrSizing()
    savePosition(self)
  end)
  f:SetScript("OnEnter", function(self)
    if dbfn().lock or not tipKey then return end
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:AddLine(L[tipKey], 1, 1, 1)
    GameTooltip:Show()
  end)
  f:SetScript("OnLeave", function() GameTooltip:Hide() end)
  -- One short pulse when a reminder appears, then still (the one motion allowed in a fight).
  f:HookScript("OnShow", function(self)
    R2F.UI.Motion.Run(self, 0.4, function(p) self:SetAlpha(0.35 + 0.65 * p) end)
  end)
  f:HookScript("OnHide", function(self) R2F.UI.Motion.Cancel(self) self:SetAlpha(1) end)
  return f
end

-- ---------------------------------------------------------------------------
-- HUD edit mode (/r2f move, "Move reminders" on the Reminders page): every reminder that is switched on shows with its
-- name and can be dragged; positions snap to an 8 px grid. Done keeps the places and locks every piece, Revert goes back to
-- where they were when the mode started, Reset positions puts the defaults back (after asking). Combat ends it by itself
-- (positions kept). Only our own settings and frames change, never the game's.
-- ---------------------------------------------------------------------------
local edit, bar   -- edit = { pos = { [def] = {x, y} } }

function Reminders.Snap(v) return math.floor(v / GRID + 0.5) * GRID end
function Reminders.IsEditing() return edit ~= nil end

local function enabled()
  local out = {}
  for _, def in ipairs(Reminders.ForPlayer()) do
    if def.module.Db().shown then out[#out + 1] = def end
  end
  return out
end

local function labelIcons(on)
  for _, icon in ipairs(Reminders.ICONS) do
    icon.frame.nameText:Hide()
    if on then
      for _, def in ipairs(enabled()) do
        if def.module.Db() == icon.dbfn() then
          icon.frame.nameText:SetText(L[def.title])
          icon.frame.nameText:Show()
        end
      end
    end
  end
end

local function buildBar()
  local UI = R2F.UI
  local f = UI.Dialog("R2FHudEditBar", UIParent)
  f:SetSize(420, 84)
  f:SetPoint("TOP", UIParent, "TOP", 0, -90)
  f:SetFrameStrata("DIALOG")
  f:EnableMouse(true)
  f:Hide()
  f.text = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  f.text:SetPoint("TOP", 0, -10)
  f.text:SetWidth(396)
  f.done = UI.Button(f, "primary", L.HUD_DONE)
  f.done:SetSize(110, 24)
  f.done:SetPoint("BOTTOMLEFT", 12, 10)
  f.done:SetScript("OnClick", function() Reminders.EditEnd(true) end)
  f.revert = UI.Button(f, "secondary", L.HUD_REVERT)
  f.revert:SetSize(110, 24)
  f.revert:SetPoint("BOTTOM", 0, 10)
  f.revert:SetScript("OnClick", function() Reminders.EditEnd(false) end)
  f.reset = UI.Button(f, "secondary", L.HUD_RESET)
  f.reset:SetSize(130, 24)
  f.reset:SetPoint("BOTTOMRIGHT", -12, 10)
  f.reset:SetScript("OnClick", function()
    UI.Confirm(L.HUD_RESET_CONFIRM, L.HUD_RESET, L.BTN_CANCEL, function() Reminders.ResetPositions() end, "danger")
  end)
  return f
end

function Reminders.EditStart()
  if R2F.InCombat() then R2F.Print(L.HUD_EDIT_COMBAT) return false end
  if edit then return true end
  edit = { pos = {} }
  local list = enabled()
  for _, def in ipairs(list) do
    local d = def.module.Db()
    edit.pos[def] = { d.x, d.y }
    def.module.SetLock(false)
  end
  labelIcons(true)
  bar = bar or buildBar()
  bar.text:SetText(#list > 0 and L.HUD_EDIT_TITLE or L.HUD_EDIT_NONE)
  bar:Show()
  return true
end

-- keep = true: Done (places stay); false: Revert (back to where they were). Both lock every piece and close the bar.
function Reminders.EditEnd(keep)
  if not edit then return end
  local cur = edit
  edit = nil
  for def, p in pairs(cur.pos) do
    local d = def.module.Db()
    if not keep then d.x, d.y = p[1], p[2] end
    def.module.SetLock(true)
  end
  labelIcons(false)
  if bar then bar:Hide() end
end

function Reminders.EditToggle()
  if edit then Reminders.EditEnd(true) else Reminders.EditStart() end
end

-- The default place of every switched-on piece (Library.HudPos); a piece with no default keeps its place.
function Reminders.ResetPositions()
  if not edit then return end
  for def in pairs(edit.pos) do
    local x, y = R2F.Library.HudPos(def.key)
    if x then
      local d = def.module.Db()
      d.x, d.y = x, y
      def.module.SetLock(false)
    end
  end
end

local guard = CreateFrame("Frame")
guard:SetScript("OnEvent", function() if edit then Reminders.EditEnd(true) end end)
pcall(guard.RegisterEvent, guard, "PLAYER_REGEN_DISABLED")

-- Refresh whatever shows the reminders' settings (the Reminders tab).
function Reminders.RefreshUI()
  if R2F.RemindersTab and R2F.RemindersTab.Refresh then R2F.RemindersTab.Refresh() end
end
