-- UI/MacroBook.lua: the spellbook-style Macro Book.
--
-- Layout: 2 columns x 6 rows of macro entries per page, side tabs on the
-- right edge (Universal, then the browsed class's sections), bottom bar with
-- slot counters, paging and the Import / Tidy up / Settings buttons.
--
-- Class picker: when the library holds macros for a class other than the
-- player's, a row of class icons at the top lets the player browse any of
-- them (your class pinned first). Browsing another class shows Universal +
-- that class's tabs READ-ONLY: icons, names, tooltips, Shift-click to chat
-- and the right-click menu work, but drag/click never makes a real macro,
-- because a Warrior can't cast a Paladin's spells and the macro would only
-- waste a slot and fail on the bar (Macros.UsableHere is the real gate).
-- The slot counters and gold "on your bars" checks always describe the
-- character you're PLAYING, whatever class is browsed: they're live game
-- state, and blanking them would hide real information.
--
-- The book is the Macros tab of the main window (UI/MainWindow.lua):
-- MainWindow calls MacroBook.Build(page) with the tab's page frame and the book
-- draws its slots, side tabs and bottom bar into it (the page fills the main
-- window, which is sized for the book). The public functions (Show, Toggle,
-- IsShown, Refresh, RequestRefresh, SetCombat, ShowSection) are used by
-- Core.lua, ImportFrame.lua, Settings.lua and the tests: "shown" means "the
-- main window is open on the Macros tab", and Show / Toggle go through
-- MainWindow.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI
local Library, Macros = R2F.Library, R2F.Macros

local MacroBook = {}
R2F.MacroBook = MacroBook

local LOCKED = "Interface\\AddOns\\RoadToForever\\media\\codex\\codex_locked"
local PER_PAGE, COLS = 18, 3
local COL_W, ROW_STEP, GRID_Y = 204, 48, -80
local CLASS_CIRCLES = "Interface\\TargetingFrame\\UI-Classes-Circles"

-- Class picker order after your own class: the site's roster order (armor
-- type, cloth -> plate), Druid with the leather classes. Any
-- token not listed (none today: imports only accept known classes) follows
-- alphabetically.
local CLASS_ORDER = { "PRIEST", "WARLOCK", "MAGE", "ROGUE", "DRUID", "SHAMAN", "HUNTER", "PALADIN", "WARRIOR" }
local PICK_SIZE, PICK_STEP = 24, 30

local book, slots, tabs = nil, {}, {}   -- book = the Macros tab's page frame
local ui = {}            -- bottom-bar widgets
local picks = {}         -- class picker buttons
-- browse = the class being looked at, nil = your own. Kept in this Lua
-- table only, NOT in SavedVariables: closing and reopening
-- the window (or switching tabs) keeps it, but a relog or /reload starts
-- every session on your own class, the one class you can actually use.
-- Saving it in R2FCharDB would only store a value that every login must
-- ignore.
local state = { key = nil, page = 1, tabs = {}, browse = nil }
local menu               -- right-click menu

local function escape(s) return (s:gsub("|", "||")) end

local function className(token)
  local names = LOCALIZED_CLASS_NAMES_MALE
  return (names and names[token]) or (token:sub(1, 1) .. token:sub(2):lower())
end

local function classCoords(token)
  return CLASS_ICON_TCOORDS and CLASS_ICON_TCOORDS[token]
end

-- "Damage / offensive" -> "Damage": the short subtext under each name.
local function groupLabel(group)
  return (group:match("^(.-)%s*/") or group)
end

local function tabKey(sec) return sec.class .. "\0" .. sec.section end

-- ---------------------------------------------------------------------------
-- Building
-- ---------------------------------------------------------------------------

local function showTooltip(btn)
  local e = btn.entry
  if not e then return end
  GameTooltip:SetOwner(btn, "ANCHOR_RIGHT")
  GameTooltip:AddLine(escape(e.name), 1, 1, 1)
  GameTooltip:AddLine(escape(e.short), 1, 0.82, 0)
  for line in e.body:gmatch("[^\n]+") do
    GameTooltip:AddLine(escape(line), 0.6, 0.6, 0.6)
  end
  if e.note then GameTooltip:AddLine(escape(e.note), 0.5, 0.75, 1, true) end
  if btn.onBars then GameTooltip:AddLine(L.TIP_ON_BARS, 1, 0.82, 0) end
  -- Changed marker: say what changed, then clear it. Hovering is the
  -- moment the player has seen it; clearing at import time instead would
  -- mean the arrow is never seen at all, and keeping it until some other
  -- action would leave arrows nobody knows how to get rid of.
  local changed = Library.Changed(e.id)
  if changed == "edited" then
    GameTooltip:AddLine(L.TIP_CHANGED_EDITED, 1, 0.5, 0.25, true)
  elseif changed then
    GameTooltip:AddLine(L.TIP_CHANGED, 0.1, 1, 0.1)
  end
  if changed then
    Library.SetChanged(e.id, nil)
    btn.arrow:Hide()
  end
  if btn.readOnly then
    -- Red like Blizzard's "requires" lines: says why it can't be dragged,
    -- then what CAN be done with it here.
    GameTooltip:AddLine(L.OTHER_CLASS_USE:format(className(e.class)), 1, 0.1, 0.1, true)
    GameTooltip:AddLine(L.TIP_SHARE, 0.1, 1, 0.1)
  else
    GameTooltip:AddLine(L.TIP_DRAG, 0.1, 1, 0.1)
  end
  GameTooltip:Show()
