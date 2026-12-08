-- UI/TalentPanel.lua: the Talents tab of the main window, a sandbox talent calculator.
--
-- Click talents freely on any class's three trees without spending anything (the trees come from
-- TalentData.lua, the rules from TalentCalc.lua, the same as the site's calculator). It does NOT mirror the
-- character's real talents. Save a build as a loadout, share it with teammates who run the addon, or, for
-- your own class and only after a trainer reset, learn it with Talents.lua's learning engine ("Learn this
-- build"). This file only shows state: "Learning X / N" on the button, the rest of the tab locked meanwhile
-- (Stop appears), the stop / done message in the status line.
-- The engine runs on events, not on this tab: closing the window doesn't stop a run.
--
-- Layout (the page is UI.CONTENT):
--   [class circles x 9]  Warrior (your class)                        [Talented perk]
--   Talent link [ talents.html#warrior/...              ] [Load] [Copy link]
--   hint line, or the status line in its place (yellow caution / red stop message)
--   Arms  12           Fury  0            Protection  0
--   [4 x 7 tree]       [4 x 7 tree]       [4 x 7 tree]
--   12 / 0 / 0 · 12 spent, 39 left · level 21                 [<] point 12 of 12 [>]
--   next point / what learning would do, or why Learn is greyed
--   [Loadouts] [Recommended] [Share]      [Reset]            [Stop] [Learn this build]
--
-- Look: the tree with the most points leads: relic frame, spec hue rim, painting at full brightness (Codex draws the
-- site's spec paintings and our slot frame; Classic the game's paintings and node art). TalentFrame-RankBorder for the
-- rank badge, ButtonHilight-Square on hover.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI

local TalentPanel = {}
R2F.TalentPanel = TalentPanel

local Talents = R2F.Talents
local Calc = R2F.TalentCalc

local TREES, COLS, ROWS = 3, 4, 7    -- Three trees, each a 4 x 7 grid
local CELL, STEP_X, STEP_Y = 34, 42, 42   -- room between the rows for the prerequisite arrowheads
local TREE_W, TREE_TOP, TREE_LEFT = 204, -78, 22

local CLASS_CIRCLES = "Interface\\TargetingFrame\\UI-Classes-Circles"
local PICK_SIZE, PICK_STEP = 26, 31

-- The game's own talent art (atlases), when this client has it: node frames, arrows, a painting behind each tree.
-- Without it every piece falls back to the plain look (ring, flat bars).
local function atlasOK(name)
  local ok, info = pcall(function() return C_Texture and C_Texture.GetAtlasInfo and C_Texture.GetAtlasInfo(name) end)
  return ok and info ~= nil
end
local function setAtlas(tex, name, w, h)
  if not atlasOK(name) then return false end
  local ok = pcall(tex.SetAtlas, tex, name, false)
  if ok and w then tex:SetSize(w, h) end
  return ok
end
local gameNodes            -- decided when the board is built
-- The painting behind each tree, by class and tree number (the game's Interface\TalentFrame\<name>-TopLeft ... pieces).
local ART = {
  WARRIOR = { "WarriorArms", "WarriorFury", "WarriorProtection" },
  PALADIN = { "PaladinHoly", "PaladinProtection", "PaladinCombat" },
  HUNTER = { "HunterBeastMastery", "HunterMarksmanship", "HunterSurvival" },
  ROGUE = { "RogueAssassination", "RogueCombat", "RogueSubtlety" },
  PRIEST = { "PriestDiscipline", "PriestHoly", "PriestShadow" },
  SHAMAN = { "ShamanElementalCombat", "ShamanEnhancement", "ShamanRestoration" },
  MAGE = { "MageArcane", "MageFire", "MageFrost" },
  WARLOCK = { "WarlockCurses", "WarlockSummoning", "WarlockDestruction" },
  DRUID = { "DruidBalance", "DruidFeralCombat", "DruidRestoration" },
}
local ART_PIECES = { { "TopLeft", 0.8, 0.667, "TOPLEFT" }, { "TopRight", 0.2, 0.667, "TOPRIGHT" },
                     { "BottomLeft", 0.8, 0.333, "BOTTOMLEFT" }, { "BottomRight", 0.2, 0.333, "BOTTOMRIGHT" } }
local chainLight           -- defined with the arrows below; the cells' hover calls it

local page
local ui = {}
local cells = {}           -- cells[tree][row][col]
local heads = {}           -- heads[tree] = { name, counts, note }
local art = {}             -- art[tree] = { game pieces..., shade, spec, rim }
local frames = {}          -- frames[tree] = { panel, relic }
local picks = {}           -- picks[i] = class circle button
local links = {}           -- prerequisite arrows: { bar, head } pairs, reused on every draw
local linkFrame            -- above the cells, so the arrows are not hidden by their rings
local readTries = 0   -- retries of a talent read that failed (names not loaded yet)
local retryPending = false
local READ_TRIES = 8   -- one a second
-- The sandbox: the class on the board, its calc (ranks per talent), and the share link of that build.
local state = { class = nil, calc = nil, text = nil, full = nil, shown = nil }

local function cdb() return R2F.Library.cdb end

local function ownClass()
  return Talents.ClassId()
end

-- Theme roles per talent state: the slot's tint and the rank number.
local LOOK = {
  full    = { slot = "slotFull", badge = "rankFull" },                    -- all ranks taken
  partial = { slot = "slotPart", badge = "rankPart" },                    -- some ranks taken
  open    = { slot = "slotOpen" },                                        -- can take a point now
  locked  = { slot = "slotLocked", desat = true, dim = true },            -- tier points or prerequisite missing
}

local function roleColor(name) return R2F.Theme.Role(R2F.Theme.Get(), name) end

-- ---------------------------------------------------------------------------
-- The board
-- ---------------------------------------------------------------------------

local function className(id)
  return Talents.ClassName(id)
end

-- The sandbox entry (what a cell shows) for talent k of tree t.
local function entryFor(t, k)
  local x = Calc.Trees(state.class)[t].talents[k]
  local rank = Calc.Rank(state.calc, t, k)
  local st
  if rank >= x.m then st = "full"
  elseif rank > 0 then st = "partial"
  elseif Calc.CanAdd(state.calc, t, k) then st = "open"
  else st = "locked" end
  return { tab = t, pos = k, name = x.n, icon = x.i, rank = rank, maxRank = x.m, tier = x.r + 1, column = x.c + 1,
           state = st, talent = x }
end

-- Hover: the talent's name, rank, what it needs and what it does (our own text from TalentData: it works
-- for every class, whether or not you know the spell).
local function cellTooltip(b)
  local e = b.entry
  if not e then return end
  local x = e.talent
  local tree = Calc.Trees(state.class)[e.tab]
  GameTooltip:SetOwner(b, "ANCHOR_RIGHT")
  GameTooltip:AddLine(e.name, 1, 1, 1)
  GameTooltip:AddLine(L.TALENT_TIP_RANK:format(e.rank, e.maxRank), 1, 0.82, 0)
  if x.p > 0 and not Calc.TierMet(state.calc, e.tab, e.pos) then
    GameTooltip:AddLine(L.TALENT_TIP_NEEDS_POINTS:format(x.p, tree.name), 1, 0.15, 0.15, true)
  end
  for _, q in ipairs(x.q) do
    if Calc.Rank(state.calc, e.tab, q[1]) < q[2] then
      local need = tree.talents[q[1]]
      GameTooltip:AddLine(L.TALENT_TIP_NEEDS_TALENT:format(q[2], need.n), 1, 0.15, 0.15, true)
    end
  end
  local text = x.d[e.rank > 0 and e.rank or 1]
  if text and text ~= "" then GameTooltip:AddLine(text, 1, 0.82, 0, true) end
  if e.rank > 0 and e.rank < e.maxRank and x.d[e.rank + 1] then
    GameTooltip:AddLine(L.TALENT_TIP_NEXT, 1, 1, 1)
    GameTooltip:AddLine(x.d[e.rank + 1], 0.1, 1, 0.1, true)
  end
  if state.full then
    local first, last
    for i, p in ipairs(Calc.Order(state.full)) do
      if p[1] == e.tab and p[2] == e.pos then first = first or i; last = i end
    end
    if first then
      local perk = R2F.Library.db.settings.talented == true
      local lv = Talents.LevelFor
      GameTooltip:AddLine(first == last and L.TALENT_TIP_ORDER_ONE:format(first, lv(first, perk))
        or L.TALENT_TIP_ORDER:format(first, last, lv(first, perk), lv(last, perk)), 0.6, 0.85, 1, true)
    end
  end
  GameTooltip:AddLine(L.TALENT_EDIT_HOW, 0.6, 0.85, 1)
  GameTooltip:Show()
end

local function buildCell(parent, x, y)
  local b = CreateFrame("Button", nil, parent)
  b.px, b.py = x, y   -- top-left corner on the page, for the prerequisite arrows
  b:SetSize(CELL, CELL)
  b:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y)
  -- The talent frame draws a big ring behind a smaller icon; same ratio here
  -- (64 px ring behind a 37 px button there).
  b.slot = b:CreateTexture(nil, "BACKGROUND")
  b.slot:SetTexture("Interface\\Buttons\\UI-EmptySlot-White")
  b.slot:SetSize(CELL * 1.73, CELL * 1.73)
  b.slot:SetPoint("CENTER", 0, 0)
  b.icon = b:CreateTexture(nil, "BORDER")
  b.icon:SetAllPoints()
  if gameNodes then
    -- The game's node: a soft shadow, the icon inside a rounded frame whose colour is the state, a glow for the next point.
    b.slot:SetTexture(nil)
    setAtlas(b.slot, "talents-node-square-shadow", CELL * 1.9, CELL * 1.9)
    b.slot:SetAlpha(0.9)
    b.icon:ClearAllPoints()
    b.icon:SetPoint("TOPLEFT", 3, -3)
    b.icon:SetPoint("BOTTOMRIGHT", -3, 3)
    b.icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
    b.frame = b:CreateTexture(nil, "OVERLAY", nil, 1)
    setAtlas(b.frame, "talents-node-square-gray", CELL, CELL)
    b.frame:SetPoint("CENTER")
    b.link = b:CreateTexture(nil, "OVERLAY", nil, 2)
    setAtlas(b.link, "talents-node-square-yellow", CELL, CELL)
    b.link:SetPoint("CENTER")
    b.link:SetBlendMode("ADD")
    b.link:SetAlpha(0.6)
    b.link:Hide()
    b.nextGlow = b:CreateTexture(nil, "OVERLAY", nil, 0)
    setAtlas(b.nextGlow, "talents-node-square-greenglow", CELL * 2.1, CELL * 2.1)
    b.nextGlow:SetPoint("CENTER")
    b.nextGlow:SetBlendMode("ADD")
    b.nextGlow:Hide()
    local okp, ag = pcall(function() return b.nextGlow:CreateAnimationGroup() end)
    if okp and ag then
      ag:SetLooping("BOUNCE")
      local a = ag:CreateAnimation("Alpha")
      a:SetFromAlpha(1)
      a:SetToAlpha(0.3)
      a:SetDuration(0.7)
      b.nextPulse = ag
    end
  end
  -- Codex: our bronze slot frame, tinted by state, in place of the game's node art.
  b.codex = b:CreateTexture(nil, "OVERLAY", nil, 1)
  b.codex:SetTexture("Interface\\AddOns\\RoadToForever\\media\\codex\\codex_slot")
  b.codex:SetSize(CELL + 4, CELL + 4)
  b.codex:SetPoint("CENTER")
  b.codex:Hide()
  b.badge = b:CreateTexture(nil, "OVERLAY")
  b.badge:SetTexture("Interface\\TalentFrame\\TalentFrame-RankBorder")
  b.badge:SetSize(22, 22)
  b.badge:SetPoint("CENTER", b, "BOTTOMRIGHT", 0, 0)
  b.rank = b:CreateFontString(nil, "OVERLAY", "R2FBodySmall")
  b.rank:SetPoint("CENTER", b.badge, "CENTER", 0, 0)
  b:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
  b:SetScript("OnEnter", function(self) cellTooltip(self) if chainLight then chainLight(self, true) end end)
  b:SetScript("OnLeave", function(self) GameTooltip:Hide() if chainLight then chainLight(self, false) end end)
  b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
  b:SetScript("OnClick", function(self, button) TalentPanel.CellClick(self, button) end)
  return b
