-- UI/Settings.lua: the game and minimap switches.
--
--   Quick settings -> switches that change game settings with SetCVar (QuickSettings.lua); on Tweaks > Game.
--   Minimap        -> Show / Lock the minimap button (R2FDB.minimap.hide / .lock, LibDBIcon's format), then
--                     R2F.Minimap.Apply(); on the settings page behind the cog. The minimap button's own menu and
--                     /r2f minimap change the same values and call Settings.Refresh.
--
-- Only the Quick settings are greyed out in combat (they change CVars). The minimap switches only write
-- SavedVariables.
--
-- Quick settings read the LIVE CVar every time they are drawn (opened, combat change, CVAR_UPDATE), never
-- GetChecked after the click, so a refused change snaps the switch back.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI
local Library = R2F.Library

local Settings = {}
R2F.Settings = Settings

local ui = { quick = {} }

local function shown(b) return b ~= nil and b:IsVisible() end

local function visible()
  return shown(ui.show) or shown(ui.quick[1])
end

local function refresh()
  if not visible() then return end
  if ui.show then
    local mm = Library.db.minimap
    ui.show:SetChecked(not mm.hide)
    ui.lock:SetChecked(mm.lock == true)
  end
  local combat = R2F.InCombat()
  for _, b in ipairs(ui.quick) do
    local available = R2F.QuickSettings.Available(b.qsItem)
    b:SetChecked(available and R2F.QuickSettings.IsOn(b.qsItem))
    local enabled = available and not combat
    b:SetEnabled(enabled)
    if enabled then R2F.Theme.PaintText(b.r2fLabel, "body") else R2F.Theme.PaintText(b.r2fLabel, "disabled") end
  end
end

-- The minimap button re-reads R2FDB.minimap. Still guarded: the Settings
-- tests swap R2F.Minimap out, and a client without a Minimap frame has none.
local function applyMinimap()
  if R2F.Minimap and R2F.Minimap.Apply then R2F.Minimap.Apply() end
end

-- Quick settings tooltip: what it changes, and why it is greyed out.
local function showQuickTip(b)
  local item = b.qsItem
  GameTooltip:SetOwner(b, "ANCHOR_RIGHT")
  GameTooltip:AddLine(item.label, 1, 1, 1)
  GameTooltip:AddLine(item.tip, 1, 0.82, 0, true)
  if not R2F.QuickSettings.Available(item) then
    GameTooltip:AddLine(L.QS_UNAVAILABLE, 1, 0.1, 0.1, true)
  elseif R2F.InCombat() then
    GameTooltip:AddLine(L.QS_TIP_COMBAT, 1, 0.1, 0.1, true)
  end
  GameTooltip:Show()
end

local function at(el, f, x, y)
  el:SetPoint("TOPLEFT", f, "TOPLEFT", x, y)
end

local function heading(f, x, y, text)
  local h = f:CreateFontString(nil, "ARTWORK", "R2FHeadingLarge")
  at(h, f, x, y)
  h:SetText(text)
  return h
end

-- The minimap block at (x, y) of frame f.
function Settings.BuildMinimap(f, x, y)
  heading(f, x, y, L.SETTINGS_MINIMAP)
  -- Values are flipped from the saved setting, then the boxes are redrawn
  -- from it (refresh), instead of reading GetChecked after the click.
  ui.show = UI.CheckButton(f, L.SETTINGS_MINIMAP_SHOW)
  at(ui.show, f, x + 4, y - 26)
  ui.show:SetScript("OnClick", function()
    local mm = Library.db.minimap
    mm.hide = not mm.hide
    refresh()
    applyMinimap()
  end)
  ui.lock = UI.CheckButton(f, L.SETTINGS_MINIMAP_LOCK)
  at(ui.lock, f, x + 4, y - 50)
  ui.lock:SetScript("OnClick", function()
    local mm = Library.db.minimap
    mm.lock = not mm.lock
    refresh()
    applyMinimap()
  end)
end

-- The quick settings block at (x, y) of frame f; returns the y under it.
function Settings.BuildQuick(f, x, y)
  heading(f, x, y, L.QS_TITLE)
  local note = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  at(note, f, x + 4, y - 26)
  note:SetWidth(440)
  note:SetJustifyH("LEFT")
  R2F.Theme.PaintText(note, "note")
  note:SetText(L.QS_NOTE)

  for i, item in ipairs(R2F.QuickSettings.ITEMS) do
    local b = UI.CheckButton(f, item.label)
    at(b, f, x + 4, y - 64 - (i - 1) * 28)
    b.qsItem = item
    -- Tooltips still show while the box is greyed out (combat / missing),
    -- so the player can see why.
    if b.SetMotionScriptsWhileDisabled then b:SetMotionScriptsWhileDisabled(true) end
    b:SetScript("OnClick", function(self)
      R2F.QuickSettings.Toggle(self.qsItem)
      refresh()
    end)
    b:SetScript("OnEnter", showQuickTip)
    b:SetScript("OnLeave", function() GameTooltip:Hide() end)
    ui.quick[i] = b
  end
  return y - 64 - #R2F.QuickSettings.ITEMS * 28
end

-- Open the settings page (the old floating panel's Show / Toggle).
function Settings.Show()
  R2F.MainWindow.Show("options")
end

function Settings.Toggle()
  R2F.MainWindow.Toggle("options")
end

function Settings.IsShown()
  return R2F.MainWindow.CurrentTab() == "options"
end

-- PLAYER_REGEN_DISABLED / ENABLED: grey out / re-enable the Quick settings boxes.
function Settings.SetCombat()
  refresh()
end

-- Redraw the boxes after the minimap menu, /r2f minimap or the stance
-- commands changed a value; also when a page with these switches is shown.
Settings.Refresh = refresh

-- CVAR_UPDATE: a game setting changed elsewhere. Throttled to one redraw per
-- 0.2 s like Home's counts; no-op while the tab isn't showing.
local pending = false
function Settings.RequestRefresh()
  if not visible() or pending then return end
  if not (C_Timer and C_Timer.After) then refresh(); return end
  pending = true
  C_Timer.After(0.2, function() pending = false; refresh() end)
end