end

local function shareInChat(e)
  -- Chat is one line: join the macro's lines with "; " so it stays readable.
  local text = escape(e.body:gsub("\n", " ; "))
  if ChatEdit_InsertLink and ChatEdit_InsertLink(text) then return end
  if ChatFrame_OpenChat then ChatFrame_OpenChat(text) end
end

local function buildMenu()
  local m = CreateFrame("Frame", nil, UIParent, (BackdropTemplateMixin and "BackdropTemplate") or nil)
  if m.SetBackdrop then
    m:SetBackdrop({
      bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
      edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
      tile = true, tileSize = 16, edgeSize = 16,
      insets = { left = 4, right = 4, top = 4, bottom = 4 },
    })
    R2F.Theme.PaintBackdrop(m, "menu")
  end
  m:SetSize(176, 64)
  m:SetFrameStrata("DIALOG")
  m:EnableMouse(true)
  m:Hide()
  local function item(label, y, fn, kind)
    local b = UI.Button(m, kind or "secondary", label)
    b:SetSize(160, 22)
    b:SetPoint("TOP", 0, y)
    b:SetScript("OnClick", function() local id = m.id; m:Hide(); fn(id) end)
  end
  -- Remove from library. It asks first (UI.Confirm, the dialog Tidy up /
  -- Remove all use), because the entry only comes back by importing it again. Library only, never the
  -- real macro: a macro made from it may be on a bar right now, and
  -- Tidy up / Remove all still know it (its created record stays).
  -- Allowed for another class's macros too, while browsing them:
  -- the library is account-wide and this writes SavedVariables only, never
  -- a game macro, so it isn't what "read-only" protects against; and a class
  -- imported by mistake (no character of it) could otherwise never leave.
  item(L.MENU_REMOVE, -8, function(id)
    local e = Library.Get(id)
    if not e then return end
    UI.Confirm(L.REMOVE_CONFIRM:format(e.name, e.short), L.BTN_REMOVE, L.BTN_CANCEL, function()
      -- Re-read at accept time: the popup may have sat open across an import.
      local now = Library.Get(id)
      if not now then return end
      Library.Remove(id)
      R2F.Print(L.REMOVED:format(now.short))
      MacroBook.Refresh()
    end, "danger")
  end, "danger")
  item(L.MENU_COPY, -34, function(id)
    local e = Library.Get(id)
    if e then UI.ShowCopy(e.body) end
  end)
  -- Close once the mouse has left the menu (and its buttons) for a moment.
  m:SetScript("OnLeave", function(self)
    if not (C_Timer and C_Timer.After) then return end
    C_Timer.After(0.4, function()
      if self:IsShown() and not self:IsMouseOver() then self:Hide() end
    end)
  end)
  return m
end

local function openMenu(btn)
  menu = menu or buildMenu()
  menu.id = btn.entry.id
  menu:ClearAllPoints()
  -- Under the cursor, so the mouse starts inside it.
  local x, y = GetCursorPosition()
  local scale = UIParent:GetEffectiveScale()
  menu:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", x / scale - 20, y / scale + 10)
  menu:Show()
end

-- Left-click / drag on a slot. Another class's macro (browsing) is
-- refused here with the tooltip's own words, before Macros is even asked;
-- Macros.Ensure refuses it again on its own (the real gate).
local function pickUp(self)
  if not self.entry then return end
  if self.readOnly then
    Macros.OtherClassError(self.entry)
    return
  end
  Macros.Ensure(self.entry.id)
end

local function slotOnClick(self, button)
  if not self.entry then return end
  if button == "RightButton" then
    openMenu(self)
  elseif IsShiftKeyDown() then
    shareInChat(self.entry)
  else
    pickUp(self)
  end
end