end

local function setBadge(b, text, color)
  b.rank:SetText(text or "")
  b.badge:SetShown(text ~= nil)
  b.rank:SetShown(text ~= nil)
  if text then
    local c = roleColor(color)
    b.rank:SetTextColor(c[1], c[2], c[3])
  end
end

local function paintCell(b, e)
  b.entry = e
  b.icon:SetTexture("Interface\\Icons\\" .. (e.icon or "INV_Misc_QuestionMark"))
  local look = LOOK[e.state] or LOOK.locked
  local codex, c = R2F.Deco.On(), roleColor(look.slot)
  b.codex:SetShown(codex)
  b.codex:SetVertexColor(c[1], c[2], c[3], c[4] or 1)
  b.slot:SetShown(not codex)
  if b.frame then
    local kind = (e.state == "full" or e.state == "partial") and "yellow" or (e.state == "open" and "green" or "locked")
    setAtlas(b.frame, "talents-node-square-" .. kind, CELL, CELL)
    b.frame:SetShown(not codex)
  else
    b.slot:SetVertexColor(c[1], c[2], c[3])
  end
  if b.nextGlow then
    if b.nextPulse then b.nextPulse:Stop() end
    b.nextGlow:Hide()
  end
  b.icon:SetDesaturated(look.desat or false)
  if look.dim then b.icon:SetVertexColor(0.55, 0.55, 0.55) else b.icon:SetVertexColor(1, 1, 1) end
  if e.rank > 0 then setBadge(b, tostring(e.rank), look.badge) else setBadge(b, nil) end
  b:Show()
end

