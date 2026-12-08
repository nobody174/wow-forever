-- UI/Widgets.lua: small shared UI pieces (window shell, buttons, switches, confirm dialog, multi-line edit box,
-- sounds), built on Blizzard templates; UI/Deco.lua dresses them in the skin in use.
--
-- Every template is tried first and verified by the child keys we use; if
-- a template is missing or different, a plain fallback built from Blizzard
-- textures takes over instead of erroring.
--
-- Taint notes: no secure templates, no hooks, Blizzard frames are
-- never modified. The confirm dialog is our own frame instead of a
-- StaticPopupDialogs entry, so we don't write into a shared Blizzard table
-- that protected popups also use.

local _, R2F = ...

local UI = {}
R2F.UI = UI

local function templateKnown(template)
  -- C_XMLUtil.GetTemplateInfo exists in modern-engine clients (Classic Era
  -- included). If it's missing we just try the template and check the result.
  if C_XMLUtil and C_XMLUtil.GetTemplateInfo then
    return C_XMLUtil.GetTemplateInfo(template) ~= nil
  end
  return true
end

-- CreateFrame with `template`, accepted only if check(frame) is true.
-- Returns the frame or nil. A rejected frame is hidden and left unused.
function UI.TryTemplate(frameType, name, parent, template, check)
  if not templateKnown(template) then return nil end
  local ok, f = pcall(CreateFrame, frameType, name, parent, template)
  if ok and f and check(f) then return f end
  if ok and f then f:Hide() end
  return nil
end

-- Checked state of a CheckButton drawn as a gold glow over the icon.
-- SetCheckedTexture("...CheckButtonHilight", "ADD") rendered a black square on
-- the selected class circle and the Universal side tab in game:
-- the second argument is only a blend mode for SetHighlightTexture, so the
-- checked texture was drawn with normal blending. This sets the blend mode on
-- the texture itself and uses the same square glow as the highlight; if the
-- texture object is missing, a plain translucent gold colour is used so the
-- selection can never turn into a black box.
function UI.CheckedGlow(button)
  button:SetCheckedTexture("Interface\\Buttons\\ButtonHilight-Square")
  local tex = button.GetCheckedTexture and button:GetCheckedTexture()
  if tex then
    tex:SetBlendMode("ADD")
    R2F.Theme.PaintVertex(tex, "accentTex")
    tex:SetAllPoints(button)
  end
  -- The square glow alone was too faint to see which one is selected: a gold ring (the action bars' own
  -- highlight) sits on top while the button is checked.
  if button.CreateTexture then
    local ring = button:CreateTexture(nil, "OVERLAY")
    ring:SetTexture("Interface\\Buttons\\UI-ActionButton-Border")
    ring:SetBlendMode("ADD")
    R2F.Theme.PaintVertex(ring, "accentTex")
    local w, h = 32, 32
    if button.GetSize then
      local bw, bh = button:GetSize()
      if bw and bw > 0 then w, h = bw, bh end
    end
    ring:SetSize(w * 1.7, h * 1.7)
    ring:SetPoint("CENTER", button, "CENTER", 0, 0)
    ring:Hide()
    local function sync() ring:SetShown(button:GetChecked() and true or false) end
    if button.HookScript then button:HookScript("OnClick", sync) end
    local set = button.SetChecked
    button.SetChecked = function(self, value) set(self, value); sync() end
    button.r2fCheckRing = ring
  end
end

-- SetNormalTexture(path) with a known-good icon when `path` is empty, so an
-- icon that cannot be named never draws as a black square (setTabIcon /
-- setPickIcon use it).
UI.FALLBACK_ICON = "Interface\\Icons\\INV_Misc_QuestionMark"
function UI.SetNormalIcon(button, path)
  if type(path) ~= "string" or path == "" then path = UI.FALLBACK_ICON end
  button:SetNormalTexture(path)
  local tex = button:GetNormalTexture()
  if tex then tex:SetTexCoord(0, 1, 0, 1) end
  return tex
end

-- Interface sounds: off on a new install (Settings > Interface sounds), never more than one a second.
local lastSound = -10
function UI.PlaySound(key)
  local s = R2F.Library and R2F.Library.db and R2F.Library.db.settings
  if not (s and s.sounds) then return end
  local now = GetTime and GetTime() or 0
  if now - lastSound < 1 then return end
  if SOUNDKIT and SOUNDKIT[key] and PlaySound then
    lastSound = now
    PlaySound(SOUNDKIT[key])
  end
