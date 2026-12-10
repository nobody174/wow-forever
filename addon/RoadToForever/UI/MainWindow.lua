-- UI/MainWindow.lua: the one Road to Forever window.
--
-- 680 x 560: a title bar (logo, page name, settings cog, close), a strip of tabs under it, and one content rectangle
-- (UI.CONTENT, 656 x 480) that every page is built into:
--   Home     -> UI/Home.lua          Macros  -> UI/MacroBook.lua
--   Talents  -> UI/TalentPanel.lua   Tweaks  -> UI/Gameplay.lua
--   PvP      -> UI/PvP.lua         BiZMe!  -> UI/BiZMe.lua
--   Training -> UI/Training.lua      the cog -> UI/Options.lua (with UI/Settings.lua and UI/SetupTab.lua)
-- Both looks use this one layout.
--
-- Size: the chosen size, lowered so the window never takes more than 85% of the screen's height. Combat: by default
-- the window closes when a fight starts; kept open (or opened during one) it fades its background and shows a band
-- that says changes are paused.
--
-- Saved in R2FDB.settings: windowPos (by UI.FlatWindow when dragged), lastTab, menuScale (0.7 to 1.3), menuAlpha
-- (0.7 to 1), combatClose, combatReopen. Esc closes it (UISpecialFrames). Spellbook sounds.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI

local MainWindow = {}
R2F.MainWindow = MainWindow

MainWindow.TABS = { "home", "talents", "training", "bizme", "pvp", "macros", "gameplay", "options" }
local TAB_INDEX = {}  -- membership check
for i, key in ipairs(MainWindow.TABS) do TAB_INDEX[key] = i end
-- The tab strip, left to right; "options" opens from the cog.
MainWindow.STRIP = { "home", "talents", "training", "bizme", "pvp", "macros", "gameplay" }
-- Tabs that were folded into the settings page.
local ALIAS = { settings = "options", setup = "options" }
local TITLES = { home = "TITLE_HOME", macros = "TITLE_MACROS", talents = "TITLE_TALENTS",
                 gameplay = "TITLE_GAMEPLAY", training = "TITLE_TRAINING", pvp = "TITLE_PVP", bizme = "TITLE_BIZME",
                 options = "TITLE_OPTIONS" }
local LABELS = { home = "TAB_HOME", macros = "TAB_MACROS", talents = "TAB_TALENTS",
                 gameplay = "TAB_GAMEPLAY", training = "TAB_TRAINING", pvp = "TAB_PVP", bizme = "TAB_BIZME" }
local LOGO = "Interface\\AddOns\\RoadToForever\\media\\logo128"

local frame
local pages, tabButtons = {}, {}   -- tabButtons: key -> tab on the strip
local current            -- key of the page showing (kept while the window is closed)

local function settings() return R2F.Library.db.settings end

-- Page hooks: what to call when a page becomes visible / goes away.
local function refreshPage(key)
  if key == "home" then
    R2F.Home.Refresh()
  elseif key == "macros" then
    R2F.MacroBook.Refresh()
  elseif key == "talents" then
    R2F.TalentPanel.Refresh()
  elseif key == "gameplay" then
    R2F.GameplayTab.Refresh()
  elseif key == "training" then
    R2F.TrainingTab.Refresh()
  elseif key == "pvp" then
    R2F.PvPTab.Refresh()
  elseif key == "bizme" then
    R2F.BiZMeTab.Refresh()
  elseif key == "options" then
    R2F.Options.Refresh()
  end
end

local function pageHidden(key)
  if key == "macros" then R2F.MacroBook.OnHide() end
  if key == "talents" then R2F.TalentPanel.OnHide() end
  if key == "home" then R2F.Home.OnHide() end
end

-- ---------------------------------------------------------------------------
-- Layout
-- ---------------------------------------------------------------------------

local WIN_W, WIN_H = 680, 560
local TOP_H, TAB_H, BAND_H = 34, 26, 14
local PAGE_Y = -(TOP_H + TAB_H + BAND_H)
local PAGE_X = math.floor((WIN_W - UI.CONTENT.w) / 2)
local MAX_SCREEN = 0.85      -- the share of the screen's height the window may take
local COMBAT_ALPHA = 0.6     -- the most opaque the background is in a fight
local GOLD = { 1, 0.82, 0 }