local function buildTrees(f)
  gameNodes = atlasOK("talents-node-square-yellow")
  linkFrame = CreateFrame("Frame", nil, f)
  linkFrame:SetAllPoints(f)
  linkFrame:SetFrameLevel(f:GetFrameLevel() + 10)
  linkFrame:EnableMouse(false)
  for t = 1, TREES do
    local x0 = TREE_LEFT + (t - 1) * TREE_W
    -- Frame around the heading and the grid (Codex only); it ends above the lines under the trees.
    -- Both tiers are built; the leading tree shows the relic one (one per screen).
    local ph = 28 + (ROWS - 1) * STEP_Y + CELL + 6
    frames[t] = { panel = R2F.Deco.Panel(f, "panel", x0 + 2, TREE_TOP + 6, TREE_W - 4, ph),
                  relic = R2F.Deco.Panel(f, "relic", x0 + 2, TREE_TOP + 6, TREE_W - 4, ph) }
    frames[t].relic.show(false)
    local name = f:CreateFontString(nil, "ARTWORK", "R2FHeading")
    name:SetPoint("TOPLEFT", f, "TOPLEFT", x0 + 14, TREE_TOP)
    name:SetJustifyH("LEFT")
    local counts = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
    counts:SetPoint("LEFT", name, "RIGHT", 6, 0)
    local note = f:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
    note:SetPoint("TOPRIGHT", f, "TOPLEFT", x0 + TREE_W - 18, TREE_TOP - 2)
    note:SetJustifyH("RIGHT")
    heads[t] = { name = name, counts = counts, note = note }
    -- The painting behind the tree (the game's four pieces), with a dark wash so the talents read over it.
    art[t] = {}
    local aw, ah = TREE_W - 12, (ROWS - 1) * STEP_Y + CELL + 12
    for _, pc in ipairs(ART_PIECES) do
      local tex = f:CreateTexture(nil, "BACKGROUND", nil, 1)
      tex:SetSize(aw * pc[2], ah * pc[3])
      local px = x0 + 6 + (pc[4]:find("RIGHT") and aw or 0)
      local py = TREE_TOP - 16 - (pc[4]:find("BOTTOM") and ah or 0)
      tex:SetPoint(pc[4], f, "TOPLEFT", px, py)
      tex:SetAlpha(0.55)
      tex:Hide()
      art[t][#art[t] + 1] = tex
    end
    local shade = f:CreateTexture(nil, "BACKGROUND", nil, 2)
    shade:SetColorTexture(0, 0, 0, 0.35)
    shade:SetPoint("TOPLEFT", f, "TOPLEFT", x0 + 6, TREE_TOP - 16)
    shade:SetSize(aw, ah)
    shade:Hide()
    art[t].shade = shade
    -- Codex: the spec's painting, and a rim in its hue round the leading tree.
    local spec = f:CreateTexture(nil, "BACKGROUND", nil, 1)
    spec:SetPoint("TOPLEFT", f, "TOPLEFT", x0 + 6, TREE_TOP - 16)
    spec:SetSize(aw, ah)
    spec:Hide()
    art[t].spec = spec
    art[t].rim = {}
    for i, side in ipairs({ { 0, 0, aw, 1 }, { 0, ah - 1, aw, 1 }, { 0, 0, 1, ah }, { aw - 1, 0, 1, ah } }) do
      local line = f:CreateTexture(nil, "BORDER", nil, 1)
      line:SetPoint("TOPLEFT", f, "TOPLEFT", x0 + 6 + side[1], TREE_TOP - 16 - side[2])
      line:SetSize(side[3], side[4])
      line:Hide()
      art[t].rim[i] = line
    end
    cells[t] = {}
    -- Grid centred in the column: 4 cells, 42 px apart.
    local gx = x0 + math.floor((TREE_W - (CELL + (COLS - 1) * STEP_X)) / 2)
    for row = 1, ROWS do
      cells[t][row] = {}
      for col = 1, COLS do
        cells[t][row][col] = buildCell(f, gx + (col - 1) * STEP_X, TREE_TOP - 22 - (row - 1) * STEP_Y)
      end
    end
  end
end

-- ---------------------------------------------------------------------------
-- Class circles
-- ---------------------------------------------------------------------------

local function buildPick(parent, i, id)
  local p = CreateFrame("CheckButton", nil, parent)
  p:SetSize(PICK_SIZE, PICK_SIZE)
  p:SetPoint("TOPLEFT", parent, "TOPLEFT", 24 + (i - 1) * PICK_STEP, -2)
  p:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square", "ADD")
  UI.CheckedGlow(p)
  p.talentClass = id
  local coords = CLASS_ICON_TCOORDS and CLASS_ICON_TCOORDS[Calc.Token(id)]
  if coords then
    p:SetNormalTexture(CLASS_CIRCLES)
    p:GetNormalTexture():SetTexCoord(unpack(coords))
  else
    UI.SetNormalIcon(p, UI.FALLBACK_ICON)
  end
  p:SetScript("OnClick", function(self)
    UI.PlaySound("IG_ABILITY_PAGE_TURN")
    TalentPanel.SelectClass(self.talentClass)
  end)
  p:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:AddLine(className(self.talentClass), 1, 1, 1)
    if self.talentClass == ownClass() then
      GameTooltip:AddLine(L.TALENT_PICK_YOURS, 0.1, 1, 0.1, true)
    else
      local name = className(self.talentClass)
      GameTooltip:AddLine(L.TALENT_PICK_OTHER:format(name, name), 0.7, 0.7, 0.7, true)
    end
    GameTooltip:Show()
  end)
  p:SetScript("OnLeave", function() GameTooltip:Hide() end)
  return p
end

-- ---------------------------------------------------------------------------
-- Building
-- ---------------------------------------------------------------------------

-- Single-line link box: InputBoxTemplate (Blizzard's standard text field)
-- if the client has it, else a plain EditBox on a tooltip backdrop; checked
-- like every template. Named because the Classic InputBoxTemplate names
-- its border textures $parentLeft etc. (R2F prefix).
local function buildLinkBox(f)
  local edit = UI.TryTemplate("EditBox", "R2FTalentLink", f, "InputBoxTemplate",
    function(e) return e.SetAutoFocus ~= nil end)
  if not edit then
    edit = CreateFrame("EditBox", "R2FTalentLinkPlain", f, (BackdropTemplateMixin and "BackdropTemplate") or nil)
    if edit.SetBackdrop then
      edit:SetBackdrop({
        bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
        edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
        tile = true, tileSize = 16, edgeSize = 12,
        insets = { left = 3, right = 3, top = 3, bottom = 3 },
      })
      R2F.Theme.PaintBackdrop(edit, "edit")
    end
    edit:SetFontObject(ChatFontNormal or GameFontHighlight)
    edit:SetTextInsets(6, 6, 0, 0)
  end
  edit:SetAutoFocus(false)
  edit:SetMaxLetters(512)
  edit:SetSize(300, 22)
  R2F.Deco.Input(edit)
  return edit
end

local function button(f, label, w, kind)
  local b = UI.Button(f, kind or "secondary", label)
  b:SetSize(w, 22)
  return b
end

local function tip(b, title, text)
  b:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_TOP")
    GameTooltip:AddLine(title, 1, 1, 1)
    GameTooltip:AddLine(text, 1, 0.82, 0, true)
    GameTooltip:Show()
  end)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
end

local function build(f)
  -- Class circles: pick any class's trees.
  for i, id in ipairs(Calc.ORDER) do picks[i] = buildPick(f, i, id) end
  ui.classLabel = f:CreateFontString(nil, "ARTWORK", "R2FHeading")
  ui.classLabel:SetPoint("LEFT", picks[#picks], "RIGHT", 12, 0)

  -- Talented legacy perk (+5 points): only changes the level line under a build.
  ui.perk = UI.Switch(f, L.TALENT_PERK)
  -- On the class row, after the class name: the row under it holds the talent link and the Load button.
  ui.perk:SetPoint("LEFT", ui.classLabel, "RIGHT", 36, 0)
  ui.perk:SetScript("OnClick", function(self)
    R2F.Library.db.settings.talented = self:GetChecked() and true or false
    TalentPanel.Refresh()
  end)
  ui.perk:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:AddLine(L.TALENT_PERK, 1, 1, 1)
    GameTooltip:AddLine(L.TALENT_PERK_TIP, 1, 0.82, 0, true)
    GameTooltip:Show()
  end)
  ui.perk:SetScript("OnLeave", function() GameTooltip:Hide() end)

  ui.label = f:CreateFontString(nil, "ARTWORK", "R2FHeading")
  ui.label:SetPoint("TOPLEFT", 24, -36)
  ui.label:SetText(L.TALENT_LINK_LABEL)

  ui.edit = buildLinkBox(f)
  ui.edit:SetPoint("LEFT", ui.label, "RIGHT", 12, 0)
  -- Grey placeholder (EditBoxes have none of their own in Classic).
  ui.placeholder = f:CreateFontString(nil, "OVERLAY", "R2FDimSmall")
  ui.placeholder:SetPoint("LEFT", ui.edit, "LEFT", 6, 0)
  ui.edit:HookScript("OnTextChanged", function(self)
    ui.placeholder:SetShown((self:GetText() or "") == "")
  end)
  ui.edit:SetScript("OnEnterPressed", function() TalentPanel.Preview() end)
  ui.edit:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)

  ui.preview = button(f, L.BTN_LOAD_LINK, 70)
  ui.preview:SetPoint("LEFT", ui.edit, "RIGHT", 8, 0)
  ui.preview:SetScript("OnClick", function() TalentPanel.Preview() end)

  -- Copy link: the board's link for the site or Discord. Pure text, works in combat.
  ui.copy = button(f, L.BTN_COPY_LINK, 100)
  ui.copy:SetPoint("LEFT", ui.preview, "RIGHT", 8, 0)
  ui.copy:SetScript("OnClick", function() TalentPanel.CopyLink() end)

  ui.hint = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  ui.hint:SetPoint("TOPLEFT", 24, -54)
  ui.hint:SetWidth(620)
  ui.hint:SetJustifyH("LEFT")
  R2F.Theme.PaintText(ui.hint, "note")
  ui.hint:SetText(L.TALENT_TAB_HINT)

  ui.status = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  ui.status:SetPoint("TOPLEFT", 24, -54)  -- the hint's place: one line slot, never both
  ui.status:SetWidth(620)
  ui.status:SetJustifyH("LEFT")

  buildTrees(f)

  local below = TREE_TOP - 22 - (ROWS - 1) * STEP_Y - CELL - 10
  ui.summary = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  ui.summary:SetPoint("TOPLEFT", 24, below)
  ui.summary:SetWidth(390)
  ui.summary:SetJustifyH("LEFT")
  -- Build in order: walk the board through the build one point (= one level) at a time.
  ui.stepPrev = button(f, "<", 22)
  ui.stepPrev:SetPoint("TOPLEFT", 420, below + 2)
  ui.stepPrev:SetScript("OnClick", function() TalentPanel.Step(-1) end)
  tip(ui.stepPrev, L.TALENT_STEP_PREV, L.TALENT_STEP_TIP)
  ui.stepNext = button(f, ">", 22)
  ui.stepNext:SetPoint("TOPLEFT", 618, below + 2)
  ui.stepNext:SetScript("OnClick", function() TalentPanel.Step(1) end)
  tip(ui.stepNext, L.TALENT_STEP_NEXT, L.TALENT_STEP_TIP)
  ui.stepText = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  ui.stepText:SetPoint("TOPLEFT", 444, below - 3)
  ui.stepText:SetWidth(172)
  ui.stepText:SetJustifyH("CENTER")
  ui.nextHint = f:CreateFontString(nil, "ARTWORK", "R2FHeadingSmall")
  ui.nextHint:SetPoint("TOPLEFT", 24, below - 18)
  ui.nextHint:SetWidth(600)
  ui.nextHint:SetJustifyH("LEFT")
  -- Learning info: what learning this build would do on your character (your own class only).
  ui.learnInfo = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  ui.learnInfo:SetPoint("TOPLEFT", 24, below - 34)
  ui.learnInfo:SetWidth(620)
  ui.learnInfo:SetJustifyH("LEFT")

  -- Learn this build. Enabled only for your own class, a plan with zero conflicts and points to learn now
  -- (plan.learnable), out of combat, while no run is active. The tooltip shows while disabled too
  -- (SetMotionScriptsWhileDisabled) so "why is it grey" has an answer.
  ui.learn = button(f, L.BTN_LEARN, 130, "primary")
  ui.learn:SetPoint("BOTTOMRIGHT", -20, 6)
  ui.learn:SetEnabled(false)
  if ui.learn.SetMotionScriptsWhileDisabled then ui.learn:SetMotionScriptsWhileDisabled(true) end
  ui.learn:SetScript("OnClick", function() TalentPanel.Learn() end)
  ui.learn:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    if R2F.InCombat() and not Talents.LearnBusy() then
      GameTooltip:AddLine(L.TALENT_LEARN_COMBAT, 1, 0.15, 0.15, true)
    else
      GameTooltip:AddLine(L.TALENT_LEARN_TIP, 1, 1, 1, true)
    end
    GameTooltip:Show()
  end)
  ui.learn:SetScript("OnLeave", function() GameTooltip:Hide() end)

  -- Stop: only while a run is active (a way out of a run that is waiting on the server).
  ui.cancel = button(f, L.BTN_STOP, 70)
  ui.cancel:SetPoint("RIGHT", ui.learn, "LEFT", -8, 0)
  ui.cancel:SetScript("OnClick", function() Talents.StopLearn() end)
  ui.cancel:Hide()

  -- Loadouts (saving among them), recommended builds, sharing; Reset on its own, away from Learn.
  ui.loadouts = button(f, L.BTN_LOADOUTS, 90)
  ui.loadouts:SetPoint("BOTTOMLEFT", 24, 6)
  ui.loadouts:SetScript("OnClick", function() TalentPanel.LoadoutsMenu() end)
  ui.recommended = button(f, L.BTN_RECOMMENDED, 116)
  ui.recommended:SetPoint("LEFT", ui.loadouts, "RIGHT", 4, 0)
  ui.recommended:SetScript("OnClick", function() TalentPanel.RecommendedMenu() end)
  tip(ui.recommended, L.BTN_RECOMMENDED, L.TALENT_RECOMMENDED_TIP)
  ui.share = button(f, L.BTN_SHARE, 70)
  ui.share:SetPoint("LEFT", ui.recommended, "RIGHT", 4, 0)
  ui.share:SetScript("OnClick", function() TalentPanel.ShareMenu() end)
  ui.clear = button(f, L.BTN_RESET_TALENTS, 64, "danger")
  ui.clear:SetPoint("BOTTOMLEFT", 336, 6)
  ui.clear:SetScript("OnClick", function() TalentPanel.Clear() end)
  tip(ui.clear, L.BTN_RESET_TALENTS, L.TALENT_CLEAR_TIP)
  return f