end

-- Motion: our own short fades and pulses, run by one hidden frame that only updates while something is moving. "Reduce
-- motion" (Settings) makes every effect jump to its end state. Nothing here touches a game frame.
local Motion = {}
UI.Motion = Motion
local tasks, driver = {}, nil

function Motion.Enabled()
  local s = R2F.Library and R2F.Library.db and R2F.Library.db.settings
  return not (s and s.reduceMotion)
end

function Motion.Step(dt)
  for key, task in pairs(tasks) do
    task.t = task.t + dt
    local p = math.min(1, task.t / task.dur)
    task.fn(p)
    if p >= 1 then tasks[key] = nil end
  end
  if next(tasks) == nil and driver then driver:Hide() end
end

-- Run fn(p) for p from 0 to 1 over `dur` seconds; a new run with the same key replaces the old one.
function Motion.Run(key, dur, fn)
  if not (Motion.Enabled() and dur and dur > 0) then
    tasks[key] = nil
    fn(1)
    return
  end
  if not driver then
    driver = CreateFrame("Frame")
    driver:SetScript("OnUpdate", function(_, dt) Motion.Step(dt) end)
  end
  tasks[key] = { t = 0, dur = dur, fn = fn }
  fn(0)
  driver:Show()
end

function Motion.Cancel(key) tasks[key] = nil end

-- Fade a frame's alpha from `from` to `to`.
function UI.Fade(frame, dur, from, to)
  Motion.Run(frame, dur, function(p) frame:SetAlpha(from + (to - from) * p) end)
end

local DIALOG_BACKDROP = {
  bgFile = "Interface\\DialogFrame\\UI-DialogBox-Background",
  edgeFile = "Interface\\DialogFrame\\UI-DialogBox-Border",
  tile = true, tileSize = 32, edgeSize = 32,
  insets = { left = 11, right = 12, top = 12, bottom = 11 },
}

-- Our button. kind: "primary" (the one main action of a screen), "secondary" (everything else), "danger" (removes or
-- resets), "segment" (one of a few choices, R2F.Deco.SetSelected marks it) or "tab" (navigation: not a button look).
function UI.Button(parent, kind, text)
  local tab = kind == "tab"
  local b = CreateFrame("Button", nil, parent, (not tab) and "UIPanelButtonTemplate" or nil)
  if tab then R2F.Deco.Tab(b) else R2F.Deco.Button(b, kind) end
  if text then b:SetText(text) end
  return b
end

-- Our slider (an OptionsSliderTemplate the caller made), dressed by the skin.
function UI.Slider(sl)
  return R2F.Deco.Slider(sl)
end

-- The one content rectangle of the main window: every page is built into a frame of this size (UI/MainWindow.lua).
UI.CONTENT = { w = 656, h = 480 }

--- The settings cog in the title bar: the game's options button, dressed by the skin.
function UI.CogButton(parent)
  local b = CreateFrame("Button", nil, parent)
  b:SetSize(22, 22)
  b:SetNormalTexture("Interface\\Buttons\\UI-OptionsButton")
  b:SetHighlightTexture("Interface\\Buttons\\UI-Common-MouseHilight", "ADD")
  R2F.Deco.Cog(b)
  return b
end

-- Our close button: the game's, dressed by the skin.
function UI.CloseButton(parent)
  local b = CreateFrame("Button", nil, parent, "UIPanelCloseButton")
  R2F.Deco.Close(b)
  return b
end

-- A plain frame with Blizzard's dialog backdrop. BackdropTemplate is needed
-- for SetBackdrop on modern-engine clients; older ones have SetBackdrop built in.
function UI.DialogFrame(name, parent)
  local f = CreateFrame("Frame", name, parent or UIParent,
    (BackdropTemplateMixin and "BackdropTemplate") or nil)
  if f.SetBackdrop then f:SetBackdrop(DIALOG_BACKDROP) end
  return f
end

-- A dialog of ours: the game's dialog frame, dressed by the skin.
function UI.Dialog(name, parent)
  return R2F.Deco.Dialog(UI.DialogFrame(name, parent))
end

local function closeOnEsc(name)
  -- UISpecialFrames is how Blizzard's own Esc handler finds frames to close.
  -- Appending a name is the documented pattern and needs
  -- a named frame; that's why our windows have global frame names.
  if name and UISpecialFrames then table.insert(UISpecialFrames, name) end
