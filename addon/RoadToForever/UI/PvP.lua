-- UI/PvP.lua: the PvP tab. Four pages, one row of buttons on top:
--   Standing       rank, weekly cap and honor against 25,000, what to do next, and what counted (Honor.lua keeps the numbers)
--   Battlegrounds  one row per battleground: averages and honor an hour
--   Matches        the last matches, filtered by result or battleground
--   Alterac Valley the old reputation counter (AlteracValley.lua), kept for its history
-- Read-only apart from the two counters' own on/off boxes. Mock: docs/plans/honor-tab-mock.html.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI
local Honor = R2F.Honor

local Tab = {}
R2F.PvPTab = Tab

local W = 622                  -- the width every page uses
local PAGES = { "standing", "bg", "matches", "av" }
local PAGE_LABEL = { standing = "HONOR_PAGE_STANDING", bg = "HONOR_PAGE_BG",
  matches = "HONOR_PAGE_MATCHES", av = "HONOR_PAGE_AV" }
local TOP = -40                -- where a page starts below the button row
local BAR_H = 12
local CHANGE_ROWS = 3
local CHANGE_STEP = 16
local BG_ROWS, MATCH_ROWS, ROW_H = 6, 10, 20
-- The art: one sheet of 14 rank insignia (4 x 4 cells), one of 4 battleground sigils (2 x 2). Drawn only with the Codex images.
local RANKS_TEX = "Interface\\AddOns\\RoadToForever\\media\\codex\\pvp_ranks"
local BGS_TEX = "Interface\\AddOns\\RoadToForever\\media\\codex\\pvp_bgs"
local SIGIL_OF = { ["Alterac Valley"] = 0, ["Warsong Gulch"] = 1, ["Arathi Basin"] = 2, ["Darkspear Islands"] = 3 }

local root, pageFrames, pageButtons, current = nil, {}, {}, "standing"
local S = {}                   -- Standing widgets
local B = { rows = {} }        -- Battlegrounds widgets
local M = { rows = {}, filter = "all", bg = nil }
local AVP = { values = {}, labels = {}, rows = {} }

local function text(parent, font, x, y, width, justify)
  local fs = parent:CreateFontString(nil, "ARTWORK", font)
  fs:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y)
  fs:SetWidth(width)
  fs:SetJustifyH(justify or "LEFT")
  return fs
end

local function show(v, suffix)
  if v == nil then return "-" end
  return tostring(v) .. (suffix or "")
end

-- 12345 -> "12,345"
local function thousands(n)
  if n == nil then return "-" end
  local s = tostring(math.floor(n))
  local out = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
  return (out:gsub("^,", ""))
end

local function duration(sec)
  sec = math.max(0, math.floor(sec or 0))
  local d, h, m = math.floor(sec / 86400), math.floor(sec % 86400 / 3600), math.floor(sec % 3600 / 60)
  if d > 0 then return h > 0 and ("%dd %dh"):format(d, h) or ("%dd"):format(d) end
  if h > 0 then return m > 0 and ("%dh %dm"):format(h, m) or ("%dh"):format(h) end
  return ("%dm"):format(m)
end

local function clamp01(v)
  if v ~= v or v < 0 then return 0 end
  return v > 1 and 1 or v
end

local function whenText(t)
  return t and date and date("%d %b %H:%M", t) or ""
end

-- ---------------------------------------------------------------------------
-- A progress bar: label and value above, a hairline track, a fill, a lighter "pending" part, an optional marker line
-- ---------------------------------------------------------------------------

