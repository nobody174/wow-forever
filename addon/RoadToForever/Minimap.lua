-- Minimap.lua: the minimap button and its right-click menu.
--
-- Why there is no LibDBIcon in libs\:
-- embedding LibDataBroker-1.1 + LibDBIcon-1.0 would be the usual way. LibStub (public
-- domain), CallbackHandler-1.0 (BSD) and LibDBIcon-1.0 (its CurseForge /
-- WowAce project page: "Ace3 Style BSD") could be shipped, but LibDBIcon
-- refuses to load without LibDataBroker-1.1, and LibDataBroker's own
-- project page says "All Rights Reserved" with no license file or grant
-- anywhere in its repository. So nothing is vendored, and this file draws
-- its own button from documented API and Blizzard's own minimap-button
-- textures (the same ones LibDBIcon uses, so it looks the same).
--
-- Two backends, picked once at PLAYER_LOGIN (every non-load-on-demand addon
-- has loaded by then):
--   "libdbicon": another installed addon already loaded LibDataBroker-1.1 and
--                LibDBIcon-1.0 (very common). We USE that copy at run time,
--                which is what those libraries are for, and redistribute
--                nothing. Benefit: minimap-button collector addons and
--                LibDBIcon's own features see our button like any other.
--   "own":       our button below, otherwise.
-- Both read and write the same R2FDB.minimap table (LibDBIcon's format:
-- hide, lock, minimapPos in degrees counter-clockwise from 3 o'clock), so
-- the saved spot carries over if the backend changes between sessions.
--
-- Taint: plain Button parented to Minimap (what every minimap button
-- does); no secure templates, no hooks, Blizzard's frames are not changed.
-- The only OnUpdate script runs while the button is being dragged.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI

local Minimap_ = {}
R2F.Minimap = Minimap_

Minimap_.ICON = "Interface\\AddOns\\RoadToForever\\media\\logo64"
Minimap_.ICON_DOT = "Interface\\AddOns\\RoadToForever\\media\\logo64dot"   -- the same logo with a gold dot (something waits)
Minimap_.LDB_NAME = "RoadToForever"
local RADIUS_OFFSET = 5   -- button centre sits just outside the minimap rim

local button             -- our own button ("own" backend)
local dbicon             -- LibDBIcon-1.0 instance ("libdbicon" backend)

local function db() return R2F.Library.db.minimap end

-- ---------------------------------------------------------------------------
-- Tooltip and clicks (shared by both backends)
-- ---------------------------------------------------------------------------

-- Free talent points (shown only when > 0). The one source is
-- Talents.FreePointsInfo (C_Traits' tree currency on WoW Forever, Classic's
-- UnitCharacterPoints elsewhere); "couldn't read" counts as 0 here, which
-- just leaves the tooltip line out.
function Minimap_.FreeTalentPoints()
  return R2F.Talents.FreePoints()
end

-- `tt` is GameTooltip (own button) or LibDBIcon's tooltip; both have AddLine.
function Minimap_.FillTooltip(tt)
  tt:AddLine(L.ADDON_NAME, 1, 0.82, 0)
  local n = R2F.Library.Count()
  tt:AddLine(n == 1 and L.MM_LIBRARY_ONE or L.MM_LIBRARY:format(n), 1, 1, 1)
  local pts = Minimap_.FreeTalentPoints()
  if pts > 0 then
    tt:AddLine(pts == 1 and L.MM_TALENT_POINTS_ONE or L.MM_TALENT_POINTS:format(pts), 1, 1, 1)
  end
  -- The same two "what next" answers as Home.
  local train = R2F.Training.Summary()
  if train then tt:AddLine(train, 1, 1, 1, true) end
  local nextPoint = R2F.Talents.NextPointLine()
  if nextPoint then tt:AddLine(L.HOME_NEXT_TALENT .. ": " .. nextPoint, 1, 1, 1, true) end
  tt:AddLine(L.MM_LEFT, 0.1, 1, 0.1)
  tt:AddLine(L.MM_RIGHT, 0.1, 1, 0.1)
  -- "Drag to move." only while it can be dragged (not when locked).
  if not db().lock then tt:AddLine(L.MM_DRAG, 0.1, 1, 0.1) end
end

function Minimap_.OnClick(owner, mouseButton)
  if mouseButton == "RightButton" then
    GameTooltip:Hide()
    Minimap_.OpenMenu(owner)
  else
    R2F.MainWindow.Toggle()
  end
end

-- ---------------------------------------------------------------------------
-- Hide / lock (settings page, /r2f minimap)
-- ---------------------------------------------------------------------------

-- Puts R2FDB.minimap on the button. Settings calls this after every change.
function Minimap_.Apply()
  local mm = db()
  if dbicon then
    if mm.hide then dbicon:Hide(Minimap_.LDB_NAME) else dbicon:Show(Minimap_.LDB_NAME) end
    if mm.lock then dbicon:Lock(Minimap_.LDB_NAME) else dbicon:Unlock(Minimap_.LDB_NAME) end
  elseif button then
    button:SetShown(not mm.hide)
    Minimap_.UpdatePosition()
  end
end

function Minimap_.SetHidden(hide)
  db().hide = hide and true or false
  Minimap_.Apply()
  R2F.Print(hide and L.MM_HIDDEN or L.MM_SHOWN)
  if R2F.Settings and R2F.Settings.Refresh then R2F.Settings.Refresh() end
end

function Minimap_.ToggleHidden()
  Minimap_.SetHidden(not db().hide)
end

function Minimap_.ToggleLock()
  db().lock = not db().lock
  Minimap_.Apply()
  if R2F.Settings and R2F.Settings.Refresh then R2F.Settings.Refresh() end
end

-- ---------------------------------------------------------------------------
-- Right-click menu
-- ---------------------------------------------------------------------------

-- The game's own damage meter is switched by the damageMeterEnabled CVar (Options > Gameplay). We only flip that setting,
-- never touch the meter's frames. No entry when this client has no such CVar.
local DAMAGE_METER_CVAR = "damageMeterEnabled"

function Minimap_.DamageMeterAvailable()
  return R2F.QuickSettings.Read(DAMAGE_METER_CVAR) ~= nil
end

function Minimap_.DamageMeterOn()
  local v = R2F.QuickSettings.Read(DAMAGE_METER_CVAR)
  return v == "1" or v == "true"
end

function Minimap_.ToggleDamageMeter()
  if Minimap_.DamageMeterAvailable() then
    R2F.QuickSettings.Write(DAMAGE_METER_CVAR, Minimap_.DamageMeterOn() and "0" or "1")
  end
end

-- ThreatMaster (the threat meter addon): its own /threatmaster command shows and hides its window. We call that
-- command's handler, the same thing typing /threatmaster does; nothing of its window is touched here. The tick
-- follows its saved "shown" option (shown unless it says no).
function Minimap_.ThreatMasterAvailable()
  local cmds = _G.SlashCmdList
  return type(cmds) == "table" and type(cmds.THREATMASTER) == "function"
end

function Minimap_.ThreatMasterOn()
  local saved = rawget(_G, "ThreatMasterDB")
  return not (type(saved) == "table" and saved.shown == false)
end

function Minimap_.ToggleThreatMaster()
  if Minimap_.ThreatMasterAvailable() then pcall(_G.SlashCmdList.THREATMASTER, "") end
end

-- Hunter tracking (Track Beasts, Track Hidden, ...): the game's own tracking list, so it follows what the character
-- knows. C_Minimap.SetTracking is not protected; one tracking is active at a time (the game switches between them).
function Minimap_.TrackingTypes()
  local out = {}
  local ns = _G.C_Minimap
  if not (ns and ns.GetNumTrackingTypes and ns.GetTrackingInfo) then return out end
  pcall(function()
    for i = 1, ns.GetNumTrackingTypes() or 0 do
      local info = ns.GetTrackingInfo(i)
      if type(info) == "table" and type(info.name) == "string" and info.name:find("^Track ") then
        out[#out + 1] = { index = i, name = info.name, active = info.active == true }
      end
    end
  end)
  return out
end

local function trackingItem(name)
  local function find()
    for _, t in ipairs(Minimap_.TrackingTypes()) do
      if t.name == name then return t end
    end
  end
  return { kind = "check", text = name,
    isChecked = function() local t = find() return t and t.active or false end,
    func = function()
      local t = find()
      if t and _G.C_Minimap and C_Minimap.SetTracking then pcall(C_Minimap.SetTracking, t.index, not t.active) end
    end }
end

-- The setup entry shows only for a class that has a setup, a character with its Edit Mode layout, and one that has not run it
-- yet (Setup.IsDone; undoing the setup brings it back). The settings page always offers it again.
function Minimap_.SetupDef()
  local setup = R2F.Setup and R2F.Setup.ForClass()
  if setup and R2F.Setup.Available(setup) and not R2F.Setup.IsDone() then return setup end
  return nil
end

-- The menu as data, so both menu backends draw the same thing (and the
-- tests can check it): kind = title / button / check / divider.
-- Everything else (macros, talents, lock, hide, undo, general settings) lives in the main window and its settings page.
-- Sections are built first and joined with one divider each, so an absent section never leaves a doubled or leading divider.
function Minimap_.MenuItems()
  local top = {
    { kind = "title", text = L.ADDON_NAME },
    { kind = "button", text = L.MENU_OPEN, func = function() R2F.MainWindow.Show() end },
  }
  local setup = Minimap_.SetupDef()
  if setup then
    top[#top + 1] = { kind = "button", text = L.MENU_SETUP:format(setup.class:sub(1, 1) .. setup.class:sub(2):lower()),
                      func = function() R2F.Setup.Run(setup.key) end }
  end
  local meters = {}
  if Minimap_.DamageMeterAvailable() then
    meters[#meters + 1] = { kind = "check", text = L.MENU_DAMAGEMETER, isChecked = Minimap_.DamageMeterOn,
                            func = Minimap_.ToggleDamageMeter }
  end
  if Minimap_.ThreatMasterAvailable() then
    meters[#meters + 1] = { kind = "check", text = L.MENU_THREATMASTER, isChecked = Minimap_.ThreatMasterOn,
                            func = Minimap_.ToggleThreatMaster }
  end
  local tracking = {}
  local types = Minimap_.TrackingTypes()
  if #types > 0 then
    local sub = {}
    for _, t in ipairs(types) do sub[#sub + 1] = trackingItem(t.name) end
    tracking[1] = { kind = "submenu", text = L.MENU_TRACKING, items = sub }
  end
  -- /reload without typing it (ReloadUI is not a protected function).
  local bottom = { { kind = "button", text = L.MENU_RELOAD, func = function() ReloadUI() end } }
  local items = {}
  for _, section in ipairs({ top, meters, tracking, bottom }) do
    if #section > 0 then
      if #items > 0 then items[#items + 1] = { kind = "divider" } end
      for _, it in ipairs(section) do items[#items + 1] = it end
    end
  end
  return items
end

-- Which menu API: Blizzard's MenuUtil when the
-- client has it (newer engines, incl. recent Classic Era builds). It builds
-- its menus without the shared UIDROPDOWNMENU_* state, so no taint. Older
-- clients have only UIDropDownMenu / EasyMenu, which we deliberately skip
-- (that shared state is the known taint source); UI.ContextMenu, our
-- own small frame, is the fallback there. Returns which one was used.
function Minimap_.OpenMenu(owner)
  local items = Minimap_.MenuItems()
  if MenuUtil and MenuUtil.CreateContextMenu then
    MenuUtil.CreateContextMenu(owner, function(_, root)
      for _, it in ipairs(items) do
        if it.kind == "title" then
          root:CreateTitle(it.text)
        elseif it.kind == "divider" then
          root:CreateDivider()
        elseif it.kind == "check" then
          root:CreateCheckbox(it.text, it.isChecked, it.func)
        elseif it.kind == "submenu" then
          local sub = root:CreateButton(it.text)
          for _, si in ipairs(it.items) do sub:CreateCheckbox(si.text, si.isChecked, si.func) end
        else
          root:CreateButton(it.text, it.func)
        end
      end
    end)
    return "MenuUtil"
  end
  -- our own menu has no foldouts: a submenu becomes a title and its items
  local flat = {}
  for _, it in ipairs(items) do
    if it.kind == "submenu" then
      flat[#flat + 1] = { kind = "title", text = it.text }
      for _, si in ipairs(it.items) do flat[#flat + 1] = si end
    else
      flat[#flat + 1] = it
    end
  end
  UI.ContextMenu(flat)
  return "own"
end

-- ---------------------------------------------------------------------------
-- Own button ("own" backend)
-- ---------------------------------------------------------------------------

-- Minimap shapes: GetMinimapShape() is a global that minimap addons (e.g.
-- square-minimap skins) define; without it the minimap is round. For each
-- shape, which quadrants are round (1 = top right, 2 = top left,
-- 3 = bottom left, 4 = bottom right); in the others the button follows the
-- square edge instead of the circle.
local ROUND_QUADRANTS = {
  ["ROUND"] = { true, true, true, true },
  ["SQUARE"] = { false, false, false, false },
  ["CORNER-TOPRIGHT"] = { true, false, false, false },
  ["CORNER-TOPLEFT"] = { false, true, false, false },
  ["CORNER-BOTTOMLEFT"] = { false, false, true, false },
  ["CORNER-BOTTOMRIGHT"] = { false, false, false, true },
  ["SIDE-TOP"] = { true, true, false, false },
  ["SIDE-LEFT"] = { false, true, true, false },
  ["SIDE-BOTTOM"] = { false, false, true, true },
  ["SIDE-RIGHT"] = { true, false, false, true },
  ["TRICORNER-TOPRIGHT"] = { true, true, false, true },
  ["TRICORNER-TOPLEFT"] = { true, true, true, false },
  ["TRICORNER-BOTTOMLEFT"] = { false, true, true, true },
  ["TRICORNER-BOTTOMRIGHT"] = { true, false, true, true },
}

-- Offset of the button centre from the minimap centre for `degrees`.
function Minimap_.Offset(degrees)
  local a = math.rad(degrees)
  local cx, cy = math.cos(a), math.sin(a)
  local hw = Minimap:GetWidth() / 2 + RADIUS_OFFSET
  local hh = Minimap:GetHeight() / 2 + RADIUS_OFFSET
  local q = (cx >= 0 and cy >= 0 and 1) or (cx < 0 and cy >= 0 and 2) or (cx < 0 and 3) or 4
  local shape = (GetMinimapShape and GetMinimapShape()) or "ROUND"
  local round = (ROUND_QUADRANTS[shape] or ROUND_QUADRANTS.ROUND)[q]
  if round then return cx * hw, cy * hh end
  -- Square edge: stretch the direction until it touches the box.
  local k = math.min(math.abs(cx) > 1e-6 and hw / math.abs(cx) or math.huge,
                     math.abs(cy) > 1e-6 and hh / math.abs(cy) or math.huge)
  return cx * k, cy * k
end

function Minimap_.UpdatePosition()
  if not button then return end
  local x, y = Minimap_.Offset(db().minimapPos or 220)
  button:ClearAllPoints()
  button:SetPoint("CENTER", Minimap, "CENTER", x, y)
end

-- Angle of the cursor around the minimap centre, in LibDBIcon's convention.
local function cursorAngle()
  local mx, my = Minimap:GetCenter()
  local px, py = GetCursorPosition()
  local scale = Minimap:GetEffectiveScale()
  px, py = px / scale, py / scale
  return math.deg(math.atan2(py - my, px - mx)) % 360
end

local function onDragUpdate()
  db().minimapPos = cursorAngle()
  Minimap_.UpdatePosition()
end

local function buildButton()
  -- Named: minimap-button collector addons find buttons by scanning
  -- Minimap's children and reading their names (R2F-prefixed).
  local b = CreateFrame("Button", "R2FMinimapButton", Minimap)
  b:SetSize(31, 31)
  b:SetFrameStrata("MEDIUM")
  b:SetFrameLevel(8)
  b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
  b:RegisterForDrag("LeftButton")
  b:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")
  -- Blizzard's own tracking-button ring + dark round background, the look of
  -- every LibDBIcon button; our logo (already a navy disc) sits inside it.
  local overlay = b:CreateTexture(nil, "OVERLAY")
  overlay:SetSize(53, 53)
  overlay:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
  overlay:SetPoint("TOPLEFT")
  local bg = b:CreateTexture(nil, "BACKGROUND")
  bg:SetSize(20, 20)
  bg:SetTexture("Interface\\Minimap\\UI-Minimap-Background")
  bg:SetPoint("TOPLEFT", 7, -5)
  b.icon = b:CreateTexture(nil, "ARTWORK")
  b.icon:SetSize(19, 19)
  b.icon:SetTexture(Minimap_.ICON)
  b.icon:SetPoint("TOPLEFT", 6, -6)
  b:SetScript("OnClick", Minimap_.OnClick)
  b:SetScript("OnEnter", function(self)
    if self.r2fDragging then return end
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    Minimap_.FillTooltip(GameTooltip)
    GameTooltip:Show()
  end)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
  -- Drag around the rim, not when locked. OnUpdate only during the drag.
  b:SetScript("OnDragStart", function(self)
    if db().lock then return end
    self.r2fDragging = true
    GameTooltip:Hide()
    self:SetScript("OnUpdate", onDragUpdate)
  end)
  b:SetScript("OnDragStop", function(self)
    self:SetScript("OnUpdate", nil)
    self.r2fDragging = false
  end)
  return b
end

-- ---------------------------------------------------------------------------
-- Init (PLAYER_LOGIN)
-- ---------------------------------------------------------------------------

-- LibStub is the libraries' own global, read only if another addon made it.
local function findLibDBIcon()
  local stub = _G.LibStub
  if type(stub) ~= "table" or type(stub.GetLibrary) ~= "function" then return nil end
  local ldb = stub:GetLibrary("LibDataBroker-1.1", true)
  local icon = stub:GetLibrary("LibDBIcon-1.0", true)
  if ldb and icon and ldb.NewDataObject and icon.Register then return ldb, icon end
end

function Minimap_.Init()
  if Minimap_.backend then return Minimap_.backend end
  local ldb, icon = findLibDBIcon()
  if ldb then
    -- pcall: a broken or very old copy in someone else's addon must not stop
    -- our login; we fall back to our own button instead.
    local ok = pcall(function()
      local obj = ldb:NewDataObject(Minimap_.LDB_NAME, {
        type = "launcher",
        label = L.ADDON_NAME,
        icon = Minimap_.ICON,
        OnClick = Minimap_.OnClick,
        OnTooltipShow = Minimap_.FillTooltip,
      })
      -- R2FDB.minimap as-is: LibDBIcon keeps minimapPos in it.
      icon:Register(Minimap_.LDB_NAME, obj, db())
      Minimap_.obj = obj
    end)
    if ok then
      dbicon = icon
      Minimap_.backend = "libdbicon"
      Minimap_.Apply()
      Minimap_.UpdateDot()
      return Minimap_.backend
    end
  end
  if not Minimap then
    Minimap_.backend = "none"   -- a UI without Blizzard's minimap: no button, no error
    return Minimap_.backend
  end
  button = buildButton()
  Minimap_.backend = "own"
  Minimap_.Apply()
  Minimap_.UpdateDot()
  return Minimap_.backend
end

function Minimap_.Button() return button end

-- The waiting dot: while you have a talent point to spend or a spell to train (and the data is known) the logo is the
-- variant with a gold dot. Works for our own button and for a LibDBIcon one (the data object's icon changes; nothing is
-- added to another addon's frame).
function Minimap_.UpdateDot()
  if not Minimap_.backend then return end
  local waiting = Minimap_.FreeTalentPoints() > 0 or R2F.Training.Summary() ~= nil
  local path = waiting and Minimap_.ICON_DOT or Minimap_.ICON
  Minimap_.waiting = waiting and true or false
  if button and button.icon then button.icon:SetTexture(path) end
  if Minimap_.obj then Minimap_.obj.icon = path end
end