end

-- ---------------------------------------------------------------------------
-- The board's state
-- ---------------------------------------------------------------------------

-- A look change redraws the cells and the trees (nothing to do while the page is hidden: showing it redraws).
R2F.Theme.OnChange(function() TalentPanel.Refresh() end)

-- Puts a class on the board with an empty (or the given) code. Returns true when a class was set.
local function setBoard(classId, code)
  local calc, ok = Calc.FromCode(classId, code)
  if not calc then return false end
  state.class, state.calc = classId, calc
  return true, ok
end

local function linkText()
  return Talents.SITE_URL .. Calc.Body(state.calc)
end

-- The board is remembered; a build with points on your own class's board is also the one you follow (the next talent
-- point on Home, in the minimap tooltip and in the level-up line). Another class or an empty board leaves it alone.
local function remember()
  local c = cdb()
  if not c then return end
  c.lastTalentLink = linkText()
  if state.class == Talents.ClassId() and Calc.Total(state.calc) > 0 then c.followLink = c.lastTalentLink end
end

-- Called once by MainWindow with the Talents page frame.
function TalentPanel.Build(f)
  page = build(f)
  -- The last board on this character (lastTalentLink) comes back; none = an empty board of your own class.
  local last = cdb() and cdb().lastTalentLink
  local link = last and Talents.ParseLink(last)
  if not (link and setBoard(link.class, link.code)) then
    setBoard(ownClass() or "warrior", "")
  end
  state.text = linkText()
  ui.edit:SetText("")
  ui.placeholder:SetText(L.TALENT_LINK_PLACEHOLDER:format(state.class))
  ui.placeholder:SetShown(true)
  return page
end

-- Click a class circle: that class's trees, an empty board.
function TalentPanel.SelectClass(id)
  if Talents.LearnBusy() or id == state.class then return end
  Talents.ResetLearn()
  if setBoard(id, "") then
    ui.edit:SetText("")
    ui.placeholder:SetText(L.TALENT_LINK_PLACEHOLDER:format(id))
    remember()
  end
  TalentPanel.Refresh()