local function makeBar(page, y, x0, w, labelFont)
  local b = { y = y, x0 = x0 or 0, w = w or W }
  b.label = text(page, labelFont or "R2FBody", b.x0, y, b.w - 222)
  R2F.Theme.PaintText(b.label, "heading")
  b.value = text(page, "R2FBody", b.x0 + b.w - 222, y, 222, "RIGHT")
  R2F.Deco.Panel(page, "hairline", b.x0, y - 20, b.w, BAR_H)
  b.fill = page:CreateTexture(nil, "ARTWORK")
  b.fill:SetHeight(BAR_H - 2)
  R2F.Theme.PaintTex(b.fill, "accentTex")
  b.pend = page:CreateTexture(nil, "ARTWORK", nil, 1)
  b.pend:SetHeight(BAR_H - 2)
  R2F.Theme.PaintTex(b.pend, "good")
  b.mark = page:CreateTexture(nil, "OVERLAY")
  b.mark:SetSize(2, BAR_H + 6)
  R2F.Theme.PaintTex(b.mark, "highlight")
  b.markText = text(page, "R2FDimSmall", 0, y - 38, 140, "CENTER")
  b.note = text(page, "R2FDimSmall", b.x0, y - 36, b.w)
  b.page = page
  return b
end

-- frac and pending are 0..1 of the track.
local function setBar(b, frac, pending, mark)
  local inner = b.w - 2
  frac, pending = clamp01(frac), clamp01(pending or 0)
  if frac + pending > 1 then pending = 1 - frac end
  local top = b.y - 21
  b.fill:ClearAllPoints()
  b.fill:SetPoint("TOPLEFT", b.page, "TOPLEFT", b.x0 + 1, top)
  b.fill:SetWidth(math.max(1, inner * frac))
  b.fill:SetShown(frac > 0)
  b.pend:ClearAllPoints()
  b.pend:SetPoint("TOPLEFT", b.page, "TOPLEFT", b.x0 + 1 + inner * frac, top)
  b.pend:SetWidth(math.max(1, inner * pending))
  b.pend:SetShown(pending > 0)
  if mark then
    b.mark:ClearAllPoints()
    b.mark:SetPoint("TOPLEFT", b.page, "TOPLEFT", b.x0 + 1 + inner * clamp01(mark), top + 3)
    b.mark:Show()
    b.markText:ClearAllPoints()
    b.markText:SetPoint("TOPLEFT", b.page, "TOPLEFT", b.x0 + 1 + math.min(inner * clamp01(mark) - 70, b.w - 142), b.y - 36)
    b.markText:SetText(L.HONOR_CAP_MARK)
    b.markText:Show()
  else
    b.mark:Hide()
    b.markText:Hide()
  end
end

local function setIcon(tex, sheet, cols, cell, size)
  tex:SetTexture(sheet)
  local w = 1 / cols
  local col, row = cell % cols, math.floor(cell / cols)
  tex:SetTexCoord(col * w, (col + 1) * w, row * w, (row + 1) * w)
  tex:SetSize(size, size)
end

-- ---------------------------------------------------------------------------
-- Standing
-- ---------------------------------------------------------------------------

local function causeName(cause)
  if cause == "kill" then return L.HONOR_CAUSE_KILL end
  if cause == "other" or cause == nil then return L.HONOR_CAUSE_OTHER end
  return cause
end

local function changeLine(ch)
  if ch.kind == "left" then
    return L.HONOR_C_LEFT:format(ch.cause, thousands(ch.amount), thousands(ch.extra and ch.extra.rp or 0))
  end
  if ch.kind == "match" then
    local rp = ch.extra and ch.extra.rp or 0
    if rp == 0 then return L.HONOR_C_NORP:format(ch.cause, thousands(ch.amount)) end
    return ((ch.extra and ch.extra.won) and L.HONOR_C_WON or L.HONOR_C_LOST):format(ch.cause, thousands(ch.amount), thousands(rp))
  end
  return (ch.kind == "rp" and L.HONOR_C_RP or L.HONOR_C_HONOR):format(thousands(ch.amount), causeName(ch.cause))
end

