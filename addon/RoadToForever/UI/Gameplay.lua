-- UI/Gameplay.lua: the Tweaks tab.
--
-- A rail of plain text categories on the left (not buttons), the page you picked on the right:
--   Quests            auto-accept, auto turn-in, skip the NPC chat, reward prices, track-all box
--   Vendors and mail  auto-repair, auto-sell grey items, fast looting, mail list
--   Chat and screen   hide red errors, XP numbers, copy-chat button, decline duels
--   Bags              free bag slots, sort, movable bags
--   Action bars       range, resource and cooldown colouring
--   Alerts            the "ability ready" alert (its size and outline unfold under it), timers, rare finder
--   Reminders         your class's on-screen icons (UI/Reminders.lua draws the list)
--   Arrow             the waypoint arrow: size, look and a live preview
--   Game              the six quick settings of the game itself (UI/Settings.lua)
-- The rail shows how many things are on in each category. Every feature is one row: a switch with a plain name and one
-- grey line saying what it does (the tooltip has the full text). A row with options gets a chevron; the options show
-- only while the feature is on and unfolded. All ship OFF. A feature the client can't do is greyed out with the reason
-- in its tooltip. The page you last used is remembered. These controls only write SavedVariables or ask the client for
-- a setting, so they stay usable in combat.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI
local Gameplay = R2F.Gameplay

local Tab = {}
R2F.GameplayTab = Tab

-- The page stays inside the content rectangle (UI.CONTENT, 656 x 480): the rail, then a header and the scroll view.
local RAIL_X, RAIL_W, RAIL_ROW = 4, 148, 30
local PAGE_X = 164
local SCROLL_W, SCROLL_H = 470, 424
local ROW_W = 452
local OPT_H = 100        -- height of an unfolded options block

local page
local boxes = {}          -- feature key -> check button
local pages = {}          -- page key -> container frame
local blocks = {}         -- page key -> { { f = frame, h = number or function, show = function }, ... }
local rail = {}           -- page key -> rail entry
local pageHeight = {}
local outlineButtons = {} -- "none" / "thin" / "thick" -> button (the Alerts options)
local styleButtons = {}   -- arrow look: "flat" / "gilded" -> button
local arrowButtons = {}   -- arrow size: "small" / "medium" / "large" -> button
local chevrons = {}       -- feature key -> chevron button
local sizeSlider, sizeText, alertOpts, preview
local bagBoxes = {}       -- Movable bags / Lock bags (Bags.lua), on the Bags page
local scroll, content, header, resetButton, bar

-- page key -> label key and the features on it (in this order)
Tab.PAGES = {
  { key = "quests", label = "GP_PAGE_QUESTS",
    features = { "questaccept", "questturnin", "gossipshop", "rewardvalue", "questzone" } },
  { key = "vendors", label = "GP_PAGE_VENDORS",
    features = { "repair", "sellgray", "ankhs", "fastloot", "mailalts" } },
  { key = "screen", label = "GP_PAGE_SCREEN", features = { "errorfilter", "xpbar", "copychat", "duels" } },
  { key = "bags", label = "GP_PAGE_BAGS", features = { "bagslots", "hidebagbar", "bagsort" } },
  { key = "alerts", label = "GP_PAGE_ALERTS",
    features = { "reactalert", "reactlock", "reactblizz", "training", "flighttimer", "rarefinder", "avcount", "pvpcount" } },
  { key = "arrow", label = "GP_PAGE_ARROW", features = { "corpsearrow", "tomtomshim" } },
  { key = "icons", label = "GP_PAGE_ICONS", features = {} },
  { key = "bars", label = "GP_PAGE_BARS", features = { "barrange", "barresource", "barcd", "barcdbig" } },
  { key = "game", label = "GP_PAGE_GAME", features = {} },   -- the game's own settings (UI/Settings.lua)
}

-- The rail lists the categories in the order of the review (the PAGES order stays: tests and saved keys use it).
Tab.RAIL_ORDER = { "quests", "vendors", "screen", "bags", "bars", "alerts", "icons", "arrow", "game" }

local function visible()
  return page ~= nil and page:IsVisible()
end