end

function TalentPanel.Class() return state.class end
function TalentPanel.Calc() return state.calc end

-- ---------------------------------------------------------------------------
-- Refresh
-- ---------------------------------------------------------------------------

local function showStatus(text, r, g, b)
  ui.status:SetText(text or "")
  ui.hint:SetShown(text == nil or text == "")
  if text then ui.status:SetTextColor(r, g, b) end
end

-- Prerequisite arrows: from the talent that is needed to the one that needs it. Grey until the prerequisite has
-- enough ranks, gold once it has, the game's "locked" look while the prerequisite itself cannot be taken yet.
-- (Every Classic link is vertical or horizontal, none diagonal.)
local ARROW = "Interface\\ChatFrame\\ChatFrameExpandArrow"   -- points right; turned for the other directions
local HEAD = 12
local function linkPair(n)
  local l = links[n]
  if not l then
    l = { bar = linkFrame:CreateTexture(nil, "OVERLAY"), head = linkFrame:CreateTexture(nil, "OVERLAY") }
    l.head:SetTexture(ARROW)
    l.head:SetSize(HEAD, HEAD)
    links[n] = l
  end
  return l
end

-- Colour one arrow: gold when met or while a talent at either end is under the mouse (hot).
local function paintLink(l, hot)
  local lit = l.met or hot
  if l.game then
    local kind = lit and "yellow" or (l.locked and "locked" or "gray")
    setAtlas(l.bar, "talents-arrow-line-" .. kind)
    setAtlas(l.head, "talents-arrow-head-" .. kind, 14, 12)
    l.bar:SetVertexColor(1, 1, 1, 1)
    l.head:SetVertexColor(1, 1, 1, 1)
    l.head:SetDesaturated(false)
    return
  end
  local c = lit and 1 or 0.45
  local r, g, b = c, lit and 0.82 or c, lit and 0 or c
  l.bar:SetColorTexture(r, g, b, 1)
  l.head:SetDesaturated(true)
  l.head:SetVertexColor(r, g, b)
end

-- Hover a talent: what it needs and what it unlocks light up, arrows and nodes, so the chain reads at a glance.
chainLight = function(cell, on)
  for _, l in ipairs(links) do
    if l.from and (l.dep == cell or l.from == cell) then
      paintLink(l, on)
      local other = l.dep == cell and l.from or l.dep
      if other.link then other.link:SetShown(on) end
    end
  end
end

local function drawLinks(trees)
  local n = 0
  local BAR = gameNodes and 6 or 3
  for t = 1, TREES do
    local tree = trees and trees[t]
    for k = 1, tree and #tree.talents or 0 do
      local x = tree.talents[k]
      local dep = cells[t][x.r + 1] and cells[t][x.r + 1][x.c + 1]
      for _, q in ipairs(x.q or {}) do
        local pre = tree.talents[q[1]]
        local from = pre and cells[t][pre.r + 1] and cells[t][pre.r + 1][pre.c + 1]
        if dep and from and dep:IsShown() and from:IsShown() then
          n = n + 1
          local l = linkPair(n)
          l.from, l.dep, l.game = from, dep, gameNodes and true or false
          l.met = Calc.Rank(state.calc, t, q[1]) >= q[2]
          l.locked = Calc.Rank(state.calc, t, q[1]) == 0 and not Calc.CanAdd(state.calc, t, q[1])
          local dx, dy = x.c - pre.c, pre.r - x.r   -- dy < 0: the dependent talent is lower on the board
          local hx, hy, angle   -- head centre (page coordinates, y up is positive) and its turn
          if dx == 0 then
            angle = dy < 0 and -math.pi / 2 or math.pi / 2
            hx, hy = dep.px + CELL / 2, dep.py + (dy < 0 and 7 or -CELL - 7)
            l.bar:ClearAllPoints()
            local top = dy < 0 and from.py - CELL or dep.py - CELL
            local bottom = dy < 0 and hy or from.py
            l.bar:SetPoint("TOPLEFT", linkFrame, "TOPLEFT", hx - BAR / 2, math.max(top, bottom))
            l.bar:SetSize(BAR, math.abs(top - bottom))
          else
            angle = dx > 0 and 0 or math.pi
            hx, hy = dep.px + (dx > 0 and -5 or CELL + 5), dep.py - CELL / 2
            l.bar:ClearAllPoints()
            local left = dx > 0 and from.px + CELL or hx
            local right = dx > 0 and hx or from.px
            l.bar:SetPoint("TOPLEFT", linkFrame, "TOPLEFT", left, hy + BAR / 2)
            l.bar:SetSize(math.abs(right - left), BAR)
          end
          l.head:ClearAllPoints()
          l.head:SetPoint("CENTER", linkFrame, "TOPLEFT", hx, hy)
          -- The game's arrowhead points down; ours (the chat arrow) points right.
          l.head:SetRotation(l.game and angle + math.pi / 2 or angle)
          paintLink(l, false)
          l.bar:Show()
          l.head:Show()
        end
      end
    end
  end
  for i = n + 1, #links do
    links[i].bar:Hide()
    links[i].head:Hide()
    links[i].from, links[i].dep = nil, nil
  end
end

-- Points still needed to open the next locked row of a tree ("next row in 3"), or "all rows open".
local function rowNote(t, tree)
  local pts, maxRow = {}, 0
  for k, x in ipairs(tree.talents) do
    pts[x.r] = (pts[x.r] or 0) + Calc.Rank(state.calc, t, k)
    if x.r > maxRow then maxRow = x.r end
  end
  local above = 0
  for r = 1, maxRow do
    above = above + (pts[r - 1] or 0)
    if above < r * 5 then return L.TALENT_ROW_NEXT:format(r * 5 - above) end
  end
  return L.TALENT_ROWS_OPEN
end

-- The painting behind each tree: shown when the game has the pieces, hidden otherwise.
local function drawArt()
  local token = Calc.Token(state.class)
  for t = 1, TREES do
    local name = ART[token] and ART[token][t]
    local ok = name ~= nil and gameNodes
    if ok then
      for i, pc in ipairs(ART_PIECES) do
        local good, res = pcall(art[t][i].SetTexture, art[t][i], "Interface\\TalentFrame\\" .. name .. "-" .. pc[1])
        if not good or res == false then ok = false end
      end
    end
    for _, tex in ipairs(art[t]) do tex:SetShown(ok) end
    art[t].shade:SetShown(ok)
  end
end

-- The leading tree (most points on the board): relic frame, hue rim, full brightness. Codex swaps the game's painting
-- for the spec's own, with the spec's scrim over it.
local function drawIdentity()
  local points = {}
  for t = 1, TREES do points[t] = Calc.Total(state.calc) > 0 and Calc.TreePoints(state.calc, t) or 0 end
  local lead = R2F.Spec.Dominant(points)
  TalentPanel.lead = lead
  local codex = R2F.Deco.On()
  for t = 1, TREES do
    local mine = t == lead
    frames[t].panel.show(not mine)
    frames[t].relic.show(mine)
    local painted = codex and R2F.Spec.Art(art[t].spec, state.class, t, mine)
    art[t].spec:SetShown(painted and true or false)
    -- A painting that just changed (another spec leads, another class) fades in over 350 ms.
    local look = painted and (state.class .. ":" .. t .. ":" .. tostring(mine)) or false
    if look and look ~= art[t].look and frames[t].panel then
      local spec = art[t].spec
      UI.Motion.Run(spec, 0.35, function(p) spec:SetAlpha(p) end)
    elseif not look then
      UI.Motion.Cancel(art[t].spec)
      art[t].spec:SetAlpha(1)
    end
    art[t].look = look
    if painted then
      for _, tex in ipairs(art[t]) do tex:Hide() end
      local c, info = roleColor("scrim"), R2F.Spec.Info(state.class, t)
      art[t].shade:SetColorTexture(c[1], c[2], c[3], info.scrim * 0.8)
      art[t].shade:Show()
    else
      local c = roleColor("scrim")
      art[t].shade:SetColorTexture(c[1], c[2], c[3], mine and 0.2 or 0.45)
      for _, tex in ipairs(art[t]) do tex:SetVertexColor(1, 1, 1, mine and 1 or 0.7) end
    end
    local hued = mine and R2F.Spec.Hue(art[t].rim[1], state.class, t, 0.9)
    for _, line in ipairs(art[t].rim) do
      if hued then R2F.Spec.Hue(line, state.class, t, 0.9) end
      line:SetShown(hued and true or false)
    end
  end
