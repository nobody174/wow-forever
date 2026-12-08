-- UI/Training.lua: the Training tab.
--
-- Everything your class trainer teaches next, up to level 60, as one list: a slot with the spell's icon, its name and rank,
-- the level it needs and its cost, right-aligned. A header plate says what can be trained now and what it costs against
-- what you carry. Blocks: "Train now" (your level allows it), "Next level" and "Later" (every further level, folded away
-- until opened). The heading of the block you are in stays pinned at the top while you scroll. A spell you do not want
-- (a talent-only spell, say) can be hidden per character; it leaves Home and the minimap counts too, and a toggle at the
-- bottom shows the hidden ones again.
--
-- The data is Training.lua's: what each visit to the class trainer saved (R2FCharDB.training). Read-only apart from the
-- hide list: our own frames and our own tooltip, no game call.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI

local Tab = {}
R2F.TrainingTab = Tab

local ROW_H, HEAD_H, GAP = 38, 22, 8
local VIEW_W, VIEW_H = 622, 404
local ICON_FALLBACK = "Interface\\Icons\\INV_Misc_QuestionMark"
local COIN = {
  g = "|TInterface\\MoneyFrame\\UI-GoldIcon:12:12:2:0|t",
  s = "|TInterface\\MoneyFrame\\UI-SilverIcon:12:12:2:0|t",
  c = "|TInterface\\MoneyFrame\\UI-CopperIcon:12:12:2:0|t",
}

local page, scroll, content, note, empty, plate, headLeft, headRight, sticky, laterBtn, hiddenBtn, hideAllBtn
local slots, heads = {}, {}
local blockTops = {}            -- { top = offset of a heading from the top of the content, title = its text }
local state = { laterOpen = false, showHidden = false }