local function buildSlot(parent, i)
  local b = CreateFrame("Button", nil, parent)
  b:SetSize(36, 36)
  local col, row = (i - 1) % COLS, math.floor((i - 1) / COLS)
  b:SetPoint("TOPLEFT", parent, "TOPLEFT", 28 + col * COL_W, GRID_Y - row * ROW_STEP)

  b.icon = b:CreateTexture(nil, "BORDER")
  b.icon:SetAllPoints()
  local border = b:CreateTexture(nil, "OVERLAY")
  border:SetTexture("Interface\\Buttons\\UI-Quickslot2")
  border:SetSize(64, 64)
  border:SetPoint("CENTER", 0, -1)
  R2F.Deco.Slot(b, b.icon, border, 36)
  b:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
  b:SetPushedTexture("Interface\\Buttons\\UI-Quickslot-Depress")

  -- "On your bars" marker: small gold check, top-right of the icon.
  b.check = b:CreateTexture(nil, "OVERLAY", nil, 2)
  b.check:SetTexture("Interface\\Buttons\\UI-CheckBox-Check")
  b.check:SetSize(18, 18)
  b.check:SetPoint("TOPRIGHT", 7, 7)
  b.check:Hide()

  -- "Changed" marker: small green up-arrow, top-left of the icon (the
  -- check owns top-right, and both can show at once). Blizzard textures only
  -- (the scroll bar's up-arrow exists in every client; its arrow sits in
  -- the middle of a round button, so it's cropped to the arrow and tinted
  -- green).
  b.arrow = b:CreateTexture(nil, "OVERLAY", nil, 2)
  b.arrow:SetTexture("Interface\\Buttons\\UI-ScrollBar-ScrollUpButton-Up")
  b.arrow:SetTexCoord(0.2, 0.8, 0.2, 0.8)
  b.arrow:SetVertexColor(0.2, 1, 0.2)
  b.arrow:SetSize(16, 16)
  b.arrow:SetPoint("TOPLEFT", -5, 5)
  b.arrow:Hide()

  b.name = b:CreateFontString(nil, "ARTWORK", "R2FHeading")
  b.name:SetPoint("LEFT", b, "RIGHT", 8, 7)
  b.name:SetWidth(COL_W - 58)
  b.name:SetJustifyH("LEFT")
  b.sub = b:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  b.sub:SetPoint("TOPLEFT", b.name, "BOTTOMLEFT", 0, -3)
  b.sub:SetWidth(COL_W - 58)
  b.sub:SetJustifyH("LEFT")
  R2F.Theme.PaintText(b.sub, "sub")

  b:RegisterForDrag("LeftButton")
  b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
  -- Dragging picks the macro up exactly like a spellbook spell.
  b:SetScript("OnDragStart", pickUp)
  b:SetScript("OnClick", slotOnClick)
  b:SetScript("OnEnter", showTooltip)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
  return b
end

-- Section tab across the top of the list: its name as a tab (CheckButton, so the book can ask which one is chosen).
-- Not SpellBookSkillLineTabTemplate: that template's scripts call Blizzard's spellbook functions, which we must not
-- trigger or replace.
local function buildTab(parent)
  local t = CreateFrame("CheckButton", nil, parent)
  t:SetHeight(24)
  R2F.Deco.Tab(t)
  local set = t.SetChecked
  t.SetChecked = function(self, value) set(self, value) R2F.Deco.SetSelected(self, value and true or false) end
  t:SetScript("OnClick", function(self)
    if self.sec then
      state.key, state.page = tabKey(self.sec), 1
      UI.PlaySound("IG_ABILITY_PAGE_TURN")
    end
    MacroBook.Refresh()
  end)
  t:SetScript("OnEnter", function(self)
    if not self.sec then return end
    GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
    GameTooltip:AddLine(self.sec.section, 1, 1, 1)
    local n = #self.sec.entries
    GameTooltip:AddLine(n == 1 and L.TAB_TOOLTIP_COUNT_ONE or L.TAB_TOOLTIP_COUNT:format(n), 1, 0.82, 0)
    GameTooltip:Show()
  end)
  t:SetScript("OnLeave", function() GameTooltip:Hide() end)
  return t
end

-- Put the tabs in one row under the class picker, wide enough for their names; squeezed together when the row is too long.
local TAB_ROW_W = 604
local function layoutTabs(count)
  local widths, total = {}, 0
  for i = 1, count do
    local len = #(tabs[i].sec.section or "")
    widths[i] = math.max(58, math.floor(18 + len * 7.5))
    total = total + widths[i] + 2
  end
  local k = total > TAB_ROW_W and TAB_ROW_W / total or 1
  local x = 24
  for i = 1, count do
    local w = math.floor(widths[i] * k)
    tabs[i]:ClearAllPoints()
    tabs[i]:SetPoint("TOPLEFT", book, "TOPLEFT", x, -38)
    tabs[i]:SetWidth(w)
    tabs[i]:SetText(tabs[i].sec.section)
    x = x + w + 2
  end
end

local function pageButton(parent, kind)
  local b = CreateFrame("Button", nil, parent)
  b:SetSize(32, 32)
  local base = "Interface\\Buttons\\UI-SpellbookIcon-" .. kind .. "Page-"
  b:SetNormalTexture(base .. "Up")
  b:SetPushedTexture(base .. "Down")
  b:SetDisabledTexture(base .. "Disabled")
  b:SetHighlightTexture("Interface\\Buttons\\UI-Common-MouseHilight", "ADD")
  return b