end

-- The pulse on the next point of the build: your own class's next point you have not taken, else the next one the
-- board is stepping to.
local function markNext(plan)
  if not (gameNodes and state.full) then return end
  local order = Calc.Order(state.full)
  local p
  if plan and state.class == ownClass() then
    local name, i = Calc.NextPoint(state.full, plan.trees)
    p = name and order[i]
  else
    p = order[Calc.Total(state.calc) + 1]
  end
  if not p then return end
  local x = Calc.Trees(state.class)[p[1]].talents[p[2]]
  local cell = cells[p[1]][x.r + 1] and cells[p[1]][x.r + 1][x.c + 1]
  if cell and cell.nextGlow then
    cell.nextGlow:Show()
    if cell.nextPulse then cell.nextPulse:Play() end
  end
end

local function drawTrees()
  local trees = Calc.Trees(state.class)
  for t = 1, TREES do
    for row = 1, ROWS do
      for col = 1, COLS do
        local b = cells[t][row][col]
        b.entry = nil
        b:Hide()
      end
    end
    local tree = trees and trees[t]
    if tree then
      heads[t].name:SetText(tree.name)
      heads[t].counts:SetText(tostring(Calc.TreePoints(state.calc, t)))
      heads[t].note:SetText(rowNote(t, tree))
      for k = 1, #tree.talents do
        local e = entryFor(t, k)
        -- A talent outside the 4 x 7 grid can't be drawn (no Classic tree has one).
        local b = cells[t][e.tier] and cells[t][e.tier][e.column]
        if b then paintCell(b, e) end
      end
    else
      heads[t].name:SetText("")
      heads[t].counts:SetText("")
      heads[t].note:SetText("")
    end
  end
  drawArt()
  drawIdentity()
  drawLinks(trees)
end

-- The last learn preview (your own class's board against your real talents), for the tests.
function TalentPanel.Result() return state.result end

-- The Learn / Stop buttons and the locks from the learning engine's state (while learning the button reads
-- "Learning 7 / 21" and the board is locked): the board would show another build than the one being learned.
local function setLocked(locked)
  for _, w in ipairs({ ui.preview, ui.copy, ui.clear, ui.loadouts, ui.recommended, ui.share }) do
    w:SetEnabled(not locked)
  end
  for _, p in ipairs(picks) do p:SetEnabled(not locked) end
  if locked then
    ui.edit:ClearFocus()
    if ui.edit.Disable then ui.edit:Disable() end
  elseif ui.edit.Enable then
    ui.edit:Enable()
  end
end

local function applyLearnState(plan)
  local st = Talents.LearnStatus()
  local busy = Talents.LearnBusy()
  setLocked(busy)
  if busy then
    ui.learn:SetText(st.phase == "queued" and L.TALENT_LEARN_WAITING
      or L.TALENT_LEARNING:format(st.current, st.total))
    ui.learn:SetEnabled(false)
    ui.cancel:Show()
    ui.cancel:SetEnabled(true)
  else
    ui.learn:SetText(L.BTN_LEARN)
    -- plan.learnable = zero conflicts AND points needed AND points free
    -- (Talents.Plan). Nothing else can enable this button.
    ui.learn:SetEnabled(plan ~= nil and plan.learnable == true and not R2F.InCombat())
    ui.cancel:Hide()
  end
end

-- Build in order. state.full = the whole build on the board; the board shows its first points (state.calc) while
-- stepping. Any other change to the board (a click, a loaded link) shows up as a different code than the one the
-- stepper left, and starts a new build.
local function syncFull()
  local code = Calc.Code(state.calc)
  if state.full and state.fullClass == state.class and code == state.shown then return end
  state.full = Calc.FromCode(state.class, code)
  state.fullClass, state.shown = state.class, code
end

function TalentPanel.Step(d)
  if not state.calc then return end
  syncFull()
  local total = Calc.Total(state.full)
  local n = math.max(0, math.min(total, Calc.Total(state.calc) + d))
  state.calc = Calc.Prefix(state.full, n)
  state.shown = Calc.Code(state.calc)
  Talents.ResetLearn()
  TalentPanel.Refresh()
end

local function differs(plan)
  for _, c in ipairs(plan and plan.conflicts or {}) do
    if c.kind == "unused" then return true end
  end
  return false
end

-- "Next point in this build" for your own class: the first point of the build's order you have not taken yet.
local function nextPointText(plan)
  if not (plan and state.full) then return "" end
  local name, i = Calc.NextPoint(state.full, plan.trees)
  if not name then return L.TALENT_NEXT_DONE end
  return L.TALENT_NEXT_POINT:format(name, i, Talents.LevelFor(i, R2F.Library.db.settings.talented == true))
end

function TalentPanel.Refresh()
  if not page or not page:IsVisible() or not state.calc then return end
  syncFull()
  state.text = linkText()
  drawTrees()
  for _, p in ipairs(picks) do p:SetChecked(p.talentClass == state.class) end
  local own = state.class == ownClass()
  ui.classLabel:SetText(own and L.TALENT_CLASS_YOURS:format(className(state.class))
    or L.TALENT_CLASS_OTHER:format(className(state.class)))
  if own then R2F.Theme.PaintText(ui.classLabel, "heading") else R2F.Theme.PaintText(ui.classLabel, "note") end

  -- Your own class with points on the board: check it against your real talents (read-only), for the Learn
  -- button and the line under the board. No points yet = nothing to check.
  local total = Calc.Total(state.calc)
  local res = (own and total > 0) and Talents.Preview(state.text) or nil
  state.result = res
  local plan = res and res.plan

  local msg = Talents.LearnMessage()
  -- Soon after login the game may not have the talent names loaded yet: that is not a failure until the retries are used up.
  local unread = res ~= nil and res.error == L.TALENT_READ_FAILED_TAB
  local reading = unread and readTries < READ_TRIES and C_Timer ~= nil and C_Timer.After ~= nil
  if reading then
    showStatus(L.TALENT_READING, unpack(R2F.Theme.Role(R2F.Theme.Get(), "dim")))
  elseif res and res.error then
    showStatus(res.error, 1, 0.15, 0.15)
  elseif msg then
    -- A learning stop (red) / done (green) / preview-filled (gold) message outranks the yellow caution:
    -- it's what just happened to the character.
    if msg.kind == "stop" then
      showStatus(msg.text, 1, 0.15, 0.15)
    elseif msg.kind == "done" then
      showStatus(msg.text, 0.1, 1, 0.1)
    else
      showStatus(msg.text, 1, 0.82, 0)
    end
  elseif res and res.caution then
    showStatus(res.caution, 1, 0.82, 0)            -- yellow caution line
  else
    showStatus(nil)
  end
  if reading and not retryPending then
    retryPending = true
    readTries = readTries + 1
    C_Timer.After(1, function()
      retryPending = false
      if page and page:IsVisible() then TalentPanel.Refresh() end
    end)
  elseif not unread then
    readTries = 0
  end

  local perk = R2F.Library.db.settings.talented == true
  ui.perk:SetChecked(perk)
  -- The ledger: points per tree, spent and left, and the level the build needs.
  local ledger = L.TALENT_LEDGER:format(Calc.TreePoints(state.calc, 1), Calc.TreePoints(state.calc, 2),
    Calc.TreePoints(state.calc, 3), total, Calc.MAX_POINTS - total)
  if total > 0 then
    ledger = ledger .. (perk and L.TALENT_LEDGER_LEVEL_PERK or L.TALENT_LEDGER_LEVEL):format(Calc.Level(state.calc, perk))
  end
  ui.summary:SetText(ledger)
  if not own then
    ui.learnInfo:SetText(L.TALENT_PREVIEW_ONLY:format(className(state.class)))
    R2F.Theme.PaintText(ui.learnInfo, "note")
  elseif plan then
    ui.learnInfo:SetText(plan.summary)
    if plan.kind == "conflict" then ui.learnInfo:SetTextColor(1, 0.15, 0.15) else R2F.Theme.PaintText(ui.learnInfo, "body") end
  else
    -- Learn is greyed: say why next to it.
    ui.learnInfo:SetText(total == 0 and L.TALENT_LEARN_EMPTY or "")
    R2F.Theme.PaintText(ui.learnInfo, "note")
  end
  if own and plan and plan.learnable and R2F.InCombat() then
    ui.learnInfo:SetText(L.TALENT_LEARN_COMBAT)
    R2F.Theme.PaintText(ui.learnInfo, "warn")
  end
  applyLearnState(plan)
  local ft = Calc.Total(state.full)
  ui.stepText:SetText(ft > 1 and L.TALENT_STEP:format(total, ft) or "")
  ui.stepPrev:SetShown(ft > 1)
  ui.stepNext:SetShown(ft > 1)
  ui.stepPrev:SetEnabled(total > 0)
  ui.stepNext:SetEnabled(total < ft)
  -- Points the build does not use: nothing to point at until a trainer reset (the red line says so).
  ui.nextHint:SetText(own and ft > 0 and not (res and res.error) and not differs(plan) and nextPointText(plan) or "")
  markNext(plan)
