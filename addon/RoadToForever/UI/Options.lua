-- UI/Options.lua: the settings page, behind the cog in the title bar.
--
--   left   Look (Codex / Classic, size, background opacity) · In combat · Minimap · Macros · Maintenance
--   right  Alts (general settings) · class setup, where the class has one (both built by UI/SetupTab.lua)
--
-- The game's own settings (Quick settings) are on Tweaks > Game. Writes R2FDB.settings (theme, menuScale, menuAlpha,
-- combatClose, combatReopen, slotsFirst) and R2FDB.minimap; Import and Remove all are the Macros page's own actions.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI

local Options = {}
R2F.Options = Options

local page
local ui = {}

local function settings() return R2F.Library.db.settings end

-- Small labelled slider. set(value) runs when the value
-- settles: while the mouse drags the thumb the window must not rescale under
-- it, so size changes apply on release.
local STEP, TRACK_W = 5, 140
local function slider(parent, label, min, max, get, set, x, y)
  local fs = parent:CreateFontString(nil, "ARTWORK", "R2FHeadingSmall")
  fs:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y)
  R2F.Theme.PaintText(fs, "heading")
  local function snap(v)
    v = math.floor(v / STEP + 0.5) * STEP
    return math.max(min, math.min(max, v))
  end
  local function caption(pct) fs:SetText(("%s %d%%"):format(label, pct)) end
  caption(math.floor(get() * 100 + 0.5))
  local sl = CreateFrame("Slider", nil, parent, "OptionsSliderTemplate")
  sl:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y - 14)
  local knob = sl.GetThumbTexture and sl:GetThumbTexture()
  if knob then R2F.Theme.PaintVertex(knob, "thumb") end
  sl:SetWidth(TRACK_W)
  sl:SetMinMaxValues(min, max)
  sl:SetValueStep(STEP)
  if sl.SetObeyStepOnDrag then sl:SetObeyStepOnDrag(true) end
  for _, part in ipairs({ "Low", "High", "Text" }) do
    if sl[part] then sl[part]:SetText("") end
  end
  -- The slider sits inside the window it scales, so changing the scale while
  -- the thumb is held moves the bar under the cursor and the value runs away.
  -- While the mouse button is down only the caption follows; the value is
  -- applied once, when the button is released (checked in OnUpdate as well,
  -- because OnMouseUp does not arrive when the cursor leaves the bar).
  local function commit()
    sl.r2fDown = false
    local v = snap(sl:GetValue()) / 100
    caption(math.floor(v * 100 + 0.5))
    if math.abs(v - get()) > 0.001 then set(v) end
  end
  -- Only dragging the thumb changes the slider. A press anywhere else on the bar is undone: the
  -- engine moves the bar to the click before our OnMouseDown runs, so nothing is ever applied from
  -- OnValueChanged. The value is applied once, on release, and only when the press began on the thumb
  -- (judged from where the thumb was before the press, i.e. from the applied value).
  local function pressedOnThumb()
    local left, scale = sl:GetLeft(), sl:GetEffectiveScale()
    if type(left) == "number" and type(scale) == "number" and scale > 0 and GetCursorPosition then
      local cx = GetCursorPosition() / scale
      local frac = (math.max(min, math.min(max, get() * 100)) - min) / (max - min)
      return math.abs(cx - (left + 8 + (TRACK_W - 16) * frac)) <= 14
    end
    local thumb = sl.GetThumbTexture and sl:GetThumbTexture()
    if not (thumb and thumb.IsMouseOver) then return true end
    local ok, over = pcall(thumb.IsMouseOver, thumb)
    return (not ok) or over == true
  end
  local function revert()
    sl.r2fBlock, sl.r2fDown = false, false
    local v = math.max(min, math.min(max, get() * 100))
    sl:SetValue(v)
    caption(math.floor(v + 0.5))
  end
  sl:SetScript("OnValueChanged", function(self, v)
    if self.r2fBlock then
      local keep = math.max(min, math.min(max, get() * 100))
      if self:GetValue() ~= keep then self:SetValue(keep) end
      return
    end
    caption(snap(v))
  end)
  sl:SetScript("OnMouseDown", function(self)
    self.r2fBlock = not pressedOnThumb()
    self.r2fDown = true
    if self.r2fBlock then caption(math.floor(get() * 100 + 0.5)) end
  end)
  local function release(self)
    if not self.r2fDown then return end
    if self.r2fBlock then revert() else commit() end
  end
  sl:SetScript("OnMouseUp", release)
  sl:SetScript("OnUpdate", function(self)
    if self.r2fDown and not IsMouseButtonDown("LeftButton") then release(self) end
  end)
  sl:SetScript("OnHide", function(self) self.r2fDown, self.r2fBlock = false, false end)
  -- Tick marks under the bar, one per step, with the end and middle values
  -- written under them. The thumb's centre travels about 8 px in from each
  -- end of the bar.
  local n = (max - min) / STEP
  sl.r2fTicks = {}
  for i = 0, n do
    local t = parent:CreateTexture(nil, "ARTWORK")
    local major = (i == 0 or i == n or min + i * STEP == 100)
    t:SetSize(1, major and 6 or 4)
    local tx = 8 + (TRACK_W - 16) * i / n
    t:SetPoint("TOP", sl, "BOTTOMLEFT", tx, 2)
    R2F.Theme.PaintTex(t, "tick")
    sl.r2fTicks[#sl.r2fTicks + 1] = t
    if major then
      local m = parent:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
      m:SetPoint("TOP", sl, "BOTTOMLEFT", tx, -4)
      m:SetText(tostring(min + i * STEP))
      sl.r2fTicks[#sl.r2fTicks + 1] = m
    end
  end
  sl.r2fLabel = fs
  R2F.UI.Slider(sl)
  return sl
end

-- ---------------------------------------------------------------------------
-- The page
-- ---------------------------------------------------------------------------
local LOOKS = { { key = "codex", label = "LOOK_CODEX" }, { key = "classic", label = "LOOK_CLASSIC" } }

local function heading(f, y, text)
  local h = f:CreateFontString(nil, "ARTWORK", "R2FHeadingLarge")
  h:SetPoint("TOPLEFT", f, "TOPLEFT", 10, y)
  h:SetText(text)
  return h
end

function Options.Refresh()
  if not page then return end
  local current = R2F.Theme.Get().key
  for _, b in ipairs(ui.looks) do R2F.Deco.SetSelected(b, b.r2fLook == current) end
  ui.close:SetChecked(settings().combatClose == true)
  ui.reopen:SetChecked(settings().combatReopen == true)
  ui.sounds:SetChecked(settings().sounds == true)
  ui.motion:SetChecked(settings().reduceMotion == true)
  ui.reopen:SetEnabled(settings().combatClose == true)
  R2F.Theme.PaintText(ui.reopen.r2fLabel, settings().combatClose and "body" or "disabled")
  for _, b in ipairs(ui.slots) do R2F.Deco.SetSelected(b, b.r2fSlots == settings().slotsFirst) end
  local combat = R2F.InCombat()
  ui.import:SetEnabled(not combat)
  ui.removeAll:SetEnabled(not combat)
  R2F.Settings.Refresh()
  R2F.SetupTab.Refresh()
end

local function tip(b, text)
  b:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:SetText(text, 1, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
end

local function toggle(f, y, label, key, text)
  local b = UI.CheckButton(f, label)
  b:SetPoint("TOPLEFT", f, "TOPLEFT", 14, y)
  b:SetScript("OnClick", function()
    settings()[key] = not settings()[key]
    Options.Refresh()
  end)
  tip(b, text)
  return b
end

-- Called once by MainWindow with the page frame; `window` is the main window, which keeps handles on the controls.
function Options.Build(f, window)
  page = f
  heading(f, -6, L.OPT_LOOK)
  ui.looks = {}
  for i, look in ipairs(LOOKS) do
    local b = UI.Button(f, "segment", L[look.label])
    b:SetSize(96, 22)
    b:SetPoint("TOPLEFT", f, "TOPLEFT", 14 + (i - 1) * 100, -30)
    b.r2fLook = look.key
    b:SetScript("OnClick", function(self)
      R2F.Theme.Set(self.r2fLook)
      Options.Refresh()
    end)
    tip(b, L.SETTINGS_THEME_TIP)
    ui.looks[i] = b
  end
  local Library = R2F.Library
  window.r2fSizeSlider = slider(f, L.WIN_SIZE, Library.SCALE_MIN * 100, Library.SCALE_MAX * 100,
    function() return settings().menuScale end,
    function(v) settings().menuScale = v R2F.MainWindow.ApplyLook() end, 14, -62)
  window.r2fOpacitySlider = slider(f, L.WIN_OPACITY, Library.ALPHA_MIN * 100, 100,
    function() return settings().menuAlpha end,
    function(v) settings().menuAlpha = v R2F.MainWindow.ApplyLook() end, 172, -62)
  window.r2fSizeSlider:SetValue(settings().menuScale * 100)
  window.r2fOpacitySlider:SetValue(settings().menuAlpha * 100)
  -- The size note lives in the sliders' tooltips; the row holds the two feel switches.
  tip(window.r2fSizeSlider, L.OPT_SIZE_NOTE)
  tip(window.r2fOpacitySlider, L.OPT_SIZE_NOTE)
  ui.sounds = toggle(f, -112, L.OPT_SOUNDS, "sounds", L.OPT_SOUNDS_TIP)
  ui.motion = toggle(f, -112, L.OPT_MOTION, "reduceMotion", L.OPT_MOTION_TIP)
  ui.motion:ClearAllPoints()
  ui.motion:SetPoint("TOPLEFT", f, "TOPLEFT", 178, -112)

  heading(f, -142, L.OPT_COMBAT)
  ui.close = toggle(f, -168, L.OPT_COMBAT_CLOSE, "combatClose", L.OPT_COMBAT_CLOSE_TIP)
  ui.reopen = toggle(f, -192, L.OPT_COMBAT_REOPEN, "combatReopen", L.OPT_COMBAT_REOPEN_TIP)

  R2F.Settings.BuildMinimap(f, 10, -222)

  heading(f, -302, L.SETTINGS_MACROS)
  local into = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  into:SetPoint("TOPLEFT", f, "TOPLEFT", 14, -328)
  into:SetText(L.SETTINGS_SLOTS)
  ui.slots = {}
  for i, spec in ipairs({ { "character", L.SETTINGS_SLOTS_CHAR }, { "account", L.SETTINGS_SLOTS_ACC } }) do
    local b = UI.Button(f, "segment", spec[2])
    b:SetSize(150, 22)
    b:SetPoint("TOPLEFT", f, "TOPLEFT", 14 + (i - 1) * 154, -344)
    b.r2fSlots = spec[1]
    b:SetScript("OnClick", function(self)
      settings().slotsFirst = self.r2fSlots
      R2F.Print(self.r2fSlots == "account" and L.SLOTS_NOW_ACC or L.SLOTS_NOW_CHAR)
      Options.Refresh()
    end)
    tip(b, L.SETTINGS_SLOTS_NOTE)
    ui.slots[i] = b
  end
  ui.import = UI.Button(f, "secondary", L.BTN_IMPORT)
  ui.import:SetSize(150, 22)
  ui.import:SetPoint("TOPLEFT", f, "TOPLEFT", 14, -372)
  ui.import:SetScript("OnClick", function() R2F.ImportFrame.Show() end)
  ui.removeAll = UI.Button(f, "danger", L.OPT_REMOVE_ALL)
  ui.removeAll:SetSize(150, 22)
  ui.removeAll:SetPoint("TOPLEFT", f, "TOPLEFT", 168, -372)
  ui.removeAll:SetScript("OnClick", function() R2F.MacroBook.RemoveAll() end)
  tip(ui.removeAll, L.BTN_REMOVE_ALL)

  heading(f, -404, L.OPT_MAINTENANCE)
  window.r2fReload = UI.Button(f, "secondary", L.MENU_RELOAD)
  window.r2fReload:SetSize(120, 22)
  window.r2fReload:SetPoint("TOPLEFT", f, "TOPLEFT", 14, -430)
  window.r2fReload:SetScript("OnClick", function() ReloadUI() end)
  -- Export professions: same as /r2f profs and the profession window's Export button. Read-only.
  ui.profs = UI.Button(f, "secondary", L.HOME_PROFS)
  ui.profs:SetSize(180, 22)
  ui.profs:SetPoint("TOPLEFT", f, "TOPLEFT", 138, -430)
  ui.profs:SetScript("OnClick", function() R2F.Professions.Export() end)
  tip(ui.profs, L.HOME_PROFS_TIP)
  local version = f:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
  version:SetPoint("TOPLEFT", f, "TOPLEFT", 14, -460)
  version:SetWidth(620)
  version:SetJustifyH("LEFT")
  version:SetText(R2F.Home.VersionLine())
  ui.version = version

  R2F.SetupTab.BuildInto(f, 346, -6, 300)
  R2F.Theme.OnChange(Options.Refresh)
  Options.Refresh()
end

-- The controls, for the tests.
function Options.Controls() return ui end