end

local function makeMovable(f, saveKey)
  f:SetMovable(true)
  f:EnableMouse(true)
  f:RegisterForDrag("LeftButton")
  f:SetClampedToScreen(true)
  f:SetScript("OnDragStart", f.StartMoving)
  f:SetScript("OnDragStop", function(self)
    self:StopMovingOrSizing()
    if saveKey then
      local point, _, relPoint, x, y = self:GetPoint(1)
      R2F.Library.db.settings[saveKey] = { point, relPoint, x, y }
    end
  end)
end

-- Main window shell: PortraitFrameTemplate if the client has it, else
-- ButtonFrameTemplate, else a dialog-backdrop frame with a close button.
-- Returns the frame; frame.r2fSetTitle(text), frame.r2fPortrait (texture or nil).
function UI.Window(name, width, height, saveKey)
  local hasClose = function(f) return f.CloseButton ~= nil end
  local f = UI.TryTemplate("Frame", name, UIParent, "PortraitFrameTemplate", hasClose)
    or UI.TryTemplate("Frame", name .. "B", UIParent, "ButtonFrameTemplate", hasClose)
  local frameName = f and f:GetName() or (name .. "Plain")
  if not f then
    f = UI.DialogFrame(frameName, UIParent)
    local close = CreateFrame("Button", nil, f, "UIPanelCloseButton")
    close:SetPoint("TOPRIGHT", -4, -4)
    f.CloseButton = close
    local title = f:CreateFontString(nil, "OVERLAY", "R2FHeading")
    title:SetPoint("TOP", 0, -16)
    f.r2fTitle = title
  end
  f:SetSize(width, height)
  f:SetFrameStrata("HIGH")
  f:SetToplevel(true)
  f:Hide()

  local pos = saveKey and R2F.Library.db.settings[saveKey]
  if type(pos) == "table" and pos[1] then
    f:SetPoint(pos[1], UIParent, pos[2] or pos[1], pos[3] or 0, pos[4] or 0)
  else
    f:SetPoint("CENTER", UIParent, "CENTER", 0, 40)
  end
  makeMovable(f, saveKey)
  closeOnEsc(frameName)

  -- Title: PortraitFrameMixin:SetTitle on modern templates, TitleText or
  -- TitleContainer.TitleText on others, our own font string on the fallback.
  function f.r2fSetTitle(text)
    if f.SetTitle then
      f:SetTitle(text)
    elseif f.TitleText then
      f.TitleText:SetText(text)
    elseif f.TitleContainer and f.TitleContainer.TitleText then
      f.TitleContainer.TitleText:SetText(text)
    elseif f.r2fTitle then
      f.r2fTitle:SetText(text)
    end
  end

  -- Portrait texture: newer templates nest it in PortraitContainer, older
  -- ones expose .portrait. Missing on the fallback (no portrait then).
  f.r2fPortrait = (f.PortraitContainer and f.PortraitContainer.portrait) or f.portrait
    or (f.GetPortrait and f:GetPortrait()) or nil
  return f
end

-- Flat window (the main window since 0.31): a dialog-backdrop frame with no
-- Blizzard portrait chrome, named `name`, movable, closes with Esc. The caller
-- builds its own title bar and tabs. frame.r2fBg is the backdrop frame itself.
function UI.FlatWindow(name, width, height, saveKey)
  local f = UI.DialogFrame(name, UIParent)
  f:SetSize(width, height)
  f:SetFrameStrata("HIGH")
  f:SetToplevel(true)
  f:Hide()
  local pos = saveKey and R2F.Library.db.settings[saveKey]
  if type(pos) == "table" and pos[1] then
    f:SetPoint(pos[1], UIParent, pos[2] or pos[1], pos[3] or 0, pos[4] or 0)
  else
    f:SetPoint("CENTER", UIParent, "CENTER", 0, 20)
  end
  makeMovable(f, saveKey)
  closeOnEsc(name)
  return f
end

-- ---------------------------------------------------------------------------
-- Multi-line edit box (import paste box, copy box)
-- ---------------------------------------------------------------------------

