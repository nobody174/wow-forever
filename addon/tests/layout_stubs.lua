-- Geometry on top of wow_stubs.lua, for addon/tools/layout_preview.py only.
-- Loaded after wow_stubs.lua and before the addon files; the unit tests never load it.
--
-- It keeps every anchor, size, scale and font the addon sets, and resolves each object's rectangle the way the client
-- does (anchors against other objects, two opposite anchors give a size). Rectangles are in UIParent units, y up.
-- Text sizes are estimates (character count x an average glyph width), not real font metrics.

local T = _G.TEST
local methods = T.frameMethods
local Layout = {}
T.layout = Layout

Layout.screenW, Layout.screenH = 1365, 768   -- UIParent units; Layout.setScreen changes them
Layout.objects = {}

local function source()
  for level = 3, 12 do
    local info = debug.getinfo(level, "Sl")
    if not info then break end
    local src = info.source:gsub("\\", "/")
    local rel = src:match("RoadToForever/(.+)$")
    if rel then return rel .. ":" .. info.currentline end
  end
end

local function track(o, parent)
  if o.__seq then return o end
  Layout.objects[#Layout.objects + 1] = o
  o.__seq = #Layout.objects
  o.__src = source()
  if parent and not o.__parent then o.__parent = parent end
  return o
end

-- ---------------------------------------------------------------------------
-- Anchors, sizes, scale
-- ---------------------------------------------------------------------------
local HF = { TOPLEFT = 0, LEFT = 0, BOTTOMLEFT = 0, TOP = 0.5, CENTER = 0.5, BOTTOM = 0.5, TOPRIGHT = 1, RIGHT = 1,
             BOTTOMRIGHT = 1 }
local VF = { TOPLEFT = 1, TOP = 1, TOPRIGHT = 1, LEFT = 0.5, CENTER = 0.5, RIGHT = 0.5, BOTTOMLEFT = 0, BOTTOM = 0,
             BOTTOMRIGHT = 0 }

local function parseAnchor(point, a, b, c, d)
  local rel, relPoint, x, y
  if type(a) == "number" then
    x, y = a, b
  else
    rel = a
    if type(rel) == "string" then rel = _G[rel] end
    if type(b) == "string" then relPoint, x, y = b, c, d else x, y = b, c end
  end
  return { point = point, rel = rel, relPoint = relPoint or point, x = x or 0, y = y or 0 }
end

local function addAnchor(o, an)
  o.__anchors = o.__anchors or {}
  for i, old in ipairs(o.__anchors) do
    if old.point == an.point then o.__anchors[i] = an return end
  end
  table.insert(o.__anchors, an)
end

function methods:SetPoint(...)
  self.__point = { ... }               -- the unit tests' view of the last call
  local point = ...
  if HF[point] then addAnchor(self, parseAnchor(...)) end
end
function methods:ClearAllPoints() self.__point, self.__anchors = nil, nil end
function methods:SetAllPoints(rel)
  if type(rel) == "string" then rel = _G[rel] end
  if type(rel) ~= "table" then rel = nil end
  self.__anchors = nil
  addAnchor(self, { point = "TOPLEFT", rel = rel, relPoint = "TOPLEFT", x = 0, y = 0 })
  addAnchor(self, { point = "BOTTOMRIGHT", rel = rel, relPoint = "BOTTOMRIGHT", x = 0, y = 0 })
end
function methods:GetNumPoints() return self.__anchors and #self.__anchors or 0 end
function methods:GetPoint(i)
  local an = self.__anchors and self.__anchors[i or 1]
  if an then return an.point, an.rel, an.relPoint, an.x, an.y end
  return "CENTER", nil, "CENTER", 0, 0
end

function methods:GetEffectiveScale()
  local s, o = 1, self
  while o do
    s = s * (o.__scale or 1)
    o = o.__parent
  end
  return s
end

function methods:SetFrameStrata(s) self.__strata = s end
function methods:SetFrameLevel(l) self.__level = l end
function methods:GetFrameLevel() return self.__level or 1 end
function methods:SetClipsChildren(v) self.__clips = v and true or false end
function methods:SetScrollChild(child)
  self.__scrollChild = child
  child.__scrollOwner = self
  child.__parent = self
end
function methods:GetScrollChild() return self.__scrollChild end

-- ---------------------------------------------------------------------------
-- Fonts and text
-- ---------------------------------------------------------------------------
local DEFAULT_FACE = "Fonts\\FRIZQT__.TTF"
local GAME_FONTS = {
  GameFontNormal = 12, GameFontNormalLarge = 16, GameFontNormalSmall = 10, GameFontHighlight = 12,
  GameFontHighlightSmall = 10, GameFontDisable = 12, GameFontDisableSmall = 10, GameFontNormalHuge = 20,
  NumberFontNormalHuge = 30, ChatFontNormal = 14,
}
for name, size in pairs(GAME_FONTS) do
  if not _G[name] then CreateFont(name) end
  _G[name].__font = { DEFAULT_FACE, size, "" }
end

function methods:SetFont(face, size, flags) self.__font = { face, size, flags or "" } self.__fontObject = nil return true end
function methods:SetFontObject(obj)
  if type(obj) == "string" then obj = _G[obj] end
  if obj ~= self then self.__fontObject, self.__font = obj, nil end
end
local function fontOf(o)
  local seen = 0
  while o and seen < 8 do
    if o.__font then return o.__font[1], o.__font[2], o.__font[3] end
    o = o.__fontObject
    seen = seen + 1
  end
  return DEFAULT_FACE, 12, ""
end
function methods:GetFont() return fontOf(self) end
function methods:SetJustifyH(j) self.__justify = j end
function methods:SetWordWrap(v) self.__wrap = v and true or false end
function methods:SetMaxLines(n) self.__maxLines = n end

-- Average glyph width as a share of the font size.
local FACE_WIDTH = { { "Condensed", 0.43 }, { "Cinzel", 0.64 }, { "Mono", 0.6 }, { "SpaceGrotesk", 0.54 },
                     { "Alegreya", 0.47 } }
local function glyphWidth(o)
  local face, size = fontOf(o)
  for _, f in ipairs(FACE_WIDTH) do
    if tostring(face):find(f[1], 1, true) then return f[2] * size, size end
  end
  return 0.5 * size, size
end

local function plain(text)
  text = tostring(text or "")
  text = text:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""):gsub("|H.-|h", ""):gsub("|h", "")
  text = text:gsub("|T.-|t", "MM"):gsub("|A.-|a", "MM"):gsub("|n", "\n"):gsub("||", "|")
  return text