local selectedKey
local reopen                 -- closed for a fight, to be opened after it

local function showSelected(key)
  selectedKey = key
  for k, b in pairs(tabButtons) do R2F.Deco.SetSelected(b, k == key) end
end

-- The chosen size, lowered when the window would not fit the screen.
function MainWindow.Scale()
  local want = settings().menuScale
  local h = UIParent.GetHeight and UIParent:GetHeight()
  if type(h) == "number" and h > 0 then want = math.min(want, MAX_SCREEN * h / WIN_H) end
  return want
end

-- The title bar always wears the addon's logo (the spec sigil lives on the talent page and Home plate).
function MainWindow.UpdateIdentity()
  if not frame then return end
  local logo = frame.r2fLogo
  logo:SetTexture(LOGO)
  logo:SetTexCoord(0, 1, 0, 1)
  logo:SetVertexColor(1, 1, 1)
end

-- Apply the saved size and opacity. The backdrop frame carries the opacity
-- (text and controls stay fully readable).
function MainWindow.ApplyLook()
  if not frame then return end
  local st = settings()
  frame:SetScale(MainWindow.Scale())
  frame:SetBackdropColor(0, 0, 0, 0)
  local th = R2F.Theme.Get(st.theme)
  local bg, ru = th.bg, th.rule
  local combat = R2F.InCombat()
  local alpha = combat and math.min(st.menuAlpha, COMBAT_ALPHA) or st.menuAlpha
  frame.r2fBgTex:SetColorTexture(bg[1], bg[2], bg[3], R2F.Theme.PanelAlpha(th, alpha))
  frame.r2fRule:SetColorTexture(ru[1], ru[2], ru[3], th.ruleAlpha)
  -- Classic keeps Blizzard's dialog border exactly as it was. Codex hides it (the dialog art is a fixed bronze texture
  -- that a tint only muddies) and draws its own frame.
  local classic = th.key == "classic"
  local art = R2F.Deco.On()
  if frame.SetBackdropBorderColor then frame:SetBackdropBorderColor(1, 1, 1, classic and 1 or 0) end
  for _, line in ipairs(frame.r2fRimLines or {}) do
    line:SetColorTexture(th.rim[1], th.rim[2], th.rim[3], 1)
    line:SetShown(not classic and not art)
  end
  R2F.Deco.Apply(frame, R2F.Theme.PanelAlpha(th, alpha))
  frame.r2fBand:SetShown(combat)
  R2F.Theme.PaintTex(frame.r2fBandTex, "band")
  if selectedKey then showSelected(selectedKey) end
  MainWindow.UpdateIdentity()
end

-- Any look change (the choice behind the cog) recolours the window.
R2F.Theme.OnChange(function() MainWindow.ApplyLook() end)

-- ---------------------------------------------------------------------------
-- Building
-- ---------------------------------------------------------------------------