end

-- Class picker button: the class circle from the same
-- UI-Classes-Circles texture the General/Shared tabs use, with the side
-- tabs' highlight/checked textures, so it reads as part of the book. A
-- token without CLASS_ICON_TCOORDS (a client that lacks one) gets the
-- question-mark icon instead of a wrong slice of the sheet.
-- Not built from a dropdown template: UIDropDownMenu is the taint source
-- we avoid anyway, and nine icons fit in one row.
local function buildPick(parent, i)
  local p = CreateFrame("CheckButton", nil, parent)
  p:SetSize(PICK_SIZE, PICK_SIZE)
  -- A small extra gap after the first button: your own class is pinned
  -- there, apart from the classes you can only preview.
  local x = 70 + (i - 1) * PICK_STEP + (i > 1 and 8 or 0)
  p:SetPoint("TOPLEFT", parent, "TOPLEFT", x, -6)
  p:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
  UI.CheckedGlow(p)
  p:SetScript("OnClick", function(self)
    if self.cls then
      UI.PlaySound("IG_ABILITY_PAGE_TURN")
      MacroBook.Browse(self.cls)
    else
      MacroBook.Refresh()
    end
  end)
  p:SetScript("OnEnter", function(self)
    if not self.cls then return end
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:AddLine(className(self.cls), 1, 1, 1)
    local n = self.count or 0
    GameTooltip:AddLine(n == 1 and L.TAB_TOOLTIP_COUNT_ONE or L.TAB_TOOLTIP_COUNT:format(n), 1, 0.82, 0)
    if self.cls == R2F.playerClass then
      GameTooltip:AddLine(L.PICKER_TIP_YOURS, 0.1, 1, 0.1)
    else
      GameTooltip:AddLine(L.PICKER_TIP_OTHER:format(className(self.cls)), 1, 0.1, 0.1, true)
    end
    GameTooltip:Show()
  end)
  p:SetScript("OnLeave", function() GameTooltip:Hide() end)
  return p
end

local function setPickIcon(p, token)
  local coords = classCoords(token)
  if coords then
    p:SetNormalTexture(CLASS_CIRCLES)
    p:GetNormalTexture():SetTexCoord(unpack(coords))
  else
    UI.SetNormalIcon(p, UI.FALLBACK_ICON)
  end
end

-- Tidy up's tooltip: the button name alone didn't say what it
-- deletes. It also points at Remove from library, so the two "remove"
-- actions can't be mixed up: Tidy up deletes real game macros and never
-- touches the library; Remove from library is the opposite.
local function showTidyTip(self)
  GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
  GameTooltip:AddLine(L.BTN_TIDY, 1, 1, 1)
  GameTooltip:AddLine(L.TIDY_TIP, 1, 0.82, 0, true)
  GameTooltip:AddLine(L.TIDY_TIP_LIBRARY, 0.6, 0.6, 0.6, true)
  if R2F.InCombat() then GameTooltip:AddLine(L.TIDY_TIP_COMBAT, 1, 0.1, 0.1, true) end
  GameTooltip:Show()
end