local function refreshStanding()
  local s = Honor.Summary()
  local on = R2F.Gameplay.IsOn("pvpcount") and true or false
  if S.box.SetChecked then S.box:SetChecked(on) end
  local title, detail = Honor.NextParts(s)
  S.nextTitle:SetText(on and title or L.HONOR_OFF_HINT)
  S.nextDetail:SetText(on and detail or "")
  -- one line sits in the middle of the box, two lines fill it
  S.nextTitle:ClearAllPoints()
  S.nextTitle:SetPoint("TOPLEFT", S.nextTitle:GetParent(), "TOPLEFT", 72, (on and detail ~= "") and -97 or -108)

  -- the rank insignia (Codex images only), the rank in words and its bar
  local art = R2F.Deco.On()
  S.crest:SetShown(art and s.rank ~= nil and s.rank >= 1)
  if s.rank and s.rank >= 1 then setIcon(S.crest, RANKS_TEX, 4, math.min(s.rank, 14) - 1, 64) end

  local w = s.weekly
  local pend = (w and w.done) and w.rp or 0
  local bar = S.rankBar
  if s.rank then
    S.rankTitle:SetText(L.HONOR_RANK:format(s.rank))
    if s.rank >= (s.maxRank or 14) then
      S.rankGo:SetText("")
      bar.note:SetText(thousands(s.points))
      setBar(bar, 1, 0)
      S.rankHint:SetText("")
    else
      local need = s.need or 0
      S.rankGo:SetText(L.HONOR_RANK_TO_GO:format(thousands(s.toNext), s.rank + 1))
      bar.note:SetText(("%s / %s"):format(thousands(s.into), thousands(need)))
      setBar(bar, need > 0 and (s.into or 0) / need or 0, need > 0 and pend / need or 0)
      S.rankHint:SetText(pend > 0 and L.HONOR_RANK_PENDING or "")
    end
  else
    S.rankTitle:SetText("")
    S.rankGo:SetText(L.HONOR_NODATA)
    bar.note:SetText("")
    S.rankHint:SetText("")
    setBar(bar, 0, 0)
  end

  if s.capPoints then
    S.cap.label:SetText(L.HONOR_BAR_CAP:format(s.week or 0, s.capRank or 0))
    S.cap.value:SetText(("%s / %s total (%d%%)"):format(thousands(s.points), thousands(s.capPoints),
      math.floor(s.points * 100 / s.capPoints)))
    setBar(S.cap, s.points / s.capPoints, pend / s.capPoints)
    local reset = s.resetIn and duration(s.resetIn) or "-"
    S.cap.note:SetText(s.room > 0 and L.HONOR_ROOM:format(thousands(s.room), reset) or L.HONOR_ROOM_NONE:format(reset))
  else
    S.cap.label:SetText("")
    S.cap.value:SetText("")
    setBar(S.cap, 0, 0)
    S.cap.note:SetText("")
  end

  if s.top then
    S.top.label:SetText(s.opensWeek and L.HONOR_BAR_TOP_WEEK:format(14, s.opensWeek) or L.HONOR_BAR_TOP:format(14))
    S.top.value:SetText(("%s / %s (%d%%)"):format(thousands(s.points), thousands(s.top), math.floor(s.points * 100 / s.top)))
    setBar(S.top, s.points / s.top, 0, s.capPoints and s.capPoints / s.top or nil)
    local left = s.top - s.points - pend
    if left <= 0 then
      S.top.note:SetText("")
    elseif s.perMatchRp and s.perMatchRp > 0 then
      S.top.note:SetText(L.HONOR_ETA:format(math.ceil(left / s.perMatchRp), s.perMatchRp))
    else
      S.top.note:SetText(L.HONOR_ETA_NONE)
    end
  else
    S.top.label:SetText("")
    S.top.value:SetText("")
    setBar(S.top, 0, 0)
    S.top.note:SetText("")
  end

  -- the four cards
  S.cards.honor.value:SetText(thousands(s.honor))
  S.cards.honor.sub:SetText(L.HONOR_CARD_HONOR_SUB:format(thousands(s.honorMax)))
  S.cards.today.value:SetText("+" .. thousands(s.todayHonor))
  S.cards.today.sub:SetText(L.HONOR_CARD_TODAY_SUB:format(thousands(s.todayRp)))
  S.cards.week.value:SetText("+" .. thousands(s.weekHonor))
  S.cards.week.sub:SetText(L.HONOR_CARD_WEEK_SUB:format(thousands(s.weekRp)))
  S.cards.kills.value:SetText(thousands(s.kills))

  local c = s.current
  if c then
    S.live:SetText(L.HONOR_LIVE:format(c.killHonor + c.objHonor + c.bonusHonor + c.otherHonor, c.hkEvents))
  else
    S.live:SetText("")
  end

  local changes = R2F.Library.cdb.honor.changes
  S.none:SetShown(#changes == 0)
  for i = 1, CHANGE_ROWS do
    local ch, row = changes[i], S.changes[i]
    row.text:SetText(ch and changeLine(ch) or "")
    row.when:SetText(ch and whenText(ch.when) or "")
    if ch then
      local role = "body"
      if ch.kind == "match" and ch.extra then
        role = ch.extra.rp == 0 and "warn" or (ch.extra.won and "good" or "bad")
      end
      R2F.Theme.PaintText(row.text, role)
    end
  end
end

local function buildStanding(p)
  -- the rank: crest, name in big type, points to go, the bar
  S.crest = p:CreateTexture(nil, "ARTWORK")
  S.crest:SetPoint("TOPLEFT", p, "TOPLEFT", 0, -2)
  S.crest:Hide()
  S.rankTitle = text(p, "R2FRank", 76, -2, 300)
  S.rankGo = text(p, "R2FBody", 340, -14, 282, "RIGHT")
  S.rankBar = makeBar(p, -24, 76, W - 76, "R2FBody")
  S.rankBar.label:SetText("")
  S.rankBar.value:SetText("")
  S.rankBar.note:SetWidth(200)
  S.rankHint = text(p, "R2FDimSmall", 340, -60, 282, "RIGHT")
  R2F.Theme.PaintText(S.rankHint, "good")

  -- the one thing to do next, in the relic frame
  R2F.Deco.Panel(p, "relic", 0, -88, W, 58)
  local tag = text(p, "R2FHeadingSmall", 14, -110, 56)
  tag:SetText(L.HONOR_NEXT)
  S.nextTitle = text(p, "R2FStat", 72, -97, W - 90)
  S.nextDetail = text(p, "R2FBody", 72, -119, W - 90)
  R2F.Theme.PaintText(S.nextDetail, "good")

  S.cap = makeBar(p, -164)
  S.top = makeBar(p, -218)
  S.top.note:SetWidth(380)

  S.cards = {}
  local keys = { { "honor", L.HONOR_CARD_HONOR }, { "today", L.HONOR_CARD_TODAY }, { "week", L.HONOR_CARD_WEEK },
                 { "kills", L.HONOR_CARD_KILLS } }
  for i, def in ipairs(keys) do
    local x = (i - 1) * 158
    R2F.Deco.Panel(p, "hairline", x, -276, 148, 66)
    local card = {}
    text(p, "R2FDimSmall", x + 8, -282, 132):SetText(def[2])
    card.value = text(p, "R2FStatBig", x + 8, -296, 132)
    card.sub = text(p, "R2FDimSmall", x + 8, -324, 132)
    S.cards[def[1]] = card
  end
  S.cards.kills.sub:SetText(L.HONOR_CARD_KILLS_SUB)

  local head = text(p, "R2FHeadingSmall", 0, -352, 180)
  head:SetText(L.HONOR_CHANGES)
  S.live = text(p, "R2FBody", 190, -352, W - 190, "RIGHT")
  R2F.Theme.PaintText(S.live, "heading")
  S.none = text(p, "R2FDim", 0, -372, W)
  S.none:SetText(L.HONOR_CHANGES_NONE)
  S.changes = {}
  for i = 1, CHANGE_ROWS do
    local y = -372 - (i - 1) * CHANGE_STEP
    S.changes[i] = { text = text(p, "R2FBody", 0, y, 470), when = text(p, "R2FDimSmall", 480, y, 142, "RIGHT") }
  end
end

-- ---------------------------------------------------------------------------
-- Battlegrounds
-- ---------------------------------------------------------------------------

local BG_COLS = { { "BG", 28, 150 }, { "MATCHES", 180, 50, "RIGHT" }, { "RATE", 234, 54, "RIGHT" },
                  { "WINHONOR", 292, 70, "RIGHT" }, { "LOSSHONOR", 366, 70, "RIGHT" }, { "WINRP", 436, 54, "RIGHT" },
                  { "LOSSRP", 494, 54, "RIGHT" }, { "PERHOUR", 548, 74, "RIGHT" } }

local function setSigil(tex, name, size)
  local cell = SIGIL_OF[name or ""]
  if cell and R2F.Deco.On() then
    setIcon(tex, BGS_TEX, 2, cell, size)
    tex:Show()
  else
    tex:Hide()
  end
end

local function refreshBG()
  local rows = Honor.BGRows()
  B.none:SetShown(#rows == 0)
  B.note:SetShown(#rows > 0)
  for i = 1, BG_ROWS do
    local r, row = rows[i], B.rows[i]
    row:SetShown(r ~= nil)
    if r then
      row.key = r.key
      row.sigil:Hide()
      setSigil(row.sigil, r.name, 20)
      row.BG:SetText(r.name .. (r.best and " *" or ""))
      row.MATCHES:SetText(show(r.matches))
      row.RATE:SetText(show(r.rate, "%"))
      row.WINHONOR:SetText(show(r.winHonor))
      row.LOSSHONOR:SetText(show(r.lossHonor))
      row.WINRP:SetText(show(r.winRp))
      row.LOSSRP:SetText(show(r.lossRp))
      row.PERHOUR:SetText(r.enough and show(r.perHour) or "-")
      for _, col in ipairs(BG_COLS) do
        R2F.Theme.PaintText(row[col[1]], r.enough and (r.best and "heading" or "body") or "dim")
      end
    end
  end
  local last = math.min(#rows, BG_ROWS)
  local base = -46 - math.max(last, 1) * (ROW_H + 4) - 4
  B.note:ClearAllPoints()
  B.note:SetPoint("TOPLEFT", B.page, "TOPLEFT", 0, base)
  B.bestHead:ClearAllPoints()
  B.bestHead:SetPoint("TOPLEFT", B.page, "TOPLEFT", 0, base - 30)
  B.honor:ClearAllPoints()
  B.honor:SetPoint("TOPLEFT", B.page, "TOPLEFT", 0, base - 54)
  B.rp:ClearAllPoints()
  B.rp:SetPoint("TOPLEFT", B.page, "TOPLEFT", 0, base - 76)
  local best = rows[1]
  if best and best.best then
    B.honor:SetText(L.HONOR_BEST_HONOR:format(best.name, best.perHour))
  else
    B.honor:SetText(L.HONOR_BEST_HONOR_NONE)
  end
  local weekly, topRp, topName = Honor.Weekly(), 0, nil
  for _, r in ipairs(rows) do
    if r.winRp and r.winRp > topRp then topRp, topName = r.winRp, r.name end
  end
  if weekly and weekly.rp > 0 and topRp > 0 and weekly.rp > topRp then
    B.rp:SetText(L.HONOR_BEST_RP_WEEKLY:format(weekly.title, weekly.rp, topRp))
  elseif weekly and weekly.rp > 0 and topRp == 0 then
    B.rp:SetText(L.HONOR_BEST_RP_QUEST:format(weekly.title, weekly.rp))
  elseif topName then
    B.rp:SetText(L.HONOR_BEST_RP:format(topName, topRp))
  else
    B.rp:SetText(L.HONOR_BEST_RP_NONE)
  end
end

local function buildBG(p)
  local head = text(p, "R2FHeadingSmall", 0, -2, 300)
  head:SetText(L.HONOR_BG_HEAD)
  for _, col in ipairs(BG_COLS) do
    text(p, "R2FDimSmall", col[2], -26, col[3], col[4]):SetText(L["HONOR_COL_" .. col[1]])
  end
  for i = 1, BG_ROWS do
    local row = CreateFrame("Button", nil, p)
    row:SetSize(W, ROW_H + 2)
    row:SetPoint("TOPLEFT", p, "TOPLEFT", 0, -46 - (i - 1) * (ROW_H + 4))
    row.sigil = row:CreateTexture(nil, "ARTWORK")
    row.sigil:SetPoint("TOPLEFT", row, "TOPLEFT", 0, 0)
    row.sigil:Hide()
    for _, col in ipairs(BG_COLS) do
      row[col[1]] = text(row, "R2FBody", col[2], -2, col[3], col[4])
    end
    row:SetScript("OnClick", function(self)
      M.bg = self.key
      Tab.ShowPage("matches")
    end)
    B.rows[i] = row
  end
  B.none = text(p, "R2FDim", 0, -46, W)
  B.none:SetText(L.HONOR_BG_NONE)
  B.note = text(p, "R2FDimSmall", 0, -46 - BG_ROWS * (ROW_H + 4) - 4, W)
  B.note:SetText(L.HONOR_BG_NOTE:format(Honor.MIN_MATCHES))
  B.page = p
  B.bestHead = text(p, "R2FHeadingSmall", 0, -224, 300)
  B.bestHead:SetText(L.HONOR_BEST_HEAD)
  B.honor = text(p, "R2FBody", 0, -248, W)
  B.rp = text(p, "R2FBody", 0, -270, W)
end

-- ---------------------------------------------------------------------------
-- Matches
-- ---------------------------------------------------------------------------

local M_COLS = { { "WHEN", 0, 106 }, { "BG", 112, 130 }, { "RESULT", 246, 44 }, { "HONOR", 294, 62, "RIGHT" },
                 { "RP", 360, 60, "RIGHT" }, { "TIME", 424, 56, "RIGHT" }, { "KB", 484, 40, "RIGHT" },
                 { "HK", 528, 40, "RIGHT" }, { "DEATHS", 572, 50, "RIGHT" } }

local function refreshMatches()
  local log = R2F.Library.cdb.honor.log
  local shown = {}
  for _, m in ipairs(log) do
    local keep = true
    if M.filter == "won" and not m.won then keep = false end
    if M.filter == "lost" and m.won then keep = false end
    if M.bg and tostring(m.bg or m.name or "?") ~= M.bg then keep = false end
    if keep then shown[#shown + 1] = m end
  end
  M.empty:SetShown(#shown == 0)
  for key, btn in pairs(M.pills) do Tab.SetSegment(btn, key == M.filter) end
  local name
  for _, r in ipairs(Honor.BGRows()) do if r.key == M.bg then name = r.name end end
  M.chip:SetShown(M.bg ~= nil)
  if M.bg then M.chip:SetText(L.HONOR_FILTER_BG:format(name or M.bg)) end
  for i = 1, MATCH_ROWS do
    local m, row = shown[i], M.rows[i]
    row.WHEN:SetText(m and whenText(m.when) or "")
    row.BG:SetText(m and (m.name or "-") or "")
    row.RESULT:SetText(m and (m.won and L.PVP_WON or L.PVP_LOST) or "")
    if m then R2F.Theme.PaintText(row.RESULT, m.won and "good" or "bad") end
    row.HONOR:SetText(m and show(m.honor) or "")
    row.RP:SetText(m and show(m.rp) or "")
    row.TIME:SetText(m and (m.secs and L.PVP_MINUTES:format(math.floor(m.secs / 60 + 0.5)) or "-") or "")
    row.KB:SetText(m and show(m.kb) or "")
    row.HK:SetText(m and show(m.hks) or "")
    row.DEATHS:SetText(m and show(m.deaths) or "")
  end
end

function Tab.SetSegment(btn, on)
  if R2F.Deco and R2F.Deco.SetSelected then R2F.Deco.SetSelected(btn, on) end
end

local function buildMatches(p)
  local head = text(p, "R2FHeadingSmall", 0, -2, 300)
  head:SetText(L.HONOR_MATCHES_HEAD)
  M.pills = {}
  for i, key in ipairs({ "all", "won", "lost" }) do
    local b = UI.Button(p, "segment", L["HONOR_FILTER_" .. key:upper()])
    b:SetSize(64, 22)
    b:SetPoint("TOPLEFT", p, "TOPLEFT", (i - 1) * 68, -24)
    b:SetScript("OnClick", function()
      M.filter = key
      Tab.Refresh()
    end)
    M.pills[key] = b
  end
  M.chip = UI.Button(p, "secondary", "")
  M.chip:SetSize(240, 22)
  M.chip:SetPoint("TOPLEFT", p, "TOPLEFT", 220, -24)
  M.chip:SetScript("OnClick", function()
    M.bg = nil
    Tab.Refresh()
  end)
  M.chip:Hide()
  for _, c in ipairs(M_COLS) do
    text(p, "R2FDimSmall", c[2], -56, c[3], c[4]):SetText(L["HONOR_COL_" .. c[1]])
  end
  for i = 1, MATCH_ROWS do
    local row = {}
    for _, c in ipairs(M_COLS) do
      row[c[1]] = text(p, "R2FBody", c[2], -76 - (i - 1) * ROW_H, c[3], c[4])
    end
    M.rows[i] = row
  end
  M.empty = text(p, "R2FDim", 0, -76, W)
  M.empty:SetText(L.HONOR_MATCHES_NONE)
end

-- ---------------------------------------------------------------------------
-- Alterac Valley (the old counter)
-- ---------------------------------------------------------------------------

local AV_LEFT = { "MATCHES", "WINS", "LOSSES", "RATE", "GAINED" }
local AV_RIGHT = { "WINAVG", "LOSSAVG", "REP", "LEFT", "MATCHESLEFT" }
local AV_EXALTED = { LEFT = true, MATCHESLEFT = true }   -- hidden once there is nothing left to earn
local AV_COLS = { { "WHEN", 0, 130 }, { "RESULT", 136, 60 }, { "REP", 200, 90 }, { "TIME", 296, 90 },
                  { "KB", 390, 80 }, { "HK", 474, 80 }, { "DEATHS", 558, 60 } }

local function refreshAV()
  local s = R2F.AlteracValley.Stats()
  local on = R2F.Gameplay.IsOn("avcount") and true or false
  if AVP.box.SetChecked then AVP.box:SetChecked(on) end
  AVP.off:SetShown(not on)
  local v = AVP.values
  v.MATCHES:SetText(show(s.total))
  v.WINS:SetText(show(s.wins))
  v.LOSSES:SetText(show(s.losses))
  v.RATE:SetText(show(s.rate, "%"))
  v.GAINED:SetText(show(s.gained))
  v.WINAVG:SetText(show(s.winAvg))
  v.LOSSAVG:SetText(show(s.lossAvg))
  v.REP:SetText(show(s.rep))
  v.LEFT:SetText(show(s.left))
  v.MATCHESLEFT:SetText(show(s.matchesLeft))
  local done = s.left == 0
  for key in pairs(AV_EXALTED) do
    v[key]:SetShown(not done)
    AVP.labels[key]:SetShown(not done)
  end
  AVP.empty:SetShown(#s.log == 0)
  for i = 1, 10 do
    local m, row = s.log[i], AVP.rows[i]
    row.WHEN:SetText(m and date and date("%d %b %H:%M", m.when) or "")
    row.RESULT:SetText(m and (m.won and L.PVP_WON or L.PVP_LOST) or "")
    if m then R2F.Theme.PaintText(row.RESULT, m.won and "good" or "bad") end
    row.REP:SetText(m and ((m.rep or 0) > 0 and show(m.rep) or "-") or "")
    row.TIME:SetText(m and (m.secs and L.PVP_MINUTES:format(math.floor(m.secs / 60 + 0.5)) or "-") or "")
    row.KB:SetText(m and show(m.kills) or "")
    row.HK:SetText(m and show(m.hks) or "")
    row.DEATHS:SetText(m and show(m.deaths) or "")
  end
end

local function buildAV(p)
  local head = text(p, "R2FHeading", 0, -2, 300)
  head:SetText(L.PVP_HEAD)
  AVP.box = UI.CheckButton(p, L.PVP_COUNT)
  AVP.box:SetPoint("TOPLEFT", p, "TOPLEFT", 0, -26)
  AVP.box:SetScript("OnClick", function()
    R2F.Gameplay.SetOn("avcount", not R2F.Gameplay.IsOn("avcount"))
    Tab.Refresh()
  end)
  AVP.off = text(p, "R2FDim", 0, -52, W)
  AVP.off:SetText(L.PVP_OFF)
  for col, keys in ipairs({ AV_LEFT, AV_RIGHT }) do
    local x = col == 1 and 0 or 320
    for i, key in ipairs(keys) do
      local y = -76 - (i - 1) * 22
      AVP.labels[key] = text(p, "R2FBody", x, y, 190)
      AVP.labels[key]:SetText(L["PVP_" .. key])
      AVP.values[key] = text(p, "R2FStat", x + 194, y, 90, "RIGHT")
    end
  end
  text(p, "R2FHeadingSmall", 0, -200, 300):SetText(L.PVP_RECENT)
  for _, c in ipairs(AV_COLS) do
    text(p, "R2FDimSmall", c[2], -224, c[3]):SetText(L["PVP_COL_" .. c[1]])
  end
  for i = 1, 10 do
    AVP.rows[i] = {}
    for _, c in ipairs(AV_COLS) do
      AVP.rows[i][c[1]] = text(p, "R2FBody", c[2], -244 - (i - 1) * 18, c[3])
    end
  end
  AVP.empty = text(p, "R2FDim", 0, -244, W)
  AVP.empty:SetText(L.PVP_NONE)
end

-- ---------------------------------------------------------------------------
-- The tab
-- ---------------------------------------------------------------------------

local REFRESH = { standing = refreshStanding, bg = refreshBG, matches = refreshMatches, av = refreshAV }

function Tab.Refresh()
  if not root then return end
  REFRESH[current]()
end

function Tab.ShowPage(key)
  if not pageFrames[key] then return end
  current = key
  for _, k in ipairs(PAGES) do
    pageFrames[k]:SetShown(k == key)
    Tab.SetSegment(pageButtons[k], k == key)
  end
  S.box:SetShown(key == "standing")
  Tab.Refresh()
end

function Tab.CurrentPage()
  return current
end

function Tab.Build(f)
  if root then return end
  root = f
  local x = 0
  for _, key in ipairs(PAGES) do
    local b = UI.Button(f, "segment", L[PAGE_LABEL[key]])
    b:SetSize(key == "bg" and 130 or 116, 24)
    b:SetPoint("TOPLEFT", f, "TOPLEFT", x, -8)
    b:SetScript("OnClick", function() Tab.ShowPage(key) end)
    x = x + (key == "bg" and 134 or 120)
    pageButtons[key] = b
    local p = CreateFrame("Frame", nil, f)
    p:SetSize(W, 430)
    p:SetPoint("TOPLEFT", f, "TOPLEFT", 0, TOP - 4)
    p:Hide()
    pageFrames[key] = p
  end
  S.box = UI.CheckButton(f, L.HONOR_TRACKING)
  S.box:SetPoint("TOPRIGHT", f, "TOPRIGHT", -56, -8)
  S.box:SetScript("OnClick", function()
    R2F.Gameplay.SetOn("pvpcount", not R2F.Gameplay.IsOn("pvpcount"))
    Tab.Refresh()
  end)
  buildStanding(pageFrames.standing)
  buildBG(pageFrames.bg)
  buildMatches(pageFrames.matches)
  buildAV(pageFrames.av)
  Tab.ShowPage("standing")
end
