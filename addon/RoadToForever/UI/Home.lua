-- UI/Home.lua: the Home tab, "what should I do now?".
--
--   [ character plate: class crest · spec and points · level · experience                                  ]
--   [ Train now: spells, cost, icons, next level      ] [ Next talent point: icon, name, level            ]
--   [ Macros: N on bars ]       [ Waypoint: none ]       [ Reminders: N on ]
--   update line / version footer
--
-- No settings here (those are behind the cog) and no cut-off sentences: icons carry the lists, each with its tooltip.
-- Every empty state is a sentence with a button. Cards are clickable as a whole. The gold "relic" frame goes to the
-- card that wants action: training you can pay for, else free talent points, else neither.
--
-- Built into the page frame MainWindow hands it (UI.CONTENT).

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI
local Library, Macros = R2F.Library, R2F.Macros

local Home = {}
R2F.Home = Home

local CLASS_CIRCLES = "Interface\\TargetingFrame\\UI-Classes-Circles"
local QUESTION = "Interface\\Icons\\INV_Misc_QuestionMark"
local PLATE_H = 96
local CARD_Y, CARD_W, CARD_H = -108, 324, 284
local ICONS, ICON, ICON_STEP = 7, 30, 38
local SHORT_Y = -402

local page
local ui = {}
local welcome = false    -- the first-login words, until the page is left

-- "N macros in your library, M on your bars". N = every imported macro, any
-- class (the library is account-wide). M = real macros this addon made
-- (this character's records + account-slot records) that sit on one of
-- this character's action slots, the same test as the book's gold check.
function Home.Counts()
  local inLibrary = Library.Count()
  local onBars, names = 0, Macros.NamesOnBars()
  for id in pairs(Library.AllCreated()) do
    if Macros.OnBars(id, names) then onBars = onBars + 1 end
  end
  return inLibrary, onBars
end

-- How many of this character's on-screen reminders are switched on.
function Home.RemindersOn()
  local n = 0
  for _, def in ipairs(R2F.Reminders.ForPlayer()) do
    if def.module and def.module.Db and def.module.Db().shown then n = n + 1 end
  end
  return n
end

-- "Discipline 33/18/0" from the real talents; nil while they can't be read or nothing is spent.
function Home.SpecLine()
  local trees = R2F.Talents.ReadTrees()
  if not trees then return nil end
  local sums, best, total = {}, 1, 0
  for t, list in ipairs(trees) do
    local n = 0
    for _, x in ipairs(list) do n = n + (x.rank or 0) end
    sums[t], total = n, total + n
    if n > sums[best] then best = t end
  end
  if total == 0 then return nil end
  return L.HOME_SPEC:format(R2F.Talents.TreeName(best), table.concat(sums, "/"))
end

function Home.PlateLine()
  local name = UnitClass("player")
  local level = UnitLevel("player")
  local spec = Home.SpecLine()
  if spec then return L.HOME_PLATE_SPEC:format(name, spec, level) end
  return L.HOME_PLATE:format(name, level)
end

-- share (0 to 1) and the words under the bar.
local function experience()
  local level = UnitLevel("player")
  if level >= R2F.Training.CAP then return 1, L.HOME_XP_CAP end
  local have, full = UnitXP and UnitXP("player"), UnitXPMax and UnitXPMax("player")
  if type(have) ~= "number" or type(full) ~= "number" or full <= 0 then return nil end
  local rested = GetXPExhaustion and GetXPExhaustion()
  local share = math.max(0, math.min(1, have / full))
  local words = L.HOME_XP:format(math.floor(share * 100))
  if type(rested) == "number" and rested > 0 then words = words .. L.HOME_XP_RESTED end
  return share, words
end

local function text(parent, font, x, y, w, role)
  local fs = parent:CreateFontString(nil, "ARTWORK", font)
  fs:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y)
  fs:SetWidth(w)
  fs:SetJustifyH("LEFT")
  if role then R2F.Theme.PaintText(fs, role) end
  return fs
end

local function go(tab, gameplayPage)
  R2F.MainWindow.SelectTab(tab)
  if gameplayPage then R2F.GameplayTab.ShowPage(gameplayPage) end
end