-- InputScrollFrameTemplate if available, else
-- UIPanelScrollFrameTemplate + our own EditBox. Returns scrollFrame, editBox.
-- Scroll templates name their scroll bar "$parentScrollBar", so the scroll
-- frame gets a global name (R2F-prefixed) to keep that from colliding.
function UI.MultiLineEdit(parent, name, width, height)
  local scroll = UI.TryTemplate("ScrollFrame", name, parent, "InputScrollFrameTemplate",
    function(s) return s.EditBox ~= nil end)
  local edit
  if scroll then
    edit = scroll.EditBox
    -- No character limit (an all-classes string is ~83 KB) and no
    -- counter under the box.
    edit:SetMaxLetters(0)
    if edit.SetMaxBytes then edit:SetMaxBytes(0) end
    if scroll.CharCount then scroll.CharCount:Hide() end
  else
    scroll = CreateFrame("ScrollFrame", name .. "Plain", parent, "UIPanelScrollFrameTemplate")
    edit = CreateFrame("EditBox", nil, scroll)
    edit:SetMultiLine(true)
    edit:SetAutoFocus(false)
    edit:SetFontObject(ChatFontNormal or GameFontHighlight)
    edit:SetMaxLetters(0)
    edit:SetScript("OnEscapePressed", edit.ClearFocus)
    scroll:SetScrollChild(edit)
    -- The edit box is only as tall as its text; clicks below it should
    -- still put the cursor in the box.
    scroll:EnableMouse(true)
    scroll:SetScript("OnMouseDown", function() edit:SetFocus() end)
  end
  scroll:SetSize(width, height)
  edit:SetWidth(width)
  R2F.Deco.Box(scroll)
  return scroll, edit
end

-- ---------------------------------------------------------------------------
-- Confirm dialog (Replace/Keep mine, Tidy up, Settings > Remove all)
-- ---------------------------------------------------------------------------

local confirm

local function buildConfirm()
  local f = UI.Dialog("R2FConfirm", UIParent)
  f:SetSize(380, 140)
  f:SetPoint("CENTER", 0, 120)
  f:SetFrameStrata("DIALOG")
  f:SetToplevel(true)
  f:EnableMouse(true)
  f:Hide()
  closeOnEsc("R2FConfirm")

  local text = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  text:SetPoint("TOP", 0, -24)
  text:SetWidth(330)
  text:SetJustifyH("CENTER")
  f.text = text

  local yes = UI.Button(f, "primary")
  yes:SetSize(120, 22)
  yes:SetPoint("BOTTOMRIGHT", f, "BOTTOM", -6, 18)
  local no = UI.Button(f, "secondary")
  no:SetSize(120, 22)
  no:SetPoint("BOTTOMLEFT", f, "BOTTOM", 6, 18)
  f.yes, f.no = yes, no

  yes:SetScript("OnClick", function()
    local fn = f.onAccept
    f.onAccept = nil
    f:Hide()
    if fn then fn() end
  end)
  no:SetScript("OnClick", function()
    f.onAccept = nil
    f:Hide()
  end)
  return f
end

-- One dialog at a time; a new request replaces the old one.
-- kind: the accept button's, "primary" unless the question removes or resets something ("danger").
function UI.Confirm(text, acceptLabel, cancelLabel, onAccept, kind)
  confirm = confirm or buildConfirm()
  R2F.Deco.SetKind(confirm.yes, kind or "primary")
  confirm.text:SetText(text)
  confirm.yes:SetText(acceptLabel)
  confirm.no:SetText(cancelLabel)
  confirm.onAccept = onAccept
  confirm:SetHeight(math.max(140, confirm.text:GetStringHeight() + 80))
  confirm:Show()
  UI.PlaySound("IG_MAINMENU_OPEN")
end

-- ---------------------------------------------------------------------------
-- Name prompt (talent loadouts): one line of text, Save / Cancel.
-- ---------------------------------------------------------------------------

local prompt