end
Layout.plain = plain

local function chars(s)
  local _, n = s:gsub("[^\128-\191]", "")
  return n
end

-- Widest explicit line, unwrapped.
local function textWidth(o)
  local cw = glyphWidth(o)
  local widest = 0
  for line in (plain(o.__text) .. "\n"):gmatch("([^\n]*)\n") do
    widest = math.max(widest, chars(line) * cw)
  end
  return widest
end

-- Number of lines in a box `width` wide (greedy word wrap), and whether a single word is wider than the box.
local function wrapLines(o, width)
  local cw = glyphWidth(o)
  local lines, broken = 0, false
  for para in (plain(o.__text) .. "\n"):gmatch("([^\n]*)\n") do
    lines = lines + 1
    local used = 0
    for word in para:gmatch("%S+") do
      local w = chars(word) * cw
      if w > width + 1 then broken = true end
      if used == 0 then
        used = w
      elseif used + cw + w <= width + 1 then
        used = used + cw + w
      else
        lines = lines + 1
        used = w
      end
    end
  end
  return lines, broken
end

-- The lines as they would be drawn in a box `width` wide.
local function wrapText(o, width)
  local cw = glyphWidth(o)
  local out = {}
  for para in (plain(o.__text) .. "\n"):gmatch("([^\n]*)\n") do
    local line, used = "", 0
    for word in para:gmatch("%S+") do
      local w = chars(word) * cw
      if line == "" then
        line, used = word, w
      elseif used + cw + w <= width + 1 then
        line, used = line .. " " .. word, used + cw + w
      else
        out[#out + 1] = line
        line, used = word, w
      end
    end
    out[#out + 1] = line
  end
  if o.__maxLines and o.__maxLines > 0 then
    while #out > o.__maxLines do table.remove(out) end
  end
  return table.concat(out, "\n")
end

local function lineHeight(o)
  local _, size = glyphWidth(o)
  return size + 2
end

local function canWrap(o) return o.__wrap ~= false and o.__maxLines ~= 1 end

-- ---------------------------------------------------------------------------
-- Solver
-- ---------------------------------------------------------------------------
local function axis(cons, size)
  local first = cons[1]
  for i = 2, #cons do
    local c = cons[i]
    if math.abs(c[1] - first[1]) > 0.001 then
      local s = (c[2] - first[2]) / (c[1] - first[1])
      return first[2] - first[1] * s, s, true
    end
  end
  local s = type(size) == "function" and size() or size
  return first[2] - first[1] * s, s, false
end

-- rect = { l, b, r, t, fixedW, fixedH }, or nil and "noanchor" / "loop".
local function solve(o, memo, stack)
  if o == UIParent then return { l = 0, b = 0, r = Layout.screenW, t = Layout.screenH } end
  local hit = memo[o]
  if hit then return hit.rect, hit.err end
  if stack[o] then return nil, "loop" end
  stack[o] = true
  local anchors = o.__anchors
  if (not anchors or #anchors == 0) and o.__scrollOwner then
    anchors = { { point = "TOPLEFT", rel = o.__scrollOwner, relPoint = "TOPLEFT", x = 0, y = o.__scrollOwner.__vscroll or 0 } }
  end
  local rect, err
  if not anchors or #anchors == 0 then
    err = "noanchor"
  else
    local es = methods.GetEffectiveScale(o)
    local xs, ys = {}, {}
    for _, an in ipairs(anchors) do
      local rel = an.rel or o.__parent or UIParent
      local rr, rerr = solve(rel, memo, stack)
      if not rr then err = rerr break end
      xs[#xs + 1] = { HF[an.point], rr.l + HF[an.relPoint] * (rr.r - rr.l) + an.x * es }
      ys[#ys + 1] = { VF[an.point], rr.b + VF[an.relPoint] * (rr.t - rr.b) + an.y * es }
      -- LEFT / RIGHT / TOP / BOTTOM fix only one axis' edge but still centre the other one, like the client.
    end
    if not err then
      local isText = o.__kind == "FontString"
      local l, w, fixedW = axis(xs, function()
        if o.__w and o.__w > 0 then return o.__w * es end
        if isText then return textWidth(o) * es end
        return 0
      end)
      if not fixedW and o.__w and o.__w > 0 then fixedW = true end
      local b, h, fixedH = axis(ys, function()
        if o.__h and o.__h > 0 then return o.__h * es end
        if isText and (o.__text or "") ~= "" then
          local n = 1
          if canWrap(o) and fixedW then n = wrapLines(o, w / es) else n = select(2, plain(o.__text):gsub("\n", "")) + 1 end
          if o.__maxLines and o.__maxLines > 0 then n = math.min(n, o.__maxLines) end
          return n * lineHeight(o) * es
        end
        return 0
      end)
      if not fixedH and o.__h and o.__h > 0 then fixedH = true end
      rect = { l = l, b = b, r = l + w, t = b + h, fixedW = fixedW, fixedH = fixedH }
    end
  end
  stack[o] = nil
  memo[o] = { rect = rect, err = err }
  return rect, err
end

local function rectOf(o) return solve(o, {}, {}) end

function methods:GetWidth()
  if self.__w and self.__w > 0 then return self.__w end
  local r = self.__anchors and rectOf(self)
  return r and (r.r - r.l) / methods.GetEffectiveScale(self) or 0
end
function methods:GetHeight()
  if self.__h and self.__h > 0 then return self.__h end
  local r = self.__anchors and rectOf(self)
  return r and (r.t - r.b) / methods.GetEffectiveScale(self) or 0
end
function methods:GetSize() return self:GetWidth(), self:GetHeight() end
local function edge(key)
  return function(self)
    local r = rectOf(self)
    return r and r[key] / methods.GetEffectiveScale(self) or nil
  end
end
methods.GetLeft, methods.GetRight, methods.GetTop, methods.GetBottom = edge("l"), edge("r"), edge("t"), edge("b")
function methods:GetStringWidth()
  if self.__kind ~= "FontString" and self.__label then return textWidth(self.__label) end
  return textWidth(self)
end
function methods:GetStringHeight()
  if (self.__text or "") == "" then return 0 end
  local w = self.__w
  if (not w or w <= 0) and self.__anchors then
    local r = rectOf(self)
    if r and r.fixedW then w = (r.r - r.l) / methods.GetEffectiveScale(self) end
  end
  local n = 1
  if w and w > 0 and canWrap(self) then n = wrapLines(self, w) end
  if self.__maxLines and self.__maxLines > 0 then n = math.min(n, self.__maxLines) end
  return n * lineHeight(self)
end

-- ---------------------------------------------------------------------------
-- Creation: parents for regions, template sizes, button labels
-- ---------------------------------------------------------------------------
local createTexture, createFontString = methods.CreateTexture, methods.CreateFontString
function methods:CreateTexture(name, layer, ...)
  local t = track(createTexture(self, name, layer, ...), self)
  t.__layer = layer
  return t
end
function methods:CreateFontString(name, layer, template)
  local fs = track(createFontString(self, name, layer, template), self)
  fs.__layer = layer
  if template then fs.__fontObject = _G[template] end
  return fs
end

local setText = methods.SetText
local function isButton(o) return o.__kind == "Button" or o.__kind == "CheckButton" end
local function label(button)
  if not button.__label then
    local fs = button:CreateFontString(nil, "ARTWORK", "GameFontNormal")
    fs:SetPoint("CENTER", button, "CENTER", 0, 0)
    fs.__wrap, fs.__isLabel = false, true
    button.__label = fs
  end
  return button.__label
end
function methods:SetText(t)
  setText(self, t)
  if isButton(self) and (t or "") ~= "" then label(self).__text = t end
  if isButton(self) and self.__label then self.__label.__text = t end
end
function methods:GetFontString() if isButton(self) then return label(self) end end
function methods:SetNormalFontObject(obj) if isButton(self) then label(self):SetFontObject(obj) end end

local TEMPLATE_SIZE = {
  UIPanelCloseButton = { 32, 32 }, OptionsSliderTemplate = { 144, 17 }, UICheckButtonTemplate = { 32, 32 },
  UIRadioButtonTemplate = { 16, 16 },
}
local createFrame = CreateFrame
function CreateFrame(kind, name, parent, template)
  local f = track(createFrame(kind, name, parent, template), parent)
  local known = template and T.templates[template]
  if known and TEMPLATE_SIZE[template] then f.__w, f.__h = TEMPLATE_SIZE[template][1], TEMPLATE_SIZE[template][2] end
  if known and template == "UIPanelScrollFrameTemplate" then
    -- The scroll bar sits outside the scroll frame's right edge.
    local bar = track(createFrame("Frame", nil, f), f)
    bar:SetPoint("TOPLEFT", f, "TOPRIGHT", 6, 0)
    bar:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", 22, 0)
    bar.__scrollbar = f
  end
  if f.CloseButton then
    track(f.CloseButton, f)
    f.CloseButton:SetSize(32, 32)
    f.CloseButton:SetPoint("TOPRIGHT", f, "TOPRIGHT", 4, 4)
  end
  if f.EditBox then
    track(f.EditBox, f)
    f.EditBox:SetAllPoints(f)
  end
  return f
end

-- ---------------------------------------------------------------------------
-- Screen and snapshot
-- ---------------------------------------------------------------------------
function Layout.setScreen(pxW, pxH, uiScale)
  Layout.screenH = 768 / uiScale
  Layout.screenW = Layout.screenH * pxW / pxH
  UIParent.__w, UIParent.__h = Layout.screenW, Layout.screenH
  Minimap:ClearAllPoints()
  Minimap:SetPoint("TOPRIGHT", UIParent, "TOPRIGHT", -20, -20)
  Minimap.__cx, Minimap.__cy = Layout.screenW - 90, Layout.screenH - 90
end

local function within(o, root)
  while o do
    if o == root then return true end
    o = o.__parent
  end
  return false
end

-- Every visible object of `root`'s subtree (root included), as plain tables.
function Layout.snapshot(root)
  local memo, out, ids = {}, {}, {}
  for _, o in ipairs(Layout.objects) do
    if within(o, root) and methods.IsVisible(o) then
      local hidden = false
      local p = o
      while p do
        if p.__alpha == 0 then hidden = true end
        p = p.__parent
      end
      -- A scroll bar the template hides because the page fits.
      local sf = o.__scrollbar
      if sf and sf.scrollBarHideable then
        local c = sf.__scrollChild
        if not c or (sf.r2fContentHeight or c.__h or 0) <= (sf.__h or 0) then hidden = true end
      end
      if not hidden then
        local rect, err = solve(o, memo, {})
        local node = { seq = o.__seq, kind = o.__kind, name = o.__name, src = o.__src, err = err,
                       strata = o.__strata, level = o.__level, layer = o.__layer }
        if rect then node.l, node.b, node.r, node.t = rect.l, rect.b, rect.r, rect.t end
        node.parent = o.__parent and o.__parent.__seq or nil
        node.clips = o.__clips or nil
        node.scrollFrame = o.__scrollChild and true or nil
        node.scrollChild = o.__scrollOwner and o.__scrollOwner.__scrollChild == o or nil
        node.scrollbar = sf and true or nil
        node.isLabel = o.__isLabel
        if o.__isLabel then node.src = o.__parent.__src end   -- report the button, not who first asked for its text
        if o.__kind == "Texture" then
          node.drawn = (o.__tex ~= nil or o.__ctex ~= nil) and not (o.__ctex and o.__ctex[4] == 0)
          node.tex = o.__tex and tostring(o.__tex) or nil
          if o.__ctex then node.color = { o.__ctex[1], o.__ctex[2], o.__ctex[3], o.__ctex[4] or 1 } end
          if o.__texcoord then node.texcoord = { unpack(o.__texcoord) } end
          if o.__vertex then node.vertex = { unpack(o.__vertex) } end
          node.alpha, node.desat = o.__alpha, o.__desat or nil
        end
        if o.__kind == "FontString" and (o.__text or "") ~= "" then
          local es = methods.GetEffectiveScale(o)
          local _, size = fontOf(o)
          node.text = plain(o.__text)
          node.fontSize = size * es
          node.textColor = o.__color
          node.justify = o.__justify
          if rect then
            local w, h = (rect.r - rect.l) / es, (rect.t - rect.b) / es
            node.textW = textWidth(o) * es
            if rect.fixedW and canWrap(o) then node.wrapped = wrapText(o, w) end
            if rect.fixedW and not canWrap(o) then
              if textWidth(o) > w + 1 then node.truncated = "too wide for one line" end
            elseif rect.fixedW then
              local n, broken = wrapLines(o, w)
              if broken then node.truncated = "a word is wider than the box"
              elseif o.__maxLines and o.__maxLines > 0 and n > o.__maxLines then
                node.truncated = n .. " lines, " .. o.__maxLines .. " allowed"
              elseif rect.fixedH and n > 1 and n * lineHeight(o) > h + 2 then
                node.truncated = n .. " lines do not fit the height"
              end
            end
            if o.__isLabel then
              local button = o.__parent
              local br = button and solve(button, memo, {})
              if br and br.r > br.l and node.textW > br.r - br.l - 4 * es then node.truncated = "wider than its button" end
            end
          end
        end
        out[#out + 1] = node
        ids[node.seq] = true
      end
    end
  end
  return out
end

return Layout
