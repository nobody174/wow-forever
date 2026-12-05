-- UI/SetupTab.lua: two blocks of the settings page behind the cog.
--
-- "Alts": Save / Apply my general settings (General.lua). "<Class> setup": the one-click class setup (Setup.lua,
-- re-runnable), Undo last setup, and whether it has run here; the whole block is hidden for a class without one. The
-- minimap menu only offers the class setup until it has run once. The buttons call the same functions as the slash
-- commands; those refuse in combat and the buttons grey out to say so. Our own frames only, no game call.

local _, R2F = ...
local L = R2F.L

local Tab = {}
R2F.SetupTab = Tab

local blockWidth = 300
local page
local ui = {}

local function className(def)
  return def.class:sub(1, 1) .. def.class:sub(2):lower()
end

local function newButton(parent, width, kind)
  local b = R2F.UI.Button(parent, kind or "secondary")
  b:SetSize(width, 24)
  return b
end

local function newText(parent, font, role)
  local fs = parent:CreateFontString(nil, "ARTWORK", font)
  fs:SetWidth(blockWidth)
  fs:SetJustifyH("LEFT")
  if role then R2F.Theme.PaintText(fs, role) end
  return fs
end

function Tab.Refresh()
  if not page then return end
  local combat = R2F.InCombat()
  local def = R2F.Setup.ForClass()
  local usable = def ~= nil and R2F.Setup.Available(def)

  for _, el in ipairs({ ui.head2, ui.note, ui.setupBtn, ui.undoBtn, ui.status }) do el:SetShown(def ~= nil) end
  if def then
    ui.head2:SetText(L.SETUP_HEAD:format(className(def)))
    ui.setupBtn:SetText(L.MENU_SETUP:format(className(def)))
    ui.setupBtn:SetEnabled(usable and not combat)
    ui.undoBtn:SetEnabled(R2F.Setup.CanUndo() and not combat)
    ui.note:SetText(L.SETUP_TAB_NOTE)
    if not usable then
      ui.status:SetText(L.SETUP_TAB_NO_LAYOUT)
    else
      ui.status:SetText(R2F.Setup.IsDone() and L.SETUP_TAB_DONE or L.SETUP_TAB_NOT_RUN)
    end
  end

  ui.saveBtn:SetEnabled(not combat)
  local has = R2F.General.Has()
  ui.applyBtn:SetEnabled(has and not combat)
  ui.generalStatus:SetText(has and L.SETUP_TAB_GENERAL_SAVED or L.SETUP_TAB_GENERAL_NONE)
end

-- Build both blocks into frame f from (x, y), w wide.
function Tab.BuildInto(f, x, y, w)
  page, blockWidth = f, w

  ui.head1 = newText(f, "R2FHeadingLarge")
  ui.head1:SetPoint("TOPLEFT", f, "TOPLEFT", x, y)
  ui.head1:SetText(L.SETUP_ALTS)

  ui.generalNote = newText(f, "R2FBodySmall", "note")
  ui.generalNote:SetPoint("TOPLEFT", ui.head1, "BOTTOMLEFT", 0, -6)
  ui.generalNote:SetText(L.SETUP_TAB_GENERAL_NOTE)

  ui.saveBtn = newButton(f, 220)
  ui.saveBtn:SetPoint("TOPLEFT", ui.generalNote, "BOTTOMLEFT", 0, -8)
  ui.saveBtn:SetText(L.MENU_GENERAL_SAVE)
  ui.saveBtn:SetScript("OnClick", function() R2F.General.Save() end)

  ui.applyBtn = newButton(f, 220)
  ui.applyBtn:SetPoint("TOPLEFT", ui.saveBtn, "BOTTOMLEFT", 0, -4)
  ui.applyBtn:SetText(L.MENU_GENERAL_APPLY)
  -- Apply lists what it will change and asks first (General.lua); nothing more to confirm here.
  ui.applyBtn:SetScript("OnClick", function() R2F.General.Apply() end)

  ui.generalStatus = newText(f, "R2FDimSmall", "dim")
  ui.generalStatus:SetPoint("TOPLEFT", ui.applyBtn, "BOTTOMLEFT", 0, -6)

  ui.head2 = newText(f, "R2FHeadingLarge")
  ui.head2:SetPoint("TOPLEFT", ui.generalStatus, "BOTTOMLEFT", 0, -18)

  ui.note = newText(f, "R2FBodySmall", "note")
  ui.note:SetPoint("TOPLEFT", ui.head2, "BOTTOMLEFT", 0, -6)

  ui.setupBtn = newButton(f, 150, "primary")
  ui.setupBtn:SetPoint("TOPLEFT", ui.note, "BOTTOMLEFT", 0, -8)
  ui.setupBtn:SetScript("OnClick", function()
    local def = R2F.Setup.ForClass()
    if def then R2F.Setup.Run(def.key) end
  end)

  ui.undoBtn = newButton(f, 140)
  ui.undoBtn:SetPoint("LEFT", ui.setupBtn, "RIGHT", 8, 0)
  ui.undoBtn:SetText(L.MENU_SETUP_UNDO)
  ui.undoBtn:SetScript("OnClick", function() R2F.Setup.Undo() end)

  ui.status = newText(f, "R2FDimSmall", "dim")
  ui.status:SetPoint("TOPLEFT", ui.setupBtn, "BOTTOMLEFT", 0, -6)

  Tab.Refresh()
end

function Tab.Frame() return page end

-- The controls, for the tests.
function Tab.Controls() return ui end