local function onTidy()
  local cands = Macros.TidyCandidates()
  if #cands == 0 then R2F.Print(L.TIDY_NONE); return end
  local names = {}
  for i, c in ipairs(cands) do names[i] = c.name end
  local text = #cands == 1 and L.TIDY_TEXT_ONE:format(names[1])
    or L.TIDY_TEXT:format(#cands, UI.NameList(names))
  -- Tidy up button is greyed out in combat (refreshBottom); a popup opened
  -- before the pull and accepted in combat is queued, not refused, because
  -- the player already said yes and nothing lands on the cursor later.
  -- Macros.Tidy re-checks "unedited and not on a bar" when it runs.
  UI.Confirm(text, L.BTN_DELETE, L.BTN_CANCEL, function()
    Macros.RunOrQueue(function()
      local n = Macros.Tidy(cands)
      R2F.Print(L.TIDY_DONE:format(n))
      MacroBook.Refresh()
    end)
  end, "danger")
end

-- Options (the old Settings tab's Macros section): where new macros go, and Remove all.
local function namesOf(list)
  local out = {}
  for i, c in ipairs(list) do out[i] = c.name end
  return UI.NameList(out)
end

local function onRemoveAll()
  local plan = Macros.RemoveAllPlan()
  local nDel, nKeep = #plan.delete, #plan.keep
  if nDel == 0 and nKeep == 0 then
    -- Only records of macros that are already gone (if any): forgetting
    -- them is SavedVariables only, so no popup and no combat check needed.
    for id in pairs(Library.AllCreated()) do Library.SetCreated(id, nil) end
    R2F.Print(L.REMOVE_ALL_NONE)
    return
  end
  local text, accept
  if nDel == 0 then
    text, accept = L.REMOVE_ALL_ONLY_KEEP:format(namesOf(plan.keep)), L.BTN_OK
  else
    text = nDel == 1 and L.REMOVE_ALL_TEXT_ONE:format(namesOf(plan.delete))
      or L.REMOVE_ALL_TEXT:format(nDel, namesOf(plan.delete))
    if nKeep > 0 then
      text = text .. (nKeep == 1 and L.REMOVE_ALL_KEEP_ONE or L.REMOVE_ALL_KEEP):format(namesOf(plan.keep))
    end
    text, accept = text .. L.REMOVE_ALL_LIBRARY, L.BTN_REMOVE
  end
  UI.Confirm(text, accept, L.BTN_CANCEL, function()
    -- Same path as Tidy up: the menu entry is greyed out in combat, and a popup
    -- accepted in combat anyway (opened just before the pull) is queued for
    -- PLAYER_REGEN_ENABLED. RemoveAll re-reads everything when it runs.
    Macros.RunOrQueue(function()
      local deleted, kept = Macros.RemoveAll()
      local msg = deleted == 1 and L.REMOVE_ALL_DONE_ONE or L.REMOVE_ALL_DONE:format(deleted)
      if kept > 0 then msg = msg .. L.REMOVE_ALL_DONE_KEPT:format(kept) end
      R2F.Print(msg)
      MacroBook.Refresh()
    end)
  end, nDel > 0 and "danger" or nil)
end
MacroBook.RemoveAll = onRemoveAll

-- WoW can't move a macro between the account and character tabs (that would take delete + create,
-- which empties every action button holding it), so the choice only affects macros made from now on.
local function optionsMenu()
  local first = Library.db.settings.slotsFirst
  UI.ContextMenu({
    { kind = "title", text = L.SETTINGS_SLOTS },
    { kind = "check", text = L.SETTINGS_SLOTS_CHAR, isChecked = function() return first ~= "account" end,
      func = function() Library.db.settings.slotsFirst = "character" R2F.Print(L.SLOTS_NOW_CHAR) end },
    { kind = "check", text = L.SETTINGS_SLOTS_ACC, isChecked = function() return first == "account" end,
      func = function() Library.db.settings.slotsFirst = "account" R2F.Print(L.SLOTS_NOW_ACC) end },
    { kind = "divider" },
    { kind = "button", text = L.BTN_IMPORT, func = function()
        if R2F.InCombat() then R2F.Print(L.TIDY_TIP_COMBAT) else R2F.ImportFrame.Show() end
      end },
    { kind = "button", text = L.BTN_REMOVE_ALL, func = function()
        if R2F.InCombat() then R2F.Print(L.TIDY_TIP_COMBAT) else onRemoveAll() end
      end },
  })
end
MacroBook.OptionsMenu = optionsMenu

-- Draws the book into `f`, the main window's Macros page (a frame filling
-- the 540 x 500 main window, so the offsets below are the same as when the
-- book was its own window). The window frame, title, portrait, Esc and
-- open/close sounds belong to MainWindow now; the portrait is the logo,
-- not the class icon, since the window is shared by every tab.
-- A thin meter: how full a slot pool is. Gold, blood red when full.
local METER_W = 120
local function meter(parent, x)
  local m = {}
  -- A hairline track with the bar inside it, 10 high so it reads at a glance.
  m.edge = parent:CreateTexture(nil, "BACKGROUND", nil, 1)
  m.edge:SetSize(METER_W + 2, 12)
  m.edge:SetPoint("BOTTOMLEFT", parent, "BOTTOMLEFT", x - 1, 11)
  R2F.Theme.PaintTex(m.edge, "hairline")
  m.bg = parent:CreateTexture(nil, "BACKGROUND", nil, 2)
  m.bg:SetSize(METER_W, 10)
  m.bg:SetPoint("BOTTOMLEFT", parent, "BOTTOMLEFT", x, 12)
  R2F.Theme.PaintTex(m.bg, "inset")
  m.fill = parent:CreateTexture(nil, "BACKGROUND", nil, 3)
  m.fill:SetHeight(10)
  m.fill:SetPoint("BOTTOMLEFT", m.bg, "BOTTOMLEFT", 0, 0)
  return m
end

local function setMeter(m, used, max)
  local frac = (max and max > 0) and math.min(1, used / max) or 0
  m.fill:SetWidth(math.max(1, METER_W * frac))
  m.fill:SetShown(used > 0)
  R2F.Theme.PaintTex(m.fill, (max and used >= max) and "bad" or "slotFull")
end