function UI.Prompt(title, default, acceptLabel, cancelLabel, onAccept)
  if not prompt then
    local f = UI.Dialog("R2FPrompt", UIParent)
    f:SetSize(340, 130)
    f:SetPoint("CENTER", 0, 120)
    f:SetFrameStrata("DIALOG")
    f:SetToplevel(true)
    f:EnableMouse(true)
    f:Hide()
    closeOnEsc("R2FPrompt")
    f.title = f:CreateFontString(nil, "ARTWORK", "R2FHeading")
    f.title:SetPoint("TOP", 0, -20)
    local edit = CreateFrame("EditBox", nil, f, (BackdropTemplateMixin and "BackdropTemplate") or nil)
    if edit.SetBackdrop then
      edit:SetBackdrop({ bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
                         edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border", tile = true, tileSize = 16,
                         edgeSize = 12, insets = { left = 3, right = 3, top = 3, bottom = 3 } })
      R2F.Theme.PaintBackdrop(edit, "edit")
    end
    edit:SetFontObject(ChatFontNormal or GameFontHighlight)
    edit:SetTextInsets(6, 6, 0, 0)
    edit:SetAutoFocus(false)
    edit:SetMaxLetters(24)
    edit:SetSize(280, 24)
    edit:SetPoint("TOP", 0, -48)
    R2F.Deco.Input(edit)
    local function accept()
      local text, fn = edit:GetText(), f.onAccept
      f.onAccept = nil
      f:Hide()
      if fn and text and text ~= "" then fn(text) end
    end
    edit:SetScript("OnEnterPressed", accept)
    edit:SetScript("OnEscapePressed", function() f.onAccept = nil f:Hide() end)
    local yes = UI.Button(f, "primary")
    yes:SetSize(110, 22)
    yes:SetPoint("BOTTOMRIGHT", f, "BOTTOM", -6, 16)
    yes:SetScript("OnClick", accept)
    local no = UI.Button(f, "secondary")
    no:SetSize(110, 22)
    no:SetPoint("BOTTOMLEFT", f, "BOTTOM", 6, 16)
    no:SetScript("OnClick", function() f.onAccept = nil f:Hide() end)
    f.edit, f.yes, f.no = edit, yes, no
    prompt = f
  end
  prompt.title:SetText(title)
  prompt.yes:SetText(acceptLabel)
  prompt.no:SetText(cancelLabel)
  prompt.edit:SetText(default or "")
  prompt.onAccept = onAccept
  prompt:Show()
  prompt.edit:SetFocus()
  prompt.edit:HighlightText()
end

