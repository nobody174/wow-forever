-- UI/Reminders.lua: the Reminders page of the Tweaks tab.
--
-- One list (UI/Gameplay.lua calls Tab.BuildList): a row for every reminder that applies to the player's class
-- (Reminders.ForPlayer): check box with its plain name, a status ("on screen" / "off") and a chevron. Only a reminder
-- that is on can be unfolded; the unfolded part holds Lock, the size slider, a second slider where there is one
-- (Ammo's "warn when under") and, for the group buffs, a grid: one column per class that has a buff, its crest on top
-- and the buffs as icon toggles. A class with no reminder sees one line saying so. The reminders are read-only
-- on-screen icons, and these controls only write SavedVariables, so everything stays enabled in combat.
--
-- Rows are built once from the reminder registry (Reminders.lua): adding a reminder means registering it, not editing
-- this file.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI

local Tab = {}
R2F.RemindersTab = Tab

local page
-- One entry per row: def, box, body, show, lock, size, sizeText, extra, extraText, checks, status, chev.
local sections = {}
local listTop = 0

local HEAD_H, GAP = 26, 6
local CLASS_ORDER = { "PRIEST", "MAGE", "DRUID", "PALADIN", "WARRIOR", "HUNTER", "WARLOCK", "ROGUE", "SHAMAN" }
local CREST = "Interface\\Glues\\CharacterCreate\\UI-CharacterCreate-Classes"
local COL_W, CELL = 52, 32

-- Which reminders are unfolded (saved with the other settings; additive key).
function Tab.OpenGroups()
  local st = R2F.Library.db.settings
  if type(st.hudOpen) ~= "table" then st.hudOpen = {} end
  return st.hudOpen
end

local function isOpen(s)
  return Tab.OpenGroups()[s.def.key] == true and s.def.module.Db().shown == true
end

-- Stacks the rows; an unfolded row grows by its body. Tells the page (Tab.OnReflow) so the scroll height follows.
function Tab.Relayout()
  local y = -listTop
  for _, s in ipairs(sections) do
    local open = isOpen(s)
    s.body:SetShown(open)
    s.chev:SetShown(s.def.module.Db().shown == true)
    s.chev:SetText(open and "-" or "+")
    s.height = HEAD_H + (open and (s.bodyH + 4) or 0) + GAP
    s.box:ClearAllPoints()
    s.box:SetPoint("TOPLEFT", page, "TOPLEFT", s.x, y)
    s.box:SetHeight(s.height)
    y = y - s.height
  end
  Tab.height = -y   -- the list's bottom edge, measured from the page's top
  if Tab.OnReflow then Tab.OnReflow() end
end

-- Total height of the list, for the page's scroll height.
function Tab.TotalHeight()
  local h = 0
  for _, s in ipairs(sections) do h = h + (s.height or 0) end
  return h
end

function Tab.MaxHeight() return Tab.TotalHeight() end

local function visible()
  return page ~= nil and page:IsVisible()
end

local function paintToggle(b, on)
  b.icon:SetVertexColor(on and 1 or 0.35, on and 1 or 0.35, on and 1 or 0.35)
  R2F.Theme.PaintTex(b.edge, on and "slotFull" or "slotLocked")
end

local function refresh()
  if not visible() then return end
  for _, s in ipairs(sections) do
    local d = s.def.module.Db()
    s.show:SetChecked(d.shown)
    s.status:SetText(d.shown and L.GP_STATUS_ON or L.GP_STATUS_OFF)
    R2F.Theme.PaintText(s.status, d.shown and "heading" or "dim")
    s.lock:SetChecked(d.lock)
    s.size:SetValue(d.scale * 100)
    s.sizeText:SetText(L[s.def.size]:format(d.scale * 100 + 0.5))
    if s.extra then
      local e = s.def.extra
      s.extra:SetValue(e.get())
      s.extraText:SetText(L[e.label]:format(e.get()))
    end
    for _, c in ipairs(s.checks or {}) do
      local on = c.def.get() and true or false
      if c.box.SetChecked then c.box:SetChecked(on) end
      if c.box.icon then paintToggle(c.box, on) end
    end
  end
  Tab.Relayout()
end

-- How many reminders are shown on screen (the rail's count).
function Tab.OnCount()
  local n = 0
  for _, def in ipairs(R2F.Reminders.ForPlayer()) do
    if def.module.Db().shown then n = n + 1 end
  end
  return n
end

local function slider(f, name, x, y, width, min, max, step, onChange)
  local sl = CreateFrame("Slider", name, f, "OptionsSliderTemplate")
  sl:SetPoint("TOPLEFT", x, y)
  sl:SetWidth(width)
  sl:SetMinMaxValues(min, max)
  sl:SetValueStep(step)
  if sl.SetObeyStepOnDrag then sl:SetObeyStepOnDrag(true) end
  for _, part in ipairs({ "Low", "High", "Text" }) do
    local fs = sl[part] or _G[name .. part]
    if fs then fs:SetText("") end
  end
  sl:SetScript("OnValueChanged", onChange)
  R2F.UI.Slider(sl)
  return sl
end

local function tip(b, text)
  b:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:AddLine(text, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
end

-- The group buff grid: one column per class that has a buff, its crest on top, the buffs as icon toggles below.
-- Returns the grid's height.
local function buildGrid(body, s, x, y, def)
  local byClass, order = {}, {}
  for _, c in ipairs(def.checks) do
    byClass[c.class] = byClass[c.class] or {}
    table.insert(byClass[c.class], c)
  end
  for _, cls in ipairs(CLASS_ORDER) do if byClass[cls] then order[#order + 1] = cls end end
  local rows = 0
  for i, cls in ipairs(order) do
    local cx = x + (i - 1) * COL_W
    local crest = body:CreateTexture(nil, "ARTWORK")
    crest:SetSize(24, 24)
    crest:SetPoint("TOPLEFT", cx + (COL_W - 24) / 2, y)
    crest:SetTexture(CREST)
    local tc = _G.CLASS_ICON_TCOORDS and _G.CLASS_ICON_TCOORDS[cls]
    if tc then crest:SetTexCoord(tc[1], tc[2], tc[3], tc[4]) end
    for j, c in ipairs(byClass[cls]) do
      local b = CreateFrame("Button", nil, body)
      b:SetSize(CELL, CELL)
      b:SetPoint("TOPLEFT", cx + (COL_W - CELL) / 2, y - 28 - (j - 1) * (CELL + 4))
      b.edge = b:CreateTexture(nil, "BACKGROUND")
      b.edge:SetAllPoints()
      b.icon = b:CreateTexture(nil, "ARTWORK")
      b.icon:SetPoint("TOPLEFT", 2, -2)
      b.icon:SetPoint("BOTTOMRIGHT", -2, 2)
      b.icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
      b.icon:SetTexture(c.icon)
      b.buffKey = c.key
      b:SetScript("OnClick", function() c.set(not c.get()) refresh() end)
      tip(b, L[c.label])
      s.checks[#s.checks + 1] = { box = b, def = c }
      rows = math.max(rows, j)
    end
  end
  return 28 + rows * (CELL + 4)
end

local function buildSection(def, x, width)
  local m = def.module
  local s = { def = def, x = x }
  local box = CreateFrame("Frame", nil, page)
  box:SetSize(width, HEAD_H)
  s.box = box

  s.show = UI.CheckButton(box, L[def.title])
  s.show:SetPoint("TOPLEFT", 2, -4)
  s.show:SetScript("OnClick", function() m.SetShown(not m.Db().shown) refresh() end)

  s.status = box:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  s.status:SetPoint("TOPRIGHT", -34, -6)
  s.status:SetJustifyH("RIGHT")

  s.chev = UI.Button(box, "secondary", "+")
  s.chev:SetSize(24, 20)
  s.chev:SetPoint("TOPRIGHT", -2, -3)
  s.chev:SetScript("OnClick", function()
    local open = Tab.OpenGroups()
    open[def.key] = not open[def.key] or nil
    Tab.Relayout()
  end)
  tip(s.chev, L.GP_UNFOLD_TIP)

  local body = CreateFrame("Frame", nil, box)
  body:SetPoint("TOPLEFT", box, "TOPLEFT", 24, -HEAD_H)
  body:SetSize(width - 24, 40)
  s.body = body

  s.lock = UI.CheckButton(body, L[def.lock])
  s.lock:SetPoint("TOPLEFT", 0, -2)
  s.lock:SetScript("OnClick", function() m.SetLock(not m.Db().lock) refresh() end)

  s.sizeText = body:CreateFontString(nil, "ARTWORK", "R2FBody")
  s.sizeText:SetPoint("TOPLEFT", 4, -30)
  -- Slider names are R2F<Key>Scale (R2FStanceScale, R2FAmmoScale).
  local name = "R2F" .. def.key:sub(1, 1):upper() .. def.key:sub(2) .. "Scale"
  s.size = slider(body, name, 6, -52, width - 60, m.MIN_SCALE * 100, m.MAX_SCALE * 100, 5, function(_, v)
    local scale = math.floor(v / 5 + 0.5) * 5 / 100
    if math.abs(scale - m.Db().scale) > 0.001 then m.SetScale(scale) end
  end)
  local used = 72
  if def.extra then
    local e = def.extra
    s.extraText = body:CreateFontString(nil, "ARTWORK", "R2FBody")
    s.extraText:SetPoint("TOPLEFT", 4, -used - 4)
    s.extra = slider(body, e.name, 6, -used - 26, width - 60, e.min, e.max, e.step, function(_, v)
      local value = math.floor(v / e.step + 0.5) * e.step
      if value ~= e.get() then e.set(value) end
    end)
    used = used + 50
  end
  s.checks = {}
  if def.checks then
    local grouped = def.checks[1] and def.checks[1].class ~= nil
    if grouped then
      used = used + buildGrid(body, s, 0, -used - 4, def) + 8
    else
      for i, c in ipairs(def.checks) do
        local b = UI.CheckButton(body, L[c.label])
        b:SetPoint("TOPLEFT", 0, -used - 2 - (i - 1) * 24)
        b:SetScript("OnClick", function() c.set(not c.get()) refresh() end)
        s.checks[i] = { box = b, def = c }
      end
      used = used + #def.checks * 24 + 6
    end
  end
  s.bodyH = used
  body:SetHeight(used)
  return s
end

-- Build the list for this class into frame `f`, starting at (x, y), `width` wide. `f` is the page whose visibility
-- decides whether refresh draws. Returns the list's height.
function Tab.BuildList(f, x, y, width)
  page, listTop = f, -y
  local mine = R2F.Reminders.ForPlayer()
  if #mine > 0 then
    local mv = UI.Button(f, "secondary", L.HUD_MOVE)
    mv:SetSize(150, 22)
    mv:SetPoint("TOPLEFT", x + 2, y)
    mv:SetScript("OnClick", function() R2F.Reminders.EditStart() end)
    page.moveButton = mv
    local bg = UI.CheckButton(f, L.REM_IN_BG)
    bg:SetPoint("TOPLEFT", x + 164, y - 1)
    if bg.SetChecked then bg:SetChecked(R2F.Library.db.remindersInBG) end
    bg:SetScript("OnClick", function()
      local on = not R2F.Library.db.remindersInBG
      R2F.Library.db.remindersInBG = on
      if bg.SetChecked then bg:SetChecked(on) end
      for _, def in ipairs(R2F.Reminders.ForPlayer()) do def.module.Apply() end
    end)
    tip(bg, L.REM_IN_BG_TIP)
    page.bgCheck = bg
    y = y - 32
    listTop = -y
  end
  if #mine == 0 then
    local none = f:CreateFontString(nil, "ARTWORK", "R2FBody")
    none:SetPoint("TOPLEFT", x, y)
    none:SetWidth(width)
    none:SetJustifyH("LEFT")
    none:SetText(L.REM_NONE)
    Tab.height = 40 - y
    return Tab.height
  end
  for _, def in ipairs(mine) do
    sections[#sections + 1] = buildSection(def, x, width)
  end
  Tab.Relayout()
  return Tab.height
end

Tab.Refresh = refresh