end

-- Learn this build (your own class only). The preview is re-run here rather than taking the one on
-- screen (it may be up to 0.2 s old). Then, by client:
--   preview mode -> fill Blizzard's own preview (its Learn button commits, so no popup of ours);
--   a stopped run for this same link -> continue it ("Click Learn talents to continue"), no second popup;
--   otherwise    -> the confirm popup, the commit step on a client that learns a talent the moment it's
--                   sent. The same popup for "direct" and "traits"; "none" (addon learning off)
--                   only says so in chat.
function TalentPanel.Learn()
  if Talents.LearnBusy() or R2F.InCombat() or not state.calc or state.class ~= ownClass() then return end
  local text = linkText()
  local plan = Talents.Preview(text).plan
  if not (plan and plan.learnable) then TalentPanel.Refresh(); return end
  local mode = Talents.LearnMode()
  if mode == "preview" then
    Talents.FillPreview(plan)
    return
  end
  if mode == "none" then
    R2F.Print(L.TALENT_UNAVAILABLE)
    return
  end
  if Talents.CanResume(text) then
    Talents.ResumeLearn()
    return
  end
  local points = Talents.LearnPoints(plan)
  local n = #points
  local question = n == 1 and L.TALENT_CONFIRM_ONE or L.TALENT_CONFIRM:format(n)
  UI.Confirm(question, L.BTN_LEARN_CONFIRM, L.BTN_CANCEL, function()
    -- The board may have been changed while the popup was open.
    if linkText() ~= text or Talents.LearnBusy() then return end
    Talents.StartLearn(text, points)
  end)
end

-- Loads a pasted link onto the board (any class). Returns true, or false and the reason shown to the player.
-- A link with a hash that differs from this addon's own talent data is refused: its digits could mean other
-- talents than the ones shown here (the site changed after this addon version was made).
local function loadLink(text)
  local link = Talents.ParseLink(text)
  if not link then return false, L.TALENT_BAD_LINK end
  if not Calc.Class(link.class) then return false, L.TALENT_BAD_LINK end
  if link.hash and link.hash ~= Calc.Hash(link.class) then return false, L.TALENT_HASH_MISMATCH_SB end
  local calc, ok = Calc.FromCode(link.class, link.code)
  if not ok then return false, L.TALENT_LINK_INVALID end
  Talents.ResetLearn()
  state.class, state.calc = link.class, calc
  return true
end

-- Load button / Enter in the link box: reads the box and puts that build on the board.
-- Read-only, so it isn't greyed out in combat. Locked during a run.
function TalentPanel.Preview()
  if Talents.LearnBusy() then return end
  local text = (ui.edit:GetText() or ""):gsub("^%s+", ""):gsub("%s+$", "")
  ui.edit:ClearFocus()
  if text == "" then return end
  local ok, why = loadLink(text)
  if ok then
    remember()
    ui.edit:SetText("")
    showStatus(nil)
    TalentPanel.Refresh()
  else
    TalentPanel.Refresh()
    showStatus(why, 1, 0.15, 0.15)
  end
end

-- MainWindow: the Talents page was hidden (tab switch or window closed).
-- Let go of the keyboard so typed keys go back to the game.
function TalentPanel.OnHide()
  if ui.edit then ui.edit:ClearFocus() end
  readTries = 0   -- reopening the tab tries again from the start
end

-- A talent event (Core.lua): the game may have the data now, so a failed read gets a fresh set of retries.
function TalentPanel.TalentsChanged()
  readTries = 0
end

-- CHARACTER_POINTS_CHANGED / PLAYER_LEVEL_UP (and the other window events):
-- throttled like the book and Home, no-op while the tab isn't showing.
local pending = false
function TalentPanel.RequestRefresh()
  if not page or not page:IsVisible() or pending then return end
  if not (C_Timer and C_Timer.After) then TalentPanel.Refresh(); return end
  pending = true
  C_Timer.After(0.2, function() pending = false; TalentPanel.Refresh() end)
end

-- PLAYER_REGEN_DISABLED / ENABLED (MainWindow.SetCombat): Learn greys out in combat and comes back after.
-- A run in progress was already stopped by Talents.OnCombat. The sandbox itself works in combat.
function TalentPanel.SetCombat()
  TalentPanel.Refresh()
end

-- ---------------------------------------------------------------------------
-- Clicks, loadouts, recommended builds, sharing
-- ---------------------------------------------------------------------------

-- Shows `link` on the board (any class), like pressing Load without reading the box. Returns true / false.
local function setLink(link)
  local ok = loadLink(link)
  if ok then remember() end
  TalentPanel.Refresh()
  return ok
end
TalentPanel.SetLink = setLink

-- The "class/code~hash" of the board, or nil.
function TalentPanel.CurrentBody()
  if not state.calc then return nil end
  return Calc.Body(state.calc)
end

-- Left click +1 (Shift: to the maximum), right click -1 (Shift: all the way down), unless a learn run is active.
-- A point was added: the cell's ring flashes once (250 ms).
function TalentPanel.Pulse(cell)
  local ring = cell.codex
  if not (ring and ring:IsShown()) then return end
  UI.Motion.Run(cell, 0.25, function(p)
    local grow = 1 + 0.25 * (1 - math.abs(2 * p - 1))
    ring:SetSize((CELL + 4) * grow, (CELL + 4) * grow)
  end)
end