-- "2 [gold] 9 [silver] 78 [copper]": the amount with the game's coin icons.
local function coins(copper)
  copper = math.floor(tonumber(copper) or 0)
  local g, s, c = math.floor(copper / 10000), math.floor(copper / 100) % 100, copper % 100
  local out = {}
  if g > 0 then out[#out + 1] = g .. COIN.g end
  if s > 0 then out[#out + 1] = s .. COIN.s end
  if c > 0 or #out == 0 then out[#out + 1] = c .. COIN.c end
  return table.concat(out, " ")
end
Tab.Coins = coins

local function showTip(self)
  local e = self.entry
  if not e then return end
  GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
  local usedGame = false
  if e.id and GameTooltip.SetSpellByID then usedGame = pcall(GameTooltip.SetSpellByID, GameTooltip, e.id) end
  -- An id the client does not know leaves the tooltip empty: fall back to the saved text or the name.
  if usedGame and GameTooltip.NumLines and GameTooltip:NumLines() == 0 then usedGame = false end
  if usedGame then
    if (e.cost or 0) > 0 then
      GameTooltip:AddLine(L.TRAIN_TIP_COST .. " " .. (e.estimate and "~" or "") .. R2F.Gameplay.Money(e.cost), 1, 1, 1)
    end
  elseif type(e.tip) == "table" and #e.tip > 0 then
    for k, line in ipairs(e.tip) do
      local long = #line.l > 40
      local r, g, b = 1, 1, 1
      if k > 1 and long then r, g, b = 1, 0.82, 0 end
      if line.r then
        GameTooltip:AddDoubleLine(line.l, line.r, r, g, b, 1, 1, 1)
      else
        GameTooltip:AddLine(line.l, r, g, b, long)
      end
    end
  else
    GameTooltip:AddLine(e.r ~= "" and (e.n .. " (" .. e.r .. ")") or e.n, 1, 1, 1)
    if (e.cost or 0) > 0 then GameTooltip:AddLine(L.TRAIN_TIP_COST .. " " .. R2F.Gameplay.Money(e.cost), 1, 1, 1) end
  end
  if e.estimate and (e.cost or 0) > 0 then GameTooltip:AddLine(L.TRAIN_TIP_ESTIMATE, 0.7, 0.7, 0.7, true) end
  if e.quest then GameTooltip:AddLine(L.TRAIN_TIP_QUEST, 0.7, 0.7, 0.7, true) end
  if (e.lvl or 0) > UnitLevel("player") then
    GameTooltip:AddLine(L.TRAIN_TIP_LEVEL:format(e.lvl), 1, 0.2, 0.2)
  end
  GameTooltip:Show()
end

local function slot(i)
  if slots[i] then return slots[i] end
  local b = CreateFrame("Button", nil, content)
  b:SetSize(VIEW_W - 6, ROW_H)
  b:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
  local hl = b.GetHighlightTexture and b:GetHighlightTexture()
  if hl then R2F.Theme.PaintVertex(hl, "highlight") end
  b.icon = b:CreateTexture(nil, "BORDER")
  b.icon:SetSize(30, 30)
  b.icon:SetPoint("LEFT", 12, 0)
  -- The spellbook's own slot frame around the icon.
  local border = b:CreateTexture(nil, "OVERLAY")
  border:SetTexture("Interface\\Buttons\\UI-Quickslot2")
  border:SetSize(52, 52)
  border:SetPoint("CENTER", b.icon, "CENTER", 0, -1)
  R2F.Deco.Slot(b, b.icon, border, 30)
  b.name = b:CreateFontString(nil, "ARTWORK", "R2FBody")
  b.name:SetPoint("LEFT", b.icon, "RIGHT", 12, 0)
  b.name:SetWidth(310)
  b.name:SetJustifyH("LEFT")
  b.level = b:CreateFontString(nil, "ARTWORK", "R2FDim")
  b.level:SetPoint("LEFT", b.icon, "RIGHT", 330, 0)
  b.level:SetWidth(80)
  b.level:SetJustifyH("LEFT")
  b.cost = b:CreateFontString(nil, "ARTWORK", "R2FBody")
  b.cost:SetPoint("RIGHT", b, "RIGHT", -40, 0)
  b.cost:SetWidth(150)
  b.cost:SetJustifyH("RIGHT")
  -- Hide (or show again) this spell.
  b.hide = UI.Button(b, "secondary", "x")
  b.hide:SetSize(24, 20)
  b.hide:SetPoint("RIGHT", b, "RIGHT", -6, 0)
  b.hide:SetScript("OnClick", function()
    local e = b.entry
    if not e then return end
    R2F.Training.SetHidden(e, not e.hidden)
    if R2F.Home and R2F.Home.Refresh then R2F.Home.Refresh() end
    Tab.Refresh()
  end)
  b.hide:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:AddLine(b.entry and b.entry.hidden and L.TRAIN_SHOW_TIP or L.TRAIN_HIDE_TIP, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  b.hide:SetScript("OnLeave", function() GameTooltip:Hide() end)
  b:SetScript("OnEnter", showTip)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
  slots[i] = b
  return b
end

local function head(i)
  if heads[i] then return heads[i] end
  local fs = content:CreateFontString(nil, "ARTWORK", "R2FHeadingSmall")
  R2F.Theme.PaintText(fs, "group")
  heads[i] = fs
  return fs
end

-- The pinned heading: the last heading above the top edge of the view; nothing while the list is at its top.
local function pinnedTitle()
  local at = scroll:GetVerticalScroll() or 0
  local title
  if at > 1 then
    for _, h in ipairs(blockTops) do
      if h.top < at then title = h.title end
    end
  end
  return title
end
function Tab.PinnedTitle() return pinnedTitle() end

local function updateSticky()
  if not sticky then return end
  local title = pinnedTitle()
  sticky:SetShown(title ~= nil)
  if title then sticky.text:SetText(title) end
end

-- Lay the blocks out; returns the content height used.
local function layout(blocks, level)
  local si, hi, y = 0, 0, -4
  blockTops = {}
  laterBtn:Hide()
  for _, block in ipairs(blocks) do
    if block.fold then
      -- "Later": one clickable heading; its levels follow only while it is open.
      laterBtn:ClearAllPoints()
      laterBtn:SetPoint("TOPLEFT", content, "TOPLEFT", 6, y)
      laterBtn.text:SetText((state.laterOpen and "- " or "+ ") .. block.title)
      laterBtn:Show()
      blockTops[#blockTops + 1] = { top = -y, title = block.title }
      y = y - HEAD_H
    else
      hi = hi + 1
      local h = head(hi)
      h:ClearAllPoints()
      h:SetPoint("TOPLEFT", content, "TOPLEFT", 6, y)
      h:SetText(block.title)
      h:Show()
      blockTops[#blockTops + 1] = { top = -y, title = block.title }
      y = y - HEAD_H
      for _, e in ipairs(block.list) do
        si = si + 1
        local b = slot(si)
        b:ClearAllPoints()
        b:SetPoint("TOPLEFT", content, "TOPLEFT", 0, y)
        b.entry = e
        b.icon:SetTexture(e.ic or (e.id and R2F.Training.Icon(e.id)) or ICON_FALLBACK)
        local trainable = (e.lvl or 0) <= level and not e.hidden
        b.name:SetText(e.r ~= "" and (e.n .. " |cff9d9d9d(" .. e.r .. ")|r") or e.n)
        b.name:SetFontObject(trainable and "R2FHeading" or "R2FDim")
        b.level:SetText((e.lvl or 0) > level and L.TRAIN_PAGE_LEVEL:format(e.lvl or 0) or "")
        b.cost:SetText(e.quest and L.TRAIN_QUEST or (e.cost or 0) > 0 and ((e.estimate and "~" or "") .. coins(e.cost)) or "")
        b.icon:SetDesaturated(not trainable)
        b.hide:SetText(e.hidden and "+" or "x")
        b:Show()
        y = y - ROW_H
      end
    end
    y = y - GAP
  end
  for k = si + 1, #slots do slots[k]:Hide() slots[k].entry = nil end
  for k = hi + 1, #heads do heads[k]:Hide() end
  return -y + 4
end

-- The header plate: what can be trained now, its cost, and the money you have.
local function updateHeader(now)
  if not page then return end
  now = now or {}
  local n, cost = 0, 0
  for _, e in ipairs(now) do
    if not e.hidden and not e.quest then n = n + 1 cost = cost + (e.cost or 0) end
  end
  local have = (GetMoney and GetMoney()) or 0
  if n == 0 then
    headLeft:SetText(L.TRAIN_NOW_NONE)
  else
    local count = n == 1 and L.HOME_TRAIN_ONE or L.HOME_TRAIN_COUNT:format(n)
    headLeft:SetText(L.TRAIN_HEAD:format(count, coins(cost)))
  end
  headRight:SetText(L.TRAIN_HAVE:format(coins(have)))
  R2F.Theme.PaintText(headRight, (n > 0 and have < cost) and "bad" or (n > 0 and "good" or "body"))
end

function Tab.Refresh()
  if not page then return end
  local level = UnitLevel("player")
  local now, nextList, nextLevel, later, known = R2F.Training.Upcoming(level, state.showHidden)
  local blocks = {}
  if #now > 0 then blocks[#blocks + 1] = { title = L.TRAIN_PAGE_NOW, list = now } end
  if nextLevel and #nextList > 0 then blocks[#blocks + 1] = { title = L.TRAIN_PAGE_NEXT:format(nextLevel), list = nextList } end
  if #later > 0 then
    local count = 0
    for _, grp in ipairs(later) do count = count + #grp.list end
    blocks[#blocks + 1] = { title = L.TRAIN_PAGE_LATER:format(count), list = {}, fold = true }
    if state.laterOpen then
      for _, grp in ipairs(later) do
        blocks[#blocks + 1] = { title = L.TRAIN_PAGE_LEVEL:format(grp.lvl), list = grp.list }
      end
    end
  end
  local keep = scroll:GetVerticalScroll() or 0
  local height = layout(blocks, level)
  content:SetHeight(math.max(height, VIEW_H))
  empty:SetShown(#blocks == 0)
  plate:SetShown(known and true or false)
  updateHeader(now)
  local d = R2F.Library.cdb.training
  if R2F.TrainingData and R2F.TrainingData[R2F.playerClass] and not (d.when and d.when > 0) then
    note:SetText(L.TRAIN_PAGE_EST)
  elseif known and d.when and d.when > 0 then
    note:SetText(L.TRAIN_PAGE_NOTE:format(date and date("%Y-%m-%d", d.when) or ""))
  else
    note:SetText("")
  end
  local hiddenN = R2F.Training.HiddenCount()
  hiddenBtn:SetShown(hiddenN > 0 or state.showHidden)
  hideAllBtn:SetShown(not state.showHidden and #R2F.Training.All(false) > 0)
  hiddenBtn:SetText(state.showHidden and L.TRAIN_HIDDEN_OFF or L.TRAIN_HIDDEN_ON:format(hiddenN))
  -- The scroll position stays where it was (a list that got shorter pulls it back).
  scroll:SetVerticalScroll(math.max(0, math.min(keep, content:GetHeight() - VIEW_H)))
  updateSticky()
end

local function onWheel(self, delta)
  local max = math.max(0, content:GetHeight() - VIEW_H)
  self:SetVerticalScroll(math.max(0, math.min(max, (self:GetVerticalScroll() or 0) - delta * ROW_H)))
  updateSticky()
end

function Tab.Build(f)
  if page then return end
  page = f
  plate = CreateFrame("Frame", nil, f)
  plate:SetPoint("TOPLEFT", 6, -4)
  plate:SetSize(VIEW_W, 32)
  R2F.Deco.Panel(plate, "hairline", 0, 0, VIEW_W, 32)
  headLeft = plate:CreateFontString(nil, "ARTWORK", "R2FHeading")
  headLeft:SetPoint("LEFT", 12, 0)
  headRight = plate:CreateFontString(nil, "ARTWORK", "R2FBody")
  headRight:SetPoint("RIGHT", -12, 0)
  headRight:SetJustifyH("RIGHT")
  plate:Hide()

  note = f:CreateFontString(nil, "ARTWORK", "R2FDim")
  note:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", 10, 10)
  note:SetWidth(380)
  note:SetJustifyH("LEFT")
  hiddenBtn = UI.Button(f, "secondary")
  hiddenBtn:SetSize(150, 22)
  hiddenBtn:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", -12, 6)
  hiddenBtn:SetScript("OnClick", function()
    state.showHidden = not state.showHidden
    Tab.Refresh()
  end)
  hiddenBtn:Hide()
  hideAllBtn = UI.Button(f, "secondary")
  hideAllBtn:SetSize(90, 22)
  hideAllBtn:SetPoint("RIGHT", hiddenBtn, "LEFT", -6, 0)
  hideAllBtn:SetText(L.TRAIN_HIDE_ALL)
  hideAllBtn:SetScript("OnClick", function()
    for _, e in ipairs(R2F.Training.All(false)) do R2F.Training.SetHidden(e, true) end
    Tab.Refresh()
  end)
  hideAllBtn:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_TOP")
    GameTooltip:AddLine(L.TRAIN_HIDE_ALL_TIP, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  hideAllBtn:SetScript("OnLeave", function() GameTooltip:Hide() end)
  hideAllBtn:Hide()

  scroll = UI.TryTemplate("ScrollFrame", "R2FTrainingScroll", f, "UIPanelScrollFrameTemplate",
    function(s) return s.SetScrollChild ~= nil end) or CreateFrame("ScrollFrame", "R2FTrainingScrollPlain", f)
  scroll:SetPoint("TOPLEFT", 6, -42)
  scroll:SetSize(VIEW_W, VIEW_H)
  content = CreateFrame("Frame", nil, scroll)
  content:SetSize(VIEW_W - 6, VIEW_H)
  scroll:SetScrollChild(content)
  scroll:EnableMouseWheel(true)
  scroll:SetScript("OnMouseWheel", onWheel)
  if scroll.HookScript then scroll:HookScript("OnVerticalScroll", updateSticky) end

  -- The "Later" heading: a button, so it can fold and unfold.
  laterBtn = CreateFrame("Button", nil, content)
  laterBtn:SetSize(400, HEAD_H)
  laterBtn.text = laterBtn:CreateFontString(nil, "ARTWORK", "R2FHeadingSmall")
  laterBtn.text:SetPoint("LEFT", 0, 0)
  R2F.Theme.PaintText(laterBtn.text, "heading")
  laterBtn:SetScript("OnClick", function()
    state.laterOpen = not state.laterOpen
    Tab.Refresh()
  end)
  laterBtn:Hide()

  -- The pinned heading, over the top of the list.
  sticky = CreateFrame("Frame", nil, f)
  sticky:SetPoint("TOPLEFT", scroll, "TOPLEFT", 0, 0)
  sticky:SetSize(VIEW_W - 24, HEAD_H + 2)
  sticky:SetFrameLevel(scroll:GetFrameLevel() + 5)
  sticky.bg = sticky:CreateTexture(nil, "BACKGROUND")
  sticky.bg:SetAllPoints()
  R2F.Theme.PaintTex(sticky.bg, "menu")
  sticky.text = sticky:CreateFontString(nil, "ARTWORK", "R2FHeadingSmall")
  sticky.text:SetPoint("LEFT", 6, 0)
  R2F.Theme.PaintText(sticky.text, "group")
  sticky:Hide()

  empty = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  empty:SetPoint("TOPLEFT", f, "TOPLEFT", 20, -50)
  empty:SetWidth(VIEW_W - 40)
  empty:SetJustifyH("LEFT")
  empty:SetText(L.TRAIN_PAGE_EMPTY)
  empty:Hide()

  -- The header follows the money.
  local ev = CreateFrame("Frame")
  if pcall(ev.RegisterEvent, ev, "PLAYER_MONEY") then
    ev:SetScript("OnEvent", function()
      if page:IsVisible() then Tab.Refresh() end
    end)
  end
end

function Tab.Frame() return page end