-- A card: one big button with a panel frame (and a relic frame to switch to).
local function card(f, x, y, w, h, onClick)
  local c = CreateFrame("Button", nil, f)
  c:SetSize(w, h)
  c:SetPoint("TOPLEFT", f, "TOPLEFT", x, y)
  c.panel = R2F.Deco.Panel(c, "panel", 0, 0, w, h)
  c.relic = R2F.Deco.Panel(c, "relic", 0, 0, w, h)
  c.relic.show(false)
  c:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
  local hl = c.GetHighlightTexture and c:GetHighlightTexture()
  if hl then R2F.Theme.PaintVertex(hl, "highlight") end
  c:SetScript("OnClick", onClick)
  return c
end

local function setRelic(c, on)
  c.isRelic = on
  c.panel.show(not on)
  c.relic.show(on)
end

-- A spell icon in the slot frame, with its own tooltip. A click does what the card does.
local function spellIcon(parent, x, y, size, onClick)
  local b = CreateFrame("Button", nil, parent)
  b:SetSize(size, size)
  b:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y)
  b.icon = b:CreateTexture(nil, "BORDER")
  b.icon:SetAllPoints()
  local border = b:CreateTexture(nil, "OVERLAY")
  border:SetTexture("Interface\\Buttons\\UI-Quickslot2")
  border:SetSize(size * 1.75, size * 1.75)
  border:SetPoint("CENTER", b.icon, "CENTER", 0, -1)
  R2F.Deco.Slot(b, b.icon, border, size)
  b:SetScript("OnClick", onClick)
  b:SetScript("OnEnter", function(self)
    if not self.tip then return end
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    for i, line in ipairs(self.tip) do
      if i == 1 then GameTooltip:AddLine(line, 1, 1, 1) else GameTooltip:AddLine(line, 1, 0.82, 0, true) end
    end
    GameTooltip:Show()
  end)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
  return b
end

local function iconRow(parent, y, onClick)
  local row = {}
  for i = 1, ICONS do row[i] = spellIcon(parent, 14 + (i - 1) * ICON_STEP, y, ICON, onClick) end
  row.more = text(parent, "R2FBodySmall", 14 + ICONS * ICON_STEP, y - 9, 30, "note")
  return row
end