local function build(f)
  for i = 1, PER_PAGE do slots[i] = buildSlot(f, i) end

  local empty = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  empty:SetPoint("TOP", 0, -150)
  empty:SetWidth(400)
  ui.empty = empty

  -- Class picker label, right of the picker row: which class the
  -- grid shows, and whether it's yours or a preview. The buttons are built
  -- on demand in Refresh (only classes with macros get one).
  ui.pickLabel = f:CreateFontString(nil, "ARTWORK", "R2FHeading")
  ui.pickLabel:SetJustifyH("LEFT")
  ui.pickLabel:Hide()

  -- Other classes' macros, shown on the Universal tab, and the "previewing
  -- another class" note, on every tab of that class.
  local other = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  other:SetPoint("BOTTOMLEFT", 24, 48)
  other:SetWidth(560)
  other:SetJustifyH("LEFT")
  ui.other = other

  -- One footer line: Tidy up, Options, the two slot meters, then the page arrows.
  ui.char = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  ui.char:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", 232, 26)
  ui.charMeter = meter(f, 232)
  ui.acc = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  ui.acc:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", 366, 26)
  ui.accMeter = meter(f, 366)

  ui.next = pageButton(f, "Next")
  ui.next:SetPoint("BOTTOMRIGHT", -12, 2)
  ui.prev = pageButton(f, "Prev")
  ui.prev:SetPoint("RIGHT", ui.next, "LEFT", -2, 0)
  ui.page = f:CreateFontString(nil, "ARTWORK", "R2FHeading")
  ui.page:SetPoint("RIGHT", ui.prev, "LEFT", -6, 0)
  ui.prev:SetScript("OnClick", function()
    state.page = state.page - 1
    UI.PlaySound("IG_ABILITY_PAGE_TURN")
    MacroBook.Refresh()
  end)
  ui.next:SetScript("OnClick", function()
    state.page = state.page + 1
    UI.PlaySound("IG_ABILITY_PAGE_TURN")
    MacroBook.Refresh()
  end)

  local function button(label, w)
    local b = UI.Button(f, "secondary", label)
    b:SetSize(w, 22)
    return b
  end
  f:EnableMouseWheel(true)
  f:SetScript("OnMouseWheel", function(_, delta)
    local before = state.page
    state.page = before - (delta > 0 and 1 or -1)
    MacroBook.Refresh()
    if state.page ~= before then UI.PlaySound("IG_ABILITY_PAGE_TURN") end
  end)
  ui.tidy = button(L.BTN_TIDY, 100)
  ui.tidy:SetPoint("BOTTOMLEFT", 20, 8)
  ui.tidy:SetScript("OnClick", onTidy)
  -- Tooltip also while greyed out in combat, so it can say why (Home's
  -- Quick settings boxes do the same).
  if ui.tidy.SetMotionScriptsWhileDisabled then ui.tidy:SetMotionScriptsWhileDisabled(true) end
  ui.tidy:SetScript("OnEnter", showTidyTip)
  ui.tidy:SetScript("OnLeave", function() GameTooltip:Hide() end)
  ui.options = button(L.BTN_MACRO_OPTIONS, 100)
  ui.options:SetPoint("LEFT", ui.tidy, "RIGHT", 8, 0)
  ui.options:SetScript("OnClick", optionsMenu)
  return f
end

-- Called once by MainWindow with the Macros page frame.
function MacroBook.Build(page)
  book = build(page)
  return book
end

-- MainWindow: the Macros page was hidden (tab switch or window closed).
-- The right-click menu belongs to UIParent, so it has to be closed by hand.
function MacroBook.OnHide()
  if menu then menu:Hide() end
end

-- ---------------------------------------------------------------------------
-- Refresh
-- ---------------------------------------------------------------------------