function TalentPanel.CellClick(cell, mouse)
  if Talents.LearnBusy() then return end
  local e = cell.entry
  if not (e and state.calc) then return end
  local shift = IsShiftKeyDown and IsShiftKeyDown() or false
  Talents.ResetLearn()   -- a stopped run belonged to the build as it was
  if mouse == "RightButton" then
    Calc.Remove(state.calc, e.tab, e.pos, shift)
  else
    local why = Calc.AddBlock(state.calc, e.tab, e.pos)
    if why == "cap" then R2F.Print(L.TALENT_EDIT_NOPOINTS:format(Calc.MAX_POINTS))
    elseif why == "tier" then R2F.Print(L.TALENT_EDIT_TIER)
    elseif why == "prereq" then R2F.Print(L.TALENT_EDIT_PREREQ)
    elseif why == "max" then R2F.Print(L.TALENT_EDIT_MAX) end
    if not why then
      Calc.Add(state.calc, e.tab, e.pos, shift)
      local after = entryFor(e.tab, e.pos)
      UI.PlaySound(after.state == "full" and "IG_QUEST_LIST_COMPLETE" or "IG_MAINMENU_OPTION_CHECKBOX_ON")
      TalentPanel.Pulse(cell)
    end
  end
  remember()
  TalentPanel.Refresh()
  if GameTooltip:IsShown() then
    local entry = entryFor(e.tab, e.pos)
    cell.entry = entry
    cellTooltip(cell)
  end
end

-- Reset: an empty board of the same class. Your real talents are not touched.
function TalentPanel.Clear()
  if Talents.LearnBusy() then return end
  Talents.ResetLearn()
  Calc.Reset(state.calc)
  remember()
  TalentPanel.Refresh()
end

function TalentPanel.CopyLink()
  if not state.calc then return end
  R2F.UI.ShowCopy(linkText(), L.TALENT_COPY_HINT)
end

function TalentPanel.SaveLoadout()
  local body = TalentPanel.CurrentBody()
  if not body or Calc.Total(state.calc) == 0 then R2F.Print(L.TALENT_LOADOUT_NEED_BUILD) return end
  UI.Prompt(L.TALENT_LOADOUT_NAME, "", L.BTN_PROMPT_OK, L.BTN_CANCEL, function(name)
    local l, why = Talents.SaveLoadout(name, body)
    if l then R2F.Print(L.TALENT_LOADOUT_SAVED:format(l.name))
    elseif why == "full" then R2F.Print(L.TALENT_LOADOUT_FULL) end
  end)
end

-- Deleting lives in its own menu and always asks first.
function TalentPanel.DeleteMenu()
  local items = { { kind = "title", text = L.TALENT_LOADOUT_DELETE_TITLE } }
  for _, l in ipairs(Talents.Loadouts(state.class)) do
    items[#items + 1] = { kind = "button", text = l.by and L.TALENT_LOADOUT_BY:format(l.name, l.by) or l.name,
                          func = function()
                            UI.Confirm(L.TALENT_LOADOUT_CONFIRM:format(l.name), L.BTN_DELETE, L.BTN_CANCEL, function()
                              if Talents.DeleteLoadout(l.id) then R2F.Print(L.TALENT_LOADOUT_DELETED:format(l.name)) end
                            end, nil, "danger")
                          end }
  end
  UI.ContextMenu(items)
end

function TalentPanel.LoadoutsMenu()
  local list = Talents.Loadouts(state.class)
  -- First entry: the character's own talents on the board, to build on from where you are now.
  local items = { { kind = "button", text = L.TALENT_LOAD_MINE, func = function()
    local link = Talents.MyBuildLink()
    if link then setLink(link) else R2F.Print(L.TALENT_READ_FAILED) end
  end }, { kind = "button", text = L.TALENT_SAVE_CURRENT, func = function() TalentPanel.SaveLoadout() end },
  { kind = "divider" } }
  if #list == 0 then
    items[#items + 1] = { kind = "title", text = L.TALENT_LOADOUT_NONE }
  else
    for _, l in ipairs(list) do
      local label = l.by and L.TALENT_LOADOUT_BY:format(l.name, l.by) or l.name
      items[#items + 1] = { kind = "button", text = L.TALENT_LOADOUT_LOAD:format(label),
                            func = function() setLink(l.body) end }
    end
    items[#items + 1] = { kind = "divider" }
    items[#items + 1] = { kind = "button", text = L.TALENT_LOADOUT_DELETE_MENU,
                          func = function() TalentPanel.DeleteMenu() end }
  end
  UI.ContextMenu(items)
end

-- Our recommended builds for the class on the board (builds.html), grouped Tank / DPS / Healer. A pick
-- puts it on the board; nothing is learned.
function TalentPanel.RecommendedMenu()
  local list = Calc.Recommended(state.class)
  local items = {}
  if #list == 0 then
    items[1] = { kind = "title", text = L.TALENT_RECOMMENDED_NONE }
  else
    local role
    for _, b in ipairs(list) do
      if b.role ~= role then
        role = b.role
        items[#items + 1] = { kind = "title", text = L["TALENT_ROLE_" .. role:upper()] }
      end
      items[#items + 1] = { kind = "button", text = L.TALENT_RECOMMENDED_ITEM:format(b.name, b.level),
                            func = function()
                              setLink(Talents.SITE_URL .. state.class .. "/" .. b.code .. "~" .. Calc.Hash(state.class))
                            end }
    end
  end
  local groupPicks = Calc.GroupPicks(state.class)
  if #groupPicks > 0 then
    items[#items + 1] = { kind = "divider" }
    items[#items + 1] = { kind = "title", text = L.TALENT_GROUP_PICKS }
    for _, g in ipairs(groupPicks) do
      local label = g.by ~= "" and L.TALENT_LOADOUT_BY:format(g.name, g.by) or g.name
      items[#items + 1] = { kind = "button", text = label, func = function()
        setLink(Talents.SITE_URL .. state.class .. "/" .. g.code .. "~" .. Calc.Hash(state.class))
      end }
    end
  end
  UI.ContextMenu(items)
end

function TalentPanel.ShareMenu()
  local body = TalentPanel.CurrentBody()
  if not body or Calc.Total(state.calc) == 0 then R2F.Print(L.TALENT_LOADOUT_NEED_BUILD) return end
  local name = Talents.ClassName(state.class) .. " build"
  for _, l in ipairs(Talents.Loadouts(state.class)) do
    if l.body == body then name = l.name end
  end
  local items = { { kind = "title", text = L.TALENT_SHARE_TITLE },
                  { kind = "button", text = L.TALENT_SHARE_COPY,
                    func = function() R2F.UI.ShowCopy(Talents.SITE_URL .. body, L.TALENT_COPY_HINT) end } }
  for _, ch in ipairs(Talents.CHANNELS) do
    items[#items + 1] = { kind = "button", text = L["TALENT_SHARE_" .. ch],
                          func = function()
                            if Talents.ShareLoadout({ name = name, body = body }, ch) then
                              R2F.Print(L.TALENT_SHARE_SENT:format(name, L["TALENT_SHARE_" .. ch]))
                            else
                              R2F.Print(L.TALENT_SHARE_FAILED)
                            end
                          end }
  end
  UI.ContextMenu(items)
end

-- Test hook: the cell drawn for tree t, tier row, column col.
function TalentPanel.Cell(t, row, col) return cells[t] and cells[t][row] and cells[t][row][col] end

-- Test hook: puts a board on screen WITHOUT the validity checks (the learning-engine tests build boards from a small
-- fixture tree whose tier points and prerequisites don't follow the real rules).
function TalentPanel.SetBoardUnchecked(classId, code)
  local calc = Calc.New(classId)
  if not calc then return end
  local n = 0
  for part in ((code or "") .. "-"):gmatch("([^%-]*)%-") do
    n = n + 1
    local r = calc.ranks[n]
    if r then for k = 1, #r do r[k] = tonumber(part:sub(k, k)) or 0 end end
  end
  Talents.ResetLearn()
  state.class, state.calc = classId, calc
  remember()
  TalentPanel.Refresh()
end