local function pageDef(key)
  for _, pg in ipairs(Tab.PAGES) do if pg.key == key then return pg end end
end

local function byKey()
  local map = {}
  for _, def in ipairs(Gameplay.FEATURES) do map[def.key] = def end
  return map
end

local function openTable() return R2F.RemindersTab.OpenGroups() end

-- ---------------------------------------------------------------------------
-- Counts and which categories apply
-- ---------------------------------------------------------------------------

-- How many things are on in a category (the number on the rail).
local function countOn(key)
  local pg = pageDef(key)
  if not pg then return 0 end
  local n = 0
  for _, f in ipairs(pg.features) do
    if Gameplay.IsOn(f) then n = n + 1 end
  end
  if key == "icons" then n = n + R2F.RemindersTab.OnCount() end
  if key == "bags" then
    if R2F.Bags.IsMovable() then n = n + 1 end
    if R2F.Bags.IsLocked() then n = n + 1 end
  end
  return n
end

-- A category with nothing the client can do (every feature unavailable and no other content) is left off the rail.
local function applies(key)
  local pg = pageDef(key)
  if not pg or #pg.features == 0 then return true end
  local defs = byKey()
  for _, f in ipairs(pg.features) do
    if defs[f] and Gameplay.Available(defs[f]) then return true end
  end
  if key == "bags" and R2F.Bags.Available() then return true end
  return false
end

-- ---------------------------------------------------------------------------
-- The rail
-- ---------------------------------------------------------------------------

local function paintRail(e, sel)
  R2F.Theme.PaintText(e.label, sel and "tabOn" or "body")
  e.mark:SetShown(sel)
  e.band:SetShown(sel)
end

local function buildRail(f)
  -- The rail sits in its own recess with a rule on its right edge, so it reads as a menu and not as page text.
  local bg = f:CreateTexture(nil, "BACKGROUND")
  bg:SetPoint("TOPLEFT", 0, 0)
  bg:SetPoint("BOTTOMLEFT", 0, 0)
  bg:SetWidth(RAIL_X + RAIL_W + 4)
  R2F.Theme.PaintTex(bg, "inset")
  local rule = f:CreateTexture(nil, "BORDER")
  rule:SetPoint("TOPLEFT", bg, "TOPRIGHT", 0, 0)
  rule:SetPoint("BOTTOMLEFT", bg, "BOTTOMRIGHT", 0, 0)
  rule:SetWidth(1)
  R2F.Theme.PaintTex(rule, "hairline")
  for _, key in ipairs(Tab.RAIL_ORDER) do
    local pg = pageDef(key)
    local b = CreateFrame("Button", nil, f)
    b:SetSize(RAIL_W, RAIL_ROW - 2)
    b.hl = b:CreateTexture(nil, "HIGHLIGHT")
    b.hl:SetAllPoints()
    R2F.Theme.PaintTex(b.hl, "inset")
    b.band = b:CreateTexture(nil, "BACKGROUND")
    b.band:SetAllPoints()
    R2F.Theme.PaintTex(b.band, "glow")
    b.band:SetAlpha(0.45)
    b.mark = b:CreateTexture(nil, "OVERLAY")
    b.mark:SetSize(3, RAIL_ROW - 2)
    b.mark:SetPoint("LEFT", 0, 0)
    R2F.Theme.PaintTex(b.mark, "accentTex")
    b.label = b:CreateFontString(nil, "ARTWORK", "R2FHeading")
    b.label:SetPoint("LEFT", 12, 0)
    b.label:SetText(L[pg.label])
    b.count = b:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
    b.count:SetPoint("RIGHT", -8, 0)
    R2F.Theme.PaintText(b.count, "dim")
    b.pageKey, b.r2fText = key, L[pg.label]
    b:SetScript("OnClick", function() Tab.ShowPage(key) end)
    rail[key] = b
  end
end

-- Puts the categories that apply in a column, a divider before the Game page.
function Tab.LayoutRail()
  local y = -8
  for _, key in ipairs(Tab.RAIL_ORDER) do
    local b = rail[key]
    if b then
      local show = applies(key)
      b:SetShown(show)
      if show then
        if key == "game" then y = y - 10 end
        b:ClearAllPoints()
        b:SetPoint("TOPLEFT", RAIL_X, y)
        y = y - RAIL_ROW
      end
    end
  end
