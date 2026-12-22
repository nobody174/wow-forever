-- Road to Forever: UI looks.
--
-- A look ("skin") is textures, fonts and colours; it never changes positions, sizes or which widgets exist.
-- Two exist: "codex" (default: stone, leather and bronze, our own textures in media/codex) and "classic" (the game's
-- own art). The saved choice is settings.theme (validated in Library.lua). Every colour of our windows is a token or a
-- role in this file. Nothing is written into Blizzard frames.

local _, R2F = ...

local Theme = {}
R2F.Theme = Theme

Theme.DEFAULT = "codex"
Theme.REVISION = 2      -- settings.themeRev: a save without it gets the Codex look once (Library.lua)

local function hex(v)
  return { math.floor(v / 65536) / 255, math.floor(v / 256) % 256 / 255, v % 256 / 255 }
end

-- The Codex palette (the site's theme.css).
local P = {
  abyss = hex(0x07080B), stone900 = hex(0x0F0E0D), stone800 = hex(0x181614), stone700 = hex(0x23201C),
  stone600 = hex(0x302B25), leather800 = hex(0x2A1A12), leather600 = hex(0x4A2C1C), bronze700 = hex(0x5C4527),
  bronze500 = hex(0x8C6A3C), gold400 = hex(0xC9A45C), gold300 = hex(0xE8C77A), goldQuest = hex(0xFFD100),
  slotEdge = hex(0x524A3F), vellum = hex(0xE9DFC7), vellumDim = hex(0xA89C83), inkFaint = hex(0x8A806D),
  rubric = hex(0xB5653B), arcane = hex(0x7FB2FF), fel = hex(0x7CDB5A), warn = hex(0xE8A33D), blood = hex(0xC2413A),
}
Theme.PALETTE = P

local MEDIA = "Interface\\AddOns\\RoadToForever\\media\\fonts\\"

-- bg/side/rule/accent/text: {r, g, b}. bgAlpha scales the window opacity slider. rim colours the thin frame line used
-- when a skin has neither the game's dialog border nor its own frame art. on/off/swRim colour the pill switch and the
-- quest log tick box (always Classic's: it sits on a game window).
Theme.LIST = {
  {
    key = "codex", name = "Codex", skin = "codex",
    font = { title = MEDIA .. "Cinzel-SemiBold.ttf", heading = MEDIA .. "MarcellusSC-Regular.ttf",
             body = MEDIA .. "AlegreyaSans-Regular.ttf", bold = MEDIA .. "AlegreyaSans-Bold.ttf" },
    on = P.fel, off = P.stone900, swRim = P.bronze500,
    bg = P.stone800, bgAlpha = 1,
    side = P.stone900, sideAlpha = 0.55,
    rule = P.bronze500, ruleAlpha = 0.8,
    accent = P.gold300, selAlpha = 0.18,
    text = P.vellum, rim = P.bronze500,
  },
  {
    key = "classic", name = "Classic",
    on = { 0.13, 0.52, 0.21 }, off = { 0.04, 0.04, 0.05 }, swRim = { 0.45, 0.45, 0.48 },
    bg = { 0.07, 0.07, 0.09 }, bgAlpha = 1,
    side = { 0, 0, 0 }, sideAlpha = 0.45,
    rule = { 1, 0.82, 0 }, ruleAlpha = 0.35,
    accent = { 1, 0.82, 0 }, selAlpha = 0.16,
    text = { 1, 1, 1 }, rim = { 1, 1, 1 },
  },
}

local byKey = {}
for _, t in ipairs(Theme.LIST) do byKey[t.key] = t end

function Theme.IsValid(key)
  return type(key) == "string" and byKey[key] ~= nil
end

-- The look a saved value stands for: itself when it exists, else (a removed or unknown one) the default.
function Theme.SavedKey(key)
  if Theme.IsValid(key) then return key end
  return Theme.DEFAULT
end

function Theme.Get(key)
  if key == nil then
    local db = R2F.Library and R2F.Library.db
    key = db and db.settings and db.settings.theme
  end
  return byKey[key] or byKey[Theme.DEFAULT]
end

-- Panel alpha for the window opacity slider value a (0.3..1).
function Theme.PanelAlpha(t, a)
  return a * t.bgAlpha
end

-- ---------------------------------------------------------------------------
-- Colour roles: every text colour and tint of our windows is a role, not a literal. Classic's roles are exactly the
-- values the code used to hardcode (and Blizzard's own font colours). Text, textures and backdrops painted through
-- Paint* are repainted on a look change.
-- ---------------------------------------------------------------------------
local function a(c, alpha) return { c[1], c[2], c[3], alpha or 1 } end

local CLASSIC_ROLES = {
  title = { 1, 0.82, 0 }, heading = { 1, 0.82, 0 }, body = { 1, 1, 1 }, dim = { 0.5, 0.5, 0.5 },
  disabled = { 0.5, 0.5, 0.5 }, note = { 0.7, 0.7, 0.7 }, tagline = { 0.75, 0.75, 0.75 }, sub = { 0.6, 0.6, 0.6 },
  group = { 0.6, 0.6, 0.65 }, tab = { 1, 1, 1 }, tabOn = { 1, 0.82, 0 }, buttonText = { 1, 0.82, 0 },
  buttonPlain = { 1, 0.82, 0 }, buttonHover = { 1, 1, 1 }, buttonDanger = { 1, 0.82, 0 }, glow = { 1, 0.82, 0, 0.35 },
  accentTex = { 1, 0.82, 0, 1 }, thumb = { 1, 1, 1, 1 }, highlight = { 1, 1, 1, 1 },
  tick = { 0.75, 0.75, 0.78, 0.8 }, menu = { 0, 0, 0, 0.9 }, edit = { 0, 0, 0, 0.8 },
  -- Tints of art: untouched, held down, greyed out, and the game's red button greyed to a second rank.
  art = { 1, 1, 1, 1 }, pressed = { 0.78, 0.78, 0.78, 1 }, off = { 0.6, 0.6, 0.6, 0.7 },
  stockGrey = { 0.72, 0.72, 0.76, 1 },
  warn = { 1, 0.6, 0.2 },
  -- Good and bad news in text (affordable or not, room left or full).
  good = { 0.1, 1, 0.1 }, bad = { 1, 0.1, 0.1 },
  -- The HUD slot: missing now, running out, ready (a proc), nothing to say, and the plate behind HUD text.
  hudMissing = { 0.9, 0.1, 0.1 }, hudWarn = { 0.95, 0.75, 0.1 }, hudReady = { 1, 0.82, 0 }, hudIdle = { 0.4, 0.4, 0.4 },
  hudPlate = { 0, 0, 0, 0.45 },
  -- Talent cells: the slot's tint per state and the rank number on its plaque.
  slotFull = { 1, 0.82, 0 }, slotPart = { 0.1, 1, 0.1 }, slotOpen = { 0.85, 0.85, 0.85 }, slotLocked = { 0.4, 0.4, 0.4 },
  rankFull = { 1, 0.82, 0 }, rankPart = { 0.1, 1, 0.1 }, scrim = { 0, 0, 0 },
  band = { 0.55, 0.1, 0.1, 0.9 }, focus = { 1, 0.82, 0, 1 }, hairline = { 0.45, 0.45, 0.48, 1 }, inset = { 0, 0, 0, 0.25 },
}
Theme.CLASSIC_ROLES = CLASSIC_ROLES

local CODEX_ROLES = {
  title = P.goldQuest, heading = P.gold300, body = P.vellum, dim = P.vellumDim, disabled = P.inkFaint,
  note = P.vellumDim, tagline = P.vellumDim, sub = P.vellumDim, group = P.rubric, tab = P.vellumDim,
  tabOn = P.gold300, buttonText = P.gold300, buttonPlain = P.gold300, buttonHover = P.gold300,
  buttonDanger = P.vellum, glow = a(P.gold300, 0.35),
  accentTex = a(P.gold400), thumb = { 1, 1, 1, 1 }, highlight = a(P.gold300), tick = a(P.bronze700, 0.8),
  menu = a(P.stone900, 0.95), edit = a(P.stone900, 0.9),
  band = a(P.blood, 0.9), warn = P.warn, good = P.fel, bad = P.blood,
  hudMissing = P.blood, hudWarn = P.warn, hudReady = P.gold300, hudIdle = P.slotEdge, hudPlate = a(P.abyss, 0.6),
  slotFull = P.gold300, slotPart = P.gold400, slotOpen = a(P.gold400, 0.55), slotLocked = P.slotEdge,
  rankFull = P.fel, rankPart = P.gold300, scrim = P.abyss,
  art = { 1, 1, 1, 1 }, pressed = { 0.78, 0.78, 0.78, 1 }, off = { 0.6, 0.6, 0.6, 0.7 },
  stockGrey = { 0.72, 0.72, 0.76, 1 },
  focus = a(P.arcane), hairline = a(P.bronze700), inset = a(P.abyss, 0.45),
}
local ROLES = { classic = CLASSIC_ROLES, codex = CODEX_ROLES }

-- The colour {r, g, b[, a]} of a role in look t.
function Theme.Role(t, role)
  return ROLES[t.key][role]
end

local function roleColor(role)
  return Theme.Role(Theme.Get(), role)
end

local weak = { __mode = "k" }
local painted = { text = setmetatable({}, weak), tex = setmetatable({}, weak), vertex = setmetatable({}, weak),
                  backdrop = setmetatable({}, weak) }

local function applyText(fs, role)
  local c = roleColor(role)
  if fs.SetTextColor then fs:SetTextColor(c[1], c[2], c[3]) end
end
local function applyTex(t, role)
  local c = roleColor(role)
  if t.SetColorTexture then t:SetColorTexture(c[1], c[2], c[3], c[4] or 1) end
end
local function applyVertex(t, role)
  local c = roleColor(role)
  if t.SetVertexColor then t:SetVertexColor(c[1], c[2], c[3], c[4] or 1) end
end
local function applyBackdrop(f, role)
  local c = roleColor(role)
  if f.SetBackdropColor then f:SetBackdropColor(c[1], c[2], c[3], c[4] or 1) end
end

function Theme.PaintText(fs, role) painted.text[fs] = role applyText(fs, role) end
function Theme.PaintTex(t, role) painted.tex[t] = role applyTex(t, role) end
function Theme.PaintVertex(t, role) painted.vertex[t] = role applyVertex(t, role) end
function Theme.PaintBackdrop(f, role) painted.backdrop[f] = role applyBackdrop(f, role) end

-- Our own font objects (copies of the game's, never the game's own). Classic keeps the game's face, size and shadow;
-- Codex swaps in the bundled faces (media/fonts) at its own sizes, 12 being the smallest. Player names and other free
-- text from the game keep the game's fonts.
-- name -> { game font to copy, colour role, Codex face, Codex size }
Theme.FONTS = {
  R2FTitle = { "GameFontNormalLarge", "title", "title", 17 },
  R2FHeading = { "GameFontNormal", "heading", "heading", 13 },
  R2FHeadingLarge = { "GameFontNormalLarge", "heading", "heading", 14 },
  R2FHeadingSmall = { "GameFontNormalSmall", "heading", "heading", 12 },
  R2FBody = { "GameFontHighlight", "body", "body", 13 },
  R2FBodySmall = { "GameFontHighlightSmall", "body", "body", 12 },
  R2FDim = { "GameFontDisable", "dim", "body", 12 },
  R2FDimSmall = { "GameFontDisableSmall", "dim", "body", 12 },
  R2FButton = { "GameFontNormal", "buttonText", "bold", 12 },
  R2FButtonPlain = { "GameFontNormal", "buttonPlain", "bold", 12 },
  R2FButtonHover = { "GameFontHighlight", "buttonHover", "bold", 12 },
  R2FButtonDanger = { "GameFontNormal", "buttonDanger", "bold", 12 },
  R2FButtonOff = { "GameFontDisable", "disabled", "bold", 12 },
  R2FTab = { "GameFontHighlight", "tab", "bold", 12 },
  R2FTabOn = { "GameFontNormal", "tabOn", "bold", 12 },
  R2FNumber = { "NumberFontNormalHuge", "heading" },
  -- Numbers on the PvP tab: the body face, whose digits cannot be mistaken for letters (the heading face's 0 and 1 can).
  R2FStat = { "GameFontNormalLarge", "heading", "bold", 15 },
  R2FStatBig = { "GameFontNormalHuge", "heading", "bold", 24 },
  R2FRank = { "GameFontNormalHuge", "title", "title", 30 },
  -- On-screen HUD text (reminders, banner, flight timer, arrow): always outlined, so it reads over the world.
  R2FHudCount = { "NumberFontNormal", "body", "bold", 14, "OUTLINE" },
  R2FHudBanner = { "GameFontNormalHuge", "title", "title", 30, "OUTLINE" },
  R2FHudTimer = { "GameFontNormalLarge", "heading", "title", 18, "OUTLINE" },
  R2FHudDist = { "GameFontHighlight", "heading", "bold", 12, "OUTLINE" },
  R2FHudPlace = { "GameFontNormalSmall", "body", "body", 12, "OUTLINE" },
}
local fontObjects = {}
local function buildFonts()
  if not _G.CreateFont then return end
  for name, spec in pairs(Theme.FONTS) do
    local parent = _G[spec[1]]
    if parent and not fontObjects[name] then
      local f = _G.CreateFont(name)
      if f.SetFontObject then f:SetFontObject(parent) end
      fontObjects[name] = f
    end
  end
end
buildFonts()
function Theme.FontObject(name) return fontObjects[name] end

-- A look with fonts swaps the face and size of our own font objects (never the game's). A refused file, or a look without
-- fonts, puts the game's font back.
local function setFace(f, parent, face, size, flagsOverride)
  local ok = false
  if face and parent and parent.GetFont and f.SetFont then
    local fok, file, gameSize, flags = pcall(parent.GetFont, parent)
    if fok and file and gameSize then
      local sok, res = pcall(f.SetFont, f, face, size or gameSize, flagsOverride or flags)
      ok = sok and res ~= false
    end
  end
  if not ok and parent then
    -- Inheriting again is not enough in the game: a face set with SetFont stays, so the game font's own is set back too.
    if f.SetFontObject then f:SetFontObject(parent) end
    if parent.GetFont and f.SetFont then
      local fok, file, own, flags = pcall(parent.GetFont, parent)
      if fok and file and own then pcall(f.SetFont, f, file, own, flags) end
    end
  end
  return ok
end

local function paintFonts()
  local t = Theme.Get()
  for name, spec in pairs(Theme.FONTS) do
    local f = fontObjects[name]
    if f then
      setFace(f, _G[spec[1]], t.font and spec[3] and t.font[spec[3]], spec[4], spec[5])
      if f.SetTextColor then
        local c = roleColor(spec[2])
        f:SetTextColor(c[1], c[2], c[3])
      end
    end
  end
end

function Theme.Repaint()
  paintFonts()
  for fs, role in pairs(painted.text) do applyText(fs, role) end
  for t, role in pairs(painted.tex) do applyTex(t, role) end
  for t, role in pairs(painted.vertex) do applyVertex(t, role) end
  for f, role in pairs(painted.backdrop) do applyBackdrop(f, role) end
end

local listeners = {}
function Theme.OnChange(fn) listeners[#listeners + 1] = fn end

function Theme.Set(key)
  if not Theme.IsValid(key) then return false end
  local db = R2F.Library and R2F.Library.db
  if not (db and db.settings) then return false end
  db.settings.theme = key
  Theme.Repaint()
  for _, fn in ipairs(listeners) do fn(byKey[key]) end
  return true
end

-- A saved theme applies at login: the fonts take its colours before any window is built.
function Theme.Init() paintFonts() end