local function fillRow(row, list)
  for i = 1, ICONS do
    local b, e = row[i], list[i]
    b:SetShown(e ~= nil)
    if e then
      b.icon:SetTexture(e.ic or (e.id and R2F.Training.Icon(e.id)) or QUESTION)
      local tip = { e.r ~= "" and (e.n .. " (" .. e.r .. ")") or e.n, L.TRAIN_TIP_LEVEL:format(e.lvl or 0) }
      if (e.cost or 0) > 0 then
        tip[#tip + 1] = L.TRAIN_TIP_COST .. " " .. (e.estimate and "~" or "") .. R2F.Gameplay.Money(e.cost)
      end
      b.tip, b.entry = tip, e
    end
  end
  row.more:SetText(#list > ICONS and L.HOME_MORE:format(#list - ICONS) or "")
end

local function buildPlate(f)
  local p = card(f, 0, -4, UI.CONTENT.w, PLATE_H, function() go("talents") end)
  ui.plate = p
  -- Codex: a band of your leading spec's painting, faded far enough that the words stay easy to read.
  p.art = p:CreateTexture(nil, "BACKGROUND", nil, -4)
  p.art:SetPoint("TOPLEFT", p, "TOPLEFT", 4, -4)
  p.art:SetSize(UI.CONTENT.w - 8, PLATE_H - 8)
  p.art:Hide()
  -- The left edge in your class colour.
  p.edge = p:CreateTexture(nil, "ARTWORK", nil, 2)
  p.edge:SetPoint("TOPLEFT", p, "TOPLEFT", 4, -4)
  p.edge:SetSize(3, PLATE_H - 8)
  p.edge:Hide()
  p.crest = p:CreateTexture(nil, "ARTWORK")
  p.crest:SetSize(52, 52)
  p.crest:SetPoint("TOPLEFT", p, "TOPLEFT", 16, -22)
  p.line = text(p, "R2FHeadingLarge", 84, -18, 550)
  p.barBack = p:CreateTexture(nil, "ARTWORK")
  p.barBack:SetPoint("TOPLEFT", p, "TOPLEFT", 84, -46)
  p.barBack:SetSize(556, 8)
  R2F.Theme.PaintTex(p.barBack, "edit")
  p.bar = p:CreateTexture(nil, "ARTWORK", nil, 1)
  p.bar:SetPoint("TOPLEFT", p.barBack, "TOPLEFT", 0, 0)
  p.bar:SetSize(1, 8)
  R2F.Theme.PaintTex(p.bar, "accentTex")
  p.xp = text(p, "R2FBodySmall", 84, -62, 550, "note")
  p.welcome = text(p, "R2FBodySmall", 84, -40, 556, "body")
  p.welcome:SetText(L.HOME_WELCOME)
end

local function buildTraining(f)
  local open = function() go("training") end
  local c = card(f, 0, CARD_Y, CARD_W, CARD_H, open)
  ui.train = c
  c.head = text(c, "R2FHeadingLarge", 14, -14, CARD_W - 28)
  c.head:SetText(L.HOME_TRAIN_HEAD)
  c.line = text(c, "R2FBody", 14, -40, CARD_W - 28)
  c.now = iconRow(c, -84, open)
  c.nextLabel = text(c, "R2FBodySmall", 14, -130, CARD_W - 28, "note")
  c.later = iconRow(c, -152, open)
  c.button = UI.Button(c, "secondary", L.HOME_OPEN_TRAINING)
  c.button:SetSize(170, 24)
  c.button:SetPoint("BOTTOMLEFT", c, "BOTTOMLEFT", 14, 16)
  c.button:SetScript("OnClick", open)
end

local function openTalent()
  go("talents")
  if ui.talent.wantsBuild then R2F.TalentPanel.RecommendedMenu() end
end

local function buildTalent(f)
  local c = card(f, CARD_W + 8, CARD_Y, CARD_W, CARD_H, openTalent)
  ui.talent = c
  c.head = text(c, "R2FHeadingLarge", 14, -14, CARD_W - 28)
  c.head:SetText(L.HOME_NEXT_TALENT)
  c.icon = spellIcon(c, 14, -44, 40, openTalent)
  c.name = text(c, "R2FHeading", 68, -48, CARD_W - 82)
  c.at = text(c, "R2FBodySmall", 68, -84, CARD_W - 82, "note")
  c.line = text(c, "R2FBody", 14, -44, CARD_W - 28)
  c.points = text(c, "R2FBody", 14, -130, CARD_W - 28)
  R2F.Theme.PaintText(c.points, "warn")
  c.button = UI.Button(c, "secondary", L.HOME_OPEN_BUILD)
  c.button:SetSize(170, 24)
  c.button:SetPoint("BOTTOMLEFT", c, "BOTTOMLEFT", 14, 16)
  c.button:SetScript("OnClick", openTalent)
end

local function buildShortcuts(f)
  ui.shortcuts = {}
  local specs = {
    { "macros", function() go("macros") end },
    { "waypoint", function() go("gameplay", "arrow") end },
    { "reminders", function() go("gameplay", "icons") end },
  }
  for i, spec in ipairs(specs) do
    local b = UI.Button(f, "secondary")
    b:SetSize(212, 28)
    b:SetPoint("TOPLEFT", f, "TOPLEFT", (i - 1) * 222, SHORT_Y)
    b:SetScript("OnClick", spec[2])
    b.r2fShort = spec[1]
    ui.shortcuts[spec[1]] = b
  end
  local w = ui.shortcuts.waypoint
  w:SetScript("OnEnter", function(self)
    local t = R2F.Nav.Target()
    if not (t and t.label and t.label ~= "") then return end
    GameTooltip:SetOwner(self, "ANCHOR_TOP")
    GameTooltip:AddLine(t.label, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  w:SetScript("OnLeave", function() GameTooltip:Hide() end)
end

-- Reads the TOC's own ## Version / ## Author so the footer can't drift out of
-- sync with a second hardcoded copy. The metadata API moved from a global
-- function to C_AddOns sometime between Classic eras (same kind of API churn
-- already seen with GetBuildInfo()'s return count), so try both
-- and fall back to a plain "no version info" line rather than erroring if
-- this client has neither.
local function addonMetadata(field)
  local fn = (C_AddOns and C_AddOns.GetAddOnMetadata) or GetAddOnMetadata
  if not fn then return nil end
  local ok, value = pcall(fn, "RoadToForever", field)
  if ok then return value end
  return nil
end

-- "Road to Forever v0.93.0 · by ... · site": Home's footer, also on the settings page.
function Home.VersionLine()
  local version, author = addonMetadata("Version"), addonMetadata("Author")
  if version and author then return L.HOME_FOOTER:format(version, author) end
  -- Missing metadata isn't a sign of anything broken (just an older/odd
  -- API surface), so this stays a plain line, not an error state.
  return L.HOME_FOOTER_FALLBACK
end

local function buildFooter(f)
  -- "Update available: 0.65.0" (Version.lua heard of a newer copy from your guild or group), above the footer.
  ui.update = f:CreateFontString(nil, "ARTWORK", "R2FHeadingSmall")
  ui.update:SetPoint("BOTTOMLEFT", 0, 28)
  ui.update:SetWidth(640)
  ui.update:SetJustifyH("LEFT")
  R2F.Theme.PaintText(ui.update, "heading")
  ui.footer = f:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
  ui.footer:SetPoint("BOTTOMLEFT", 0, 10)
  ui.footer:SetWidth(600)
  ui.footer:SetJustifyH("LEFT")
  ui.footer:SetText(Home.VersionLine())
  local hit = CreateFrame("Frame", nil, f)
  hit.r2fFooterHit = true  -- marks this frame for the test harness (find_frames)
  hit:SetAllPoints(ui.footer)
  hit:SetScript("OnEnter", function()
    GameTooltip:SetOwner(hit, "ANCHOR_TOP")
    GameTooltip:AddLine(L.HOME_FOOTER_TIP, nil, nil, nil, true)
    GameTooltip:Show()
  end)
  hit:SetScript("OnLeave", function() GameTooltip:Hide() end)
  ui.footerHit = hit
end

-- Called once by MainWindow with the Home page frame.
function Home.Build(f)
  page = f
  buildPlate(f)
  buildTraining(f)
  buildTalent(f)
  buildShortcuts(f)
  buildFooter(f)
  return page
end

local function refreshPlate()
  local p = ui.plate
  local token = select(2, UnitClass("player"))
  local coords = CLASS_ICON_TCOORDS and token and CLASS_ICON_TCOORDS[token]
  if coords then
    p.crest:SetTexture(CLASS_CIRCLES)
    p.crest:SetTexCoord(unpack(coords))
  else
    p.crest:SetTexture(QUESTION)
    p.crest:SetTexCoord(0, 1, 0, 1)
  end
  local class, tree = R2F.Spec.Own()
  local painted = R2F.Deco.On() and R2F.Spec.Art(p.art, class, tree, true)
  if painted then
    p.art:SetTexCoord(0, 1, 0.12, 0.22)
    p.art:SetAlpha(0.4)
  end
  p.art:SetShown(painted and true or false)
  local cr, cg, cb = R2F.Spec.ClassColor()
  if cr then p.edge:SetColorTexture(cr, cg, cb, 1) end
  p.edge:SetShown(cr ~= nil)
  p.line:SetText(Home.PlateLine())
  local share, words = experience()
  local bar = not welcome and share ~= nil
  p.welcome:SetShown(welcome)
  p.barBack:SetShown(bar)
  p.bar:SetShown(bar and share > 0)
  if bar then p.bar:SetWidth(math.max(1, 556 * share)) end
  p.xp:SetShown(not welcome)
  p.xp:SetText(words or "")
end

-- The training card; returns true when something there can be paid for right now.
local function refreshTraining()
  local c = ui.train
  local level = UnitLevel("player")
  local now, later, nextLevel, known = R2F.Training.Status(level)
  local cost, payable = 0, false
  local money = GetMoney and GetMoney() or 0
  for _, e in ipairs(now) do
    cost = cost + (e.cost or 0)
    if (e.cost or 0) <= money then payable = true end
  end
  if not known then
    c.line:SetText(L.HOME_TRAIN_UNKNOWN)
    now, later, nextLevel = {}, {}, nil
  elseif #now > 0 then
    c.line:SetText((#now == 1 and L.HOME_TRAIN_ONE or L.HOME_TRAIN_COUNT:format(#now)) .. "  \194\183  "
      .. R2F.Gameplay.Money(cost))
  elseif level >= R2F.Training.CAP then
    c.line:SetText(L.HOME_TRAIN_DONE)
  else
    c.line:SetText(L.TRAIN_NOW_NONE)
  end
  fillRow(c.now, now)
  c.nextLabel:SetText(nextLevel and L.HOME_TRAIN_NEXT:format(nextLevel) or "")
  fillRow(c.later, nextLevel and later or {})
  return payable
end

-- The talent card; returns true when free points are waiting.
local function refreshTalent()
  local c = ui.talent
  local np, why = R2F.Talents.NextPoint()
  local free = R2F.Talents.FreePointsInfo()
  c.wantsBuild = why == "none"
  c.icon:SetShown(np ~= nil)
  c.name:SetShown(np ~= nil)
  c.at:SetShown(np ~= nil)
  c.line:SetShown(np == nil)
  if np then
    c.icon.icon:SetTexture(np.icon and ("Interface\\Icons\\" .. np.icon) or QUESTION)
    c.icon.tip = { np.name, L.HOME_TALENT_AT:format(np.level) }
    c.name:SetText(L.HOME_TALENT_NAME:format(np.name, np.rank, np.maxRank))
    c.at:SetText(L.HOME_TALENT_AT:format(np.level))
  else
    c.line:SetText(why == "complete" and L.HOME_TALENT_COMPLETE or why == "unreadable" and L.HOME_TALENT_UNREADABLE
      or why == "differs" and L.HOME_TALENT_DIFFERS or L.HOME_TALENT_PICK)
  end
  local waiting = type(free) == "number" and free > 0
  c.points:SetText(free == nil and L.HOME_POINTS_UNKNOWN
    or waiting and (free == 1 and L.HOME_POINTS_ONE or L.HOME_POINTS:format(free)) or "")
  c.button:SetText(c.wantsBuild and L.BTN_RECOMMENDED_BUILDS or L.HOME_OPEN_BUILD)
  return waiting
end

local function refreshShortcuts()
  local _, onBars = Home.Counts()
  ui.shortcuts.macros:SetText(L.HOME_SHORT_MACROS:format(onBars))
  ui.shortcuts.waypoint:SetText(R2F.Nav.Target() and L.HOME_SHORT_WAYPOINT_SET or L.HOME_SHORT_WAYPOINT_NONE)
  ui.shortcuts.reminders:SetText(L.HOME_SHORT_REMINDERS:format(Home.RemindersOn()))
end

function Home.Refresh()
  if not page or not page:IsVisible() then return end
  refreshPlate()
  local payable = refreshTraining()
  local waiting = refreshTalent()
  setRelic(ui.train, payable)
  setRelic(ui.talent, not payable and waiting)
  refreshShortcuts()
  local newer = R2F.Version.Newer()
  ui.update:SetText(newer and (L.HOME_UPDATE:format(newer) .. "  " .. R2F.Version.URL) or "")
end

-- The first login: the plate greets the player until Home is left.
function Home.Welcome()
  welcome = true
  Home.Refresh()
end

function Home.OnHide()
  welcome = false
end

-- The controls, for the tests.
function Home.Controls() return ui end

-- PLAYER_REGEN_DISABLED / ENABLED.
Home.SetCombat = Home.Refresh

-- UPDATE_MACROS / ACTIONBAR_SLOT_CHANGED: the latter fires once per slot (a
-- bar swap fires dozens), and each redraw reads 120 action slots, so this is
-- throttled to one redraw per 0.2 s like the book's markers. No-op while the
-- Home tab isn't showing.
local pending = false
function Home.RequestRefresh()
  if not page or not page:IsVisible() or pending then return end
  if not (C_Timer and C_Timer.After) then Home.Refresh(); return end
  pending = true
  C_Timer.After(0.2, function() pending = false; Home.Refresh() end)
end