end

local function refreshRail(current)
  for key, b in pairs(rail) do
    paintRail(b, key == current)
    local n = key ~= "game" and countOn(key) or 0
    b.count:SetText(n > 0 and tostring(n) or "")
  end
end

-- ---------------------------------------------------------------------------
-- Rows and blocks
-- ---------------------------------------------------------------------------

-- Stacks a page's blocks, hides those whose `show` says no, and sets the scroll height.
local function relayout(key)
  local y, list = -8, blocks[key]
  if not list then return end
  for _, blk in ipairs(list) do
    local show = blk.show == nil or blk.show()
    blk.f:SetShown(show)
    if show then
      local h = type(blk.h) == "function" and blk.h() or blk.h
      blk.f:ClearAllPoints()
      blk.f:SetPoint("TOPLEFT", pages[key], "TOPLEFT", blk.x or 0, y)
      y = y - h
    end
  end
  local h = -y + 16
  if key == "icons" then h = math.max(h, R2F.RemindersTab.height or 0) + 16 end
  pageHeight[key] = h
  if Tab.CurrentPage() == key then Tab.SetContentHeight(h) end
end

local function add(key, f, h, show, x)
  blocks[key] = blocks[key] or {}
  table.insert(blocks[key], { f = f, h = h, show = show, x = x })
  return f
end

-- One feature: a switch with its plain name and a grey one-line hint under it, as wide as the page.
local function addRow(key, def)
  local row = CreateFrame("Frame", nil, pages[key])
  row:SetSize(ROW_W, 40)
  local b = UI.CheckButton(row, L[def.title])
  b:SetPoint("TOPLEFT", 2, -4)
  if b.SetMotionScriptsWhileDisabled then b:SetMotionScriptsWhileDisabled(true) end
  b:SetScript("OnClick", function()
    Gameplay.SetOn(def.key, not Gameplay.IsOn(def.key))
    Tab.Refresh()
  end)
  b:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:AddLine(L[def.title], 1, 1, 1)
    GameTooltip:AddLine(L[def.tip], 1, 0.82, 0, true)
    if not Gameplay.Available(def) then GameTooltip:AddLine(L.GP_UNAVAILABLE, 1, 0.1, 0.1, true) end
    GameTooltip:Show()
  end)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
  boxes[def.key] = b
  local hint = L[def.title .. "_HINT"]
  local h = 28
  if hint then
    local fs = row:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
    fs:SetPoint("TOPLEFT", 30, -24)
    fs:SetWidth(ROW_W - 70)
    fs:SetJustifyH("LEFT")
    fs:SetText(hint)
    local fh = fs.GetStringHeight and fs:GetStringHeight() or 14
    h = 28 + math.max(14, fh) + 4
  end
  row:SetHeight(h)
  add(key, row, h)
  return row
end

