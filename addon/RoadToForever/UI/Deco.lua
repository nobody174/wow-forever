-- UI/Deco.lua: the skins of our widgets and window: Codex (our textures, media/codex) and Classic (the game's own art).
--
-- Every function takes one of OUR frames and dresses it; a look change repaints all of them (Deco.Refresh). A skin changes
-- textures, tints and fonts only: no widget is added, moved or resized by a look. Nothing is written into the game's
-- frames. Colours are roles of Theme.lua. Without the exported textures (Images.lua) everything stays Classic.

local _, R2F = ...

local Deco = {}
R2F.Deco = Deco

local IMG = "Interface\\AddOns\\RoadToForever\\media\\codex\\codex_"
local STOCK_KNOB = "Interface\\Buttons\\UI-SliderBar-Button-Horizontal"

function Deco.On()
  local th = R2F.Theme.Get()
  return th.skin == "codex" and R2F.Images ~= nil and R2F.Images.codex == true
end

local painters = {}       -- one function per dressed widget; each takes "is Codex on"

local function register(paint)
  painters[#painters + 1] = paint
  paint(Deco.On())
end

function Deco.Refresh()
  local on = Deco.On()
  for _, paint in ipairs(painters) do paint(on) end
end

R2F.Theme.OnChange(function() Deco.Refresh() end)

local function tex(parent, layer, sub, name, tile)
  local t = parent:CreateTexture(nil, layer or "BACKGROUND", nil, sub or 0)
  if name then
    if tile then
      t:SetTexture(IMG .. name, "REPEAT", "REPEAT")
      t:SetHorizTile(true)
      t:SetVertTile(true)
    else
      t:SetTexture(IMG .. name)
    end
  end
  t:Hide()
  return t
end

local function tint(t, role)
  local c = R2F.Theme.Role(R2F.Theme.Get(), role)
  t:SetVertexColor(c[1], c[2], c[3], c[4] or 1)
end

local function fill(t, role, alpha)
  local c = R2F.Theme.Role(R2F.Theme.Get(), role)
  t:SetColorTexture(c[1], c[2], c[3], (c[4] or 1) * (alpha or 1))
end

local function setShown(list, shown)
  for _, t in ipairs(list) do t:SetShown(shown and true or false) end
end

-- A three-part bar (left cap, stretched middle, right cap) over `parent`. `capw` is the cap's width on screen, `cap` its
-- width in texture coordinates.
local function threeSlice(parent, layer, sub, capw, cap)
  local l, m, r = tex(parent, layer, sub), tex(parent, layer, sub), tex(parent, layer, sub)
  l:SetPoint("TOPLEFT", parent, "TOPLEFT", 0, 0)
  l:SetPoint("BOTTOMLEFT", parent, "BOTTOMLEFT", 0, 0)
  l:SetWidth(capw)
  l:SetTexCoord(0, cap, 0, 1)
  r:SetPoint("TOPRIGHT", parent, "TOPRIGHT", 0, 0)
  r:SetPoint("BOTTOMRIGHT", parent, "BOTTOMRIGHT", 0, 0)
  r:SetWidth(capw)
  r:SetTexCoord(1 - cap, 1, 0, 1)
  m:SetPoint("TOPLEFT", l, "TOPRIGHT", 0, 0)
  m:SetPoint("BOTTOMRIGHT", r, "BOTTOMLEFT", 0, 0)
  m:SetTexCoord(cap, 1 - cap, 0, 1)
  local bar = { parts = { l, m, r } }
  function bar.set(name)
    for _, t in ipairs(bar.parts) do t:SetTexture(IMG .. name) end
  end
  return bar
end

-- A 3 x 3 slice of one square texture around `rel` (corner `capw` on screen, `cap` of the texture).
function Deco.NineSlice(parent, rel, capw, cap, layer, sub, noCentre, name)
  local xs = { 0, cap, 1 - cap, 1 }
  local bar = { parts = {} }
  for row = 1, 3 do
    for col = 1, 3 do
      if not (noCentre and row == 2 and col == 2) then
        local t = tex(parent, layer, sub, name)
        t:SetTexCoord(xs[col], xs[col + 1], xs[row], xs[row + 1])
        -- Corner points only: a side point (LEFT, TOP) also pins the middle of the other axis, which would
        -- override the cell's own size and stretch a corner over half the frame.
        local v = (row == 3) and "BOTTOM" or "TOP"
        local h = (col == 3) and "RIGHT" or "LEFT"
        local x = (col == 2) and capw or 0
        local y = (row == 2) and -capw or 0
        t:SetPoint(v .. h, rel, v .. h, x, y)
        if col == 2 then t:SetPoint(v .. "RIGHT", rel, v .. "RIGHT", -capw, y) else t:SetWidth(capw) end
        if row == 2 then t:SetPoint("BOTTOM" .. h, rel, "BOTTOM" .. h, x, capw) else t:SetHeight(capw) end
        if row == 2 and col == 2 then t:SetPoint("BOTTOMRIGHT", rel, "BOTTOMRIGHT", -capw, capw) end
        bar.parts[#bar.parts + 1] = t
      end
    end
  end
  return bar
end

-- ---------------------------------------------------------------------------
-- Buttons: primary (the one main action of a screen), secondary (everything else), danger (destroys something) and
-- segment (one of two to four choices). Classic: the game's red button, secondary and unchosen segments greyed.
-- ---------------------------------------------------------------------------
local function font(b, method, name)
  if b[method] and _G[name] then b[method](b, _G[name]) end
end

local function enabled(b)
  if not b.IsEnabled then return true end
  return b:IsEnabled() and true or false
end

local function look(e)
  if e.kind == "segment" then return e.selected and "primary" or "secondary" end
  return e.kind
end

local function paintButton(e, on)
  local b, kind = e.btn, look(e)
  local live = enabled(b)
  e.bar.set("btn_" .. kind)
  e.hover.set("btn_" .. kind .. "_hover")
  setShown(e.bar.parts, on)
  -- The HIGHLIGHT layer is drawn by the game while the mouse is over the button: no script that a caller could replace.
  -- The chosen segment shows no hover art: it is opaque and would cover the label and the mark.
  setShown(e.hover.parts, on and live and not (e.kind == "segment" and e.selected))
  for _, t in ipairs(e.bar.parts) do
    if t.SetDesaturated then t:SetDesaturated(on and not live) end
    tint(t, (not live) and "off" or (e.down and "pressed" or "art"))
  end
  local grey = not on and (e.kind == "secondary" or (e.kind == "segment" and not e.selected))
  for _, region in ipairs(e.art) do
    if region.SetDesaturated then region:SetDesaturated(grey) end
    tint(region, grey and "stockGrey" or "art")
    -- After the tint: a texture's vertex colour carries its alpha, so tinting last would show the stock art again.
    region:SetAlpha(on and 0 or 1)
  end
  local hl = b.GetHighlightTexture and b:GetHighlightTexture()
  if hl and hl.SetAlpha then hl:SetAlpha(on and 0 or 1) end
  local normal = "R2FButton"
  if on and kind ~= "primary" then normal = "R2FButtonPlain" end
  if on and kind == "danger" then normal = "R2FButtonDanger" end
  if not on and e.kind == "segment" and not e.selected then normal = "R2FButtonHover" end
  font(b, "SetNormalFontObject", normal)
  font(b, "SetHighlightFontObject", on and "R2FButton" or "R2FButtonHover")
  font(b, "SetDisabledFontObject", "R2FButtonOff")
  if e.mark then
    fill(e.mark, "accentTex")
    e.mark:SetShown(e.kind == "segment" and e.selected == true)
  end
end

function Deco.Button(b, kind)
  if b.r2fSkin then
    Deco.SetKind(b, kind)
    return b
  end
  local e = { btn = b, kind = kind or "secondary", art = {} }
  for _, key in ipairs({ "Left", "Middle", "Right" }) do
    if b[key] then e.art[#e.art + 1] = b[key] end
  end
  e.bar = threeSlice(b, "BACKGROUND", 1, 8, 16 / 128)
  e.hover = threeSlice(b, "HIGHLIGHT", 1, 8, 16 / 128)
  if e.kind == "segment" then
    e.mark = b:CreateTexture(nil, "OVERLAY")
    e.mark:SetPoint("BOTTOMLEFT", b, "BOTTOMLEFT", 6, 1)
    e.mark:SetPoint("BOTTOMRIGHT", b, "BOTTOMRIGHT", -6, 1)
    e.mark:SetHeight(2)
    e.mark:Hide()
    b.mark = e.mark
  end
  b.r2fSkin = e
  if b.SetPushedTextOffset then b:SetPushedTextOffset(0, -1) end
  local function repaint() paintButton(e, Deco.On()) end
  if b.HookScript then
    b:HookScript("OnEnable", repaint)
    b:HookScript("OnDisable", repaint)
    b:HookScript("OnMouseDown", function() e.down = true repaint() end)
    b:HookScript("OnMouseUp", function() e.down = false repaint() end)
    b:HookScript("OnHide", function() e.down = false end)
    b:HookScript("OnShow", repaint)
  end
  register(function(on) paintButton(e, on) end)
  return b
end

function Deco.SetKind(b, kind)
  local e = b.r2fSkin
  if not (e and kind) then return end
  e.kind = kind
  paintButton(e, Deco.On())
end

-- ---------------------------------------------------------------------------
-- Tabs: not buttons. Text on the band; the chosen one is a raised tab with a small diamond under it (Codex) or a gold
-- bar under it (Classic).
-- ---------------------------------------------------------------------------
local function paintTab(e, on)
  local b, sel = e.btn, e.selected == true
  e.bar.set(sel and "tab_on" or "tab_off")
  setShown(e.bar.parts, on)
  setShown(e.hover.parts, on and not sel)
  local mark = e.mark
  mark:ClearAllPoints()
  if on then
    mark:SetTexture(IMG .. "tab_mark")
    tint(mark, "art")
    mark:SetSize(9, 9)
    mark:SetPoint("BOTTOM", b, "BOTTOM", 0, -3)
  else
    fill(mark, "accentTex")
    mark:SetHeight(3)
    mark:SetPoint("BOTTOMLEFT", b, "BOTTOMLEFT", 6, 1)
    mark:SetPoint("BOTTOMRIGHT", b, "BOTTOMRIGHT", -6, 1)
  end
  -- The mark under the chosen tab takes your class colour.
  local cr, cg, cb = R2F.Spec.ClassColor()
  if mark.SetDesaturated then mark:SetDesaturated(on and cr ~= nil) end
  if cr then
    if on then mark:SetVertexColor(cr, cg, cb) else mark:SetColorTexture(cr, cg, cb, 1) end
  end
  mark:SetShown(sel)
  font(b, "SetNormalFontObject", sel and "R2FTabOn" or "R2FTab")
  font(b, "SetHighlightFontObject", "R2FTabOn")
end

function Deco.Tab(b)
  if b.r2fSkin then return b end
  local e = { btn = b, tab = true }
  e.bar = threeSlice(b, "BACKGROUND", 1, 8, 16 / 128)
  e.hover = threeSlice(b, "HIGHLIGHT", 1, 8, 16 / 128)
  e.hover.set("btn_secondary_hover")
  for _, t in ipairs(e.hover.parts) do t:SetAlpha(0.35) end
  e.mark = b:CreateTexture(nil, "OVERLAY", nil, 3)
  e.mark:Hide()
  b.mark, b.r2fSkin = e.mark, e
  register(function(on) paintTab(e, on) end)
  return b
end

-- The chosen tab or segment.
function Deco.SetSelected(b, sel)
  local e = b.r2fSkin
  if not e then return end
  e.selected = sel and true or false
  if e.tab then paintTab(e, Deco.On()) else paintButton(e, Deco.On()) end
end

-- ---------------------------------------------------------------------------
-- Close button: the game's red X in Classic; in Codex our own square with a bronze rim, a gold X and a glow under the
-- mouse. One widget. The settings cog is the same square with a gear.
-- ---------------------------------------------------------------------------
local function squareButton(b, art)
  local function square(layer, sub, name, size)
    local t = tex(b, layer, sub, name)
    t:SetPoint("CENTER", b, "CENTER", 0, 0)
    t:SetSize(size, size)
    return t
  end
  local face = square("ARTWORK", 2, art, 22)
  local hover = square("HIGHLIGHT", 1, art .. "_hover", 22)
  local glow = square("HIGHLIGHT", 2, "glow", 34)
  glow:SetBlendMode("ADD")
  register(function(on)
    setShown({ face, hover, glow }, on)
    if on then tint(glow, "glow") end
    for _, get in ipairs({ "GetNormalTexture", "GetPushedTexture", "GetHighlightTexture", "GetDisabledTexture" }) do
      local t = b[get] and b[get](b)
      if t and t.SetAlpha then t:SetAlpha(on and 0 or 1) end
    end
  end)
  return { face = face, hover = hover, glow = glow }
end

function Deco.Close(b)
  if not b.r2fClose then b.r2fClose = squareButton(b, "close") end
  return b
end

function Deco.Cog(b)
  if not b.r2fCog then b.r2fCog = squareButton(b, "cog") end
  return b
end

-- ---------------------------------------------------------------------------
-- Check box: UI.Switch keeps its size and hit area; Codex draws a framed square with a gold tick instead of the pill.
-- ---------------------------------------------------------------------------
function Deco.Switch(b, own, knob)
  local box = b:CreateTexture(nil, "ARTWORK", nil, 3)
  box:SetSize(18, 18)
  box:SetPoint("CENTER", b, "CENTER", 0, 0)
  box:Hide()
  b.r2fBox = box
  local function paint(on)
    box:SetTexture(IMG .. (b:GetChecked() and "check_on" or "check_off"))
    box:SetShown(on)
    setShown(own, not on)
    knob:SetShown(not on)
  end
  b.r2fSkinPaint = function() paint(Deco.On()) end
  register(paint)
end

-- ---------------------------------------------------------------------------
-- Text field: Codex shows a recessed plate and a blue line round it while it has the keyboard.
-- ---------------------------------------------------------------------------
local function lines(frame, layer, sub)
  local out = {}
  for _, spec in ipairs({
    { "TOPLEFT", "TOPRIGHT", true }, { "BOTTOMLEFT", "BOTTOMRIGHT", true },
    { "TOPLEFT", "BOTTOMLEFT", false }, { "TOPRIGHT", "BOTTOMRIGHT", false },
  }) do
    local t = frame:CreateTexture(nil, layer, nil, sub)
    t:SetPoint(spec[1], frame, spec[1], 0, 0)
    t:SetPoint(spec[2], frame, spec[2], 0, 0)
    if spec[3] then t:SetHeight(1) else t:SetWidth(1) end
    t:Hide()
    out[#out + 1] = t
  end
  return out
end

function Deco.Input(edit)
  if edit.r2fInput then return edit end
  local art = {}
  for _, key in ipairs({ "Left", "Middle", "Right" }) do
    if edit[key] then art[#art + 1] = edit[key] end
  end
  local bar = threeSlice(edit, "BACKGROUND", 1, 8, 16 / 128)
  bar.set("input")
  local focus = lines(edit, "BORDER", 2)
  local e = { bar = bar, focus = focus }
  edit.r2fInput = e
  local function paint(on)
    setShown(bar.parts, on)
    for _, region in ipairs(art) do region:SetAlpha(on and 0 or 1) end
    if edit.SetBackdropBorderColor then edit:SetBackdropBorderColor(1, 1, 1, on and 0 or 1) end
    for _, t in ipairs(focus) do
      fill(t, "focus")
      t:SetShown(on and e.has == true)
    end
  end
  if edit.HookScript then
    edit:HookScript("OnEditFocusGained", function() e.has = true paint(Deco.On()) end)
    edit:HookScript("OnEditFocusLost", function() e.has = false paint(Deco.On()) end)
  end
  register(paint)
  return edit
end

-- ---------------------------------------------------------------------------
-- Slider: a thin recessed track and a bronze diamond knob, no tick marks. `sl.r2fTicks` (our own) are hidden in Codex.
-- ---------------------------------------------------------------------------
function Deco.Slider(sl)
  if sl.r2fSlider then return sl end
  local knob = sl.GetThumbTexture and sl:GetThumbTexture()
  local own = {}
  if sl.GetRegions then
    for _, region in ipairs({ sl:GetRegions() }) do
      if region ~= knob and region.IsObjectType and region:IsObjectType("Texture") then own[#own + 1] = region end
    end
  end
  local knobFile = (knob and knob.GetTexture and knob:GetTexture()) or STOCK_KNOB
  local track = threeSlice(sl, "BACKGROUND", 1, 8, 8 / 128)
  track.set("slider_track")
  sl.r2fSlider = { track = track }
  register(function(on)
    setShown(track.parts, on)
    for _, region in ipairs(own) do region:SetAlpha(on and 0 or 1) end
    if sl.SetThumbTexture then
      sl:SetThumbTexture(on and (IMG .. "slider_knob") or knobFile)
      local t = sl.GetThumbTexture and sl:GetThumbTexture()
      if t then
        local size = on and 18 or 32
        t:SetSize(size, size)
        tint(t, "thumb")
      end
    end
    for _, t in ipairs(sl.r2fTicks or {}) do t:SetShown(not on) end
  end)
  return sl
end

-- ---------------------------------------------------------------------------
-- Icon slot: a game icon, cropped, inside our own frame (Codex) or inside the game's slot art `border` (Classic).
-- ---------------------------------------------------------------------------
function Deco.Slot(owner, icon, border, size)
  local frame = owner:CreateTexture(nil, "OVERLAY", nil, 1)
  frame:SetTexture(IMG .. "slot")
  frame:SetSize(size + 8, size + 8)
  frame:SetPoint("CENTER", icon, "CENTER", 0, 0)
  frame:Hide()
  owner.r2fSlot = frame
  register(function(on)
    frame:SetShown(on)
    border:SetAlpha(on and 0 or 1)
    if on then icon:SetTexCoord(0.07, 0.93, 0.07, 0.93) else icon:SetTexCoord(0, 1, 0, 1) end
  end)
  return frame
end

-- ---------------------------------------------------------------------------
-- The three frame tiers: "hairline" (a 1 px line), "panel" (bronze with corner studs) and "relic" (double line with a
-- gem on top; one per screen). x, y = top left inside `parent`. Codex only: Classic draws none.
-- ---------------------------------------------------------------------------
local TIERS = {
  panel = { art = "frame_panel", capw = 16 },
  relic = { art = "frame_relic", capw = 24 },
}

function Deco.Panel(parent, tier, x, y, w, h, sub)
  local p = { tier = tier, parts = {}, wanted = true }
  local rect = parent:CreateTexture(nil, "BACKGROUND", nil, sub or -6)
  rect:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y)
  rect:SetSize(w, h)
  rect:Hide()
  p.rect = rect
  local style = TIERS[tier]
  if style then
    p.parts = Deco.NineSlice(parent, rect, style.capw, 0.25, "BACKGROUND", sub or -6, false, style.art).parts
    if tier == "relic" then
      local gem = tex(parent, "BORDER", 3, "gem")
      gem:SetSize(18, 18)
      gem:SetPoint("CENTER", rect, "TOP", 0, -2)
      p.gem = gem
      p.parts[#p.parts + 1] = gem
    end
  else
    p.tier = "hairline"
    for _, spec in ipairs({
      { "TOPLEFT", "TOPRIGHT", true }, { "BOTTOMLEFT", "BOTTOMRIGHT", true },
      { "TOPLEFT", "BOTTOMLEFT", false }, { "TOPRIGHT", "BOTTOMRIGHT", false },
    }) do
      local t = tex(parent, "BACKGROUND", sub or -6)
      t:SetPoint(spec[1], rect, spec[1], 0, 0)
      t:SetPoint(spec[2], rect, spec[2], 0, 0)
      if spec[3] then t:SetHeight(1) else t:SetWidth(1) end
      p.parts[#p.parts + 1] = t
    end
  end
  local function paint(on)
    if p.tier == "hairline" then
      for _, t in ipairs(p.parts) do fill(t, "hairline") end
    end
    setShown(p.parts, on and p.wanted)
  end
  function p.show(wanted)
    p.wanted = wanted and true or false
    paint(Deco.On())
  end
  register(paint)
  return p
end

-- ---------------------------------------------------------------------------
-- The main window: stone behind everything, leather under the title and the tabs, a panel frame round the edge and a
-- divider under the tab strip. ctx: { topH = height of the title bar and the strip }.
-- ---------------------------------------------------------------------------
local win

function Deco.Window(frame, ctx)
  if win then return end
  local d = {}
  d.stone = tex(frame, "BACKGROUND", 1, "stone", true)
  d.stone:SetPoint("TOPLEFT", frame, "TOPLEFT", 2, -2)
  d.stone:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -2, 2)
  -- The leather band behind the title and the tabs.
  d.leather = tex(frame, "BACKGROUND", 2, "leather", true)
  d.leather:SetPoint("TOPLEFT", frame, "TOPLEFT", 2, -2)
  d.leather:SetPoint("BOTTOMRIGHT", frame, "TOPRIGHT", -2, -ctx.topH)
  d.frame = Deco.NineSlice(frame, frame, 16, 0.25, "BORDER", 1, true, "frame_panel")
  -- Under the tab strip: our divider, in place of the flat line.
  d.divider = tex(frame, "ARTWORK", 1, "divider")
  d.divider:SetHeight(8)
  d.divider:SetPoint("TOPLEFT", frame, "TOPLEFT", 12, -(ctx.topH - 4))
  d.divider:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -12, -(ctx.topH - 4))
  win = d
  frame.r2fDeco = d
end

-- ---------------------------------------------------------------------------
-- Our dialogs (confirm, name prompt, import, copy, the edit bar, menus). Codex: stone, the panel frame and no stock
-- dialog backdrop; Classic leaves the game's backdrop as it was. kind "menu": the menu's own fill and a hairline.
-- ---------------------------------------------------------------------------
function Deco.Dialog(frame, kind)
  if frame.r2fDialog then return frame end
  local d = { parts = {} }
  frame.r2fDialog = d
  local menu = kind == "menu"
  if menu then
    d.parts = lines(frame, "BORDER", 2)
  else
    d.stone = tex(frame, "BACKGROUND", 1, "stone", true)
    d.stone:SetPoint("TOPLEFT", frame, "TOPLEFT", 2, -2)
    d.stone:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -2, 2)
    d.parts = Deco.NineSlice(frame, frame, 16, 0.25, "BORDER", 1, true, "frame_panel").parts
  end
  register(function(on)
    if d.stone then d.stone:SetShown(on) end
    for _, t in ipairs(d.parts) do
      if menu then fill(t, "hairline") end
      t:SetShown(on)
    end
    if frame.SetBackdropBorderColor then frame:SetBackdropBorderColor(1, 1, 1, on and 0 or 1) end
    if not menu and frame.SetBackdropColor then frame:SetBackdropColor(1, 1, 1, on and 0 or 1) end
  end)
  return frame
end

-- A multi-line edit box (an InputScrollFrameTemplate): Codex hides the template's own border pieces and draws a recessed
-- plate with a hairline instead.
function Deco.Box(scroll)
  if scroll.r2fBox then return scroll end
  local art = {}
  if scroll.GetRegions then
    for _, region in ipairs({ scroll:GetRegions() }) do
      if region.SetAlpha then art[#art + 1] = region end
    end
  end
  local plate = scroll:CreateTexture(nil, "BACKGROUND", nil, 1)
  plate:SetPoint("TOPLEFT", scroll, "TOPLEFT", -4, 4)
  plate:SetPoint("BOTTOMRIGHT", scroll, "BOTTOMRIGHT", 4, -4)
  plate:Hide()
  local edge = lines(scroll, "BORDER", 2)
  for _, t in ipairs(edge) do
    t:ClearAllPoints()
  end
  edge[1]:SetPoint("TOPLEFT", plate, "TOPLEFT") edge[1]:SetPoint("TOPRIGHT", plate, "TOPRIGHT")
  edge[2]:SetPoint("BOTTOMLEFT", plate, "BOTTOMLEFT") edge[2]:SetPoint("BOTTOMRIGHT", plate, "BOTTOMRIGHT")
  edge[3]:SetPoint("TOPLEFT", plate, "TOPLEFT") edge[3]:SetPoint("BOTTOMLEFT", plate, "BOTTOMLEFT")
  edge[4]:SetPoint("TOPRIGHT", plate, "TOPRIGHT") edge[4]:SetPoint("BOTTOMRIGHT", plate, "BOTTOMRIGHT")
  scroll.r2fBox = { plate = plate, edge = edge }
  register(function(on)
    fill(plate, "inset")
    plate:SetShown(on)
    for _, region in ipairs(art) do region:SetAlpha(on and 0 or 1) end
    for _, t in ipairs(edge) do fill(t, "hairline") t:SetShown(on) end
  end)
  return scroll
end

-- Called by MainWindow after every look change; alpha = the background opacity.
function Deco.Apply(frame, alpha)
  local d = frame.r2fDeco
  if not d then return end
  local on = Deco.On()
  d.stone:SetAlpha(alpha)
  d.leather:SetAlpha(alpha)
  setShown({ d.stone, d.leather }, on)
  setShown(d.frame.parts, on)
  d.divider:SetShown(on)
  if frame.r2fRule then frame.r2fRule:SetShown(not on) end
  if frame.r2fBgTex then frame.r2fBgTex:SetShown(not on) end
end