-- "VR, HS, Rend" for a popup. More than `max` names -> "VR, HS and 12 more",
-- so a big Remove all / Tidy up can't grow the dialog off the screen.
function UI.NameList(names, max)
  max = max or 20
  if #names <= max then return table.concat(names, ", ") end
  local head = {}
  for i = 1, max do head[i] = names[i] end
  return R2F.L.LIST_MORE:format(table.concat(head, ", "), #names - max)
end

-- ---------------------------------------------------------------------------
-- Check box / radio button (Settings)
-- ---------------------------------------------------------------------------

-- Blizzard's UIRadioButtonTemplate / UICheckButtonTemplate when the client
-- has them, else a plain CheckButton with Blizzard's check-box textures.
-- The label is always our own font string to the right: the templates' text
-- region differs between clients (.text, .Text or only a global $parentText),
-- and the radio template's is not guaranteed to exist at all.
-- Callers set the checked state themselves from the saved setting after every
-- click, rather than trusting the button's own toggle, so a radio pair can't
-- end up with both or neither checked.
function UI.CheckButton(parent, label, radio)
  if not radio then return UI.Switch(parent, label) end
  local isButton = function(b) return b.SetChecked ~= nil end
  local b = UI.TryTemplate("CheckButton", nil, parent, "UIRadioButtonTemplate", isButton)
    or UI.TryTemplate("CheckButton", nil, parent, "UICheckButtonTemplate", isButton)
  if not b then
    b = CreateFrame("CheckButton", nil, parent)
    b:SetNormalTexture("Interface\\Buttons\\UI-CheckBox-Up")
    b:SetPushedTexture("Interface\\Buttons\\UI-CheckBox-Down")
    b:SetHighlightTexture("Interface\\Buttons\\UI-CheckBox-Highlight", "ADD")
    b:SetCheckedTexture("Interface\\Buttons\\UI-CheckBox-Check")
  end
  b:SetSize(16, 16)
  local text = b:CreateFontString(nil, "ARTWORK", "R2FBody")
  text:SetPoint("LEFT", b, "RIGHT", 4, 0)
  text:SetText(label)
  b:SetHitRectInsets(0, -(text:GetStringWidth() + 4), 0, 0)
  b.r2fLabel = text
  return b
end

-- On/off switch (the look of the new window): a slim track with a round-ish
-- knob that slides; green when on, black with a grey rim when off. A plain
-- CheckButton underneath, so every caller keeps using SetChecked / GetChecked /
-- SetScript("OnClick") / SetEnabled and the r2fLabel text exactly as with a
-- check box. Drawn from our own textures only (no Blizzard template).
-- (Classic: the pill in Theme.lua's `on` / `off` / `swRim`; Codex: a framed square with a gold tick, R2F.Deco.Switch)
local themedParts = setmetatable({}, { __mode = "k" })      -- every switch / black box, repainted on a theme change
R2F.Theme.OnChange(function()
  for b in pairs(themedParts) do b.r2fPaint() end
end)
local DOT = "Interface\\AddOns\\RoadToForever\\media\\dot"
local SW_W, SW_H = 28, 12

-- A pill (rounded on both ends) made from two round caps and a bar between
-- them, all tinted together. `inset` shrinks it evenly on every side.
local function pill(parent, layer, inset, w, h)
  local d = h - 2 * inset
  local p = { parts = {} }
  local function add(width, point, x)
    local t = parent:CreateTexture(nil, layer)
    t:SetSize(width, d)
    t:SetPoint(point, parent, point, x, 0)
    p.parts[#p.parts + 1] = t
    return t
  end
  local l = add(d, "LEFT", inset)
  l:SetTexture(DOT)
  local r = add(d, "RIGHT", -inset)
  r:SetTexture(DOT)
  add(w - 2 * inset - d, "CENTER", 0)
  function p.color(c, a)
    l:SetVertexColor(c[1], c[2], c[3], a or 1)
    r:SetVertexColor(c[1], c[2], c[3], a or 1)
    p.parts[3]:SetColorTexture(c[1], c[2], c[3], a or 1)
  end
  return p
end

function UI.Switch(parent, label)
  local b = CreateFrame("CheckButton", nil, parent)
  b:SetSize(SW_W, SW_H)
  local rim = pill(b, "BACKGROUND", 0, SW_W, SW_H)
  local track = pill(b, "BORDER", 1, SW_W, SW_H)
  local knob = b:CreateTexture(nil, "ARTWORK")
  knob:SetSize(8, 8)
  knob:SetTexture(DOT)
  b.r2fRim, b.r2fTrack, b.r2fKnob = rim, track, knob

  local function paint()
    local on = b:GetChecked() and true or false
    local th = R2F.Theme.Get()
    rim.color(th.swRim)
    track.color(on and th.on or th.off)
    if on then knob:SetVertexColor(1, 1, 1) else knob:SetVertexColor(0.7, 0.7, 0.72) end
    knob:ClearAllPoints()
    if on then knob:SetPoint("RIGHT", b, "RIGHT", -2, 0) else knob:SetPoint("LEFT", b, "LEFT", 2, 0) end
    b:SetAlpha(b.r2fEnabled == false and 0.45 or 1)
    if b.r2fSkinPaint then b.r2fSkinPaint() end
  end
  b.r2fPaint = paint
  themedParts[b] = true
  local ownParts = {}
  for _, p in ipairs(rim.parts) do ownParts[#ownParts + 1] = p end
  for _, p in ipairs(track.parts) do ownParts[#ownParts + 1] = p end
  R2F.Deco.Switch(b, ownParts, knob)

  -- Callers set the state themselves after a click (SetChecked), and the
  -- button also toggles on its own; repaint after both.
  local setChecked, setEnabled = b.SetChecked, b.SetEnabled
  b.SetChecked = function(self, v) setChecked(self, v); paint() end
  b.SetEnabled = function(self, v) b.r2fEnabled = v and true or false; setEnabled(self, v); paint() end
  b:SetScript("PostClick", paint)

  local text = b:CreateFontString(nil, "ARTWORK", "R2FBody")
  text:SetPoint("LEFT", b, "RIGHT", 6, 0)
  text:SetText(label)
  b:SetHitRectInsets(0, -(text:GetStringWidth() + 6), 0, 0)
  b.r2fLabel = text
  paint()
  return b
end

-- Small black square tick box (the "mark all in this zone" box in the quest
-- log): black inside, thin grey rim, a green square when ticked. Same API as
-- UI.Switch (SetChecked / GetChecked / OnClick). It sits on a game window, so no skin changes it.
function UI.BlackBox(parent, size)
  size = size or 16
  local b = CreateFrame("CheckButton", nil, parent)
  b:SetSize(size, size)
  local rim = b:CreateTexture(nil, "BACKGROUND")
  rim:SetAllPoints(b)
  rim:SetColorTexture(0.45, 0.45, 0.48, 1)
  local fill = b:CreateTexture(nil, "BORDER")
  fill:SetPoint("TOPLEFT", b, "TOPLEFT", 1, -1)
  fill:SetPoint("BOTTOMRIGHT", b, "BOTTOMRIGHT", -1, 1)
  fill:SetColorTexture(0, 0, 0, 1)
  local tick = b:CreateTexture(nil, "ARTWORK")
  tick:SetPoint("TOPLEFT", b, "TOPLEFT", 4, -4)
  tick:SetPoint("BOTTOMRIGHT", b, "BOTTOMRIGHT", -4, 4)
  b.r2fTick = tick
  local function paint()
    local th = R2F.Theme.Get("classic")
    rim:SetColorTexture(th.swRim[1], th.swRim[2], th.swRim[3], 1)
    tick:SetColorTexture(th.on[1], th.on[2], th.on[3], 1)
    if b:GetChecked() then tick:Show() else tick:Hide() end
  end
  b.r2fPaint = paint
  local setChecked = b.SetChecked
  b.SetChecked = function(self, v) setChecked(self, v); paint() end
  b:SetScript("PostClick", paint)
  paint()
  return b
end

-- ---------------------------------------------------------------------------
-- Context menu (minimap button right-click)
-- ---------------------------------------------------------------------------

-- items = { { kind = "title" | "button" | "check" | "divider", text =,
--             func = function() end, isChecked = function() return bool end,
--             onRemove = function() end, removeTip = }, ... }  -- onRemove: a small X on the row
--
-- Why not UIDropDownMenu / EasyMenu: those write Blizzard's shared
-- UIDROPDOWNMENU_* globals, the classic source of "action blocked" taint in
-- Classic clients. Blizzard's newer MenuUtil doesn't have that problem
-- and Minimap.lua uses it when the client has it; this plain frame is the
-- fallback, built from tooltip/quest textures so it still looks native.
-- One menu at a time (named, so Esc closes it); it closes after a click or
-- when the mouse has left it for a moment, like MacroBook's two-item menu.
local menuFrame
local ROW_H, MENU_W = 18, 190

local function buildMenuFrame()
  local m = CreateFrame("Frame", "R2FMenu", UIParent, (BackdropTemplateMixin and "BackdropTemplate") or nil)
  if m.SetBackdrop then
    m:SetBackdrop({
      bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
      edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
      tile = true, tileSize = 16, edgeSize = 16,
      insets = { left = 4, right = 4, top = 4, bottom = 4 },
    })
    R2F.Theme.PaintBackdrop(m, "menu")
  end
  R2F.Deco.Dialog(m, "menu")
  m:SetFrameStrata("DIALOG")
  m:SetClampedToScreen(true)
  m:EnableMouse(true)
  m:Hide()
  m.rows = {}
  closeOnEsc("R2FMenu")
  m:SetScript("OnLeave", function(self)
    if not (C_Timer and C_Timer.After) then return end
    C_Timer.After(0.4, function()
      if self:IsShown() and not self:IsMouseOver() then self:Hide() end
    end)
  end)
  return m
end

local function menuRow(m, i)
  local r = m.rows[i]
  if r then return r end
  r = CreateFrame("Button", nil, m)
  r:SetSize(MENU_W - 16, ROW_H)
  r:SetPoint("TOPLEFT", 8, -8 - (i - 1) * ROW_H)
  r:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
  r.text = r:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  r.text:SetPoint("LEFT", 20, 0)
  r.text:SetJustifyH("LEFT")
  r.check = r:CreateTexture(nil, "ARTWORK")
  r.check:SetSize(16, 16)
  r.check:SetPoint("LEFT", 0, 0)
  r.line = r:CreateTexture(nil, "ARTWORK")
  r.line:SetTexture("Interface\\Common\\UI-TooltipDivider-Transparent")
  r.line:SetSize(MENU_W - 24, 8)
  r.line:SetPoint("LEFT", 4, 0)
  -- Stay open while the mouse moves over the rows (they're the menu too).
  r:SetScript("OnLeave", function() local s = m:GetScript("OnLeave"); if s then s(m) end end)
  r.remove = CreateFrame("Button", nil, r)
  r.remove:SetSize(ROW_H - 2, ROW_H - 2)
  r.remove:SetPoint("RIGHT", 0, 0)
  r.remove:SetNormalTexture("Interface\\Buttons\\UI-StopButton")
  r.remove:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
  r.remove:SetScript("OnClick", function()
    if r.item and r.item.onRemove then r.item.onRemove() end
  end)
  r.remove:SetScript("OnEnter", function(self)
    if not (r.item and r.item.removeTip) then return end
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:AddLine(r.item.removeTip, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  r.remove:SetScript("OnLeave", function()
    GameTooltip:Hide()
    local s = m:GetScript("OnLeave"); if s then s(m) end
  end)
  m.rows[i] = r
  return r
end

-- stay = redraw in place (after a row was removed) instead of moving to the cursor.
function UI.ContextMenu(items, stay)
  menuFrame = menuFrame or buildMenuFrame()
  local m = menuFrame
  m.items = items
  for i, it in ipairs(items) do
    local r = menuRow(m, i)
    r.item = it
    r.text:SetText(it.text or "")
    r.line:SetShown(it.kind == "divider")
    if it.kind == "title" then
      r.text:SetFontObject(_G.R2FHeadingSmall or _G.R2FBody)
      r.text:SetPoint("LEFT", 0, 0)
    else
      r.text:SetFontObject(_G.R2FBodySmall or _G.R2FBody)
      r.text:SetPoint("LEFT", 20, 0)
    end
    -- Title and divider rows aren't clickable.
    r:SetEnabled(it.kind == "button" or it.kind == "check")
    r:EnableMouse(it.kind == "button" or it.kind == "check")
    if it.kind == "check" then
      local on = it.isChecked and it.isChecked()
      r.check:SetTexture(on and "Interface\\Buttons\\UI-CheckBox-Check" or "Interface\\Buttons\\UI-CheckBox-Up")
      r.check:Show()
    else
      r.check:Hide()
    end
    r:SetScript("OnClick", function(self)
      m:Hide()
      if self.item and self.item.func then self.item.func() end
    end)
    r.remove:SetShown(it.onRemove ~= nil)
    r:Show()
  end
  for i = #items + 1, #m.rows do m.rows[i]:Hide(); m.rows[i].item = nil end
  m:SetSize(MENU_W, #items * ROW_H + 16)
  if stay and m:IsShown() then return m end
  m:ClearAllPoints()
  -- Under the cursor, so the mouse starts inside it.
  local x, y = GetCursorPosition()
  local scale = UIParent:GetEffectiveScale()
  m:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", x / scale - 20, y / scale + 10)
  m:Show()
  return m
end

-- ---------------------------------------------------------------------------
-- Copy box (right-click > Copy text; /r2f copybuild)
-- ---------------------------------------------------------------------------

local copyBox

-- hint = the line above the box; default "Press Ctrl+C to copy, then Esc."
-- Copy my build passes its own ("Press Ctrl+C, then paste it in your
-- browser or Discord.").
function UI.ShowCopy(text, hint)
  if not copyBox then
    local f = UI.Dialog("R2FCopy", UIParent)
    f:SetSize(420, 220)
    f:SetPoint("CENTER", 0, 80)
    f:SetFrameStrata("DIALOG")
    f:SetToplevel(true)
    f:EnableMouse(true)
    f:Hide()
    closeOnEsc("R2FCopy")
    f.hint = f:CreateFontString(nil, "ARTWORK", "R2FHeading")
    f.hint:SetPoint("TOP", 0, -18)
    local scroll, edit = UI.MultiLineEdit(f, "R2FCopyScroll", 350, 130)
    scroll:SetPoint("TOPLEFT", 24, -44)
    edit:SetScript("OnEscapePressed", function() f:Hide() end)
    -- Keep the text intact: typing into the copy box would only confuse.
    edit:HookScript("OnTextChanged", function(self, user)
      if user then self:SetText(f.text or ""); self:HighlightText() end
    end)
    local close = UI.CloseButton(f)
    close:SetPoint("TOPRIGHT", -4, -4)
    f.edit = edit
    copyBox = f
  end
  copyBox.hint:SetText(hint or R2F.L.COPY_HINT)
  copyBox.text = text
  copyBox.edit:SetText(text)
  copyBox:Show()
  copyBox.edit:SetFocus()
  copyBox.edit:HighlightText()
end