-- A chevron on a row whose feature has options; it shows only while the feature is on.
local function addChevron(row, key)
  local c = UI.Button(row, "secondary", "+")
  c:SetSize(24, 20)
  c:SetPoint("TOPRIGHT", -2, -3)
  c:SetScript("OnClick", function()
    local open = openTable()
    open[key] = not open[key] or nil
    Tab.Refresh()
  end)
  c:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:AddLine(L.GP_UNFOLD_TIP, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  c:SetScript("OnLeave", function() GameTooltip:Hide() end)
  chevrons[key] = c
end

-- Movable bags / Lock bags: not features (no SavedVariables toggle of ours), so their own boxes.
local function addBagBox(key, label, tip, onClick)
  local row = CreateFrame("Frame", nil, pages[key])
  row:SetSize(ROW_W, 28)
  local b = UI.CheckButton(row, label)
  b:SetPoint("TOPLEFT", 2, -4)
  if b.SetMotionScriptsWhileDisabled then b:SetMotionScriptsWhileDisabled(true) end
  b:SetScript("OnClick", function() onClick() Tab.Refresh() end)
  b:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:AddLine(label, 1, 1, 1)
    GameTooltip:AddLine(tip, 1, 0.82, 0, true)
    if not R2F.Bags.Available() then
      GameTooltip:AddLine(L.BAGS_UNAVAILABLE, 1, 0.1, 0.1, true)
    elseif R2F.InCombat() then
      GameTooltip:AddLine(L.QS_TIP_COMBAT, 1, 0.1, 0.1, true)
    end
    GameTooltip:Show()
  end)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
  bagBoxes[#bagBoxes + 1] = b
  add(key, row, 30)
end

local function newSlider(parent, x, y, width)
  local sl = CreateFrame("Slider", nil, parent, "OptionsSliderTemplate")
  sl:SetPoint("TOPLEFT", x, y)
  sl:SetWidth(width)
  sl:SetMinMaxValues(50, 250)
  sl:SetValueStep(10)
  if sl.SetObeyStepOnDrag then sl:SetObeyStepOnDrag(true) end
  for _, part in ipairs({ "Low", "High", "Text" }) do
    if sl[part] then sl[part]:SetText("") end
  end
  UI.Slider(sl)
  return sl
end

-- The alert text options, unfolded under "ability ready alert".
local function buildAlertOptions(key)
  local f = CreateFrame("Frame", nil, pages[key])
  f:SetSize(ROW_W, OPT_H)
  sizeText = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  sizeText:SetPoint("TOPLEFT", 30, -6)
  sizeSlider = newSlider(f, 32, -30, 260)
  sizeSlider:SetScript("OnValueChanged", function(_, v)
    local d = R2F.Library.db.fct
    v = math.max(50, math.min(250, math.floor(v / 10 + 0.5) * 10))
    sizeText:SetText(L.GP_ALERT_SIZE:format(v))
    if math.abs(v / 100 - d.textScale) > 0.001 then
      d.textScale = v / 100
      Gameplay.ApplyAlertStyle()
      Tab.Refresh()
    end
  end)
  local ol = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  ol:SetPoint("TOPLEFT", 30, -54)
  ol:SetText(L.GP_ALERT_OUTLINE)
  local bx = 30
  for _, k in ipairs({ "none", "thin", "thick" }) do
    local ob = UI.Button(f, "segment", L["GP_OUTLINE_" .. k:upper()])
    ob:SetSize(64, 22)
    ob:SetPoint("TOPLEFT", bx, -72)
    ob:SetScript("OnClick", function()
      R2F.Library.db.fct.outline = k
      Gameplay.ApplyAlertStyle()
      Tab.Refresh()
    end)
    outlineButtons[k] = ob
    bx = bx + 68
  end
  alertOpts = f
  add(key, f, OPT_H, function() return Gameplay.IsOn("reactalert") and openTable().reactalert == true end)
end

-- The arrow's size and look, with a live preview of the look.
local function buildArrowOptions(key)
  local f = CreateFrame("Frame", nil, pages[key])
  f:SetSize(ROW_W, OPT_H)
  local al = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  al:SetPoint("TOPLEFT", 4, -4)
  al:SetText(L.NAV_SIZE)
  local bx = 4
  for _, k in ipairs(R2F.Nav.SIZE_ORDER) do
    local ab = UI.Button(f, "segment", L["NAV_SIZE_" .. k:upper()])
    ab:SetSize(64, 22)
    ab:SetPoint("TOPLEFT", bx, -22)
    ab.navSize = k
    ab:SetScript("OnClick", function() R2F.Nav.SetSize(k) Tab.Refresh() end)
    arrowButtons[k] = ab
    bx = bx + 68
  end
  local sl = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  sl:SetPoint("TOPLEFT", 4, -54)
  sl:SetText(L.NAV_STYLE)
  bx = 4
  local widths = { gilded = 66, flat = 54 }
  for _, k in ipairs(R2F.Nav.STYLE_ORDER) do
    local sb = UI.Button(f, "segment", L["NAV_STYLE_" .. k:upper()])
    sb:SetSize(widths[k], 22)
    sb:SetPoint("TOPLEFT", bx, -72)
    sb:SetScript("OnClick", function() R2F.Nav.SetStyle(k) Tab.Refresh() end)
    styleButtons[k] = sb
    bx = bx + widths[k] + 4
  end
  -- The preview: the picture the arrow shows on screen, in the look and size you picked.
  local pv = CreateFrame("Frame", nil, f)
  pv:SetSize(110, 96)
  pv:SetPoint("TOPRIGHT", -20, -2)
  pv.tex = pv:CreateTexture(nil, "ARTWORK")
  pv.tex:SetPoint("CENTER", 0, 8)
  pv.label = pv:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
  pv.label:SetPoint("BOTTOM", 0, 0)
  pv.label:SetText(L.NAV_PREVIEW)
  preview = pv
  add(key, f, OPT_H)
end

local function refreshPreview()
  if not preview then return end
  local st = R2F.Nav.STYLES[R2F.Nav.Style()]
  preview.tex:SetTexture(st.tex)
  if st.sheet then
    preview.tex:SetTexCoord(R2F.Nav.FrameCoords(0))
    preview.tex:SetSize(64, 64)
  else
    preview.tex:SetTexCoord(0, 1, 0, 1)
    preview.tex:SetSize(st.size, st.size)
  end
  local scale = ({ small = 0.7, medium = 1, large = 1.3 })[R2F.Nav.Size()] or 1
  preview.tex:SetScale(scale)
end

-- ---------------------------------------------------------------------------
-- Refresh, pages, reset
-- ---------------------------------------------------------------------------

-- Our own thin scroll bar (a track and a thumb) in place of the game template's, whose arrow buttons draw as stray icons.
local function maxScroll()
  return math.max((scroll.r2fContentHeight or 0) - SCROLL_H, 0)
end

local function placeThumb()
  local m = maxScroll()
  bar.track:SetShown(m > 0)
  if m <= 0 then return end
  local ch = scroll.r2fContentHeight
  local th = math.max(28, SCROLL_H * SCROLL_H / ch)
  bar.thumb:SetHeight(th)
  bar.thumb:ClearAllPoints()
  bar.thumb:SetPoint("TOP", bar.track, "TOP", 0, -((scroll:GetVerticalScroll() or 0) / m) * (SCROLL_H - th))
end

local function setScroll(v)
  scroll:SetVerticalScroll(math.max(0, math.min(v, maxScroll())))
  placeThumb()
end

function Tab.SetContentHeight(h)
  content:SetHeight(h)
  scroll.r2fContentHeight = h
  if (scroll:GetVerticalScroll() or 0) > maxScroll() then scroll:SetVerticalScroll(maxScroll()) end
  placeThumb()
end

local function onWheel(_, delta)
  setScroll((scroll:GetVerticalScroll() or 0) - delta * 40)
end

local function buildBar(f)
  local track = CreateFrame("Frame", nil, f)
  track:SetSize(8, SCROLL_H)
  track:SetPoint("TOPLEFT", f, "TOPLEFT", PAGE_X - 6 + SCROLL_W + 4, -40)
  track.tex = track:CreateTexture(nil, "BACKGROUND")
  track.tex:SetAllPoints()
  R2F.Theme.PaintTex(track.tex, "inset")
  local thumb = CreateFrame("Button", nil, track)
  thumb:SetWidth(8)
  thumb.tex = thumb:CreateTexture(nil, "ARTWORK")
  thumb.tex:SetAllPoints()
  R2F.Theme.PaintTex(thumb.tex, "accentTex")
  thumb.tex:SetAlpha(0.7)
  thumb:RegisterForClicks("LeftButtonDown", "LeftButtonUp")
  thumb:SetScript("OnMouseDown", function(self)
    local _, y = GetCursorPosition()
    self.dragY, self.dragFrom = y / self:GetEffectiveScale(), scroll:GetVerticalScroll() or 0
    self:SetScript("OnUpdate", function(me)
      local _, cy = GetCursorPosition()
      local travel = SCROLL_H - me:GetHeight()
      if travel > 0 then setScroll(me.dragFrom + (me.dragY - cy / me:GetEffectiveScale()) / travel * maxScroll()) end
    end)
  end)
  thumb:SetScript("OnMouseUp", function(self) self:SetScript("OnUpdate", nil) end)
  bar = { track = track, thumb = thumb }
end

function Tab.CurrentPage()
  return R2F.Library.db.settings.gameplayPage
end

local function refresh()
  if not visible() then return end
  for _, def in ipairs(Gameplay.FEATURES) do
    local b = boxes[def.key]
    if b then
      local ok = Gameplay.Available(def)
      b:SetChecked(Gameplay.IsOn(def.key))
      b:SetEnabled(ok)
      if ok then R2F.Theme.PaintText(b.r2fLabel, "body") else R2F.Theme.PaintText(b.r2fLabel, "disabled") end
    end
  end
  local open = openTable()
  for key, c in pairs(chevrons) do
    c:SetShown(Gameplay.IsOn(key))
    c:SetText(open[key] and "-" or "+")
  end
  if sizeSlider then
    local d = R2F.Library.db.fct
    sizeSlider:SetValue(d.textScale * 100)
    sizeText:SetText(L.GP_ALERT_SIZE:format(d.textScale * 100 + 0.5))
    for k, b in pairs(outlineButtons) do R2F.Deco.SetSelected(b, k == d.outline) end
  end
  if next(styleButtons) then
    local look, size = R2F.Nav.Style(), R2F.Nav.Size()
    for k, b in pairs(styleButtons) do R2F.Deco.SetSelected(b, k == look) end
    for k, b in pairs(arrowButtons) do R2F.Deco.SetSelected(b, k == size) end
    refreshPreview()
  end
  local bagsOk = R2F.Bags.Available() and not R2F.InCombat()
  for _, b in ipairs(bagBoxes) do
    b:SetEnabled(bagsOk)
    if bagsOk then R2F.Theme.PaintText(b.r2fLabel, "body") else R2F.Theme.PaintText(b.r2fLabel, "disabled") end
  end
  if bagBoxes[1] then
    bagBoxes[1]:SetChecked(R2F.Bags.IsMovable())
    bagBoxes[2]:SetChecked(R2F.Bags.IsLocked())
  end
  R2F.RemindersTab.Refresh()
  R2F.Settings.Refresh()
  local cur = Tab.CurrentPage()
  relayout(cur)
  refreshRail(cur)
end

function Tab.ShowPage(key)
  if not pages[key] or not applies(key) then key = Tab.PAGES[1].key end
  for k, p in pairs(pages) do p:SetShown(k == key) end
  R2F.Library.db.settings.gameplayPage = key
  header:SetText(L[pageDef(key).label])
  -- The Game page changes the game's settings: no "reset" there.
  resetButton:SetShown(key ~= "game")
  Tab.SetContentHeight(pageHeight[key] or 100)
  setScroll(0)
  Tab.LayoutRail()
  refresh()
end

-- Turns every box on the page you are on off again (the defaults), folds its options and puts the alert text style back.
-- On the Reminders page it switches the reminders off.
function Tab.ResetPage()
  local key = Tab.CurrentPage()
  local pg = pageDef(key)
  if pg then
    local open = openTable()
    for _, f in ipairs(pg.features) do
      if Gameplay.IsOn(f) then Gameplay.SetOn(f, false) end
      open[f] = nil   -- folded again, as a fresh page is
    end
    if key == "icons" then
      for _, def in ipairs(R2F.Reminders.ForPlayer()) do
        if def.module.Db().shown then def.module.SetShown(false) end
        open[def.key] = nil
      end
    end
    if key == "alerts" then
      local d = R2F.Library.db.fct
      d.textScale, d.outline = 1, "none"
      Gameplay.ApplyAlertStyle()
    elseif key == "arrow" then
      R2F.Nav.SetSize("medium")
      R2F.Nav.SetStyle("gilded")
    end
  end
  refresh()
end

-- Called once by MainWindow with the Gameplay page frame.
function Tab.Build(f)
  page = f
  local defs = byKey()

  buildRail(f)

  header = f:CreateFontString(nil, "ARTWORK", "R2FHeadingLarge")
  header:SetPoint("TOPLEFT", PAGE_X, -8)

  -- A small danger text button in the page header; asks first.
  resetButton = UI.Button(f, "danger", L.GP_RESET_PAGE)
  resetButton:SetSize(96, 20)
  resetButton:SetPoint("TOPRIGHT", -14, -8)
  resetButton:SetScript("OnClick", function()
    UI.Confirm(L.GP_RESET_CONFIRM, L.GP_RESET_PAGE, L.BTN_CANCEL, function() Tab.ResetPage() end, "danger")
  end)
  resetButton:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
    GameTooltip:AddLine(L.GP_RESET_TIP, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  resetButton:SetScript("OnLeave", function() GameTooltip:Hide() end)

  scroll = CreateFrame("ScrollFrame", "R2FGameplayScroll", f)
  buildBar(f)
  scroll:SetPoint("TOPLEFT", PAGE_X - 6, -40)
  scroll:SetSize(SCROLL_W, SCROLL_H)
  content = CreateFrame("Frame", nil, scroll)
  content:SetSize(SCROLL_W, 100)
  scroll:SetScrollChild(content)
  scroll:EnableMouseWheel(true)
  scroll:SetScript("OnMouseWheel", onWheel)

  for _, pg in ipairs(Tab.PAGES) do
    local c = CreateFrame("Frame", nil, content)
    c:SetPoint("TOPLEFT", 0, 0)
    c:SetSize(SCROLL_W, 400)
    pages[pg.key] = c
    for _, key in ipairs(pg.features) do
      if defs[key] then
        local row = addRow(pg.key, defs[key])
        if key == "reactalert" then
          addChevron(row, "reactalert")
          buildAlertOptions(pg.key)
        end
      end
    end
    if pg.key == "bags" then
      addBagBox(pg.key, L.BAGS_MOVABLE, L.BAGS_MOVABLE_TIP, function() R2F.Bags.SetMovable(not R2F.Bags.IsMovable()) end)
      addBagBox(pg.key, L.BAGS_LOCK, L.BAGS_LOCK_TIP, function() R2F.Bags.SetLock(not R2F.Bags.IsLocked()) end)
    elseif pg.key == "arrow" then
      buildArrowOptions(pg.key)
    elseif pg.key == "game" then
      local holder = CreateFrame("Frame", nil, c)
      holder:SetSize(ROW_W, 250)
      local bottom = R2F.Settings.BuildQuick(holder, 0, 0)
      holder:SetHeight(-bottom + 10)
      add(pg.key, holder, -bottom + 10)
    elseif pg.key == "icons" then
      R2F.RemindersTab.BuildList(c, 0, -8, ROW_W)
      -- Unfolding a reminder changes the page's height.
      R2F.RemindersTab.OnReflow = function()
        pageHeight.icons = (R2F.RemindersTab.height or 100) + 24
        if Tab.CurrentPage() == "icons" then Tab.SetContentHeight(pageHeight.icons) end
      end
      blocks.icons = nil
      pageHeight.icons = (R2F.RemindersTab.height or 100) + 24
    end
    if blocks[pg.key] == nil and pg.key ~= "icons" then
      -- A page that holds only rows is stacked by relayout; one with nothing gets the plain note.
      blocks[pg.key] = {}
    end
    if pg.key ~= "icons" and pg.key ~= "game" and pg.key ~= "arrow" and pg.key ~= "bags" then
      local note = c:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
      note:SetWidth(ROW_W - 10)
      note:SetJustifyH("LEFT")
      note:SetText(pg.key == "alerts" and L.GP_ALERTS_NOTE or L.GP_NOTE)
      add(pg.key, note, 40, nil, 4)
    end
    c:Hide()
    relayout(pg.key)
  end
  Tab.LayoutRail()
  Tab.ShowPage(R2F.Library.db.settings.gameplayPage or Tab.PAGES[1].key)
  return f
end

Tab.Refresh = refresh

-- The pieces the tests look at.
function Tab.Frames()
  return { track = bar.track, thumb = bar.thumb, rail = rail, chevrons = chevrons, alertOpts = alertOpts,
           preview = preview, resetButton = resetButton }
end

function Tab.Show()
  R2F.MainWindow.Show("gameplay")
end