local function build()
  local f = UI.FlatWindow("R2FMain", WIN_W, WIN_H, "windowPos")

  -- Solid panel (opacity from the cog's slider); the dialog backdrop only draws the rim.
  local bgTex = f:CreateTexture(nil, "BACKGROUND")
  bgTex:SetPoint("TOPLEFT", f, "TOPLEFT", 4, -4)
  bgTex:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", -4, 4)
  bgTex:SetColorTexture(0.07, 0.07, 0.09, 1)
  f.r2fBgTex = bgTex
  -- The line under the tab strip.
  local rule = f:CreateTexture(nil, "ARTWORK")
  rule:SetPoint("TOPLEFT", f, "TOPLEFT", 4, -(TOP_H + TAB_H))
  rule:SetPoint("TOPRIGHT", f, "TOPRIGHT", -4, -(TOP_H + TAB_H))
  rule:SetHeight(1)
  rule:SetColorTexture(GOLD[1], GOLD[2], GOLD[3], 0.35)
  f.r2fRule = rule
  -- Thin frame line for a look without its own frame art (hidden for both looks today).
  f.r2fRimLines = {}
  for _, spec in ipairs({
    { "TOPLEFT", 2, -2, "TOPRIGHT", -2, -2, true }, { "BOTTOMLEFT", 2, 2, "BOTTOMRIGHT", -2, 2, true },
    { "TOPLEFT", 2, -2, "BOTTOMLEFT", 2, 2, false }, { "TOPRIGHT", -2, -2, "BOTTOMRIGHT", -2, 2, false },
  }) do
    local line = f:CreateTexture(nil, "ARTWORK")
    line:SetPoint(spec[1], f, spec[1], spec[2], spec[3])
    line:SetPoint(spec[4], f, spec[4], spec[5], spec[6])
    if spec[7] then line:SetHeight(2) else line:SetWidth(2) end
    line:Hide()
    f.r2fRimLines[#f.r2fRimLines + 1] = line
  end

  -- Title bar: logo, page name (real text), the settings cog, close.
  local logo = f:CreateTexture(nil, "ARTWORK")
  logo:SetSize(24, 24)
  logo:SetPoint("TOPLEFT", f, "TOPLEFT", 12, -6)
  logo:SetTexture(LOGO)
  f.r2fLogo = logo
  local title = f:CreateFontString(nil, "ARTWORK", "R2FTitle")
  title:SetPoint("LEFT", logo, "RIGHT", 8, 0)
  f.r2fTitle = title

  local close = UI.CloseButton(f)
  close:SetPoint("TOPRIGHT", f, "TOPRIGHT", -3, -2)
  f.CloseButton = close
  local cog = UI.CogButton(f)
  cog:SetPoint("TOPRIGHT", f, "TOPRIGHT", -38, -7)
  cog:SetScript("OnClick", function() MainWindow.SelectTab("options") end)
  cog:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
    GameTooltip:SetText(L.OPT_TIP, 1, 1, 1)
    GameTooltip:Show()
  end)
  cog:SetScript("OnLeave", function() GameTooltip:Hide() end)
  f.r2fCog = cog

  -- The tab strip.
  -- Tabs share the content width (six tabs: 106 px each, as before; seven: 90).
  local x = PAGE_X
  local step = math.min(110, math.floor((UI.CONTENT.w + 4) / #MainWindow.STRIP))
  for _, key in ipairs(MainWindow.STRIP) do
    local b = UI.Button(f, "tab", L[LABELS[key]])
    b:SetSize(step - 4, TAB_H - 2)
    b:SetPoint("TOPLEFT", f, "TOPLEFT", x, -(TOP_H + 2))
    b.r2fKey = key
    b:SetScript("OnClick", function() MainWindow.SelectTab(key) end)
    tabButtons[key] = b
    x = x + step
  end

  -- "In combat": one fixed place under the tabs, on every page.
  local band = CreateFrame("Frame", nil, f)
  band:SetPoint("TOPLEFT", f, "TOPLEFT", 4, -(TOP_H + TAB_H))
  band:SetPoint("TOPRIGHT", f, "TOPRIGHT", -4, -(TOP_H + TAB_H))
  band:SetHeight(BAND_H)
  local bandTex = band:CreateTexture(nil, "ARTWORK")
  bandTex:SetAllPoints(band)
  local bandText = band:CreateFontString(nil, "OVERLAY", "R2FBodySmall")
  bandText:SetPoint("CENTER", band, "CENTER", 0, 0)
  bandText:SetText(L.COMBAT_BAND)
  band:Hide()
  f.r2fBand, f.r2fBandTex, f.r2fBandText = band, bandTex, bandText

  R2F.Deco.Window(f, { topH = TOP_H + TAB_H })

  for _, key in ipairs(MainWindow.TABS) do
    local p = CreateFrame("Frame", nil, f)
    p:SetSize(UI.CONTENT.w, UI.CONTENT.h)
    p:SetPoint("TOPLEFT", f, "TOPLEFT", PAGE_X, PAGE_Y)
    p:Hide()
    pages[key] = p
  end
  R2F.Home.Build(pages.home)
  R2F.MacroBook.Build(pages.macros)
  R2F.TalentPanel.Build(pages.talents)
  R2F.GameplayTab.Build(pages.gameplay)
  R2F.TrainingTab.Build(pages.training)
  R2F.PvPTab.Build(pages.pvp)
  R2F.BiZMeTab.Build(pages.bizme)
  R2F.Options.Build(pages.options, f)

  f:SetScript("OnShow", function()
    UI.PlaySound("IG_SPELLBOOK_OPEN")
    -- A short fade in, except in a fight (the window is already dimmed then).
    if R2F.InCombat() then UI.Motion.Cancel(f) f:SetAlpha(1) else UI.Fade(f, 0.15, 0, 1) end
    MainWindow.ApplyLook()       -- the screen or the fight may have changed since last time
    if current then refreshPage(current) end
  end)
  f:SetScript("OnHide", function()
    UI.Motion.Cancel(f)
    f:SetAlpha(1)
    UI.PlaySound("IG_SPELLBOOK_CLOSE")
    if current then pageHidden(current) end
  end)
  frame = f
  MainWindow.ApplyLook()
  return f
end

local function ensure()
  frame = frame or build()
  return frame
end

-- ---------------------------------------------------------------------------
-- Public
-- ---------------------------------------------------------------------------

-- Show one page. Works whether the window is open or not (an open window
-- refreshes the page right away; a closed one does it in OnShow).
function MainWindow.SelectTab(key)
  key = ALIAS[key] or key
  if not TAB_INDEX[key] then key = "home" end
  ensure()
  if current ~= key then
    if current then
      pages[current]:Hide()
      pageHidden(current)
      if frame:IsShown() then UI.PlaySound("IG_CHARACTER_INFO_TAB") end
    end
    current = key
    -- The new page fades in (120 ms), except in a fight.
    if frame:IsShown() and not R2F.InCombat() then UI.Fade(pages[key], 0.12, 0, 1) else pages[key]:SetAlpha(1) end
  end
  pages[key]:Show()
  frame.r2fTitle:SetText(L[TITLES[key]])
  showSelected(key)
  settings().lastTab = key
  if frame:IsShown() then refreshPage(key) end
end

-- Open on `tab`, or on the tab used last.
function MainWindow.Show(tab)
  reopen = false
  MainWindow.SelectTab(tab or current or settings().lastTab)
  if not frame:IsShown() then frame:Show() end
end

-- Toggle(): close if open, else open on the last tab (the "/r2f" behaviour).
-- Toggle(tab): close if open ON THAT TAB, else open on it, like Blizzard's
-- own Spellbook / Talents keys (one key opens and closes its tab).
function MainWindow.Toggle(tab)
  if frame and frame:IsShown() and (tab == nil or tab == current) then
    frame:Hide()
  else
    MainWindow.Show(tab)
  end
end

function MainWindow.Hide()
  if frame then frame:Hide() end
end

function MainWindow.IsShown()
  return frame ~= nil and frame:IsShown()
end

-- The tab showing (nil while the window is closed).
function MainWindow.CurrentTab()
  if MainWindow.IsShown() then return current end
end

function MainWindow.Frame() return frame end

-- The title text in the top bar (nil before the window is built).
function MainWindow.Title()
  return frame and frame.r2fTitle:GetText() or nil
end

-- UPDATE_MACROS / ACTIONBAR_SLOT_CHANGED / LEARNED_SPELL_IN_TAB /
-- CHARACTER_POINTS_CHANGED / PLAYER_LEVEL_UP: redraw the visible page (all
-- all are throttled and no-ops while hidden).
function MainWindow.RequestRefresh()
  if R2F.Minimap and R2F.Minimap.UpdateDot then R2F.Minimap.UpdateDot() end
  if MainWindow.IsShown() then MainWindow.UpdateIdentity() end
  R2F.MacroBook.RequestRefresh()
  R2F.Home.RequestRefresh()
  R2F.TalentPanel.RequestRefresh()
  R2F.Settings.RequestRefresh()
end

-- PLAYER_REGEN_DISABLED / ENABLED. Our own, non-secure window: hiding and showing it in a fight is allowed.
function MainWindow.SetCombat()
  local combat = R2F.InCombat()
  if frame then
    if combat and frame:IsShown() and settings().combatClose then
      reopen = settings().combatReopen == true
      frame:Hide()
    elseif not combat and reopen then
      reopen = false
      frame:Show()
    end
    MainWindow.ApplyLook()
  end
  R2F.MacroBook.SetCombat()
  R2F.Home.SetCombat()
  R2F.TalentPanel.SetCombat()
  R2F.Settings.SetCombat()
  R2F.Options.Refresh()
end