-- Quick settings replace three Universal macros (ANY/Zoom,
-- ANY/HideGuild, ANY/HidePvP), so the book doesn't show them: offering a
-- macro that costs a slot for something a Home check box does for free would
-- only confuse. They stay in the library (an import still stores them, and a
-- real macro already made from one is still tracked, updated and tidied);
-- they're only left out of the grid here. The test is QuickSettings'
-- exact-id lookup, which also keeps a macro visible while its box can't work
-- (no CVar / SetCVar in this client). A section left empty gets no tab.
local function visibleEntries(sec)
  local out = {}
  for _, e in ipairs(sec.entries) do
    if not R2F.QuickSettings.HidesMacro(e.id) then out[#out + 1] = e end
  end
  return out
end

-- Tabs: Universal, then the sections of class `cls` (the browsed class:
-- your own unless you picked another).
local function collectTabs(browsed)
  local list = {}
  for _, cls in ipairs({ "ANY", browsed }) do
    for _, sec in ipairs(Library.Sections(cls)) do
      sec.entries = visibleEntries(sec)
      if #sec.entries > 0 then list[#list + 1] = sec end
    end
  end
  return list
end

-- The Universal tab's note when the library holds any of the hidden three,
-- so a player who imported them knows where they went.
local function quickSettingsNote()
  for _, item in ipairs(R2F.QuickSettings.ITEMS) do
    if item.macro and Library.Get(item.macro) and R2F.QuickSettings.HidesMacro(item.macro) then
      return L.BOOK_QUICK_SETTINGS
    end
  end
  return ""
end

-- The class the grid shows. A browsed class whose macros are all gone
-- (removed from the library) falls back to your own, so the book can't be
-- stuck on a class that isn't in the picker any more.
local function browsedClass(counts)
  local own = R2F.playerClass
  if state.browse and state.browse ~= own and (counts[state.browse] or 0) > 0 then
    return state.browse
  end
  state.browse = nil
  return own
end

-- Picker entries: your class first (always, even with no class macros: it's
-- the way back, and its view still has Universal), then every other class
-- that has macros, in roster order. Empty when no other class has macros:
-- a picker with one choice would only take space.
local function pickerClasses(counts)
  local own = R2F.playerClass
  local list, seen = {}, {}
  for token in pairs(counts) do
    if token ~= own then seen[token] = true end
  end
  if not next(seen) then return list end
  if own then list[1] = own end
  for _, token in ipairs(CLASS_ORDER) do
    if seen[token] then list[#list + 1] = token; seen[token] = nil end
  end
  local rest = {}
  for token in pairs(seen) do rest[#rest + 1] = token end
  table.sort(rest)
  for _, token in ipairs(rest) do list[#list + 1] = token end
  return list
end

local function refreshPicker(counts, browsed)
  local list = pickerClasses(counts)
  for i, token in ipairs(list) do
    picks[i] = picks[i] or buildPick(book, i)
    local p = picks[i]
    p.cls, p.count = token, counts[token] or 0
    setPickIcon(p, token)
    p:SetChecked(token == browsed)
    p:Show()
  end
  for i = #list + 1, #picks do picks[i]:Hide(); picks[i].cls = nil end
  -- No browsed class = class not read yet (before PLAYER_LOGIN): no label.
  if #list == 0 or not browsed then
    ui.pickLabel:Hide()
    return
  end
  local own = browsed == R2F.playerClass
  ui.pickLabel:ClearAllPoints()
  ui.pickLabel:SetPoint("LEFT", picks[#list], "RIGHT", 10, 0)
  ui.pickLabel:SetText((own and L.PICKER_YOURS or L.PICKER_PREVIEW):format(className(browsed)))
  -- Gold = yours (GameFontNormal's own colour), grey = preview only.
  if own then R2F.Theme.PaintText(ui.pickLabel, "heading") else R2F.Theme.PaintText(ui.pickLabel, "note") end
  ui.pickLabel:Show()
end

local function refreshBottom()
  local acc, maxAcc, char, maxChar = Macros.Counts()
  ui.char:SetText(L.SLOTS_CHARACTER:format(char, maxChar))
  ui.acc:SetText(L.SLOTS_ACCOUNT:format(acc, maxAcc))
  -- Red when full.
  R2F.Theme.PaintText(ui.char, char >= maxChar and "bad" or "body")
  R2F.Theme.PaintText(ui.acc, acc >= maxAcc and "bad" or "body")
  setMeter(ui.charMeter, char, maxChar)
  setMeter(ui.accMeter, acc, maxAcc)
  local combat = R2F.InCombat()
  ui.tidy:SetEnabled(not combat)
end

-- IsVisible, not IsShown: the page keeps its own "shown" flag while the
-- main window is closed or on another tab, and only IsVisible looks at the
-- parents.
local function bookVisible()
  return book ~= nil and book:IsVisible()
end

function MacroBook.Refresh()
  if not bookVisible() then return end
  local counts = Library.ClassCounts()
  local browsed = browsedClass(counts)
  local preview = browsed ~= R2F.playerClass
  refreshPicker(counts, browsed)
  state.tabs = collectTabs(browsed)

  -- Resolve the selected tab by key, so new imports can't shift it.
  local current
  for i, sec in ipairs(state.tabs) do
    if tabKey(sec) == state.key then current = i end
  end
  if not current and #state.tabs > 0 then
    current = 1
    state.key, state.page = tabKey(state.tabs[1]), 1
  end

  for i, sec in ipairs(state.tabs) do
    tabs[i] = tabs[i] or buildTab(book)
    tabs[i].sec = sec
    tabs[i]:SetChecked(i == current)
    tabs[i]:Show()
  end
  layoutTabs(#state.tabs)
  for i = #state.tabs + 1, #tabs do tabs[i]:Hide(); tabs[i].sec = nil end

  local sec = current and state.tabs[current]
  -- Entries for a spell you have not learned yet sort last (and show greyed), the rest keep the site's order.
  local entries = {}
  do
    local late = {}
    for _, e in ipairs(sec and sec.entries or {}) do
      local _, learnLater = Macros.DisplayIcon(e)
      if learnLater and Macros.UsableHere(e) then late[#late + 1] = e else entries[#entries + 1] = e end
    end
    for _, e in ipairs(late) do entries[#entries + 1] = e end
  end
  local pages = math.max(1, math.ceil(#entries / PER_PAGE))
  state.page = math.min(math.max(state.page, 1), pages)

  local onBars = Macros.NamesOnBars()
  local first = (state.page - 1) * PER_PAGE
  for i, b in ipairs(slots) do
    local e = entries[first + i]
    b.entry = e
    if e then
      -- Another class's macro (browsing): read-only, shown grey like
      -- an unusable spellbook entry. Its subtext is the group, never
      -- "Learn later": this character will never learn that spell.
      b.readOnly = not Macros.UsableHere(e)
      local tex, learnLater = Macros.DisplayIcon(e)
      if b.readOnly then learnLater = false end
      -- No icon the client can name (an unlearned spell, another class's macro): our own padlock tile in Codex, not the
      -- game's question mark.
      if R2F.Deco.On() and type(tex) == "string" and tex:lower():find("questionmark", 1, true) then
        b.icon:SetTexture(LOCKED)
        b.icon:SetDesaturated(learnLater or b.readOnly)
      else
        b.icon:SetTexture(tex)
        b.icon:SetDesaturated(learnLater or b.readOnly)
      end
      b.name:SetText(e.short)
      b.sub:SetText(learnLater and L.LEARN_LATER or groupLabel(e.group))
      -- The gold check is THIS character's action bars even while browsing:
      -- it's real game state (an account-slot macro made on another
      -- character can sit on this one's bars), so it's never blanked.
      b.onBars = Macros.OnBars(e.id, onBars)
      b.check:SetShown(b.onBars)
      b.arrow:SetShown(Library.Changed(e.id) ~= nil)
      b:Show()
    else
      b.onBars, b.readOnly = false, false
      b.arrow:Hide()
      b:Hide()
    end
  end

  ui.page:SetText(L.PAGE:format(state.page, pages))
  ui.prev:SetEnabled(state.page > 1)
  ui.next:SetEnabled(state.page < pages)

  if Library.Count() == 0 then
    ui.empty:SetText(L.EMPTY_LIBRARY)
  elseif #state.tabs == 0 then
    ui.empty:SetText(L.EMPTY_CLASS)
  else
    ui.empty:SetText("")
  end
  local onUniversal = (not sec) or sec.class == "ANY"
  local lines = {}
  -- Previewing another class: on every tab, say it's read-only and
  -- that the counters / gold checks still describe the character you play.
  if preview then lines[#lines + 1] = L.BROWSE_NOTE:format(className(browsed)) end
  if onUniversal then
    lines[#lines + 1] = quickSettingsNote()
  end
  local shown = {}
  for _, text in ipairs(lines) do
    if text ~= "" then shown[#shown + 1] = text end
  end
  ui.other:SetText(table.concat(shown, "\n"))

  refreshBottom()
end

-- ACTIONBAR_SLOT_CHANGED fires once per changed slot (a bar swap can fire
-- dozens at once), so markers refresh at most every 0.2 s, and only while open.
local pending = false
function MacroBook.RequestRefresh()
  if not bookVisible() or pending then return end
  if not (C_Timer and C_Timer.After) then MacroBook.Refresh(); return end
  pending = true
  C_Timer.After(0.2, function() pending = false; MacroBook.Refresh() end)
end

function MacroBook.SetCombat()
  if bookVisible() then refreshBottom() end
end

-- Open the main window on the Macros tab.
function MacroBook.Show()
  R2F.MainWindow.Show("macros")
end

-- Close the window if it's showing the book, else open it on the book.
function MacroBook.Toggle()
  R2F.MainWindow.Toggle("macros")
end

function MacroBook.IsShown()
  return bookVisible()
end

-- Open on a given section's tab (after an import). A section of another
-- class opens that class's preview: the import was the player choosing that
-- class on the site, so showing what just arrived is no surprise. Import
-- prefers a new Universal / own-class section when there is one
-- (Import.Diff's firstNewOwn), so a mixed import still lands on your class.
-- Universal / own class: back to your own view.
function MacroBook.ShowSection(cls, section)
  if cls and section then
    state.browse = (cls ~= "ANY" and cls ~= R2F.playerClass) and cls or nil
    state.key, state.page = cls .. "\0" .. section, 1
  end
  MacroBook.Show()
end

-- Class picker click: show Universal + that class, on the class's
-- first section (that's what the player asked to see), else Universal.
-- Your own class = nil, the default view.
function MacroBook.Browse(cls)
  state.browse = (cls ~= R2F.playerClass) and cls or nil
  local secs = Library.Sections(cls)
  state.key = secs[1] and tabKey(secs[1]) or nil
  state.page = 1
  MacroBook.Refresh()
end

-- The class the book shows right now (tests, /dump): your own unless browsing.
function MacroBook.BrowsedClass()
  return state.browse or R2F.playerClass
end
